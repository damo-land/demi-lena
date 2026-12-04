#!/usr/bin/env python3
"""Location bible stage 1: empty-room master plates for Demi Lena's flat.

Reuses save_png and the Nano Banana 2.1 endpoint config from tools/bakeoff.py.

Usage (from repo root):
    set -a; . ./.env; set +a
    FAL_KEY="$FAL_API_KEY" uv run --with fal-client --with pillow \
        python tools/plates.py --jobs living_01,bedroom_01 [--seeds 1] [--max-spend 6.5]
    python tools/plates.py --status living_01 approved --attempt 1   # review bookkeeping

Every attempt is saved to plates/<room>/_attempts/<plate>_a<k>.png and logged in
plates/manifest.json. Approving an attempt copies it to plates/<room>/<plate>.png.
The key is read from FAL_KEY / FAL_API_KEY in the environment only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bakeoff import MODELS, save_png  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FLAT = ROOT / "assets" / "locations" / "flat"
SRC = FLAT / "source"
PLATES = FLAT / "plates"
MANIFEST = PLATES / "manifest.json"
CACHE = Path(os.environ.get("PLATES_CACHE", "/tmp/plates_ref_cache"))

NB = MODELS["nano-banana-2.1"]["endpoint"]  # google/nano-banana-2.1/edit
GPT = MODELS["gpt-image-2.6-sunburst"]["endpoint"]


def est_cost(endpoint: str, n_refs: int) -> float:
    # Token-billed estimates (fal pricing page, Dec 2026). NB 2.1 at 2K: ~$0.059 image out,
    # ~$0.002 per input image, plus high-level thinking tokens (~$0.02-0.03). Rounded up.
    if endpoint == NB:
        return round(0.09 + 0.004 * n_refs, 3)
    return round(0.14 + 0.02 * n_refs, 3)


# ---------------------------------------------------------------------------
# Prompt blocks
# ---------------------------------------------------------------------------
NO_TEXT = (
    "No legible text anywhere: no brand names, logos, labels, readable book spines or titles, "
    "signs, posters with words, house numbers, street names or readable screens. Electronics, "
    "appliances, bottles and shoes are plain and unbranded."
)

EMPTY = "The room is empty of people: no person, no hands, no reflection of a person or a phone."

PHONE = (
    "It must look like a plain, real, unedited iPhone photo taken as a quick reference shot: "
    "iPhone main camera (about 24 mm equivalent), handheld, ordinary unstyled framing, true-to-life "
    "colour, natural daylight, iPhone Smart HDR, mild noise in the shadows, real textures (creased "
    "fabric, faint scuffs on skirting, slightly uneven paint). Not a CGI or 3D render, not an "
    "interior-design magazine or estate-agent photo, no ultra-wide or fisheye distortion, no "
    "glossy perfection, no dramatic grading."
)

CANON = (
    "Location canon: her own flat, a renovated two-bedroom flat on the 2nd floor of an older "
    "London red-brick block near Peckham Rye. Modern-ish interiors: white walls, light natural "
    "oak floorboards, plain white skirting, white-painted timber sash windows (upper and lower "
    "sash with slim glazing bars), simple stylish but affordable furniture (a mix of light wood, "
    "black metal and white). Lived-in but clean and tidy: only small everyday details like a "
    "mug, a cable, a hoodie, a plant. Never run-down: no mould, no peeling paint, no grime, no "
    "clutter piles. Through any window: leafy trees and older red-brick buildings with white "
    "window frames, softly out of focus, nothing legible, no cars in focus. No musical "
    "instruments of any kind anywhere: no guitar, no piano, no keyboard or MIDI keyboard, no "
    "synth with keys. Her only music gear is a laptop, over-ear headphones, a small unbranded "
    "pad-and-knob controller (a grid of pads plus knobs, no piano keys), an audio interface, two "
    "small speakers, cables and a desk lamp, in her spare second bedroom (not a treated studio: "
    "no acoustic panels, no bass traps, no foam on the walls)."
)

STYLE_REFS = (
    "Images {refs} show the living room of this same flat. Use them only as the style and "
    "material reference: the same white walls, white sash windows, natural daylight, warm "
    "colour, plants, the same mix of light wood and black furniture, and the same real-photo "
    "camera look. Do not copy their furniture layout or room shape."
)

KEEP = (
    "Edit image 1 with minimal changes. Keep everything else exactly as it is: the same camera "
    "position, lens, framing, perspective and crop, the same room geometry, walls, windows, "
    "curtains, furniture and furniture positions, plants, rug, floor, light direction, shadows "
    "and colours. Do not tidy, restyle or re-render the room. Change only the following:"
)

ANGLE = (
    "Images {refs} are approved reference photos of this exact room in her flat. Create a new "
    "photo of the SAME room from a different camera position. Everything that is visible in the "
    "references must stay identical: wall colours, windows and their position, the floor, every "
    "piece of furniture and its position, plants, artworks, props and the light. Anything the "
    "references do not show must be plain and simple and must fit the canon below; do not "
    "invent extra windows, doors or large furniture beyond what is described."
)

L_ITEMS_COMMON = (
    "a pair of plain black over-ear headphones lying on the sofa seat cushion next to the "
    "right-hand armrest; a second mug, a plain matt off-white ceramic mug, on the coffee table "
    "beside the existing grey mug; and a thin white phone charging cable lying loosely across the "
    "coffee table, one end trailing over the table edge towards the floor."
)

L_CLEAN_COMMON = (
    "Remove any logo from the closed laptop on the coffee table (plain silver lid). Replace the "
    "small orange rugged external drive on the coffee table with a plain dark-grey one with no "
    "markings."
)

# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------
# refs: list of paths relative to repo root; image 1 is the image to edit (for edits).
# "@<plate_id>" means the approved file of that plate.
JOBS: dict[str, dict] = {
    "living_01_dining-sofa-window": {
        "room": "living", "aspect": "3:2",
        "refs": ["assets/locations/flat/source/pexels-4931412.jpg"],
        "prompt": "\n".join([
            KEEP,
            "1. Artwork: replace the picture inside every frame with different, original, generic "
            "prints. Keep each frame, its size, mat and position exactly. The five frames hung on "
            "the wall above the sofa, from left to right: a single continuous-line drawing of an "
            "open hand in thin black ink; a loose abstract of overlapping soft terracotta and "
            "sage-green brush washes; a minimal pencil contour of two leaves; a small abstract "
            "with an off-centre ochre circle over a pale blue block; and (on the right-hand wall "
            "by the window) a simple geometric print of navy and blush triangles. The three frames "
            "leaning on the sofa back: a charcoal ink brushstroke; a few loose concentric pencil "
            "rings; a tiny grid of muted coloured squares. No signatures, no text.",
            "2. The dining table: replace the passport, the printed cards and the blue key tag "
            "with plain unprinted items (a plain dark notebook, a set of keys on a plain ring); "
            "remove the disposable face mask and the plastic bag. Keep the phone, the plant and "
            "the placemats.",
            "3. " + L_CLEAN_COMMON,
            "4. Add a few of her things: " + L_ITEMS_COMMON,
            "5. The view through the left window: keep the red-brick building and the trees as "
            "they are, but make sure nothing outside is legible: no signs, no house numbers.",
            NO_TEXT, EMPTY,
        ]),
    },
    "living_02_window-desk-sofa": {
        "room": "living", "aspect": "3:2",
        "refs": ["assets/locations/flat/source/pexels-4931413.jpg", "@living_01_dining-sofa-window"],
        "prompt": "\n".join([
            KEEP,
            "Image 2 is an already-edited photo of the same living room from another angle. Image 1 "
            "and image 2 must match each other exactly wherever they show the same things.",
            "1. Artwork: the frames on the left wall above the sofa and the frames leaning on the "
            "sofa back in image 1 are the same physical frames as in image 2. Give each one exactly "
            "the same new artwork it has in image 2 (line drawing of a hand, terracotta and sage "
            "washes, pencil leaves, ochre circle over blue, charcoal brushstroke, pencil rings, "
            "grid of small squares). Keep frames, sizes and positions exactly.",
            "2. The whiteboard on the right: wipe the existing maths completely and replace it with "
            "different loose handwritten marker notes in black, blue and a little red, like a "
            "music-tech brainstorm: a small signal-flow diagram of four boxes joined by arrows "
            "with one feedback arrow looping back; two or three short scribbled equations; a "
            "rough sketched waveform; and the note \"kick ↔ sidechain?\" written by hand and "
            "circled. Messy, quick, real handwriting, partly smudged. Remove the blue box sitting "
            "on top of the whiteboard (leave bare white wall). The two erasers are plain with no "
            "printing.",
            "3. " + L_CLEAN_COMMON,
            "4. Add the same items as in image 2, in the same places: " + L_ITEMS_COMMON +
            " Also drape a plain mid-grey hoodie over the back of the black mesh desk chair on the "
            "right.",
            "5. Keep the trees outside the window; nothing outside is legible.",
            NO_TEXT, EMPTY,
        ]),
    },
    "bedroom_01_wardrobe-mirror": {
        "room": "bedroom", "aspect": "2:3",
        "refs": ["assets/locations/flat/source/pexels-19827231.jpg",
                 "assets/locations/flat/source/pexels-4931413.jpg"],
        "prompt": "\n".join([
            KEEP,
            "1. The window that is seen reflected in the mirrored wardrobe doors: replace the modern "
            "white casement window with a traditional white-painted timber sash window like the "
            "one in image 2 (an upper and a lower sash, slim glazing bars, a white sill). Through "
            "it, instead of the yellow building, show leafy green trees and an older red-brick "
            "building with white window frames, nothing legible. The window stays in the same "
            "place and size within the reflection.",
            "2. Light: warm it slightly to match image 2: soft, warm natural morning daylight, a "
            "touch warmer white balance, gentle real shadows. Still bright, but less clinical "
            "than an estate-agent photo.",
            "3. Lived-in details: the white duvet slightly rumpled and pulled back a little on the "
            "pillow side, with natural creases, the pillows a bit uneven; a plain grey hoodie "
            "tossed on the bed; on the bedside table by the pillows, a phone lying face down "
            "plugged into a white charging cable, a clear glass of water, and a paperback book "
            "with a plain cover and no readable title. The reflection in the mirror shows the same "
            "rumpled duvet and the same items consistently.",
            "4. Keep the mirrored wardrobe (three mirror doors), the white shelving tower, the "
            "geometric black wire pendant light, the bed and the bedside tables exactly as they "
            "are.",
            "Image 2 is only a reference for the sash window style and the warm light; take "
            "nothing else from it.",
            NO_TEXT, EMPTY,
        ]),
    },
}

# ---------------------------------------------------------------------------
# Generated rooms (masters) and phone-height angles are appended below once the
# living-room plates are approved (see add_stage2_jobs()).
# ---------------------------------------------------------------------------
STAGE2_FILE = Path(__file__).resolve().parent / "plates_jobs.json"


def load_jobs() -> dict:
    jobs = dict(JOBS)
    if STAGE2_FILE.exists():
        for k, v in json.loads(STAGE2_FILE.read_text()).items():
            v = dict(v)
            v["prompt"] = expand(v["prompt"])
            v["job_id"] = k
            jobs[k] = v
    return jobs


BLOCKS = {"NO_TEXT": NO_TEXT, "EMPTY": EMPTY, "PHONE": PHONE, "CANON": CANON}


def expand(prompt) -> str:
    parts = prompt if isinstance(prompt, list) else [prompt]
    out = []
    for p in parts:
        if p in BLOCKS:
            out.append(BLOCKS[p])
        elif p.startswith("STYLE_REFS:"):
            out.append(STYLE_REFS.format(refs=p.split(":", 1)[1]))
        elif p.startswith("ANGLE:"):
            out.append(ANGLE.format(refs=p.split(":", 1)[1]))
        else:
            out.append(p)
    return "\n\n".join(out)


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------
def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text())
    return {"uploads": {}, "plates": {}}


def save_manifest(m: dict) -> None:
    m["total_est_spend"] = round(spent(m), 3)
    PLATES.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False))


def spent(m: dict) -> float:
    # Anything that came back or was accepted by the queue (has a request_id) may be billed.
    return sum(a["est_cost"] for p in m["plates"].values() for a in p["attempts"]
               if a.get("status") != "error" or a.get("request_id"))


def resolve_ref(m: dict, ref: str) -> Path:
    if ref.startswith("@"):
        p = m["plates"].get(ref[1:], {})
        if p.get("status") != "approved":
            raise SystemExit(f"ref {ref} is not approved yet")
        return ROOT / p["file"]
    return ROOT / ref


def upload(fal_client, m: dict, path: Path) -> str:
    from PIL import Image

    digest = hashlib.sha1(path.read_bytes()).hexdigest()[:16]
    hit = m["uploads"].get(digest)
    if hit:
        return hit["url"]
    img = Image.open(path).convert("RGB")
    img.thumbnail((2560, 2560))
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{digest}.jpg"
    img.save(tmp, quality=93)
    url = fal_client.upload_file(str(tmp))
    m["uploads"][digest] = {"file": str(path.relative_to(ROOT)), "url": url}
    return url


def run_attempt(fal_client, job_id: str, job: dict, urls: list[str], ref_names: list[str],
                k: int, seed: int) -> dict:
    endpoint = job.get("endpoint", NB)
    room = job["room"]
    dest = PLATES / room / "_attempts" / f"{job_id}_a{k}.png"
    if endpoint == NB:
        params = {"aspect_ratio": job["aspect"], "resolution": "2K", "num_images": 1,
                  "output_format": "png", "thinking_level": "high", "seed": seed}
    else:
        params = {"image_size": job.get("image_size", "auto"), "quality": "high",
                  "num_images": 1, "output_format": "png"}
    rec = {"attempt": k, "job": job.get("job_id", job_id), "endpoint": endpoint, "refs": ref_names, "prompt": job["prompt"],
           "params": params, "seed": seed if endpoint == NB else None,
           "est_cost": est_cost(endpoint, len(urls)), "status": "error"}
    t0 = time.time()
    try:
        handle = fal_client.submit(endpoint, arguments={"prompt": job["prompt"],
                                                        "image_urls": urls, **params})
        rec["request_id"] = handle.request_id
        result = handle.get()
        images = result.get("images") or []
        if not images:
            raise RuntimeError(f"no images in response: {json.dumps(result)[:400]}")
        rec.update(save_png(images[0]["url"], dest))
        rec["file"] = str(dest.relative_to(ROOT))
        if result.get("seed") is not None:
            rec["seed"] = result["seed"]
        rec["status"] = "pending_review"
    except Exception as exc:  # report, don't retry
        rec["error"] = f"{type(exc).__name__}: {exc}"[:800]
    rec["latency_s"] = round(time.time() - t0, 1)
    return rec


def cmd_generate(ns) -> int:
    jobs = load_jobs()
    ids = ns.jobs.split(",")
    for i in ids:
        if i not in jobs:
            sys.exit(f"unknown job {i}")
    m = load_manifest()
    planned = [(i, s) for i in ids for s in range(ns.seeds)]
    batch = sum(est_cost(jobs[i].get("endpoint", NB), len(jobs[i]["refs"])) for i, _ in planned)
    already = spent(m)
    print(f"spent so far (est): ${already:.3f}; this batch (est): ${batch:.3f}; "
          f"cap ${ns.max_spend:.2f}")
    if already + batch > ns.max_spend:
        sys.exit("batch would exceed spend cap; aborting")

    if not os.environ.get("FAL_KEY"):
        if os.environ.get("FAL_API_KEY"):
            os.environ["FAL_KEY"] = os.environ["FAL_API_KEY"]
        else:
            sys.exit("FAL_KEY / FAL_API_KEY not set")
    import fal_client

    work = []
    for i, s in planned:
        job = jobs[i]
        pid = job.get("plate", i)  # "<plate>#fix" style job ids write to the base plate
        paths = [resolve_ref(m, r) for r in job["refs"]]
        urls = [upload(fal_client, m, p) for p in paths]
        plate = m["plates"].setdefault(pid, {"room": job["room"], "status": "pending",
                                             "file": None, "attempts": []})
        k = len(plate["attempts"]) + 1 + sum(1 for w in work if w[0] == pid)
        seed = int(hashlib.sha1(f"{pid}:{k}".encode()).hexdigest()[:6], 16) % 100000
        work.append((pid, job, urls, [str(p.relative_to(ROOT)) for p in paths], k, seed))
    save_manifest(m)

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(run_attempt, fal_client, *w) for w in work]
        for (i, *_), f in zip(work, futs):
            rec = f.result()
            # Re-read before writing so a concurrent run's records are not overwritten.
            fresh = load_manifest()
            fresh["uploads"].update(m["uploads"])
            fresh["plates"].setdefault(i, {k: v for k, v in m["plates"][i].items()
                                           if k != "attempts"} | {"attempts": []})
            fresh["plates"][i]["attempts"].append(rec)
            m = fresh
            save_manifest(m)
            print(f"[{rec['status']}] {i} a{rec['attempt']} {rec.get('latency_s')}s "
                  f"{rec.get('file') or rec.get('error')}", flush=True)
    print(f"total est spend: ${spent(m):.3f}")
    return 0


def cmd_status(ns) -> int:
    m = load_manifest()
    plate = m["plates"][ns.plate]
    att = next(a for a in plate["attempts"] if a["attempt"] == ns.attempt)
    att["status"] = ns.status
    if ns.note:
        att["review"] = ns.note
    final = PLATES / plate["room"] / f"{ns.plate}.png"
    if ns.status == "approved":
        for a in plate["attempts"]:
            if a is not att and a["status"] == "approved":
                a["status"] = "superseded"
        shutil.copyfile(ROOT / att["file"], final)
        plate.update(status="approved", file=str(final.relative_to(ROOT)),
                     approved_attempt=ns.attempt)
    elif plate.get("approved_attempt") == ns.attempt:
        final.unlink(missing_ok=True)
        plate.update(status="rejected", file=None, approved_attempt=None)
    elif plate["status"] != "approved":
        plate["status"] = "rejected" if all(
            a["status"] in ("rejected", "error") for a in plate["attempts"]) else "pending"
    save_manifest(m)
    print(f"{ns.plate} a{ns.attempt} -> {ns.status}; plate status {plate['status']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", help="comma list of plate ids to generate")
    ap.add_argument("--seeds", type=int, default=1, help="attempts per job in this batch")
    ap.add_argument("--max-spend", type=float, default=6.5)
    ap.add_argument("--status", nargs=2, metavar=("PLATE", "STATUS"))
    ap.add_argument("--attempt", type=int)
    ap.add_argument("--note", default="")
    ap.add_argument("--list", action="store_true")
    ns = ap.parse_args()
    if ns.status:
        ns.plate, ns.status = ns.status
        return cmd_status(ns)
    if ns.list:
        m = load_manifest()
        for k, p in m["plates"].items():
            print(k, p["status"], [(a["attempt"], a["status"]) for a in p["attempts"]])
        print(f"est spend ${spent(m):.3f}")
        return 0
    return cmd_generate(ns)


if __name__ == "__main__":
    raise SystemExit(main())
