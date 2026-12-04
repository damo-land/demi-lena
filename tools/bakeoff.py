#!/usr/bin/env python3
"""fal.ai identity bake-off: same reference photo + same prompts across edit models.

Usage (from repo root):
    set -a; . ./.env; set +a
    FAL_KEY="$FAL_API_KEY" uv run --with fal-client --with pillow \
        python tools/bakeoff.py --models all --prompts a
    ... --prompts bcd --max-spend 6
    ... --round 2 --strategies S1,S2 --prompts 123 --max-spend 4
    ... --round 3 --dry-run            (prints prompts + estimate, no API calls)
    ... --round 3 --strategies S5a,S5b,S2-fixed --prompts 123 --max-spend 3

The key is read from FAL_KEY (or FAL_API_KEY) in the environment only. Never
hard-code it. Outputs go to assets/generated/bakeoff/<model>/<prompt>.png and
results are merged into assets/generated/bakeoff/results.json.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "assets" / "photos" / "demi lena.JPG"
OUT = ROOT / "assets" / "generated" / "bakeoff"
RESULTS = OUT / "results.json"

# Portrait 3:4 everywhere. The reference is landscape, so never leave size on "auto".
PORTRAIT = {"width": 1536, "height": 2048}

# slug -> endpoint, fixed params, cost estimate (USD per image, from fal docs, Dec 2026)
MODELS = {
    "seedream-5.5": {
        "endpoint": "bytedance/seedream/v5.5/edit",
        "params": {"image_size": PORTRAIT, "num_images": 1, "output_format": "png"},
        # $0.0525 per 2K-tier output (<=4.62MP) + $0.012 per input image
        "est_cost": 0.0645,
        "billing": "per image (exact)",
    },
    "nano-banana-2.1": {
        "endpoint": "google/nano-banana-2.1/edit",
        "params": {"aspect_ratio": "3:4", "resolution": "2K", "num_images": 1,
                   "output_format": "png", "thinking_level": "high", "seed": 31},
        # ~$0.059 at 2K + ~$0.002 per input image + thinking tokens (token billed)
        "est_cost": 0.07,
        "billing": "token billed (estimate)",
    },
    "gpt-image-2.6-sunburst": {
        "endpoint": "openai/gpt-image-2.6/sunburst/edit",
        "params": {"image_size": PORTRAIT, "quality": "high", "num_images": 1,
                   "output_format": "png"},
        # ~$0.041 at 1024x1536 high; 1536x2048 is 2x the pixels, plus input/text tokens
        "est_cost": 0.10,
        "billing": "token billed (estimate)",
    },
    "mai-image-2.7": {
        "endpoint": "microsoft/mai-image-2.7/edit",
        "params": {"image_size": PORTRAIT, "output_format": "png"},
        # ~$0.043 per 1K in+out image tokens; 3MP output assumed ~2-3x
        "est_cost": 0.10,
        "billing": "token billed (estimate)",
    },
}

IDENTITY = (
    "Image 1 is an identity reference only. Keep the same woman: her exact face shape, "
    "the dense natural freckle pattern across her nose and cheeks, pale blue-grey eyes, fair "
    "skin, and auburn/copper hair worn in two loose plaits with flyaway strands. She is about 31. "
    "Everything else is new: clothing, location, lighting, pose, expression and camera. Do NOT "
    "reuse the studio lighting, dark backdrop, black blazer or straight-on stare from image 1."
)

STYLE = (
    "Unretouched real phone photo: visible skin texture and pores, freckles, slight unevenness, "
    "stray hairs, no beauty filter, no smoothing, no makeup look, not a studio portrait, not "
    "cinematic, no bokeh-perfect lens. iPhone smart-HDR processing, mild sensor noise, slightly "
    "imperfect focus and white balance."
)

# Alternative style blocks that push harder against over-polished "AI" output.
STYLES = {
    "base": STYLE,
    # R1: mundane snapshot. Boring composition, no aesthetic intent.
    "snap": (
        "This is a throwaway camera-roll snapshot, not a good photo. Plain, boring, slightly "
        "off-centre composition with awkward cropping; nobody styled the scene; mundane clutter "
        "left as it is. Unflattering, ordinary angle. Real unretouched skin: pores, blotchy "
        "redness, uneven tone, under-eye shadows, freckles, stray hairs. No makeup, no beauty "
        "filter, no cinematic lighting, no shallow depth of field, no colour grading. Looks like "
        "an ordinary iPhone photo someone would not bother to edit."
    ),
    # R2: technical phone-camera flaws layered on top of the snapshot brief.
    "flawed": (
        "Ordinary unedited iPhone camera-roll photo with visible phone-camera flaws: aggressive "
        "Smart HDR tone mapping with halos around bright edges, lifted grey shadows, "
        "over-sharpened detail, chroma noise in the darks, slight handshake blur, a little "
        "JPEG compression, harsh uneven mixed light with a colour cast. Plain, unflattering, "
        "slightly tilted framing with mundane background clutter. Real unretouched skin: pores, "
        "redness, uneven tone, freckles, stray hairs. No makeup, no beauty filter, nothing "
        "cinematic, not a professional photo."
    ),
}

PROMPTS = {
    "a": (
        "Shot on iPhone front camera, a casual morning selfie held at arm's length in a small "
        "London flat kitchen. Soft grey window light from the side, kettle and mugs on the counter "
        "behind her, a bit cluttered. She looks slightly tired, half-awake, no makeup, faint "
        "under-eye shadows, hair in loose messy plaits with lots of flyaways, wearing an oversized "
        "black hoodie. Slight wide-angle front-camera distortion, arm partly in frame, a touch of "
        "motion softness."
    ),
    "b": (
        "Night. Shot on iPhone from the side by someone in the room. She sits at a desk with an "
        "open laptop and a small MIDI pad controller, hands on the pads. The only light is the cool "
        "blue-white glow of the monitor on her face; the rest of the room falls into near darkness. "
        "All room lights and lamps are switched off. Her face is turned three-quarters toward the "
        "screen, auburn plaits catching the glow. Grainy low-light iPhone night-mode look: visible "
        "noise, crushed shadows, slight motion blur, cold screen-light white balance."
    ),
    "c": (
        "Candid photo taken on an iPhone by a friend sitting next to her on a London Underground "
        "train at night. She is in side profile looking out, black hoodie with the hood half up over "
        "her auburn plaits, and her face is reflected in the dark tube window beside her. Harsh "
        "fluorescent carriage lighting, greenish cast, reflections and smudges on the glass, a "
        "slightly tilted handheld frame, mild motion blur from the moving train, phone noise."
    ),
    "d": (
        "Close-up of her face shot on iPhone rear camera, by a rainy window on an overcast London "
        "day. Flat soft daylight, raindrops and streaks on the glass behind her, muted colours. "
        "Natural bare skin, freckles clearly visible, pale blue-grey eyes, a few loose strands "
        "across her forehead, plaits over her shoulders, simple dark knit jumper. Calm, neutral "
        "expression, looking near the lens. Real skin texture, slight HDR look, true-to-life colour."
    ),
}


def build_prompt(letter: str, style: str = "base") -> str:
    return f"{IDENTITY}\n\n{PROMPTS[letter]}\n\n{STYLES[style]}"


# ---------------------------------------------------------------------------
# Round 2: strategies that sit between GPT-2.6 Sunburst (skin/phone feel) and
# Nano Banana 2.1 snap (identity). Run with --round 2 --strategies S1,S2 --prompts 123
# Outputs: round2/<strategy>/P<n>.png, results in round2/results.json.
# ---------------------------------------------------------------------------
R2_OUT = OUT / "round2"
R2_RESULTS = R2_OUT / "results.json"

# Round-1 Nano Banana snap outputs used as extra identity refs in S2. Cropped to
# head-and-shoulders (fractions of width/height) so their kitchen/backdrop is mostly gone.
R2_EXTRA_REFS = {
    "snap_a": (OUT / "nano-banana-2.1__snap" / "a.png", (0.245, 0.10, 0.78, 0.625)),
    "snap_d": (OUT / "nano-banana-2.1__snap" / "d.png", (0.18, 0.067, 0.78, 0.667)),
}

R2_ENDPOINTS = {
    "gpt26": {"endpoint": "openai/gpt-image-2.6/sunburst/edit",
              "params": MODELS["gpt-image-2.6-sunburst"]["params"]},
    "gpt25": {"endpoint": "openai/gpt-image-2.5/sunburst/edit",
              "params": {"image_size": PORTRAIT, "quality": "high", "num_images": 1,
                         "output_format": "png"}},
    "nb21": {"endpoint": "google/nano-banana-2.1/edit",
             "params": MODELS["nano-banana-2.1"]["params"]},
    # Pro only accepts thinking_level "high" (its default), so it is omitted. $0.15/image (pricing API).
    "nbpro": {"endpoint": "fal-ai/nano-banana-pro/edit",
              "params": {"aspect_ratio": "3:4", "resolution": "2K", "num_images": 1,
                         "output_format": "png", "seed": 31}},
}

R2_SCENES = {
    "P1": (
        "Front-camera iPhone selfie held at arm's length, morning, in her living room. She is "
        "sitting on her sofa, a simple mid-grey fabric sofa with a crumpled throw, and a large "
        "leafy plant in a pot stands beside it. Soft grey morning daylight from a big window. "
        "She wears an oversized plain grey hoodie, hair in loose, slightly messy plaits with "
        "flyaways. Half-awake, neutral expression. Slight wide-angle front-camera distortion, "
        "her arm partly in frame."
    ),
    "P2": (
        "Night, in her second bedroom, which is her small home music studio. She sits at a desk "
        "with an open laptop, a compact MIDI keyboard controller and a pair of small monitor "
        "speakers, hands on the controller, looking at the laptop screen; the laptop screen faces "
        "her. Photographed from the side (three-quarter side view) by a phone propped on a shelf "
        "at about head height a couple of metres away: static, slightly tilted, wide-ish framing "
        "that shows the desk and part of the room. Lit only by the cool glow of the laptop screen "
        "on her face and one small desk lamp with a warm bulb; the rest of the room falls into "
        "shadow. She wears a loose dark T-shirt. iPhone night-mode look: visible noise, soft "
        "shadows."
    ),
    "P3": (
        "Close-up of her face and shoulders by her flat's window on an overcast day, taken on an "
        "iPhone rear camera at arm's length. Raindrops and streaks on the modern double-glazed "
        "window beside her; across the street a modern brick-and-glass apartment block, softened "
        "by the rain. Flat, soft grey daylight. She wears a plain chunky knit jumper, no makeup, a "
        "few loose strands across her forehead, plaits over her shoulders. Calm, neutral "
        "expression, looking just past the lens."
    ),
}

R2_HOME = (
    "Location canon: her own flat, a fairly modern two-bedroom flat on the 2nd floor of a newer "
    "apartment block near Peckham Rye, London. Clean painted walls, modern double-glazed "
    "windows, simple stylish but affordable furniture. Tidy-ish and lived-in, with only small "
    "everyday details such as a mug left out, a throw, a few tangled cables or a plant. Not "
    "run-down: no mould, no peeling paint, no grime, no piles of mess. Any view outside is an "
    "ordinary residential street with no landmarks. No legible text, brand "
    "names or logos anywhere in the image."
)

R2_ANCHORS = (
    "Her face, exactly: a narrow, long oval face (not wide, not round); light, sparse, small pale-tan freckles concentrated over the bridge "
    "of the nose and the upper cheeks, fading out towards the forehead and jaw (not dense, not "
    "dark); thin, natural, light ginger brows; pale blue-grey eyes with open, light upper lids "
    "(not heavy or hooded); thin-to-medium natural lips with nothing added. "
    "Fair skin, auburn/copper hair in two loose plaits with flyaway strands. She is 31 and looks "
    "it: not older, no deep lines."
)

R2_DEGLAM = (
    "Tone: completely ordinary, never glamorous or sexualised. She is not posing: candid and "
    "unposed, an unflattering everyday angle, neutral or slightly tired expression, mouth "
    "relaxed and closed, no seductive or sultry gaze, no pout, no parted lips. Loose, modest, "
    "baggy crew-neck or hooded clothing that covers her fully. No makeup, no lip gloss, no mascara, no contour, no "
    "glow. She photographs herself the way a private, slightly awkward person would, for her own "
    "camera roll."
)

R2_GPT_PHONE = (
    "Real unedited iPhone photo: natural skin texture, iPhone Smart HDR processing, mild sensor "
    "noise, slightly imperfect focus and white balance. Not a studio portrait, not cinematic, no "
    "colour grading, no shallow-depth-of-field bokeh."
)

R2_GPT_IDENTITY_1 = (
    "Image 1 is an identity reference only. Keep the same woman. Everything else is new: "
    "clothing, location, lighting, pose, expression and camera. Do NOT reuse the studio "
    "lighting, dark backdrop, black blazer or straight-on stare from image 1."
)

R2_GPT_IDENTITY_3 = (
    "Images 1, 2 and 3 all show the same woman and are identity references for her face only. "
    "Image 1 is the master reference for her features. Images 2 and 3 are casual phone photos of "
    "her: use them to confirm how her face looks in everyday light and from other angles, and "
    "ignore their backgrounds, clothing, colour and photo quality. Everything else is new: "
    "clothing, location, lighting, pose, expression and camera. Do NOT reuse the studio "
    "lighting, dark backdrop or black blazer from image 1."
)

# Nano Banana: the round-1 snap brief, minus "mundane clutter left as it is" (made the kitchen grim).
R2_NB_SNAP_TIDY = (
    "This is a throwaway camera-roll snapshot, not a good photo. Plain, boring, slightly "
    "off-centre composition with awkward cropping; nobody styled the scene, but the flat is "
    "reasonably tidy. Unflattering, ordinary angle. Real unretouched skin: pores, blotchy "
    "redness, uneven tone, under-eye shadows, freckles, stray hairs. No makeup, no beauty "
    "filter, no cinematic lighting, no shallow depth of field, no colour grading. Looks like "
    "an ordinary iPhone photo someone would not bother to edit."
)

# S4: snap rewritten to kill the flat, airbrushed skin.
R2_NB_SKIN = (
    "Ordinary unedited iPhone camera-roll photo, slightly off-centre framing, nobody styled it. "
    "The skin must NOT look smooth, flat or airbrushed: visible pores across the nose and "
    "cheeks, fine peach-fuzz vellus hair catching the light along the cheek and jawline, slight "
    "redness around the nostrils and on the cheeks, uneven tone, faint under-eye shadows, a "
    "couple of tiny blemishes, freckles that sit in the skin rather than on top of it. Real "
    "phone processing: micro-contrast and slight over-sharpening on skin texture, luminance and "
    "chroma noise in the shadows, Smart HDR tone mapping, light JPEG compression. Real light "
    "falloff and shading across the face, not flat even lighting. No makeup, no beauty filter, "
    "no smoothing, no cinematic grading, no shallow depth of field."
)

R2_RESKIN = (
    "Image 1 is a finished photo. Reproduce it exactly: identical framing, composition, pose, "
    "face, facial proportions, expression, gaze, hair, clothing, background, lighting direction "
    "and colours. Do not change her face shape, eye shape, eyelids, brows, freckle pattern or "
    "density, nose, lips or apparent age, and do not beautify, restyle or re-pose anything. "
    "Only re-render the photographic surface so it looks like a genuine unedited iPhone photo: "
    "natural skin texture with visible pores, fine vellus hair on the cheeks and jaw, slightly "
    "uneven skin tone and faint redness, real phone sensor noise in the shadows, iPhone Smart "
    "HDR processing and sharpening. No legible text, brand names or logos."
)


def r2_prompt(kind: str, scene: str) -> str:
    s = R2_SCENES[scene]
    if kind == "gpt_s1":
        return "\n\n".join([R2_GPT_IDENTITY_1, R2_ANCHORS, s, R2_HOME, R2_DEGLAM, R2_GPT_PHONE])
    if kind == "gpt_s2":
        return "\n\n".join([R2_GPT_IDENTITY_3, R2_ANCHORS, s, R2_HOME, R2_DEGLAM, R2_GPT_PHONE])
    if kind == "nb_snap_tidy":
        return "\n\n".join([IDENTITY, s, R2_HOME, R2_NB_SNAP_TIDY])
    if kind == "nb_skin":
        return "\n\n".join([IDENTITY, s, R2_HOME, R2_NB_SKIN])
    if kind == "reskin":
        return R2_RESKIN
    raise ValueError(kind)


# strategy -> ordered steps (endpoint key, prompt kind, refs). refs: "portrait", "snap_a",
# "snap_d", or "prev" (the previous step's output). est_cost is per prompt, all steps.
R2_STRATEGIES = {
    "S1": {"steps": [("gpt26", "gpt_s1", ["portrait"])], "est_cost": 0.10},
    "S2": {"steps": [("gpt26", "gpt_s2", ["portrait", "snap_a", "snap_d"])], "est_cost": 0.13},
    "S3": {"steps": [("nb21", "nb_snap_tidy", ["portrait"]), ("gpt26", "reskin", ["prev"])],
           "est_cost": 0.20},
    "S4": {"steps": [("nb21", "nb_skin", ["portrait"])], "est_cost": 0.07},
    "S4-pro": {"steps": [("nbpro", "nb_skin", ["portrait"])], "est_cost": 0.15},
    "S5-gpt25": {"steps": [("gpt25", "gpt_s1", ["portrait"])], "est_cost": 0.10},
}


def r2_load() -> dict:
    if R2_RESULTS.exists():
        return json.loads(R2_RESULTS.read_text())
    return {"reference": str(REFERENCE.relative_to(ROOT)), "uploads": {}, "runs": {}}


def r2_spent(results: dict) -> float:
    # Every step that returned an image costs money, including superseded attempts and
    # stage-1 outputs of runs whose stage 2 failed.
    recs = list(results["runs"].values()) + [r for s in results.get("superseded", [])
                                              for r in s.values()]
    # Errored steps that were accepted by the queue (have a request_id) may still be billed.
    return sum(s.get("est_cost", 0) for r in recs for s in r.get("steps", [])
               if s.get("status") == "ok" or s.get("request_id"))


def r2_upload_extra_refs(fal_client, results: dict) -> None:
    from PIL import Image

    for name, (path, (x0, y0, x1, y1)) in R2_EXTRA_REFS.items():
        if name in results["uploads"]:
            continue
        img = Image.open(path).convert("RGB")
        w, h = img.size
        crop = img.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        dest = R2_OUT / "refs" / f"{name}_crop.png"
        dest.parent.mkdir(parents=True, exist_ok=True)
        crop.save(dest)
        results["uploads"][name] = {"file": str(dest.relative_to(ROOT)),
                                    "url": fal_client.upload_file(str(dest))}


def r2_run_one(fal_client, refs: dict, strat: str, scene: str) -> tuple[str, dict]:
    key = f"{strat}/{scene}"
    rec = {"strategy": strat, "prompt_id": scene, "steps": [], "status": "error"}
    prev_url = None
    steps = R2_STRATEGIES[strat]["steps"]
    per_step = {"gpt26": 0.10, "gpt25": 0.10, "nb21": 0.07, "nbpro": 0.15}
    for i, (ep_key, kind, ref_names) in enumerate(steps):
        ep = R2_ENDPOINTS[ep_key]
        image_urls = [prev_url if r == "prev" else refs[r] for r in ref_names]
        prompt = r2_prompt(kind, scene)
        last = i == len(steps) - 1
        dest = R2_OUT / strat / (f"{scene}.png" if last else f"{scene}_stage{i + 1}.png")
        est = per_step[ep_key] + (0.03 if len(image_urls) > 1 or kind == "reskin" else 0)
        step = {"endpoint": ep["endpoint"], "prompt_kind": kind, "prompt": prompt,
                "params": ep["params"], "refs": ref_names, "est_cost": est}
        rec["steps"].append(step)
        t0 = time.time()
        try:
            handle = fal_client.submit(ep["endpoint"], arguments={
                "prompt": prompt, "image_urls": image_urls, **ep["params"]})
            step["request_id"] = handle.request_id
            result = handle.get()
            step["latency_s"] = round(time.time() - t0, 1)
            images = result.get("images") or []
            if not images:
                raise RuntimeError(f"no images in response: {json.dumps(result)[:500]}")
            prev_url = images[0]["url"]
            step.update(save_png(prev_url, dest))
            step["file"] = str(dest.relative_to(ROOT))
            step["seed"] = result.get("seed", ep["params"].get("seed"))
            step["status"] = "ok"
        except Exception as exc:  # report, don't retry
            step["latency_s"] = round(time.time() - t0, 1)
            step["status"] = "error"
            step["error"] = f"{type(exc).__name__}: {exc}"[:1000]
            rec["error"] = step["error"]
            return key, rec
    rec["status"] = "ok"
    rec["file"] = rec["steps"][-1]["file"]
    rec["est_cost"] = round(sum(s["est_cost"] for s in rec["steps"]), 4)
    return key, rec


def main_round2(ns, fal_client) -> int:
    strats = ns.strategies.split(",")
    scenes = [f"P{c}" for c in (ns.prompts or "123")]
    results = r2_load()
    jobs = [(s, p) for s in strats for p in scenes
            if ns.force or results["runs"].get(f"{s}/{p}", {}).get("status") != "ok"]
    batch_cost = sum(R2_STRATEGIES[s]["est_cost"] for s, _ in jobs)
    already = r2_spent(results)
    print(f"round2 spent so far (est): ${already:.3f}; this batch (est): ${batch_cost:.3f}; "
          f"cap ${ns.max_spend:.2f}")
    if already + batch_cost > ns.max_spend:
        sys.exit("batch would exceed spend cap; aborting")
    if not jobs:
        print("nothing to do")
        return 0

    portrait = load_results().get("reference_url") or fal_client.upload_file(str(REFERENCE))
    results["reference_url"] = portrait
    if any("snap_a" in refs for s, _ in jobs for _, _, refs in R2_STRATEGIES[s]["steps"]):
        r2_upload_extra_refs(fal_client, results)
    refs = {"portrait": portrait, **{k: v["url"] for k, v in results["uploads"].items()}}

    with ThreadPoolExecutor(max_workers=8) as pool:
        for key, rec in pool.map(lambda j: r2_run_one(fal_client, refs, *j), jobs):
            old = results["runs"].get(key)
            if old:  # keep history of earlier attempts (and their spend)
                results.setdefault("superseded", []).append({key: old})
            results["runs"][key] = rec
            print(f"[{rec['status']}] {key} {rec.get('file') or rec.get('error')}", flush=True)
            results["total_est_spend"] = round(r2_spent(results), 4)
            R2_OUT.mkdir(parents=True, exist_ok=True)
            R2_RESULTS.write_text(json.dumps(results, indent=2))  # after every job
    print(f"round2 total est spend: ${results['total_est_spend']:.3f}")
    return 0


# ---------------------------------------------------------------------------
# Round 3: GPT-2.5 Sunburst tested properly against GPT-2.6 + 3 refs, with the
# round-2 prompt bugs fixed and the updated home canon (older red-brick block,
# white sash windows, light oak floors, beige sofa). Neither GPT endpoint takes a
# seed, so "samples" are independent repeat calls.
#     ... --round 3 --dry-run
#     ... --round 3 --strategies S5a --prompts 123 --samples 1 --max-spend 3
# Outputs: round3/<strategy>/P<n>_<k>.png, results in round3/results.json.
# Scene, home, anchor, de-glam and phone text is identical across strategies; only
# the identity block (1 vs 3 refs) and the endpoint differ.
# ---------------------------------------------------------------------------
R3_OUT = OUT / "round3"
R3_RESULTS = R3_OUT / "results.json"

R3_ANCHORS = (
    "Her face, exactly: a narrow, long oval face with a slim jaw and flat, slim cheeks (not "
    "wide, not round, do not widen her face); light, sparse, small pale-tan freckles mostly "
    "across the nose and upper cheeks, fading out towards the forehead and jaw (not dense, not "
    "dark); thin, natural, light ginger brows; pale blue-grey eyes of normal size with open (not "
    "heavy, not hooded) eyelids and no lash emphasis; thin-to-medium natural lips with nothing "
    "added. Fair skin, auburn/copper hair in two loose plaits with flyaway strands. She looks "
    "like a fresh 31-year-old: rested skin, no under-eye bags, no dark circles, no deep lines, "
    "not older and not a teenager."
)

R3_SCENES = {
    "P1": (
        "Front-camera iPhone selfie held at arm's length, morning, in her living room. She is "
        "sitting on her sofa, a simple beige fabric sofa with a crumpled throw, and a large leafy "
        "plant in a pot stands beside it on the light oak floor. Behind her a white wall and a "
        "tall white-painted wooden sash window; through it, tree branches and the red-brick "
        "houses across the street, seen slightly from above. Soft grey morning daylight. She "
        "wears an oversized plain black hoodie, hair in loose, slightly messy plaits with "
        "flyaways. The phone is held at her eye level, straight on, not above her. Neutral, "
        "slightly tired expression; her eyes are on the phone screen just below the lens, not "
        "looking up into the camera. Slight wide-angle front-camera distortion, her arm partly "
        "in frame."
    ),
    "P2": (
        "Night, in her small music room / home studio: a desk against the wall, NO bed in the "
        "room and no bed anywhere in the frame. She sits at the desk with an open laptop, "
        "over-ear headphones around her neck, a small square pad controller (a 4x4 grid of "
        "rubber pads and a few knobs, no piano keys), a small audio interface box and a pair of "
        "small monitor speakers. One hand rests on the pads, she is looking at the laptop "
        "screen; the laptop screen faces her. That is all the gear there is. All gear is "
        "generic and unbranded, plain matte black, not resembling any real product's design, "
        "with no logos and no legible text on the pads, labels or the screen. Behind the desk a "
        "white wooden "
        "sash window, dark outside with a faint streetlight glow on tree branches. Photographed "
        "from the side (three-quarter side view) by a phone propped on a shelf at about head "
        "height a couple of metres away: static, slightly tilted, wide-ish framing that shows "
        "the desk and part of the room. Lit only by the cool glow of the laptop screen on her "
        "face and one small desk lamp with a warm bulb; the rest of the room falls into shadow. "
        "She wears a loose, oversized black T-shirt. Neutral, focused expression. iPhone "
        "night-mode look: "
        "visible noise, soft shadows."
    ),
    "P3": (
        "A close-up of her face, shot on the iPhone rear camera that she holds out at arm's "
        "length herself (or props on the windowsill): her face fills most of the frame, from "
        "just above the hairline to just below the chin, with only the tops of her shoulders and "
        "plaits at the bottom edge. This is a tight face close-up, NOT a mid-shot, not "
        "waist-up, not chest-up. Beside her, part of a white wooden sash window with raindrops "
        "and streaks on the glass; through it, softened by rain, wet tree branches and the "
        "red-brick houses across the street, seen slightly from above. Flat, soft grey "
        "daylight. She wears a plain oversized black chunky knit jumper, no makeup, a few "
        "loose strands across "
        "her forehead. Neutral, slightly tired expression, eyes looking slightly off-camera to "
        "one side, not into the lens and not upward."
    ),
}

# Canon (2026-12-03): she doesn't play any instrument yet. Gear is only laptop, headphones,
# a small pad/knob controller, audio interface and small monitor speakers. Added after the
# first round-3 batch (prompt rev 2); rev-1 P2 images all had a keyboard and a guitar.
# Rev 3 (styling canon, 2026-12-03): she mostly wears oversized black; plaits by default. Not
# yet generated: P1/P3 on disk are rev 1, P2 is rev 2 (grey hoodie / cream knit / dark tee).
R3_PROMPT_REV = 3
R3_NO_INSTRUMENTS = (
    "No musical instruments of any kind anywhere in the image: no guitar, no piano or keyboard "
    "keys, no synth. (The laptop's own typing keyboard is fine.)"
)

R3_HOME = (
    "Location canon: her own two-bedroom flat on the 2nd floor of an older red-brick block "
    "near Peckham Rye, London, renovated inside: light oak floorboards, white walls, "
    "traditional white-painted timber sash windows (vertical sliding sashes with a horizontal "
    "meeting rail), simple stylish but affordable furniture, plants. It is a 2nd-floor flat: any "
    "window looks slightly down onto the street and the trees, so there are no cars, pavement "
    "or street level at window height. Tidy-ish and lived-in, with only small everyday details "
    "such as a mug left out, a throw, a few tangled cables or a plant. Not run-down: no mould, "
    "no peeling paint, no grime, no piles of mess. Any view outside is an ordinary residential "
    "street with no landmarks. No legible text, brand names, logos or recognisable real "
    "products anywhere in the image."
)

R3_DEGLAM = (
    "Tone: completely ordinary, never glamorous, sexualised or cute. She is not posing: candid "
    "and unposed, a neutral or slightly tired expression, eyes on the phone screen or slightly "
    "off-camera, never wide-eyed, never looking upward at the camera, chin level, mouth relaxed "
    "and closed, no seductive or sultry gaze, no pout, no parted lips, no cute-selfie face. "
    "Loose, modest, baggy crew-neck or hooded clothing that covers her fully. No makeup, no lip "
    "gloss, no mascara, no contour, no glow. She photographs herself the way a private, "
    "slightly awkward person would, for her own camera roll."
)

R3_IDENTITY = {"1ref": R2_GPT_IDENTITY_1, "3ref": R2_GPT_IDENTITY_3}

R3_ENDPOINT_COST = {"gpt25": 0.10, "gpt26": 0.10}  # per image, token billed (estimate)
R3_EXTRA_REF_COST = 0.03  # 2 extra input images

R3_STRATEGIES = {
    "S5a": {"endpoint": "gpt25", "identity": "1ref", "refs": ["portrait"], "samples": 2},
    "S5b": {"endpoint": "gpt25", "identity": "3ref",
            "refs": ["portrait", "snap_a", "snap_d"], "samples": 2},
    "S2-fixed": {"endpoint": "gpt26", "identity": "3ref",
                 "refs": ["portrait", "snap_a", "snap_d"], "samples": 1},
}


def r3_prompt(strat: str, scene: str) -> str:
    ident = R3_IDENTITY[R3_STRATEGIES[strat]["identity"]]
    return "\n\n".join([ident, R3_ANCHORS, R3_SCENES[scene], R3_HOME, R3_NO_INSTRUMENTS,
                        R3_DEGLAM, R2_GPT_PHONE])


def r3_cost(strat: str) -> float:
    cfg = R3_STRATEGIES[strat]
    return R3_ENDPOINT_COST[cfg["endpoint"]] + (R3_EXTRA_REF_COST if len(cfg["refs"]) > 1 else 0)


def r3_load() -> dict:
    if R3_RESULTS.exists():
        return json.loads(R3_RESULTS.read_text())
    return {"reference": str(REFERENCE.relative_to(ROOT)), "runs": {}}


def r3_spent(results: dict) -> float:
    recs = list(results["runs"].values()) + [r for s in results.get("superseded", [])
                                              for r in s.values()]
    return sum(r.get("est_cost", 0) for r in recs
               if r.get("status") == "ok" or r.get("request_id"))


def r3_run_one(fal_client, refs: dict, strat: str, scene: str, n: int) -> tuple[str, dict]:
    cfg = R3_STRATEGIES[strat]
    ep = R2_ENDPOINTS[cfg["endpoint"]]
    key = f"{strat}/{scene}_{n}"
    dest = R3_OUT / strat / f"{scene}_{n}.png"
    prompt = r3_prompt(strat, scene)
    rec = {"strategy": strat, "prompt_id": scene, "sample": n, "endpoint": ep["endpoint"],
           "prompt": prompt, "params": ep["params"], "refs": cfg["refs"],
           "prompt_rev": R3_PROMPT_REV, "est_cost": r3_cost(strat), "status": "error"}
    t0 = time.time()
    try:
        handle = fal_client.submit(ep["endpoint"], arguments={
            "prompt": prompt, "image_urls": [refs[r] for r in cfg["refs"]], **ep["params"]})
        rec["request_id"] = handle.request_id
        result = handle.get()
        rec["latency_s"] = round(time.time() - t0, 1)
        images = result.get("images") or []
        if not images:
            raise RuntimeError(f"no images in response: {json.dumps(result)[:500]}")
        rec.update(save_png(images[0]["url"], dest))
        rec["file"] = str(dest.relative_to(ROOT))
        extra = {k: v for k, v in result.items() if k != "images"}
        if extra:  # e.g. usage/token counts, if the endpoint returns them
            rec["response_meta"] = extra
        rec["status"] = "ok"
    except Exception as exc:  # report, don't retry
        rec["latency_s"] = round(time.time() - t0, 1)
        rec["error"] = f"{type(exc).__name__}: {exc}"[:1000]
    return key, rec


def main_round3(ns, fal_client) -> int:
    strats = ns.strategies.split(",")
    unknown = [s for s in strats if s not in R3_STRATEGIES]
    if unknown:
        sys.exit(f"unknown round-3 strategies {unknown}; choose from {list(R3_STRATEGIES)}")
    scenes = [f"P{c}" for c in (ns.prompts or "123")]
    results = r3_load()
    jobs = [(s, p, n) for s in strats for p in scenes
            for n in range(1, (ns.samples or R3_STRATEGIES[s]["samples"]) + 1)
            if ns.force or results["runs"].get(f"{s}/{p}_{n}", {}).get("status") != "ok"]
    batch_cost = sum(r3_cost(s) for s, _, _ in jobs)
    already = r3_spent(results)
    print(f"round3 spent so far (est): ${already:.3f}; this batch: {len(jobs)} images, "
          f"est ${batch_cost:.3f}; cap ${ns.max_spend:.2f}")
    if ns.dry_run:
        for s, p, n in jobs:
            print(f"\n=== {s}/{p}_{n} refs={R3_STRATEGIES[s]['refs']} ===\n{r3_prompt(s, p)}")
        return 0
    if already + batch_cost > ns.max_spend:
        sys.exit("batch would exceed spend cap; aborting")
    if not jobs:
        print("nothing to do")
        return 0

    # Reuse the round-2 uploads (portrait + head-and-shoulders crops of the round-1 NB snaps).
    r2 = r2_load()
    refs = {"portrait": r2.get("reference_url") or load_results().get("reference_url")
            or fal_client.upload_file(str(REFERENCE))}
    for name, up in r2["uploads"].items():
        refs[name] = up["url"]
    results["refs"] = refs

    # --force re-runs: keep the old PNG under <strategy>/superseded/ instead of overwriting it.
    for s, p, n in jobs:
        old = results["runs"].get(f"{s}/{p}_{n}")
        if old and old.get("file") and (ROOT / old["file"]).exists():
            moved = R3_OUT / s / "superseded" / f"{p}_{n}_rev{old.get('prompt_rev', 1)}.png"
            moved.parent.mkdir(parents=True, exist_ok=True)
            (ROOT / old["file"]).rename(moved)
            old["file"] = str(moved.relative_to(ROOT))
            R3_RESULTS.write_text(json.dumps(results, indent=2))

    with ThreadPoolExecutor(max_workers=8) as pool:
        for key, rec in pool.map(lambda j: r3_run_one(fal_client, refs, *j), jobs):
            old = results["runs"].get(key)
            if old:
                results.setdefault("superseded", []).append({key: old})
            results["runs"][key] = rec
            print(f"[{rec['status']}] {key} {rec.get('latency_s')}s "
                  f"{rec.get('file') or rec.get('error')}", flush=True)
            results["total_est_spend"] = round(r3_spent(results), 4)
            R3_OUT.mkdir(parents=True, exist_ok=True)
            R3_RESULTS.write_text(json.dumps(results, indent=2))
    print(f"round3 total est spend: ${results['total_est_spend']:.3f}")
    return 0


def run_key(slug: str, letter: str, style: str) -> str:
    return f"{slug}/{letter}" if style == "base" else f"{slug}__{style}/{letter}"


def load_results() -> dict:
    if RESULTS.exists():
        return json.loads(RESULTS.read_text())
    return {"reference": str(REFERENCE.relative_to(ROOT)), "runs": {}}


def spent(results: dict) -> float:
    return sum(r.get("est_cost", 0) for r in results["runs"].values() if r.get("status") == "ok")


def save_png(url: str, dest: Path) -> dict:
    from PIL import Image

    with urllib.request.urlopen(url, timeout=120) as resp:
        data = resp.read()
    img = Image.open(io.BytesIO(data))
    info = {"source_format": img.format, "size": list(img.size)}
    dest.parent.mkdir(parents=True, exist_ok=True)
    if img.format == "PNG":
        dest.write_bytes(data)
    else:
        img.save(dest, format="PNG")
    return info


def run_one(fal_client, ref_url: str, slug: str, letter: str,
            style: str = "base") -> tuple[str, dict]:
    cfg = MODELS[slug]
    prompt = build_prompt(letter, style)
    key = run_key(slug, letter, style)
    args = {"prompt": prompt, "image_urls": [ref_url], **cfg["params"]}
    rec = {
        "model": slug,
        "endpoint": cfg["endpoint"],
        "prompt_letter": letter,
        "style": style,
        "prompt": prompt,
        "params": cfg["params"],
        "est_cost": cfg["est_cost"],
        "billing": cfg["billing"],
    }
    t0 = time.time()
    try:
        handle = fal_client.submit(cfg["endpoint"], arguments=args)
        rec["request_id"] = handle.request_id
        result = handle.get()
        rec["latency_s"] = round(time.time() - t0, 1)
        images = result.get("images") or []
        if not images:
            raise RuntimeError(f"no images in response: {json.dumps(result)[:500]}")
        dest = OUT / f"{key}.png"
        rec.update(save_png(images[0]["url"], dest))
        rec["file"] = str(dest.relative_to(ROOT))
        # null when the endpoint neither accepts nor returns one
        rec["seed"] = result.get("seed", cfg["params"].get("seed"))
        extra = {k: v for k, v in result.items() if k not in ("images", "seed")}
        if extra:
            rec["response_meta"] = extra
        rec["status"] = "ok"
    except Exception as exc:  # report, don't retry
        rec["latency_s"] = round(time.time() - t0, 1)
        rec["status"] = "error"
        rec["error"] = f"{type(exc).__name__}: {exc}"[:1000]
    return key, rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="all", help="comma list of slugs or 'all'")
    ap.add_argument("--prompts", default=None,
                    help="round 1: letters, e.g. 'a' or 'bcd' (default abcd); "
                         "round 2: digits, e.g. '1' or '23' (default 123)")
    ap.add_argument("--round", type=int, default=1, choices=[1, 2, 3])
    ap.add_argument("--strategies", default=None,
                    help="round 2: comma list of " + ",".join(R2_STRATEGIES)
                         + " (default S1,S2,S3,S4); round 3: " + ",".join(R3_STRATEGIES)
                         + " (default all)")
    ap.add_argument("--samples", type=int, default=None,
                    help="round 3 only: repeat calls per prompt (default per strategy: "
                         + ", ".join(f"{k}={v['samples']}" for k, v in R3_STRATEGIES.items()) + ")")
    ap.add_argument("--dry-run", action="store_true",
                    help="round 3 only: print the prompts and cost estimate, call nothing")
    ap.add_argument("--max-spend", type=float, default=None,
                    help="hard cap across all runs of the round "
                         "(USD; default 6 / 4 / 3 for rounds 1 / 2 / 3)")
    ap.add_argument("--style", default="base", choices=list(STYLES),
                    help="style block appended to every prompt")
    ap.add_argument("--force", action="store_true", help="re-run combos that already succeeded")
    ns = ap.parse_args()

    if ns.dry_run and ns.round != 3:
        sys.exit("--dry-run is only implemented for --round 3")
    if ns.round == 3 and ns.dry_run:
        ns.strategies = ns.strategies or ",".join(R3_STRATEGIES)
        ns.max_spend = 3.0 if ns.max_spend is None else ns.max_spend
        return main_round3(ns, None)
    if not os.environ.get("FAL_KEY"):
        if os.environ.get("FAL_API_KEY"):
            os.environ["FAL_KEY"] = os.environ["FAL_API_KEY"]
        else:
            sys.exit("FAL_KEY / FAL_API_KEY not set in environment")
    import fal_client

    if ns.round == 3:
        ns.strategies = ns.strategies or ",".join(R3_STRATEGIES)
        ns.max_spend = 3.0 if ns.max_spend is None else ns.max_spend
        return main_round3(ns, fal_client)
    if ns.round == 2:
        ns.strategies = ns.strategies or "S1,S2,S3,S4"
        ns.max_spend = 4.0 if ns.max_spend is None else ns.max_spend
        return main_round2(ns, fal_client)
    ns.prompts = ns.prompts or "abcd"
    ns.max_spend = 6.0 if ns.max_spend is None else ns.max_spend
    slugs = list(MODELS) if ns.models == "all" else ns.models.split(",")
    results = load_results()
    jobs = [
        (s, p) for s in slugs for p in ns.prompts
        if ns.force
        or results["runs"].get(run_key(s, p, ns.style), {}).get("status") != "ok"
    ]
    batch_cost = sum(MODELS[s]["est_cost"] for s, _ in jobs)
    already = spent(results)
    print(f"spent so far (est): ${already:.3f}; this batch (est): ${batch_cost:.3f}; "
          f"cap ${ns.max_spend:.2f}")
    if already + batch_cost > ns.max_spend:
        sys.exit("batch would exceed spend cap; aborting")
    if not jobs:
        print("nothing to do")
        return 0

    ref_url = results.get("reference_url")
    if not ref_url:
        ref_url = fal_client.upload_file(str(REFERENCE))
        results["reference_url"] = ref_url

    with ThreadPoolExecutor(max_workers=8) as pool:
        for key, rec in pool.map(lambda j: run_one(fal_client, ref_url, *j, ns.style), jobs):
            results["runs"][key] = rec
            msg = rec.get("file") or rec.get("error")
            print(f"[{rec['status']}] {key} {rec.get('latency_s')}s {msg}")

    results["total_est_spend"] = round(spent(results), 4)
    OUT.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(results, indent=2))
    print(f"total est spend: ${results['total_est_spend']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
