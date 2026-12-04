#!/usr/bin/env python3
"""Kling v4 image-to-video (start AND end frame), then strip audio and run tools/phoneify.py.

Usage (from repo root; the fal key is read from FAL_KEY / FAL_API_KEY or .env, never printed):
    uv run --with fal-client --with pillow --with numpy --with imageio --with imageio-ffmpeg \
        --with av python tools/gen_video.py SPEC.json --dry-run
    ... python tools/gen_video.py SPEC.json [--duration random|5..13] [--max-spend 3]
    ... python tools/gen_video.py SPEC.json --make-end-frame "her right hand moves to the knob"
    ... python tools/gen_video.py --post-only RAW.mp4 --out OUT.mp4     (strip audio + phoneify)

Spec (JSON; CLI flags override):
    start      start frame PNG (should have passed review)
    end        end frame PNG (REQUIRED unless --make-end-frame; start-only is refused)
    action     what happens, in real time ("she taps two pads, then turns a knob ...")
    objects    list: the ONLY objects that exist in the scene
    setting    optional, e.g. "her small home studio at night"
    camera     propped (default) | front-selfie | mirror-selfie | pov | rear-handheld | none
               (Demi lives alone: every clip is one she could record herself)
    duration   5..13 or "random" (default random)
    out        output MP4 path (the phoneified clip)

Outputs: <out> (phone look, no audio), <stem>_raw.mp4 (Kling original with its C2PA box, kept
for provenance), <stem>.json sidecar; with --make-end-frame also <stem>_end_raw.png (the
Nano Banana edit) and <stem>_end.png (after the local 2-3% reframe + roll). Every accepted
request is appended to logs/spend.jsonl. Never retries automatically.
"""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from demi_gen import common  # noqa: E402

TOOL = "gen_video"
KLING_EP = "kling/v4/image-to-video"
KLING_PER_S = 0.157  # 720p, USD per second (fal list price, Dec 2026)
EDIT_EP = "google/nano-banana-2.1/edit"
EDIT_COST = 0.07  # same estimate as video_test.py
NB_RATIOS = {"21:9": 21 / 9, "16:9": 16 / 9, "3:2": 3 / 2, "4:3": 4 / 3, "5:4": 5 / 4,
             "1:1": 1.0, "4:5": 4 / 5, "3:4": 3 / 4, "2:3": 2 / 3, "9:16": 9 / 16}
CAMERAS = ("propped", "front-selfie", "mirror-selfie", "pov", "rear-handheld", "none")
SHAKE = {"propped": 0.25, "none": 0.6}  # phoneify --shake; handheld cameras use 1.0

# Phone-look sentences from video_test.VIDEO_PROMPT (the proven Kling prompt), re-cut around a
# self-recording camera: the original "recorded by a friend" is out (canon: she lives alone).
CAM_OPEN = {
    "propped": ("Vertical iPhone video she is recording herself on her phone propped on a shelf "
                "or the desk: a fixed, slightly awkward angle, part of the room cut off, only a "
                "tiny wobble when she touches the surface."),
    "front-selfie": ("Vertical front-camera iPhone video she records herself, phone held at arm's "
                     "length in her right hand. Constant small handheld micro-shake and slight "
                     "drift, the framing never fully still."),
    "mirror-selfie": ("Vertical iPhone video she records herself in the mirror, phone in her right "
                      "hand. Constant small handheld micro-shake and slight drift."),
    "pov": ("Vertical first-person iPhone video from her own eyes: only her hands and what is in "
            "front of her, never her face. Constant small handheld micro-shake and slight drift."),
    "rear-handheld": ("Vertical iPhone video on the rear camera, held in her right hand and pointed "
                      "at the things in front of her, not at herself. Constant small handheld "
                      "micro-shake and slight drift."),
    "none": "Vertical iPhone video of the place only, nobody in frame, phone held still-ish.",
}
PHONE_LOOK = (
    "The phone's autofocus briefly hunts and re-locks; auto-exposure shifts a little as the light "
    "changes. Smart-HDR phone look, noisy shadows, mild compression and rolling-shutter wobble."
)
PERSON_LOCK = (
    "Loose strands of hair move slightly. She stays exactly the same woman throughout, with a "
    "neutral expression and no sudden smile. She lives alone: nobody else appears."
)
AVOID = ("Ordinary unedited camera-roll footage. Avoid: cinematic camera moves, dolly, orbit, "
         "push-in, gimbal smoothness, slow motion, extra people, piano keys, guitar, any musical "
         "instrument.")

# End-frame edit: video_test.EDIT_END pattern, minus the scene-specific details. The reframe is
# done locally afterwards because the edit model ignored the "drift" instruction last time.
EDIT_KEEP = (
    "Keep everything else exactly as it is: the same woman (face shape, freckles, eyes, fair "
    "skin, hair), her expression, her clothing, the room and every object in it with the same "
    "size, position and colour, the lighting and colour, the framing, and the unretouched "
    "iPhone-photo quality with its noise and Smart-HDR look. Do not add, remove, move or resize "
    "any object. Do not beautify, smooth or sharpen anything."
)


def video_prompt(action: str, objects: list[str], camera: str, setting: str | None) -> str:
    where = f" Location: {setting.strip().rstrip('.')}." if setting else ""
    person = camera != "none"
    parts = [CAM_OPEN[camera] + where, PHONE_LOOK,
             f"In real time, {action.strip().rstrip('.')}."]
    if person:
        parts.append(PERSON_LOCK)
    parts.append(
        f"Only these objects exist in the scene: {', '.join(objects)}. Nothing new appears, "
        "nothing disappears, and no object changes size, shape or colour; objects only move "
        "when she moves them.")
    parts.append(AVOID)
    return " ".join(parts)


def edit_prompt(instr: str) -> str:
    return ("Edit this photo to show the same moment a few seconds later, taken from the same "
            f"phone. Change only this: {instr.strip().rstrip('.')}. " + EDIT_KEEP)


def nearest_ratio(w: int, h: int) -> str:
    return min(NB_RATIOS, key=lambda k: abs(NB_RATIOS[k] - w / h))


def reframe(im, rng: random.Random):
    """2-3% handheld reframe: a ~0.5-0.8% shift and a ~0.5 deg roll, plus the smallest punch-in
    (>= 3%) that keeps the rotated corners out of frame, at any aspect. Same size out."""
    import math

    from PIL import Image

    w, h = im.size
    angle = rng.choice([-1, 1]) * rng.uniform(0.35, 0.6)
    dx = rng.choice([-1, 1]) * rng.uniform(0.004, 0.006) * w
    dy = rng.choice([-1, 1]) * rng.uniform(0.005, 0.008) * h
    sa = math.sin(math.radians(abs(angle)))
    # the margin each side must cover the shift plus the black wedge the roll leaves at the edge
    zx = 1 / (1 - 2 * (abs(dx) + h / 2 * sa + 3) / w)
    zy = 1 / (1 - 2 * (abs(dy) + w / 2 * sa + 3) / h)
    zoom = max(1.03, zx, zy)
    rot = im.rotate(angle, resample=Image.BICUBIC, expand=False)
    cw, ch = w / zoom, h / zoom
    x0, y0 = (w - cw) / 2 + dx, (h - ch) / 2 + dy
    out = rot.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    return out, {"zoom": round(zoom, 4), "dx_px": round(dx, 1), "dy_px": round(dy, 1),
                 "roll_deg": round(angle, 2)}


def ffmpeg_exe() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def strip_audio(src: Path, dst: Path) -> None:
    subprocess.run([ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(src), "-map", "0:v:0",
                    "-c:v", "copy", "-an", str(dst)], check=True)


def has_audio(path: Path) -> bool:
    r = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(path)], capture_output=True,
                       text=True)
    return "Audio:" in r.stderr


def post(raw: Path, out: Path, seed: int, shake: float) -> dict:
    """Strip the audio track, then tools/phoneify.py (which also writes no audio)."""
    noaudio = out.with_name(out.stem + "_noaudio.mp4")
    strip_audio(raw, noaudio)
    subprocess.run([sys.executable, str(common.TOOLS / "phoneify.py"), str(noaudio), str(out),
                    "--seed", str(seed), "--shake", str(shake)], check=True)
    info = {"raw_had_audio": has_audio(raw), "out_has_audio": has_audio(out),
            "phoneify": {"seed": seed, "shake": shake}}
    noaudio.unlink(missing_ok=True)
    return info


def submit(fal_client, endpoint: str, args: dict, est: float, out: Path, prompt: str,
           refs: list[str], seed) -> tuple[str, dict]:
    h = fal_client.submit(endpoint, arguments=args)
    common.log_spend({"tool": TOOL, "endpoint": endpoint, "prompt": prompt, "refs": refs,
                      "seed": seed, "cost_est": round(est, 4), "out": common.rel(out),
                      "request_id": h.request_id})
    return h.request_id, h.get()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec", nargs="?", help="JSON clip spec")
    ap.add_argument("--start")
    ap.add_argument("--end")
    ap.add_argument("--duration", help='5..13 or "random"')
    ap.add_argument("--make-end-frame", metavar="EDIT",
                    help="make the end frame from the start frame with Nano Banana 2.1 edit")
    ap.add_argument("--out")
    ap.add_argument("--max-spend", type=float, default=3.0)
    ap.add_argument("--seed", type=int, help="seed for duration draw, reframe and phoneify")
    ap.add_argument("--no-phoneify", action="store_true")
    ap.add_argument("--post-only", metavar="RAW_MP4", help="only strip audio + phoneify RAW_MP4")
    ap.add_argument("--dry-run", action="store_true")
    ns = ap.parse_args()

    spec = json.loads(Path(ns.spec).read_text()) if ns.spec else {}
    for k in ("start", "end", "duration", "out"):
        if getattr(ns, k) is not None:
            spec[k] = getattr(ns, k)
    seed = ns.seed if ns.seed is not None else random.SystemRandom().randint(1, 10_000)
    rng = random.Random(seed)
    camera = spec.get("camera", "propped")
    if camera not in CAMERAS:
        sys.exit(f"camera must be one of {CAMERAS} (Demi lives alone; use propped/timer)")
    shake = SHAKE.get(camera, 1.0)

    def abspath(p) -> Path:
        p = Path(p)
        return p if p.is_absolute() else common.ROOT / p

    if ns.post_only:
        if not spec.get("out"):
            sys.exit("--post-only needs --out")
        info = post(Path(ns.post_only), abspath(spec["out"]), seed, shake)
        print(json.dumps(info))
        return 0

    # 1. end frame is mandatory (a start-frame-only clip is an automatic reject)
    if not spec.get("end") and not ns.make_end_frame:
        sys.exit("REFUSED: an end frame is required (spec 'end' / --end, or --make-end-frame). "
                 "Start-frame-only clips drift and invent objects.")
    for k in ("start", "action", "out"):
        if not spec.get(k):
            sys.exit(f"spec needs '{k}'")
    objects = spec.get("objects") or []
    if isinstance(objects, str):
        objects = [o.strip() for o in objects.split(",") if o.strip()]
    if not objects:
        sys.exit("spec needs 'objects': the explicit list of everything that exists in the scene")
    start = abspath(spec["start"])
    if not start.exists():
        sys.exit(f"start frame not found: {start}")
    end = abspath(spec["end"]) if spec.get("end") and not ns.make_end_frame else None
    if end and not end.exists():
        sys.exit(f"end frame not found: {end}")
    out = abspath(spec["out"])
    if out.suffix.lower() != ".mp4":
        sys.exit("out must be an .mp4 path")

    # 2. duration (drawn before the cap check)
    dur = spec.get("duration", "random")
    if dur == "random":
        dur = rng.randint(5, 13)
    try:
        dur = int(dur)
    except (TypeError, ValueError):
        sys.exit("duration must be an integer 5..13 or 'random'")
    if not 5 <= dur <= 13:
        sys.exit("duration must be 5..13 s")

    from PIL import Image

    sw, sh = Image.open(start).size
    if end:
        if Image.open(end).size != (sw, sh):
            sys.exit(f"end frame size {Image.open(end).size} != start {sw}x{sh}")

    prompt = video_prompt(spec["action"], objects, camera, spec.get("setting"))
    kling_args = {"start_image_url": "<start>", "end_image_url": "<end>", "prompt": prompt,
                  "duration": dur, "resolution": "720p", "hdr": False}
    est_video = round(KLING_PER_S * dur, 3)
    est_edit = EDIT_COST if ns.make_end_frame else 0.0
    total = round(est_video + est_edit, 3)
    stem = out.with_suffix("")
    print(f"start {common.rel(start)} ({sw}x{sh}); end "
          f"{common.rel(end) if end else '(to be made: ' + common.rel(Path(str(stem) + '_end.png')) + ')'}")
    print(f"camera {camera}; duration {dur}s; seed {seed}; phoneify shake {shake}")
    print(f"est: kling ${est_video:.3f} + end-frame edit ${est_edit:.3f} = ${total:.3f}; "
          f"cap ${ns.max_spend:.2f}{'  (WOULD BE REFUSED)' if total > ns.max_spend else ''}")
    if ns.make_end_frame:
        print(f"\n=== end-frame edit ({EDIT_EP}, aspect {nearest_ratio(sw, sh)}) ===\n"
              f"{edit_prompt(ns.make_end_frame)}\n+ local reframe ~3% punch-in, 0.5-0.8% shift, "
              f"~0.5 deg roll")
    print(f"\n=== {KLING_EP} args ===\n{json.dumps(kling_args, indent=1)}")
    if ns.dry_run:
        return 0
    common.check_cap(total, ns.max_spend, f"{TOOL} {dur}s")

    common.ensure_fal_key()
    import fal_client

    side = {"tool": TOOL, "created": common.now_iso(), "spec": spec, "camera": camera,
            "seed": seed, "duration": dur, "cost_est": total, "status": "error"}
    side_path = common.sidecar_path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        start_url = common.upload_cached(fal_client, start)
        if ns.make_end_frame:
            ar = nearest_ratio(sw, sh)
            params = {"aspect_ratio": ar, "resolution": "2K", "num_images": 1,
                      "output_format": "png", "thinking_level": "medium", "seed": 31}
            ep_prompt = edit_prompt(ns.make_end_frame)
            end_raw = Path(str(stem) + "_end_raw.png")
            rid, res = submit(fal_client, EDIT_EP, {"prompt": ep_prompt, "image_urls": [start_url],
                                                    **params}, EDIT_COST, end_raw, ep_prompt,
                              [common.rel(start)], 31)
            from bakeoff import save_png

            save_png(res["images"][0]["url"], end_raw)
            im = Image.open(end_raw).convert("RGB")
            if abs(im.size[0] / im.size[1] - sw / sh) > 0.01:
                raise RuntimeError(f"edit returned aspect {im.size}, start is {sw}x{sh}")
            im = im.resize((sw, sh), Image.LANCZOS)
            im, rf = reframe(im, rng)
            end = Path(str(stem) + "_end.png")
            im.save(end)
            side["end_frame"] = {"edit": ns.make_end_frame, "prompt": ep_prompt, "endpoint":
                                 EDIT_EP, "params": params, "request_id": rid,
                                 "raw": common.rel(end_raw), "file": common.rel(end),
                                 "reframe": rf}
        end_url = common.upload_cached(fal_client, end)
        kling_args.update(start_image_url=start_url, end_image_url=end_url)
        side.update(endpoint=KLING_EP, args={k: v for k, v in kling_args.items()
                                             if not k.endswith("_url")},
                    start=common.rel(start), end=common.rel(end), prompt=prompt)
        raw = Path(str(stem) + "_raw.mp4")
        t0 = time.time()
        rid, res = submit(fal_client, KLING_EP, kling_args, est_video, out, prompt,
                          [common.rel(start), common.rel(end)], None)
        side["request_id"] = rid
        side["latency_s"] = round(time.time() - t0)
        raw.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(res["video"]["url"], raw)
        side["raw"] = common.rel(raw)
        if ns.no_phoneify:
            strip_audio(raw, out)
            side["post"] = {"phoneify": None, "out_has_audio": has_audio(out)}
        else:
            side["post"] = post(raw, out, seed, shake)
        side["out"] = common.rel(out)
        side["status"] = "ok"
    except Exception as exc:  # report, never auto-retry
        side["error"] = f"{type(exc).__name__}: {exc}"[:1000]
    side_path.write_text(json.dumps(side, indent=2))
    print(f"[{side['status']}] {common.rel(out)} {side.get('error', '')}")
    return 0 if side["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
