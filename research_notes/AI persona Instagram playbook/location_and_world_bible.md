# Location continuity and the world/persona bible for "Demi Lena" (as of Dec 2026)

Scope: (a) how to keep the persona's flat, rooms, props and neighbourhood consistent across months of AI-assisted images; (b) how to structure a persona/world bible with continuity rules. Borrowing from film/TV, games, AI-creator practice and long-running fictional characters.

Source-quality legend used below: [primary] = official doc/company/union; [paper] = academic/arXiv; [trade] = industry press/education; [vendor] = promotional blog of a tool seller; [blog] = personal/independent blog; [fan] = fan wiki/fan site; [snippet] = claim taken from a search-result summary, page not fully fetched. For [snippet] items the URL is the likeliest match among the returned results, not a confirmed source for that exact sentence. Verify before quoting publicly.

---

## 1. Film/TV production: what continuity and location documents exist, and what fields they contain

### Takeaway
Film/TV splits continuity into (1) the script supervisor's shot-by-shot continuity report plus photos, (2) the set decoration department's inventory and continuity photos, and (3) the production designer's drawings (ground/floor plans, scaled elevations) and visual decks. There is no single standard template: every supervisor customizes forms. But the same fields keep appearing: scene/shot ID, time of day, set dressing, props, wardrobe, hair/make-up, photos taken immediately after the first take, and a floor plan that marks where each piece of furniture sits.

### Cited Findings
- The continuity report is a shot-by-shot record, usually a fresh sheet per shot. Several departments, including set dressing, use it to keep time progression and shot order in sync. Layouts vary and most supervisors customize their own forms. — [Continuity Supervisor, 4th ed. (O'Reilly), "Continuity Report Sheet"](https://www.oreilly.com/library/view/continuity-supervisor-4th/9780240516134/81_chapter74.html) [trade, snippet]
- Photos are standard practice. One recommendation is to photograph the set, props and actors right after the first take, because that setup anchors everything that follows. Photos go alongside written notes and forms. — [Backstage, "Day in the Life: What Does a Script Supervisor Do?"](https://www.backstage.com/magazine/article/script-supervisor-day-on-set-roe-moore-70610/); [Vassar script supervisor docs](https://pages.vassar.edu/film-majors/files/2016/03/script-super-docs.pdf) [trade/edu, snippet]
- Template collections such as StudioBinder's put "Set Dressing" in its own column next to Wardrobe, Props and Hair & Make-up in continuity notes. — [StudioBinder script supervisor forms](https://www.studiobinder.com/blog/script-supervisor-forms-template/) [trade, snippet]
- The union job description (IATSE Local 856) lists taking and maintaining continuity photos (paraphrase) among script supervisor duties. — [IATSE 856 Continuity Job Descriptions 2024](https://iatse856.com/wp-content/uploads/2023/07/Continuity-Job-Descriptions-2024.pdf) [primary, snippet]
- The set decorator side of the same union lists tracking inventory and documenting continuity with quick-reference photos as duties. — [IATSE 856 Set Dec job descriptions](https://www.iatse856.com/wp-content/uploads/2023/07/Set-Dec-Updated-job-descriptions-.pdf) [primary, snippet]
- Set decorators work from a floor plan supplied by production design. Set decorator Claire Kaufman (Oppenheimer, Little Women) describes marking every piece of furniture on a plan to manage placement. — [EP Production Lot interview](https://productionlot.ep.com/discussion/352/meet-the-set-decorator-a-conversation-with-claire-kaufman-oppenheimer-little-women) [trade, snippet]
- Props and set-dressing teaching guides describe continuity diagrams or floor plans that map where items sit, plus a log of changes made during the shoot. — [Fiveable, Props & Set Dressing](https://app.fiveable.me/production-i/unit-11/props-set-dressing/study-guide/Ky3L8GDtBxse7vMe) [edu, snippet]
- A typical scenic design package contains scaled front elevations, deck (ground) plans and unit lists. — [CMU Scene Design design package PDF](https://www.andrew.cmu.edu/user/amundell/Scene_Design_One/design_package.pdf) [edu, snippet]
- Lookbook-style presentation, real example: the Art Directors Guild submission for *Only Murders in the Building* S4 pairs ground-plan studies and 1/4" elevations with set photos for each apartment, credits production designer, art director and set decorator per slide, and includes floor-finish notes. — [ADG submission PDF](https://assets.adg.org/media/submissions/2024-11-11_09-31-43/Only_Murders_in_the_Building_S4_sm_FINAL_ADG.pdf) [primary, snippet]
- ScreenSkills publishes UK skills checklists for set decorators and assistant set decorators, a UK reference for what the department is responsible for. — [ScreenSkills set decorator skills](https://screenskills.com/skills-checklists/scripted-film-and-tv/set-decoration-department/set-decorator-skills) [primary, not fetched]

### Inferences
- The film model translates to an AI persona as three artefacts per location: (1) a **floor plan with fixed furniture marked** (production design), (2) a **dressing inventory plus master continuity photos** (set dec), and (3) a **per-post continuity log** (script supervisor). The "photograph right after the first take" rule maps to this: the first approved image of each room becomes the master plate, and later images are checked against it, not against each other.
- Template: a continuity log row per post (adapted from continuity report fields): `post_id | date posted | in-world date/time of day | location/room ID | camera zone | wardrobe | hair/make-up | props visible (and state, e.g. plant size, mug, laptop stickers) | set-dressing changes vs master | weather/season | reference images used | model + version | caption facts asserted | approved by`.

### Gaps
- None of the forms were fetched in full, so exact field names on industry-standard sheets are not verified. The detail above comes from search snippets.
- No sourced "location bible" template specific to TV series locations (as opposed to set-dec inventories) was found.

---

## 2. Game/animation production: art bibles, environment style guides, asset libraries, virtual production

### Takeaway
Game art bibles lock the look *before* production: shape language, proportions, colour and material logic, lighting mood, rendering fidelity. Environment pipelines run blockout first, then final pass, and the reusable asset library is the continuity mechanism. Sourcing here is thinner and of mixed quality.

### Cited Findings
- The art bible should lock the visual style before production: shape language, proportion rules, colour and material logic, lighting mood, rendering fidelity. — [Juego Studio, "Art Direction in Games: How to Lock a Visual Style Before Production"](https://www.juegostudio.com/blog/art-direction-in-games) [vendor/trade, snippet]
- The art bible is treated as a quick reference guide to the main ideas and concepts artists should use, not the only production tool. It is placed after the Game Design Document and before art production. — [80.lv, GDC talk on visual development](https://80.lv/articles/the-gdc-talk-about-visual-development-in-games) [trade, snippet]
- Rockstar North's visual development lead Miriam Bellard presented Rockstar's environment design approach at GDC, showcasing GTA V Online DLC production. — [80.lv](https://80.lv/articles/the-gdc-talk-about-visual-development-in-games) [trade, snippet]. A GDC 2020 Art Direction Summit session covers 3D concept art for environment production. — [GDC Vault](https://gdcvault.com/play/1028674/Art-Direction-Summit-Better-Stronger) [primary, not fetched]
- Environment artist workflow runs blockout to final pass. — [RMCAD, "Environment Artist Playbook: From Blockout to Final Pass"](https://www.rmcad.edu/blog/environment-artist-playbook-from-blockout-to-final-pass/) [edu, not fetched]
- Riot Games publishes environment-art education material. — [Riot Games ArtEdu, Environment Art](https://riotgames.com/en/artedu/environment-art) [primary, not fetched]

### Inferences
- For Demi, a one-page "art bible" should lock: iPhone-native look (focal length equivalents, mild HDR, grain at night), a colour palette per room (e.g. warm tungsten desk lamp vs cool window light), material palette (painted plaster, pine/oak floorboards, sash window frames), and a "fidelity ceiling" (no rendering cleaner than a real phone photo).
- The game "blockout before final pass" maps directly onto the AI blockout approach in Q3: a simple 3D/box model of the flat is the ground truth, and generated images are the "final pass".

### Gaps
- No GDC talk was fetched; specific talk contents are unverified.
- Virtual production (LED volumes, Unreal-based sets) was not researched. No sourced findings on how it applies to a phone-shot persona.

---

## 3. AI-specific: keeping recurring environments consistent (reference packs, master angles, 3D/blockout control, splats, multi-reference editing, environment LoRAs, compositing)

### Takeaway
The two most detailed 2026 guides found (one a personal blog, one promotional) agree on this: **build the location first, then put the character in it**. Lock a small master reference pack per room (establishing, main working view, detail, optional alternate light). Stick to 2-3 proven camera zones and avoid reverse angles the references don't show. Use geometry control (depth/canny from a 3D blockout, or a 3D world/splat) when walls drift. Multi-reference editing models (Nano Banana 2.1/Pro, Runway Gen-4 refs, FLUX Kontext) give "rough" continuity but do not guarantee a background lock. Every output needs a human continuity check against the master, never against the previous output.

### Cited Findings
**Workflow principles**
- Treat environments as set design, not background. Models have no native "world memory", so continuity is the creator's job. Proposed workflow: generate an empty 360° equirectangular "World Source" panorama of the room, then crop/resize it per shot and feed it to ControlNet Depth. Generate a separate "Master Image B" for the reverse side. Use a fixed shot sequence for each new location: establishing wide, reverse wide, medium working shot, detail inserts. — [nat.io, "AI Environment Consistency" (Feb 11 2026)](https://nat.io/blog/consistent-environment-generation-guide) [blog]
- nat.io's lightweight **location bible** fields: layout map (doors, windows, anchor furniture), material palette (wall finish, floor type, textures), lighting logic (time of day, key practicals, colour temperature), prop continuity (immutable objects), **forbidden drift list** (things that cannot move between shots). Prompt skeleton: `[location type], [architectural anchors], [materials], [time of day], [lighting direction], [camera position], [continuity note]`. — [nat.io](https://nat.io/blog/consistent-environment-generation-guide) [blog]
- Choosing a control signal: depth when volume/near-far drifts (recommended default), canny/line when architectural edges move, image reference only for rough mood, and style transfer (IP-Adapter) for mood only because it "does not lock walls". Named failure modes: style-over-geometry prompts, no fixed anchors, light direction flipping, over-editing references (small tweaks gradually rewrite the room), re-inventing the background in every shot. Per-shot audit: anchor in place? light direction matches? scale/camera height plausible? could an editor cut it into the sequence? — [nat.io](https://nat.io/blog/consistent-environment-generation-guide) [blog]

**Room continuity sheet + camera zones (AI-influencer specific)**
- Workflow from a persona-platform vendor: decide the continuity level (room identity / scene continuity / format continuity), write a room continuity sheet from observable facts rather than mood words, lock a small reference pack with **one job per reference**, define three camera zones, classify architecture / anchors / movable / excluded objects, define one default light state plus one optional alternate, turn the fixed room into a reusable prompt block kept separate from the day's action, run a nine-frame audition, and change one layer at a time when drift appears. — [Synthetic Actor, "The Window Moved Again" (Aug 20/22 2026)](https://synthetic.actor/blog/ai-influencer-background-consistency) [vendor]
- Sheet fields: Room ID, room job, locked reference files; Geography (shape/scale, window wall and light direction, door position, main furniture orientation, floor/wall materials); Anchors (a large identifying object, a second recognizable object, a recurring small detail, the creator's usual position); Camera zones A (establishing, used only when the room matters), B (recurring creator view, typically waist-up), C (close product/hands/surface); Light states (default, allowed alternate, never introduce); Object rules (fixed, movable, temporary-for-this-post, excluded); Rejection rules (architecture drift, reversed/mirrored layout, added/missing anchor, object duplication, impossible reflection/shadow, text/logo errors). Record what is *not* visible and leave unseen areas unspecified. — [Synthetic Actor](https://synthetic.actor/blog/ai-influencer-background-consistency) [vendor]
- Avoid big camera jumps, especially reverse angles, unless a reference shows that area: those angles push the model to invent walls (citing diffusion novel-view-synthesis research, arXiv 2304.10700). Do not let a generated output replace the master reference unless it matches the locked room and adds evidence, otherwise errors compound. A seed is not a portable room identity. — [Synthetic Actor](https://synthetic.actor/blog/ai-influencer-background-consistency) [vendor]
- Nine-frame audition: 3 zones × 3 jobs (empty-room check, creator at rest, simple action). Score each frame 0-2 on room recognition, anchor accuracy, camera logic, light logic and creator/object fit (max 10). A zero on any architecture/anchor item holds the whole set. Symptom→fix table includes: window changes walls → restore the establishing ref and state wall relationships plainly; room mirrored → name frame-left/frame-right landmarks; props multiply → add counts and a no-duplicates rule; drift worsens over reuse → return to the locked master pack. — [Synthetic Actor](https://synthetic.actor/blog/ai-influencer-background-consistency) [vendor]
- Other AI-influencer guides: treat the room as an account asset rather than a decoration line in each prompt, and keep a character sheet (identity) separate from a room continuity sheet. One suggests generating **20-30 images of a location** from varied angles, distances and lighting. Another suggests training a **location LoRA on 15-25 images** from varied angles. A couple-influencer guide keeps the description of the couple word-for-word identical across prompts and changes only the scene. At least one provider states it does not guarantee an exact background lock. — [search summary across synthetic.actor, apatero.com, queststudio.io, sogni.ai](https://apatero.com/blog/create-consistent-background-scenes-buildings-2025) [vendor, snippet; image counts are rules of thumb, not tested standards]

**Multi-reference editing models**
- Google Gemini API (Nano Banana family; doc fetched Dec 2026, no last-updated date shown, code samples use API revision 2026-05-20): Nano Banana 2.1 (`gemini-nano-banana-2.1`) is the recommended model for new projects, alongside Nano Banana 2 Lite (`gemini-3.1-flash-lite-image`), Nano Banana 2 (`gemini-3.1-flash-image`), Nano Banana Pro (`gemini-3-pro-image`) and legacy Nano Banana (`gemini-2.5-flash-image`). Up to 14 reference images total: Nano Banana 2.1 / 3.1 Flash Image take up to 10 object images plus up to 4 character images; Nano Banana Pro takes up to 6 object, 5 character and 3 style references. Multi-turn editing (via `previous_interaction_id`) is the recommended way to iterate. The doc's preservation example uses the instruction "Do not change any other elements of the image". Lite is not optimized for multiple references or multi-turn editing. All outputs carry a SynthID watermark. — [Google AI Studio / Gemini API image-generation docs](https://aistudio.google.com/docs/image-generation) [primary; only the first ~100k of ~241k characters were read, and room/background consistency was not addressed in that portion]. Conflict: a search-result summary of the same docs gave different per-model maxima (14 for Lite, 10 for 2.1, 6 for Pro). The fetched figures above are preferred.
- MultiBanana benchmark (arXiv, Nov 2025, so it predates Nano Banana 2.1/Pro): with few references, Nano Banana matched GPT-Image-1 on reference consistency for background edits, but did worse on background-subject matching and physical realism. The authors concluded it struggles with background modification. — [MultiBanana, arXiv 2511.22989](https://arxiv.org/html/2511.22989) [paper; dated]
- Prompting tips for fixed rooms from prompt guides: assign each reference an explicit role (e.g. "use the interior from Image C for the background"), and keep the lighting line fixed while iterating. A vendor blog suggests generating several room variants, choosing a "hero" shot, then using it as the anchor for other angles. — [LTX Nano Banana Pro prompt guide](https://ltx.io/blog/nano-banana-prompt-guide); [The Strategy Story](https://thestrategystory.com/blog/how-nano-banana-helps-maintain-consistency-across-multiple-generations/) [vendor, snippet]
- FLUX.1 Kontext: the "InScene" LoRA (trained on Kontext dev) aims to generate variations of a shot while keeping background, environment, characters and style the same. The prompt starts "Make a shot in the same scene of…". — [Hugging Face, peteromallet/Flux-Kontext-InScene](https://huggingface.co/peteromallet/Flux-Kontext-InScene) [primary model card, snippet; roughly 500 days old as of search, so it may be superseded]
- Kontext guides: the positive prompt must explicitly say what to keep and what to change. Older guides say Kontext takes one input image, so multiple subjects are stitched into one canvas (Image Stitch node). A ComfyUI ReferenceLatent workflow needs no training. Warning for character LoRAs: a background present in every training photo becomes part of the concept and bleeds into other scenes, so vary backgrounds in the character dataset. — [Runflow ComfyUI Flux Kontext guide (2026)](https://www.runflow.io/blog/comfyui-flux-kontext-image-editing); [Flick, Flux consistent character](https://flick.art/blog/img2img-consistent-character/flux) [vendor, snippet; single-input limit is from older guides and unverified for Dec 2026]

**3D blockout / depth control**
- Blender workflow: block out a box room, render a depth pass (near = white, far = black), generate a photoreal room via Stable Diffusion + depth ControlNet, then camera-project the result back onto the geometry. — [tenitsky.com, AI room + 3D prop (Blender 4.3)](https://tenitsky.com/guides/ai-room-3d-prop-showroom-blender/); [tenitsky.com, blockout to render](https://tenitsky.com/guides/blockout-to-render-blender-stable-diffusion/); [3dart.it depth ControlNet](https://www.3dart.it/en/3d-render-comfyui-depth-map-controlnet-look-development/) [blog]
- Depth ControlNet at full strength followed the depth map too rigidly. About 0.55 strength worked better in one test. — [tenitsky.com](https://tenitsky.com/guides/sci-fi-guns-blender-ai/) [blog]

**3D worlds / Gaussian splats as a virtual set**
- World Labs' Marble case study: a filmmaker used a Marble world as a virtual set with stable depth and lighting, moved through it to frame different angles, and exported stills as plates. Every scene shared the same geometry and lighting. — [World Labs case study](https://www.worldlabs.ai/case-studies/creative-film); [World Labs showcase "Framing Worlds"](https://www.worldlabs.ai/labs/showcase/framing-worlds) [primary/vendor, snippet]
- Marble exports Gaussian splats, and quality is uneven when explored. The platform can take multiple images from different angles, or a short video, as input. — [design4real practical test](https://design4real.de/en/world-labs-marble-practical-test/) [blog]
- Limitation: Marble grows the scene from a single viewpoint, and fidelity degrades when the camera moves a few metres from that view. — [WorldGen paper, arXiv 2511.16825](https://arxiv.org/pdf/2511.16825) [paper]

### Inferences
- **Recommended stack for Demi (synthesis):**
  1. **Floor plan first.** Draw a simple plan of the flat (placeholder layout, not from the brief: 1-bed Victorian conversion with front room and large window, galley kitchen, bedroom, bathroom, hallway). Mark the window wall, the desk position, fixed furniture and light direction. Optional: a 30-minute Blender box-out of the 2-3 rooms that appear on camera (desk corner, kitchen, window). This is the "production design" ground truth.
  2. **Master plates per room** (empty room, no Demi): Zone A establishing, Zone B "Demi's usual spot" (desk chair at night, kitchen counter, window seat), Zone C detail (desk surface with laptop/MIDI controller/headphones; hob/kettle; windowsill). Generate them from the blockout (depth/canny) or as a hero image plus derived angles, and approve each against the plan. Optionally add an alternate light state per room (night lamp vs grey daylight).
  3. **Per-post generation:** pass the room's 2-3 role-labelled plates as *object* references, plus 1-4 character refs, to a multi-ref editor (Nano Banana 2.1/Pro's split between object and character slots looks like a fit, but using room plates as "object" refs is untested here). Use a fixed room text block, today's action, a preserve list and an avoid list. Alternative: a "plate + insert" path that keeps the master plate fixed and inpaints/composites Demi into it, the most reliable way to keep the background pixel-identical for the most-repeated shot (the desk at night).
  4. **Audit against the master, never the last post.** Use a nine-frame-style check for new zones and keep a rejection list.
  5. **Exteriors (park, bus, Overground)** need far less continuity than the flat. Fixed is the "type" (red double-decker interior, Overground carriage, open grass and trees of the Rye), not specific geometry. Never invent a recognisable landmark incorrectly.
- Because the persona is "mostly self-shot iPhone", tight framing (Zone B/C) is both on-brand and the most continuity-safe. Wide establishing shots of the flat should be rare and only drawn from approved masters.
- Plants, mugs, laptop stickers, posters and the MIDI keyboard work as "recurring small detail" anchors. Readers notice these most, so put them in the inventory with state rules (e.g. the plant grows slowly and never shrinks).

### Gaps
- Current (Dec 2026) GPT-image (OpenAI) multi-reference/edit behaviour for background preservation was not researched from primary docs. Same for current FLUX (Kontext successors) input limits.
- No independent benchmark compares environment-LoRA vs multi-ref editing vs plate compositing for room consistency. Image counts (15-30) are vendor rules of thumb.
- No sourced tutorial was found specifically on "inpaint character into fixed background plate" for social personas, though it is a standard compositing technique.

---

## 4. Real-world grounding (Peckham, Victorian terraces, London transport) without exposing identifiable addresses

### Takeaway
Ground the world in *typologies* that are documented and generic across the area (Victorian/Edwardian two-to-four-storey terraces, London Overground "Windrush line", Peckham Rye Common/Park), not in specific streets, house numbers or unique window views. Window and material details were not source-verified. 2026 AI geolocation tools are claimed (by their vendor) to match even *interior* photos to specific properties, so window views, reflections, street furniture and distinctive façades are the leak vectors. This applies doubly when the images are AI-generated in a real neighbourhood: a generated "view" could accidentally match a real person's home.

### Cited Findings
**Architectural typology (Southwark Council documents)**
- The Gardens Conservation Area lies on the west side of Peckham Rye Common. Building scale ranges from two-storey terraces to large four- and five-storey houses. Its Sub Area 1 covers Peckham Rye specifically. — [Southwark, The Gardens CA Appraisal](https://services.southwark.gov.uk/assets/attach/2184/100702_The_Gardens_CA_Appraisal_compressed.pdf) [primary, snippet]
- Holly Grove CA (near Peckham Rye station) has a core of 1820s-1840s development with substantial terraced houses and grand villas, and a railway line running east-west through it. — [Southwark, Holly Grove CA](https://services.southwark.gov.uk/assets/attach/2182/Holly_Grove_Conservation_Area.pdf) [primary, snippet]
- Trafalgar Avenue CA (south of Old Kent Road) is mainly early-to-mid-Victorian terraces, typically three to four storeys, showing the typical Peckham terrace form. Southwark describes Peckham as having many Victorian, Edwardian and inter-war buildings. Rye Lane's character comes from eclectic commercial styles. — [Southwark conservation areas](https://southwark.gov.uk/planning-and-building-control/design-and-conservation/conservation-areas?chapter=30); [Rye Lane Peckham CA Appraisal](https://services.southwark.gov.uk/assets/attach/2198/Rye_Lane_Peckham_C_A_Appraisal.pdf); [Peckham Area Character Study](https://cdn.southwark.gov.uk/docs/Peckham_Area_Character_Study_accessible.pdf) [primary, snippet]
- Historic England has a Central Peckham Historic Area Assessment. — [Historic England report 7094](https://historicengland.org.uk/research/results/reports/7094/CentralPeckhamHistoricAreaAssessment) [primary, not fetched]

**Transport**
- In 2024 TfL renamed the Overground lines. The Highbury & Islington to Clapham Junction / New Cross / Crystal Palace / West Croydon route became the **Windrush line**, which runs through Peckham Rye. Peckham Rye station is an interchange between the Windrush line and National Rail. The names launched officially in November 2024. — [TfL press release Feb 2024](https://www.tfl.gov.uk/info-for/media/press-releases/2024/february/london-s-overground-lines-to-be-given-new-names-and-colours-in-historic-change-to-capital-s-transport-network); [Lambeth Council](https://love.lambeth.gov.uk/introducing-the-windrush-line); [Wikipedia, Windrush line](https://en.wikipedia.org/wiki/Windrush_line) [primary/secondary, snippet]

**Privacy / geolocation risk**
- Graylark says its Raven AI tool can match an *indoor* photo to a specific property using visual clues alone, without GPS data or a window view (reported Oct 2026; a vendor claim, accuracy not independently verified). — [Malwarebytes, "Raven AI lets cops find your home from a photo taken inside"](https://www.malwarebytes.com/blog/privacy/2026/10/raven-ai-lets-cops-find-your-home-from-a-photo-taken-inside) [trade, snippet]
- GeoSpy-style tools are described as deducing a house's location and street view from a cluttered window view. Reflections, architecture, road signs and distinctive landscapes all act as clues. — [undercodetesting on GeoSpy](https://undercodetesting.com/geospy-ai-the-new-frontier-of-osint-that-turns-your-casual-photos-into-gps-coordinates/); [c-sharpcorner](https://www.c-sharpcorner.com/article/they-found-you-through-a-photograph) [low-quality blogs, snippet]
- Large multimodal reasoning models can infer sensitive location information from images. — [Doxing via the Lens, arXiv 2504.19373](https://arxiv.org/html/2504.19373v1) [paper]. Privacy International's Feb 2026 report covers the privacy risks and policy implications of AI geolocation. — [Privacy International, "Nowhere to Hide?"](https://privacyinternational.org/report/5736/nowhere-hide-privacy-risks-and-policy-implications-ai-geolocation) [primary NGO, not fetched]
- Defensive advice: treat every public photo as potentially geolocatable even without a location tag, strip metadata (EXIF GPS), and watch reflections and background details. — [geopin geotagging privacy risks](https://geopin-web.pages.dev/en/blog/geotagging-privacy-risks); [IOActive 2014](https://ioactive.com/tag/geolocation-security) [blog, snippet]

### Inferences
- **Canon rule:** "Flat in Peckham, near Peckham Rye park/common, in a converted Victorian terrace." Never canon: the street name, house number, exact side of the Rye, the view of a specific neighbouring façade, or the nearest bus stop name. In the bible, describe the building as a *composite* ("two-storey-plus-basement Victorian terrace, London stock brick, sash windows, small front yard with bins"). Do not copy a real house.
- **Window views:** keep them generic (back gardens, chimney pots, sky, trees), shoot at night (reflections of the room), or use net curtains/blinds. Do not show a recognisable street-facing view. AI-generated views could coincidentally resemble a real neighbour's home, and fans may try to "find the flat".
- **Real public places are fine** when they are public and non-residential: Peckham Rye Park/Common, Rye Lane, the Windrush line, Peckham Rye station, red buses. Use them as texture, at a pace and in places that don't imply a daily routine pattern (no "same café every Tuesday at 8"). This also protects the human operator, whose real location may differ.
- If the operator self-shoots any real backgrounds, run EXIF stripping and a "reflection check" in the posting checklist.
- Getting real-world details right (Windrush line branding, Oyster/contactless, no car) is a credibility signal. Errors here are the continuity mistakes local followers will spot first.

### Gaps
- No source specifically on privacy practice for *fictional or AI* personas set in real neighbourhoods. The guidance above is inferred from general geolocation-risk sources.
- Bus route numbers serving Peckham Rye were not verified. Avoid citing specific route numbers in canon until checked.
- The Gardens appraisal was not read in full, so detailed materials and features (brick type, window styles) are not source-verified.

---

## 5. Structuring the persona/world bible: canon vs flexible, timelines, continuity tracking, lessons from Gorillaz, Miku, VTubers, Lil Miquela, soaps

### Takeaway
TV series bibles give the skeleton (overview, world, tone, backstory, characters, arcs). Long-running fictional characters show a spectrum of canon control. Gorillaz is tightly authored lore in "phases". Hatsune Miku has almost no official personality, so canon is open. VTubers are commonly described as kayfabe characters, and one commentator says agencies preconfigure personalities before casting. Lil Miquela ran drama through social-native storylines (the 2018 "hack"). Soaps keep an archivist responsible for historical continuity. For Demi, the model is a small, tightly held **canon core**, a clearly marked **evolving layer**, and a **public-facts ledger** that records everything ever stated in captions or posts.

### Cited Findings
**Series bible structure**
- There is no single correct format, but expected elements include title page, logline, series overview/synopsis, episode structure, character breakdowns, world and setting, season arcs, episode summaries and a long-term plan. The bible is both a pitch and a working document revised as the show develops. — [No Film School, TV show bible template](https://nofilmschool.com/how-write-tv-show-bible-free-template); [StudioBinder, what is a show bible](https://www.studiobinder.com/blog/what-is-a-show-bible-examples-template/) [trade, snippet]
- Final Draft's template sections: Overview, Why This Why Now, The World, Tone & Topics, Series Backstory, Where We Begin, Characters, pilot synopsis, episode outlines across seasons. — [Final Draft, Building Your TV Series Bible](https://www.finaldraft.com/blog/building-your-tv-series-bible-in-final-draft) [trade, snippet]
- Modern bibles run 15-30 pages. Character sections should describe traits that create conflict, each character's role, and arc development. — [search summary, industry guides incl. rivereditor.com](https://rivereditor.com/blogs/tv-bible-template-netflix-hbo-writers-2026) [low-quality, snippet]

**Gorillaz (authored lore in phases)**
- Created in 1998 by Damon Albarn (music) and Jamie Hewlett (visuals and world-building). — [Cuepoint/Medium, "Re-Animators"](https://medium.com/cuepoint/re-animators-giving-birth-to-gorillaz-fe5c20c4b0e4) [trade]
- The story is organized into "phases", one per album era (Dazed described four, and later sources count Phase 5 "The Now Now", 2018-19). The characters' illustration style also changes by phase. — [Dazed](https://www.dazeddigital.com/music/article/33343/1/how-gorillaz-created-their-mind-bending-alternate-universe); [Crack Magazine](https://crackmagazine.net/article/long-reads/gorillaz-art-retrospective/); [Gorillaz for Beginners, Phase 5](https://gorillazforbeginners.com/phase-5/) [trade/fan]
- The Phase 3 (Plastic Beach) era was promoted largely through the lore, with the website retooled into a point-and-click adventure. Real-world creator conflict between Albarn and Hewlett contributed to a hiatus before Humanz. — [Gorillaz for Beginners, Phase 3](https://gorillazforbeginners.com/phase-3); [Stereogum](https://www.stereogum.com/1934263/dancing-at-the-end-of-the-world/interviews/) [fan/trade]
- An academic analysis says new Gorillaz stories have consistently complemented the existing canon rather than recycling material. — [Diggit Magazine](https://www.diggitmagazine.com/node/7237) [academic-ish]
- TV Tropes flags the changing depiction of Noodle (sexualization in Phases 3-4) as a fan controversy. — [TV Tropes YMMV Gorillaz](https://tvtropes.org/pmwiki/pmwiki.php/YMMV/Gorillaz) [fan]

**Hatsune Miku (open canon)**
- Miku was never given an official personality, only a "diva" label in her profile. Crypton reportedly does not currently acknowledge an early android backstory and promotes her as a virtual idol. Fans and creators fill in traits. — [TV Tropes, Hatsune Miku](https://tvtropes.org/pmwiki/pmwiki.php/Music/HatsuneMiku); [Manga Wiki](https://manga.fandom.com/wiki/Hatsune_Miku) [fan, snippet]
- Under the Piapro Character License, copyright of the mascot image and name belongs to Crypton, and commercial use needs consent. The sources found do not address personality. — [Piapro fandom wiki, Crypton](https://piapro.fandom.com/wiki/Crypton_Future_Media,_Inc.); [Crypton Piapro character page](https://piapro.net/intl/en_character.html) [fan/primary, snippet]

**VTubers (agency-set persona, kayfabe)**
- VTubers often portray themselves as kayfabe characters, as in professional wrestling. "Graduation" (retiring a character or leaving an agency) is a term borrowed from the idol industry. — [Wikipedia, VTuber](https://www.wikipedia.com/wiki/Vtuber) [secondary]
- hololive situates its VTubers in a virtual office with virtual anime talent managers, staging its own management as part of the fiction. — [JAMS special issue paper, White Rose eprints](https://eprints.whiterose.ac.uk/id/eprint/233962) [paper, snippet]
- Commentary: each VTuber's personality is preconfigured by the agency before a performer is hired, but the performer's own personality leaks through, so the character/performer boundary is porous. — [martem substack, "hypermoefication"](https://martem.substack.com/p/hypermoefication) [blog, snippet]. TV Tropes calls it "alter-ego acting" with a variable degree of fictionality. — [TV Tropes Hololive](https://tvtropes.org/pmwiki/pmwiki.php/Characters/HololiveJapan) [fan]
- Hololive English fan wikis document group storylines, e.g. one generation's lore frames them as authorities capturing the "escaped convicts" of another group (Advent). — [fanlore / fan wiki summaries](https://fanlore.org/wiki/Hololive) [fan, snippet]

**Lil Miquela (social-native storyline)**
- April 2018: Bermuda, another avatar, "hacked" Miquela's Instagram, demanding she "tell people the truth". The account was restored after about a day, and Miquela then posted that she is "not a human being". — [TechCrunch, Apr 17 2018](https://techcrunch.com/2018/04/17/virtual-instagram-celebrity-lil-miquela-has-had-her-account-hacked/); [Dazed](https://www.dazeddigital.com/fashion/article/39747/1/trump-cgi-model-hacked-lil-miquelas-instagram-bermuda-cain-intelligence) [trade]
- Brud never fully confirmed staging it, but TechCrunch reported, citing people with knowledge of Brud's plans, that the hack was architected by the company as part of an ongoing drama between its avatars. The in-story "Cain Intelligence" creator company appears to have been a marketing device. — [TechCrunch](https://techcrunch.com/2018/04/17/virtual-instagram-celebrity-lil-miquela-has-had-her-account-hacked/); [Dazed](https://www.dazeddigital.com/fashion/article/39747/1/trump-cgi-model-hacked-lil-miquelas-instagram-bermuda-cain-intelligence) [trade]
- Reporting via The Cut (summarized by the Daily Dot) suggested the hack also made the character "self-aware" about undisclosed sponsored content. — [Daily Dot](https://dailydot.com/lil-miquela-bermuda-cgi-instagram-models-hacked) [trade, snippet]
- Brud described itself as "a transmedia studio that creates digital character driven story worlds". Miquela, Blawko and Bermuda were maintained by a nine-person team (designer, brand manager, creative producer, stylist, software engineer, etc.). Post-reveal lore: created as a servant by an "evil genius in Silicon Valley", then "stolen" by Brud and given a human's memories and personality. Critics later argued her personality became as "malleable" as her image once brand deals arrived. — [The Ringer, May 2019](https://www.theringer.com/2019/05/22/tech/lil-miquela-brud-instagram-blawko-bermuda) [trade]

**Soap opera archivist**
- Coronation Street (ITV, since 9 Dec 1960) has had an official archivist. Eric Rosser (described in a 1983 Daily Mirror piece) vetted scripts and reminded writers of anniversaries and Street history. Later archivist Helen Nugent was also in charge of historical continuity. — [Back on the Street blog (repost of 1983 Mirror)](https://backonstreet.blogspot.com/2009/01/eric-rosser-coronation-streets-original.html); [Coronation Street Blog (2016)](https://coronationstreetupdates.blogspot.com/2016/10/coronation-street-interview-helen-nugent.html) [fan blog]

### Inferences
**Proposed Demi Lena bible structure (synthesis, not sourced)**
1. **Overview / premise and disclosure stance.** Openly AI-assisted alter ego, and what that means in captions. One paragraph, the "logline".
2. **Canon tiers:**
   - *Tier 0, immutable:* name, 31 (with a birthday so age advances correctly), Flemish (from Flanders, Dutch-speaking, Belgian), AI engineer, lives in Peckham near Peckham Rye park, no car, learning Ableton, openly AI-assisted. Face/identity refs. Flat floor plan.
   - *Tier 1, stable but can evolve slowly with an on-screen reason:* job details, gear (laptop, MIDI controller, headphones), flat dressing (furniture, posters, plants), relationships, skills level in Ableton (should visibly progress), hair length.
   - *Tier 2, flexible:* outfits, daily mood, cafés, one-off locations, opinions on trends.
   - *Never canon / private:* exact address, employer name, real-world identifiers of the operator.
3. **World:** Peckham composite (typologies from Q4), transport (Windrush line, buses, walking, cycling?), seasons/weather calendar (London daylight hours, so night desk shots in winter happen early).
4. **Locations:** one room continuity sheet per room (Q3 template), plus exterior "type sheets" (park, bus, Overground, Rye Lane).
5. **Timeline:** dated in-world events (moved to London year, started Ableton month, first track), with a release log.
6. **Public facts ledger:** a spreadsheet/database row for every fact ever stated publicly: `fact | category | first stated (post URL/date) | tier | still true? | superseded by | notes`. This is the soap-archivist role. Check every new caption against it before posting.
7. **Prop and wardrobe inventory**, with photos (set-dec model) and state rules.
8. **Visual bible:** iPhone look, palettes, light states, the "never" list.
9. **Arcs:** Gorillaz-style "phases" (e.g. seasons tied to music milestones), which allow deliberate visual and room changes at phase boundaries instead of accidental drift.

- Miku vs Gorillaz shows the trade-off: open canon invites co-creation but gives up control, while tight canon gives coherence but needs a maintainer. Demi is a single-author persona, so a tight Tier 0 and a light-touch Tier 2 fits best.
- VTuber kayfabe is a partial fit: Demi is *declared* AI-assisted, so the "fiction" sits in daily-life details, not in hiding the AI. The VTuber lesson that the operator's real personality leaks in argues for writing operator-adjacent traits into canon deliberately rather than fighting them.
- The Miquela "hack" shows that big narrative events work on social platforms. It also shows the reputational risk of staged deception and of a personality that bends to brand deals. For an openly-declared persona, avoid fake-hack-style deceptions. Keep arcs honest (e.g. "first gig", "moved desk").

### Gaps
- Primary interviews on how Gorillaz/Hewlett *manage* lore internally (e.g. a lore bible or keeper role) were not found. Phase structure comes from press/fan sources.
- The Piapro Character License text itself was not read.
- Concrete VTuber agency documents (character setting sheets, lore guidelines) are not public in the sources found.
- No first-hand source describes Brud's internal continuity process. The Ringer says production techniques were kept private.
- ARGs and fictional character social accounts (e.g. TV-character Instagram/Twitter accounts) were not researched.

---

## 6. Handling mistakes and retcons when canon is contradicted publicly

### Takeaway
Evidence is thin. The clearest sourced practice comes from soaps: the producer may "tweak history a little" for a good storyline, but an archivist works to keep to the show's history, and audiences recognise that long-running shows retcon and forget plot points. By inference (not documented in the sources found), open-canon franchises (Miku) sidestep contradictions by never fixing a canon personality, and phase-based franchises (Gorillaz) can absorb changes at era boundaries.

### Cited Findings
- Coronation Street archivist Helen Nugent reportedly said "the Producer will tweak history a little in order to have a good storyline", while "we do try very hard to stick to Coronation Street's rich history". — [Coronation Street Blog, 2016 (fan blog quoting a fan-site interview)](https://coronationstreetupdates.blogspot.com/2016/10/coronation-street-interview-helen-nugent.html) [fan]
- IMDb's Coronation Street goofs page notes that, being a long-running soap, characters' histories and backstories are retconned and some plot points are forgotten. — [IMDb goofs](https://www.imdb.com/title/tt0053494/goofs/?tab=gf) [user-generated]
- Crypton reportedly does not currently acknowledge Miku's early android backstory. — [TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Music/HatsuneMiku) [fan, snippet]
- Gorillaz' visual and character changes are demarcated by "phases". — [Crack Magazine](https://crackmagazine.net/article/long-reads/gorillaz-art-retrospective/) [trade, snippet]
- After the Bermuda "hack", Miquela posted an in-character confession that she is "not a human being", followed by an origin story (servant built by an "evil genius in Silicon Valley", "stolen" by Brud). — [The Ringer](https://www.theringer.com/2019/05/22/tech/lil-miquela-brud-instagram-blawko-bermuda) [trade]

### Inferences
- Miku's dropped android backstory works as a quiet retcon by omission. Gorillaz phases offer natural points to absorb visual change (and the Noodle controversy shows phase-to-phase visual evolution can itself draw fan complaints). Miquela settled her human-vs-robot ambiguity through an in-story event rather than an out-of-character statement.
- Proposed retcon policy for Demi (synthesis):
  - **Visual slip** (e.g. window on the wrong wall, mug changes colour): don't comment, archive or replace if early, and fix forward by returning to master plates. Log it in the ledger as "non-canon variant".
  - **Factual slip in a caption** (e.g. wrong year she moved to London): if noticed by followers, acknowledge lightly in character or as the operator ("continuity error, the AI and I both get things wrong") and update the ledger. An openly-AI persona can afford candour, and transparency matches the disclosure stance.
  - **Deliberate change** (new flat layout, new desk): make it an on-screen event ("rearranged the flat", "moved"), the in-world equivalent of a Gorillaz phase change. Retire the old master plates and create new ones.
  - Never silently rewrite Tier 0 facts.
- The public-facts ledger (Q5) is the tool that makes all of this possible: you can only detect contradictions you have recorded.

### Gaps
- No primary sources were found on how Gorillaz, VTuber agencies or Brud handled specific public contradictions or fan-spotted continuity errors.
- No sources on retcon practice specific to AI-generated personas (e.g. audience reaction to visibly inconsistent AI backgrounds) were found.
