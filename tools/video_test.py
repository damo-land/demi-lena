#!/usr/bin/env python3
"""fal.ai image-to-video test: start+end frame, iPhone-handheld look, hard spend cap.

Usage (from repo root):
    set -a; . ./.env; set +a
    FAL_KEY="$FAL_API_KEY" uv run --with fal-client --with pillow \
        python tools/video_test.py frames            # crop + 2 nano-banana edits
    ... python tools/video_test.py run kling-v4 h3 gemini-omni-1.2 [--dry-run]

The key comes from FAL_KEY in the environment only; it is never printed or written.
Every call is estimated first and refused if spent + estimate > CAP. Spend and
request IDs are logged to assets/generated/video_test/results.json.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "video_test"
RESULTS = OUT / "results.json"
SRC = ROOT / "assets" / "generated" / "bakeoff" / "round2" / "S2" / "P2.png"
CAP = 3.00

EDIT_EP = "google/nano-banana-2.1/edit"
EDIT_PARAMS = {"aspect_ratio": "9:16", "resolution": "2K", "num_images": 1,
               "output_format": "png", "thinking_level": "medium", "seed": 31}
EDIT_COST = 0.07  # 2K output ~$0.059 + input/thinking tokens (token billed, estimate)

KEEP = (
    "Keep everything else exactly as it is: the same woman (face shape, dense freckles, pale "
    "blue eyes, fair skin, auburn hair in two loose plaits with flyaways), her expression, "
    "dark oversized t-shirt, the room, window, desk lamp, speakers, plants, laptop, mug, the "
    "night lighting and colour, and the unretouched iPhone-photo quality with its noise and "
    "Smart-HDR look. Do not beautify, smooth or sharpen anything."
)
EDIT_START = (
    "Edit this photo. Replace the piano-style MIDI keyboard on the desk with a small, generic, "
    "unbranded pad controller: a compact black box about the size of a paperback with a 4x4 "
    "grid of square rubber pads (a few softly backlit) and a row of small knobs above them. "
    "It must have NO piano keys at all. Her right hand's fingertips rest on two of the pads, "
    "her left hand rests on the desk beside it. Remove any guitar or other musical instrument "
    "from the room. " + KEEP
)
EDIT_END = (
    "Edit this photo to show the same moment about four seconds later, taken from the same "
    "handheld phone. Change only these things: her right hand has moved from the pads up to "
    "the row of knobs and is turning one small knob between thumb and forefinger, and her "
    "head is tilted slightly down as she glances at her hand. The handheld framing has "
    "drifted a little: the whole scene sits very slightly lower and to the left, with a "
    "barely noticeable tilt. The pad controller still has no piano keys. " + KEEP
)

VIDEO_PROMPT = (
    "Vertical handheld iPhone video, recorded by a friend sitting nearby in a dim London flat "
    "at night. Constant small handheld micro-shake and slight drift, the framing never fully "
    "still. The phone's autofocus briefly hunts and re-locks on her hands; auto-exposure "
    "shifts a little as the laptop screen glow changes. Smart-HDR phone look, noisy shadows, "
    "mild compression and rolling-shutter wobble. In real time, she taps a couple of pads on "
    "the small pad controller, then reaches up and turns a knob, glancing down at her hand; "
    "loose strands of hair move slightly. Ordinary unedited camera-roll footage. Avoid: "
    "cinematic camera moves, dolly, gimbal smoothness, slow motion, piano keys, guitar."
)
VIDEO_PROMPT_START_ONLY = VIDEO_PROMPT

# slug -> endpoint, arguments builder, estimated USD (all params explicit, never defaults)
MODELS = {
    "kling-v4": {
        "endpoint": "kling/v4/image-to-video",
        "args": lambda s, e, p: {"start_image_url": s, "end_image_url": e, "prompt": p,
                                 "duration": 5, "resolution": "720p", "hdr": False},
        "est": 5 * 0.157, "audio_toggle": "none exposed",
    },
    "h3": {
        "endpoint": "minimax/h3/image-to-video",
        "args": lambda s, e, p: {"image_url": s, "end_image_url": e, "prompt": p,
                                 "duration": 5, "resolution": "768P",
                                 "prompt_expansion_mode": "disabled"},
        "est": 5.7 * 0.06, "audio_toggle": "none exposed",  # output can run ~0.7s long
    },
    "gemini-omni-1.2": {
        "endpoint": "google/gemini-omni-flash/v1.2/image-to-video",
        "args": lambda s, e, p: {"image_url": s, "end_image_url": e, "prompt": p,
                                 "duration": 5, "resolution": "720p", "aspect_ratio": "9:16"},
        "est": 5 * 0.0819 + 0.01, "audio_toggle": "none (native audio always on)",
    },
    "seedance-2.5-flash": {
        "endpoint": "bytedance/seedance-2.5/flash/image-to-video",
        "args": lambda s, e, p: {"image_url": s, "end_image_url": e, "prompt": p,
                                 "duration": "5", "resolution": "480p",
                                 "generate_audio": False, "aspect_ratio": "auto"},
        "est": 5 * 0.1345, "audio_toggle": "generate_audio=false",
    },
    # start-frame-only variants (no end frame)
    "gemini-omni-1.2-startonly": {
        "endpoint": "google/gemini-omni-flash/v1.2/image-to-video",
        "args": lambda s, e, p: {"image_url": s, "prompt": p, "duration": 5,
                                 "resolution": "720p", "aspect_ratio": "9:16"},
        "est": 5 * 0.0819 + 0.01, "audio_toggle": "none (native audio always on)",
    },
    "h3-startonly": {
        "endpoint": "minimax/h3/image-to-video",
        "args": lambda s, e, p: {"image_url": s, "prompt": p, "duration": 5,
                                 "resolution": "768P", "prompt_expansion_mode": "disabled"},
        "est": 5.7 * 0.06, "audio_toggle": "none exposed",
    },
}


def load() -> dict:
    if RESULTS.exists():
        return json.loads(RESULTS.read_text())
    return {"cap_usd": CAP, "source_still": str(SRC.relative_to(ROOT)), "frames": {},
            "runs": {}, "ledger": []}


def save(r: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(r, indent=2))


def spent(r: dict) -> float:
    return round(sum(x["est_usd"] for x in r["ledger"]), 4)


def guard(r: dict, est: float, what: str) -> None:
    s = spent(r)
    print(f"[cost] {what}: est ${est:.3f}; spent so far ${s:.3f}; cap ${CAP:.2f}")
    if s + est > CAP:
        sys.exit(f"REFUSED: {what} would exceed the ${CAP} cap")


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, dest)


def call(fal_client, r: dict, endpoint: str, args: dict, est: float, label: str) -> dict:
    guard(r, est, label)
    h = fal_client.submit(endpoint, arguments=args)
    # Log as soon as the queue accepts it: an accepted job may be billed even if we crash.
    r["ledger"].append({"label": label, "endpoint": endpoint, "request_id": h.request_id,
                        "est_usd": round(est, 4), "ts": time.strftime("%Y-%m-%dT%H:%M:%S")})
    save(r)
    t0 = time.time()
    res = h.get()
    print(f"  {label} done in {time.time() - t0:.0f}s (request {h.request_id})")
    return {"request_id": h.request_id, "result": res, "secs": round(time.time() - t0)}


def cmd_frames(fal_client) -> None:
    from PIL import Image
    r = load()
    fdir = OUT / "frames"
    fdir.mkdir(parents=True, exist_ok=True)
    crop = fdir / "S2P2_crop_9x16.png"
    im = Image.open(SRC).convert("RGB")
    w, h = im.size  # 1536x2048
    cw = round(h * 9 / 16)  # 1152
    x0 = 330  # drops the guitar at the left edge, keeps her, the desk and laptop edge
    im.crop((x0, 0, x0 + cw, h)).save(crop)
    crop_url = fal_client.upload_file(str(crop))
    r["frames"]["crop"] = {"file": str(crop.relative_to(ROOT)), "box": [x0, 0, x0 + cw, h]}

    out = call(fal_client, r, EDIT_EP, {"prompt": EDIT_START, "image_urls": [crop_url],
                                        **EDIT_PARAMS}, EDIT_COST, "edit-start")
    start = fdir / "start.png"
    download(out["result"]["images"][0]["url"], start)
    r["frames"]["start"] = {"file": str(start.relative_to(ROOT)), "prompt": EDIT_START,
                            "request_id": out["request_id"], "params": EDIT_PARAMS}
    save(r)

    start_url = fal_client.upload_file(str(start))
    out = call(fal_client, r, EDIT_EP, {"prompt": EDIT_END, "image_urls": [start_url],
                                        **EDIT_PARAMS}, EDIT_COST, "edit-end")
    end = fdir / "end.png"
    download(out["result"]["images"][0]["url"], end)
    r["frames"]["end"] = {"file": str(end.relative_to(ROOT)), "prompt": EDIT_END,
                          "request_id": out["request_id"], "params": EDIT_PARAMS}
    for k in ("start", "end"):
        r["frames"][k]["size"] = Image.open(ROOT / r["frames"][k]["file"]).size
    save(r)
    print("frames:", r["frames"]["start"]["size"], r["frames"]["end"]["size"])


def cmd_run(fal_client, slugs: list[str], dry: bool) -> None:
    r = load()
    total = sum(MODELS[s]["est"] for s in slugs)
    print(f"batch est ${total:.3f}; spent ${spent(r):.3f}; cap ${CAP}")
    if dry:
        return
    fr = r["frames"]
    for k in ("start", "end"):
        if "url" not in fr[k]:
            fr[k]["url"] = fal_client.upload_file(str(ROOT / fr[k]["file"]))
    save(r)
    for slug in slugs:
        m = MODELS[slug]
        start_only = slug.endswith("startonly")
        prompt = VIDEO_PROMPT_START_ONLY if start_only else VIDEO_PROMPT
        args = m["args"](fr["start"]["url"], fr["end"]["url"], prompt)
        rec = {"endpoint": m["endpoint"], "args": {k: v for k, v in args.items()
                                                   if not k.endswith("_url")},
               "frames": "start only" if start_only else "start+end",
               "est_usd": round(m["est"], 4), "audio_toggle": m["audio_toggle"],
               "status": "error"}
        try:
            out = call(fal_client, r, m["endpoint"], args, m["est"], slug)
            vid = out["result"]["video"]
            dest = OUT / slug / "clip.mp4"
            download(vid["url"], dest)
            rec.update(status="ok", request_id=out["request_id"], secs=out["secs"],
                       file=str(dest.relative_to(ROOT)),
                       extra={k: v for k, v in out["result"].items() if k != "video"})
        except SystemExit:
            raise
        except Exception as ex:  # keep going; the ledger already holds any accepted job
            rec["error"] = repr(ex)[:500]
            print(f"  {slug} ERROR {rec['error']}")
        r["runs"][slug] = rec
        save(r)
    print(f"spent (est) ${spent(r):.3f}")


def main() -> None:
    if not os.environ.get("FAL_KEY"):
        sys.exit("FAL_KEY not set")
    import fal_client
    if sys.argv[1] == "frames":
        cmd_frames(fal_client)
    elif sys.argv[1] == "run":
        args = [a for a in sys.argv[2:] if not a.startswith("--")]
        cmd_run(fal_client, args, "--dry-run" in sys.argv)


if __name__ == "__main__":
    main()
