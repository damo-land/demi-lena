"""Demi's recurring belongings (assets/belongings/belongings.json) for the gen_image `props` field.

Each prop id adds its pipeline reference image(s) after the room plates, plus its fixed canon
description, so recurring objects (laptop, pad controller, phone case ...) look the same in every
image. New gear only enters through a dated story event (README "Acquisitions log").
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

from demi_gen import common

BELONGINGS = common.ROOT / "assets" / "belongings" / "belongings.json"


@lru_cache(maxsize=1)
def load_belongings() -> dict:
    return json.loads(BELONGINGS.read_text())


def known_ids() -> list[str]:
    return [it["id"] for it in load_belongings()["items"]]


def resolve(ids, error_cls=ValueError) -> list[dict]:
    """Prop ids -> [{id, label, description, do_not, refs: [Path, ...]}] (pipeline refs only)."""
    if isinstance(ids, str):
        ids = [ids]
    if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
        raise error_cls("props must be a list of belonging ids (strings)")
    by_id = {it["id"]: it for it in load_belongings()["items"]}
    out, seen = [], set()
    for i in ids:
        if i not in by_id:
            raise error_cls(f"unknown prop {i!r}; known: {', '.join(known_ids())} "
                            "(see assets/belongings/README.md)")
        if i in seen:
            continue
        seen.add(i)
        it = by_id[i]
        refs = [common.ROOT / r["file"] for r in it.get("refs", []) if r.get("pipeline")]
        for p in refs:
            if not p.exists():
                raise error_cls(f"prop {i!r}: reference image missing: {common.rel(p)}")
        out.append({"id": i, "label": it["label"], "description": it["description"],
                    "do_not": it.get("do_not", []), "refs": refs})
    return out


def fit_refs(props: list[dict], base_count: int, limit: int) -> list[tuple[str, Path]]:
    """Flatten prop refs in order and trim from the end so base_count + refs <= limit.
    Trimmed props keep their text description; a warning goes to stderr."""
    flat = [(p["id"], r) for p in props for r in p["refs"]]
    room = max(0, limit - base_count)
    if len(flat) > room:
        dropped = flat[room:]
        print(f"WARNING: {base_count} face/plate refs + {len(flat)} prop refs exceeds the "
              f"endpoint limit of {limit} reference images; dropping prop image(s) "
              f"{', '.join(f'{i}:{p.name}' for i, p in dropped)} (their text descriptions stay "
              "in the prompt)", file=sys.stderr)
        flat = flat[:room]
    return flat


def props_block(props: list[dict], prop_refs: list[tuple[str, Path]], first_image: int) -> str:
    """Prompt block: one line per prop, with its image number(s) when a reference was sent."""
    nums: dict[str, list[int]] = {}
    for k, (pid, _) in enumerate(prop_refs):
        nums.setdefault(pid, []).append(first_image + k)
    lines = []
    for p in props:
        ids = nums.get(p["id"])
        if ids:
            which = f"Image{'s' if len(ids) > 1 else ''} {', '.join(map(str, ids))}"
            head = f"- {which}: {p['label']}: reproduce this exact design."
        else:
            head = f"- {p['label']} (no reference image; follow the description exactly)."
        dont = f" Never: {'; '.join(p['do_not'])}." if p["do_not"] else ""
        lines.append(f"{head} Canon: {p['description']}{dont}")
    return (
        "HER OWN BELONGINGS (recurring props): these are her actual things. Reproduce each one "
        "exactly as its reference image and description show (same shape, proportions, colours, "
        "materials, number of pads, knobs and buttons), at true size relative to her body. For "
        "these objects the prop references override the room plates if they differ. The prop "
        "references are product photos on a plain grey background or crops from earlier photos: "
        "take only the object from them, not their background, light, camera angle or any "
        "person in them. No logos and no legible text on any of them.\n" + "\n".join(lines))
