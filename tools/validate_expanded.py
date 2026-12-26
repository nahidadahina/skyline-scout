#!/usr/bin/env python3
"""Holdout validation across all 26 GRID slices (aggregates only).

Reads the git-ignored derived CSVs in data/grid_local/ and writes
docs/grid-validation-expanded.json + docs/VALIDATION-EXPANDED.md.
The original 4-slice docs/grid-validation.json / docs/VALIDATION.md
(from tools/validate.py) are left untouched.

Method:
- Original 4 slices: unchanged original rule — tendencies frozen on
  the first 10 observed series (tools/validate.py behaviour).
- New slices: train = first ceil(2n/3) series in started_at order
  (meta/games.csv), holdout = the remaining series, where n is the
  slice's series count.
- Verdict per tendency (same rule as the demo page): held = holdout
  share >= 50%, collapsed = holdout share < 50%, untested = no
  holdout casts. Collapses are kept in the tables, never filtered.
"""
from __future__ import annotations

import json
import math
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import analyze, holdout_validation, parse_csv  # noqa: E402
from expand_slices import SLICES, csv_name, series_for_slice  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def verdict(result: dict) -> str:
    if not result["holdout_sample"]:
        return "untested"
    return ("held" if result["holdout_hits"] * 2 >= result["holdout_sample"]
            else "collapsed")


def main() -> None:
    data_dir = Path(os.environ.get("STL_DATA_DIR", "../grid-starter"))
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()
    report: dict = {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "method": "Chronological series holdout, tendencies frozen on "
                  "train series and measured unchanged on holdout. "
                  "Original 4 slices: first 10 observed series (original "
                  "rule). New slices: first ceil(2n/3) series by "
                  "started_at train, rest holdout. Verdict: held = "
                  "holdout share >= 50%, collapsed = < 50%, untested = "
                  "no holdout casts. Cast positions, not landings; "
                  "zones are a neutral 3x3 sector grid. Eligible rounds "
                  "include only rounds with observed events.",
        "slices": [],
    }
    lines = ["# Validation (expanded, 26 slices) — does the habit survive "
             "unseen series?", "",
             "Original 4 slices keep the original rule (train = first 10 "
             "observed series). New slices: train = first ceil(2n/3) "
             "series by `started_at`, holdout = the rest. Verdict: "
             "**held** = holdout share ≥ 50%, **collapsed** = holdout "
             "share < 50%, **untested** = no holdout casts. Collapses "
             "stay in the table. Positions are cast positions (GRID "
             "provides no landing locations); zones are a neutral 3x3 "
             "sector grid.", ""]
    totals: Counter = Counter()
    summary_rows = []
    for slice_row in SLICES:
        team, team_id, map_name, original, _ = slice_row
        path = ROOT / "data" / "grid_local" / csv_name(slice_row)
        if not path.exists():
            raise SystemExit(f"missing derived CSV {path}; run "
                             "tools/expand_slices.py first")
        events = parse_csv(path.read_text(encoding="utf-8"))
        series = series_for_slice(data_dir, team, team_id, map_name)
        entry = {"team": team, "map": map_name.title(),
                 "original": original, "series_count": len(series),
                 "sides": {}}
        lines += [f"## {team} — {map_name.title()}"
                  f"{' (original slice)' if original else ''}", ""]
        for side in ("defense", "attack"):
            if original:
                result = holdout_validation(events, side=side,
                                            train_series=10)
                rule = "first-10"
            else:
                k = math.ceil(2 * len(series) / 3)
                result = holdout_validation(
                    events, side=side, train_series_ids=series[:k],
                    holdout_series_ids=series[k:])
                rule = f"ceil(2n/3)={k} of {len(series)}"
            counts: Counter = Counter()
            for r in result["results"]:
                r["verdict"] = verdict(r)
                counts[r["verdict"]] += 1
            totals.update(counts)
            entry["sides"][side] = {**result, "split_rule": rule,
                                    "verdict_counts": dict(counts)}
            entry.setdefault("brief_cards", {})[side] = analyze(
                events, team=team, map_name=map_name.title(),
                side=side)["brief_card"]
            summary_rows.append(
                f"| {team} | {map_name.title()} | {side} | "
                f"{len(result['train_series'])} | "
                f"{len(result['holdout_series'])} | {counts['held']} | "
                f"{counts['collapsed']} | {counts['untested']} |")
            lines += [f"### {side} (train {len(result['train_series'])} "
                      f"series → holdout {len(result['holdout_series'])}, "
                      f"{rule}; held {counts['held']}, collapsed "
                      f"{counts['collapsed']}, untested "
                      f"{counts['untested']})", "",
                      "| Ability | Zone | Train | Holdout | Verdict | "
                      "Series majority | Cast rounds / eligible |",
                      "|---|---|---|---|---|---|---|"]
            for r in result["results"]:
                share = (r["holdout_hits"] / r["holdout_sample"]
                         if r["holdout_sample"] else None)
                share_text = ("<50%" if r["verdict"] == "collapsed"
                              and f"{share:.0%}" == "50%"
                              else f"{share:.0%}" if share is not None else "")
                hold = (f"{r['holdout_hits']}/{r['holdout_sample']} "
                        f"({share_text}, 95% CI "
                        f"{r['holdout_ci_low']:.0%}-"
                        f"{r['holdout_ci_high']:.0%})"
                        if r["holdout_sample"] else "no holdout casts")
                lines.append(
                    f"| {r['ability']} | {r['zone']} | "
                    f"{r['train_hits']}/{r['train_sample']} "
                    f"({r['train_share']:.0%}) | {hold} | {r['verdict']} | "
                    f"{r['series_with_habit_majority']}/"
                    f"{r['series_observed']} | {r['cast_rounds']}/"
                    f"{r['eligible_rounds']} |")
            lines.append("")
        report["slices"].append(entry)
    report["verdict_totals"] = {k: totals[k] for k in
                                ("held", "collapsed", "untested")}
    report["tendencies_tested"] = totals["held"] + totals["collapsed"]
    header = ["## Summary", "",
              f"Across {len(SLICES)} slices × 2 sides, "
              f"{sum(totals.values())} frozen tendencies: "
              f"**{totals['held']} held**, **{totals['collapsed']} "
              f"collapsed**, **{totals['untested']} untested**.", "",
              "| Team | Map | Side | Train series | Holdout series | "
              "Held | Collapsed | Untested |",
              "|---|---|---|---|---|---|---|---|"] + summary_rows + [""]
    # Insert summary after the intro paragraph (first blank-line block).
    insert_at = lines.index("", lines.index("") + 1) + 1
    lines[insert_at:insert_at] = header
    (ROOT / "docs" / "grid-validation-expanded.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")
    (ROOT / "docs" / "VALIDATION-EXPANDED.md").write_text(
        "\n".join(lines), encoding="utf-8")
    print(f"verdict totals: {dict(totals)} over "
          f"{sum(totals.values())} frozen tendencies")
    print("wrote docs/grid-validation-expanded.json and "
          "docs/VALIDATION-EXPANDED.md")


if __name__ == "__main__":
    main()
