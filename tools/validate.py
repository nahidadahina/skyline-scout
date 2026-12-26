#!/usr/bin/env python3
"""Holdout validation for the GRID slices (aggregates only, committable).

Reads the git-ignored derived CSVs in data/grid_local/ and writes
docs/grid-validation.json + docs/VALIDATION.md. No raw GRID data is
copied into either output; per-series counts are aggregates.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import analyze, holdout_validation, parse_csv  # noqa: E402

SLICES = [
    ("Sentinels", "Lotus", "data/grid_local/sentinels_lotus.csv"),
    ("Cloud9", "Lotus", "data/grid_local/cloud9_lotus.csv"),
    ("G2 Esports", "Lotus", "data/grid_local/g2_lotus.csv"),
    ("G2 Esports", "Ascent", "data/grid_local/g2_ascent.csv"),
]


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    report: dict = {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "method": "Chronological series holdout: tendencies frozen on "
                  "the first 10 series, measured unchanged on the "
                  "remaining series. Cast positions, not landings. "
                  "Eligible rounds include only rounds with observed events.",
        "slices": [],
    }
    lines = ["# Validation — does the habit survive unseen series?", "",
             "Chronological holdout: tendencies are frozen on the first "
             "10 series and measured, unchanged, on the remaining "
             "series. Positions are cast positions (GRID provides no "
             "landing locations); zones are a neutral 3x3 sector grid. "
             "Eligible rounds include only rounds with observed events.", ""]
    for team, map_name, rel in SLICES:
        path = root / rel
        if not path.exists():
            print(f"skip {team}: {rel} not present (derived extract)")
            continue
        events = parse_csv(path.read_text(encoding="utf-8"))
        entry = {"team": team, "map": map_name, "sides": {}}
        lines += [f"## {team} — {map_name}", ""]
        for side in ("defense", "attack"):
            result = holdout_validation(events, side=side, train_series=10)
            entry["sides"][side] = result
            brief = analyze(events, team=team, map_name=map_name,
                            side=side)["brief_card"]
            entry.setdefault("brief_cards", {})[side] = brief
            lines += [f"### {side} (train {len(result['train_series'])} "
                      f"series → holdout {len(result['holdout_series'])})",
                      "",
                      "| Ability | Zone | Train | Holdout | Series "
                      "majority | Cast rounds / eligible |",
                      "|---|---|---|---|---|---|"]
            for r in result["results"]:
                hold = (f"{r['holdout_hits']}/{r['holdout_sample']} "
                        f"({r['holdout_share']:.0%}, 95% CI "
                        f"{r['holdout_ci_low']:.0%}-{r['holdout_ci_high']:.0%})"
                        if r["holdout_sample"] else "no holdout casts")
                lines.append(
                    f"| {r['ability']} | {r['zone']} | "
                    f"{r['train_hits']}/{r['train_sample']} "
                    f"({r['train_share']:.0%}) | {hold} | "
                    f"{r['series_with_habit_majority']}/"
                    f"{r['series_observed']} | {r['cast_rounds']}/"
                    f"{r['eligible_rounds']} |")
            lines.append("")
        report["slices"].append(entry)
    (root / "docs/grid-validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")
    (root / "docs/VALIDATION.md").write_text(
        "\n".join(lines), encoding="utf-8")
    print("wrote docs/grid-validation.json and docs/VALIDATION.md")


if __name__ == "__main__":
    main()
