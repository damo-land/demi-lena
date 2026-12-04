# Character Consistency for a Photorealistic AI Persona (as of December 2026)

Scope note: this research covers what studios and solo creators do to keep one photorealistic AI face consistent across hundreds of posts, applied to "Demi Lena" (auburn plaits, freckles, pale blue eyes, 31, iPhone-style self-shot look), with fal.ai `google/nano-banana-2.1/edit` as the planned engine. Tags used below: "[snippet]" means the claim comes from a search-result summary and the page itself was not opened. "[older]" means 2017–2024 practice.

## 1. How the well-known studios (Brud/Miquela, The Clueless/Aitana, Aww/Imma, Shudu) and solo creators produce consistent faces

### Takeaway
None of the legacy studios has published a technical consistency method. The first generation (Shudu 2017, Miquela 2016–18, Imma 2018–19) were 3D/CGI characters, where consistency comes free because the face is one fixed 3D asset rendered again and again. Aitana (2023) was among the first diffusion-era personas, and her studio says only that it "invested in understanding how AI worked" so she would always look the same. Solo creators in 2025–2026 mostly use multi-reference edit models (Nano Banana family), and some add LoRAs for long-running personas (see section 3).

### Cited Findings
**Shudu (Cameron-James Wilson) [older]**
- Created in April 2017 by fashion photographer Cameron-James Wilson. Her look draws largely on the "Princess of South Africa" Barbie doll, and she is billed as "the world's first digital supermodel". The Wikipedia article names no software and describes no process. — [Wikipedia: Shudu Gram](https://en.wikipedia.org/wiki/Shudu_Gram)
- Shudu is described as a 3D-modelled project whose renders reflect "the hyper-real level of detail in Cameron's 3D modelling". No tool (Daz, Blender, CLO) is named in any retrieved source. [snippet] — [Trend Hunter](https://www.trendhunter.com/trends/digital-model)

**Lil Miquela (Brud, later Dapper Labs) [older]**
- Brud keeps its pipeline private. A secondary summary says Miquela is built with 3D rendering software and motion capture, then composited into real-world backgrounds. This is not a Brud disclosure. [snippet] — [Cut the SaaS](https://www.cut-the-saas.com/ai/the-ai-behind-virtual-influencer-lil-miquela)
- In a 2018 Hypebeast/The Cut piece, motion-graphics artist Preston Jessee demonstrates the steps for making a CG avatar "like Miquela". The steps are only in the embedded video, not the text. The same piece notes Brud had raised $6M. — [Hypebeast, May 2018](https://hypebeast.com/2018/5/lil-miquela-cgi-influencer-design-process)
- For a BMW iX2 spot, the agency reportedly chose AI face replacement over a traditional 3D face for Miquela in live-action footage, with an AI model trained for more than 3,000,000 iterations. This was one commissioned project, not necessarily Brud's standard method. It suggests the shift from pure CGI to a hybrid: a real body double plus a trained face-replacement model. [snippet; page returned 403] — [LBB Online](https://lbbonline.com/news/how-reality-inspired-bmw-make-it-real-spot-for-the-ix2-electric-sav)

**Imma (Aww Inc.) [older, with 2024 update]**
- Aww says it gave imma a photorealistic appearance, set her in full-CG backgrounds and composited her naturally into live-action backgrounds. It has also shown motion capture, and it frames generative AI as the next stage of its virtual-human work (2024). [snippet; Japanese source] — [The Bridge (JP), Aug 2024](https://thebridge.jp/2024/08/how-gen-ai-will-change-virtual-human-a-challenge-of-aww-accentureventures)
- Imma was made "with astounding attention to detail, including dark roots on her pink dyed hair". [snippet] — [Engadget, May 2019](https://www.engadget.com/2019/05/22/the-big-picture-virtual-model-imma)
- An Aww presentation covers producing virtual-human video in Unreal Engine 4. [snippet] — [SlideShare (Aww, 2021)](https://www.slideshare.net/slideshow/virtual-human-awwufe2021s/248481245)

**Aitana López (The Clueless, Barcelona)**
- Fanvue's documentary write-up (May 20, 2026) says the team (Rubén Cruz, CEO, and Andrea García, Creative Director, plus art directors, video editors, writers and strategists) found her face hard to keep consistent, so they "invested in understanding how AI worked, so that Aitana would always come out looking the same." It names no tools. Before launch they ran an audience analysis, then built moodboards, persona development and storytelling, and they use a natal chart to guide her personality. She started as a single image; lip-sync and video came later. — [Fanvue blog, 2026](https://www.fanvue.com/blog/aitana-lopez-documentary)
- Coverage describes her photos as "created through AI tools and enhanced with Photoshop" and reports earnings of up to about €10k/$11k a month. [older, 2023–2024; snippet] — [Euronews, 2024](https://www.euronews.com/2024/12/27/meet-the-first-spanish-ai-model-earning-up-to-10000-per-month); [Fortune, Nov 2023](https://fortune.com/europe/2023/11/23/spanish-influencer-agency-earned-11000-ai-model-posers/)

**Solo creators, 2025–2026**
- Some AI-influencer faces are derived from real people, and some creators teach deepfake face-swaps onto real people's content. In one case, a TikTok creator (Gracie Nielson) found her videos re-posted with a stranger's AI-generated face grafted onto her body. [snippet] — [Futurism](https://futurism.com/ai-generated-influencers)

### Inferences
- The "consistency for free" in 3D pipelines (Shudu, Imma, Miquela) came from one fixed asset. The diffusion-era equivalent is a frozen, curated reference pack plus, optionally, a trained identity (LoRA). Demi Lena's reference pack should be treated with the same version control as a 3D asset.
- The Clueless's public emphasis on brand bible, persona and storytelling, rather than tooling, suggests that narrative consistency (recurring places, objects, routines) does much of the work of making a persona feel like "the same person".
- Face-swap on real bodies is the riskiest technique (consent, likeness, platform policy) and doesn't fit an openly declared AI alter ego. Avoid it.

### Gaps
- No primary technical disclosure from Brud/Dapper Labs, The Clueless, Aww or Cameron-James Wilson was found. Specific tools for Shudu (often said to be Daz 3D / CLO 3D) and Aitana (one unattributed search summary said Fooocus) could not be confirmed from a retrievable source.
- Imma's widely described method (a CG head composited onto photographed real bodies) was not confirmed by any page retrieved in this session.
- No Reddit, r/StableDiffusion or r/comfyui threads surfaced in searches. Solo-creator practice here rests on vendor and tutorial blogs.

## 2. Character sheets and reference packs: contents, size, generation and curation

### Takeaway
Practitioner guidance converges on a small, clean, curated pack: one neutral "hero" headshot, front/three-quarter/profile angles, body views, and a few candid variations, roughly 6 to 14 images. Each reference should be sharp, evenly lit and unobstructed, and there should be one reference for each viewpoint you plan to show. Generate the pack once from the seed portrait, curate it hard, freeze it, and always go back to it rather than chaining from recent outputs.

### Cited Findings
- **A concrete 11-image pack:** (1) a neutral front headshot in plain light, with no beauty filter, no hands near the face and a clear hairline; (3) frontal, three-quarter and profile angles, keeping age, hair, makeup level and lens feel the same; (3) front, side and back body views in simple fitted clothing; (4) candid scenes that vary location, crop, expression and light without changing defining features. — [aiphoto.ai, Jul 2026 (upd. Sep 2026)](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- **Pack QA:** contaminated references propagate. Watch for extra fingers, inconsistent eye colour, shifting tattoos, duplicate accessories and heavy retouching. Reusing an already-drifting output as the next reference "can carry that drift forward". When likeness breaks, go back to the approved identity pack instead of iterating on the drifted image. — [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- **Acceptance test for a pack:** a four-image test with a neutral close portrait, a three-quarter outdoor portrait, a full-body outfit change and a repeat of the first portrait, with reference and model fixed. Inspect run-to-run variation. — [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- **Reference quality and coverage (Nano Banana 2 guidance; Runware, not Google):** a sharp, well-lit, unobstructed reference transfers identity better than a busy or low-res one. A single reference only covers the views it shows, so unseen sides get guessed. Add a reference for each viewpoint you'll show. Identity "lives in the face and hair rather than clothing", so outfits can change freely. Approved outputs can be passed back as references to "lock an approved image and build from it". — [Runware: Nano Banana 2 character consistency](https://runware.ai/docs/models/google-nano-banana-2/guides/character-consistency)
- **Nano Banana 2.1 on fal:** "Generate one casting or product reference and reuse it. Edit each frame separately so errors don't carry forward." Use `seed` to log approved images, and use high thinking for multi-reference work. Leave unused references out (each adds about 1,120 input tokens, about $0.002). — [fal: How to use Nano Banana 2.1 (upd. Oct 12, 2026)](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1)
- **How many refs:** the 2.1 edit endpoint accepts up to 14 images in `image_urls`. Google states 2.1 keeps up to 4 characters (distinct people) and up to 10 objects consistent per request. — [fal: NB 2.1 vs NB 2 (Oct 14, 2026)](https://fal.ai/learn/devs/nano-banana-2-1-vs-nano-banana-2); [fal how-to](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1). The fal API spec states no maximum count for `image_urls`. — [fal NB 2.1 Edit llms.txt](https://fal.ai/models/google/nano-banana-2.1/edit/llms.txt)
- **Referencing convention:** refer to inputs by position ("the woman from image 1", "the jacket from image 2") and name the fixed parts of each image next to the change. — [fal how-to](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1); [fal playground examples](https://fal.ai/models/google/nano-banana-2.1/edit/playground)
- **Generating 360°/turnaround views from one portrait with NB 2.1** is an established vendor workflow (title only; page not opened). — [WeShop](https://www.weshop.ai/solutions/models/identity-consistent-ai-character-360-views-nano-banana-2-1)
- **Prompt pattern:** call the subject "the same woman" and don't re-describe her appearance (the reference supplies it). Add a keep-clause listing the features that must stay identical, and describe only what changes (scene, pose, light). — [Runware NB2 guide](https://runware.ai/docs/models/google-nano-banana-2/guides/character-consistency)

### Inferences
- Proposed pack for Demi Lena (synthesis, not sourced as a standard). Generate with NB 2.1 from the studio portrait, then curate:
  - **Identity core (6–8):** a neutral front headshot (the studio portrait); left and right three-quarter views; left and right profiles; a slight high angle (selfie angle); a slight low angle; a close-up of the freckle map.
  - **Expressions (3–4):** a soft smile, a big laugh (teeth), a neutral/serious look, mid-speech.
  - **Lighting (3–4):** window daylight, golden-hour outdoor, warm indoor tungsten at night, harsh overhead or phone flash. Pale blue eyes and auburn hair shift colour most under these.
  - **Hair states (2–3):** two plaits (canonical), one plait, loose/undone, so "plaits" doesn't fuse into identity.
  - **Body (2–3):** front, side and back in fitted basics.

  That totals about 16–22 curated images. Each request should then send only the 3–6 most relevant (an identity core subset plus any scene or wardrobe refs) rather than all 14, since every reference costs tokens and dilutes intent.
- Keep a written "identity spec" beside the images: eye colour hex range, freckle density and distribution (nose bridge, cheeks, forehead?), brow shape, face shape, hairline, any asymmetry or moles, skin undertone, age cues. Put it in `system_prompt` so it is identical on every call (fal recommends `system_prompt` for fixed rules).
- The 4-character limit is about four distinct people in one image. Whether NB 2.1 gets more identity fidelity from, say, 6 images of the same person than from 3 is not documented. Test it empirically with the face-similarity QA in section 4.

### Gaps
- No authoritative source gives an optimal number of same-person references for NB 2.1. One unattributed search summary claimed NB 2.1 allows "up to four character images" of 14, and another said "up to 6 reference images". These conflict with fal/Google's "4 characters" (distinct people) phrasing and couldn't be traced to a URL.
- A blog claim of "95% consistency with 8–14 angle sheets" and a claim that identity drifts after about 8–10 sequential edits (re-anchor every 5–8) appeared only in unattributed search summaries, so they are unverified.

## 3. LoRA / fine-tuning vs multi-reference editing models (2025–2026 trade-offs; when to combine)

### Takeaway
In 2026, multi-reference edit models (Nano Banana 2/2.1, FLUX.2 / FLUX 3 Klein editing, etc.) are the default for getting started and for most single images. fal's own guidance says fine-tuning pays when "a subject, face, or style must stay identical across hundreds or thousands of images", or when reference drift appears. That is exactly Demi Lena's case. The common hybrid: settle the look with reference editing, curate 10–30 consistent images, then train a LoRA on an open-weights model as a durable identity asset, while still using edit models for scene and wardrobe changes.

### Cited Findings
- **fal's rule of thumb:** fine-tune when a subject or face must stay identical across hundreds or thousands of images (especially from text-only prompts), or when reference images drift. For a handful of images or a one-off campaign, reference editing on FLUX.2 [dev] or FLUX 3 Image Klein needs no training. — [fal: How to fine-tune FLUX with an API (Oct 31, 2026)](https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api)
- **Trainers on fal (same source):**
  - **Person's face:** `fal-ai/flux-lora-portrait-trainer` (FLUX.1 [dev]), 2,500 default steps, $6.00 for 2,500 steps.
  - **Character/style/product:** `blackforestlabs/flux-3/klein/base/trainer` for new projects, at $0.0043/step (1,000 steps = $4.30). Alternatives are FLUX.1 fast ($2/1k steps) and FLUX.2 [dev] trainer v2 ($6.40/1k steps).
  - **Inference:** Klein LoRA inference at `blackforestlabs/flux-3/klein/base/text-to-image/lora` (up to 3 LoRAs, scale 0–4), and FLUX.2 at `fal-ai/flux-2/lora`.
  — [fal fine-tune guide](https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api)
- **Dataset rules (same source):**
  - Portrait/FLUX.2 trainers need 10+ images, at 1024px or larger, with no compression artifacts or watermarks. Consistency matters more than volume.
  - Vary anything you don't want learned (backdrops, and by extension clothing and hair states).
  - Caption the changing parts (setting, pose, light) and name the subject only by a meaningless trigger token.
  - Sweep 500 / 1,000 / 2,000 steps in parallel: too few and the identity doesn't stick, too many and outputs copy the training set.
  — [fal fine-tune guide](https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api)
- **Combining with edit models:** fal says an edit LoRA trained on before/after pairs makes a reference-image workflow repeatable. Klein has an edit trainer (`blackforestlabs/flux-3/klein/base/trainer/edit`, up to 10 input images per pair), and Kontext and FLUX.2 edit trainers also exist. — [fal fine-tune guide](https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api)
- fal's FLUX.2 LoRA guide recommends 20 to 1,000 images reflecting the same subject or identity. [snippet] — [fal blog: Training FLUX.2 LoRAs](https://blog.fal.ai/training-flux-2-loras)
- Black Forest Labs' Klein docs suggest 800–1,200 steps for character LoRAs with 10–15 images, high-res (1024px+) images, detailed descriptive captions, and monitoring samples for overfitting. [snippet] — [BFL: FLUX.2 Klein training](https://docs.bfl.ai/flux_2/flux2_klein_training)
- **Pro-reference camp:** a vendor blog argues LoRA training is "largely redundant" for headshots, portraits, editorial and influencer content now that reference models exist. [snippet; vendor] — [Segmind blog](https://blog.segmind.com/lora-training-for-consistent-character-is-dead-2/). RunDiffusion argues one strong reference plus prompt constraints can produce consistent campaign variants with NB 2. [snippet; vendor] — [RunDiffusion](https://www.rundiffusion.com/nano-banana-2-consistent-character-images)
- **Limits of reference editing:** large pose or camera changes can drift, and every generation needs a good reference. LoRA failure modes include bad captions or repetitive training images that bake in clothing, angles and artifacts. Face swaps may not preserve body, hair or age. — [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- **Cost comparison:**
  - **NB 2.1 edit:** about $0.04 (1K) / $0.06 (2K) / $0.135 (4K) per image at minimal/medium thinking. — [fal how-to](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1)
  - **Klein LoRA training plus 1,000 images at 1MP:** about $16.30 (distilled) or $39.30 (base). — [fal fine-tune guide](https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api)

### Inferences
- Vendor and tutorial sources broadly agree: reference editing is fast to start, and a LoRA suits a long-running persona once the look is locked. Train only after you have a curated set worth preserving. (This is a synthesis across several blogs; no single source is authoritative.)
- For Demi Lena, a LoRA on an open-weights model (FLUX 3 Klein / FLUX.2 dev) is valuable mainly as insurance. A closed model can be deprecated (see section 6), and NB's "reference memory" lives only in the pack plus prompt. A LoRA file is an identity asset you own and can re-run in 2027.
- Suggested hybrid: (1) NB 2.1 builds the pack from the studio portrait; (2) curate 20–30 best images that pass the section-4 QA, varied in background, clothing, light and hair state but fixed in identity; (3) train a Klein character LoRA and sweep steps; (4) run production on NB 2.1 with the reference pack, and fall back to or cross-check with Klein+LoRA when NB drifts or changes version; (5) optionally use a LoRA output as a fresh reference for NB, re-QA'd against the hero portrait.

### Gaps
- No independent, quantitative head-to-head (identity similarity across hundreds of images) of NB 2.1 vs LoRA vs GPT-image vs Seedream was found.
- Nothing was retrieved on IP-Adapter FaceID, InstantID or PuLID in 2026. These were the main open-source face-ID adapters in 2024–2025 [older], and their current relevance next to Klein/FLUX.2 is unverified here.
- No details were retrieved on GPT-image, Seedream or FLUX Kontext consistency behaviour in late 2026.

## 4. Identity-drift QA: automated face similarity, human review, and avoiding the "too polished" look / phone-photo realism

### Takeaway
Practitioners combine (a) an automated face-embedding gate, using ArcFace/InsightFace cosine distance against the hero portrait with a threshold calibrated on your own pairs, and (b) a human checklist: eyes, nose, jaw, hairline, age, skin tone, plus persona-specific marks such as the freckle map and pale-blue iris. Log every approved image's reference set, prompt, model, seed and settings. Phone-photo realism comes mostly from prompt patterns (named phone, arm's-length or wide-angle selfie perspective, sensor noise, micro-blur, visible pores, "no beauty filter"). Evidence for these is community prompt libraries, not controlled tests.

### Cited Findings
- **ArcFace thresholds:** LocalAI's docs list a recommended cosine-distance cutoff of about 0.35 for InsightFace `buffalo_l` (ArcFace R50) and about 0.40 for `buffalo_s`. SFace has about 0.363 and is Apache-2.0. [snippet] — [LocalAI: Face recognition](https://localai.io/features/face-recognition/index.html)
- **Licensing caveat:** InsightFace's `buffalo_l/s/m` pretrained weights are for non-commercial research use only, even though the `insightface` Python library is MIT. A commercial persona needs a licensed pack or an alternative such as SFace. [snippet] — [LocalAI](https://localai.io/features/face-recognition/index.html)
- **Calibration:** the threshold for a target false-accept rate is dataset-dependent, so a threshold tuned on one dataset may not transfer. [snippet] — [InsightFace GitHub issue #2239](https://github.com/deepinsight/insightface/issues/2239); [CEUR-WS paper](https://ceur-ws.org/Vol-4164/short3.pdf)
- **Research practice:** a 2026 arXiv paper on identity in diffusion models measured identity consistency as average and maximum pairwise cosine similarity of InsightFace embeddings across generated images. [snippet] — [arXiv 2602.18533](https://arxiv.org/pdf/2602.18533)
- **The ArcFace paper (method basis):** additive angular margin loss. [older, 2018] — [arXiv 1801.07698](https://arxiv.org/pdf/1801.07698v2)
- **Human review checklist:** compare eyes, nose, jaw, hairline, age and skin tone against the neutral headshot. Check the output followed the requested wardrobe rather than reverting to the model's default aesthetic. — [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- **Record-keeping:** "Save the first attempt in every case, including failures," and count each repair. For approved posts, save the reference, prompt, model, seed or settings, aspect ratio and repair notes. — [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- **NB 2.1-specific checks:** Google says the model occasionally swaps left and right, so check placement on every output. That matters for asymmetric features such as a plait parting, a mole or freckle clusters. Painted marks can survive into output. — [fal how-to](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1)
- **Phone-realism prompt patterns** in community libraries:
  - Imperfection terms: pores, freckles, slight redness, "no beauty filter".
  - Camera cues: a named iPhone, wide-angle distortion with arm's-length perspective, mild sensor noise, handheld micro-blur, light compression or grain.
  - Explicit anti-polish lines, e.g. "avoid any CGI, overly polished, or synthetic appearance".

  [snippet; unverified community prompts] — [PromptZone: prompting deliberate imperfection](https://www.promptzone.com/cillian_yoon/prompting-deliberate-imperfection-for-realistic-ai-photos-3129); [prompts.chat: amateur mirror selfie](https://prompts.chat/prompts/cmjr2z299000qi804suclc7w6_amateur-mirror-selfie-with-natural-look); [YouMind: authentic smartphone selfie](https://youmind.com/prompts/authentic-smartphone-selfie-closeup-portrait-28787); [God of Prompt: "your AI images look fake"](https://godofprompt.beehiiv.com/p/your-ai-images-look-fake)

### Inferences
- A cosine distance under about 0.35 (similarity over about 0.65; this conversion is my own arithmetic) against the hero portrait is a reasonable starting gate. It needs calibrating on Demi-vs-Demi pairs and Demi-vs-lookalike pairs from your own pipeline. Track similarity against the hero portrait (absolute anchor) and against the rolling median of the last N approved posts (to catch slow drift). Alert on a downward trend, not only on single failures.
- Embedding models largely ignore freckles, eye colour and hair colour. Add cheap pixel-level checks: iris hue/lightness sampled from detected eye landmarks, hair hue in a segmentation mask, and a freckle-density estimate on a cheek patch. Keep human review for the freckle map, since freckle placement is a strong "same person" cue that ArcFace won't police.
- Age drift: generators tend to drift faces younger and smoother. Include an "age 31" check in human review (fine lines at the eyes, skin texture), and keep a reference showing natural texture.
- Let face-similarity gates run on the face crop only. Phone-style degradations (grain, blur, flash) can lower ArcFace scores, so calibrate on images with the target aesthetic, not only clean studio shots.
- For an openly declared AI persona, "imperfection" prompts serve aesthetic realism, not deception. Keep the disclosure labelling separate from the look.

### Gaps
- No source gives a face-similarity threshold validated specifically on generated-vs-reference pairs of the same synthetic persona.
- No sourced guidance was found on post-processing (adding film grain, JPEG recompression, iPhone HDR/tone-mapping emulation, lens distortion) or on whether NB 2.1's `output_format: jpeg` plus downstream processing works better than prompting.
- No independent testing of which "phone photo" prompt terms actually reduce the "too polished" look.

## 5. Wardrobe, hair and style consistency (capsule wardrobe docs, recurring items)

### Takeaway
There is little published practitioner material. The one sourced guide says to keep a scene template where only outfit and setting change while the identity reference stays attached, check that the model didn't revert to its default aesthetic, and fix a palette or styling within scene families. Reference-edit models handle recurring garments as "object" references: NB 2.1 keeps up to 10 objects consistent per request.

### Cited Findings
- Keep the reference attached and change only outfit and setting in a fixed scene template. Check the output followed the requested wardrobe rather than reverting to the model's default aesthetic. Within scene families, keep brand styling or the colour palette fixed. — [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- NB 2.1 keeps up to 10 objects consistent per request (Google's figure). Its Elo for product consistency is 1024 vs 955 for NB 2 (Google model card, not independent). — [fal: NB 2.1 vs NB 2](https://fal.ai/learn/devs/nano-banana-2-1-vs-nano-banana-2)
- Combining a person and a garment by position works ("the woman from image 1 wearing the jacket from image 2"). — [fal playground](https://fal.ai/models/google/nano-banana-2.1/edit/playground)
- Identity sits in face and hair, not clothing, so outfit changes don't break identity with reference models. — [Runware NB2 guide](https://runware.ai/docs/models/google-nano-banana-2/guides/character-consistency)
- Put fixed rules in `system_prompt` and the shot in `prompt` so construction details stay identical across requests. — [fal how-to](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1)
- When training a LoRA, vary what you don't want learned (e.g. clothing and backgrounds). Otherwise the outfit becomes part of the identity. — [fal fine-tune guide](https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api); [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer)
- Detail-level hair cues helped sell 3D persona realism, e.g. Imma's visible dark roots under pink dye. [older; snippet] — [Engadget, 2019](https://www.engadget.com/2019/05/22/the-big-picture-virtual-model-imma)

### Inferences
- Build a "capsule wardrobe" asset library: about 15–25 recurring hero items (e.g. a specific knit, a denim jacket, signature jewellery, phone case, tote, glasses), each photographed or generated on a plain background as an object reference with an ID. Each post's brief then references, for example, `IDENTITY_01, IDENTITY_03, JACKET_DENIM_01`.
- Treat the phone case and any jewellery as continuity anchors. In mirror selfies the phone is in frame, and real people reuse the same case for months.
- Hair state as a controlled variable: define canonical plait style (Dutch vs French, parting side, tie colour) and approved alternates in the spec. Watch for left/right parting swaps (a known NB 2.1 mirror issue).
- Seasonal rotation (wardrobe swaps per season) adds realism. Keep a continuity log (what was worn when, in which location) so outfits recur plausibly.

### Gaps
- No studio or creator capsule-wardrobe document or style bible was found publicly. Evidence here rests on one tutorial blog plus model docs.

## 6. Pitfalls: drift over time, model version changes, resemblance to real people

### Takeaway
The three main risks are: (1) compounding drift from chaining outputs as new references; (2) model churn, which is concrete. Google deprecated the base model under Nano Banana 2 (`gemini-3.1-flash-image`) on Oct 6, 2026, and moving to NB 2.1 changed endpoint namespace, default thinking behaviour and billing. (3) Accidental or deliberate resemblance to real people. AI-influencer faces are often derived from real people, and lookalike disputes have happened. No sourced, standard reverse-image or face-search protocol was found.

### Cited Findings
- **Chaining drift:** reusing an already-drifting output as the next reference "can carry that drift forward". Go back to the approved identity pack. — [aiphoto.ai](https://aiphoto.ai/blog/how-to-create-a-consistent-ai-influencer). fal advises editing each frame separately from the casting reference "so errors don't carry forward". — [fal how-to](https://fal.ai/learn/tools/how-to-use-nano-banana-2-1)
- **Why drift happens:** a diffusion model produces a new interpretation on every request, so the subject can change whenever the surrounding prompt changes. Unseen angles are guessed. — [Runware NB2 guide](https://runware.ai/docs/models/google-nano-banana-2/guides/character-consistency)
- **Model churn (concrete, Oct 2026):** Google's Oct 6, 2026 release notes list `gemini-3.1-flash-image` (NB 2's base) as deprecated. Moving from NB 2 to NB 2.1 on fal means:
  - a namespace change (`fal-ai/nano-banana-2/edit` → `google/nano-banana-2.1/edit`);
  - `thinking_level` defaults to medium (NB 2 ran with thinking off);
  - 0.5K output dropped;
  - per-token rather than per-image billing.

  fal says to set `thinking_level` explicitly. — [fal: NB 2.1 vs NB 2 (Oct 14, 2026)](https://fal.ai/learn/devs/nano-banana-2-1-vs-nano-banana-2)
- **Version output differences:** in fal's six informal tests, NB 2 and 2.1 produced different results (e.g. colour handling, layout). Outputs are not interchangeable across versions. — [fal: NB 2.1 vs NB 2](https://fal.ai/learn/devs/nano-banana-2-1-vs-nano-banana-2)
- **Version naming confusion:** third-party sites disagree on NB 2.1's base model and limits. Topview claims "Gemini 3.6 Flash" and 4 character refs. Rely on fal/Google docs. [snippet] — [Topview](https://www.topview.ai/nano-banana-2-1)
- **Real-person resemblance:**
  - Faces of some AI influencers "come from real people", and real creators have found their bodies or videos re-used under AI faces. [snippet] — [Futurism](https://futurism.com/ai-generated-influencers)
  - A model publicly accused a fashion brand of using an AI lookalike of her in an ad. [snippet] — [AOL](https://www.aol.com/articles/model-calls-fashion-brand-plagiarizing-222257234.html)
  - Some creators say they design AI faces specifically to avoid identity-theft or copyright claims. [snippet] — [Futurism interview](https://futurism.com/ai-influencer-creator-interview)
  - Right-of-publicity suits are possible but expensive and uncertain. [snippet] — [The Week](https://theweek.com/tech/ai-influencer-economy)
- **Diffusion "identity basins":** a 2026 arXiv paper studies how text-to-image models gravitate toward particular identities. This is relevant to the risk that generic prompts converge on celebrity-like faces. [snippet; title-level] — [arXiv 2602.18533](https://arxiv.org/pdf/2602.18533)

### Inferences
- **Pin and snapshot:**
  - Record the exact endpoint, `thinking_level`, resolution, seed and `system_prompt` for every approved image (fal and aiphoto both recommend logging).
  - When a model update ships, run a regression suite of about 20 fixed briefs × the frozen pack through old and new versions. Compare face-similarity distributions and human-review the freckle map, eyes and age before switching.
  - Keep an open-weights LoRA as a fallback identity (section 3).
- **Resemblance protocol (practice, not sourced as standard):**
  - Before launch and periodically, run the hero portrait and pack through reverse-image search (Google Lens, Bing Visual Search, TinEye).
  - Optionally use a face-search engine (e.g. PimEyes), weighing its privacy and ToS issues.
  - Use a celebrity-recognition API (e.g. AWS Rekognition RecognizeCelebrities) to flag strong matches to public figures. Document the results.
  - If a close match to a real person appears, adjust distinctive features (freckle pattern, nose, brow) and re-freeze the pack.
- The studio reference portrait is itself a single point of failure. If it was generated, check it for celebrity resemblance first. If it is based on a real person (e.g. the creator), get documented consent and define how far the alter ego deviates.

### Gaps
- No source documented how virtual-influencer studios run reverse-image or face-search checks. The PimEyes/Rekognition protocol above is a suggestion, not sourced practice.
- No published account of a studio handling a model-version break for a persona (e.g. re-baselining a reference pack after an upgrade) was found.
- No data on long-horizon drift rates (e.g. similarity decay over 100+ posts) for NB 2.1 or any reference model.
