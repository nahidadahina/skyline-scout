#!/usr/bin/env python3
"""Cross-slice Operator engagement profile (aggregates only, committable).

Reads the git-ignored derived CSVs in data/grid_local/ for every GRID
slice and writes docs/operator-profile.md + docs/grid-operator-aggregate.json.
Operator rows are damage/kill *engagements* with the Operator (the closest
observable proxy in the GRID feed), not claimed setups or purchases, so a
thin sample means "few observed engagements", never "this team does not
buy the Operator". No raw GRID data is copied into either output.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import operator_profile, parse_csv  # noqa: E402

# Keep in sync with tools/validate.py SLICES.
SLICES = [
    ("Sentinels", "Lotus", "data/grid_local/sentinels_lotus.csv"),
    ("Cloud9", "Lotus", "data/grid_local/cloud9_lotus.csv"),
    ("G2 Esports", "Lotus", "data/grid_local/g2_lotus.csv"),
]
BUCKETS = ["0-20s", "20-40s", "40-70s", "70s+"]


def summarise(events) -> dict:
    ops = [e for e in events if e.event_type == "operator"]
    profile = operator_profile(events)
    profile["sides"] = dict(Counter(e.side for e in ops))
    profile["sectors"] = dict(Counter(e.zone for e in ops).most_common())
    profile["players"] = dict(Counter(e.player for e in ops).most_common())
    return profile


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    per_team, merged_events = {}, []
    for team, _map, rel in SLICES:
        path = root / rel
        if not path.exists():
            print(f"skip {team}: {rel} not present (derived extract)")
            continue
        events = parse_csv(path.read_text(encoding="utf-8"))
        per_team[team] = summarise(events)
        merged_events.extend(events)
    merged = summarise(merged_events)
    by_player = {}
    for e in merged_events:
        if e.event_type == "operator" and e.player:
            by_player.setdefault((e.team, e.player), []).append(e)
    players = {f"{team} / {player}": summarise(group)
               for (team, player), group in sorted(
                   by_player.items(), key=lambda kv: -len(kv[1]))}

    report = {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "note": "Operator rows are Operator damage/kill engagements, "
                "not claimed setups or purchases. Zones are a neutral "
                "3x3 sector grid, not calibrated callouts.",
        "merged_all_slices": merged,
        "per_team": per_team,
        "per_player": players,
    }
    (root / "docs/grid-operator-aggregate.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")

    total = merged["sample"]
    lines = [
        "# Operator engagements across the GRID slices",
        "",
        "Operator rows are Operator damage/kill *engagements* — the "
        "closest observable proxy in the GRID feed — not claimed setups "
        "or purchases. A thin sample means few observed engagements, "
        "never that a team does not buy the Operator. Zones are a "
        "neutral 3x3 sector grid, not calibrated callouts. Aggregates "
        "only; regenerate with `python3 tools/operator_profile.py`.",
        "",
        f"**Merged: {total} engagements** across "
        f"{len(per_team)} Lotus slices. Timing buckets: " + ", ".join(
            f"{b} {merged['timing_buckets'][b]}" for b in BUCKETS) +
        f" (early 0-20s share {merged['early_share']:.0%}). Sides: " +
        ", ".join(f"{k} {v}" for k, v in sorted(merged["sides"].items())) +
        ". Top sectors: " + ", ".join(
            f"{z} {c} ({c / total:.0%})"
            for z, c in list(merged["sectors"].items())[:4]) + ".",
        "",
        "The merged line is dominated by the slice with the most "
        "observed engagements (" +
        ", ".join(f"{t} {p['sample']}/{total} "
                  f"({p['sample'] / total:.0%})"
                  for t, p in per_team.items()) +
        "), so read it as a pooled sample description, not a "
        "league-wide Operator profile. Engagements are also heavily "
        "defense-skewed in this pooled sample, which reflects where "
        "Operator damage/kills were observed, not where Operators "
        "were bought.",
        "",
        "## Per team",
        "",
        "| Team | Engagements | 0-20s | 20-40s | 40-70s | 70s+ | "
        "Early share | Top sector | Round win rate |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for team, p in per_team.items():
        top = p["top_zones"][0] if p["top_zones"] else {"zone": "-", "share": 0}
        lines.append(
            f"| {team} | {p['sample']} | " +
            " | ".join(str(p["timing_buckets"][b]) for b in BUCKETS) +
            f" | {p['early_share']:.0%} | {top['zone']} "
            f"({top['share']:.0%}) | {p['round_win_rate']:.0%} |")
    lines += ["", "## Per player", "",
              "| Player | Engagements | 0-20s | 20-40s | 40-70s | 70s+ | "
              "Early share | Top sector | Round win rate | Sample note |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for name, p in players.items():
        top = p["top_zones"][0] if p["top_zones"] else {"zone": "-", "share": 0}
        note = ("thin sample — describe, don't profile"
                if p["sample"] < 10 else "usable sample")
        lines.append(
            f"| {name} | {p['sample']} | " +
            " | ".join(str(p["timing_buckets"][b]) for b in BUCKETS) +
            f" | {p['early_share']:.0%} | {top['zone']} "
            f"({top['share']:.0%}) | {p['round_win_rate']:.0%} | {note} |")
    lines += ["",
              "Player names are as they appear in the feed; anonymised "
              "entries (e.g. \"Player 1\") are kept verbatim and never "
              "resolved to a guessed identity. Round win rate is the "
              "share of engagement rounds the player's team went on to "
              "win — correlation in a small sample, not a causal claim "
              "about the Operator.", ""]
    (root / "docs/operator-profile.md").write_text(
        "\n".join(lines), encoding="utf-8")
    print(f"merged {total} Operator engagements from "
          f"{len(per_team)} slices; wrote docs/operator-profile.md and "
          "docs/grid-operator-aggregate.json")


if __name__ == "__main__":
    main()
