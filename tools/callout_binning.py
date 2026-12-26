#!/usr/bin/env python3
"""Callout-level binning rerun for Skyline Scout (aggregates only).

Question: the corpus frame bins casts into a neutral 3x3 sector grid,
where team-specific (different-zone) act tendencies are rare (4 of
190). Does binning at real callout resolution reveal more
team-specific habits, or was the sector grid already capturing what
exists?

Method (same frame as tools/corpus.py, only the bin changes):
- Every valid VAL series parsed once; each utility cast is binned
  three ways: 3x3 sector (reconciliation), nearest callout anchor
  (super-region + region name, e.g. "C Main"), and super-region.
  Anchors are the public valorant-api.com callout locations in
  docs/callout-anchors.json; GRID cast positions are game-world
  coordinates, so assignment is nearest-anchor Euclidean distance in
  game units. Cast positions only — GRID provides no landing spots,
  so a callout bin means "cast nearest this callout", not "utility
  landed here".
- Same slices (>= 8 series), same chronological freeze (first
  ceil(2n/3) series), top-5 tendencies per side frozen per binning,
  same verdicts and action grades, same league baseline (modal bin
  of OTHER teams, same map/side/ability, train period).
- Modal ties break alphabetically everywhere (unified with
  tools/corpus.py and tools/conditional_deviation.py).
- Summit is included: valorant-api.com now publishes Summit
  callouts (24 anchors), unlike the earlier 12-map calibration.

Licence: raw GRID data lives outside this repo; only aggregate
statistics are written (docs/callout-binning.json / .md).

Usage:
    python3 tools/callout_binning.py [--data-dir ../grid-starter]
                                     [--workers 4] [--limit N]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import wilson_interval  # noqa: E402
from corpus import (MIN_SLICE_SERIES, action_grade, act_analysis,  # noqa: E402
                    load_meta, modal_tendencies, sector)
from grid_adapter import SIDE_MAP, load_supplement, normalise, stream_zst  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KEYS = ("player-used-ability", "game-started-round")
BINNINGS = ("sector", "callout", "super_region")


def load_anchors() -> dict:
    data = json.loads((ROOT / "docs" / "callout-anchors.json")
                      .read_text(encoding="utf-8"))
    return {name.lower(): anchors
            for name, anchors in data["maps"].items()}


def nearest_callout(anchors: list, x: float, y: float):
    """(label, super_region, distance) of the nearest anchor.

    Ties break by label so assignment is deterministic.
    """
    best = None
    for a in anchors:
        dist = math.hypot(x - a["x"], y - a["y"])
        label = f"{a['super_region']} {a['name']}"
        key = (dist, label)
        if best is None or key < best[0]:
            best = (key, label, a["super_region"], dist)
    return best[1], best[2], best[3]


def parse_series_bins(args) -> dict:
    data_dir, series_id, anchors_by_map = args
    data_dir = Path(data_dir)
    positions = load_supplement(data_dir, series_id)
    util = {b: Counter() for b in BINNINGS}
    dist_buckets: Counter = Counter()
    cur_map = ""
    bounds: dict = {}
    feed = data_dir / "val" / f"events_{series_id}_grid.jsonl.zst"
    for line in stream_zst(feed):
        if not any(k in line for k in KEYS):
            continue
        envelope = json.loads(line)
        for event in envelope["events"]:
            kind = event["type"]
            if kind == "game-started-round":
                state = event["actor"].get("state", {})
                cur_map = state.get("map", {}).get("name", "")
                bounds = state.get("map", {}).get("bounds", {})
            elif kind == "player-used-ability" and cur_map and bounds:
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                pos = positions.get(event["id"]) or \
                    state.get("game", {}).get("position")
                if not pos:
                    continue
                base = (str(state.get("teamId")), cur_map,
                        SIDE_MAP.get(state.get("side", ""), "defense"),
                        event["target"]["id"])
                nx, ny = normalise(pos["x"], pos["y"], bounds)
                util["sector"][base + (sector(nx, ny),)] += 1
                anchors = anchors_by_map.get(cur_map.lower())
                if anchors:
                    label, super_region, dist = nearest_callout(
                        anchors, pos["x"], pos["y"])
                    util["callout"][base + (label,)] += 1
                    util["super_region"][base + (super_region,)] += 1
                    bucket = min(int(dist // 500) * 500, 5000)
                    dist_buckets[(cur_map, bucket)] += 1
    return {"series": series_id,
            "util": {b: dict(c) for b, c in util.items()},
            "dist_buckets": dict(dist_buckets)}


def evaluate(per_series, slices, team_names, binning):
    """Frozen-tendency holdout + league baseline for one binning."""
    verdict_totals: Counter = Counter()
    grade_totals: Counter = Counter()
    tested = []
    slice_count = 0

    def counts_for(series_ids, team_id, map_name, side, other=False):
        counts: Counter = Counter()
        for sid in series_ids:
            r = per_series.get(sid)
            if not r:
                continue
            for (tid, m, sd, ability, zone), n in \
                    r["util"][binning].items():
                if m == map_name and sd == side and \
                        (tid != team_id if other else tid == team_id):
                    counts[(ability, zone)] += n
        return counts

    for (team_id, map_name), series in sorted(
            slices.items(), key=lambda kv: -len(kv[1])):
        if len(series) < MIN_SLICE_SERIES:
            continue
        if any(s not in per_series for s in series):
            continue
        slice_count += 1
        k = math.ceil(2 * len(series) / 3)
        train_ids, hold_ids = series[:k], series[k:]
        for side in ("defense", "attack"):
            train_counts = counts_for(train_ids, team_id, map_name, side)
            hold_counts = counts_for(hold_ids, team_id, map_name, side)
            league_counts = counts_for(train_ids, team_id, map_name,
                                       side, other=True)
            by_ab: dict = defaultdict(Counter)
            for (ability, zone), n in league_counts.items():
                by_ab[ability][zone] += n
            league_modal = {}
            for ability, zones in by_ab.items():
                # Alphabetical tie-break, unified across tools.
                league_modal[ability] = sorted(
                    zones.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            for t in modal_tendencies(train_counts):
                ability, zone = t["ability"], t["zone"]
                hold_sample = sum(n for (a, _z), n in hold_counts.items()
                                  if a == ability)
                hold_hits = hold_counts.get((ability, zone), 0)
                verdict = ("untested" if not hold_sample else
                           "held" if hold_hits / hold_sample >= 0.5
                           else "collapsed")
                grade = action_grade(verdict, hold_hits, hold_sample)
                verdict_totals[verdict] += 1
                grade_totals[grade] += 1
                low, high = wilson_interval(hold_hits, hold_sample) \
                    if hold_sample else (None, None)
                league_zone = league_modal.get(ability)
                if hold_sample and league_zone is not None:
                    league_hits = hold_counts.get((ability, league_zone), 0)
                    league_fields = {
                        "league_zone": league_zone,
                        "league_same_zone": league_zone == zone,
                        "league_holdout_hits": league_hits,
                        "league_holdout_share":
                            round(league_hits / hold_sample, 3),
                    }
                else:
                    league_fields = {"league_zone": None,
                                     "league_same_zone": None,
                                     "league_holdout_hits": None,
                                     "league_holdout_share": None}
                if hold_sample:
                    tested.append({
                        "team": team_names.get(team_id, team_id),
                        "map": map_name.title(), "side": side,
                        "ability": ability, "zone": zone,
                        "train_hits": t["hits"],
                        "train_sample": t["sample"],
                        "train_share": round(t["share"], 3),
                        "holdout_hits": hold_hits,
                        "holdout_sample": hold_sample,
                        "holdout_share": round(hold_hits / hold_sample, 3),
                        "holdout_ci_low":
                            round(low, 3) if low is not None else None,
                        "holdout_ci_high":
                            round(high, 3) if high is not None else None,
                        "verdict": verdict, "action_grade": grade,
                        **league_fields})
    n = len(tested)
    held = sum(1 for t in tested if t["verdict"] == "held")
    league_tested = [t for t in tested if t["league_zone"] is not None]
    return {
        "slices": slice_count,
        "tendencies_frozen": sum(verdict_totals.values()),
        "verdict_totals": {k: verdict_totals[k] for k in
                           ("held", "collapsed", "untested")},
        "action_grade_totals": {k: grade_totals[k] for k in
                                ("act", "watch", "do-not-act",
                                 "no-evidence")},
        "held_rate": round(held / n, 3) if n else None,
        "cast_weighted_holdout_share": round(
            sum(t["holdout_hits"] for t in tested)
            / sum(t["holdout_sample"] for t in tested), 3) if n else None,
        "league_held_rate": round(
            sum(1 for t in league_tested
                if t["league_holdout_hits"] / t["holdout_sample"] >= 0.5)
            / len(league_tested), 3) if league_tested else None,
        "league_cast_weighted_share": round(
            sum(t["league_holdout_hits"] for t in league_tested)
            / sum(t["holdout_sample"] for t in league_tested), 3)
        if league_tested else None,
        "act_analysis": act_analysis(tested),
        # Per-tendency aggregate rows (same fields as corpus slices);
        # lets the sector binning reconcile/patch corpus league fields
        # after the tie-break unification without a second parse.
        "tested": tested,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",
                        default=os.environ.get("STL_DATA_DIR",
                                               "../grid-starter"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()
    anchors_by_map = load_anchors()
    slices, team_names, series_started = load_meta(data_dir)
    all_series = sorted(series_started, key=lambda s: (series_started[s], s))
    present = [s for s in all_series
               if (data_dir / "val" / f"events_{s}_grid.jsonl.zst").exists()]
    todo = present[:args.limit] if args.limit else present
    print(f"valid series {len(all_series)}, present {len(present)}, "
          f"parsing {len(todo)}", flush=True)
    per_series = {}
    with Pool(args.workers) as pool:
        tasks = [(str(data_dir), s, anchors_by_map) for s in todo]
        for i, result in enumerate(pool.imap_unordered(
                parse_series_bins, tasks), 1):
            per_series[result["series"]] = result
            if i % 50 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)}", flush=True)
    totals = {b: sum(sum(r["util"][b].values())
                     for r in per_series.values()) for b in BINNINGS}
    print("cast totals per binning:", totals, flush=True)
    if args.limit:
        print("--limit run: nothing written")
        return
    dist_total: Counter = Counter()
    for r in per_series.values():
        for (map_name, bucket), n in r["dist_buckets"].items():
            dist_total[bucket] += n
    total_casts = sum(dist_total.values())
    cumulative, median_bucket = 0, None
    for bucket in sorted(dist_total):
        cumulative += dist_total[bucket]
        if median_bucket is None and cumulative >= total_casts / 2:
            median_bucket = bucket
    report = {
        "source": "GRID starter data (hackathon use only, aggregates "
                  "only); callout anchors valorant-api.com, see "
                  "docs/callout-anchors.json",
        "method": "Same frame as tools/corpus.py (126 slices >=8 "
                  "series, chronological freeze ceil(2n/3), top-5 per "
                  "side, same verdicts/grades/league baseline, "
                  "alphabetical modal tie-break unified). Only the "
                  "spatial bin changes: 3x3 sector vs nearest callout "
                  "anchor (super-region + region) vs super-region. "
                  "Cast positions only; a callout bin means cast "
                  "nearest that callout, not utility landed there. "
                  "Summit included (24 anchors now published).",
        "series_parsed": len(per_series),
        "cast_totals": totals,
        "nearest_anchor_distance_game_units": {
            "median_bucket_start": median_bucket,
            "within_1000_share": round(
                sum(n for b, n in dist_total.items() if b < 1000)
                / total_casts, 3) if total_casts else None,
            "within_2000_share": round(
                sum(n for b, n in dist_total.items() if b < 2000)
                / total_casts, 3) if total_casts else None,
        },
        "binnings": {b: evaluate(per_series, slices, team_names, b)
                     for b in BINNINGS},
    }
    (ROOT / "docs" / "callout-binning.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")
    write_markdown(report)
    for b in BINNINGS:
        r = report["binnings"][b]
        a = r["act_analysis"]
        print(b, r["verdict_totals"], r["action_grade_totals"],
              "held", r["held_rate"], "league", r["league_held_rate"],
              "act same/diff/unknown", a["league_same_zone"],
              a["league_different_zone"], a["league_unknown"])
    print("wrote docs/callout-binning.json and docs/callout-binning.md")


def write_markdown(report: dict) -> None:
    pct = lambda v: f"{v:.1%}" if v is not None else "N/A"
    lines = [
        "# Callout-level binning — does finer spatial resolution "
        "reveal team-specific habits?",
        "",
        "Same frame as [CORPUS.md](CORPUS.md) (126 team x map slices, "
        "chronological freeze, top-5 tendencies per side, same "
        "verdicts, action grades and league baseline; modal ties "
        "break alphabetically, unified across tools). Only the "
        "spatial bin changes. Cast positions only: a callout bin "
        "means the cast was nearest that callout anchor "
        "(valorant-api.com locations, "
        "[callout-anchors.json](callout-anchors.json)), not that "
        "utility landed there. Summit is included (24 anchors now "
        "published).",
        "",
        f"Parsed {report['series_parsed']} series; casts binned: "
        + ", ".join(f"{b} {n:,}" for b, n in
                    report["cast_totals"].items())
        + f". Nearest-anchor distance: median bucket starts at "
        f"{report['nearest_anchor_distance_game_units']['median_bucket_start']} "
        f"game units, "
        f"{pct(report['nearest_anchor_distance_game_units']['within_1000_share'])} "
        f"of casts within 1000 units of their assigned callout, "
        f"{pct(report['nearest_anchor_distance_game_units']['within_2000_share'])} "
        "within 2000.",
        "",
        "| Binning | Frozen | Held | Collapsed | Untested | Held rate "
        "| League held | Cast-wtd team vs league | act | act same-zone "
        "| act different-zone | act no baseline | Different-zone "
        "cast-wtd team vs league |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for b in BINNINGS:
        r = report["binnings"][b]
        a = r["act_analysis"]
        v, g = r["verdict_totals"], r["action_grade_totals"]
        lines.append(
            f"| {b} | {r['tendencies_frozen']} | {v['held']} | "
            f"{v['collapsed']} | {v['untested']} | {pct(r['held_rate'])} "
            f"| {pct(r['league_held_rate'])} | "
            f"{pct(r['cast_weighted_holdout_share'])} vs "
            f"{pct(r['league_cast_weighted_share'])} | {g['act']} | "
            f"{a['league_same_zone']} | {a['league_different_zone']} | "
            f"{a['league_unknown']} | "
            f"{pct(a['different_zone']['team_cast_weighted_share'])} vs "
            f"{pct(a['different_zone']['league_cast_weighted_share'])} "
            f"({a['different_zone']['tendencies']} tendencies, "
            f"{a['different_zone']['holdout_sample']:,} casts) |")
    lines += ["", "## Top different-zone act cases per binning", ""]
    for b in BINNINGS:
        cases = report["binnings"][b]["act_analysis"][
            "ranked_team_specific_cases"][:10]
        lines.append(f"### {b}")
        lines.append("")
        if not cases:
            lines.append("No different-zone act case where the team "
                         "zone beats the league zone on holdout.")
        for c in cases:
            lines.append(
                f"- {c['team']} / {c['map']} / {c['side']} / "
                f"{c['ability']}: team bin {c['zone']} vs league bin "
                f"{c['league_zone']}; train {c['train_hits']}/"
                f"{c['train_sample']}, holdout {c['holdout_hits']}/"
                f"{c['holdout_sample']} ({pct(c['holdout_share'])}) vs "
                f"league {pct(c['league_holdout_share'])}.")
        lines.append("")
    lines += [
        "Full per-binning aggregates and ranked cases: "
        "[callout-binning.json](callout-binning.json). "
        "Reproduce: `python3 tools/callout_binning.py`.", ""]
    (ROOT / "docs" / "callout-binning.md").write_text(
        "\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
