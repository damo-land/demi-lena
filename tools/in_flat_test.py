#!/usr/bin/env python3
"""In-flat test: the round-3 winning character recipe (S5b, GPT-2.5 Sunburst + 3 face refs)
placed into her flat using approved location plates as room references.

Reuses the prompt blocks, endpoint config, face-ref uploads and save_png from tools/bakeoff.py.

Usage (from repo root):
    set -a; . ./.env; set +a
    FAL_KEY="$FAL_API_KEY" uv run --with fal-client --with pillow \
        python tools/in_flat_test.py --shots all --dry-run
    ... --shots all --max-spend 3.5
    ... --shots s2_studio_night --reroll --max-spend 3.5     (keeps attempt 1 as <shot>_a1.png)

Image order sent to the model: 1-3 = face refs (portrait, snap_a_crop, snap_d_crop), then the
room plates as images 4, 5 (, 6). Outputs: assets/generated/in_flat_test/<shot>.png + results.json.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bakeoff import (R2_ENDPOINTS, R2_GPT_IDENTITY_3, R2_GPT_PHONE, R3_ANCHORS,  # noqa: E402
                     R3_DEGLAM, R3_HOME, R3_NO_INSTRUMENTS, R3_RESULTS, save_png)

ROOT = Path(__file__).resolve().parents[1]
PLATES = ROOT / "assets" / "locations" / "flat" / "plates"
OUT = ROOT / "assets" / "generated" / "in_flat_test"
RESULTS = OUT / "results.json"
CACHE = Path(os.environ.get("IN_FLAT_CACHE", "/tmp/in_flat_plate_cache"))

EP = R2_ENDPOINTS["gpt25"]  # openai/gpt-image-2.5/sunburst/edit, 1536x2048, high, png
FACE_REFS = ["portrait", "snap_a", "snap_d"]


def est_cost(n_images: int) -> float:
    # round 3: $0.10 base + $0.03 for 2 extra refs. Plates are larger images (more input
    # tokens), so budget ~$0.02 per plate on top. Token billed; this is an estimate.
    return round(0.13 + 0.02 * (n_images - 3), 3)


# --- identity block: round-3 text with the "location is new" clause redirected to the plates
_OLD_LOC = "Everything else is new: clothing, location, lighting, pose, expression and camera."
assert _OLD_LOC in R2_GPT_IDENTITY_3


def identity_block(n_plates: int) -> str:
    plate_ids = ", ".join(str(4 + i) for i in range(n_plates))
    return R2_GPT_IDENTITY_3.replace(
        _OLD_LOC,
        "Clothing, lighting, pose, expression and camera are new. The location is NOT new: it "
        f"is her real room, shown in image{'s' if n_plates > 1 else ''} {plate_ids}.")


def room_block(shot: dict) -> str:
    n = len(shot["plates"])
    ids = [str(4 + i) for i in range(n)]
    roles = "\n".join(f"- Image {ids[i]} ({p}): {role}" for i, (p, role) in
                      enumerate(zip(shot["plates"], shot["plate_roles"])))
    return (
        f"ROOM REFERENCES: image{'s' if n > 1 else ''} {', '.join(ids)} "
        f"{'are photos' if n > 1 else 'is a photo'} of her actual {shot['room_name']}, empty, "
        "taken in daylight. They are location references only (no person in them, take nothing "
        "about her from them). Put her into exactly this room and reproduce it faithfully: the "
        "same furniture and the same furniture positions, the same layout, the same window, the "
        "same wall, floor and fabric colours, the same objects. Do not add, remove, move, "
        "restyle or recolour furniture, and do not invent extra furniture. The plates show the "
        "room's contents, not the framing: use the camera position described below.\n"
        f"{roles}\n"
        f"Fixed room description (canon): {shot['room_fixed']}\n"
        f"These must be visible and match the references: {shot['anchors']}."
    )


_OLD_HAIR = "auburn/copper hair in two loose plaits with flyaway strands"
_OLD_SKIN = "rested skin, no under-eye bags, no dark circles, no deep lines,"
assert _OLD_HAIR in R3_ANCHORS and _OLD_SKIN in R3_ANCHORS


def anchors_block(shot: dict) -> str:
    a = R3_ANCHORS.replace(_OLD_HAIR, shot["hair"])
    if shot.get("tired"):
        a = a.replace(_OLD_SKIN, "young skin with no bags and no deep lines (her tiredness shows "
                                 "only in posture, heavy-ish gaze and messy hair, not in her skin),")
    return a


PROPORTIONS = (
    "Real-world scale and physics: every object has its true real-world size relative to her "
    "body. A 13-14 inch laptop's open lid is about 21 cm tall, about the length of her hand plus "
    "wrist; when she sits close to it the top of the lid is at most at her chin level, never at "
    "or above her eyes, and about as tall as one of the small monitor speakers. A phone is the "
    "size of her hand. Hands have five fingers and rest naturally on the objects they touch."
)

# Canon 2026-12-03 (rev 2 prompts): height and handedness.
BODY = (
    "Her body: she is 171 cm tall and right-handed. Scale: a UK interior door is about 198 cm, "
    "so its top is about 27 cm above her head; a kitchen worktop is about 90 cm, around her hip "
    "height; a desk is about 73 cm, below her elbows when she sits. Her right hand does the "
    "dominant tasks (trackpad, knobs, mug, pen). A front-camera selfie is saved unmirrored, so "
    "her phone arm (right arm) appears on the LEFT side of the image. In a mirror selfie the "
    "phone is in her right hand and appears on the RIGHT side of the image."
)

# Fixed room descriptions, word for word from assets/locations/flat/README.md (rule 7).
FIXED = {
    "living": (
        "Two white sash windows with sheer patterned curtains and strings of small globe lights. "
        "A beige three-seat sofa against the south wall, with navy and two red embroidered "
        "floral cushions. Five black frames above the sofa: a line-drawn hand, terracotta and "
        "sage washes (large), pencil leaves, and an ochre circle over a blue block. A navy and "
        "blush triangles print hangs on the pier beside window B. Three frames leaning on the "
        "sofa back: a charcoal brushstroke, pencil rings, and a grid of small squares. A tall "
        "palm in a woven basket in the south-west corner, and stacked bentwood stools at the "
        "west end of the sofa. Wooden coffee table on a blue rug."
    ),
    "studio": (
        "A white sash window on the west wall with a sheer curtain, a radiator below, and a view "
        "of trees and red-brick backs. A desk along the south wall: light-oak top, black metal "
        "legs. On it: two small black speakers on grey foam pads; the laptop on a stand; a black "
        "audio interface; the pad-and-knob controller; a black clamp anglepoise lamp; a power "
        "strip and cables underneath. Plain white walls. The only thing on them is one small "
        "unframed postcard (a soft blue and pale-orange abstract with mountains and a sun, no "
        "text), taped up with masking tape on the wall above the desk, above the laptop. A low "
        "white shelf on the north wall with a few books, a pilea plant, a folded blanket and "
        "slippers. Spare-room things in the corner between the radiator and the window end of "
        "the shelf: a white metal clothes airer, folded flat and leaning against the window wall, "
        "and two plain brown cardboard boxes stacked in front of it, closed with tape, with no "
        "print. A black mesh office chair on a small pale rug."
    ),
    "bedroom": (
        "A three-door mirrored wardrobe along the west wall, used for mirror selfies. A narrow "
        "white open shelving tower to the right of the wardrobe. A black geometric wire pendant "
        "with an exposed bulb. A double bed with no headboard: pillows (beige and cream) rest "
        "against the plain north wall. A light-wood bedside table between the bed and the "
        "shelving corner, with a cage-bulb lamp (gold cap), a black alarm clock and a cutting in "
        "a glass. A white sash window on the east wall with a roller blind. Light oak floor."
    ),
    "kitchen": (
        "A small U-shaped galley. Matt sage-green flat-front cabinets with steel bar handles, an "
        "oak-effect worktop and white rectangular tiles. An inset stainless sink with a chrome "
        "mixer under the east sash window, with a herb pot and a small plant on the sill. A "
        "black four-zone ceramic hob, a stainless chimney hood and a built-in oven. White UK "
        "flat-plate switched double sockets (three-pin). Light oak floor with a striped runner."
    ),
    "hallway": (
        "A narrow north-south hall, about 1.1 m wide and 5.4 m long, with light oak boards. A "
        "white six-panel front door at the north end, with a coir mat. Four black coat hooks on "
        "the wall beside the front door, and a light-wood two-tier shoe rack below them. A "
        "dark-green steel commuter bike with mudguards, no decals, leaning on the east wall near "
        "the front door. A slim white radiator, and ceiling downlights with a smoke alarm. White "
        "panelled doors."
    ),
}

NIGHT_STUDIO = (
    "It is night: the reference photos are daylight, but relight the same room for night. Room "
    "lights off; the only light is the warm bulb of the black anglepoise desk lamp and the cool "
    "glow of the laptop screen on her face. The walls fall into shadow; the window is "
    "a dark blue-black rectangle with the sheer curtain faintly visible. iPhone night-mode noise."
)

SHOTS = {
    "s1_living_sofa_selfie": {
        "plates": ["living/living_05_window-corner.png", "living/living_02_window-desk-sofa.png",
                   "living/living_03_sofa-view.png"],
        "plate_roles": [
            "the wall BEHIND her: the sofa, the black frames above and leaning on it, the palm, "
            "the window with sheers. This is the background of the selfie.",
            "the same sofa corner and window from another angle, for the sofa, cushions and "
            "window details. Also background.",
            "the view FROM the sofa (desk, door, sideboard). This is what is IN FRONT of her, "
            "behind the phone: it must NOT appear in the background of the selfie.",
        ],
        "room_name": "living room",
        "room_fixed": FIXED["living"],
        "anchors": ("the beige sofa with navy and red embroidered floral cushions, the black "
                    "frames on the wall and leaning on the sofa back, the tall palm in a woven "
                    "basket, the sash window with sheer curtains and globe string lights"),
        "hair": "auburn/copper hair in two loose plaits with flyaway strands",
        "scene": (
            "Front-camera iPhone selfie held at arm's length, morning. She sits on the beige "
            "sofa, leaning back into the cushions; behind her, the art wall, the leaning frames "
            "and the palm corner exactly as in images 4 and 5. Low morning sun throws a few "
            "crisp patches of light across the cushions. She wears an oversized plain black "
            "hoodie, hair in loose, slightly messy plaits with flyaways. The phone is held at "
            "her eye level, straight on, not above her. Neutral, slightly sleepy expression; her "
            "eyes are on the phone screen just below the lens. Slight wide-angle front-camera "
            "distortion, her arm partly in frame."
        ),
    },
    "s2_studio_night": {
        "plates": ["studio/studio_02_desk-side.png", "studio/studio_04_desk-pov.png"],
        "plate_roles": [
            "the master view and the camera position: seen from near the door, desk along the "
            "left wall, window ahead.",
            "close-up of the desk set-up: speakers on foam pads, laptop on a stand, audio "
            "interface, the 4x4 pad controller, the anglepoise lamp. Match this gear exactly.",
        ],
        "room_name": "studio (her spare second bedroom, which has a desk in it; NO bed; a plain spare room, not a treated studio)",
        "room_fixed": FIXED["studio"],
        "anchors": ("the light-oak desk with black legs, the plain white wall above it with "
                    "the small taped postcard, the two small black speakers on grey foam pads, "
                    "the laptop on its stand, the 4x4 pad controller, the black anglepoise lamp, "
                    "the sash window, the black mesh chair"),
        "hair": "auburn/copper hair pulled back in a loose low ponytail with flyaway strands",
        "scene": (
            "Shot from a phone propped on a ledge near the door at about head height, the same "
            "viewpoint as image 4 but a little closer: static, slightly tilted, showing her from "
            "the side and slightly behind (three-quarter side view) at the desk, with the desk "
            "wall and the window in frame. She sits in the black mesh chair, her RIGHT "
            "hand on the pad controller's knobs and her left hand resting on the desk by the laptop, looking at the laptop "
            "screen (a dark music arrangement view, nothing readable). The laptop on its stand "
            "is small next to her: the top of its lid is below her chin. Headphones around her "
            "neck. She wears a loose, oversized black T-shirt. Neutral, focused expression. "
            + NIGHT_STUDIO
        ),
    },
    "s3_bedroom_mirror": {
        "plates": ["bedroom/bedroom_03_mirror-front.png", "bedroom/bedroom_01_wardrobe-mirror.png"],
        "plate_roles": [
            "straight-on view of the mirrored wardrobe: the mirror reflects the bed, the bedside "
            "table and the window behind the photographer. This is the composition of the mirror "
            "selfie.",
            "the master view of the room: wardrobe, bed, pendant, bedside table. Use it for the "
            "true look of the bed, bedding and furniture.",
        ],
        "room_name": "bedroom",
        "room_fixed": FIXED["bedroom"],
        "anchors": ("the mirrored wardrobe doors (her reflection is in them), the reflected "
                    "double bed with no headboard and white rumpled bedding, the reflected "
                    "light-wood bedside table, the reflected white sash window, the black "
                    "geometric wire pendant, the light oak floor"),
        "hair": "auburn/copper hair worn loose and relaxed, slightly wavy from old plaits, "
                "with flyaway strands",
        "scene": (
            "Mirror selfie in the mirrored wardrobe, overcast daylight. We see her reflection "
            "standing in front of the wardrobe, holding her phone up in front of her face with "
            "one hand so the phone covers part of her face (one eye and the lower face partly "
            "visible beside it). The phone is in a thick, plain matte black silicone case whose "
            "raised back hides the camera module: only ONE small round lens opening is visible "
            "in a corner, no multi-lens camera island, no logo, nothing that resembles a real "
            "phone model. (rev 2: rev 1 drew an iPhone-Pro-style triple-lens square.) Behind her, reflected in the mirror, the bed, the bedside table and "
            "the window exactly as in image 4. Keep the far left edge of the wardrobe out of "
            "frame. She wears an oversized plain black jumper with long sleeves over her hands "
            "and loose dark trousers. Slightly awkward, unposed stance, weight on one leg. "
            "Faint smudges on the mirror."
        ),
    },
    "s4_kitchen_coffee": {
        "plates": ["kitchen/kitchen_03_counter.png", "kitchen/kitchen_01_doorway.png"],
        "plate_roles": [
            "the counter corner by the window: hob, sage cabinets, tiles, kettle, utensil jar, "
            "sink and sash window. This is the background behind and beside her.",
            "the master view of the whole galley, for layout and colours.",
        ],
        "room_name": "kitchen",
        "room_fixed": FIXED["kitchen"],
        "anchors": ("the matt sage-green cabinets with steel bar handles, the oak-effect worktop, "
                    "the white rectangular tiles, the white kettle and cream utensil jar, the "
                    "sash window over the sink with the herb pot, the stainless hood"),
        "hair": "auburn/copper hair in two loose plaits with flyaway strands",
        "scene": (
            "Candid morning photo, front camera, the phone held low at her chest height in her "
            "RIGHT hand, pointing slightly up at her, a little crooked: only her right forearm is "
            "visible, foreshortened at the bottom-left edge of the frame. She leans back against "
            "the oak-effect worktop (hip height) with the window and the counter corner beside "
            "and behind her, exactly as in image 4, holding a plain off-white mug of coffee in "
            "her LEFT hand only, near her chest. Exactly two hands in total: one holds the phone, "
            "one holds the mug. (rev 2: rev 1 had both hands on the mug and nobody holding the "
            "phone.) The "
            "white kettle and utensil jar behind her. Bright east morning light from the sash "
            "window, the worktop catching the sun. She wears an oversized plain black knit "
            "jumper, hair in loose, slightly messy plaits. Half-awake, looking down at the mug or "
            "just off the lens, not posing."
        ),
    },
    "s5_hallway_coat": {
        "plates": ["hallway/hallway_03_hooks-bike.png"],
        "plate_roles": [
            "the hallway's north end: the black coat hooks with coats, the light-wood shoe rack, "
            "the white six-panel front door and the dark-green bike leaning on the wall. This is "
            "both the room and the camera viewpoint.",
        ],
        "room_name": "hallway",
        "room_fixed": FIXED["hallway"],
        "anchors": ("the four black coat hooks, the light-wood two-tier shoe rack, the white "
                    "six-panel front door, the dark-green commuter bike with mudguards leaning "
                    "on the wall, the light oak boards, the narrow white hall"),
        "hair": "auburn/copper hair in two loose plaits with flyaway strands",
        "scene": (
            "A quick snapshot taken by her phone propped on a ledge further down the hall at about chest "
            "height, the same viewpoint as image 4 (no mirror). She stands still, turned "
            "three-quarters away from the camera, right beside the coat hooks, between the shoe "
            "rack and the bike: the hall is narrow (1.1 m) and her shoulders fill about half its "
            "width. Both hands are busy putting on a plain dark wool coat: one arm already in a "
            "sleeve, the other hand behind her feeling for the second sleeve, the coat bunched "
            "and half on. She is looking down at her sleeve, not at the camera, mouth closed, a "
            "slightly hurried, distracted expression. She is NOT walking towards the camera: no "
            "stride, no flaring coat, no fashion or editorial pose, no eye contact with the lens. "
            "Under the coat an oversized plain black hoodie, dark trousers, black ankle boots. "
            "Even overcast daylight from the open doors. Hair in loose plaits. Slight motion "
            "blur on her moving hand. (rev 2: rev 1 was a posed catwalk stride with a lens "
            "stare.)"
        ),
    },
    "s6_studio_chair_selfie": {
        "plates": ["studio/studio_03_chair-selfie.png", "studio/studio_01_doorway.png"],
        "plate_roles": [
            "the corner BEHIND her chair: the sash window with sheer curtain and radiator on the "
            "left, the folded white clothes airer and the two stacked cardboard boxes in the "
            "corner, the plain white wall, the low white shelf with books, pilea, folded blanket "
            "and slippers. This is the background of the selfie.",
            "the master view of the studio, for the layout and colours.",
        ],
        "room_name": "studio (her spare second bedroom, which has a desk in it; NO bed; a plain spare room, not a treated studio)",
        "room_fixed": FIXED["studio"],
        "anchors": ("the white sash window with the sheer curtain and the radiator under it, the "
                    "folded white clothes airer and two plain cardboard boxes in the corner, the "
                    "bare white wall, the low white shelf with books, a pilea plant, a folded "
                    "blanket and slippers, the black mesh chair back, the light oak floor"),
        "hair": "auburn/copper hair in two loose, messy plaits with lots of flyaway strands",
        "tired": True,
        "scene": (
            "Front-camera iPhone selfie at arm's length, late at night, sitting slumped back in "
            "the black mesh office chair at her desk; the chair's mesh back and headrest behind "
            "her, and behind that the corner of image 4: the dark window, the folded airer and "
            "boxes, and the white shelf. She is tired after hours of work: slouched, head tilted back slightly "
            "against the chair, eyes half on the screen, mouth closed, a long blink kind of "
            "look. Over-ear headphones pushed down around her neck. She wears an oversized plain "
            "black hoodie. Her face lit from the front-side by the cool laptop glow and warm "
            "desk lamp. " + NIGHT_STUDIO
        ),
    },
}


def prompt_for(name: str) -> str:
    s = SHOTS[name]
    return "\n\n".join([identity_block(len(s["plates"])), anchors_block(s), room_block(s),
                        s["scene"], PROPORTIONS, BODY, R3_HOME, R3_NO_INSTRUMENTS, R3_DEGLAM,
                        R2_GPT_PHONE])


def load() -> dict:
    if RESULTS.exists():
        return json.loads(RESULTS.read_text())
    return {"recipe": "round3 S5b: openai/gpt-image-2.5/sunburst/edit, 3 face refs + plates",
            "runs": {}, "plate_uploads": {}}


def spent(results: dict) -> float:
    recs = list(results["runs"].values()) + [r for s in results.get("superseded", [])
                                              for r in s.values()]
    return round(sum(r.get("est_cost", 0) for r in recs
                     if r.get("status") == "ok" or r.get("request_id")), 4)


def upload_plate(fal_client, results: dict, rel: str) -> str:
    """Downscale to 1536 px long side JPEG (fewer input tokens), upload once, cache the URL."""
    if rel in results["plate_uploads"]:
        return results["plate_uploads"][rel]["url"]
    from PIL import Image

    im = Image.open(PLATES / rel).convert("RGB")
    im.thumbnail((1536, 1536))
    dest = CACHE / (Path(rel).stem + ".jpg")
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, quality=92)
    url = fal_client.upload_file(str(dest))
    results["plate_uploads"][rel] = {"url": url, "size": list(im.size)}
    return url


def run_one(fal_client, face: dict, plate_urls: dict, name: str, attempt: int) -> dict:
    s = SHOTS[name]
    images = [face[r] for r in FACE_REFS] + [plate_urls[p] for p in s["plates"]]
    prompt = prompt_for(name)
    rec = {"shot": name, "attempt": attempt, "endpoint": EP["endpoint"], "params": EP["params"],
           "face_refs": FACE_REFS, "plates": s["plates"], "prompt": prompt,
           "est_cost": est_cost(len(images)), "status": "error"}
    dest = OUT / f"{name}.png"
    t0 = time.time()
    try:
        handle = fal_client.submit(EP["endpoint"], arguments={
            "prompt": prompt, "image_urls": images, **EP["params"]})
        rec["request_id"] = handle.request_id
        result = handle.get()
        rec["latency_s"] = round(time.time() - t0, 1)
        imgs = result.get("images") or []
        if not imgs:
            raise RuntimeError(f"no images in response: {json.dumps(result)[:500]}")
        rec.update(save_png(imgs[0]["url"], dest))
        rec["file"] = str(dest.relative_to(ROOT))
        extra = {k: v for k, v in result.items() if k != "images"}
        if extra:
            rec["response_meta"] = extra
        rec["status"] = "ok"
    except Exception as exc:  # report, don't retry
        rec["latency_s"] = round(time.time() - t0, 1)
        rec["error"] = f"{type(exc).__name__}: {exc}"[:1000]
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="all")
    ap.add_argument("--reroll", action="store_true",
                    help="re-run shots that already succeeded (keeps old PNG as <shot>_a<k>.png)")
    ap.add_argument("--max-spend", type=float, default=3.5)
    ap.add_argument("--dry-run", action="store_true")
    ns = ap.parse_args()

    names = list(SHOTS) if ns.shots == "all" else ns.shots.split(",")
    bad = [n for n in names if n not in SHOTS]
    if bad:
        sys.exit(f"unknown shots {bad}; choose from {list(SHOTS)}")
    results = load()
    jobs = [n for n in names
            if ns.reroll or results["runs"].get(n, {}).get("status") != "ok"]
    batch = sum(est_cost(3 + len(SHOTS[n]["plates"])) for n in jobs)
    already = spent(results)
    print(f"spent so far (est): ${already:.3f}; this batch: {len(jobs)} images, est "
          f"${batch:.3f}; cap ${ns.max_spend:.2f}")
    if ns.dry_run:
        for n in jobs:
            print(f"\n=== {n} plates={SHOTS[n]['plates']} ===\n{prompt_for(n)}")
        return 0
    if already + batch > ns.max_spend:
        sys.exit("batch would exceed spend cap; aborting")
    if not jobs:
        print("nothing to do")
        return 0
    if not os.environ.get("FAL_KEY"):
        if not os.environ.get("FAL_API_KEY"):
            sys.exit("FAL_KEY / FAL_API_KEY not set in environment")
        os.environ["FAL_KEY"] = os.environ["FAL_API_KEY"]
    import fal_client

    face = json.loads(R3_RESULTS.read_text())["refs"]  # same uploads round 3 used
    results["face_refs"] = {k: face[k] for k in FACE_REFS}
    plate_urls = {p: upload_plate(fal_client, results, p) for n in jobs for p in SHOTS[n]["plates"]}
    OUT.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2))

    attempts = {}
    for n in jobs:  # keep the previous attempt's PNG instead of overwriting it
        old = results["runs"].get(n)
        attempts[n] = (old.get("attempt", 1) + 1) if old else 1
        if old and old.get("file") and (ROOT / old["file"]).exists():
            moved = OUT / f"{n}_a{old.get('attempt', 1)}.png"
            (ROOT / old["file"]).rename(moved)
            old["file"] = str(moved.relative_to(ROOT))
            results.setdefault("superseded", []).append({n: old})
            del results["runs"][n]
            RESULTS.write_text(json.dumps(results, indent=2))

    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {n: pool.submit(run_one, fal_client, face, plate_urls, n, attempts[n]) for n in jobs}
        for n, f in futs.items():
            rec = f.result()
            results["runs"][n] = rec
            results["total_est_spend"] = spent(results)
            RESULTS.write_text(json.dumps(results, indent=2))
            print(f"[{rec['status']}] {n} a{rec['attempt']} {rec.get('latency_s')}s "
                  f"{rec.get('file') or rec.get('error')}", flush=True)
    print(f"total est spend: ${results['total_est_spend']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
