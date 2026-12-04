"""Contact sheet of approved plates grouped by room (reads plates/manifest.json)."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

plates = Path(sys.argv[1])
m = json.loads((plates / "manifest.json").read_text())
order = ["living", "bedroom", "studio", "kitchen", "bathroom", "hallway"]
rooms = {r: [] for r in order}
for pid, p in sorted(m["plates"].items()):
    if p["status"] == "approved":
        rooms[p["room"]].append((pid, plates.parent.parent.parent.parent / p["file"]))
H, PAD, LABEL, W = 420, 16, 34, 2600
def font(sz):
    for f in ["/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"]:
        try: return ImageFont.truetype(f, sz)
        except OSError: pass
    return ImageFont.load_default()
fh, fl = font(30), font(18)
rows = []  # (room header or list of thumbs)
for r in order:
    if not rooms[r]: continue
    rows.append(("h", r))
    line, x = [], PAD
    for pid, f in rooms[r]:
        im = Image.open(f).convert("RGB"); im = im.resize((int(im.width * H / im.height), H))
        if x + im.width + PAD > W and line:
            rows.append(("t", line)); line, x = [], PAD
        line.append((pid, im)); x += im.width + PAD
    if line: rows.append(("t", line))
total = sum(50 if k == "h" else H + LABEL + PAD for k, _ in rows) + PAD
sheet = Image.new("RGB", (W, total), (245, 243, 239)); d = ImageDraw.Draw(sheet); y = PAD
for k, v in rows:
    if k == "h":
        d.text((PAD, y + 8), v.upper(), fill=(30, 30, 30), font=fh); y += 50; continue
    x = PAD
    for pid, im in v:
        sheet.paste(im, (x, y)); d.text((x, y + H + 6), pid, fill=(60, 60, 60), font=fl); x += im.width + PAD
    y += H + LABEL + PAD
out = plates / "contact_sheet.jpg"; sheet.save(out, quality=88); print(out, sheet.size)
