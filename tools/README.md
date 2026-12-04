# Generation tools

Run everything from the repo root. The fal key is read from `FAL_KEY` or `FAL_API_KEY` in the environment, falling back to `.env`. It is never printed or written. Spend is logged to `logs/spend.jsonl` (gitignored), and every amount is an estimate from list prices.

**Canon: Demi lives alone.** Every image or clip must be one she could physically shoot herself, and no one else may appear in her flat. The allowed cameras are:

- `front-selfie`;
- `mirror-selfie`;
- `propped`: the phone sits on a shelf, desk or tripod, on a timer or recording;
- `pov`: her own hands and view, no face;
- `rear-handheld`: the rear camera points at objects or the view, not at herself;
- `none`: no person in frame.

`third-person-candid` is refused with the message "Demi lives alone; use propped/timer".

Shared code lives in `tools/demi_gen/`. `common.py` handles the key, the spend cap and log, and the upload cache. `prompts.py` builds a prompt from a spec. The proven prompt blocks are imported from `bakeoff.py` and `in_flat_test.py`, not copied, so those scripts work exactly as before.

## gen_image.py: one image from a JSON shot spec

The recipe is GPT-image-2.5 Sunburst edit at 1536×2048, with the 3 face refs as images 1–3 and the room plates as images 4+.

```
uv run --with fal-client --with pillow python tools/gen_image.py tools/specs/park_walk.json --dry-run
uv run --with fal-client --with pillow python tools/gen_image.py tools/specs/studio_night_side.json --samples 2 --max-spend 1
```

**Spec fields:**

- **Location:** either `room` + `plates` (1–3 files from `assets/locations/flat/README.md`), or `location: "outside"` + `setting`. A plate can be a string or `{"file", "role"}`.
- **`camera`:** see the list above.
- **`scene`:** free text.
- **`clothing`, `hair`, `expression`:** these default to canon (an oversized black hoodie, plaits, neutral). Hair presets are `plaits`, `loose` and `ponytail`.
- **`anchors`:** a list of objects that must be visible.
- **`face_visible`:** `true`, `false` or `"partial"`. It is forced to `false` for `pov`, `rear-handheld` and `none`.
- **`out`:** the output path.
- **Optional:**
  - `light`: `"night"` uses the README night state for the room;
  - `tired`;
  - `season`, outside only (the default comes from the date);
  - `room_name`;
  - `image_size`;
  - `props`: a list of belonging ids from `assets/belongings/` (see below).

**Props (recurring belongings):**

- `"props": ["laptop", "pad-controller", "headphones"]` adds each item's PIPELINE reference image(s) from `assets/belongings/belongings.json` after the plates. Each one is labelled in the prompt with a one-line role ("Image 6: her laptop: reproduce this exact design").
- The item's fixed canon description and its "never" list are injected in a "her own belongings" block after the room (or setting) block. That block says the prop refs override the room plates for those objects, which matters for the pad controller: the studio plates show inconsistent grids, and canon is 4x4 pads with 9 knobs.
- Items without a reference image (currently `tee-black`) get the description only.
- Image numbers follow the real order: face refs (none for `rear-handheld` and `none`), then plates, then props. The dry-run `refs:` line lists them.
- **Reference limit:** GPT-image-2.5 Sunburst edit accepts at most 16 images (fal schema `image_urls.maxItems`, recorded in `common.MAX_REFS`). If face refs + plates + props exceed it, prop refs are dropped from the end with a warning on stderr; their text descriptions stay.
- Prop refs are uploaded as 1024 px JPEGs via the upload cache, and each one counts in the cost estimate like a plate.
- An unknown id is refused, with the list of known ids.
- Specs without `props` produce exactly the same prompt and references as before.

**What it does:**

- Refuses a call whose estimate (per image × `--samples`) exceeds `--max-spend` (default $1).
- `--dry-run` prints the prompt and the estimate, and makes no calls and no log entry.
- `rear-handheld` and `none` send no face refs, so the plates become images 1..n. For the same reason they are refused with `location: "outside"`: there would be no reference image at all. A view-only park photo is not supported yet.
- Never overwrites: if `out` (or its sidecar) already exists, it writes `<stem>_v2.png`, `_v3` and so on.

**Output files:**

- `<out>.png`, with the original bytes, so the C2PA box survives.
- A sidecar `<out minus .png>.json` holding the spec, prompt, refs, request ID, camera and face_visible.
- With N samples, the files are named `<stem>_1.png` to `<stem>_N.png`.

**Cost estimate:** $0.13, plus $0.02 per plate or prop reference.

## gen_video.py: Kling v4, start and end frame

```
uv run --with fal-client --with pillow --with numpy --with imageio --with imageio-ffmpeg --with av \
    python tools/gen_video.py tools/specs/studio_knob_clip.json --dry-run \
    --make-end-frame "her right hand moves up to the knobs"
# same uv prefix:
#   python tools/gen_video.py SPEC.json --end path/end.png --duration random --max-spend 3
#   python tools/gen_video.py --post-only raw.mp4 --out phone.mp4   # strip audio + phoneify only
```

**Spec fields:**

- `start`;
- `end`;
- `action`;
- `objects`: the only objects that exist in the scene;
- `setting`;
- `camera` (default `propped`; `third-person` is refused);
- `duration`;
- `out`.

**What it does:**

- **End frame:** the end frame is required. Without `end` or `--make-end-frame`, the call is refused.
- **Duration:** 5–13 s, or `random`.
- **Kling arguments:** `resolution 720p`, `hdr false`.
- **Prompt:** the proven phone-look pattern, built around a self-recorded camera, plus "only these objects exist… nothing new appears".
- **`--make-end-frame "<edit>"`:**
  - makes a minimal `google/nano-banana-2.1/edit` of the start frame (aspect taken from the start frame);
  - then applies a local reframe: about 3% punch-in, a 0.5–0.8% shift and about 0.5° of roll. The edit model ignored drift instructions in the test, so the reframe is done locally.
- **Post-processing:**
  - The Kling original is kept as `<stem>_raw.mp4`, which keeps its C2PA box.
  - The audio is stripped with the imageio-ffmpeg binary.
  - Then `tools/phoneify.py` runs, with shake 0.25 for `propped` and 1.0 for handheld cameras.

**Spend:** the cap defaults to $3 and includes the end-frame edit. Kling costs $0.157/s, and the edit about $0.07. Each call is logged, and a sidecar `<stem>.json` is written.

## belongings_refs.py: reference images for assets/belongings/

```
uv run --with pillow python tools/belongings_refs.py crops        # free PIL crops from approved plates/images
uv run --with fal-client --with pillow python tools/belongings_refs.py render pad-controller --budget 0.75
uv run --with pillow python tools/belongings_refs.py sheet        # assets/belongings/contact_sheet.jpg
```

- **`crops`** rewrites `refs/<id>__crop_<source>.jpg` from the `CROPS` table: tight boxes, at least 768 px on the long side.
- **`render`:**
  - makes one `google/nano-banana-2.1/edit` call per job (2K, seed 31, est. $0.09 + $0.004 per input);
  - refuses if this tool's logged spend plus the estimate exceeds `--budget`;
  - never retries and never overwrites (`_v2`, `_v3` ...);
  - logs every call to `logs/spend.jsonl` and writes a sidecar `.json`.
- **Renders aren't used automatically.** Review each one at full resolution against its crop and the written canon, then mark it `"pipeline": true` in `belongings.json`.

## spend.py: totals from logs/spend.jsonl

```
python3 tools/spend.py                  # today / this month / all time / by tool
python3 tools/spend.py --month-cap 30   # exit 1 when this month's total is >= $30
python3 tools/spend.py --json
```

**How calls are counted:**

- A call counts once fal accepted it (it has a request ID), even if it then failed.
- If the log is missing, the totals are $0.
- Spend from before these tools existed (the bakeoff, in_flat_test and video_test runs) is only in their own `results.json` files.

## review_image.py: automated pre-checks for the reviewing-images skill

```
uv run --with insightface --with onnxruntime --with opencv-python-headless --with pillow --with numpy \
    python tools/review_image.py IMAGE [IMAGE ...] [--threshold 0.65] [--shot-type auto] [--crops-dir DIR]
```

It prints JSON on stdout. Logs from insightface go to stderr.

**ArcFace:** insightface buffalo_l (det 640, CPU), the largest face, and the cosine to `assets/photos/demi lena.JPG`. This reproduces the recorded round-3 and in-flat values: s1 0.757, s2 0.311, s3 0.59, s4 0.719, s6 0.731.

**Other checks:**

- EXIF, GPS, XMP and C2PA presence (a byte scan of the PNG `caBX` chunk or the JPEG APP11 JUMBF);
- size and aspect ratio;
- 100% face and skin crops, written to a temp folder.

**Flags:**

- **`arcface_below_threshold`** is for frontal shots only. Profile, mirror, phone-covered, partial, POV and no-person shots are exempt. The shot type comes from:
  - `--shot-type`;
  - otherwise the gen_image sidecar;
  - otherwise frontal.

  A large yaw adds a "probably a profile shot" note.
- **`no_face_detected`** (frontal shots).
- **`gps_present`.**
- **Lives-alone checks:**
  - `camera_not_self_shootable`;
  - `unexpected_face`: a face in a `rear-handheld` or `none` shot;
  - `multiple_faces`: more than one face in a flat shot. Without a sidecar the flag is `multiple_faces_check_location`.

  Every report repeats the lives-alone rule in `notes`.

`--fail-on-flag` makes it exit 3 when any image has a flag.
