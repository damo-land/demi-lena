---
name: reviewing-images
description: Quality gate for every generated (or creator-supplied) image or video frame before it can be used in a Demi Lena post. Checks identity, canon, physics/proportions, handedness, realism, privacy and AI-disclosure readiness, and returns pass/fail with reasons. Use whenever an image or clip is about to go into a draft or post, or when the user says "review this image".
---

# Reviewing images (must pass before any post)

The output is a verdict per image: **PASS**, **FIX** (re-roll with a specific prompt change) or **REJECT**, with a one-line reason for each failed check. Any must-fail item means the image cannot be posted.

## 1. Automated pre-checks

Run `tools/review_image.py <image>` (see `tools/README.md`). It reports:
- ArcFace similarity to the reference portrait (frontal faces are flagged below 0.65);
- EXIF/GPS and C2PA presence;
- size and aspect ratio;
- 100% face and skin crops to inspect.

## 2. Look at it yourself at full resolution (Read the file; zoom crops)

| # | Check | Must-fail if… |
|---|---|---|
| 1 | **Identity** | She doesn't read as the same woman as `assets/photos/demi lena.JPG` and `assets/profile/profile_v1.jpg`. Check face shape, the light freckles across nose and cheeks, pale blue-grey eyes, auburn hair. She looks older than about 33 or younger than about 27. |
| 2 | **De-glam** | Sultry or seductive gaze, posed model stance, catwalk stride, glossy lips or visible makeup, sexualised framing |
| 3 | **Canon** | Any **musical instrument** (guitar, piano/keyboard keys, keyed synth). Non-black clothing in more than a minor way (it's a habit, not a rule). Glamorous outfits. A car. Anything contradicting `assets/Demi Lena — Persona Brief.md` |
| 4 | **Room fidelity** (flat shots) | Furniture, colours, layout or window differ from the plates named in `assets/locations/flat/README.md`. Excluded objects appear. A bed in the studio. Wrong floor level (cars at window height: she's on the 2nd floor). |
| 4b | **Prop consistency** | A recurring item doesn't match `assets/belongings/` (README + `contact_sheet.jpg`): the pad controller isn't exactly 16 pads in a 4x4 grid with 9 knobs (6 + 3); the laptop isn't the plain-lidded silver-grey 14" on its stand, or its lid is too tall; the phone isn't in the thick matte black case with one small lens (no camera island); colours or materials are off (black hoodie, ribbed off-white mug, black long coat, dark-green bike, cream canvas tote). New gear that isn't in the acquisitions log. Check against the belongings refs, not against earlier posts. |
| 5 | **Proportions and scale** (she's 171 cm) | A laptop lid taller than about chin height when she's seated close (a real one is about 20–22 cm). A UK door that isn't about 27 cm above her head. A worktop not at about hip height. A desk not at about 73 cm. Mugs, controllers or speakers the wrong size for her hands and head. |
| 6 | **Hands and handedness** (right-handed) | More or fewer than 2 hands. A held object with no hand holding it. Merged or extra fingers. In a front-camera selfie the phone arm isn't on the image's LEFT. In a mirror selfie the phone isn't on the image's RIGHT. Outside selfies, dominant actions (trackpad, knobs, pen, mug) are in her left hand. In handheld selfies a mug goes in her LEFT hand. Visible nails without the canon short, chipped black polish (images from 2026-12-05 on), or polish that looks fresh, glossy or long like a salon manicure. |
| 6b | **Self-shot only** (she lives alone) | The shot needs a second person: a third-person candid at home, or a "friend took this" angle. Another person appears in the flat. A propped or timer shot must look like a fixed phone position (shelf, desk or tripod height), not a photographer moving around her. |
| 7 | **Physics and continuity** | Impossible reflections (the mirror must show a consistent reverse view). Shadows that disagree with the light source. Floating objects. Plait parting or freckles mirrored compared with recent posts. |
| 8 | **Phone realism** | Studio lighting, CGI or plastic skin, cinematic depth of field or colour grade, too clean for night mode. It should look like a casual iPhone photo: noise, mixed light, imperfect framing. |
| 9 | **Text, logos and products** | Legible text that wasn't intended, garbled text, real brand logos, and lookalike real products (a recognisable iPhone camera island, a branded controller or laptop logo) |
| 10 | **Privacy** | Real street names, house numbers, identifiable façades or landmarks near "home", real people's faces in the background, GPS EXIF on creator-supplied photos (strip it) |
| 11 | **Disclosure readiness** | A generated image must be flagged for the Instagram AI label in the draft. Keep the C2PA original in the draft folder as provenance. |

## 3. Video clips (extra checks)

Extract frames: first, about 25%, middle, about 75%, last.
- No new objects appear and none disappear. **A start-frame-only clip is an automatic reject.**
- The face stays consistent across frames.
- The end frame is reached.
- Audio is stripped.
- The phone look has been applied (`tools/phoneify.py`).
- Length is 5–13 s.

## 4. Verdict format

```
<file>: PASS | FIX | REJECT
- failed: #5 laptop lid ≈1.8× head height → re-roll with body-relative size cue
- notes: ArcFace 0.74 (frontal), C2PA present, no EXIF GPS
```

At most 2 FIX re-rolls per image, then REJECT and pick another concept. Log the verdicts in the draft's `post.json`.

New failure types the user spots go into this table (and into memory). The user should never have to catch the same thing twice.
