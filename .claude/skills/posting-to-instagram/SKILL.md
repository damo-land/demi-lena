---
name: posting-to-instagram
description: Publish an APPROVED draft from posts/drafts/ to @demilena.io through the Claude in Chrome extension, with the AI label, caption, alt text and hashtags. Only in an interactive session, and only after the creator explicitly approves that exact draft in chat. Use when the user says "post it", "publish the draft" or "review drafts".
disable-model-invocation: true
---

# Posting to Instagram (interactive only, explicit approval)

## Hard rules
- **Use Claude in Chrome only.** No API, no scripts.
- **The approval must come from the creator in this chat** and must name the draft, for example "yes, post 2026-12-04-day-one".
  - An email reply, an old approval, or an approval of a different draft doesn't count.
  - If the reply is ambiguous, ask again.
- **Never run this from a background job.**
- **Before clicking Share,** state exactly what will be published (asset count, caption, AI label on) and get a final "yes".
- **Stop and tell the creator** if Instagram shows a checkpoint, captcha, "unusual activity" warning or login prompt. Never work around it.

## Steps
1. `review drafts`: list the drafts marked `awaiting approval` in `posts/registry.md`. Show each `preview.jpg` and caption.
2. On "approve <draft>": confirm the exact final assets and text. Apply edits the creator asks for (re-run `reviewing-images` if an asset changes).
3. Load the chrome tools (include `file_upload`, `javascript_tool`) in one ToolSearch, check tab context, open a new tab.
4. **Route: Meta Business Suite composer** (since 2026-12-04). The instagram.com web composer is broken for this account: crop → Next gives "Something went wrong" and the console shows "Unable to fetch crossposting metadata". Don't retry it unless the creator asks.
   - Open `https://business.facebook.com/latest/composer/`. Log in only via **Continue with Instagram** as @demilena.io. **Never** connect a Facebook profile or Page.
   - Check "Post to" says **demilena.io** and Boost is **off**.
5. **Upload.** The composer creates its file input only on click, and clicking normally opens the native picker. So first patch it with `javascript_tool`:
   `HTMLInputElement.prototype.click` → for `type=file`, append the input to `document.body` with `aria-label="demi-file-input"`, don't open the picker.
   Then click **Add photo/video**, `find` "demi-file-input", and run `file_upload` on it.
   - Files must sit in the session scratchpad (repo paths are refused); copy them there first.
   - **Upload the original C2PA-signed PNGs** (not re-encoded JPEGs). The C2PA data is the machine-readable AI signal; resizing or re-saving strips it.
   - **Don't crop in the composer** (it may re-encode). Instagram auto-crops 3:4 to 4:5 from the centre at publish.
   - Check the order in the preview. To reorder, focus the item and press Alt+↑ (dragging doesn't work).
6. **Caption:** type it from `post.json` exactly, using Shift+Enter for line breaks, then the hashtags on their own line.
7. **Alt text:** pencil icon → Alt text, for each photo. Start with `ai-generated image: `.
   - **AI label:** Business Suite and the web post edit have **no per-post AI-label toggle** (verified 2026-12-04). Disclosure = the account's "AI-generated profile" label (shown on every post header), C2PA in the files, and the alt text. If a toggle ever appears, turn it on.
8. **Final confirmation in chat**, then click **Publish**. It may spin and say "trouble completing your request": **check the profile before retrying**, as the 2026-12-04 post went live despite that message. Take a screenshot of the published post.
9. **Bookkeeping:**
   - Move the draft to `posts/published/YYYY-MM-DD-<slug>/` and add the post URL to `post.json`.
   - Update `posts/registry.md` to `published` with the URL and time.
   - Set `posted: true` in the source journal entries.
   - Reinforce those memories once the memory store exists.
10. Close the tab. Report back with the URL.

## After posting
- Leave the post alone: no self-likes, no instant comments.
- Replying to comments follows `behaving-like-a-human` §5, with every reply approved individually.
