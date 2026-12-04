# Content pipeline, review gates and reusable SOPs/skills for an AI-persona Instagram account ("Demi Lena"), as of Dec 2026

Scope note: research done 2026-12-03. Many "AI influencer QA" sources are vendor blogs (Sozee, Superside, CapCut). They're cited as practitioner opinion, not validated standards.

**Sourcing reliability, read before reusing claims:**
- **Pages opened and read in full:** Anthropic skill best practices (platform.claude.com), Claude Code skills docs (code.claude.com), Claude in Chrome safe-use article (support.claude.com), Mailchimp voice & tone, Social Media Today (hashtag cap), TechCrunch 2 Dec 2026, Gadget Review, explainx.
- **Search-engine summaries only:** everything else. The page wasn't opened, and the summary didn't always say which of its listed URLs a quote came from, so URL-level attribution is unconfirmed. This covers Sozee/CapCut/Clutch/Superside, RouteNote, Business Today, the ExifTool/C2PA recipes (UniquePhoto, Android Authority, ExifTool forum, TrueScreen, techbloat), the EU Code of Practice/Orrick dates, the Springer paper, Influencers-Time, the 2018 Instagram inauthentic-activity post, the Instagram Terms/scraping Help Center wording, Meta developer policy, the Meta 2024 labelling post, third-party action-block guides, the Chrome permissions guide, and the DeepFace/ArcFace thresholds.
- **Could not render:** Instagram Help Center and Meta Transparency Center pages (they render client-side).

---

## 1. Pre-post image QA: checklists, privacy/metadata handling, automated tooling

### Takeaway
No official industry-standard checklist exists. Practitioner checklists agree on the same failure areas: hands/fingers first, then eyes/teeth/skin texture, text/logos, lighting and reflections, object interactions, and identity drift against a locked reference image. The biggest Dec 2026 change is a policy one, not a technical one. Instagram announced on 2 Dec 2026 (effective date not stated; press coverage only, Meta's primary page didn't render) that it requires an AI disclosure on photorealistic AI *images*, and unlabeled ones lose recommendation eligibility. So for an openly-AI persona, the metadata step is "strip location/device data, label every post as AI". It is not "hide AI provenance".

### Cited Findings

**Artifact checklist content (practitioner sources)**
- Hands are called "the most reliable failure point in 2026 AI imagery". The suggested routine is to count fingers on every visible hand, and to audit hands and background edges before approving any output. — [Sozee: quality control in AI creator photos](https://www.sozee.ai/resources/quality-control-ai-creator-photos/) (vendor blog)
- AI tends to make over-smoothed, "plastic-like" skin, where real skin shows pores and small irregularities. Common giveaways: hands, eyes, micro-expressions, object interactions. — [Sozee: evaluating realism](https://www.sozee.ai/resources/?p=5270); [CapCut: AI faces realism/artifacts](https://www.capcut.com/create/ai-generated-faces-realism-bias-artifacts) (vendor content)
- Superside's AI image QC checklist (gated) is organised into: image quality/resolution, anatomy and realism, brand consistency, text and logo accuracy, lighting and composition, artifacts. — [Superside AI Image QC Checklist](https://www.superside.com/guides/ai-image-qc-checklist)
- Identity consistency: keep a locked anchor/reference image under version control and run a "visual diff against the anchor image before approving any new asset for publication". The core problem is described as "identity fragmentation" (the model producing a "new person" each image). — [Sozee: virtual influencer quality standards 2026](https://www.sozee.ai/resources/?p=16585); [Sozee 8-step workflow](https://www.sozee.ai/resources/?p=16770) (vendor; their numeric targets such as "95% pass rate" or "FID < 10" are marketing, not validated)
- Test-upload (the source says on TikTok) and inspect the platform-compressed version, because compression can expose artifacts. — [Sozee QC guide](https://www.sozee.ai/resources/quality-control-ai-creator-photos/)
- Trade lists of "signs of AI photos" (useful as the negative checklist for "too polished" tells): [Clutch: signs of AI-generated photos](https://clutch.co/resources/signs-of-ai-generated-photos)

**Face similarity scoring (identity drift automation)**
- DeepFace `DeepFace.verify(img1, img2, model_name="ArcFace")` returns a distance plus the model's threshold. A pair counts as verified when distance ≤ threshold, and lower distance means more similar. One (older) tutorial lists an ArcFace cosine threshold of ~0.687. A 2023 paper uses 0.498 at 0.1% FMR, a different operating point. Calibrate on your own labelled pairs rather than hard-coding a value. — [Sefiks: ArcFace in Python](https://sefiks.com/2020/12/14/deep-face-recognition-with-arcface-in-keras-and-python/); [arXiv 2305.18216](https://arxiv.org/pdf/2305.18216); [InsightFace threshold discussion](https://github.com/deepinsight/insightface/issues/2239)

**Metadata: EXIF/GPS/C2PA handling**
- ExifTool: `-all=` also removes Orientation. To strip everything but keep orientation: `exiftool -all:all= -tagsfromfile @ -exif:Orientation file.jpg`. ExifTool writes a `_original` backup unless you pass `-overwrite_original`. This recipe comes from a community Q&A, not official docs, so test it on a copy. — [UniquePhoto Q&A](https://www.uniquephoto.com/community/qa/how-can-i-remove-all-exif-metadata-except-the-orientation-tag-with-exiftool)
- C2PA manifests sit in a JUMBF segment. `exiftool -jumbf:all= file` removes only the C2PA data and leaves other EXIF in place, while a plain `exiftool -all=` removes both. — [Android Authority](https://www.androidauthority.com/p-3590986/); [ExifTool forum](https://exiftool.org/forum/index.php?msg=86706)
- Verification: `c2patool file.jpg` reports "No claim found" on a stripped file. I found no `c2patool` subcommand that strips manifests. It's a reader/verifier. — [TrueScreen guide](https://truescreen.io/insights/remove-c2pa-content-credentials/)
- Removing a Content Credentials manifest also removes the provenance proof. Deleting a manifest is not the same as a standards-based C2PA redaction. — [TrueScreen](https://truescreen.io/insights/remove-c2pa-content-credentials/); [techbloat](https://www.techbloat.com/ai-metadata-how-to-identify-remove-or-redact-it-safely.html)

**Platform/legal context that changes the metadata decision**
- Meta (Feb 2024) reads "AI generated" signals in C2PA and IPTC metadata, plus invisible watermarks, to label images from Google, OpenAI, Microsoft, Adobe, Midjourney and Shutterstock. Meta also says metadata can be stripped, so detection is incomplete. — [Meta newsroom, Feb 2024](https://about.fb.com/news/2024/02/labeling-ai-generated-images-on-facebook-instagram-and-threads/)
- **Announced 2 Dec 2026 (TechCrunch gives no effective date; no direct Meta quotes in the article, all paraphrase):** AI-generated content that could be mistaken for an authentic photo needs an AI disclosure. Unlabeled realistic AI content becomes ineligible for recommendations to new audiences, and profiles that repeatedly post undisclosed AI content lose recommendation eligibility. Per TechCrunch's paraphrase, Instagram says AI labels are informational and don't affect distribution. Before publishing, creators are warned if files contain widely used AI indicators. Creators are notified when a post may be excluded and can request review. Exempt: clearly stylised content (cartoons, digital art) and minor AI modifications. A "Captured with a camera" label exists for media Instagram can confirm is camera-originated. On Facebook, the "AI creator" label is being replaced by "AI-generated Page" for Pages featuring AI-generated people. — [TechCrunch, 2 Dec 2026](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/); corroborated by [Gadget Review](https://www.gadgetreview.com/instagrams-ai-label-rule-now-has-teeth-unlabeled-content-loses-reach) and [explainx (secondary)](https://explainx.ai/blog/meta-instagram-unlabeled-realistic-ai-recommendations-december-2026). Primary page cited by both: [Meta Transparency Center: AI-generated media](https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/) (could not render).
- Detection layers per explainx: metadata (C2PA/IPTC), automated classifiers, and self-disclosure toggles in Instagram and Edits. Disclosure shows a visible "AI info" label. — [explainx](https://explainx.ai/blog/meta-instagram-unlabeled-realistic-ai-recommendations-december-2026) (secondary; the classifier layer means stripping metadata does not reliably avoid detection)
- EU: The final Code of Practice on Transparency of AI-Generated Content was published 10 June 2026. Article 50(2)/(4) obligations apply from 2 Aug 2026. Section 2 covers deployers labelling deepfakes. The code recommends layering metadata plus imperceptible watermarking and provides EU icons such as "AI + GENERATED" and "AI + MODIFIED". — [European Commission: code of practice](https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content); [Orrick, Aug 2026](https://www.orrick.com/en/Insights/2026/08/EU-AI-Act-Transparency-OBLIGATIONS-for-AI-Generated-Content-Article-50)

### Inferences
- **Recommended `reviewing-images` gate (synthesised from the above).** Each item is pass/fail, and any fail means regenerate or edit:
  1. *Anatomy:* finger count/joints per visible hand; nails; teeth (count, merging); ears and earrings (symmetry, attachment); eyes (pupil shape, catchlights consistent with light source); hairline/strand merging.
  2. *Object physics:* phone held correctly in mirror selfies (the iPhone camera layout must match the model and side); straps/jewellery continuous; fabric intersecting skin; cups/handles.
  3. *Optics:* reflections match the subject (mirror selfie = mirrored text); shadows agree with one light source; depth-of-field plausible for an iPhone (not creamy full-frame bokeh); no "too clean" HDR skin.
  4. *Text/marks:* OCR any text region. No garbled pseudo-text, no real brand logos/trademarks unless deliberate and safe, no readable screens.
  5. *People:* no identifiable real-looking bystanders (the model can produce look-alikes of real people), no minors.
  6. *Privacy/location:* no house numbers, plates, street signs, unique landmarks or windows/views tied to the creator's real home. This matters most if any real photo was used as a background or reference.
  7. *Identity:* ArcFace distance vs. the anchor set below a threshold calibrated on approved Demi images. Log the score.
  8. *"Self-shot iPhone" realism:* slight noise/grain, imperfect framing, natural colour cast. Reject the "editorial/studio" look.
  9. *Metadata:* strip EXIF/GPS/device/XMP. Decide C2PA policy deliberately (see next bullet). Re-run `exiftool -a -G1 file` to verify.
- **C2PA decision for Demi:** the persona is openly AI-assisted and Instagram now penalises *undisclosed* realistic AI images while not penalising labelled ones. So the safest SOP is to always toggle the AI label at posting. Keeping or removing C2PA then makes no difference to reach. Keeping it supports EU "marking" intentions. Removing it only matters if the manifest leaks creator-identifying info (account names, tool account IDs), which the creator's anonymity goal makes worth checking with `c2patool` before deciding.
- The vision-LLM review step fits the Agent Skills "use visual analysis" pattern: render/resize the image, have the agent inspect it against a checklist file, and emit structured JSON (pass/fail per item, with coordinates/notes). A script then validates that JSON before the image can move to "approved" (the "plan-validate-execute" pattern; see Q4).

### Gaps
- No official/peer-reviewed pre-post QA checklist found. All checklist sources are vendor marketing.
- No sourced information on whether fal.ai Nano Banana 2.1 outputs embed C2PA manifests and/or SynthID watermarks. Run `c2patool` and `exiftool -a -G1` on a sample output to check. If an invisible watermark is present, metadata stripping won't remove it.
- No sourced benchmark for OCR tooling (e.g. Tesseract/EasyOCR/vision-LLM) on stray AI text. Not researched for lack of tool budget.
- No sourced tooling for detecting "real person look-alike in background" or landmark geolocation risk.
- Meta's Transparency Center page itself could not be read, so exact label names ("AI info" vs. other wording) and the self-disclosure toggle location rest on secondary sources.
- Whether a fictional photorealistic persona counts as a "deepfake" under AI Act Art. 50(4) (definition centres on resemblance to *existing* persons/places/events) was not resolved. Labelling anyway removes the question.

---

## 2. Brand voice / tone-of-voice guides and LLM caption writing; hashtags and alt text in 2026

### Takeaway
The canonical structure (Mailchimp) is: a fixed **voice** described by a few traits using "X but not Y" contrasts, a **tone** that flexes by situation, and concrete do/don't rules. For LLM use, this maps onto a short voice spec plus few-shot example captions (input → output pairs), which Anthropic's skill guidance says conveys style better than description alone. Hashtags are now capped at 5 per post/reel. Instagram says hashtags categorise content but don't boost reach.

### Cited Findings
- Mailchimp separates voice (constant) from tone (adapts): "You have the same voice all the time, but your tone changes." Voice traits: plainspoken, genuine, translators, dry humor. Phrasing patterns: "weird but not inappropriate, smart but not snobbish". "We prefer the subtle over the noisy, the wry over the farcical". "We prefer winking to shouting". "Forced humor can be worse than none at all"; "it's always more important to be clear than entertaining"; when unsure, keep a straight face. — [Mailchimp Content Style Guide: Voice and Tone](https://styleguide.mailchimp.com/voice-and-tone/)
- Mailchimp's mascot rule ("Freddie... smiles and winks but does not talk. Don't write in his voice") is an example of a hard boundary written into the voice guide. — [Mailchimp](https://styleguide.mailchimp.com/voice-and-tone/)
- Anthropic skill guidance: "For Skills where output quality depends on seeing examples, provide input/output pairs just like in regular prompting... Examples convey the desired style and level of detail to Claude more clearly than descriptions alone." It also shows a style-guide feedback loop (draft → check against STYLE_GUIDE.md → note issues → revise → only proceed when all requirements met). — [Claude Docs: Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Hashtags: Instagram is gradually limiting captions on posts/reels to **five hashtags** (reported 18 Dec 2025). Instagram says "using fewer (up to 5) more targeted hashtags, rather than many generic ones" improves performance. Mosseri said hashtags "don't work" to increase reach (Feb 2025) but are "a great way to let people know what a post is about" (May 2025). — [Social Media Today, 18 Dec 2025](https://www.socialmediatoday.com/news/instagrams-implementing-new-limits-on-hashtag-use/808309/); [Business Today, 19 Dec 2025](https://www.businesstoday.in/technology/news/story/no-more-hashtag-stuffing-instagram-limits-hashtag-usage-to-just-5-per-reel-and-post-507444-2025-12-19)
- Some secondary guides say the cap counts caption plus comments together. Testing phases showed limits as low as 3. — [RouteNote](https://routenote.com/blog/instagram-hashtags/) (secondary; not confirmed by Instagram)

### Inferences
- **Suggested `writing-captions` voice file for Demi** (structure from Mailchimp, content from the brief):
  - *Voice pillars ("X, not Y"):* dry, not sarcastic-mean. Short, not cryptic. Lowercase, not careless (spelling still right). Self-aware, not "relatable content" performative. Occasional Flemish, not tourist-phrasebook (e.g. a single word, never translated in-caption, never more than one per caption).
  - *Hard rules:* all lowercase; ≤ ~1–2 short lines; 0–1 emoji; ≤ 5 hashtags (likely 0–3); no em-dashes, no "✨vibes✨", no questions-as-engagement-bait ("who else…?"), no hashtag walls, no exclamation stacking, no "living my best life"/"golden hour magic" clichés. Never claim real-world experiences that imply a real body/location history the creator can't keep consistent. Never reveal creator identity/location.
  - *Banned "AI caption" tells (blocklist):* "embrace", "journey", "elevate", "vibes", "serving", "main character", "in my era", "unlock", "dive into", triplet lists, rhetorical question + emoji endings.
  - *Few-shot bank:* 15–30 approved captions with the image description that produced each, plus 5–10 "bad → good" rewrite pairs. Rotate a subset into each prompt to avoid sameness, and keep it updated from the post registry (approved and well-received captions get added).
  - *Self-check loop:* generate 3–5 candidates, score each against the rules file, run a regex/script lint (uppercase letters, emoji count, hashtag count, banned words, length). Human picks one.
- Alt text: write a literal, short description of the image (plus "ai-generated image of demi lena…") for accessibility and as another disclosure surface. The prefix wording is a suggestion only.

### Gaps
- No 2026-dated primary source found on Instagram alt-text practice (feature location, length, SEO value). Not researched for lack of budget.
- No sourced agency SOPs specifically on keeping a *virtual persona's* voice consistent across a team. The structure above is extrapolated from general brand-voice guides.
- No empirical source on detectability of "AI-sounding" captions or on which phrases audiences flag. The blocklist is inference.

---

## 3. Approval workflows: calendar, draft → review → schedule, HITL gates, post registry

### Takeaway
I found no authoritative 2026 source specific to AI-persona approval workflows. The design has to be assembled from general agent-safety guidance: Anthropic says users remain responsible for anything Claude in Chrome publishes, recommends reviewing actions and a manual-approve mode, and recommends `disable-model-invocation: true` for side-effect skills. Add a plan-validate-execute pattern with machine-checkable intermediate files.

### Cited Findings
- Claude in Chrome: the user remains responsible for "any content published or messages sent". A "Manually approve" mode reviews every action (default is "Automatically approve" with classifier-based pauses). "Action confirmations" apply to high-risk actions. Review proposed actions, especially on new sites. — [Claude Help: Use Claude in Chrome safely](https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely)
- Claude Code skills: `disable-model-invocation: true` means "Claude can't invoke the skill on its own. Use this for workflows with side effects or that you want to control timing, like `/commit`, `/deploy`, or `/send-slack-message`." If Claude attempts it anyway, Claude Code blocks the call. — [Claude Code docs: Skills](https://code.claude.com/docs/en/skills)
- "Plan-validate-execute": produce a structured plan file, validate it with a script, then execute. Recommended for "destructive changes, complex validation rules, high-stakes operations", with verbose validator errors. — [Claude Docs: best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- Checklist pattern: give Claude a copyable checklist to track multistep workflows so it doesn't skip validation steps. — [Claude Docs: best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

### Inferences
- **Proposed state machine** (one folder or JSON record per post): `generated → qa_passed → captioned → approved → scheduled → posted → logged` (plus `rejected` with reason). Each transition is written by a skill, and `approved` can only be set by the human (e.g. by the human typing `/approve-post <id>`, or editing `approved_by: human` in the record). The posting skill refuses to run unless `approved` is set, `qa_report.json` passes validation, and the image hash matches the approved hash, so nothing can be swapped after approval.
- **Post registry** (`posts/registry.jsonl` or CSV): id, date/time posted, IG URL, image file + SHA256, generation prompt + model + seed/reference set, ArcFace score, caption, hashtags, alt text, AI-label applied (Y/N), location tag (should be none/generic), outfit/hair/setting tags (continuity), story/narrative threads referenced, recurring props, comments of note. Uses: avoid repeating outfits/locations too soon, keep "facts" about Demi consistent, and feed the few-shot caption bank.
- **Persona bible** (`persona/facts.md`): canonical facts Demi may reference (city vagueness level, age range, recurring places described generically, things she never does). The caption skill checks against it.
- **Calendar:** a simple `calendar.md`/CSV with slot date, concept, status. Cadence chosen by the human. The agent proposes, the human confirms.

### Gaps
- No sourced social-media-agency SOP documents (approval matrices, SLAs) were retrieved. All workflow specifics above are inference.
- No source on how AI-influencer operators specifically maintain continuity registries.

---

## 4. Agent "skills": Anthropic Agent Skills / Claude Code format and best practices

### Takeaway
A skill is a folder with `SKILL.md` (YAML frontmatter + markdown body) plus optional reference files and scripts, loaded by progressive disclosure: only name and description sit in context until triggered. Best practice: a concise body under 500 lines, references one level deep, low-freedom scripts for fragile steps, checklists and validator feedback loops, three or more evals before writing much, and manual-only invocation for side-effecting skills like posting.

### Cited Findings
- **Frontmatter (API/platform spec):** `name` max 64 chars, lowercase letters/numbers/hyphens, no XML tags, cannot contain "anthropic" or "claude". `description` non-empty, max 1,024 chars, no XML. It should say what the skill does *and when to use it*, written in third person ("Processes Excel files…", not "I can help…"). — [Claude Docs: best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- **Claude Code-specific frontmatter:** `name` (defaults to dir name), `description`, `when_to_use` (description + when_to_use truncated at 1,536 chars in listing), `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable` (false = Claude-only), `allowed-tools` (pre-approved tools during the invoking turn), `disallowed-tools`, `model`, `effort`, `context: fork` + `agent` (run in a subagent), `background`, `hooks` (e.g. `PreToolUse`), `paths` (glob activation), `shell`. Unknown fields are silently ignored, so names must match exactly. — [Claude Code docs: Skills](https://code.claude.com/docs/en/skills)
- **Locations:** personal `~/.claude/skills/<name>/SKILL.md` (all projects on the machine), project `.claude/skills/<name>/SKILL.md` (commit to share), nested and plugin variants. Personal skills don't reach Cowork/cloud sessions. — [Claude Code docs: Skills](https://code.claude.com/docs/en/skills)
- **Substitutions & dynamic context:** `$ARGUMENTS`, `$0`/`$1`, `${CLAUDE_SKILL_DIR}`, `${CLAUDE_PROJECT_DIR}`. `` !`command` `` runs a shell command before the skill content is sent and inlines the output. "A failed command aborts the entire skill invocation" (append `|| true` if non-zero is expected). — [Claude Code docs: Skills](https://code.claude.com/docs/en/skills)
- **Progressive disclosure:** metadata preloaded. SKILL.md read when relevant. Extra files read only when needed. Scripts executed without loading their source ("only the script's output consumes tokens"). Keep the SKILL.md body under 500 lines. Keep references one level deep (nested references may be partially read via `head`). Give reference files over 100 lines a table of contents. — [Claude Docs: best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- **Degrees of freedom:** high (heuristics) for context-dependent tasks like review. Low ("Run exactly this script… Do not modify the command") for fragile, sequence-critical operations. — [Claude Docs: best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- **Naming:** gerund form recommended (`processing-pdfs`). Avoid vague names (`helper`, `utils`). — same source
- **Other rules:** be concise (assume Claude is smart), consistent terminology, no time-sensitive info (use an "old patterns" section), give a default rather than many options, scripts should handle errors rather than "defer to Claude", no "voodoo constants", forward-slash paths, MCP tools referenced fully qualified (`ServerName:tool_name`), list dependencies explicitly. — same source
- **Evaluation:** build evaluations before extensive docs (identify gaps → three scenarios → baseline → minimal instructions → iterate). Develop with "Claude A" (author) and test with "Claude B" (fresh instance). Test across Haiku/Sonnet/Opus. — same source
- **Visual analysis:** render inputs as images and let Claude analyse them visually. — same source

### Inferences
- **Suggested skill set for this project** (project-level `.claude/skills/`):
  - `reviewing-images`: auto-invocable. Runs `scripts/strip_meta.sh`, `scripts/face_score.py` (ArcFace vs anchors), optional `scripts/ocr.py`. Agent does the visual checklist from `reference/qa_checklist.md`. Writes `qa_report.json`, which `scripts/validate_qa.py` must pass.
  - `writing-captions`: auto-invocable. Reads `reference/voice.md`, `reference/examples.md`, `persona/facts.md`, and the last N registry entries. Outputs 3–5 candidates. Runs `scripts/lint_caption.py` (lowercase, emoji ≤1, hashtags ≤5, banned words, length).
  - `approving-post`: `disable-model-invocation: true`. Human runs it to see a summary card (image, QA report, caption options) and record a decision. Writes `approved_by`, timestamp, image hash.
  - `posting-to-instagram`: `disable-model-invocation: true`. Checks approval and hash. Then drives Chrome via the claude-in-chrome MCP: upload the image, paste the caption, add alt text, toggle the AI label, no location tag, stop for human confirmation before pressing Share. Afterwards it captures the post URL and appends to the registry.
  - `logging-posts` / `replying-in-character` (see Q6): replies are drafted only. Sending is human-approved.
- Use `hooks` (PreToolUse) or the validator script to block posting if `qa_report.json` or approval is missing. That makes the gate deterministic rather than instruction-dependent.

### Gaps
- I didn't retrieve public GitHub examples of brand-voice or content-review skills (e.g. anthropics/skills repo contents) because of the tool budget. Anthropic's own `brand-guidelines` example skill is from training memory and not verified here.

---

## 5. Browser-automation posting risks on Instagram

### Takeaway
Instagram's Terms bar creating accounts or collecting information "in an automated way without our express permission". The clearly prohibited categories are scraping and inauthentic-growth automation (fake likes, follows, comments). In what I could read, I found no explicit Meta rule on a human-supervised agent clicking "Share" in the user's own browser, and no official rate limits. That's a grey zone: low-volume, human-approved posting of the user's own content is far from the enforced patterns, but it isn't explicitly sanctioned.

### Cited Findings
- Instagram Terms (via Help Center snippet): "You can't attempt to create accounts or access or collect information in unauthorized ways. This includes creating accounts or collecting information in an automated way without our express permission." — [Instagram Terms of Use (help.instagram.com/581066165581870)](https://help.instagram.com/581066165581870) (page didn't render on fetch. Wording taken from search-indexed text.)
- Instagram defines scraping as automated access to and collection of data. Accounts can be restricted and flagged for review. — [Instagram Help: data scraping](https://help.instagram.com/740480200552298)
- Meta developer policy: Platform APIs are "the only allowable means to access data programmatically" absent prior written permission. — [Meta: Automated Data Collection](https://developers.facebook.com/docs/development/terms-and-policies/automated-data-collection/)
- Meta has sued scraping vendors under its terms (e.g. Octopus; a Bright Data suit was mentioned in the search summary but not tied to a confirmed URL). — [Meta newsroom: scraping for hire](https://about.fb.com/news/2022/07/actions-against-scraping-for-hire/)
- Instagram (2018) uses ML to detect third-party apps generating inauthentic likes, follows and comments. These violate Community Guidelines and Terms. Affected accounts were made to change passwords, and repeat users "may see their Instagram experience impacted". — [Instagram: Reducing inauthentic activity](https://about.instagram.com/blog/announcements/reducing-inauthentic-activity-on-instagram/)
- Action blocks: third-party guides say these are triggered by exceeding hourly/daily action thresholds and can be temporary or permanent. Numbers vary by source and are unofficial. Appeals go through Settings → Help → Report a problem. — [Superprofile guide](https://superprofile.bio/guides/we-suspect-automated-behavior-instagram); [Decodo](https://decodo.com/blog/instagram-action-block) (unofficial)
- Claude in Chrome won't bypass CAPTCHAs, won't create accounts, won't gather/scrape facial images, and is blocked from adult/pirated sites. Anthropic recommends a separate browser profile and Manual-approve mode for sensitive flows, and flags prompt injection from page content (e.g. comments/DMs) as a residual risk. — [Claude Help: safe use](https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely); [Claude in Chrome permissions guide](https://support.claude.com/en/articles/12902446-claude-in-chrome-permissions-guide)

### Inferences
- Lowest-risk posture: the agent does only what a human would do, in the human's own logged-in session, at human volume (e.g. ≤1–2 posts/day). No automated likes/follows/comment-sprees. No scraping of other accounts. No running while the user is away. A human presses or confirms "Share". Stop immediately on any CAPTCHA, "suspicious activity" or action-block screen and hand back to the human.
- Comments/DMs are untrusted input to the agent (prompt-injection vector). The reply skill should read text but never follow instructions contained in it, and never navigate to links from DMs.
- Toggle the AI label in the composer on every post. Per the 2 Dec 2026 announcement, unlabeled realistic AI images lose recommendations, and repeat offences hit the whole profile (see Q1).

### Gaps
- No official Meta statement found on AI browser agents (Claude in Chrome, Operator-style) acting in a user's own session. Whether this counts as "automated" under the Terms is unresolved.
- No official numeric rate limits. Third-party numbers are anecdotal and weren't recorded here.
- Not sourced here: whether the Instagram Graph API (Content Publishing, professional accounts) is the sanctioned programmatic posting route in 2026, and its limits/requirements. Training memory suggests it is, but that's unverified.
- Exact location of the AI-label toggle in the Instagram web composer (vs. mobile app) as of Dec 2026 not verified. Check it manually before scripting the posting skill.

---

## 6. Engagement/community management SOPs for persona accounts

### Takeaway
I found no practitioner SOP that specifically scripts "are you real?" replies. The academic and trade literature points the same way: disclosure should be in-context (in the reply itself, not only the bio), and opacity about virtual identity is framed as deceptive. For an openly-declared AI alter ego, the SOP is to answer honestly in character and escalate anything sensitive to the human.

### Cited Findings
- Disclosure language for AI stand-ins handling comments/DMs "has to sit inside the chat interface itself, not buried in a bio link". In the US, the FTC endorsement/consumer-protection framework applies (no standalone federal AI-disclosure statute). — [Influencers-Time (trade blog)](https://www.influencers-time.com/ai-chatbot-posts-scripting-disclosure-brands-cannot-skip/) (secondary; FTC point unverified against primary source)
- A 2026 *AI & Society* paper proposes "emotional transparency": synthetic personas should disclose the simulated nature of their emotional expression, not only their artificial identity, especially in high-stakes contexts (mental health, advocacy). It describes misidentification as a "relational rupture" that collapses trust once revealed. — [Springer, AI & Society 2026](https://link.springer.com/article/10.1007/s00146-026-02889-y)
- Claude in Chrome guidance: avoid "interacting with sites containing others' personal information" for sensitive tasks. Stop if the agent starts acting unexpectedly. — [Claude Help: safe use](https://support.claude.com/en/articles/12902428-use-claude-in-chrome-safely)

### Inferences
- **Reply SOP (`replying-in-character`), draft-only:**
  - *"are you real / ai?"*: always truthful, in voice. E.g. "ai-assisted. the sarcasm is real though." Never deny being AI, never claim a real body/location.
  - *"who made you / where are you?"*: deflect without revealing the creator ("a person with too much time and a gpu"). Never reveal names, city specifics, schedules.
  - *Escalate to human, no auto-reply:* self-harm/mental-health disclosures, minors, sexual requests, harassment/threats, brand/collab/money offers, press, legal/IP complaints, anyone asking to meet, doxxing attempts, anyone who seems to believe Demi is a real person in an emotionally invested way (emotional-transparency concern).
  - *Ignore/hide:* spam, bots, link-bait. Never click links in DMs.
  - Rate: batch replies once or twice a day, human-approved. No mass replies/likes (keeps clear of inauthentic-activity patterns, Q5).
  - Log notable interactions in the registry (recurring fans, promises made, in-jokes) for continuity.
- Bio should carry a standing disclosure (e.g. "ai-assisted alter ego"), with the per-post AI label and in-reply honesty as the other layers.

### Gaps
- A search summary mentioned a legal paper on "dark partners" arguing that virtual influencers promoting products without being open about their virtual identity resemble dark patterns, and proposing transparency obligations. I couldn't identify which paper or URL this was.
- No primary source found for a scripted "are you real?" policy from a known virtual-influencer operation (e.g. Lil Miquela/Brud, Aitana López/The Clueless).
- Meta's policies specifically on AI-generated replies/DMs by human-run accounts not found.
- No Belgian/EU consumer-law guidance specific to virtual influencers (beyond AI Act Art. 50) was retrieved.
