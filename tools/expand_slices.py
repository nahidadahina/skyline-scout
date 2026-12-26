#!/usr/bin/env python3
"""Expand Skyline Scout GRID coverage to 26 team x map slices.

Slice selection (from meta/games.csv, title=val, session_valid=True,
every slice >= 8 series): the original 4 slices plus VCT Americas
teams (Leviatan, NRG, MIBR, Sentinels, G2, Cloud9, 100 Thieves,
Evil Geniuses, KRU) and Game Changers teams (Team Liquid Visa,
G2 Gozen, VISA KRU Blaze, Shopify Rebellion Gold, FlyQuest Red,
Karmine Corp GC), across 8 maps.

Licence: same rules as tools/grid_adapter.py. Raw GRID data lives
outside this repo; derived CSVs go to git-ignored data/grid_local/;
only aggregate JSON under docs/ may be committed.

The original 4 slices are NOT regenerated here (their aggregates are
frozen; the demo reads extra per-side blocks from the Sentinels one).
This script generates the 22 new slices only, reusing
grid_adapter.parse_series so numbers match the single-slice adapter
exactly: each unique (series, map) pair is parsed once, then rows are
filtered per team with round_won recomputed from the stored winner
name. Series lists are ordered by started_at from meta/games.csv.

Usage:
    python3 tools/expand_slices.py [--data-dir ../grid-starter]
                                   [--workers 4] [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import analyze  # noqa: E402
from grid_adapter import build_events, events_to_csv, parse_series  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# (team, GRID team_id, map, is_original_slice, csv filename or None)
SLICES = [
    # Original 4 (frozen, not regenerated).
    ("Sentinels", "1079", "lotus", True, "sentinels_lotus.csv"),
    ("Cloud9", "79", "lotus", True, "cloud9_lotus.csv"),
    ("G2 Esports", "96", "lotus", True, "g2_lotus.csv"),
    ("G2 Esports", "96", "ascent", True, "g2_ascent.csv"),
    # VCT Americas expansion.
    ("Leviatan", "3773", "lotus", False, None),
    ("Leviatan", "3773", "haven", False, None),
    ("NRG", "97", "lotus", False, None),
    ("MIBR (1)", "81", "lotus", False, None),
    ("MIBR (1)", "81", "icebox", False, None),
    ("Sentinels", "1079", "split", False, None),
    ("Sentinels", "1079", "pearl", False, None),
    ("G2 Esports", "96", "haven", False, None),
    ("Cloud9", "79", "haven", False, None),
    ("100 Thieves", "337", "bind", False, None),
    ("Evil Geniuses", "281", "lotus", False, None),
    ("KRÜ Esports", "48457", "haven", False, None),
    # Game Changers expansion.
    ("Team Liquid Visa", "53005", "haven", False, None),
    ("Team Liquid Visa", "53005", "split", False, None),
    ("Team Liquid Visa", "53005", "fracture", False, None),
    ("G2 Gozen", "3530", "haven", False, None),
    ("G2 Gozen", "3530", "split", False, None),
    ("VISA KRÜ Blaze", "3416", "lotus", False, None),
    ("VISA KRÜ Blaze", "3416", "bind", False, None),
    ("Shopify Rebellion Gold", "3427", "haven", False, None),
    ("FlyQuest Red", "52324", "haven", False, None),
    ("Karmine Corp GC", "48235", "lotus", False, None),
]


def slugify(text: str) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode(
        "ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")


def csv_name(slice_row) -> str:
    team, _tid, map_name, _orig, name = slice_row
    return name or f"{slugify(team).replace('-', '_')}_{map_name}.csv"


def aggregate_name(slice_row) -> str:
    team, _tid, map_name, _orig, _name = slice_row
    return f"grid-{slugify(team)}-{map_name}-aggregate.json"


def series_for_slice(data_dir: Path, team: str, team_id: str,
                     map_name: str) -> list[str]:
    """Series ordered by started_at (naive timestamps are treated as UTC)."""
    earliest: dict[str, datetime] = {}
    with open(data_dir / "meta" / "games.csv", newline="",
              encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["title"] != "val" or row["session_valid"] != "True":
                continue
            if row["map"] != map_name:
                continue
            if team_id == row["team1_id"]:
                name = row["team1_name"]
            elif team_id == row["team2_id"]:
                name = row["team2_name"]
            else:
                continue
            if name != team:
                raise SystemExit(
                    f"team name mismatch for id {team_id}: "
                    f"registry {team!r} vs games.csv {name!r}")
            sid = row["series_id"]
            started = datetime.fromisoformat(
                row["started_at"].replace("Z", "+00:00"))
            if started.tzinfo is None:
                started = started.replace(tzinfo=timezone.utc)
            if sid not in earliest or started < earliest[sid]:
                earliest[sid] = started
    return sorted(earliest, key=lambda s: (earliest[s], s))


def _parse_task(task):
    data_dir, series_id, map_name = task
    # team="" leaves round_won False; the winner name is stored per row
    # and round_won is recomputed per slice team below.
    return series_id, map_name, parse_series(
        Path(data_dir), series_id, "", map_name)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",
                        default=os.environ.get("STL_DATA_DIR",
                                               "../grid-starter"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true",
                        help="print slice table + missing files, no parse")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()

    plan = []
    for slice_row in SLICES:
        team, team_id, map_name, original, _ = slice_row
        series = series_for_slice(data_dir, team, team_id, map_name)
        if len(series) < 8:
            raise SystemExit(f"{team} {map_name}: only {len(series)} series")
        plan.append((slice_row, series))
        print(f"{team:24s} {map_name:9s} {len(series):2d} series"
              f"{' (original, frozen)' if original else ''}")

    unique_series = {sid for _row, series in plan for sid in series}
    print(f"{len(plan)} slices, {len(unique_series)} unique series, "
          f"{sum(len(s) for _r, s in plan)} slice-series")
    needed_series = {sid for row, series in plan if not row[3]
                     for sid in series}
    missing = [sid for sid in sorted(needed_series)
               if not (data_dir / "val"
                       / f"events_{sid}_grid.jsonl.zst").exists()
               or not (data_dir / "val-ability-supplements"
                       / f"{sid}.jsonl.zst").exists()]
    if missing:
        print(f"MISSING {len(missing)} series files, e.g. {missing[:5]}; "
              "sparse-checkout add them in the data repo first")
        if args.dry_run:
            return
        raise SystemExit(1)
    if args.dry_run:
        print("all required series files present locally")
        return

    tasks = sorted({(sid, row[2]) for row, series in plan if not row[3]
                    for sid in series})
    print(f"parsing {len(tasks)} unique (series, map) pairs "
          f"with {args.workers} workers ...", flush=True)
    parsed: dict[tuple[str, str], list[dict]] = {}
    with Pool(args.workers) as pool:
        for i, (sid, map_name, rows) in enumerate(pool.imap_unordered(
                _parse_task, [(str(data_dir), sid, m) for sid, m in tasks]),
                1):
            parsed[(sid, map_name)] = rows
            if i % 25 == 0 or i == len(tasks):
                print(f"  {i}/{len(tasks)} parsed", flush=True)

    index = []
    for slice_row, series in plan:
        team, team_id, map_name, original, _ = slice_row
        agg_path = ROOT / "docs" / aggregate_name(slice_row)
        if original:
            evidence = json.loads(agg_path.read_text(
                encoding="utf-8"))["evidence"]
            index.append({"team": team, "team_id": team_id,
                          "map": map_name.title(), "original": True,
                          "series": series, "evidence": evidence,
                          "aggregate": f"docs/{agg_path.name}",
                          "csv": f"data/grid_local/{csv_name(slice_row)}"})
            continue
        rows = []
        for sid in series:  # chronological, same order adapter receives
            for row in parsed[(sid, map_name)]:
                rows.append({**row, "round_won": row["winner"] == team})
        winners = Counter(r["winner"] for r in rows
                          if str(r["team_id"]) == str(team_id))
        if winners.get(team, 0) == 0:
            raise SystemExit(
                f"{team} {map_name}: team never recorded as round winner "
                f"(winners seen: {dict(winners)}); name mismatch?")
        events = build_events(rows, team, team_id, map_name)
        if not events:
            raise SystemExit(f"{team} {map_name}: no events mapped")
        out_path = ROOT / "data" / "grid_local" / csv_name(slice_row)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(events_to_csv(events), encoding="utf-8")

        report = analyze(events, team=team, map_name=map_name.title())
        summary = {
            "source": "GRID starter data (Sky's The Limit 2026), "
                      "hackathon use only; aggregates only, no raw data",
            "team": team, "map": map_name.title(), "side": "",
            "series_requested": series,
            "series_note": "series_requested is the adapter input list "
                           "(started_at order); evidence.matches counts "
                           "distinct games that produced events for this "
                           "team/map, which can exceed the series count "
                           "by one when a feed contains an aborted/remade "
                           "map start (observed: MIBR (1) Lotus series "
                           "2748744 and Team Liquid Visa Haven series "
                           "2805114, each with one extra 1-round game).",
            "evidence": report["evidence"],
            "tendencies": report["tendencies"],
            "operator_profile": report["operator_profile"],
            "operator_profiles_by_player":
                report["operator_profiles_by_player"],
            "brief_card": report["brief_card"],
            "note": "Utility positions are cast positions (GRID does not "
                    "provide landing locations). Operator rows are "
                    "Operator damage/kill engagements, not claimed setups. "
                    "Zones are a neutral 3x3 sector grid, not calibrated "
                    "callouts.",
        }
        agg_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        ev = report["evidence"]
        print(f"{team} {map_name}: {ev['events']} events, "
              f"{ev['rounds']} rounds, {ev['matches']} matches "
              f"-> docs/{agg_path.name}")
        index.append({"team": team, "team_id": team_id,
                      "map": map_name.title(), "original": False,
                      "series": series, "evidence": ev,
                      "aggregate": f"docs/{agg_path.name}",
                      "csv": f"data/grid_local/{csv_name(slice_row)}"})

    totals = {
        "slices": len(index),
        "unique_series": len(unique_series),
        "slice_series": sum(len(s["series"]) for s in index),
        "events_sum_over_slices": sum(s["evidence"]["events"]
                                      for s in index),
        "rounds_sum_over_slices": sum(s["evidence"]["rounds"]
                                      for s in index),
        "note": "Event/round totals sum over slices; a series shared by "
                "two slices (e.g. both teams, or two maps) contributes "
                "its slice events to each. unique_series de-duplicates "
                "series across slices. Original Cloud9 slice series list "
                "here is the games.csv team/map list (13); its frozen "
                "aggregate requested 20 series including 7 Cloud9 GC "
                "series that produced no Cloud9 events.",
    }
    out = {"source": "GRID starter data (Sky's The Limit 2026), hackathon "
                     "use only; aggregates only, no raw data",
           "totals": totals, "slices": index}
    (ROOT / "docs" / "grid-expanded-summary.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(totals, indent=2))
    print("wrote docs/grid-expanded-summary.json")


if __name__ == "__main__":
    main()
