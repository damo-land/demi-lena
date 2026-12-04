#!/usr/bin/env python3
"""Review clips from tools/video_test.py: frames, contact sheet, motion stats, audio, C2PA.

    uv run --with imageio --with imageio-ffmpeg --with av --with pillow --with numpy \
        python tools/video_review.py [slug ...]

Writes <slug>/contact.jpg, <slug>/frames/*.jpg and merges a "review_auto" block into
assets/generated/video_test/results.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "video_test"
RESULTS = OUT / "results.json"


def c2pa_scan(path: Path) -> dict:
    b = path.read_bytes()
    hits = {k: b.count(k.encode()) for k in ("c2pa", "jumb", "jumd", "cbor", "contentauth",
                                             "SynthID", "uuid")}
    # C2PA in BMFF is carried in a top-level 'uuid' box with the C2PA UUID
    c2pa_uuid = bytes.fromhex("d8fec3d61b0e483c92975828877ec481")
    hits["c2pa_bmff_uuid"] = b.count(c2pa_uuid)
    top = []
    i = 0
    while i + 8 <= len(b):
        size = int.from_bytes(b[i:i + 4], "big")
        typ = b[i + 4:i + 8].decode("latin1")
        if size == 1:
            size = int.from_bytes(b[i + 8:i + 16], "big")
        top.append(typ)
        if size < 8:
            break
        i += size
    hits["top_level_boxes"] = top
    hits["has_c2pa"] = bool(hits["c2pa_bmff_uuid"] or hits["jumb"] or hits["c2pa"])
    return hits


def read_frames(path: Path):
    with av.open(str(path)) as c:
        vs = c.streams.video[0]
        info = {"width": vs.codec_context.width, "height": vs.codec_context.height,
                "fps": float(vs.average_rate) if vs.average_rate else None,
                "codec": vs.codec_context.name,
                "audio_streams": [{"codec": a.codec_context.name,
                                   "rate": a.codec_context.sample_rate} for a in c.streams.audio],
                "container_meta": dict(c.metadata)}
        frames = [f.to_ndarray(format="rgb24") for f in c.decode(video=0)]
    info["n_frames"] = len(frames)
    info["duration_s"] = round(len(frames) / info["fps"], 2) if info["fps"] else None
    return frames, info


def audio_level(path: Path) -> float | None:
    with av.open(str(path)) as c:
        if not c.streams.audio:
            return None
        peak = 0.0
        for f in c.decode(audio=0):
            a = f.to_ndarray().astype(np.float32)
            if a.dtype.kind in "iu" or np.abs(a).max() > 2:
                a = a / 32768.0
            peak = max(peak, float(np.abs(a).max()))
        return round(peak, 4)


def phase_shift(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    ga = a.mean(axis=2)
    gb = b.mean(axis=2)
    win = np.outer(np.hanning(ga.shape[0]), np.hanning(ga.shape[1]))
    fa = np.fft.fft2(ga * win)
    fb = np.fft.fft2(gb * win)
    r = fa * np.conj(fb)
    r /= np.abs(r) + 1e-9
    corr = np.abs(np.fft.ifft2(r))
    y, x = np.unravel_index(np.argmax(corr), corr.shape)
    h, w = ga.shape
    def sub(c_m, c_0, c_p):  # parabolic sub-pixel peak offset
        d = c_m - 2 * c_0 + c_p
        return 0.0 if abs(d) < 1e-12 else 0.5 * (c_m - c_p) / d
    fx = x + sub(corr[y, (x - 1) % w], corr[y, x], corr[y, (x + 1) % w])
    fy = y + sub(corr[(y - 1) % h, x], corr[y, x], corr[(y + 1) % h, x])
    if fy > h / 2:
        fy -= h
    if fx > w / 2:
        fx -= w
    return float(fx), float(fy)


def small(img: np.ndarray, w: int = 512) -> np.ndarray:
    # background band only (top 40%: ceiling, wall, window) so her hands don't count as camera motion
    img = img[: int(img.shape[0] * 0.4)]
    im = Image.fromarray(img)
    h = round(im.height * w / im.width)
    return np.asarray(im.resize((w, h), Image.BILINEAR)).astype(np.float32)


def review(slug: str, results: dict) -> dict:
    run = results["runs"][slug]
    clip = ROOT / run["file"]
    frames, info = read_frames(clip)
    n = len(frames)
    d = OUT / slug / "frames"
    d.mkdir(parents=True, exist_ok=True)
    idx = sorted({0, n // 8, n // 4, 3 * n // 8, n // 2, 5 * n // 8, 3 * n // 4, 7 * n // 8, n - 1})
    for i in idx:
        Image.fromarray(frames[i]).save(d / f"f{i:03d}.jpg", quality=92)
    # contact sheet
    thumbs = [Image.fromarray(frames[i]).resize((270, round(270 * info["height"] / info["width"])))
              for i in idx]
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw * len(thumbs), th + 24), "white")
    dr = ImageDraw.Draw(sheet)
    for k, (i, t) in enumerate(zip(idx, thumbs)):
        sheet.paste(t, (k * tw, 24))
        dr.text((k * tw + 4, 4), f"#{i} {i / (info['fps'] or 24):.2f}s", fill="black")
    sheet.save(OUT / slug / "contact.jpg", quality=88)

    # global motion: phase correlation between consecutive frames at 256px width
    sm = [small(f) for f in frames]
    scale = info["width"] / 512
    shifts = [phase_shift(sm[i], sm[i + 1]) for i in range(n - 1)]
    dx = np.array([s[0] for s in shifts]) * scale
    dy = np.array([s[1] for s in shifts]) * scale
    mag = np.hypot(dx, dy)
    # jitter = how much the per-frame motion changes direction/size frame to frame
    jitter = float(np.mean(np.hypot(np.diff(dx), np.diff(dy)))) if n > 2 else 0.0
    sign_changes = int(np.sum(np.diff(np.sign(dx[np.abs(dx) > 0.15])) != 0) +
                       np.sum(np.diff(np.sign(dy[np.abs(dy) > 0.15])) != 0))
    luma = [float(f.mean()) for f in frames]
    # end-frame match: compare last video frame with the uploaded end frame
    end_match = None
    if run.get("frames") == "start+end":
        endimg = np.asarray(Image.open(ROOT / results["frames"]["end"]["file"]).convert("RGB")
                            .resize((info["width"], info["height"]), Image.BILINEAR))
        startimg = np.asarray(Image.open(ROOT / results["frames"]["start"]["file"]).convert("RGB")
                              .resize((info["width"], info["height"]), Image.BILINEAR))
        last = frames[-1].astype(np.float32)
        H, W = last.shape[:2]
        # region where start and end differ (right hand reaching to the knobs)
        ys, xs = slice(int(0.63 * H), int(0.75 * H)), slice(int(0.70 * W), int(0.97 * W))
        reg = lambda a, b: round(float(np.abs(a[ys, xs].astype(np.float32) - b[ys, xs]).mean()), 2)
        end_match = {
            "mae_last_vs_end": round(float(np.abs(last - endimg).mean()), 2),
            "mae_last_vs_start": round(float(np.abs(last - startimg).mean()), 2),
            "hand_region_mae_last_vs_end": reg(last, endimg),
            "hand_region_mae_last_vs_start": reg(last, startimg),
            "mae_first_vs_start": round(float(np.abs(frames[0].astype(np.float32) -
                                                     startimg).mean()), 2),
        }
    auto = {
        **{k: v for k, v in info.items()},
        "audio_peak": audio_level(clip),
        "global_motion_px_per_frame": {"mean": round(float(mag.mean()), 2),
                                       "max": round(float(mag.max()), 2),
                                       "jitter": round(jitter, 2),
                                       "direction_flips": sign_changes,
                                       "net_dx": round(float(dx.sum()), 1),
                                       "net_dy": round(float(dy.sum()), 1)},
        "luma_mean_range": [round(min(luma), 1), round(max(luma), 1)],
        "end_match": end_match,
        "c2pa_scan": c2pa_scan(clip),
        "frames_saved": [f"f{i:03d}.jpg" for i in idx],
    }
    return auto


def main() -> None:
    results = json.loads(RESULTS.read_text())
    slugs = sys.argv[1:] or [s for s, r in results["runs"].items() if r.get("status") == "ok"]
    for s in slugs:
        auto = review(s, results)
        results["runs"][s]["review_auto"] = auto
        print(s, json.dumps({k: auto[k] for k in ("width", "height", "fps", "duration_s",
                                                   "audio_streams", "audio_peak",
                                                   "global_motion_px_per_frame",
                                                   "luma_mean_range", "end_match")}))
        c = auto["c2pa_scan"]
        print("   c2pa:", {k: c[k] for k in c if k != "uuid"})
    RESULTS.write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
