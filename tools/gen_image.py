#!/usr/bin/env python3
"""Generate one Demi Lena image from a JSON shot spec (proven recipe: GPT-image-2.5 Sunburst edit,
3 face refs + 1-3 room plates). Prompt blocks are imported from bakeoff.py / in_flat_test.py.

Usage (from repo root; the fal key is read from FAL_KEY / FAL_API_KEY or .env, never printed):
    uv run --with fal-client --with pillow python tools/gen_image.py SPEC.json --dry-run
    uv run --with fal-client --with pillow python tools/gen_image.py SPEC.json [--samples 2] \
        [--max-spend 1.0] [--out path.png]

Spec (JSON):
    room + plates [1-3]          flat shot; plates as "studio_02_desk-side" or
                                 {"file": "...", "role": "..."}; or
    location: "outside" + setting (free text)
    camera        front-selfie | mirror-selfie | propped | pov | rear-handheld | none
                  Demi lives alone: every shot must be one she can take herself.
                  propped = phone on a shelf/desk/tripod on a timer or recording (fixed, slightly
                  awkward angle); pov = her hands and view, no face; rear-handheld = rear camera
                  pointed at objects/the view, not at herself; none = no person in frame.
                  "third-person-candid" is refused ("Demi lives alone; use propped/timer").
                  rear-handheld / none send no face refs, so plates are images 1..n.
    scene         free text (action, pose, framing)
    clothing, hair, expression   optional; canon defaults (oversized black, plaits, neutral)
                                 hair presets: plaits | loose | ponytail
    anchors       list of objects that must be visible
    face_visible  true | false | "partial"     (default true; forced false for pov,
                                               rear-handheld, none)
    out           output PNG path (relative to repo root)
    optional: light ("night" = README night state for the room, else free text), tired (bool),
              season (outside), room_name, image_size {"width","height"}
    props         optional list of belonging ids from assets/belongings/ (e.g. ["laptop",
                  "pad-controller", "headphones"]): each adds its reference image(s) after the
                  plates, labelled "her laptop: reproduce this exact design", plus its fixed
                  canon description. Prop refs are trimmed from the end (with a warning) to stay
                  within the endpoint's 16-image limit. Specs without props are unchanged.

Writes <out> (PNG, original bytes incl. any C2PA) and <out minus .png>.json (sidecar: spec,
prompt, refs, request id). With --samples N > 1 the files are <stem>_1.png ... <stem>_N.png.
An existing file is never overwritten: the next free <stem>_v2.png, _v3 ... is used.
Every accepted request is appended to logs/spend.jsonl. Never retries automatically.
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from demi_gen import common  # noqa: E402
from demi_gen.prompts import (EP, SpecError, build_prompt, cost_per_image,  # noqa: E402
                              face_ref_files)

TOOL = "gen_image"
_log_lock = threading.Lock()


def _free(p: Path) -> Path:
    """Never overwrite a paid image: if p exists, use <stem>_v2.png, _v3, ..."""
    k = 2
    q = p
    while q.exists() or common.sidecar_path(q).exists():
        q = p.with_name(f"{p.stem}_v{k}{p.suffix}")
        k += 1
    return q


def out_paths(out: Path, n: int) -> list[Path]:
    if n == 1:
        return [_free(out)]
    return [_free(out.with_name(f"{out.stem}_{i}{out.suffix}")) for i in range(1, n + 1)]


def upload_refs(fal_client, s: dict) -> list[dict]:
    from in_flat_test import upload_plate

    refs = [{"label": label, "file": common.rel(path),
             "url": common.upload_cached(fal_client, path)} for label, path in face_ref_files(s)]
    # Plates: in_flat_test.upload_plate (1536 px JPEG), with our own cache, not its results.json.
    cache_file = common.LOGS / "plate_uploads.json"
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {"plate_uploads": {}}
    fresh = {k: v for k, v in cache["plate_uploads"].items()
             if time.time() - v.get("t", 0) < common.UPLOAD_MAX_AGE_S}
    cache["plate_uploads"] = fresh
    for p, _ in s["plates_resolved"]:
        new = p not in cache["plate_uploads"]
        url = upload_plate(fal_client, cache, p)
        if new:
            cache["plate_uploads"][p]["t"] = time.time()
        refs.append({"label": f"plate:{p}", "file": f"assets/locations/flat/plates/{p}",
                     "url": url})
    # Belongings: product-style refs, downscaled to 1024 px JPEG (fewer input tokens).
    for pid, path in s.get("prop_refs", []):
        refs.append({"label": f"prop:{pid}", "file": common.rel(path),
                     "url": common.upload_cached(fal_client, path, max_side=1024)})
    common.LOGS.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(cache, indent=1))
    return refs


def run_one(fal_client, prompt: str, params: dict, refs: list[dict], dest: Path,
            est: float, spec: dict, spec_path: str) -> dict:
    side = {"tool": TOOL, "created": common.now_iso(), "spec_path": spec_path,
            "spec": {k: v for k, v in spec.items()
                     if k not in ("plates_resolved", "props_resolved", "prop_refs")},
            "camera": spec["camera"], "face_visible": spec["face_visible"],
            "endpoint": EP["endpoint"], "params": params, "refs": refs, "seed": None,
            "cost_est": est, "prompt": prompt, "out": common.rel(dest), "status": "error"}
    t0 = time.time()
    try:
        handle = fal_client.submit(EP["endpoint"], arguments={
            "prompt": prompt, "image_urls": [r["url"] for r in refs], **params})
        side["request_id"] = handle.request_id
        with _log_lock:  # log as soon as the queue accepts it
            common.log_spend({"tool": TOOL, "endpoint": EP["endpoint"], "prompt": prompt,
                              "refs": [r["file"] for r in refs], "seed": None,
                              "cost_est": est, "out": common.rel(dest),
                              "request_id": handle.request_id})
        result = handle.get()
        imgs = result.get("images") or []
        if not imgs:
            raise RuntimeError(f"no images in response: {json.dumps(result)[:500]}")
        from bakeoff import save_png

        side.update(save_png(imgs[0]["url"], dest))
        extra = {k: v for k, v in result.items() if k != "images"}
        if extra:
            side["response_meta"] = extra
        side["status"] = "ok"
    except Exception as exc:  # report, never auto-retry
        side["error"] = f"{type(exc).__name__}: {exc}"[:1000]
    side["latency_s"] = round(time.time() - t0, 1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    common.sidecar_path(dest).write_text(json.dumps(side, indent=2))
    return side


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec", help="path to the JSON shot spec")
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--max-spend", type=float, default=1.0,
                    help="refuse if the estimate for this call (all samples) exceeds this (USD)")
    ap.add_argument("--out", help="override the spec's out path")
    ap.add_argument("--dry-run", action="store_true", help="print prompt + estimate, no API calls")
    ns = ap.parse_args()

    spec_path = Path(ns.spec)
    spec = json.loads(spec_path.read_text())
    if ns.out:
        spec["out"] = ns.out
    if not spec.get("out"):
        sys.exit("spec has no 'out' path (or pass --out)")
    if ns.samples < 1:
        sys.exit("--samples must be >= 1")
    try:
        prompt, s = build_prompt(spec)
    except SpecError as e:
        sys.exit(f"bad spec: {e}")
    out = Path(s["out"])
    if not out.is_absolute():
        out = common.ROOT / out
    if out.suffix.lower() != ".png":
        sys.exit("out must be a .png path")
    dests = out_paths(out, ns.samples)
    params = dict(EP["params"])
    if s.get("image_size"):
        params["image_size"] = s["image_size"]

    per = cost_per_image(s)
    total = round(per * ns.samples, 3)
    faces = face_ref_files(s)
    refs_desc = [f"{i + 1}={lbl}" for i, (lbl, _) in enumerate(faces)] + \
        [f"{i + 1 + len(faces)}=plate:{p}" for i, (p, _) in enumerate(s["plates_resolved"])]
    n0 = len(faces) + len(s["plates_resolved"])
    refs_desc += [f"{n0 + i + 1}=prop:{pid} ({common.rel(path)})"
                  for i, (pid, path) in enumerate(s.get("prop_refs", []))]
    print(f"endpoint {EP['endpoint']} params {json.dumps(params)}")
    print(f"refs: {', '.join(refs_desc)}")
    print(f"est ${per:.3f}/image x {ns.samples} = ${total:.3f}; cap ${ns.max_spend:.2f}"
          f"{'  (WOULD BE REFUSED)' if total > ns.max_spend else ''}")
    print(f"out: {', '.join(common.rel(d) for d in dests)}")
    if ns.dry_run:
        print(f"\n=== prompt ({len(prompt)} chars) ===\n{prompt}")
        return 0
    common.check_cap(total, ns.max_spend, f"{TOOL} x{ns.samples}")

    common.ensure_fal_key()
    import fal_client

    refs = upload_refs(fal_client, s)
    with ThreadPoolExecutor(max_workers=min(4, ns.samples)) as pool:
        futs = [pool.submit(run_one, fal_client, prompt, params, refs, d, per, s, str(spec_path))
                for d in dests]
        sides = [f.result() for f in futs]
    bad = 0
    for side in sides:
        print(f"[{side['status']}] {side['out']} request {side.get('request_id')} "
              f"{side.get('latency_s')}s {side.get('error', '')}")
        bad += side["status"] != "ok"
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
