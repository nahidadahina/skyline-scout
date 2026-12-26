#!/usr/bin/env python3
"""Full-corpus GRID aggregate for Skyline Scout (aggregates only).

Parses every valid VALORANT series in the local GRID starter clone
once (all maps, both teams, single pass per series) and writes:

- docs/grid-corpus-summary.json  (machine-readable aggregate)
- docs/CORPUS.md                 (human-readable report)

Licence: same rules as tools/grid_adapter.py. Raw GRID data lives
outside this repo; nothing derived at event level is written here —
only slice/corpus aggregate statistics, tendency shares and holdout
verdicts, exactly like the per-slice aggregate JSON files.

Method (identical event extraction to tools/grid_adapter.py):
- Utility rows are cast positions (supplement position preferred);
  GRID provides no landing locations.
- Operator rows are Operator damage/kill engagements.
- Zones are the neutral 3x3 sector grid over normalised coordinates.
- A "slice" is one team x one map. Holdout validation runs on every
  slice with >= 8 series: tendencies frozen on the first ceil(2n/3)
  series (started_at order), measured unchanged on the rest.
  Verdicts: held = holdout share >= 50%, collapsed = < 50%,
  untested = no holdout casts. Collapses are kept, never filtered.
- Baselines for the held rate are computed alongside (uniform-sector,
  train-share persistence, and the no-change binomial expectation),
  plus an action grade per tendency (act / watch / do-not-act /
  no-evidence). See docs/CORPUS.md for definitions.

Usage:
    python3 tools/corpus.py [--data-dir ../grid-starter] [--workers 4]
                            [--limit N] [--check-slices]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import wilson_interval, zones_for  # noqa: E402
from grid_adapter import SIDE_MAP, load_supplement, normalise, stream_zst, _ts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MIN_SLICE_SERIES = 8
# Envelope prefilter: only lines that can contain a relevant event are
# JSON-parsed. This is a pure speed optimisation; event handling below
# is byte-for-byte the grid_adapter logic generalised to all maps.
KEYS = ("player-used-ability", "player-killed-player",
        "player-damaged-player", "game-started-round",
        "round-ended-freezetime", "team-won-round")


def sector(x: float, y: float) -> str:
    """Sector name exactly as analysis.Event.zone computes it."""
    for zone in zones_for("Lotus"):  # any non-bundled map -> 3x3 grid
        if (zone["x"] <= x <= zone["x"] + zone["w"]
                and zone["y"] <= y <= zone["y"] + zone["h"]):
            return zone["name"]
    return "Open Ground"


def parse_series_all(data_dir: Path, series_id: str) -> dict:
    """One pass over a series feed: all maps, both teams.

    Returns compact counters (no event-level rows leave the worker):
    util[(team_id, map, side, ability, zone)] = casts
    util_time[...] = summed round time of those casts
    rounds[(team_id, map)] = set of (game, round) with any event
    operator[(team_id, map)] / operator_player[(team_id, map, player)]
    games = {(game, map)} observed, corpus_rounds = {(game, round)}
    """
    positions = load_supplement(data_dir, series_id)
    util: Counter = Counter()
    util_time: Counter = Counter()
    rounds: dict = defaultdict(set)
    operator: Counter = Counter()
    operator_player: Counter = Counter()
    games: set = set()
    corpus_rounds: set = set()
    cur_map = ""
    bounds: dict = {}
    game_id = ""
    round_no = 0
    live_start = None
    feed = data_dir / "val" / f"events_{series_id}_grid.jsonl.zst"
    for line in stream_zst(feed):
        if not any(k in line for k in KEYS):
            continue
        envelope = json.loads(line)
        when = _ts(envelope["occurredAt"])
        for event in envelope["events"]:
            kind = event["type"]
            if kind == "game-started-round":
                state = event["actor"].get("state", {})
                cur_map = state.get("map", {}).get("name", "")
                bounds = state.get("map", {}).get("bounds", {})
                game_id = state.get("id", "")
                if cur_map:
                    games.add((game_id, cur_map))
                for seg in state.get("segments", []):
                    if seg.get("type") == "round" and seg.get("started") \
                            and not seg.get("finished"):
                        round_no = seg.get("sequenceNumber", round_no + 1)
                if game_id and round_no:
                    corpus_rounds.add((game_id, round_no))
                live_start = None
            elif kind == "round-ended-freezetime":
                live_start = when
            elif not cur_map or not bounds:
                continue
            elif kind == "player-used-ability":
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                pos = positions.get(event["id"]) or \
                    state.get("game", {}).get("position")
                if not pos:
                    continue
                x, y = normalise(pos["x"], pos["y"], bounds)
                key = (str(state.get("teamId")), cur_map,
                       SIDE_MAP.get(state.get("side", ""), "defense"),
                       event["target"]["id"], sector(x, y))
                util[key] += 1
                util_time[key] += max(0.0, when - live_start) \
                    if live_start else 0.0
                rounds[(key[0], cur_map)].add((game_id, round_no))
            elif kind in ("player-killed-player", "player-damaged-player"):
                actor = event["actor"]
                state = actor.get("state", {})
                delta = actor.get("stateDelta", {}).get("round", {}) or {}
                is_operator = bool(
                    (delta.get("weaponKills") or {}).get("operator"))
                if not is_operator:
                    sources = (actor.get("stateDelta", {})
                               .get("game", {})
                               .get("damageDealtSources") or [])
                    is_operator = any(
                        (s.get("source") or {}).get("name") == "operator"
                        for s in sources)
                pos = state.get("game", {}).get("position")
                if is_operator and pos:
                    team_id = str(state.get("teamId"))
                    operator[(team_id, cur_map)] += 1
                    operator_player[(team_id, cur_map,
                                     state.get("name", ""))] += 1
                    rounds[(team_id, cur_map)].add((game_id, round_no))
    return {"series": series_id, "util": dict(util),
            "util_time": dict(util_time),
            "rounds": {k: sorted(v) for k, v in rounds.items()},
            "operator": dict(operator),
            "operator_player": dict(operator_player),
            "games": sorted(games), "corpus_rounds": sorted(corpus_rounds)}


def _task(args):
    data_dir, series_id = args
    return parse_series_all(Path(data_dir), series_id)


def load_meta(data_dir: Path):
    """Valid VAL games: slice -> chronological series, team names."""
    slice_series: dict = defaultdict(dict)  # (tid,map) -> sid -> started
    team_names: dict = {}
    series_started: dict = {}
    with open(data_dir / "meta" / "games.csv", newline="",
              encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row["title"] != "val" or row["session_valid"] != "True":
                continue
            sid = row["series_id"]
            if sid not in series_started or \
                    row["started_at"] < series_started[sid]:
                series_started[sid] = row["started_at"]
            for tid, name in ((row["team1_id"], row["team1_name"]),
                              (row["team2_id"], row["team2_name"])):
                team_names[tid] = name
                key = (tid, row["map"])
                if sid not in slice_series[key] or \
                        row["started_at"] < slice_series[key][sid]:
                    slice_series[key][sid] = row["started_at"]
    slices = {key: sorted(sids, key=lambda s: (sids[s], s))
              for key, sids in slice_series.items()}
    return slices, team_names, series_started


def modal_tendencies(counts: Counter, top_n: int = 5) -> list[dict]:
    """Same selection as analysis.zone_tendencies, from counters.

    counts: (ability, zone) -> casts for one slice/side/period.
    """
    by_ability: dict = defaultdict(Counter)
    for (ability, zone), n in counts.items():
        if n:
            by_ability[ability][zone] += n
    out = []
    for ability, zones in by_ability.items():
        # Alphabetical tie-break, unified across corpus, conditional
        # deviation and callout binning (deterministic).
        zone, hits = sorted(zones.items(),
                            key=lambda kv: (-kv[1], kv[0]))[0]
        sample = sum(zones.values())
        out.append({"ability": ability, "zone": zone, "hits": hits,
                    "sample": sample, "share": hits / sample,
                    "zone_counts": dict(zones)})
    out.sort(key=lambda t: (round(t["share"], 3), t["sample"]), reverse=True)
    return out[:top_n]


def action_grade(verdict: str, hold_hits: int, hold_sample: int) -> str:
    """Coach action grade for one frozen tendency.

    act: held with >=20 holdout casts and Wilson CI low >= 50%
         (the habit is more likely than not on unseen series).
    watch: held, but thin sample or CI still crosses 50%.
    do-not-act: collapsed on holdout — re-scout before using.
    no-evidence: no holdout casts at all.
    """
    if verdict == "untested":
        return "no-evidence"
    if verdict == "collapsed":
        return "do-not-act"
    low, _ = wilson_interval(hold_hits, hold_sample)
    if hold_sample >= 20 and low >= 0.5:
        return "act"
    return "watch"


def _cast_weighted(rows: list[dict]) -> dict:
    """Team-zone vs league-zone cast-weighted holdout shares."""
    sample = sum(r["holdout_sample"] for r in rows)
    team_hits = sum(r["holdout_hits"] for r in rows)
    league_hits = sum(r["league_holdout_hits"] for r in rows)
    return {
        "tendencies": len(rows),
        "holdout_sample": sample,
        "team_hits": team_hits,
        "team_cast_weighted_share": round(team_hits / sample, 3)
        if sample else None,
        "league_hits": league_hits,
        "league_cast_weighted_share": round(league_hits / sample, 3)
        if sample else None,
        "difference": round((team_hits - league_hits) / sample, 3)
        if sample else None,
    }


def act_analysis(tested: list[dict]) -> dict:
    """League comparison restricted to action-grade 'act' tendencies.

    Rows in ``tested`` carry team/map/side plus the per-tendency league
    fields. An act tendency whose league zone differs from the team's
    frozen zone is team-specific evidence: generic league scouting
    would have pointed a coach at a different sector. Ranked cases
    score (team holdout share - league holdout share) x holdout
    sample, which equals the excess holdout casts collected by the
    team zone over the league zone.
    """
    act = [t for t in tested if t["action_grade"] == "act"]
    with_league = [t for t in act if t["league_zone"] is not None]
    same = [t for t in with_league if t["league_same_zone"]]
    different = [t for t in with_league if not t["league_same_zone"]]
    ranked = []
    for t in different:
        diff = (t["holdout_hits"] - t["league_holdout_hits"]) \
            / t["holdout_sample"]
        if diff <= 0:
            continue
        ranked.append({
            "team": t["team"], "map": t["map"], "side": t["side"],
            "ability": t["ability"], "zone": t["zone"],
            "league_zone": t["league_zone"],
            "train_hits": t["train_hits"],
            "train_sample": t["train_sample"],
            "train_share": t["train_share"],
            "holdout_hits": t["holdout_hits"],
            "holdout_sample": t["holdout_sample"],
            "holdout_share": t["holdout_share"],
            "holdout_ci_low": t["holdout_ci_low"],
            "holdout_ci_high": t["holdout_ci_high"],
            "league_holdout_hits": t["league_holdout_hits"],
            "league_holdout_share": t["league_holdout_share"],
            "difference": round(diff, 3),
            "score": round(diff * t["holdout_sample"], 3),
        })
    ranked.sort(key=lambda r: (r["score"], r["difference"],
                               r["holdout_sample"]), reverse=True)
    return {
        "definition": "act = held, >=20 holdout casts, Wilson CI low "
                      ">= 50%. League zone = modal sector of all OTHER "
                      "teams on the same map/side/ability over the "
                      "slice's train series, scored on this team's "
                      "holdout casts. Cast-weighted shares weight each "
                      "tendency by its holdout sample; team and league "
                      "shares always use the same tendency subset. "
                      "Ranked score = (team holdout share - league "
                      "holdout share) x holdout sample = excess "
                      "holdout casts in the team zone vs league zone.",
        "act_total": len(act),
        "league_same_zone": len(same),
        "league_different_zone": len(different),
        "league_unknown": len(act) - len(with_league),
        "different_zone_team_ahead": len(ranked),
        "all_act_with_league": _cast_weighted(with_league),
        "same_zone": _cast_weighted(same),
        "different_zone": _cast_weighted(different),
        "ranked_team_specific_cases": ranked,
    }


def binom_held_prob(n: int, p: float) -> float:
    """P(share >= 50%) for Binomial(n, p) — no-change expectation."""
    if n <= 0:
        return 0.0
    if p == 0.0 or p == 1.0:
        return p
    need = math.ceil(n / 2)
    if n <= 400:
        return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k)
                   for k in range(need, n + 1))
    mean, sd = n * p, math.sqrt(n * p * (1 - p))
    z = (need - 0.5 - mean) / sd
    return 0.5 * math.erfc(z / math.sqrt(2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",
                        default=os.environ.get("STL_DATA_DIR",
                                               "../grid-starter"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0,
                        help="parse only the first N valid series "
                             "(feasibility check; writes nothing)")
    parser.add_argument("--check-slices", action="store_true",
                        help="compare corpus slice totals with the 26 "
                             "committed slice aggregates, then exit")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()

    slices, team_names, series_started = load_meta(data_dir)
    all_series = sorted(series_started,
                        key=lambda s: (series_started[s], s))
    present = [s for s in all_series
               if (data_dir / "val"
                   / f"events_{s}_grid.jsonl.zst").exists()]
    print(f"valid VAL series in meta: {len(all_series)}; "
          f"feed files present locally: {len(present)}")
    todo = present[:args.limit] if args.limit else present
    if len(todo) < len(all_series):
        print(f"NOTE: {len(all_series) - len(todo)} valid series not "
              f"parsed (missing locally or --limit)")

    # Per-series counters kept in memory only (never written out).
    per_series: dict = {}
    with Pool(args.workers) as pool:
        for i, result in enumerate(pool.imap_unordered(
                _task, [(str(data_dir), s) for s in todo]), 1):
            per_series[result["series"]] = result
            if i % 50 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} series parsed", flush=True)

    # ---- corpus totals -------------------------------------------------
    total_util = sum(sum(r["util"].values()) for r in per_series.values())
    total_operator = sum(sum(r["operator"].values())
                         for r in per_series.values())
    games = {(r["series"], g, m) for r in per_series.values()
             for g, m in r["games"]}
    corpus_rounds = {(r["series"], g, n) for r in per_series.values()
                     for g, n in r["corpus_rounds"]}
    maps_seen = sorted({m for _s, _g, m in games})
    teams_seen = {tid for r in per_series.values()
                  for (tid, _m) in r["rounds"]}
    totals = {
        "series_parsed": len(per_series),
        "series_valid_in_meta": len(all_series),
        "games_observed": len(games),
        "rounds_observed": len(corpus_rounds),
        "utility_casts": total_util,
        "operator_engagements": total_operator,
        "teams": len(teams_seen),
        "maps": maps_seen,
        "slices_total_team_map": len(slices),
        "slices_min_series": MIN_SLICE_SERIES,
        "slices_eligible": sum(1 for v in slices.values()
                               if len(v) >= MIN_SLICE_SERIES),
    }
    print(json.dumps(totals, indent=2))

    if args.limit:
        print("--limit feasibility run: nothing written")
        return

    if args.check_slices:
        summary = json.loads((ROOT / "docs" / "grid-expanded-summary.json")
                             .read_text(encoding="utf-8"))
        bad = 0
        for entry in summary["slices"]:
            key = (entry["team_id"], entry["map"].lower())
            util_n = op_n = 0
            rounds_seen = set()
            for sid in entry["series"]:
                r = per_series.get(sid)
                if not r:
                    continue
                util_n += sum(n for (tid, m, *_), n in r["util"].items()
                              if (tid, m) == key)
                op_n += r["operator"].get(key, 0)
                rounds_seen |= {(sid, g, n)
                                for g, n in r["rounds"].get(key, [])}
            ev = entry["evidence"]
            ok = (util_n == ev["utility_events"]
                  and op_n == ev["operator_events"]
                  and len(rounds_seen) == ev["rounds"])
            if not ok:
                bad += 1
                print(f"MISMATCH {entry['team']} {entry['map']}: corpus "
                      f"util={util_n} op={op_n} rounds={len(rounds_seen)}"
                      f" vs aggregate {ev}")
        print(f"slice check: {len(summary['slices']) - bad}/"
              f"{len(summary['slices'])} slices match committed "
              f"aggregates exactly")
        return

    # ---- per-slice tendencies + holdout --------------------------------
    def slice_counts(series_ids, team_id, map_name, side):
        counts: Counter = Counter()
        for sid in series_ids:
            r = per_series.get(sid)
            if not r:
                continue
            for (tid, m, sd, ability, zone), n in r["util"].items():
                if tid == team_id and m == map_name and sd == side:
                    counts[(ability, zone)] += n
        return counts

    slice_rows = []
    verdict_totals: Counter = Counter()
    grade_totals: Counter = Counter()
    tested = []  # tendencies with holdout casts, for baselines
    for (team_id, map_name), series in sorted(
            slices.items(), key=lambda kv: -len(kv[1])):
        if len(series) < MIN_SLICE_SERIES:
            continue
        if any(s not in per_series for s in series):
            continue  # incomplete locally; counted in totals note
        k = math.ceil(2 * len(series) / 3)
        train_ids, hold_ids = series[:k], series[k:]
        util_n = op_n = 0
        rounds_seen = set()
        for sid in series:
            r = per_series[sid]
            util_n += sum(n for (tid, m, *_), n in r["util"].items()
                          if tid == team_id and m == map_name)
            op_n += r["operator"].get((team_id, map_name), 0)
            rounds_seen |= {(sid, g, n) for g, n in
                            r["rounds"].get((team_id, map_name), [])}
        entry = {"team": team_names.get(team_id, team_id),
                 "team_id": team_id, "map": map_name.title(),
                 "series": len(series), "train_series": k,
                 "holdout_series": len(hold_ids),
                 "utility_casts": util_n, "operator_engagements": op_n,
                 "rounds_with_events": len(rounds_seen), "sides": {}}
        for side in ("defense", "attack"):
            train_counts = slice_counts(train_ids, team_id, map_name, side)
            hold_counts = slice_counts(hold_ids, team_id, map_name, side)
            # League baseline: modal zone of OTHER teams on the same
            # map/side/ability over this slice's train series. Tests
            # whether team-specific scouting beats common patterns.
            league_counts: Counter = Counter()
            for sid in train_ids:
                r = per_series.get(sid)
                if not r:
                    continue
                for (tid, m, sd, ability, zone), n in r["util"].items():
                    if tid != team_id and m == map_name and sd == side:
                        league_counts[(ability, zone)] += n
            league_modal = {}
            by_ab: dict = defaultdict(Counter)
            for (ability, zone), n in league_counts.items():
                by_ab[ability][zone] += n
            for ability, zones in by_ab.items():
                league_modal[ability] = sorted(
                    zones.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            rows = []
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
                # League fields are null without holdout casts or
                # without other-team (league) casts for this ability:
                # unknown is reported as unknown, never as zero.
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
                    league_fields = {
                        "league_zone": None,
                        "league_same_zone": None,
                        "league_holdout_hits": None,
                        "league_holdout_share": None,
                    }
                row = {"ability": ability, "zone": zone,
                       "train_hits": t["hits"],
                       "train_sample": t["sample"],
                       "train_share": round(t["share"], 3),
                       "holdout_hits": hold_hits,
                       "holdout_sample": hold_sample,
                       "holdout_share": round(hold_hits / hold_sample, 3)
                       if hold_sample else None,
                       "holdout_ci_low": round(low, 3) if low is not None else None,
                       "holdout_ci_high": round(high, 3) if high is not None else None,
                       "verdict": verdict, "action_grade": grade,
                       **league_fields}
                rows.append(row)
                if hold_sample:
                    train_total = sum(t["zone_counts"].values())
                    tested.append({**row,
                                   "team": entry["team"],
                                   "map": entry["map"], "side": side,
                                   "train_zone_herfindahl":
                                       sum((n / train_total) ** 2
                                           for n in
                                           t["zone_counts"].values()),
                                   # Exact (unrounded) share for the
                                   # league baseline aggregates.
                                   "league_holdout_share_exact":
                                       league_fields["league_holdout_hits"]
                                       / hold_sample
                                       if league_zone is not None else None})
            entry["sides"][side] = rows
        slice_rows.append(entry)

    # ---- baselines ------------------------------------------------------
    n_tested = len(tested)
    held = sum(1 for t in tested if t["verdict"] == "held")
    league_tested = [t for t in tested if t["league_zone"] is not None]
    n_league = len(league_tested)
    baselines = {
        "tendencies_with_holdout_casts": n_tested,
        "held": held,
        "held_rate": round(held / n_tested, 3) if n_tested else None,
        "cast_weighted_holdout_share": round(
            sum(t["holdout_hits"] for t in tested)
            / sum(t["holdout_sample"] for t in tested), 3) if n_tested
        else None,
        "uniform_sector_baseline_share": round(1 / 9, 3),
        "mean_holdout_share": round(
            sum(t["holdout_hits"] / t["holdout_sample"]
                for t in tested) / n_tested, 3)
        if n_tested else None,
        "mean_train_share": round(
            sum(t["train_hits"] / t["train_sample"]
                for t in tested) / n_tested, 3)
        if n_tested else None,
        "persistence_mae": round(
            sum(abs(t["holdout_hits"] / t["holdout_sample"]
                    - t["train_hits"] / t["train_sample"])
                for t in tested) / n_tested, 3) if n_tested else None,
        "uniform_mae": round(
            sum(abs(t["holdout_hits"] / t["holdout_sample"] - 1 / 9)
                for t in tested) / n_tested, 3) if n_tested else None,
        "no_change_expected_held_rate": round(
            sum(binom_held_prob(t["holdout_sample"],
                                t["train_hits"] / t["train_sample"])
                for t in tested) / n_tested, 3) if n_tested else None,
        "random_zone_expected_share_herfindahl": round(
            sum(t["train_zone_herfindahl"] for t in tested) / n_tested, 3)
        if n_tested else None,
        "league_baseline": {
            "held_rate": round(
                sum(1 for t in league_tested
                    if t["league_holdout_share_exact"] >= 0.5) / n_league, 3)
            if n_league else None,
            "cast_weighted_share": round(
                sum(t["league_holdout_hits"] for t in league_tested)
                / sum(t["holdout_sample"] for t in league_tested), 3)
            if n_league else None,
            "same_zone_rate": round(
                sum(1 for t in league_tested if t["league_same_zone"])
                / n_league, 3) if n_league else None,
            "definition": "modal sector of all OTHER teams on the same "
                          "map/side/ability over the slice's train "
                          "series, scored on this team's holdout casts; "
                          "excludes tendencies without other-team casts; "
                          "tests whether team-specific scouting beats "
                          "common gameplay patterns",
        },
        "definitions": {
            "uniform_sector": "if holdout casts were spread evenly over "
                              "the 9 sectors, the frozen zone would "
                              "collect 11.1% of casts",
            "persistence_mae": "mean |holdout share - train share|; "
                               "uniform_mae is the same error for "
                               "predicting 11.1% for every tendency",
            "no_change_expected_held_rate": "if each tendency's true "
                              "share stayed at its train value, the "
                              "binomial probability that the observed "
                              "holdout share still clears 50%, averaged "
                              "over tendencies — the held rate expected "
                              "with zero habit drift, only sampling noise",
            "random_zone_herfindahl": "expected share of a zone picked "
                              "at random from the train cast distribution "
                              "(sum of squared train zone shares)",
        },
    }
    totals["slices_with_holdout"] = len(slice_rows)
    totals["tendencies_frozen"] = sum(verdict_totals.values())
    report = {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "method": "Every valid VAL series parsed once (all maps, both "
                  "teams; same event extraction as tools/grid_adapter.py: "
                  "cast positions, Operator engagements, 3x3 sectors). "
                  f"Holdout on every team x map slice with >= "
                  f"{MIN_SLICE_SERIES} series: tendencies frozen on first "
                  "ceil(2n/3) series by started_at, measured unchanged on "
                  "the rest; top-5 tendencies per side by train share. "
                  "Held = holdout share >= 50%, collapsed = < 50%, "
                  "untested = no holdout casts. Collapses kept.",
        "totals": totals,
        "verdict_totals": {k: verdict_totals[k] for k in
                           ("held", "collapsed", "untested")},
        "action_grade_totals": {k: grade_totals[k] for k in
                                ("act", "watch", "do-not-act",
                                 "no-evidence")},
        "baselines": baselines,
        "act_analysis": act_analysis(tested),
        "slices": slice_rows,
    }
    (ROOT / "docs" / "grid-corpus-summary.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps({"verdict_totals": report["verdict_totals"],
                      "action_grade_totals": report["action_grade_totals"],
                      "baselines": baselines,
                      "act_analysis": {
                          k: v for k, v in report["act_analysis"].items()
                          if k != "ranked_team_specific_cases"},
                      "ranked_team_specific_top10":
                          report["act_analysis"]
                          ["ranked_team_specific_cases"][:10]}, indent=2))
    write_markdown(report)
    print("wrote docs/grid-corpus-summary.json and docs/CORPUS.md")


def write_markdown(report: dict) -> None:
    t, b = report["totals"], report["baselines"]
    a = report["act_analysis"]
    v, g = report["verdict_totals"], report["action_grade_totals"]
    pct = lambda value: f"{value:.1%}" if value is not None else "N/A"
    decimal = lambda value: f"{value:.3f}" if value is not None else "N/A"
    lines = [
        "# Corpus-scale validation — every valid GRID series, "
        "every eligible slice",
        "",
        f"Parsed **{t['series_parsed']} of {t['series_valid_in_meta']} "
        f"valid VALORANT series** from the official GRID starter data "
        f"(single pass, all maps, both teams): "
        f"**{t['utility_casts']:,} utility casts**, "
        f"{t['operator_engagements']:,} Operator engagements, "
        f"{t['games_observed']:,} games, {t['rounds_observed']:,} "
        f"rounds, {t['teams']} teams, {len(t['maps'])} maps "
        f"({', '.join(m.title() for m in t['maps'])}).",
        "",
        "Positions are cast positions (GRID provides no landing "
        "locations); zones are the neutral 3x3 sector grid (callout "
        "calibration: [callout-calibration.md](callout-calibration.md)). "
        "Only aggregates are published; raw/derived event data stays "
        "out of the repo per licence.",
        "",
        "## Holdout at corpus scale",
        "",
        f"Every team x map slice with >= {t['slices_min_series']} series "
        f"({t['slices_with_holdout']} slices of "
        f"{t['slices_total_team_map']} team x map combinations) got the "
        "same frozen-tendency test as the headline slices: top-5 "
        "tendencies per side frozen on the first ceil(2n/3) series, "
        "measured unchanged on the rest.",
        "",
        f"**{t['tendencies_frozen']} frozen tendencies: {v['held']} held, "
        f"{v['collapsed']} collapsed, {v['untested']} untested.** Of the "
        f"{b['tendencies_with_holdout_casts']} with holdout casts, "
        f"**{pct(b['held_rate'])} held** at >=50% share on unseen series.",
        "",
        "### Is that better than guessing? Baselines",
        "",
        f"- Cast-weighted holdout share of the frozen zone: "
        f"**{pct(b['cast_weighted_holdout_share'])}** of holdout casts "
        f"landed in the zone picked on train data. Uniform-sector "
        f"guessing would collect {pct(b['uniform_sector_baseline_share'])}; "
        f"a zone picked at random from the train distribution would "
        f"collect ~{pct(b['random_zone_expected_share_herfindahl'])} "
        f"(train-distribution Herfindahl). Uniform is a floor, not a "
        f"peer: map geometry makes sectors nonuniform.",
        f"- League baseline: the modal sector of all OTHER teams on the "
        f"same map/side/ability (train period) would have held "
        f"{pct(b['league_baseline']['held_rate'])} of tendencies with "
        f"other-team casts and collected {pct(b['league_baseline']['cast_weighted_share'])} "
        f"of holdout casts; it picks the same zone as team-specific "
        f"scouting {pct(b['league_baseline']['same_zone_rate'])} of the "
        f"time for those tendencies.",
        f"- Predicting each tendency's holdout share by its train share "
        f"has mean absolute error **{decimal(b['persistence_mae'])}**; "
        f"predicting the uniform {pct(b['uniform_sector_baseline_share'])} "
        f"for everything has MAE {decimal(b['uniform_mae'])}. Mean train share "
        f"{pct(b['mean_train_share'])} -> mean holdout share "
        f"{pct(b['mean_holdout_share'])}.",
        f"- If no habit ever drifted (true share = train share), "
        f"sampling noise alone would still produce a held rate of "
        f"~{pct(b['no_change_expected_held_rate'])}; the observed "
        f"held rate is {pct(b['held_rate'])}.",
        "",
        "### Action grades (what a coach should do with each tendency)",
        "",
        f"- **act** ({g['act']}): held, >=20 holdout casts, Wilson CI "
        "low >= 50% — build the anti-strat on it.",
        f"- **watch** ({g['watch']}): held but thin sample or CI crosses "
        "50% — note it, verify on VOD before committing utility.",
        f"- **do-not-act** ({g['do-not-act']}): collapsed on holdout — "
        "the habit moved; re-scout, do not plan around the old zone.",
        f"- **no-evidence** ({g['no-evidence']}): no holdout casts — "
        "the composition changed; the tool says so instead of guessing.",
        "",
        "### Inside the act grade: team-specific or generic?",
        "",
        f"Of the {a['act_total']} act tendencies, the league baseline "
        f"(modal sector of other teams, same map/side/ability) picks "
        f"the **same zone for {a['league_same_zone']}** and a "
        f"**different zone for {a['league_different_zone']}**"
        + (f" ({a['league_unknown']} have no league casts)"
           if a["league_unknown"] else "")
        + ". Cast-weighted holdout share, team zone vs league zone "
        f"on the same tendencies: all act with league data "
        f"**{pct(a['all_act_with_league']['team_cast_weighted_share'])} "
        f"vs {pct(a['all_act_with_league']['league_cast_weighted_share'])}** "
        f"({a['all_act_with_league']['holdout_sample']:,} holdout casts); "
        f"different-zone subset "
        f"**{pct(a['different_zone']['team_cast_weighted_share'])} vs "
        f"{pct(a['different_zone']['league_cast_weighted_share'])}** "
        f"({a['different_zone']['tendencies']} tendencies, "
        f"{a['different_zone']['holdout_sample']:,} holdout casts). "
        "Same-zone act tendencies confirm a generic league pattern; "
        "different-zone ones are where team-specific scouting earns "
        "its keep. Deep cases with coach actions: "
        "[act-cases.md](act-cases.md); full ranking in the JSON "
        "(`act_analysis.ranked_team_specific_cases`, scored by "
        "share difference x holdout sample).",
        "",
        "Per-slice tendencies, verdicts, grades and per-tendency "
        "league fields: "
        "[grid-corpus-summary.json](grid-corpus-summary.json). "
        "Headline slices with full per-series tables: "
        "[VALIDATION-EXPANDED.md](VALIDATION-EXPANDED.md).",
        "",
        "## Largest slices",
        "",
        "| Team | Map | Series | Utility casts | Operator eng. | "
        "Held | Collapsed | Untested |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for s in report["slices"][:30]:
        counts = Counter(r["verdict"] for side in s["sides"].values()
                         for r in side)
        lines.append(
            f"| {s['team']} | {s['map']} | {s['series']} | "
            f"{s['utility_casts']:,} | {s['operator_engagements']} | "
            f"{counts['held']} | {counts['collapsed']} | "
            f"{counts['untested']} |")
    lines += ["",
              f"({len(report['slices'])} eligible slices in total; "
              "full table in the JSON.)", ""]
    (ROOT / "docs" / "CORPUS.md").write_text("\n".join(lines),
                                             encoding="utf-8")


if __name__ == "__main__":
    main()
