# Demi Lena's flat: location bible (stage 1)

Canon as of 2026-12-03. Her flat is a renovated two-bedroom flat on the 2nd floor of an older red-brick block near Peckham Rye, South London. The interiors are modern-ish: white walls, natural oak floors, white-painted timber sash windows, and stylish but affordable furniture. It is lived-in but clean. Imperfections are small details only, never grime. She has no car; her bike lives in the hallway.

The pictures in `plates/` are the ground truth for the flat. When this text and an approved plate disagree, the plate wins, except where a caveat below says otherwise. Provenance (refs, prompt, endpoint, seed, estimated cost and status for every attempt) is in `plates/manifest.json`. Source photo credits are in `source/CREDITS.md`. All approved plates are on one page in `plates/contact_sheet.jpg`.

## Rules

1. **Never post a source plate as-is.** No source photo and no plate is ever posted on its own. Plates are backgrounds and references for generation only. The three source photos are Pexels images, so posting them would mean posting someone else's photo.
2. **Always pass 1–3 room plates plus the face references when generating.** Use the room's plates, chosen from the "which plate for which shot" table, as object or background references, and give each reference an explicit role in the prompt (for example "use image 2 for the room"). Put the face references in the character slots. Never generate a home shot from text alone.
3. **No reverse angles that no plate covers.** Only shoot towards walls that some approved plate shows. The coverage notes for each room list the walls that have no plate. If a shot needs one, make and approve a new empty plate first.
4. **Check every new image against the room's master plate, never against the previous post.** Drift compounds when outputs are checked against outputs.
5. **Flat-wide exclusions:**
   - musical instruments of any kind (no guitar, piano, keyboard or MIDI keyboard, or synth with keys);
   - a car, car keys or anything car-related;
   - a TV;
   - brand logos, and legible text of any kind (the only allowed exception is the whiteboard note "kick ↔ sidechain?" in the living room);
   - real artists' artworks;
   - house numbers, street signs or anything else that identifies the street;
   - mould, peeling paint, dirty dishes, clutter piles.
6. **Her music gear is limited to:**
   - a laptop;
   - black over-ear headphones;
   - a small unbranded pad-and-knob controller (a 4x4 pad grid plus knobs, no piano keys);
   - an audio interface;
   - two small speakers;
   - cables;
   - a desk lamp.

   No acoustic panels, bass traps or other room treatment (removed 2026-12-03; panels could only arrive later as a deliberate story event). Music gear lives in the studio only. The living-room desk is her AI-engineering (day-job) desk.
7. **Identity text stays separate from room text.** Reuse the fixed room description below word for word, and change only the action, the time of day and the movable objects.

## Floor plan

Approximate sizes are in metres. North is at the top. The flat runs the full depth of the block: the east side faces the street and the west side faces the rear gardens.

```
                         communal stairwell / landing
                                    |  front door (N end of hall)
                         +----------+--D---+---------------+
   W  rear               | BATHROOM |      |   KITCHEN     |   E  front
                         | 2.5x2.4  D      D   3.0x2.4     |
             [frosted    |          | HALL |               | [sash over sink]
              sash]      +----------+ 1.1  +---------------+
                         | STUDIO   | x5.4 |   BEDROOM     |
                   [sash]| 2.5x3.0  D      D   3.0x3.0     | [sash]
                         | desk on  |      | wardrobe on W |
                         | S wall   |      | wall, bed head|
                         |          |      | on N wall     |
                         +----------+--D---+---------------+
                         |            LIVING ROOM          |
            [window B,   |   6.6 x 3.7, dual aspect        |  [window A,
             trees]      | desk + whiteboard     dining    |   red-brick block]
                         | (NW corner)           table (E) |
                         |      sofa against the S wall    |
                         +---------------------------------+
   D = door.
   Sizes are E-W x N-S. Both columns are 5.4 m N-S; the width is 2.5 + 1.1 + 3.0 = 6.6 m E-W.
   2nd floor. The living room's S wall is the block's end wall (no window).
```

**What the windows show (as rendered in the approved plates):**
- **Kitchen and bedroom (east):** an ornate red-brick terrace with white sash windows, behind leafy trees.
- **Studio (west):** a very similar ornate red-brick terrace, behind trees.
- **Living-room window A (east, dining end):** a plainer three-storey red-brick block with white-framed windows, behind trees.
- **Living-room window B (west, desk end):** dense trees only.
- **Bathroom:** frosted glass.

Canon reading: both sides of the block face older red-brick terraces across tree-lined gardens and the street. The plainer block is the one diagonally opposite the living room's corner. Nothing is legible in any view.

- **Window walls.**
  - East (front, morning sun): living-room window A at the dining end, the bedroom and the kitchen.
  - West (rear, afternoon and evening light): living-room window B at the desk end, the studio and the bathroom (frosted).
- **Adjacency.**
  - The hall runs north to south from the front door to the living-room door, which is in the middle of the living room's north wall.
  - On the west side of the hall: the bathroom door (near the front door), then the studio door.
  - On the east side of the hall: the kitchen door (near the front door), then the bedroom door.
- **Canon decision.** The source photos make the living room look dual-aspect, with windows on the two short walls and the sofa on the long wall between them. The rest of the plan follows from that. It is placeholder geometry, but it is consistent with every approved plate.

## Rooms

How each room section is laid out:
- **Fixed** objects never move or change.
- **Movable** objects can change position or state from post to post.
- **Excluded** objects never appear (on top of the flat-wide list above).
- "Frame-left" and "frame-right" refer to the named master plate.

### Living room (`plates/living/`)

The master plates are `living_01` and `living_02`, both edits of the source photos.

**Fixed:**
- Two white sash windows with sheer patterned curtains and strings of small globe lights:
  - Window A, east, dining end: the view is a plain red-brick block with white windows behind trees.
  - Window B, west, desk end: the view is trees.
- A beige three-seat sofa against the south wall, with navy and two red embroidered floral cushions.
- Five black frames above the sofa: a line-drawn hand, terracotta and sage washes (large), pencil leaves, and an ochre circle over a blue block. A navy and blush triangles print hangs on the pier beside window B.
- Three frames leaning on the sofa back: a charcoal brushstroke, pencil rings, and a grid of small squares.
- A tall palm in a woven basket in the south-west corner, and stacked bentwood stools at the west end of the sofa.
- Wooden coffee table on a blue rug.
- At the east end: a rustic plank dining table with four black shell chairs and a silver task floor lamp.
- In the north-west corner: a reddish-wood desk with black legs and a black mesh office chair. The whiteboard hangs on the west wall beside window B, with a gold-pot alocasia on the sill.
- North wall: a white panelled door to the hall, roughly central; a light-oak sideboard with a mushroom table lamp, books and a trailing pothos; and an abstract print (orange, blue and grey) above it.
- A rattan pouf, and a black mesh back-support on the floor under window B.

**Movable:**
- black over-ear headphones (usually on the sofa);
- the two mugs (grey ribbed, off-white);
- the closed plain-silver laptop;
- the grey power bank and white charging cable;
- the grey hoodie (usually over the desk chair);
- a notebook, keys and her phone on the dining table;
- cushion arrangement;
- whiteboard content: the current notes are signal-flow boxes, equations, a waveform and "kick ↔ sidechain?".

**Excluded:**
- TV;
- studio gear (speakers, pad controller), and acoustic panels anywhere in the flat;
- any instrument;
- posters with words;
- branded tech.

**Light states:**
- **Morning (default; the source photos show this):** low sun through window A throws crisp patches across the sofa cushions and floor. Window B is bright green and backlit through the sheers.
- **Overcast:** flat, cool, even light from both ends; the sheers glow white; soft shadows; the rug reads blue-grey.
- **Night:** the mushroom lamp on the sideboard plus the globe string lights give warm pools. The silver task lamp is optional. The laptop screen glow is the only cool light. Both windows are dark with faint street-lamp orange at window A.

**Which plate for which shot:**

| Shot | Reference plates |
| --- | --- |
| Sofa selfie or sitting on the sofa (front camera, background behind her = the art wall) | `living_05_window-corner`, `living_01` |
| Wide establishing shot / dining table / morning sun | `living_01_dining-sofa-window` |
| Working at the AI desk, whiteboard in shot | `living_02_window-desk-sofa`, `living_03_sofa-view` |
| Seen from the sofa (her at the desk, or the room in front of her) | `living_03_sofa-view` |
| Seated selfie at the desk (background = room towards the dining end) | NOT COVERED. See below. |

**Caveats:**
- In `living_03` the whiteboard note is slightly garbled ("kick ↔ sidechain?" reads imperfectly). Use `living_02` for whiteboard close-ups.
- The floor reads warmer and more honey-coloured than the other rooms' light oak. That's acceptable as "same oak, more sun", but don't push it darker.

**Coverage:** there is no approved plate of the view from the desk chair looking down the room towards the dining end. Two Nano Banana attempts returned no image. A GPT-image version plus two fix passes kept rotating the dining table and adding chairs, so the plate was rejected. Until one is approved:
- Don't shoot desk-chair selfies with the dining end behind her.
- Seated desk shots should face the desk and wall (`living_02`, `living_03`), or be taken from the sofa side (`living_03`).
- `living_01` is the canonical record of the dining table: long side facing the sofa, four black chairs.

### Bedroom (`plates/bedroom/`)

The master plate is `bedroom_01`, an edit of the source photo.

**Fixed:**
- A three-door mirrored wardrobe along the west wall, used for mirror selfies.
- A narrow white open shelving tower to the right of the wardrobe.
- A white glass-panel unit at the far left of the wardrobe.
- A black geometric wire pendant with an exposed bulb.
- A double bed with no headboard: pillows (beige and cream) rest against the plain north wall.
- A light-wood bedside table between the bed and the shelving corner, with a cage-bulb lamp (gold cap), a black alarm clock and a cutting in a glass.
- A white sash window on the east wall, right of centre when facing it, with a roller blind. The view is leafy trees and a red-brick terrace with white windows.
- Light oak floor.

**Movable:**
- duvet state (rumpled or pulled back);
- the plain grey hoodie;
- her phone on its white cable;
- a plain dusty-blue book (no title);
- a glass of water (on the bedside table);
- pillow arrangement.

**Excluded:**
- a headboard;
- TV;
- a desk;
- instruments;
- posters;
- laundry piles;
- anything readable on book covers.

**Light states:**
- **Morning (default):** warm direct sun through the east window; the room is bright and warm-white; soft shadows on the duvet.
- **Overcast:** cool, soft, slightly grey white walls; the mirror reflections are low-contrast.
- **Night:** the bedside cage-bulb lamp is warm and low, with the wire pendant optional (it casts a strong geometric shadow pattern on the ceiling). Phone-screen glow for in-bed shots.

**Which plate for which shot:**

| Shot | Reference plates |
| --- | --- |
| Mirror selfie | `bedroom_03_mirror-front` (+ `bedroom_01`) |
| In-bed or sitting-on-bed selfie (front camera) | `bedroom_04_pillow-selfie` |
| By the window / morning light | `bedroom_02_window-wall` |
| Establishing shot / bed + wardrobe | `bedroom_01_wardrobe-mirror` |

**Caveats:**
- `bedroom_03` renders the unit left of the wardrobe as open shelving rather than the glass-panel unit in `bedroom_01`. Keep that edge cropped in mirror selfies.
- There is only one bedside table, on the wardrobe side of the bed head. `bedroom_02` was corrected so that none appears on the window side.

**Coverage:** the south wall (the door side) has no direct plate; it appears only as the mirror's edge. Don't shoot towards it.

### Studio, second bedroom (`plates/studio/`)

It's her spare second bedroom, which happens to have a desk in it. It is NOT a treated studio. She is a total beginner, so the room is a spare room with a laptop set-up on the desk, a few boxes she hasn't unpacked and the clothes airer stored in the corner. It looks tidy-ish and lived-in, never messy or grim. We still call it "the studio" for short.

The master plate is `studio_01_doorway`, generated. It was cleaned of the MIDI keyboard after the no-instruments canon change.

**Revision, 2026-12-03:** all four plates were edited (minimal-change Nano Banana 2.1 edits, with the new `studio_01` passed as the reference for the other three). The edits removed every acoustic panel (two above the desk and one on the north wall), which leaves plain white wall. They also added a small taped postcard above the desk, a folded clothes airer and two stacked cardboard boxes. The panelled versions are kept in `plates/studio/_superseded/`.

**Fixed:**
- A white sash window on the west wall, just right of centre seen from the door. It has a sheer curtain, a radiator below, and a view of trees and red-brick backs.
- A desk along the south wall (frame-left from the door): light-oak top, black metal legs. On it:
  - two small black speakers on grey foam pads;
  - the laptop on a stand;
  - a black audio interface;
  - the pad-and-knob controller;
  - a black clamp anglepoise lamp;
  - a power strip and cables underneath.
- Plain white walls. The only thing on them is one small unframed postcard (a soft blue and pale-orange abstract with mountains and a sun, no text), taped up with masking tape on the wall above the desk, above the laptop.
- A low white shelf on the north wall with a few books, a pilea plant, a folded blanket and slippers.
- Spare-room things in the corner between the radiator and the window end of the shelf:
  - a white metal clothes airer, folded flat and leaning against the window wall;
  - two plain brown cardboard boxes stacked in front of it, closed with tape, with no print.
- A black mesh office chair on a small pale rug.
- The door in the east wall at the desk end.

**Movable:**
- the charcoal hoodie (usually over the chair);
- the off-white ribbed mug;
- black over-ear headphones;
- the position of the controller;
- laptop screen content (a dark music-production arrangement view, never with readable text);
- the clothes airer: folded in its corner by default; it can be opened up with a bit of drying laundry as an ordinary-life detail, never piled high;
- the cardboard boxes: they can be opened or unpacked over time, always plain, with no print or text.

**Excluded:**
- acoustic panels, bass traps, foam or any other room treatment (removed 2026-12-03; they can arrive later only as a deliberate story event);
- speakers or studio monitors bigger than the current two small ones;
- any instrument or keyboard (no MIDI keyboard, piano, guitar, or synth with keys);
- anything that looks "pro studio": racks, mixing desks, mic booths, studio furniture;
- branded gear;
- RGB or LED gamer lighting;
- posters;
- a bed, a second chair, or clutter piles (the boxes and the airer stay tidy in their corner).

**Light states:**
- **Morning:** the room faces west, so there's no direct sun. Cool, soft, indirect light; the trees outside are bright; the room is a little dim and blue.
- **Overcast (default; the plates show this):** soft grey-white window light from the right of the desk; neutral colours.
- **Golden-hour alternative:** low warm sun from the west window rakes across the desk and the bare wall above it. This happens only in the evening, because the room faces west.
- **Night (the signature look):** room lights off, only the desk lamp (warm bulb) and the cool laptop screen glow on her face. The walls fall into shadow; the window is a dark blue-black rectangle. iPhone night-mode noise.

**Which plate for which shot:**

| Shot | Reference plates |
| --- | --- |
| Side view of her at the desk (the most-repeated shot; phone propped near the door) | `studio_02_desk-side` + `studio_01` |
| Hands on the controller / over-the-shoulder / desk detail | `studio_04_desk-pov` |
| Seated selfie at the desk (front camera, background behind the chair) | `studio_03_chair-selfie` |
| Establishing shot | `studio_01_doorway` |

**Caveat:** `studio_02` is close to the master's viewpoint (from the door end) rather than a strongly lateral angle. It works for profile shots, but a true 90° side view would show the door wall, which no plate covers.

**Coverage:** there is no plate of the east wall (the door wall), so don't shoot towards the door from the window.

### Kitchen (`plates/kitchen/`)

The master plate is `kitchen_01_doorway`, generated.

**Fixed:**
- A small U-shaped galley.
- Matt sage-green flat-front cabinets with steel bar handles, an oak-effect worktop and white rectangular tiles.
- An inset stainless sink with a chrome mixer under the east sash window, with a herb pot and a small plant on the sill.
- Frame-left from the door: a black four-zone ceramic hob, a stainless chimney hood and a built-in oven.
- Frame-right: a washing machine under the counter, and a tall white fridge-freezer by the door with an abstract postcard on it.
- White UK flat-plate switched double sockets (three-pin).
- Light oak floor with a striped runner.
- The door from the hall in the west wall.

**Movable:**
- the plain white kettle;
- a plain cream utensil jar with wooden spoons;
- a bamboo chopping board;
- a fruit bowl (lemons, bananas);
- two mugs and a cafetière;
- a tea towel on the oven handle.

**Excluded:**
- brand logos on appliances;
- dirty dishes;
- an island;
- non-UK sockets;
- clutter.

**Light states:**
- **Morning (default):** bright east light through the sash; window backlight with the worktop catching the sun.
- **Overcast:** flat white light; the sage looks greyer.
- **Night:** a warm overhead ceiling light; the window is black with reflections.

**Which plate for which shot:**

| Shot | Reference plates |
| --- | --- |
| Morning kettle or mug shot, half-awake selfie at the counter | `kitchen_03_counter` |
| Establishing shot / leaning on the counter facing the window | `kitchen_01_doorway` |
| Front-camera selfie with her back to the window (background = the door end) | `kitchen_02_reverse-to-door` |

**Coverage:** all four walls are covered.

### Bathroom (`plates/bathroom/`)

The master plate is `bathroom_01_doorway`, generated.

**Fixed:**
- A white bath along the west wall, with a chrome shower and a single clear glass screen.
- White metro tiles in a brick pattern, full height around the bath.
- A small frosted sash window above the bath (no view).
- A wall-hung basin with a chrome tap and a white single-door mirror cabinet above it, on the south wall (frame-left from the door).
- A white toilet and a chrome ladder towel rail on the north wall (frame-right).
- Large white tiles to half height elsewhere, and pale grey floor tiles.
- The door in the east wall, with a chrome hook.

**Movable:**
- grey towels and the bath mat;
- plain amber and white bottles with no labels;
- a ribbed toothbrush cup;
- a pothos plant.

**Excluded:**
- labelled or branded products;
- mould or limescale;
- clutter;
- any view through the window;
- a person or phone in the mirror on the empty plates.

**Light states:**
- **Morning:** the room faces west, so the frosted window gives soft, slightly cool diffuse light. Bright white tiles, no hard shadows.
- **Overcast (default; the plates show this):** flat grey-white light through the frosted glass; the tiles look a touch grey.
- **Night:** a cool-white ceiling light with harsher shadows; the frosted glass is dark.

**Which plate for which shot:**

| Shot | Reference plates |
| --- | --- |
| Bathroom mirror selfie | `bathroom_02_mirror-cabinet` (+ `bathroom_01`) |
| Establishing shot | `bathroom_01_doorway` |
| Background towards the door | `bathroom_03_reverse-to-door` |

**Coverage:** all four walls are covered.

### Hallway (`plates/hallway/`)

The master plate is `hallway_01_to-front-door`, generated.

**Fixed:**
- A narrow north–south hall, about 1.1 m wide and 5.4 m long, with light oak boards.
- A white six-panel front door at the north end, with a coir mat.
- Four black coat hooks on the wall beside the front door, and a light-wood two-tier shoe rack below them.
- A dark-green steel commuter bike with mudguards, no decals, leaning on the east wall near the front door.
- A round wood-framed mirror on the west wall.
- A slim white radiator, and ceiling downlights with a smoke alarm.
- White panelled doors:
  - west wall: the bathroom (north end), then the studio;
  - east wall: the kitchen (north end), then the bedroom;
  - south end: the living room, usually open.

**Movable:**
- coats (a dark wool coat, a black rain jacket);
- a canvas tote;
- shoes (plain white trainers, black ankle boots, slides);
- which doors are ajar.

**Excluded:**
- a car or car keys;
- a parcel pile;
- legible post;
- branded shoes or bike;
- a pram;
- clutter.

**Light states:**
- **Morning:** warm sun spills across the floor from the open bedroom and kitchen doors (east). The living room at the south end glows brightest.
- **Overcast (default; the plates show this):** a little dimmer than the rooms, with even grey daylight from the open doors.
- **Night:** warm ceiling downlights; doors mostly closed.

**Which plate for which shot:**

| Shot | Reference plates |
| --- | --- |
| Leaving or arriving, coat, bike | `hallway_03_hooks-bike`, `hallway_01_to-front-door` |
| Hallway mirror or walking in from the front door | `hallway_02_to-living-room` |

**Coverage:** both ends are covered.

## Known gaps and open items

- The persona brief ("fairly modern apartment block") and `R2_HOME` in `tools/bakeoff.py` ("newer apartment block", "modern double-glazed windows") still describe the old canon. Update them to match this bible. I didn't edit them in this stage.
- Plates exist for daytime only. Night and overcast states are described in text above, but no plate shows them yet. A night plate for the studio desk is the obvious next one to add.
- The geometry is plausible, not measured. A later stage could build a simple 3D blockout to lock it down.

## How to regenerate

`tools/plates.py` reuses `tools/bakeoff.py` for fal access and image saving. It reads job definitions from itself and from `tools/plates_jobs.json`, logs every attempt to `plates/manifest.json`, and enforces a spend cap from estimated costs. The contact sheet comes from `tools/contact_sheet.py` (`uv run --with pillow python tools/contact_sheet.py assets/locations/flat/plates`).

## Known gaps (2026-12-04)
- **Props alignment run interrupted.** `studio_04_desk-pov` was updated to the canon pad controller (`assets/belongings/`). `studio_01_doorway`, `studio_02_desk-side` and the hallway plates are **not yet aligned**: their controllers may show extra buttons or 20 pads, and the hallway coat reads dark brown instead of the canon black.
- When generating from those plates, always pass the `pad-controller` / `coat-black` props.
- Re-align those plates before any post where the controller or coat is prominent.
