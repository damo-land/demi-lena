#!/usr/bin/env python3
"""Post-process an AI clip towards an iPhone handheld look (local, free).

Adds: smoothed random handheld shake (translation + tiny roll), slight punch-in to hide
edges, one autofocus "hunt" (blur ramp) early on, gentle auto-exposure drift, luma grain,
and an H.264 re-encode at the source frame rate. Audio is dropped.

    uv run --with imageio --with imageio-ffmpeg --with pillow --with numpy \
        python tools/phoneify.py IN.mp4 OUT.mp4 [--seed 7] [--shake 1.0]
"""
from __future__ import annotations

import argparse

import imageio.v3 as iio
import imageio_ffmpeg  # noqa: F401  (bundled ffmpeg)
import numpy as np
from PIL import Image, ImageFilter


def smooth_noise(n: int, rng: np.random.Generator, cutoff: float) -> np.ndarray:
    """Band-limited noise in [-1, 1] (moving-average of white noise, then normalised)."""
    w = max(1, int(1 / cutoff))
    x = rng.standard_normal(n + 2 * w)
    k = np.hanning(2 * w + 1)
    y = np.convolve(x, k / k.sum(), mode="same")[w:w + n]
    return y / (np.abs(y).max() + 1e-9)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--shake", type=float, default=1.0)
    ns = ap.parse_args()

    meta = iio.immeta(ns.src, plugin="pyav")
    fps_in = float(meta.get("fps", 24))
    frames = list(iio.imiter(ns.src, plugin="pyav"))
    n_in = len(frames)
    fps_out = fps_in  # keep source rate: 24->30 by duplication adds judder
    n = int(round(n_in / fps_in * fps_out))
    h, w = frames[0].shape[:2]
    rng = np.random.default_rng(ns.seed)

    # handheld: slow sway (~0.5 Hz) + faster tremor (~4 Hz), in pixels at this width
    s = ns.shake * w / 720
    dx = 7 * s * smooth_noise(n, rng, 0.03) + 2.8 * s * smooth_noise(n, rng, 0.3)
    dy = 6 * s * smooth_noise(n, rng, 0.03) + 2.4 * s * smooth_noise(n, rng, 0.3)
    rot = 0.35 * ns.shake * smooth_noise(n, rng, 0.04)  # degrees
    gain = 1 + 0.035 * smooth_noise(n, rng, 0.02)  # auto-exposure drift
    # one AF hunt: soften around 0.35-0.75 s, peak radius ~2.2 px
    t = np.arange(n) / fps_out
    blur = 2.2 * np.exp(-((t - 0.55) / 0.13) ** 2)
    zoom = 1.06  # punch-in so shaken edges never show

    out = []
    for i in range(n):
        src = frames[min(n_in - 1, int(i * fps_in / fps_out))]
        im = Image.fromarray(src)
        if blur[i] > 0.2:
            im = im.filter(ImageFilter.GaussianBlur(float(blur[i])))
        im = im.rotate(float(rot[i]), resample=Image.BICUBIC,
                       translate=(float(dx[i]), float(dy[i])))
        cw, ch = w / zoom, h / zoom
        x0, y0 = (w - cw) / 2, (h - ch) / 2
        im = im.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        a = np.asarray(im).astype(np.float32) * gain[i]
        a += rng.normal(0, 2.2, a.shape[:2])[..., None]  # luma grain
        out.append(np.clip(a, 0, 255).astype(np.uint8))

    iio.imwrite(ns.dst, np.stack(out), plugin="pyav", codec="libx264", fps=fps_out,
                out_pixel_format="yuv420p")
    print(f"wrote {ns.dst}: {n} frames @ {fps_out} fps, {w}x{h}")


if __name__ == "__main__":
    main()
