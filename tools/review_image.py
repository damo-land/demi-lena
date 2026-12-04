#!/usr/bin/env python3
"""Automated pre-checks for the reviewing-images skill. Outputs JSON on stdout.

    uv run --with insightface --with onnxruntime --with opencv-python-headless --with pillow \
        --with numpy python tools/review_image.py IMAGE [IMAGE ...] [--threshold 0.65] \
        [--shot-type auto|frontal|profile|mirror|phone-covered] [--crops-dir DIR] [--out FILE]

Per image:
- ArcFace: insightface buffalo_l (det 640x640, CPU), cosine of the normed embedding of the
  largest detected face to the largest face in assets/photos/demi lena.JPG (the round-3 /
  in-flat method; reproduces the recorded s1 0.757, s4 0.719, s6 0.731).
- EXIF / GPS / XMP presence, C2PA presence (byte scan: PNG caBX chunk, JPEG APP11 JUMBF).
- size and aspect ratio (reduced + nearest common ratio).
- 100% (unscaled) face and skin crops written to a temp folder (or --crops-dir).
- flag "arcface_below_threshold" for frontal shots under --threshold (default 0.65). Profile,
  mirror and phone-covered shots are exempt. The shot type comes from --shot-type, else from the
  gen_image sidecar (<image>.json: camera mirror-selfie -> mirror, face_visible partial/false
  -> exempt, pov / rear-handheld / none -> exempt), else frontal.
- lives-alone canon: Demi lives alone, so every shot must be one she could take herself and no
  one else may appear in her flat. Flags: camera_not_self_shootable (sidecar camera outside
  front-selfie/mirror-selfie/propped/pov/rear-handheld/none), unexpected_face (a face in a
  rear-handheld/none shot), multiple_faces (more than one face in a flat shot;
  multiple_faces_check_location when there is no sidecar). The rule is repeated in "notes".
Exit code 0; with --fail-on-flag, 3 if any image has a flag.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "assets" / "photos" / "demi lena.JPG"
EXEMPT = {"profile", "mirror", "phone-covered", "partial", "face-hidden", "pov", "no-person"}
SELF_SHOOTABLE = {"front-selfie", "mirror-selfie", "propped", "pov", "rear-handheld", "none"}
LIVES_ALONE_NOTE = (
    "Canon: Demi lives alone. Every image must be physically possible for her to shoot herself "
    "(front selfie, mirror selfie, phone propped on a timer/recording, POV, rear camera pointed "
    "at things, or nobody in frame). No one else may appear in her flat. A third-person angle "
    "that nobody could have taken (and no visible prop/timer set-up explains) is a REJECT.")
COMMON_RATIOS = {"9:16": 9 / 16, "2:3": 2 / 3, "3:4": 3 / 4, "4:5": 4 / 5, "1:1": 1.0,
                 "5:4": 5 / 4, "4:3": 4 / 3, "3:2": 3 / 2, "16:9": 16 / 9, "1.91:1": 1.91}


# ---------------------------------------------------------------- metadata
def png_chunks(b: bytes) -> list[str]:
    if not b.startswith(b"\x89PNG\r\n\x1a\n"):
        return []
    out, i = [], 8
    while i + 8 <= len(b):
        (n,) = struct.unpack(">I", b[i:i + 4])
        typ = b[i + 4:i + 8].decode("latin1")
        out.append(typ)
        i += 12 + n
        if typ == "IEND":
            break
    return out


def jpeg_app11_jumbf(b: bytes) -> int:
    """Count JPEG APP11 segments that carry JUMBF (C2PA manifests live there)."""
    if not b.startswith(b"\xff\xd8"):
        return 0
    i, hits = 2, 0
    while i + 4 <= len(b) and b[i] == 0xFF:
        marker = b[i + 1]
        if marker in (0xD9, 0xDA):  # EOI / start of scan
            break
        (n,) = struct.unpack(">H", b[i + 2:i + 4])
        if marker == 0xEB and b"jumb" in b[i + 4:i + 2 + n]:
            hits += 1
        i += 2 + n
    return hits


def metadata(path: Path) -> dict:
    from PIL import Image

    b = path.read_bytes()
    im = Image.open(path)
    exif = im.getexif()
    gps = {}
    try:
        gps = dict(exif.get_ifd(0x8825)) if exif else {}
    except Exception:  # noqa: BLE001
        gps = {}
    chunks = png_chunks(b)
    app11 = jpeg_app11_jumbf(b)
    counts = {k: b.count(k.encode()) for k in ("c2pa", "jumb", "caBX", "contentauth")}
    has_c2pa = ("caBX" in chunks) or app11 > 0 or (counts["c2pa"] > 0 and counts["jumb"] > 0)
    w, h = im.size
    g = math.gcd(w, h)
    ratio = w / h
    nearest = min(COMMON_RATIOS, key=lambda k: abs(COMMON_RATIOS[k] - ratio))
    return {
        "format": im.format, "size": [w, h], "aspect": f"{w // g}:{h // g}",
        "aspect_float": round(ratio, 4), "aspect_nearest": nearest,
        "aspect_exact_match": abs(COMMON_RATIOS[nearest] - ratio) < 0.005,
        "exif_present": bool(exif) and len(exif) > 0, "exif_tags": len(exif) if exif else 0,
        "gps_present": bool(gps), "xmp_present": bool(im.info.get("xmp") or
                                                      im.info.get("XML:com.adobe.xmp")
                                                      or b"<x:xmpmeta" in b),
        "c2pa_present": has_c2pa,
        "c2pa_scan": {"png_caBX": "caBX" in chunks, "jpeg_app11_jumbf": app11, **counts},
        "png_chunks": sorted(set(chunks)) if chunks else None,
    }


# ---------------------------------------------------------------- faces
_APP = None


def face_app():
    global _APP
    if _APP is None:
        with contextlib.redirect_stdout(sys.stderr):  # insightface prints on load
            from insightface.app import FaceAnalysis

            _APP = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
            _APP.prepare(ctx_id=-1, det_size=(640, 640))
    return _APP


def largest_face(bgr):
    with contextlib.redirect_stdout(sys.stderr):
        faces = face_app().get(bgr)
    if not faces:
        return None, 0
    f = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    return f, len(faces)


def load_bgr(path: Path):
    import numpy as np
    from PIL import Image, ImageOps

    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return np.ascontiguousarray(np.asarray(im)[:, :, ::-1])


_REF = None


def ref_embedding():
    global _REF
    if _REF is None:
        f, _ = largest_face(load_bgr(REFERENCE))
        if f is None:
            sys.exit(f"no face found in reference {REFERENCE}")
        _REF = f.normed_embedding
    return _REF


def crops(path: Path, bgr, face, dest: Path) -> dict:
    from PIL import Image

    im = Image.fromarray(bgr[:, :, ::-1])
    W, H = im.size
    x0, y0, x1, y1 = [float(v) for v in face.bbox]
    fw, fh = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    s = 1.6 * max(fw, fh) / 2
    box = [max(0, int(cx - s)), max(0, int(cy - s * 1.1)), min(W, int(cx + s)),
           min(H, int(cy + s * 0.9))]
    k = face.kps  # left eye, right eye, nose, mouth left, mouth right (image coords)
    le, re_, mouth_y = k[0], k[1], (k[3][1] + k[4][1]) / 2
    pad = 0.35 * abs(re_[0] - le[0])
    skin = [max(0, int(min(le[0], re_[0]) - pad)), max(0, int(min(le[1], re_[1]) - 0.2 * pad)),
            min(W, int(max(le[0], re_[0]) + pad)), min(H, int(mouth_y))]
    dest.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, b in (("face", box), ("skin", skin)):
        p = dest / f"{path.stem}_{name}_100pct.png"
        im.crop(tuple(b)).save(p)
        out[name] = {"file": str(p), "box": b, "size": [b[2] - b[0], b[3] - b[1]]}
    return out


def sidecar(path: Path) -> dict:
    side = path.with_suffix(".json")
    if side.exists():
        try:
            return json.loads(side.read_text())
        except Exception:  # noqa: BLE001
            return {}
    return {}


def shot_type(path: Path, cli: str) -> tuple[str, str]:
    if cli != "auto":
        return cli, "cli"
    side = path.with_suffix(".json")
    if side.exists():
        try:
            d = json.loads(side.read_text())
        except Exception:  # noqa: BLE001
            d = {}
        cam = d.get("camera") or d.get("spec", {}).get("camera")
        fv = d.get("face_visible", d.get("spec", {}).get("face_visible", True))
        if cam == "mirror-selfie":
            return "mirror", "sidecar"
        if cam == "pov":
            return "pov", "sidecar"
        if cam in ("rear-handheld", "none"):
            return "no-person", "sidecar"
        if fv == "partial":
            return "partial", "sidecar"
        if fv is False:
            return "face-hidden", "sidecar"
        if cam:
            return "frontal", "sidecar"
    return "frontal", "default"


def review(path: Path, ns, crops_dir: Path) -> dict:
    rep = {"file": str(path), **metadata(path)}
    st, src = shot_type(path, ns.shot_type)
    rep["shot_type"], rep["shot_type_source"] = st, src
    bgr = load_bgr(path)
    face, n = largest_face(bgr)
    rep["faces_detected"] = n
    flags = []
    if face is None:
        rep["arcface"] = None
        rep["crops"] = None
        if st == "frontal":
            flags.append("no_face_detected")
    else:
        import numpy as np

        rep["arcface"] = round(float(np.dot(face.normed_embedding, ref_embedding())), 3)
        rep["det_score"] = round(float(face.det_score), 3)
        bw, bh = face.bbox[2] - face.bbox[0], face.bbox[3] - face.bbox[1]
        rep["face_box_frac"] = round(float(bw * bh) / (bgr.shape[0] * bgr.shape[1]), 4)
        pose = getattr(face, "pose", None)
        if pose is not None:
            rep["pose_pitch_yaw_roll"] = [round(float(v), 1) for v in pose]
            if abs(float(pose[1])) > 35 and st == "frontal":
                rep["note"] = ("large yaw: probably a profile shot; pass --shot-type profile "
                               "if so (ArcFace is unreliable at this angle)")
        rep["crops"] = crops(path, bgr, face, crops_dir)
        if st not in EXEMPT and rep["arcface"] < ns.threshold:
            flags.append("arcface_below_threshold")
    # Lives-alone canon checks (need the gen_image sidecar to know camera / room).
    side = sidecar(path)
    spec = side.get("spec", {}) if isinstance(side.get("spec"), dict) else {}
    cam = side.get("camera") or spec.get("camera")
    rep["camera"] = cam
    if cam and cam not in SELF_SHOOTABLE:
        flags.append("camera_not_self_shootable")
    if st == "no-person" and n > 0:
        flags.append("unexpected_face")
    if n > 1 and (spec.get("room") or not spec):
        flags.append("multiple_faces" if spec.get("room") else "multiple_faces_check_location")
    rep["in_flat"] = bool(spec.get("room")) if spec else None
    rep["notes"] = [LIVES_ALONE_NOTE] + ([rep.pop("note")] if "note" in rep else [])
    rep["arcface_threshold"] = ns.threshold
    rep["arcface_exempt"] = st in EXEMPT
    if rep["gps_present"]:
        flags.append("gps_present")
    rep["flags"] = flags
    return rep


def main() -> int:
    ap = argparse.ArgumentParser(description="automated image pre-checks (JSON out)")
    ap.add_argument("images", nargs="+")
    ap.add_argument("--threshold", type=float, default=0.65)
    ap.add_argument("--shot-type", default="auto",
                    choices=["auto", "frontal", "profile", "mirror", "phone-covered", "pov",
                             "no-person"])
    ap.add_argument("--crops-dir", help="default: a new temp folder")
    ap.add_argument("--out", help="also write the JSON here")
    ap.add_argument("--fail-on-flag", action="store_true")
    ns = ap.parse_args()
    crops_dir = Path(ns.crops_dir) if ns.crops_dir else Path(tempfile.mkdtemp(prefix="review_"))
    reps = []
    for p in ns.images:
        path = Path(p)
        if not path.exists():
            reps.append({"file": p, "error": "not found", "flags": ["missing"]})
            continue
        reps.append(review(path, ns, crops_dir))
    result = {"reference": str(REFERENCE.relative_to(ROOT)), "method":
              "insightface buffalo_l det640 CPU, largest face, cosine of normed embeddings",
              "crops_dir": str(crops_dir), "images": reps}
    text = json.dumps(result, indent=2)
    print(text)
    if ns.out:
        Path(ns.out).write_text(text)
    return 3 if ns.fail_on_flag and any(r.get("flags") for r in reps) else 0


if __name__ == "__main__":
    raise SystemExit(main())
