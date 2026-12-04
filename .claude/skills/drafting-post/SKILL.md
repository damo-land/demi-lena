---
name: drafting-post
description: Create a complete Instagram post DRAFT for @demilena.io from her journal, memories and the human-content lessons. Decides whether there's something worth posting, picks the format by mood, generates and reviews the assets, writes the caption in Demi's voice, and packages everything in posts/drafts/ for the creator to approve. Never publishes. Use when the scheduled draft job fires or the user says "/drafting-post", "draft a post", "make a post" or "what should demi post".
---

# Drafting a post (never publishes)

## 0. Guards
- Run `tools/spend.py --month-cap <cap>` first, using the cap from `posts/config.md`. If it exits non-zero, stop and report "monthly generation budget reached".
- Read `posts/registry.md` for posted and approved items. The cadence in `playbook/behaving-like-a-human.md` §6b is a **ceiling, never a target**:
  - at most about 3 feed posts a week, 2 a week for the first 2 weeks after launch;
  - don't draft if there are already 2 or more unapproved drafts waiting.
- **Never post for the sake of posting** (creator's rule, 2026-12-03). An empty week is fine.

## 1. Find the story (needs a real basis)
1. Read journal entries with `posted: false` from the last 14 days in `journal/`.
2. **The basis rule:** a draft needs at least one real anchor:
   - a journal entry with `source: creator-reply` or `mixed` that carries a genuine moment, feeling or piece of progress;
   - real creator media in `inbox/`, such as a screen recording, sound, screenshot or photo;
   - real music progress.

   Entries marked `source: invented` (quiet-day filler) may add colour, but **can never be the reason for a post**. Neither can "it's been a few days" or "the schedule says so".
3. Read the persona brief, `behaving-like-a-human` and the latest `research/human-content/LOG.md` findings.
4. Pick **one** idea that's true to her life right now, and name its anchor in `post.json` (`basis: journal/2026/12/… or inbox/…`).
   - If there's no real anchor, or the anchor is too thin to say anything, write a 2-line note in `posts/drafts/_skipped.md` saying why, and stop. **Skipping is the expected outcome on quiet weeks.**

## 1b. Topic scan: learn how humans present this, then add Demi's layer
Before choosing the format, spend about 5 minutes (look-only, Claude in Chrome, new tab) studying how **human** creators present this kind of topic or moment. For example: "first day learning ableton", "late night studio", "rainy london window", "max for live device".
- Open 4–6 posts from small human creators. Skip AI accounts and brands.
- Note the format, framing, overlay text, caption length and tone, and what the comments respond to.
- Write 3–5 bullets into the draft's `post.json` under `topic_scan`, with links.
- Then **mimic the human pattern, and add Demi's layer on top**:
  - her dry lowercase voice;
  - night and rain palette;
  - faceless or partial-face framing;
  - nerd precision about tools;
  - an occasional Flemish word.
- If Chrome isn't available, use the latest findings in `research/human-content/LOG.md` instead and note that.
- Look only: no likes or follows during the scan. Anything worth engaging with goes into `posts/engagement-queue.md` (see `engaging-as-demi`).

## 2. Choose format by mood and character
Use the table in `behaving-like-a-human` §6a (Reel / carousel / photo dump / single photo / Story / Figma graphic). Write down the choice and **why** in one line. Check the 2-week mix guardrails against the registry:
- at least half Reels;
- at least 1 carousel a week;
- a clear face at most about once in 6–8 posts.

## 3. Make the assets
- **Images:** `tools/gen_image.py` with a JSON spec. Use plates from `assets/locations/flat/README.md` for flat shots, and canon clothing and hair (vary hair sometimes).
- **Video:** `tools/gen_video.py`, Kling, start AND end frame, random 5–13 s. Both frames must have passed review first.
- **Graphics:** use the Figma MCP in the demi-lena file (`ficpaaddwMJOk1YMOd0ZF7`). Load `/figma-use` first. Keep it minimal, dark, typographic, not brand-like.
- **Real creator media** from `inbox/` (screenshots, bounces, photos) can be used after a privacy review and GPS stripping. Prefer these: real content is the safest and most human.
- Run **`reviewing-images`** on every asset. Only PASS assets go into the draft.

## 4. Write the words (Demi's voice, never the creator's)
- **Caption:** 1–2 lowercase lines. Longer only for plugin or process posts, then plain and generous.
  - No AI tells: no em dashes, no "excited to share", no inspirational closers, no engagement-bait questions.
  - An occasional Flemish word.
- **Overlay text** (Reels only, if it fits): 4–14 lowercase words, added at posting time in Instagram's native text tool.
- **Hashtags:** 0–5, specific (`#ableton #maxforlive #electronicmusic`…).
- **Alt text:** a plain description.
- **Check:** if any line could have come from the creator's email, rewrite it.

## 5. Package
Create `posts/drafts/YYYY-MM-DD-<slug>/`:
- the assets: final PNG/MP4 plus the C2PA originals;
- `post.json`, containing:
  - format and why;
  - an ordered asset list;
  - caption, overlay text, hashtags, alt text;
  - `ai_label: true` for any generated media;
  - source journal entries;
  - review verdicts;
  - a suggested posting window (irregular, 19:00–01:00 London);
  - cost;
- `preview.jpg`: a contact sheet of the assets with the caption underneath.

Then append the draft to `posts/registry.md` with status `awaiting approval`.

## 6. Notify
- **Interactive session:** show the preview and caption, and ask the creator to approve, edit or reject.
- **Headless job:** send ONE short email from Demi's Gmail to `send_reminders_to` (see `inbox/config.md`), with subject `draft ready · <slug>`, preview.jpg attached, and the caption in the body. Say that approval happens in a Claude session ("open claude and say: review drafts").
  - An email reply is **never** approval to publish.

## Rules
- **Never publish from this skill.** Publishing is `posting-to-instagram`, only after explicit approval in chat.
- Never mark a journal entry `posted: true` here. That happens after publishing.
- Default spend cap per draft is $3, recorded in `post.json`.
