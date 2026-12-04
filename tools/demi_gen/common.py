"""Key loading, spend cap and spend log, fal upload cache. No third-party imports at module level."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools"
LOGS = ROOT / "logs"  # gitignored
SPEND_LOG = LOGS / "spend.jsonl"
UPLOAD_CACHE = LOGS / "upload_cache.json"
UPLOAD_MAX_AGE_S = 6 * 24 * 3600  # re-upload after 6 days in case fal storage expires

# Max reference images per request (fal input schema `image_urls.maxItems`, checked 2026-12-03).
# gen_image trims prop refs from the end (with a warning) to stay within this.
MAX_REFS = {"openai/gpt-image-2.5/sunburst/edit": 16}
DEFAULT_MAX_REFS = 16

# in_flat_test.upload_plate writes its downscaled JPEGs here (read at import time).
os.environ.setdefault("IN_FLAT_CACHE", str(LOGS / "upload_tmp"))

if str(TOOLS) not in sys.path:  # so `import bakeoff` / `import in_flat_test` work
    sys.path.insert(0, str(TOOLS))


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def rel(p: Path | str) -> str:
    p = Path(p).resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def ensure_fal_key() -> None:
    """Make FAL_KEY available to fal_client. Reads FAL_KEY / FAL_API_KEY from the environment,
    falling back to the repo .env. The value is never printed, logged or written anywhere."""
    if os.environ.get("FAL_KEY"):
        return
    if os.environ.get("FAL_API_KEY"):
        os.environ["FAL_KEY"] = os.environ["FAL_API_KEY"]
        return
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line.startswith("export "):
                line = line[7:].strip()
            if "=" not in line or line.startswith("#"):
                continue
            k, v = line.split("=", 1)
            if k.strip() in ("FAL_KEY", "FAL_API_KEY"):
                v = v.strip().strip('"').strip("'")
                if v:
                    os.environ["FAL_KEY"] = v
                    return
    sys.exit("FAL_KEY / FAL_API_KEY not found in the environment or .env")


def check_cap(est: float, cap: float, what: str) -> None:
    print(f"[cost] {what}: est ${est:.3f}; per-call cap ${cap:.2f}", file=sys.stderr)
    if est > cap + 1e-9:
        sys.exit(f"REFUSED: {what} est ${est:.3f} exceeds --max-spend ${cap:.2f}")


def log_spend(rec: dict) -> None:
    """Append one call to logs/spend.jsonl. Called as soon as the fal queue accepts a request
    (an accepted job may be billed even if we crash afterwards)."""
    LOGS.mkdir(parents=True, exist_ok=True)
    base = {"ts": now_iso()}
    base.update(rec)
    with SPEND_LOG.open("a") as f:
        f.write(json.dumps(base) + "\n")


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:24]


def upload_cached(fal_client, path: Path, max_side: int | None = None) -> str:
    """Upload a local file to fal storage once (keyed by content hash + downscale), reuse the URL.
    max_side: downscale to this long side as JPEG first (fewer input tokens, like plates)."""
    path = Path(path)
    key = f"{_sha(path)}:{max_side or 0}"
    cache = json.loads(UPLOAD_CACHE.read_text()) if UPLOAD_CACHE.exists() else {}
    hit = cache.get(key)
    if hit and time.time() - hit.get("t", 0) < UPLOAD_MAX_AGE_S:
        return hit["url"]
    src = path
    if max_side:
        from PIL import Image

        im = Image.open(path).convert("RGB")
        im.thumbnail((max_side, max_side))
        tmp = LOGS / "upload_tmp" / f"{path.stem}_{max_side}.jpg"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        im.save(tmp, quality=92)
        src = tmp
    url = fal_client.upload_file(str(src))
    cache[key] = {"url": url, "file": rel(path), "t": time.time()}
    LOGS.mkdir(parents=True, exist_ok=True)
    UPLOAD_CACHE.write_text(json.dumps(cache, indent=1))
    return url


def sidecar_path(out: Path) -> Path:
    return Path(out).with_suffix(".json")
