#!/usr/bin/env python3
"""Spend totals from logs/spend.jsonl (written by gen_image.py / gen_video.py). Stdlib only.

    python3 tools/spend.py                    # today / this month / all time / by tool
    python3 tools/spend.py --month-cap 30     # exit 1 if this month's total >= $30
    python3 tools/spend.py --json

A call counts once the fal queue accepted it (it has a request_id), whether or not it then
succeeded: accepted jobs may be billed. Dry runs are never logged. All amounts are estimates
from list prices (the fal usage API is not available to this key). A missing log = $0.
Exit codes: 0 ok, 1 month total at or over --month-cap.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

LOG = Path(__file__).resolve().parents[1] / "logs" / "spend.jsonl"


def load(path: Path) -> tuple[list[dict], int]:
    recs, bad = [], 0
    if not path.exists():
        return recs, bad
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        if r.get("request_id"):
            recs.append(r)
    return recs, bad


def day_of(r: dict) -> str:
    try:
        return datetime.strptime(r["ts"][:19], "%Y-%m-%dT%H:%M:%S").strftime("%Y-%m-%d")
    except (KeyError, ValueError):
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description="spend totals from logs/spend.jsonl")
    ap.add_argument("--month-cap", type=float, help="exit 1 if this month's total >= cap (USD)")
    ap.add_argument("--log", default=str(LOG))
    ap.add_argument("--json", action="store_true")
    ns = ap.parse_args()

    recs, bad = load(Path(ns.log))
    today = datetime.now().strftime("%Y-%m-%d")
    month = today[:7]
    tot = {"today": 0.0, "month": 0.0, "all_time": 0.0}
    by_tool = defaultdict(lambda: {"month": 0.0, "all_time": 0.0, "calls": 0})
    for r in recs:
        c = float(r.get("cost_est") or 0)
        d = day_of(r)
        t = by_tool[r.get("tool", "unknown")]
        tot["all_time"] += c
        t["all_time"] += c
        t["calls"] += 1
        if d[:7] == month:
            tot["month"] += c
            t["month"] += c
        if d == today:
            tot["today"] += c
    over = ns.month_cap is not None and tot["month"] >= ns.month_cap - 1e-9
    out = {"log": ns.log, "calls": len(recs), "unparsed_lines": bad, "today": today,
           **{k: round(v, 3) for k, v in tot.items()},
           "by_tool": {k: {kk: round(vv, 3) if isinstance(vv, float) else vv
                           for kk, vv in v.items()} for k, v in sorted(by_tool.items())},
           "month_cap": ns.month_cap, "month_cap_reached": over}
    if ns.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"spend (estimated, USD) from {ns.log}: {len(recs)} accepted calls")
        print(f"  today ({today}):   ${tot['today']:.3f}")
        print(f"  this month ({month}): ${tot['month']:.3f}")
        print(f"  all time:          ${tot['all_time']:.3f}")
        for k, v in sorted(by_tool.items()):
            print(f"  {k:<12} month ${v['month']:.3f}  all time ${v['all_time']:.3f}  "
                  f"({v['calls']} calls)")
        if bad:
            print(f"  warning: {bad} unparsable lines skipped")
        if ns.month_cap is not None:
            print(f"  month cap ${ns.month_cap:.2f}: "
                  f"{'REACHED - do not generate' if over else 'ok'}")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
