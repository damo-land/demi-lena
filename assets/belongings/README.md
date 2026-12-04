# Demi Lena's belongings: prop bible (stage 1)

Canon as of 2026-12-03. These are the recurring objects that must look the same in every generated image. The descriptions are based on what the approved plates and images already show (`assets/locations/flat/plates/`, `assets/generated/in_flat_test/s1, s3, s4, s5`, `posts/drafts/2026-12-03-day-one/01_studio_closed` and `02_mirror`, `assets/generated/gen_image/park_walk`). Where those sources disagree, the decision is recorded below.

- **Machine copy:** `belongings.json`. `tools/gen_image.py` (`props` field) and the contact sheet read it, so keep it in sync with this file. Its `description` and `do_not` fields go into prompts verbatim; bookkeeping goes in `notes`, which is never injected.
- **References:** `refs/`. Files named `<id>__crop_<source>.jpg` are free PIL crops; `<id>__render*.png` are clean Nano Banana 2.1 renders, each with a provenance sidecar `.json`. Rejected renders are in `refs/_rejected/`, and the local pad-grid correction is in `refs/_work/`.
- **Overview:** `contact_sheet.jpg` shows every item's references with ids. **PIPELINE** marks the reference that `gen_image.py` sends.
- **Regenerate:** `tools/belongings_refs.py` (`crops`, `render JOB`, `sheet`).

## Rules

1. **Generic and unbranded.** No logos, no legible text, and nothing that reads as a real product (no camera island, no lid emblem, no branded controller).
2. **The reference wins over the plates for these objects.** Several plates are inconsistent (the pad controller especially). When generating, pass the prop with `props` and check the result against this file, never against a previous post.
3. **New gear only enters through a dated story event** (bought, unboxed, struggled with), and is logged in the acquisitions log at the bottom. Nothing appears silently.
4. **Scale is relative to her body:** she is 171 cm, right-handed, with average hands. Sizes below are given that way.

## Inventory

### Music

#### `laptop`
- **Looks like:** a slim, generic 14-inch laptop in plain silver-grey brushed aluminium (it reads mid-grey in shade), with rounded corners, black keys with no legends, a large trackpad and a thin black screen bezel. The lid is plain metal with no logo, emblem or sticker. It sits on a low, angled silver aluminium stand. The screen shows a dark music arrangement view with coloured clip blocks and nothing readable.
- **Size:** the open lid is about 21 cm tall, about her hand plus wrist. Seated close, the top of the lid is at most at her chin.
- **Lives:** the studio desk, centre, on its stand between the speakers. The closed plain-silver laptop listed as movable in the living room is the same machine; no separate work laptop is canon.
- **References:** `refs/laptop__render_v2.png` (open and closed, PIPELINE); crops `laptop__crop_studio04-open.jpg` and `laptop__crop_day1-closed.jpg`.
- **Do not:**
  - a logo or emblem on the lid (the day-1 closed crop shows a faint one: don't copy it);
  - legible key legends or Mac-specific keys;
  - readable screen text;
  - a lid taller than her chin;
  - any other colour.

#### `pad-controller`
- **Looks like:** a small, generic USB pad controller, a thin matte black slab.
  - **Pads:** **exactly 16 square pads in a 4 x 4 grid**, soft off-white translucent rubber, unlit. There's a plain empty black strip to the right of the grid.
  - **Knobs:** **exactly 9 small black ribbed knobs** with white indicator lines: a front row of 6 across the width, plus a back row of 3 behind the right-hand half.
  - **Nothing else:** no buttons, no screen, no faders, no piano keys. One black USB cable leaves the back right edge.
- **Size:** about 25 x 27 x 3 cm, like a large hardback book. Her two hands side by side cover the pad grid.
- **Lives:** the studio desk, in front of the laptop stand and slightly right of centre, so her right hand is on the knobs.
- **References:** `refs/pad-controller__render_v3.png` (PIPELINE); crop `pad-controller__crop_studio04.jpg`. The crop shows the plate's wrong 5 x 4 grid; its knobs match.
- **Do not:**
  - any pad count other than 16 in a 4 x 4 grid;
  - any knob count other than 9 (6 + 3);
  - keys, button rows, a screen or faders;
  - RGB or coloured pads;
  - a logo.

#### `speakers`
- **Looks like:** two small matte black two-way monitors with softly rounded front edges. Each has a woofer of about 10 cm with a dark grey cone and a small dome tweeter above it, and sits on a grey foam pad. No logo, no LEDs, no grille.
- **Size:** about 25 cm tall, about her forearm from elbow to wrist.
- **Lives:** the studio desk, one at each end. The right one stands in front of the lamp clamp.
- **References:** `refs/speakers__crop_studio04-left.jpg` (PIPELINE) and `speakers__crop_studio04-right.jpg`.
- **Do not:** bigger monitors, a third speaker or a sub, coloured cones, logos or LEDs.

#### `audio-interface`
- **Looks like:** a small matte black desktop box with a thin silver trim round the front panel. The front has an input jack on the left (usually with a black cable plugged in), a headphone jack in the middle, a large brushed-silver volume knob, and a small silver knob at the right. No colour, no screen, no meters, no text.
- **Size:** about 18 x 11 x 4.5 cm, smaller than a paperback lying flat.
- **Lives:** the studio desk, between the left speaker and the laptop stand.
- **References:** `refs/audio-interface__crop_studio04.jpg` (PIPELINE).
- **Do not:** a red or coloured case, a rack unit or mixer, meters or printed labels.

#### `headphones`
- **Looks like:** closed-back over-ear headphones, all matte black: large oval cups with thick black faux-leather cushions, a padded headband, slim black sliders and a thin black cable. No metal accents, no coloured parts, no logo.
- **Size:** each cup is about the size of her palm.
- **Lives:** the studio desk to the right of the controller, hooked over the studio chair, or around her neck. Sometimes on the living-room sofa.
- **References:** `refs/headphones__render.png` (PIPELINE); crops `headphones__crop_studio04.jpg` and `headphones__crop_day1-chair.jpg`.
- **Do not:** on-ear headphones or earbuds, silver or coloured parts, a logo, a gamer mic.

### Desk and daily

#### `desk-lamp`
- **Looks like:** a black to dark-charcoal matte metal anglepoise: a dome shade with a ventilated cap and slot vents, two arm sections with exposed springs, clamped to the back right edge of the desk beside the right speaker. It has a warm bulb at night.
- **Size:** with the arm raised, about her forearm plus hand above the desk.
- **Lives:** the studio desk, back right corner.
- **References:** `refs/desk-lamp__crop_studio04.jpg` (PIPELINE) and `desk-lamp__crop_day1-on.jpg` (lit).
- **Do not:** a white, brass or coloured lamp, an LED bar or ring light, a floor lamp.

#### `mug`
- **Looks like:** an off-white, warm light-grey matte stoneware mug with **fine vertical ribs** all round and a rounded C-shaped handle. Plain, no print.
- **Size:** about 9 cm tall. It fits in one hand and is a bit shorter than her hand.
- **Lives:** the studio desk, front left of the controller; the kitchen counter in the morning. She holds it in her right hand, or in her LEFT hand in a handheld selfie.
- **References:** `refs/mug__crop_studio04.jpg` (PIPELINE) and `mug__crop_day1-tea.jpg`.
- **Do not:** a smooth mug (s4 shows a smooth cream one, a one-off), print or logos, a mug bigger than her hand. The flat bible's other mugs (the grey ribbed mug in the living room, the kitchen pair) still exist; this is *her* mug, the one that recurs.

#### `phone`
- **Looks like:** an ordinary generic smartphone in a **thick, plain matte black silicone case** with soft rounded edges.
  - **Back:** **one small round lens** with a tiny flash beside it, both inside one small rounded cut-out of the case in the top-left corner (seen from behind). Nothing else on the back: no camera island, no multi-lens bump, no logo. The cut-out matches s3. In mirror selfies the lens shows in the phone's top corner, as in s3 and `02_mirror`.
  - **Front:** plain black glass with thin bezels and a small earpiece slit.
- **Size:** about 15 cm tall, the size of her hand.
- **Lives:** in her right hand; on the dining table; on its white cable on the bedside table.
- **References:** `refs/phone__render.png` (back and front, PIPELINE); crops `phone__crop_s3-mirror-back.jpg` and `phone__crop_day1-mirror-back.jpg`. The front view has no approved crop, so it can only be checked against this text.
- **Do not:** a multi-lens island or square module, a logo, a coloured or clear case, a recognisable real model.

### Clothes

#### `hoodie-black`
- **Looks like:** an oversized plain black cotton-fleece **pullover** hoodie, soft and slightly faded, with dropped shoulders and sleeves past the wrist. It has a lined hood, two flat black drawcords with black tips, a kangaroo pocket, and ribbed cuffs and hem. No zip, no print.
- **Size:** the hem sits below her hip.
- **Lives:** on her (the canon default outfit); the bedroom.
- **References:** `refs/hoodie-black__crop_day1-mirror.jpg` (PIPELINE), `hoodie-black__crop_s5-hallway.jpg` and `hoodie-black__crop_s1-sofa.jpg`.
- **Do not:** a zip, grey, a print or logo, a fitted or cropped cut. The charcoal zip hoodie on the studio chair and the grey hoodie in the living room and bedroom are different garments.

#### `tee-black`
- **Looks like:** an oversized plain black cotton crew-neck T-shirt, slightly faded, with dropped shoulders. No print.
- **Size:** sleeves to the elbow, hem at the hip.
- **Lives:** on her (warm evenings, studio nights).
- **References:** none yet; no approved image shows it. The text description is injected without an image.
- **Do not:** prints or band logos, a fitted or cropped cut, a V-neck.

#### `knit-black`
- **Looks like:** an oversized black crew-neck jumper in a **medium-chunky soft knit** with visible texture and dropped shoulders. Ribbed neck, cuffs and hem.
- **Size:** sleeves past the wrists, hem at the hip.
- **Lives:** on her (cold mornings, the kitchen, under the coat outside).
- **References:** `refs/knit-black__crop_s4-kitchen.jpg` (PIPELINE; cropped to leave out the non-canon smooth mug) and `knit-black__crop_s3-mirror.jpg` (the same jumper; it reads finer in soft light).
- **Do not:** cable-knit or pattern, a turtleneck or V-neck, a cropped cut.

#### `coat-black`
- **Looks like:** a long, plain **black** wool coat, slightly oversized and single-breasted, with notched lapels and black buttons. No belt.
- **Size:** mid-calf on her.
- **Lives:** the hallway coat hooks; on her outside.
- **References:** `refs/coat-black__crop_park.jpg` (PIPELINE; sleeve and lapel only, cropped to leave out the scarf, which isn't inventoried).
- **Do not:** dark brown, a puffer or trench, a belt or fur collar. The coat in s5 and on the hallway plate reads charcoal-brown; even with those refs, make it black.

#### `joggers-black`
- **Looks like:** loose black cotton-fleece joggers with a relaxed straight leg, an elastic waist and ribbed ankle cuffs that bunch slightly. No stripes.
- **Lives:** on her at home, with the hoodie.
- **References:** `refs/joggers-black__crop_day1-mirror.jpg` (PIPELINE).
- **Do not:** side stripes or logos, a skinny or leggings cut, grey.

#### `socks-grey`
- **Looks like:** plain mid-grey marl crew socks, slightly slouched.
- **Lives:** on her feet at home (no shoes indoors).
- **References:** `refs/socks-grey__crop_day1-mirror.jpg` (PIPELINE).
- **Do not:** patterned, white or coloured socks, logos.

### Out

#### `bike`
- **Looks like:** a dark bottle-green steel commuter bike with a diamond frame, a swept-back silver handlebar, brown faux-leather grips, a small silver bell and a brown sprung saddle. It has dark-green full mudguards with silver stays, silver rims with thin spokes, black tyres and black platform pedals. No decals.
- **Size:** the saddle is at about her hip height.
- **Lives:** the hallway, leaning on the east wall near the front door.
- **References:** `refs/bike__crop_hallway03.jpg` (PIPELINE) and `bike__crop_s5-hallway.jpg`.
- **Do not:** decals or brand names, another colour, a racing or mountain bike, drop bars.

#### `bag`
- **Looks like:** a plain natural (undyed cream) heavy cotton-canvas **tote** with two long shoulder straps. No print, no text.
- **Size:** worn on her shoulder, it hangs at hip level.
- **Lives:** the hallway, on the right-hand coat hook.
- **References:** `refs/bag__crop_hallway03-tote.jpg` (PIPELINE).
- **Do not:** print, slogans or shop logos, a backpack, a leather handbag.

### Spare-room items (studio)

| id | Fixed look | Lives | Reference | Do not |
| --- | --- | --- | --- | --- |
| `airer` | A white metal folding clothes airer, folded flat. When opened, it holds a little drying laundry only. | Leaning on the window wall, in the corner between the radiator and the shelf | `refs/airer__crop_studio03.jpg` | A heated or wooden airer; a laundry pile |
| `boxes` | Two plain brown cardboard boxes, stacked with the smaller on top, closed with tape, no print or text. | In front of the folded airer | `refs/boxes__crop_studio03.jpg` | Printed or branded boxes; shipping labels; more than two |
| `postcard` | A small unframed postcard with a white border: a soft blue and pale-orange abstract (blue mountains, pale orange sun, sandy foreground), no text. Taped at the top corners with two strips of masking tape. | On the wall above the laptop | `refs/postcard__crop_studio04.jpg` | A frame; any text; a different picture; more posters |

### Seen in approved images but not inventoried yet

These need an entry (and a decision) before they become recurring:
- the charcoal zip hoodie over the studio chair;
- the grey hoodie (living room and bedroom);
- the black chunky scarf (`park_walk`);
- the black rain jacket (hallway hooks);
- the washed-black wide-leg jeans and black Chelsea boots (s5);
- the white trainers and slides (shoe rack).

## Design decisions (2026-12-03)

- **Pad controller: 4 x 4 pads and 9 knobs.** No plate shows a clean 4 x 4 grid:
  - `studio_04` (the desk-detail plate): a misaligned 5 x 4 grid (20 pads), 9 knobs in a 6 + 3 layout;
  - `studio_01`: a larger rectangular grid with a button row;
  - `studio_02`: 4 columns of narrow pads, 12 knobs;
  - the day-1 draft: about 5 x 4 pads, 8 + 1 knobs and a button row.

  The 4 x 4 grid stays canon (persona brief, flat README rule 6). The knob count and layout come from `studio_04`, and 9 is also the majority across the plates. Two plain renders copied the plate's 20 pads, so the reference was made from render v1 in two steps:
  1. a local OpenCV correction removed the right-hand pad column (`refs/_work/`);
  2. a Nano Banana clean-up pass followed.

  The empty black strip to the right of the grid comes from that correction and is now canon. The plates themselves were not edited (see "Known gaps").
- **Mug: the off-white ribbed mug.** It's in the three studio plates that show the desk (`studio_01`, `studio_02`, `studio_04`) and in the day-1 draft. The smooth cream mug in s4 is treated as drift.
- **Bag: the tote, not a backpack.** The approved hallway plate already shows a natural canvas tote on the hooks, so the canon matches the existing asset.
- **Knit: the medium-chunky crew neck from s4.** It's the clearest view. s3's finer-looking jumper is read as the same garment in softer light.
- **Coat: black, from `park_walk`.** It's the only clearly black long coat. The s5 and hallway coat reads dark brown and is a known deviation.
- **Hoodie: the black pullover** (s1, s5, `02_mirror`). The charcoal zip hoodie in the studio plates is a separate, not-yet-inventoried garment.
- **Laptop: one machine.** The silver laptop in the living room is the same one; it's plain-lidded and generic.
- **Phone: lens placement** is taken from the approved mirror selfies. It shows top-right in the mirror, which is top-left seen from behind.

## Render log (`google/nano-banana-2.1/edit`, 2K, seed 31)

Each render was reviewed at full resolution against its crop and against the written canon (for counts).

| Render | Input | Verdict | Est. cost |
| --- | --- | --- | --- |
| `_rejected/pad-controller__render.png` | studio_04 crop | **REJECT**: 20 pads (5 x 4) copied from the plate; knobs 9 OK | $0.094 |
| `_rejected/pad-controller__render_v2.png` | studio_04 crop + "remove one column" | **REJECT**: still 20 pads | $0.094 |
| `pad-controller__render_v3.png` | v1 with the right-hand column removed locally | **PASS**: 16 pads (4 x 4), 9 knobs (6 + 3), no text | $0.094 |
| `_rejected/laptop__render.png` | studio_04 open + day-1 closed crops | **FIX**: shape, colour and stand right, plain lid; but legible key legends ("command", "option") and a logo-like tag on screen | $0.098 |
| `laptop__render_v2.png` | edit of v1 | **PASS**: blank keys (only generic arrow glyphs), screen text unreadable, lids plain | $0.094 |
| `headphones__render.png` | studio_04 crop | **PASS**: all matte black, oval cups, faux-leather pads, no logo | $0.094 |
| `phone__render.png` | s3 + day-1 mirror crops | **PASS**: thick matte black case, one lens + flash in a small rounded cut-out (the cut-out matches s3; the render adds only a tiny mic dot), no island, no logo. Front judged against text only. Note: the shape is close to a common single-lens phone; acceptable with no logo or home button. | $0.098 |
| `hoodie-black` (flat lay) | not rendered | Skipped: the remaining budget could not cover it under the $0.75 cap | - |

Total render spend: **$0.666** estimated (7 calls, logged in `logs/spend.jsonl` as tool `belongings_refs`).

## Using them in generation

Add `"props": ["laptop", "pad-controller", "headphones"]` to a `tools/gen_image.py` spec:
- Each prop adds its PIPELINE reference after the plates, labelled "her laptop: reproduce this exact design", and injects its fixed description and "never" list into the prompt.
- Prop refs are trimmed from the end (with a warning) to stay within GPT-image-2.5's 16-image limit.

See `tools/README.md`.

## Known gaps

- `studio_01`, `studio_02`, `studio_04` and the day-1 draft each show a different controller. Until the studio plates are re-edited to the 4 x 4 / 9-knob design, always pass `pad-controller` as a prop in studio shots.
- **Untested:** no image has been generated with `props` yet, so it's unverified that one prop reference beats two plates showing the wrong controller. Image inputs beat prompt text in the render tests, so re-editing the studio plates from `pad-controller__render_v3.png` is the recommended first follow-up.
- The coat on the hallway plate and in s5 reads dark brown.
- `tee-black` has no image reference.
- There is no render of `hoodie-black` laid flat yet (about $0.10).

## Acquisitions log

New gear enters only through a dated story event. Add a row here *and* to `belongings.json`.

| Date | Item | Story reason |
| --- | --- | --- |
| before 2026-12-03 | `laptop`, `pad-controller`, `speakers`, `audio-interface`, `headphones`, `desk-lamp`, `mug`, `phone`, `hoodie-black`, `tee-black`, `knit-black`, `coat-black`, `joggers-black`, `socks-grey`, `bike`, `bag`, `airer`, `boxes`, `postcard` | Owned before 2026-12-03 (the starting set) |
