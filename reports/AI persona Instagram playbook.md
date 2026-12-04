# Freeze the assets, then let Demi live

Studios that keep a photorealistic persona consistent rely on discipline more than on any particular model. The first-generation virtual influencers (Shudu, Lil Miquela, imma) got consistency for free because each was one fixed 3D asset rendered again and again. Diffusion-era operators have to rebuild that fixity themselves, using four things: a frozen, version-controlled reference pack for the face; master "plates" for each recurring room; a written bible with a ledger of every fact ever stated publicly; and review gates that always compare new images against those masters, never against the previous post. For Demi Lena the face is the smaller problem. Her brief allows a clear face shot only about once every six to eight posts, so most of the work is keeping hands, desk, studio and flat continuous. Platform policy now settles disclosure. Since 31 August 2026 Instagram has expected accounts that feature an AI-generated person to switch on the "AI-generated profile" label. Its 2 December 2026 update makes unlabelled photorealistic AI content, and in some cases the whole profile, ineligible for recommendations. Labelling every generated image is therefore both the honest choice and the one that protects reach. The report closes with a concrete repo layout and seven Claude Code skills. A human approval record and a human-confirmed Share sit between any generated image and Instagram. One blocker needs checking before any posting code is written: no source confirms that either AI-label toggle exists on instagram.com in a desktop browser, and the planned Chrome-driven posting depends on it.

## A frozen identity pack does the work a 3D model used to do

None of the well-known studios has published a technical method. Shudu (2017), Miquela and imma began as CGI characters, so their consistency came from a single 3D asset ([Wikipedia: Shudu Gram](https://en.wikipedia.org/wiki/Shudu_Gram); [Engadget, 2019](https://www.engadget.com/2019/05/22/the-big-picture-virtual-model-imma)). The Barcelona studio behind Aitana López, one of the first diffusion-era personas, says only that her face was hard to keep consistent, so it "invested in understanding how AI worked, so that Aitana would always come out looking the same". Its public emphasis is on audience analysis, moodboards, persona development and storytelling rather than tools ([Fanvue, 2026](https://www.fanvue.com/blog/aitana-lopez-documentary)).

The modern equivalent of the 3D asset is a **small, heavily curated identity pack that is frozen once approved**. One practitioner guide specifies roughly 11 images: a neutral front headshot with no beauty filter and a clear hairline; frontal, three-quarter and profile angles; front, side and back body views in simple clothing; and four candid variations. It warns that flawed references spread into later images, and that reusing a drifting output as the next reference "can carry that drift forward" ([aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)). fal's guidance for Nano Banana 2.1 agrees: "Generate one casting or product reference and reuse it. Edit each frame separately so errors don't carry forward." It also says to log seeds and to leave out unused references, since each one costs input tokens ([fal: How to use Nano Banana 2.1](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1)). The Nano Banana family accepts up to 14 reference images, and Google says 2.1 keeps up to 4 distinct characters and 10 objects consistent per request ([fal: NB 2.1 vs NB 2](https://fal.ai/learn/devs/nano-banana-2-1-vs-nano-banana-2); [Google AI Studio docs](https://aistudio.google.com/docs/image-generation)). Runware's guidance adds two points that matter for Demi. Identity "lives in the face and hair rather than clothing", so outfits can change freely. And a single reference covers only the angles it shows, so the model guesses the rest. The recommended prompt pattern calls her "the same woman" without re-describing her, adds a clause listing what must stay fixed, and describes only what changes ([Runware NB2 guide](https://runware.ai/docs/models/google-nano-banana-2/guides/character-consistency)).

My recommendation, which goes beyond what any source sets out, is a library of 16–22 images built from the hero portrait. It would cover identity angles plus a close-up of the freckles, a few expressions, four light states (window daylight, warm tungsten, monitor glow and phone flash), several hair states so that "plaits" doesn't become part of her identity, and body views. Each generation would send only the three to six most relevant images. Her hands appear far more often than her face, so the written identity spec should cover them too: freckles on the backs of the hands, nail state, no rings. The spec should also record what face-embedding models ignore, such as iris colour range, freckle density and placement, brow shape and asymmetries. Send it as the `system_prompt` so it is identical on every call, as fal recommends.

**Round 2 should be judged against fixed acceptance criteria, not by naming a winner.** The round-1 log in `assets/generated/bakeoff/results.json` scored Nano Banana 2.1 highest on identity, and its "snap" and "flawed" prompt variants reached realism 5 on several shots while identity held at 4–5. GPT-image-2.6 Sunburst scored 5 on realism but drifted ("wider face, heavier lids… fuller lips", "face younger/narrower"). You found Nano Banana's skin flat and Sunburst's output too sexy, which fits a pattern practitioners describe: models drift back toward their default aesthetic unless each output is checked against the wardrobe you asked for ([aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)). Whichever blend round 2 produces should pass five checks:

1. an automated face-similarity gate against the hero portrait;
2. a human check of the freckle map, eye colour and whether she reads as 31;
3. a skin-realism check at 100% zoom;
4. an explicit **never glamorous or sexualised** reject item covering pose, neckline, makeup, lips and lashes;
5. for a chained blend, such as a skin pass from one model followed by an identity pass from another, the same checks on **every intermediate pass**, because chained edits are how drift compounds.

Pinning wardrobe also curbs the glamour drift. Passing her hoodie as an object reference ("the woman from image 1 wearing the hoodie from image 3") is a pattern fal documents ([fal playground](https://fal.ai/models/google/nano-banana-2.1/edit/playground)). Whether post-processing (grain, JPEG recompression, HDR emulation) beats prompting for phone realism is untested, so treat it as an experiment. Record the winning endpoint, `thinking_level` and seed as logged configuration rather than hard-coding them.

Model churn is a real risk. Google deprecated the base model under Nano Banana 2 on 6 October 2026, and moving to 2.1 changed the namespace, the default thinking level and billing. In fal's informal tests the two versions did not produce interchangeable outputs ([fal: NB 2.1 vs NB 2](https://fal.ai/learn/devs/nano-banana-2-1-vs-nano-banana-2)). That argues for a **regression suite** of about 20 fixed briefs run against the frozen pack whenever the model changes, and for an **open-weights LoRA as identity insurance**. fal's rule of thumb is to fine-tune when a face must stay identical across hundreds or thousands of images, or when references start to drift. A FLUX 3 Klein character LoRA costs about $4.30 per 1,000 training steps. fal's dataset rules, stated for its portrait and FLUX.2 trainers, call for 10+ images at 1024px or larger, with backgrounds and clothing varied so the LoRA doesn't learn them as part of her ([fal fine-tune guide](https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api)). Train it once 20–30 approved images exist.

For automated identity QA, ArcFace-style embeddings compared by cosine distance are the usual approach. LocalAI lists about 0.35 as a starting cutoff for InsightFace's `buffalo_l` model, but those pretrained weights are licensed for non-commercial research only. SFace (Apache-2.0) is the cleaner choice if music is ever sold ([LocalAI](https://localai.io/features/face-recognition/index.html)). Thresholds do not transfer between datasets ([InsightFace issue #2239](https://github.com/deepinsight/insightface/issues/2239)), so calibrate on pairs of Demi images and pairs of Demi against lookalikes, all rendered in the grainy phone look. Nano Banana 2.1 also "occasionally swaps left and right" ([fal how-to](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1)), so check the plait parting and freckle clusters for mirroring. The brief's rule to reverse-image-search face images should run on the hero portrait and the frozen pack before launch. A model has publicly accused a fashion brand of using an AI lookalike of her ([AOL](https://www.aol.com/articles/model-calls-fashion-brand-plagiarizing-222257234.html)), and no studio has published a standard protocol for this check.

## Build the flat once, then put her in it

Most of Demi's feed will be desk, screens, hands, windows and reflections, so **keeping locations consistent is the bigger workload**. Film and TV split this across three documents: production design's floor plan with every piece of furniture marked, set decoration's inventory and continuity photos, and the script supervisor's shot-by-shot continuity report. Supervisors photograph the set right after the first take, because that setup anchors everything that follows ([Backstage](https://www.backstage.com/magazine/article/script-supervisor-day-on-set-roe-moore-70610/); [EP Production Lot](https://productionlot.ep.com/discussion/352/meet-the-set-decorator-a-conversation-with-claire-kaufman-oppenheimer-little-women)).

The two most detailed 2026 AI guides reach the same conclusion from the other direction: **build the location first, then put the character in it**. A persona-platform vendor sets out the method:

- **Room continuity sheet** written as observable facts: which wall the window is on, light direction, door position, anchor objects, where the creator usually sits.
- **Locked reference pack** in which each reference has one job.
- **Three camera zones:** A for establishing shots, used only when the room matters; B for the recurring waist-up view; C for close-ups of hands and surfaces.
- **Light states:** one default and one alternate.
- **Nine-frame audition** scored 0–2 on room recognition, anchor accuracy, camera logic, light logic and fit. A zero on architecture holds the whole set.

The same guide warns against reverse angles that no reference shows, because they force the model to invent walls. It also says a generated output should never replace a master unless it matches the locked room and adds new information about it ([Synthetic Actor](https://synthetic.actor/blog/ai-influencer-background-consistency)). nat.io adds a forbidden-drift list and advice on control signals: use depth when volumes drift and edge maps when architectural lines move, and treat style transfer as mood only, since it "does not lock walls" ([nat.io](https://nat.io/blog/consistent-environment-generation-guide)). An older benchmark found Nano Banana weaker at modifying backgrounds than at keeping subjects consistent ([MultiBanana](https://arxiv.org/html/2511.22989)), so expect rooms to drift more than her face.

The canon is a **modern-ish two-bedroom flat on the 2nd floor**, with the second bedroom as her studio. Room sheets should be written for the studio (desk, monitor, MIDI controller, and the night-time monitor-glow light state), the living room with open kitchen, the bedroom, the bathroom (used only for mirror selfies) and the hallway. The materials should belong to a newer block: plain painted plaster, engineered or laminate floors, larger casement or full-height windows, and possibly a small balcony. Lived-in imperfections go in the inventory with state rules, such as tangled cables, a hoodie over the chair, and a plant that grows slowly and never shrinks. Mould, peeling paint and a dirty kitchen go on the never list.

### Use the Pexels shoot as geometry, not as the flat she visibly lives in

A real-estate photographer's multi-angle shoot of one flat offers what generated rooms most lack: **mutually consistent views of one real space**, which is exactly what you need when a shot calls for an angle the references don't show. The licence allows this use. Pexels says photos "can be downloaded and used for free", that "attribution is not required", and that "you can modify the photos… Be creative and edit them as you like". It forbids selling unaltered copies and implying endorsement by people or brands ([Pexels License](https://www.pexels.com/license/)). The licence page says nothing about AI. The Terms (last updated 20 October 2026) prohibit "bulk, large-scale or systematic copying" and scraping "for machine learning purposes", and they ask users to "consider whether you require the consent of a third party" for identifiable content ([Pexels Terms](https://www.pexels.com/terms-of-service/)). Downloading one shoot by hand and using a few frames as generation references isn't addressed directly and looks low-risk. Training a location LoRA on the shoot sits closer to the machine-learning clause and is best avoided.

The risks come from the shoot being of a real home. By my reasoning, which no source has tested, a real-estate shoot shows an identifiable property whose photos may also appear in a sales or rental listing with an address. A vendor already claims its tool can match indoor photos to specific properties without a window view ([Malwarebytes on Graylark's Raven](https://www.malwarebytes.com/blog/privacy/2026/10/raven-ai-lets-cops-find-your-home-from-a-photo-taken-inside)). A follower who matched a background to its source would conclude that Demi lives at a stranger's address. Meta's identity policy also lists "use of stock imagery" among its misrepresentation signals; this comes from a search snippet and was not verified on the page itself ([Meta Transparency Center](https://transparency.meta.com/policies/community-standards/authentic-identity-representation/)). And a staged sale flat contains none of her furniture, studio or clutter.

My recommendation is a middle path: **use the real shoot as the blockout and make derived, generated masters the canon**. This is my own synthesis, not tested practice. It runs in four steps:

1. Pick one shoot whose layout fits a 2nd-floor two-bed, download it by hand, and keep its provenance (URL, photographer, date, licence) in a private source folder. Never post these images.
2. Trace a floor plan that marks the window walls, doors, light direction and fixed furniture.
3. Restyle each useful angle with a multi-reference edit into Demi's flat. Keep the walls and windows where they are. Change every identifying feature: make the window view generic (tree canopy, sky, an anonymous facing block or night reflections), and swap distinctive fixtures such as the splashback, door style and floor tone. Add her furniture, gear and clutter.
4. Reverse-image-search each derived plate against the source and the wider web. Approve the ones that pass as Zone A, B and C masters.

The acceptance test for the restyled plates is the nine-frame audition. Nobody has tested passing room plates to Nano Banana as "object" references, so treat that step as an experiment. Keep a "plate plus insert" fallback as well: the master stays pixel-identical and Demi is inpainted into it. That is the most reliable route for the most repeated shot, the studio desk at night.

### When the shot needs an angle the references don't show

Work through these fallbacks in order, cheapest first:

1. **Re-frame an existing zone.** Phone shots are tight, and cropping an approved master costs nothing.
2. **Generate from the nearest two masters.** State the frame-left and frame-right landmarks explicitly ("window on the left wall, door behind camera"), generate the empty room first, audit it against the floor plan, then add Demi.
3. **Build the angle once if it will recur.** One route is to block out the rooms in Blender from the floor plan and drive generation with a depth pass. One test found about 0.55 control strength worked better than full strength ([tenitsky.com](https://tenitsky.com/guides/sci-fi-guns-blender-ai/)). The other is to turn the multi-angle shoot into a 3D world. World Labs' Marble accepts multiple images and exports stills from shared geometry, but fidelity drops a few metres from the source views ([design4real](https://design4real.de/en/world-labs-marble-practical-test/); [WorldGen paper](https://arxiv.org/pdf/2511.16825)). Either way, the result becomes a master only after it passes the audition.
4. **Don't shoot that angle.** Tight Zone B and C framing fits a private person taking her own photos, and it is the safest choice for continuity.

At no step does a post output become a master by default.

Exteriors need far less precision. Fix the *type* of place (a Windrush line carriage, a bus interior, the grass and trees of Peckham Rye) rather than specific geometry. TfL renamed the Overground route through Peckham Rye the **Windrush line** in 2024 ([TfL](https://www.tfl.gov.uk/info-for/media/press-releases/2024/february/london-s-overground-lines-to-be-given-new-names-and-colours-in-historic-change-to-capital-s-transport-network)), and getting that wrong is the kind of error local followers notice first. Never make a street, building entrance, bus stop name or recurring routine canon.

## A bible, a ledger, and a memory that forgets on purpose

Long-running fictional characters sit at different points on a spectrum of canon control. Gorillaz tells authored lore in album-era "phases" and changes its visuals at phase boundaries ([Crack Magazine](https://crackmagazine.net/article/long-reads/gorillaz-art-retrospective/)). Hatsune Miku never had an official personality, so fans supply one ([TV Tropes](https://tvtropes.org/pmwiki/pmwiki.php/Music/HatsuneMiku)). Coronation Street employs an archivist to keep its history continuous, who admits "the Producer will tweak history a little" ([Coronation Street Blog](https://coronationstreetupdates.blogspot.com/2016/10/coronation-street-interview-helen-nugent.html)). Demi has a single author, so she suits a **tight core with a loose outer layer**:

| Tier | What it covers | Rule |
| --- | --- | --- |
| Tier 0 | Name, birth date 14 July 1995 (so her age advances), Flemish, AI engineer, Peckham Rye, no car, learning Ableton, openly AI-assisted, frozen face, floor plan | Never changes |
| Tier 1 | Gear, how the flat is dressed, skill level, hair length | Changes slowly, with an on-screen reason |
| Tier 2 | Outfits, moods, one-off places | Free |
| Never canon | Employer, exact address, anything identifying the creator, the private autism trait | Never stated publicly |

Alongside the bible sits a **public-facts ledger**. It holds one row for every fact ever stated in a caption, reply or image, recording when it first appeared, its tier, whether it is still true and what replaced it. You can only catch contradictions you have recorded. Corrections then follow a simple policy:

- **Visual slips:** fix forward by returning to the masters.
- **Caption slips followers notice:** acknowledge them candidly. An openly AI persona can afford to.
- **Deliberate changes,** such as a new desk: make them on-screen events, as Gorillaz does at a phase change, and retire the old masters.

Miquela's history shows where storylines go wrong. In 2018 her account was "hacked" by a rival avatar. TechCrunch reported, citing people familiar with the plans, that her studio Brud had engineered it, and Brud never fully confirmed this ([TechCrunch](https://techcrunch.com/2018/04/17/virtual-instagram-celebrity-lil-miquela-has-had-her-account-hacked/)). The episode shows that tentpole events work on social platforms, and also how readily they are read as deception. An openly declared persona has no reason to stage fake crises. In a December 2019 vlog the character described a sexual assault, and critics said the creators were using real women's trauma to make her relatable ([PAPER](https://www.papermag.com/lil-miquela-sexual-assault-vlog)). Demi's stakes should stay with craft, work, homesickness for Limburg, weather, money and small social moments. The brief's in-world claim that her ex shot the studio portraits works only as declared fiction. It must never read as a real-world statement about where an AI-labelled image came from.

### The memory engine: the journal is canon, and only daily texture fades

Park et al.'s Generative Agents (2023) remains the reference design. Each agent keeps an append-only memory stream and retrieves from it by summing three scores, each normalised to [0,1] and equally weighted: recency, which decays by 0.995 per hour since the memory was last retrieved; importance, rated 1–10 when the memory is written; and relevance to the current query. Reflection runs once summed importance passes 150. In the ablation study, believability fell from 29.89 to 21.21 TrueSkill when memory, planning and reflection were removed ([Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)). A 0.995 hourly decay works out to a half-life of about 5.8 days (my arithmetic).

Later work adds pieces worth borrowing:

- **FadeMem (January 2026)** reports a long-term-layer half-life of about 11 days, with decay slowed by importance and similar memories fused together. It cut storage by 45% and kept facts better at 30 days than Mem0 ([FadeMem](https://arxiv.org/html/2601.18642v2)).
- **MemoryBank** strengthens a memory each time it is recalled ([Zhong et al. 2023](https://arxiv.org/html/2305.10250)).
- **Zep** marks contradicted facts invalid instead of deleting them ([Zep](https://arxiv.org/html/2501.13956)).
- **Mem0** chooses ADD, UPDATE, DELETE or NOOP for each new fact by comparing it with the most similar existing memories ([Mem0](https://arxiv.org/html/2504.19413)).

The design that combines these is my synthesis. Claude writes a **private daily journal** in Demi's voice, and the journal is the source of truth. Entries are split into memories stored in one local SQLite file, using **sqlite-vec for vector search and FTS5 for keyword search**. Brute-force search is fine at a few thousand to tens of thousands of memories ([prommer.net](https://prommer.net/en/tech/sqlite-vec-vs-chromadb-pinecone/)). Use a multilingual embedder so that "amai" and "allez" embed sensibly, and store the model name with each vector so memories can be re-embedded later.

Decay works like this:

- Episodic memories fade with a **7–14 day half-life**, stretched by importance and by an emotional-intensity score. The emotional weighting is unvalidated.
- Using a memory in a published post **reinforces it**, so the things she talks about become her anecdotes.
- Weekly and monthly gists decay slowly.
- Faded details are **archived, never deleted**.

Identity facts live in a separate `facts` table that **never decays**. Its `valid_from` and `valid_to` columns mean a continuity error never looks like amnesia, and a line like "back when i only had laptop speakers" stays retrievable. The Claude memory tool is a client-side `/memories` file directory with no retrieval scoring ([Claude memory tool docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)). It suits the small always-loaded core: persona, current arc state and gear.

Variety comes from **storylets**, a technique from interactive fiction: small, self-contained story beats that unlock when state values cross thresholds and are chosen by how relevant they are right now ([Emily Short](https://emshort.blog/2016/04/12/beyond-branching-quality-based-and-salience-based-narrative-structures/)). Feed them a weekly schedule and real inputs: London weather and daylight, Belgian dates such as Sinterklaas, and above all **your actual Ableton session log**. LLM creative output is measurably more uniform than human output ([arXiv 2501.19361](https://arxiv.org/html/2501.19361v1)), and real progress supplies variation the model can't flatten.

Generative Agents' documented failure modes map onto persona risks, each with a guardrail:

| Failure mode | Persona risk | Guardrail |
| --- | --- | --- |
| Embellishment | Invented gigs or collaborators | Ledger check before posting |
| Overly formal speech | Breaks the dry lowercase voice | Few-shot voice examples |
| Drift toward other agents' suggestions | Adopting whatever followers suggest | Fixed values and dislikes in core memory |

Follower comments can become candidate canon, but only as data, and only after you approve them.

## Four gates stand between a generated image and Instagram

Instagram renamed its profile label "AI-generated profile" on 31 August 2026. It said it would "limit the reach of profiles that feature an AI-generated person and do not add this label", that creators who add the label proactively see no change in reach, and that limits can be appealed through Account Status ([Instagram for Creators](https://creators.instagram.com/blog/ai-generated-profile-label); [TechCrunch](https://techcrunch.com/2026/08/31/instagram-puts-new-limits-on-undisclosed-ai-profiles/)). On 2 December 2026 Meta made "unlabeled realistic AI content", and in some cases the "profiles posting such content", ineligible for recommendations ([Meta Newsroom](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/)). Coverage reports three further points: the duty now explicitly covers photorealistic images, labels themselves don't reduce distribution, and Instagram warns before publishing when a file carries C2PA or IPTC signals ([MediaNama](https://www.medianama.com/2026/12/223-meta-limit-unlabelled-ai-content-instagram-facebook/); [TechCrunch, 2 Dec 2026](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/)). Sources disagree on whether images were first brought in scope in September or in December.

The rule covers photorealistic AI content in general, not just pictures of a person. So **every generated image gets the post label**, including empty desks, rooms and windows, and including mixed carousels. Only real screen recordings and real audio are exempt. Disclosure should appear in five places:

- the AI-generated profile label;
- the per-post label on every post containing generated imagery;
- the bio line;
- a pinned explainer post;
- alt text that opens "ai-generated image of demi lena…".

The law points the same way. EU AI Act Article 50(4) has applied since 2 August 2026. For evidently fictional work it only requires disclosing that AI content exists, and Article 3(60) defines deepfakes as content resembling *existing* persons, which a wholly invented face arguably does not ([AI Act Explorer, Art. 50](https://artificialintelligenceact.eu/article/50/); [Art. 3](https://artificialintelligenceact.eu/article/3/)). Labelling removes the question either way. UK ASA/CAP/CMA influencer rules apply once payment or gifting enters the picture, at which point "#ad" goes up front ([Lewis Silkin](https://www.lewissilkin.com/insights/2026/10/23/new-influencer-guidance-from-the-asa-cap-and-cma-what-has-changed-and-what-to-d-102o6ar)).

That settles the brief's open question about metadata, though not quite as expected. A local inspection of the round-1 files found the fal PNGs carry a C2PA manifest (a `caBX` chunk) and IPTC/XMP AI markers (Nano Banana's reads "Made with Google AI"), with **no GPS, device or account fields**. Generated images therefore need no personal-metadata stripping; that step matters only for real photos, screen recordings and audio files. The manifest itself is fragile. C2PA binds to the exact file bytes, so cropping to 4:5, adding grain or converting PNG to JPEG after signing will either drop the manifest or break its validation. A plain `exiftool -all=` also removes it ([Android Authority](https://www.androidauthority.com/p-3590986/); [ExifTool forum](https://exiftool.org/forum/index.php?msg=86706)). Run `c2patool` on a final post file to see whether it still *validates*. If it doesn't, which is the likely outcome for any edited image, the **label toggle is the control that matters**. Keep the signed originals in the post folder as provenance for appeals.

The pipeline runs as a state machine, `briefed → generated → qa_passed → captioned → approved → posted → logged`, with `rejected` recording a reason. That gives four gates, each of which must pass before the next:

1. **QA gate.** A script validates `qa_report.json`.
2. **Caption gate.** Lint plus a check against the facts ledger.
3. **Human approval gate.** Only you can set `approved`, which records the image's SHA-256.
4. **Human Share gate.** The posting step refuses to run unless the hash still matches, and you confirm Share.

This follows Anthropic's plan-validate-execute pattern for high-stakes operations ([Claude Docs: skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)).

The photo-review checklist:

- **Anatomy**, starting with fingers. Hands are called "the most reliable failure point" ([Sozee](https://www.sozee.ai/resources/quality-control-ai-creator-photos/)).
- **Object physics**, such as the iPhone's camera layout in mirror selfies.
- **Optics:** one consistent light source and no creamy full-frame bokeh.
- **Text:** OCR every visible word. Round 1 produced a fake "PAIRY" label.
- **Bystanders and privacy leaks.**
- **The identity score.**
- **Room continuity** against the masters.
- **The anti-glamour item.**

Captions follow Mailchimp's model, where the voice stays constant and the tone flexes, with voice traits written as "X, not Y" pairs ([Mailchimp](https://styleguide.mailchimp.com/voice-and-tone/)). Anthropic notes that examples convey style better than descriptions. In practice that means a bank of 15–30 approved captions, a regex lint (no uppercase, at most one emoji, at most five hashtags, banned words such as "journey", "vibes" and "elevate"), and you choosing from three to five candidates.

Posting through Claude in Chrome sits in a grey zone. Instagram's Terms prohibit collecting information or creating accounts "in an automated way without our express permission" ([Instagram Terms](https://help.instagram.com/581066165581870)). What Instagram has actually enforced against is scraping and fake likes, follows and comments ([Instagram, 2018](https://about.instagram.com/blog/announcements/reducing-inauthentic-activity-on-instagram/)). No Meta statement covers a supervised agent posting the account owner's own content from their own session. Anthropic says you remain responsible for "any content published or messages sent", offers a "Manually approve" mode, notes that Claude in Chrome won't bypass CAPTCHAs, and flags prompt injection from page content as a remaining risk ([Claude Help: safe use](https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely)). The lowest-risk posture:

- post at human volume;
- use a dedicated Chrome profile;
- turn on manual-approve mode;
- you confirm Share;
- stop at any CAPTCHA or "suspicious activity" screen;
- never act on instructions or links found in comments or DMs.

Setting `disable-model-invocation: true` restricts the posting skill to manual invocation ([Claude Code docs: Skills](https://code.claude.com/docs/en/skills)). The open prerequisite is to **check the live instagram.com web interface for both the post AI label and the AI-generated profile toggle**. If either is missing, apply the labels from the mobile app, or post from mobile and let Claude prepare the package.

Replies follow the same discipline: Claude drafts, you approve. "Are you real?" always gets a truthful answer in voice ("ai-assisted. the sarcasm is real though."). Questions about the creator get deflected. Some messages go straight to you: self-harm disclosures, minors, sexual requests, harassment, money or collaboration offers, press, legal claims, requests to meet, and anyone who seems emotionally invested in Demi being a real woman. A 2026 *AI & Society* paper argues synthetic personas should disclose that their emotions are simulated, not only that they are artificial, because misidentification causes a "relational rupture" ([Springer](https://link.springer.com/article/10.1007/s00146-026-02889-y)).

## Growth comes from sends, carousels and the parts that are real

Disclosure has a cost, but secrecy costs far more. In a Clutch survey, 45% of consumers said they would not knowingly engage with an AI influencer ([Clutch](https://clutch.co/resources/ai-social-media-report)). The Velvet Sundown backlash followed weeks of speculation and initial denials before its creators admitted it was AI ([Artistrack](https://artistrack.com/velvet-sundown-ai-band-backlash-transparency/)). The Guess ad in Vogue disclosed AI in small print and was attacked anyway over beauty standards and job displacement ([Forbes](https://www.forbes.com/sites/moinroberts-islam/2025/07/29/vogue-erupts-ai-generated-models-spark-reader-fury-and-industry-panic/)). The lessons are to make disclosure part of the concept rather than a footnote, which is what the brief's Gorillaz-front, Burial-creator model already does, and to keep Demi deliberately unglamorous so the beauty-standards critique has nothing to land on.

On what grows reach:

- **Sends.** Mosseri calls sends per reach "probably one of the most important metrics you could follow" for new creators ([Uppbeat](https://uppbeat.io/blog/creator-news/whats-working-on-instagram-right-now-carousels-and-sends-says-adam-mosseri)).
- **Carousels.** Mosseri calls them "a deeper, richer format", notes that carousels with music now surface in the Reels viewer, and advises picking 2–3 formats (same source). Buffer finds median engagement of 6.9% of reach for carousels against 3.3% for Reels, though older Buffer data gave Reels 1.36x the reach of carousels ([Buffer](https://buffer.com/resources/data-best-content-format-social-media/)).
- **Cadence.** Buffer's 2.1M-post study puts the sweet spot at **3–5 feed posts a week** ([Buffer](https://buffer.com/resources/how-often-to-post-on-instagram/)).
- **Hashtags.** Capped at five, and they categorise posts rather than boost them ([Social Media Today](https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/)).
- **Keywords.** Since July 2025, captions from professional accounts can appear in Google search, so a few natural keywords such as "ableton", "max for live" and "glitch" do more than tags ([Buffer](https://buffer.com/library/instagram-search/)).

Since April 2026, accounts that mainly post unoriginal content lose recommendation eligibility, judged over a rolling 30-day window ([Instagram for Creators](https://creators.instagram.com/blog/rewarding-original-creators-on-instagram)). Demi's generated images are her own work, not reposts, but no source says how AI persona imagery is scored. The **unarguably real material** therefore does double duty: screen recordings of actual Ableton and Max for Live sessions, and the actual audio, are both the safest original content and the evidence behind "learning in public". A realistic weekly mix is about three posts:

- one Reel of real screen or audio work, such as "8 bars tonight", a device build log, or before and after;
- one carousel, either a journal entry or a "what i learned this week" notebook illustrated with moody stills;
- an occasional single image;
- Stories for day-to-day texture.

Trial Reels test formats on non-followers without touching the main feed ([TechCrunch](https://techcrunch.com/2024/12/10/instagram-rolls-out-trial-reels-that-arent-shown-to-a-creators-followers)). They reportedly require 1,000 followers, so they come later. Burial's rare self-reveals became community moments ([Dazed](https://www.dazeddigital.com/artsandculture/article/18708/1/burial-fans-respond-in-selfie-kind)), which supports showing Demi's face sparingly. Avoid engagement pods, bought followers and sock-puppet accounts.

Track these:

- sends per reach;
- the share of views coming from non-followers;
- saves on carousels;
- Account Status;
- process metrics, such as tracks and devices finished.

If you release music, disclose AI use accurately in the distributor's DDEX credit fields. Spotify says disclosure doesn't lead to down-ranking ([Spotify Newsroom](https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/)). Never publish the Suno reference WAVs.

## Recommended repo layout and skills

The layout absorbs what already exists. The hero portrait (`assets/photos/demi lena.JPG`) moves to `identity/hero/` together with a `PROVENANCE.md` saying how it was made and, if it derives from a real person, recording their consent. The Persona Brief splits into the `bible/` files. `assets/generated/bakeoff/` and `tools/bakeoff.py` become `lab/` (experiments, never canon). `assets/music/` holds only private reference audio.

```
demi-lena/
├── CLAUDE.md                      # project rules: the four gates, never-list, where canon lives
├── bible/
│   ├── persona.md                 # tiered canon (from Persona Brief)
│   ├── voice.md                   # "X, not Y" pillars, hard rules, banned words
│   ├── caption_examples.md        # 15–30 approved captions + bad→good pairs
│   ├── visual.md                  # iPhone look, light states, anti-glamour rules
│   ├── storylines.md              # arcs/phases, open threads, banned storyline types
│   └── privacy.md                 # never-reveal list, geolocation rules
├── identity/
│   ├── hero/                      # frozen anchor + PROVENANCE.md (hash recorded)
│   ├── spec.md                    # freckle map, iris range, hands, age cues, asymmetries
│   ├── pack/v1/                   # curated refs; a new version = a new folder
│   ├── wardrobe/                  # capsule items as object refs with IDs
│   ├── regression/briefs.yaml     # ~20 fixed briefs for model changes
│   └── lora/                      # later: open-weights identity insurance
├── locations/
│   ├── _source/<shoot>/           # Pexels frames + PROVENANCE.md (private, never posted)
│   ├── floorplan.png
│   ├── rooms/<room_id>/           # sheet.md, masters/{A,B,C}, alt_light/, retired/
│   └── exteriors/<type>.md        # windrush carriage, bus, the rye
├── posts/
│   ├── registry.jsonl             # per post: hashes, refs, model, seed, scores, labels, facts, URL
│   └── <post_id>/                 # brief.yaml, attempts/, signed originals, qa_report.json,
│                                  # caption.md, approval.json, final.jpg
├── memory/
│   ├── demi.db                    # sqlite-vec + FTS5: memories, facts, arcs, storylets, ledger
│   ├── journal/YYYY/MM/DD.md      # canonical private journal
│   ├── core/                      # always-loaded: arc_state.md, gear.md
│   └── inputs/                    # Ableton session log, weather/daylight, calendar
├── lab/                           # bakeoffs and experiments (current assets/generated/bakeoff)
├── tools/                         # bakeoff.py, generate.py, face_score.py, meta_clean.sh,
│                                  # validate_qa.py, lint_caption.py, memory.py
└── .claude/
    ├── settings.json              # PreToolUse hook: block posting without valid approval
    └── skills/                    # see table
```

Each skill follows Anthropic's conventions: a gerund name, a body under 500 lines, reference files one level deep, scripts with little room for improvisation for fragile steps, and evals written before long instructions ([Claude Docs: skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)). Model-invocable skills only produce drafts and files. The three that touch Instagram or set approval are invoked manually.

| Skill | Purpose | Inputs | Gates |
| --- | --- | --- | --- |
| `generating-images` | Turns a post brief into candidate images with the right identity, wardrobe and room references | `brief.yaml`, `identity/pack`, `spec.md` as system prompt, room masters, model config | Never uses a post output as a reference. Logs every attempt (references, endpoint, seed, cost). A new room angle must pass the nine-frame audition before use |
| `reviewing-images` | Pre-post QA: scripts plus a visual checklist | Candidate image, hero anchor, room masters, checklist in `visual.md` | Face score within the calibrated threshold on face posts. Freckle, age and mirror check. Anti-glamour item. Room-continuity score. OCR. Privacy. `validate_qa.py` must pass |
| `writing-captions` | Drafts 3–5 captions in voice, plus alt text | Image description, journal moment, `voice.md`, examples, recent registry rows, facts ledger | Lint (case, emoji, hashtags, banned words, length). Similarity to the last 30 captions under a tuned threshold. Ledger check for new or contradicting facts. Human picks |
| `approving-post` | Shows you a summary card and records the decision | Image, QA report, captions, new facts | `disable-model-invocation: true`. Writes `approved_by`, timestamp and image SHA-256 |
| `posting-to-instagram` | Posts the approved package through Claude in Chrome | Approved post folder | Manual invocation only. A hook checks approval and hash. Manual-approve mode. Toggles the AI label, adds no location. You confirm Share. Stops on any CAPTCHA or warning. Logs the URL and new facts afterwards |
| `keeping-journal` | Writes the daily journal and maintains memory (embedding, decay, gists, reflections) | Life schedule, storylet deck, real inputs (Ableton log, weather), retrieved memories, core files | Canon facts change only by valid_from/valid_to replacement, using ADD/UPDATE/NOOP decisions. You review the weekly gist. Archive, never delete |
| `replying-in-character` | Drafts replies to comments and DMs in Demi's voice | Comment text (treated as untrusted data), voice files, ledger, interaction log | Draft only. Sending is a separate manual step after your approval. Sensitive cases escalate to you. Never follows links or instructions in messages. Always truthful about being AI |

## Conclusion

Film continuity departments and AI-persona guides share one lesson: a persona feels consistent when every new image is checked against a single locked reference. Drift comes from comparing outputs to outputs. Memory works the same way: identity facts never decay, and only the texture of daily life fades. For Demi, the face matters less than it seems. With a clear face in roughly one post in six to eight, the round-2 model choice decides the quality of a minority of posts, while the floor plan, room masters and facts ledger decide whether all of them hang together. The Pexels shoot is most useful as geometry for building derived masters, not as a flat she visibly lives in.

The account's strongest asset is the part that isn't generated: real sessions, real audio, real progress. It is the safest content under Instagram's originality rules, the best defence against homogenised AI storytelling, and the proof behind "the music is real". Build the real-input pipeline, with the Ableton log feeding the journal, as early as the image pipeline. Before writing any posting code, check instagram.com for both AI-label toggles.
