#!/usr/bin/env python3
"""Reference images for Demi's belongings (assets/belongings/): free PIL crops from the approved
plates/images, Nano Banana 2.1 clean renders of the most frequent items, and the contact sheet.

Usage (from repo root; the fal key is read from FAL_KEY / FAL_API_KEY or .env, never printed):
    uv run --with pillow python tools/belongings_refs.py crops
    uv run --with fal-client --with pillow python tools/belongings_refs.py render JOB [JOB ...] \
        [--budget 0.75] [--dry-run]
    uv run --with pillow python tools/belongings_refs.py sheet

render: one google/nano-banana-2.1/edit call per job, input = the job's crop(s). Never retries,
never overwrites (next free _v2, _v3 ...). Refuses if (spend already logged by this tool +
this call's estimate) would exceed --budget. Every accepted call goes to logs/spend.jsonl.
The render is NOT added to assets/belongings/belongings.json automatically: review it at full
resolution against the crop and the written canon first, then list it there by hand.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from demi_gen import common  # noqa: E402

TOOL = "belongings_refs"
ROOT = common.ROOT
BEL = ROOT / "assets" / "belongings"
REFS = BEL / "refs"
PL = "assets/locations/flat/plates/"
S04, S01, S03 = PL + "studio/studio_04_desk-pov.png", PL + "studio/studio_01_doorway.png", \
    PL + "studio/studio_03_chair-selfie.png"
H03 = PL + "hallway/hallway_03_hooks-bike.png"
IFT = "assets/generated/in_flat_test/"
DAY1 = "posts/drafts/2026-12-03-day-one/"
PARK = "assets/generated/gen_image/park_walk.png"

# (output name in refs/, source image, crop box in source pixels (l, t, r, b)).
# Tight on the object with a little context. Upscaled (LANCZOS) to >= 768 px long side.
# The day-1 studio draft's controller is NOT cropped: it shows a different pad layout.
CROPS = [
    ("pad-controller__crop_studio04.jpg", S04, (930, 1195, 1430, 1500)),
    ("laptop__crop_studio04-open.jpg", S04, (800, 880, 1335, 1310)),
    ("laptop__crop_day1-closed.jpg", DAY1 + "01_studio_closed.png", (160, 895, 385, 1045)),
    ("speakers__crop_studio04-left.jpg", S04, (270, 965, 640, 1425)),
    ("speakers__crop_studio04-right.jpg", S04, (1375, 905, 1640, 1250)),
    ("audio-interface__crop_studio04.jpg", S04, (610, 1195, 890, 1360)),
    ("headphones__crop_studio04.jpg", S04, (1395, 1205, 1680, 1385)),
    ("headphones__crop_day1-chair.jpg", DAY1 + "01_studio_closed.png", (900, 940, 1070, 1180)),
    ("desk-lamp__crop_studio04.jpg", S04, (1530, 500, 1800, 1235)),
    ("desk-lamp__crop_day1-on.jpg", DAY1 + "01_studio_closed.png", (340, 530, 600, 960)),
    ("mug__crop_studio04.jpg", S04, (700, 1295, 920, 1540)),
    ("mug__crop_day1-tea.jpg", DAY1 + "01_studio_closed.png", (330, 1045, 460, 1180)),
    ("phone__crop_s3-mirror-back.jpg", IFT + "s3_bedroom_mirror.png", (640, 470, 845, 775)),
    ("phone__crop_day1-mirror-back.jpg", DAY1 + "02_mirror.png", (745, 385, 925, 640)),
    ("hoodie-black__crop_day1-mirror.jpg", DAY1 + "02_mirror.png", (440, 520, 1100, 1300)),
    ("hoodie-black__crop_s5-hallway.jpg", IFT + "s5_hallway_coat.png", (270, 420, 900, 1000)),
    ("hoodie-black__crop_s1-sofa.jpg", IFT + "s1_living_sofa_selfie.png", (0, 1150, 1536, 2048)),
    ("knit-black__crop_s4-kitchen.jpg", IFT + "s4_kitchen_coffee.png", (40, 980, 850, 2048)),  # no mug
    ("knit-black__crop_s3-mirror.jpg", IFT + "s3_bedroom_mirror.png", (230, 740, 970, 1650)),
    ("coat-black__crop_park.jpg", PARK, (0, 1080, 690, 2048)),  # sleeve + lapel, no scarf
    ("joggers-black__crop_day1-mirror.jpg", DAY1 + "02_mirror.png", (450, 1230, 1030, 2048)),
    ("socks-grey__crop_day1-mirror.jpg", DAY1 + "02_mirror.png", (530, 1840, 850, 2048)),
    ("bike__crop_hallway03.jpg", H03, (1060, 1060, 1700, 2365)),
    ("bike__crop_s5-hallway.jpg", IFT + "s5_hallway_coat.png", (900, 790, 1460, 1890)),
    ("bag__crop_hallway03-tote.jpg", H03, (560, 560, 770, 1010)),
    ("airer__crop_studio03.jpg", S03, (590, 1010, 1020, 1800)),
    ("boxes__crop_studio03.jpg", S03, (590, 1610, 1080, 2235)),
    ("postcard__crop_studio04.jpg", S04, (980, 510, 1320, 775)),
]

MIN_LONG, MAX_LONG = 768, 1600


def do_crops() -> None:
    from PIL import Image

    REFS.mkdir(parents=True, exist_ok=True)
    for name, src, box in CROPS:
        im = Image.open(ROOT / src).convert("RGB").crop(box)
        long = max(im.size)
        target = min(max(long, MIN_LONG), MAX_LONG)
        if target != long:
            k = target / long
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        im.save(REFS / name, quality=93)
        print(f"{name:45s} {im.size[0]}x{im.size[1]}  <- {src} {box}")


# --- clean renders ------------------------------------------------------------------------
EP = "google/nano-banana-2.1/edit"
NB_PARAMS = {"resolution": "2K", "num_images": 1, "output_format": "png",
             "thinking_level": "high", "seed": 31}
COMMON_TAIL = (
    "Plain product-reference photo: the object alone on a plain matte light-grey surface "
    "against a plain light-grey background, soft even daylight from a window, soft natural "
    "shadow, sharp focus, realistic materials, true colours. Keep the design EXACTLY as in the "
    "reference: same shape, same proportions, same colours and materials, same number and "
    "placement of every pad, knob, button, port and detail; do not add, remove or restyle "
    "anything. Absolutely no logos, no brand names, no text, no labels, no numbers, no icons, "
    "no stickers anywhere on the object or the background. It must not resemble any real "
    "branded product. Nothing else in the frame: no hands, no cables unless stated, no props."
)
JOBS = {
    "pad-controller": {
        "inputs": ["pad-controller__crop_studio04.jpg"],
        "aspect_ratio": "4:3",
        "prompt": (
            "Image 1 is a crop of a small black USB pad controller on a desk. Make a clean "
            "reference photo of this same controller, seen from a three-quarter top-down angle "
            "(about 50 degrees), front edge towards the camera. IMPORTANT CORRECTION: the "
            "reference photo wrongly shows 5 columns of pads (20 pads). The real controller has "
            "only 4 columns: remove one whole column so that every row has exactly 4 pads and "
            "there are exactly 4 rows, 16 pads in total, forming a square grid; the 16 pads are "
            "slightly larger and fill the same square area. The design (canon): a thin "
            "matte black rectangular slab, slightly deeper than wide, about 3 cm thick. The "
            "pad grid is EXACTLY 4 x 4 = 16 square pads, four rows of four, evenly spaced and "
            "perfectly aligned, soft off-white/very light grey translucent rubber pads (unlit), "
            "filling the front two-thirds of the top. Above the pads, EXACTLY 9 small black "
            "ribbed knobs with a tiny white indicator line: a straight front row of 6 knobs "
            "spanning the width just above the pads, and a second row of 3 knobs behind the "
            "right-hand half of that row. No other controls: no buttons, no screen, no faders, "
            "no piano keys. One black USB cable leaves the back right edge. Count carefully: "
            "16 pads in a 4x4 grid, 9 knobs (6 + 3). " + COMMON_TAIL),
    },
    # Two plain renders (v1, v2) kept copying the plate's 5x4 = 20 pads despite the prompt. v1 was
    # then corrected locally (refs/_work/pad_find.py + pad_fill.py: OpenCV pad detection, right-hand
    # column filled with the body colour) and this job cleans that 16-pad image up.
    "pad-controller-fix": {
        "inputs": ["_work/pad-controller__v1_local-16pads.png"],
        "out": "pad-controller",
        "aspect_ratio": "4:3",
        "prompt": (
            "Image 1 is a product photo of a small black pad controller with EXACTLY 16 pads in "
            "a 4 x 4 grid and 9 knobs. It was retouched: to the right of the pad grid there are "
            "faint smudges and slightly notched pad edges. Clean it up: make the matte black top "
            "surface to the right of the grid perfectly clean and even, make the four right-hand "
            "pads complete clean squares like the others, and keep the plain empty black area to "
            "the right of the grid. Do NOT add any pads: it stays exactly 4 columns x 4 rows = 16 "
            "pads. Keep the 9 knobs exactly as they are (a row of 6 plus a row of 3 behind the "
            "right part), the cable, the camera angle, the light and the background. "
            + COMMON_TAIL),
    },
    "laptop": {
        "inputs": ["laptop__crop_studio04-open.jpg", "laptop__crop_day1-closed.jpg"],
        "aspect_ratio": "16:9",
        "prompt": (
            "Image 1 shows her laptop open on a stand; image 2 shows the same laptop closed. "
            "Make ONE clean reference photo showing TWO copies of this same laptop side by "
            "side, each on its own identical low silver aluminium laptop stand: on the LEFT "
            "the laptop OPEN at about 110 degrees, three-quarter front view, screen showing a "
            "dark music-production arrangement view with coloured clip blocks and no readable "
            "text; on the RIGHT the laptop CLOSED, three-quarter view showing the plain lid. "
            "The design (canon): a slim generic 14-inch laptop in plain silver-grey brushed "
            "aluminium with rounded corners, black keys, a large trackpad, a thin black screen "
            "bezel. The lid is completely plain metal: NO logo, no emblem, no cut-out, no "
            "sticker. The stand is a simple angled silver aluminium stand with no text. "
            + COMMON_TAIL),
    },
    # laptop v1 was right in shape/colour/stand but its keys carried legible legends (incl.
    # Mac-specific "command"/"option") and the screen had a small logo-like tag: edit v1.
    "laptop-fix": {
        "inputs": ["_rejected/laptop__render.png"],
        "out": "laptop",
        "aspect_ratio": "16:9",
        "prompt": (
            "Image 1 is a product photo of the same laptop shown open (left) and closed (right). "
            "Edit only these things: (1) make EVERY key on the keyboard plain and blank, smooth "
            "black keys with no letters, no symbols, no words and no icons on any key; (2) on "
            "the screen, remove the small orange logo tag in the top-left corner and turn every "
            "bit of small text into soft unreadable grey blocks, keeping the dark music "
            "arrangement view with its coloured clip blocks. Keep everything else exactly as it "
            "is: both laptops, their silver-grey colour, the plain lids, the stands, the camera "
            "angle, the light and the background. " + COMMON_TAIL),
    },
    "headphones": {
        "inputs": ["headphones__crop_studio04.jpg"],
        "aspect_ratio": "4:3",
        "prompt": (
            "Image 1 is a crop of her black over-ear headphones lying on a desk. Make a clean "
            "reference photo of these same headphones lying on their side, three-quarter top "
            "view. The design (canon): closed-back over-ear headphones, all matte black: "
            "large oval ear cups with thick black faux-leather cushions, a padded black "
            "headband, slim black sliders, a thin black cable. No metal accents, no coloured "
            "parts. " + COMMON_TAIL),
    },
    "phone": {
        "inputs": ["phone__crop_s3-mirror-back.jpg", "phone__crop_day1-mirror-back.jpg"],
        "aspect_ratio": "4:3",
        "prompt": (
            "Images 1 and 2 show the back of her phone in mirror selfies. Make ONE clean "
            "reference photo showing TWO copies of this same phone lying flat side by side, "
            "seen straight from above: on the LEFT the BACK of the phone in its case, on the "
            "RIGHT the FRONT with the screen off (plain black glass). The design (canon): an "
            "ordinary generic smartphone, about 15 cm tall, in a thick, plain matte black "
            "silicone case with softly rounded edges and corners. On the back: ONE small round "
            "camera lens opening in the top-left corner and one tiny flash dot beside it, "
            "nothing else; no camera island, no multi-lens bump, no square module, no logo. "
            "On the front: a plain black screen with thin even bezels and a tiny front-camera "
            "dot at the top centre, with the black case rim around it. " + COMMON_TAIL),
    },
    "hoodie-black": {
        "inputs": ["hoodie-black__crop_day1-mirror.jpg", "hoodie-black__crop_s5-hallway.jpg"],
        "aspect_ratio": "3:4",
        "prompt": (
            "Images 1 and 2 show her black hoodie being worn. Make a clean reference photo of "
            "this same hoodie laid flat, seen straight from above, arms folded slightly in. "
            "The design (canon): an oversized plain black cotton fleece pullover hoodie, "
            "slightly faded soft black, dropped shoulders, a lined hood with two flat black "
            "drawcords with black tips, a front kangaroo pocket, ribbed cuffs and hem. No "
            "zip, no print, no embroidery, no tag visible. " + COMMON_TAIL),
    },
}


def est_cost(n_inputs: int) -> float:
    # Same token-billed estimate as tools/plates.py: NB 2.1 at 2K ~ $0.059 out + thinking.
    return round(0.09 + 0.004 * n_inputs, 3)


def spent_by_tool() -> float:
    if not common.SPEND_LOG.exists():
        return 0.0
    tot = 0.0
    for line in common.SPEND_LOG.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("tool") == TOOL and r.get("request_id"):
            tot += float(r.get("cost_est") or 0)
    return round(tot, 3)


def free_path(p: Path) -> Path:
    k, q = 2, p
    while q.exists():
        q = p.with_name(f"{p.stem}_v{k}{p.suffix}")
        k += 1
    return q


def do_render(names: list[str], budget: float, dry: bool) -> int:
    bad = 0
    for name in names:
        job = JOBS[name]
        est = est_cost(len(job["inputs"]))
        already = spent_by_tool()
        dest = free_path(REFS / f"{job.get('out', name)}__render.png")
        print(f"[{name}] est ${est:.3f}; already logged by {TOOL} ${already:.3f}; "
              f"budget ${budget:.2f} -> {common.rel(dest)}")
        if dry:
            print(job["prompt"])
            continue
        if already + est > budget + 1e-9:
            print(f"REFUSED: {name} would exceed the budget", file=sys.stderr)
            return 2
        common.ensure_fal_key()
        import fal_client
        from bakeoff import save_png

        urls = [common.upload_cached(fal_client, REFS / f, max_side=1536) for f in job["inputs"]]
        params = dict(NB_PARAMS, aspect_ratio=job["aspect_ratio"])
        side = {"tool": TOOL, "created": common.now_iso(), "job": name, "endpoint": EP,
                "params": params, "inputs": [f"assets/belongings/refs/{f}" for f in job["inputs"]],
                "prompt": job["prompt"], "cost_est": est, "status": "error"}
        t0 = time.time()
        try:
            h = fal_client.submit(EP, arguments={"prompt": job["prompt"], "image_urls": urls,
                                                 **params})
            side["request_id"] = h.request_id
            common.log_spend({"tool": TOOL, "endpoint": EP, "prompt": job["prompt"],
                              "refs": side["inputs"], "seed": params["seed"], "cost_est": est,
                              "out": common.rel(dest), "request_id": h.request_id})
            res = h.get()
            imgs = res.get("images") or []
            if not imgs:
                raise RuntimeError(f"no images: {json.dumps(res)[:400]}")
            side.update(save_png(imgs[0]["url"], dest))
            side["status"] = "ok"
        except Exception as exc:  # report, never auto-retry
            side["error"] = f"{type(exc).__name__}: {exc}"[:800]
            bad += 1
        side["latency_s"] = round(time.time() - t0, 1)
        dest.with_suffix(".json").write_text(json.dumps(side, indent=2))
        print(f"[{side['status']}] {common.rel(dest)} {side.get('request_id')} "
              f"{side['latency_s']}s {side.get('error', '')}")
    return 1 if bad else 0


# --- contact sheet --------------------------------------------------------------------------
def do_sheet() -> None:
    """One block per item (id header + its refs), flowed left to right; pipeline refs first."""
    from PIL import Image, ImageDraw, ImageFont

    from demi_gen.props import load_belongings

    items = load_belongings()["items"]

    def font(sz):
        for f in ["/System/Library/Fonts/Helvetica.ttc",
                  "/System/Library/Fonts/Supplemental/Arial.ttf"]:
            try:
                return ImageFont.truetype(f, sz)
            except OSError:
                pass
        return ImageFont.load_default()

    W, TH, PAD, HEAD, LAB, MINW = 2600, 320, 18, 44, 44, 230
    fh, fl = font(30), font(16)
    bg, ink, sub = (245, 243, 239), (25, 25, 25), (90, 90, 90)
    blocks = []
    for it in items:
        cells = []
        for r in sorted(it.get("refs", []), key=lambda r: not r.get("pipeline")):
            im = Image.open(ROOT / r["file"]).convert("RGB")
            im = im.resize((max(1, round(im.width * TH / im.height)), TH), Image.LANCZOS)
            cell = Image.new("RGB", (max(im.width, MINW), TH), bg)
            cell.paste(im, ((cell.width - im.width) // 2, 0))
            tag = ("PIPELINE " if r.get("pipeline") else "") + r["kind"]
            src = r.get("source") or Path(r["file"]).stem.split("__")[-1]
            cells.append((cell, tag, src))
        if not cells:
            cells.append((Image.new("RGB", (MINW * 2, TH), (228, 225, 220)), "no reference image",
                          "description only"))
        bw = sum(c.width for c, _, _ in cells) + PAD * (len(cells) - 1)
        b = Image.new("RGB", (max(bw, 300), HEAD + TH + LAB), bg)
        d = ImageDraw.Draw(b)
        d.text((0, 4), it["id"], fill=ink, font=fh)
        x = 0
        for c, tag, src in cells:
            b.paste(c, (x, HEAD))
            d.text((x, HEAD + TH + 4), tag, fill=ink, font=fl)
            d.text((x, HEAD + TH + 23), src[:int(c.width / 8.5)], fill=sub, font=fl)
            x += c.width + PAD
        blocks.append(b)
    rows, line, x = [], [], PAD
    for b in blocks:
        if line and x + b.width + PAD > W:
            rows.append(line)
            line, x = [], PAD
        line.append(b)
        x += b.width + PAD * 3
    rows.append(line)
    title_h = 70
    total = title_h + sum(max(b.height for b in r) + PAD * 2 for r in rows) + PAD
    sheet = Image.new("RGB", (W, total), bg)
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 18), "Demi Lena - belongings (assets/belongings/README.md). PIPELINE = sent by "
           "gen_image.py `props`.", fill=ink, font=font(32))
    y = title_h
    for r in rows:
        x = PAD
        for b in r:
            sheet.paste(b, (x, y))
            x += b.width + PAD * 3
        y += max(b.height for b in r) + PAD * 2
    out = BEL / "contact_sheet.jpg"
    sheet.save(out, quality=88)
    print(common.rel(out), sheet.size)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("crops")
    r = sub.add_parser("render")
    r.add_argument("jobs", nargs="+", choices=sorted(JOBS))
    r.add_argument("--budget", type=float, default=0.75,
                   help="refuse if this tool's logged spend + the call estimate exceeds this")
    r.add_argument("--dry-run", action="store_true")
    sub.add_parser("sheet")
    ns = ap.parse_args()
    if ns.cmd == "crops":
        do_crops()
        return 0
    if ns.cmd == "render":
        return do_render(ns.jobs, ns.budget, ns.dry_run)
    do_sheet()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
