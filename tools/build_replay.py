#!/usr/bin/env python3
"""Build docs/replay-prototype.json from committed GRID aggregates.

The round-replay scrubbing prototype is aggregate-derived, not a real
round: each event is one top tendency placed at its mean cast time
(``avg_time_s``) in its modal sector. No raw GRID data is read here —
only the published aggregate JSON — so the output is safe to commit
under the same aggregates-only licence boundary as the other docs.

Usage: python3 tools/build_replay.py [--check]
  --check  exit nonzero if the committed JSON differs from a rebuild.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from analysis import replay_timeline  # noqa: E402

AGGREGATE = ROOT / "docs" / "grid-sentinels-lotus-aggregate.json"
OUT = ROOT / "docs" / "replay-prototype.json"
DURATION_S = 100.0  # scrub window; latest mean cast time is 63.5s


def build() -> dict:
    agg = json.loads(AGGREGATE.read_text(encoding="utf-8"))
    timeline = replay_timeline(agg["defense"]["tendencies"],
                               duration_s=DURATION_S)
    return {
        "team": agg["team"],
        "map": agg["map"],
        "side": "defense",
        "duration_s": timeline["duration_s"],
        "source_kind": timeline["source_kind"],
        "is_real_round": timeline["is_real_round"],
        "source_file": "docs/grid-sentinels-lotus-aggregate.json",
        "note": (
            "Aggregate-derived prototype, NOT a real round and NOT "
            "frame-by-frame replay. Each event is a top-5 defensive "
            "tendency placed at its mean cast time (avg_time_s) in its "
            "modal 3x3 sector, from GRID aggregates only. Scrubbing "
            "reveals habits in mean-time order; it does not reconstruct "
            "any single round's sequence, positions, or movement. "
            "Cast positions only — GRID provides no landing locations."
        ),
        "events": timeline["events"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="fail if committed JSON is stale")
    args = parser.parse_args()
    payload = build()
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print(f"STALE: {OUT.relative_to(ROOT)} differs from rebuild; "
                  "run python3 tools/build_replay.py")
            return 1
        print(f"OK {OUT.relative_to(ROOT)} matches aggregate rebuild "
              f"({len(payload['events'])} events)")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(payload['events'])} events, "
          f"is_real_round={payload['is_real_round']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
