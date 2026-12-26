#!/usr/bin/env python3
"""Conditional-deviation validation for Skyline Scout (aggregates only).

Question: does conditioning on match context make a team's deviation
from the league baseline stronger than the unconditional tendency?

Predeclared design (fixed before any conditional outcome was computed;
all four families are reported, including negative results):

- Same frozen/holdout frame as tools/corpus.py: every team x map slice
  with >= 8 series, tendencies frozen on the first ceil(2n/3) series by
  started_at, top-5 abilities per side by unconditional train share.
  Attack/defense is already a conditioning dimension of that frame, so
  it is not re-tested as a new family.
- Four condition families, buckets fixed a priori:
    round_phase : setup (cast before freezetime ended) /
                  early (0-20s after) / mid (20-50s) / late (>50s)
    score_state : leading / tied / trailing, from the score at the
                  start of the cast's round (game-started-round state)
    half        : first (rounds 1-12) / second (13-24) /
                  overtime (25+)
    pistol_cycle: pistol (rounds 1, 13) / post_pistol (2, 14) /
                  rest (all other rounds, incl. overtime)
- For each frozen tendency (slice x side x ability) and bucket, the
  conditional team zone is the modal sector of the team's train casts
  in that bucket and the conditional league zone is the modal sector
  of OTHER teams' train casts in the same bucket (same map/side/
  ability, over the slice's train series — the corpus league
  definition, i.e. faced opponents). Both are scored on the team's
  holdout casts in that bucket.
- Primary metric per family: cast-weighted holdout share difference
  (team zone minus league zone) under conditioning, minus the same
  difference for the unconditional frozen zones scored on exactly the
  same holdout casts (paired "gain"). Positive gain = conditioning
  widened the team-vs-league gap on unseen series.
- Eligibility, fixed a priori: team train bucket >= 10 casts, league
  train bucket >= 10 casts, holdout bucket >= 5 casts. Coverage (the
  share of frozen-ability holdout casts that survive) is reported per
  family; excluded units are counted, never silently dropped.
- Casts after team-won-round (post-round, ~0.5%) are excluded from
  conditional buckets but kept in the unconditional freeze so the
  frozen set replicates the corpus exactly. Casts whose bucket is
  unknown for a family (e.g. no score state) are excluded from that
  family only and counted in coverage.
- Uncertainty: cluster bootstrap (2,000 resamples, fixed seed)
  resampling whole tendencies (slice x side x ability, all their
  buckets together), because casts within a tendency are not
  independent. Per-bucket numbers are descriptive; only the four
  family-level gains carry CIs, and with four families a marginal
  95% CI should be read cautiously (no cherry-picking: all reported).
- Modal-zone ties break alphabetically by sector name (deterministic;
  the corpus used insertion order, so exact-tie league zones can
  differ from the corpus on rare ties).

Licence: same rules as tools/corpus.py — raw/derived event data stays
outside the repo; only aggregate counters, shares and verdicts are
written (docs/conditional-deviation.json / .md).

Usage:
    python3 tools/conditional_deviation.py [--data-dir ../grid-starter]
                                           [--workers 4] [--limit N]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from corpus import (MIN_SLICE_SERIES, action_grade, load_meta,  # noqa: E402
                    modal_tendencies)
from grid_adapter import SIDE_MAP, load_supplement, normalise, stream_zst, _ts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KEYS = ("player-used-ability", "game-started-round",
        "round-ended-freezetime", "team-won-round")
# Sector grid cached once; loop identical to corpus.sector.
from analysis import zones_for as _zones_for  # noqa: E402
_SECTORS = _zones_for("Lotus")


def _sector(x, y):
    for zone in _SECTORS:
        if (zone["x"] <= x <= zone["x"] + zone["w"]
                and zone["y"] <= y <= zone["y"] + zone["h"]):
            return zone["name"]
    return "Open Ground"


_DATE_EPOCH: dict = {}


def _fast_ts(text: str) -> float:
    """Epoch seconds for GRID ISO timestamps (== grid_adapter._ts).

    Only differences within a round are used; the date part is cached
    so midnight rollover inside a series stays correct.
    """
    date, _, rest = text.partition("T")
    base = _DATE_EPOCH.get(date)
    if base is None:
        import datetime
        base = datetime.datetime.fromisoformat(
            date + "T00:00:00+00:00").timestamp()
        _DATE_EPOCH[date] = base
    rest = rest.rstrip("Z")
    hh, mm, ss = rest.split(":")
    return base + int(hh) * 3600 + int(mm) * 60 + float(ss)

MIN_TEAM_TRAIN = 10
MIN_LEAGUE_TRAIN = 10
MIN_HOLDOUT = 5
BOOTSTRAP_REPS = 2000
BOOTSTRAP_SEED = 20261227

# family -> (bucket order, definition). Bucket index into the joint
# counter key (team, map, side, ability, zone, phase, score, half,
# pistol) is FAMILY_KEY_INDEX below.
FAMILIES = {
    "round_phase": (["setup", "early", "mid", "late"],
                    "cast time relative to freezetime end: setup = "
                    "before it ended, early = 0-20s, mid = 20-50s, "
                    "late = >50s"),
    "score_state": (["leading", "tied", "trailing"],
                    "caster's team score minus opponent score at the "
                    "start of the cast's round"),
    "half": (["first", "second", "overtime"],
             "round number 1-12 / 13-24 / 25+"),
    "pistol_cycle": (["pistol", "post_pistol", "rest"],
                     "rounds 1,13 / rounds 2,14 / all other rounds "
                     "(overtime counts as rest)"),
}
FAMILY_KEY_INDEX = {"round_phase": 5, "score_state": 6, "half": 7,
                    "pistol_cycle": 8}


def phase_bucket(seconds_after_live, post_round: bool) -> str:
    """Round-phase bucket; None seconds = freezetime had not ended."""
    if post_round:
        return "post_round"
    if seconds_after_live is None:
        return "setup"
    if seconds_after_live <= 20:
        return "early"
    if seconds_after_live <= 50:
        return "mid"
    return "late"


def score_bucket(diff) -> str:
    if diff is None:
        return "unknown"
    if diff > 0:
        return "leading"
    if diff < 0:
        return "trailing"
    return "tied"


def half_bucket(round_no: int) -> str:
    if round_no < 1:
        return "unknown"
    if round_no <= 12:
        return "first"
    if round_no <= 24:
        return "second"
    return "overtime"


def pistol_bucket(round_no: int) -> str:
    if round_no < 1:
        return "unknown"
    if round_no in (1, 13):
        return "pistol"
    if round_no in (2, 14):
        return "post_pistol"
    return "rest"


def parse_series_cond(data_dir: Path, series_id: str) -> dict:
    """One pass over a series feed: joint conditional cast counters.

    util[(team_id, map, side, ability, zone, phase, score, half,
    pistol)] = casts. Event inclusion is identical to
    corpus.parse_series_all (supplement position preferred, cast
    positions only), so totals reconcile with the corpus.
    """
    positions = load_supplement(data_dir, series_id)
    util: Counter = Counter()
    cur_map = ""
    bounds: dict = {}
    round_no = 0
    live_start = None
    post_round = False
    scores: dict = {}  # team_id -> score at current round start
    feed = data_dir / "val" / f"events_{series_id}_grid.jsonl.zst"
    for line in stream_zst(feed):
        if not any(k in line for k in KEYS):
            continue
        envelope = json.loads(line)
        when = _fast_ts(envelope["occurredAt"])
        for event in envelope["events"]:
            kind = event["type"]
            if kind == "game-started-round":
                state = event["actor"].get("state", {})
                cur_map = state.get("map", {}).get("name", "")
                bounds = state.get("map", {}).get("bounds", {})
                for seg in state.get("segments", []):
                    if seg.get("type") == "round" and seg.get("started") \
                            and not seg.get("finished"):
                        round_no = seg.get("sequenceNumber", round_no + 1)
                scores = {str(t.get("id")): t.get("score")
                          for t in state.get("teams", [])}
                live_start = None
                post_round = False
            elif kind == "round-ended-freezetime":
                live_start = when
            elif kind == "team-won-round":
                post_round = True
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
                team_id = str(state.get("teamId"))
                own = scores.get(team_id)
                opp = [s for tid, s in scores.items() if tid != team_id]
                diff = own - opp[0] if own is not None and len(opp) == 1 \
                    and opp[0] is not None else None
                seconds = when - live_start if live_start is not None \
                    else None
                key = (team_id, cur_map,
                       SIDE_MAP.get(state.get("side", ""), "defense"),
                       event["target"]["id"], _sector(x, y),
                       phase_bucket(seconds, post_round),
                       score_bucket(diff), half_bucket(round_no),
                       pistol_bucket(round_no))
                util[key] += 1
    return {"series": series_id, "util": dict(util)}


def _task(args):
    data_dir, series_id = args
    return parse_series_cond(Path(data_dir), series_id)


def modal_zone(zone_counts: Counter):
    """Modal sector, alphabetical tie-break; None when empty."""
    if not zone_counts:
        return None
    return sorted(zone_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def summarize_units(units: list[dict]) -> dict:
    """Cast-weighted team-vs-league shares for a set of bucket units."""
    sample = sum(u["holdout_sample"] for u in units)
    def share(field):
        return round(sum(u[field] for u in units) / sample, 4) \
            if sample else None
    diff_zone = [u for u in units if u["team_zone"] != u["league_zone"]]
    dz_sample = sum(u["holdout_sample"] for u in diff_zone)
    out = {
        "units": len(units),
        "holdout_casts": sample,
        "team_share_conditional": share("team_hits"),
        "league_share_conditional": share("league_hits"),
        "team_share_unconditional": share("team_hits_unconditional"),
        "league_share_unconditional": share("league_hits_unconditional"),
        "different_zone_units": len(diff_zone),
        "different_zone_rate": round(len(diff_zone) / len(units), 4)
        if units else None,
        "different_zone_rate_unconditional": round(
            sum(1 for u in units
                if u["team_zone_unconditional"]
                != u["league_zone_unconditional"]) / len(units), 4)
        if units else None,
        "team_zone_changed_rate": round(
            sum(1 for u in units
                if u["team_zone"] != u["team_zone_unconditional"])
            / len(units), 4) if units else None,
        "league_zone_changed_rate": round(
            sum(1 for u in units
                if u["league_zone"] != u["league_zone_unconditional"])
            / len(units), 4) if units else None,
        "different_zone_subset": {
            "units": len(diff_zone),
            "holdout_casts": dz_sample,
            "team_share_conditional": round(
                sum(u["team_hits"] for u in diff_zone) / dz_sample, 4)
            if dz_sample else None,
            "league_share_conditional": round(
                sum(u["league_hits"] for u in diff_zone) / dz_sample, 4)
            if dz_sample else None,
        },
        "unit_gain_positive": sum(1 for u in units if u["gain_hits"] > 0),
        "unit_gain_zero": sum(1 for u in units if u["gain_hits"] == 0),
        "unit_gain_negative": sum(1 for u in units if u["gain_hits"] < 0),
    }
    if sample:
        out["difference_conditional"] = round(
            (sum(u["team_hits"] for u in units)
             - sum(u["league_hits"] for u in units)) / sample, 4)
        out["difference_unconditional"] = round(
            (sum(u["team_hits_unconditional"] for u in units)
             - sum(u["league_hits_unconditional"] for u in units))
            / sample, 4)
        out["gain"] = round(
            sum(u["gain_hits"] for u in units) / sample, 4)
    else:
        out["difference_conditional"] = None
        out["difference_unconditional"] = None
        out["gain"] = None
    return out


def bootstrap_gain_ci(units: list[dict], reps: int = BOOTSTRAP_REPS,
                      seed: int = BOOTSTRAP_SEED):
    """Cluster bootstrap CI for cast-weighted gain.

    Clusters are tendencies (team_id, map, side, ability); all bucket
    units of a tendency resample together. Returns (low, high) 95%
    percentile interval, or (None, None) with no clusters.
    """
    clusters: dict = defaultdict(lambda: [0, 0])  # gain_hits, sample
    for u in units:
        c = clusters[(u["team_id"], u["map"], u["side"], u["ability"])]
        c[0] += u["gain_hits"]
        c[1] += u["holdout_sample"]
    rows = list(clusters.values())
    if not rows:
        return (None, None)
    rng = random.Random(seed)
    gains = []
    for _ in range(reps):
        gain_hits = sample = 0
        for _ in range(len(rows)):
            g, s = rows[rng.randrange(len(rows))]
            gain_hits += g
            sample += s
        gains.append(gain_hits / sample)
    gains.sort()
    lo = gains[int(0.025 * reps)]
    hi = gains[min(reps - 1, int(0.975 * reps))]
    return (round(lo, 4), round(hi, 4))


def build_report(per_series: dict, slices: dict, team_names: dict) -> dict:
    """Pure aggregation: per-series counters -> conditional report."""
    total_casts = sum(sum(r["util"].values()) for r in per_series.values())
    bucket_coverage = {family: Counter() for family in FAMILIES}
    for r in per_series.values():
        for key, n in r["util"].items():
            for family, idx in FAMILY_KEY_INDEX.items():
                bucket_coverage[family][key[idx]] += n

    family_units: dict = {family: [] for family in FAMILIES}
    family_candidates: Counter = Counter()
    family_candidate_casts: Counter = Counter()
    family_excluded: dict = {family: Counter() for family in FAMILIES}
    frozen = held = collapsed = untested = 0
    act_total = act_same = act_different = act_unknown = 0
    slices_used = 0

    for (team_id, map_name), series in sorted(
            slices.items(), key=lambda kv: -len(kv[1])):
        if len(series) < MIN_SLICE_SERIES:
            continue
        if any(s not in per_series for s in series):
            continue
        slices_used += 1
        k = math.ceil(2 * len(series) / 3)
        train_ids, hold_ids = series[:k], series[k:]

        # Unconditional counters (all casts, corpus-identical) plus
        # per-family bucket counters (post-round excluded).
        team_train: dict = defaultdict(Counter)   # (side, ability) -> zone
        league_train: dict = defaultdict(Counter)
        team_hold: dict = defaultdict(Counter)
        bucket_team_train: dict = {f: defaultdict(Counter) for f in FAMILIES}
        bucket_league_train: dict = {f: defaultdict(Counter)
                                     for f in FAMILIES}
        bucket_team_hold: dict = {f: defaultdict(Counter) for f in FAMILIES}

        def absorb(ids, is_train):
            for sid in ids:
                for key, n in per_series[sid]["util"].items():
                    tid, m, side, ability, zone = key[:5]
                    if m != map_name:
                        continue
                    if is_train:
                        target = team_train if tid == team_id \
                            else league_train
                        target[(side, ability)][zone] += n
                    elif tid == team_id:
                        team_hold[(side, ability)][zone] += n
                    if key[5] == "post_round":
                        continue
                    for family, idx in FAMILY_KEY_INDEX.items():
                        bucket = key[idx]
                        if bucket not in FAMILIES[family][0]:
                            continue
                        cell = (side, ability, bucket)
                        if is_train:
                            bt = bucket_team_train[family] \
                                if tid == team_id \
                                else bucket_league_train[family]
                            bt[cell][zone] += n
                        elif tid == team_id:
                            bucket_team_hold[family][cell][zone] += n

        absorb(train_ids, True)
        absorb(hold_ids, False)

        for side in ("defense", "attack"):
            train_counts = Counter()
            for (sd, ability), zones in team_train.items():
                if sd == side:
                    for zone, n in zones.items():
                        train_counts[(ability, zone)] += n
            for t in modal_tendencies(train_counts):
                ability, zone = t["ability"], t["zone"]
                frozen += 1
                hold_zones = team_hold.get((side, ability), Counter())
                hold_sample = sum(hold_zones.values())
                hold_hits = hold_zones.get(zone, 0)
                verdict = ("untested" if not hold_sample else
                           "held" if hold_hits / hold_sample >= 0.5
                           else "collapsed")
                if verdict == "held":
                    held += 1
                elif verdict == "collapsed":
                    collapsed += 1
                else:
                    untested += 1
                league_zone_uncond = modal_zone(
                    league_train.get((side, ability), Counter()))
                if action_grade(verdict, hold_hits, hold_sample) == "act":
                    act_total += 1
                    if league_zone_uncond is None:
                        act_unknown += 1
                    elif league_zone_uncond == zone:
                        act_same += 1
                    else:
                        act_different += 1
                if league_zone_uncond is None:
                    continue  # no unconditional league zone to pair with
                for family, (buckets, _defn) in FAMILIES.items():
                    for bucket in buckets:
                        cell = (side, ability, bucket)
                        hold_bucket = bucket_team_hold[family].get(
                            cell, Counter())
                        hold_n = sum(hold_bucket.values())
                        if not hold_n:
                            continue
                        family_candidates[family] += 1
                        family_candidate_casts[family] += hold_n
                        team_bucket = bucket_team_train[family].get(
                            cell, Counter())
                        league_bucket = bucket_league_train[family].get(
                            cell, Counter())
                        team_n = sum(team_bucket.values())
                        league_n = sum(league_bucket.values())
                        if hold_n < MIN_HOLDOUT:
                            family_excluded[family]["holdout_below_min"] += 1
                            continue
                        if team_n < MIN_TEAM_TRAIN:
                            family_excluded[family]["team_train_below_min"] += 1
                            continue
                        if league_n < MIN_LEAGUE_TRAIN:
                            family_excluded[family][
                                "league_train_below_min"] += 1
                            continue
                        team_zone = modal_zone(team_bucket)
                        league_zone = modal_zone(league_bucket)
                        team_hits = hold_bucket.get(team_zone, 0)
                        league_hits = hold_bucket.get(league_zone, 0)
                        team_hits_uncond = hold_bucket.get(zone, 0)
                        league_hits_uncond = hold_bucket.get(
                            league_zone_uncond, 0)
                        family_units[family].append({
                            "team": team_names.get(team_id, team_id),
                            "team_id": team_id,
                            "map": map_name.title(),
                            "side": side,
                            "ability": ability,
                            "bucket": bucket,
                            "team_zone": team_zone,
                            "league_zone": league_zone,
                            "team_zone_unconditional": zone,
                            "league_zone_unconditional": league_zone_uncond,
                            "team_train_sample": team_n,
                            "league_train_sample": league_n,
                            "holdout_sample": hold_n,
                            "team_hits": team_hits,
                            "league_hits": league_hits,
                            "team_hits_unconditional": team_hits_uncond,
                            "league_hits_unconditional": league_hits_uncond,
                            "gain_hits": (team_hits - league_hits)
                            - (team_hits_uncond - league_hits_uncond),
                        })

    families = {}
    for family, (buckets, definition) in FAMILIES.items():
        units = sorted(family_units[family],
                       key=lambda u: (u["team"], u["map"], u["side"],
                                      u["ability"],
                                      buckets.index(u["bucket"])))
        summary = summarize_units(units)
        lo, hi = bootstrap_gain_ci(units)
        summary["gain_ci95_low"] = lo
        summary["gain_ci95_high"] = hi
        candidate_casts = family_candidate_casts[family]
        families[family] = {
            "definition": definition,
            "buckets": buckets,
            "candidate_units": family_candidates[family],
            "candidate_holdout_casts": candidate_casts,
            "excluded_units": dict(family_excluded[family]),
            "holdout_cast_coverage": round(
                summary["holdout_casts"] / candidate_casts, 4)
            if candidate_casts else None,
            "summary": summary,
            "by_bucket": {
                bucket: summarize_units(
                    [u for u in units if u["bucket"] == bucket])
                for bucket in buckets},
            "units": units,
        }

    return {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "question": "Does conditioning on match context widen the "
                    "team-zone vs league-zone holdout share gap beyond "
                    "the unconditional frozen tendency?",
        "predeclared": {
            "families": {f: {"buckets": b, "definition": d}
                         for f, (b, d) in FAMILIES.items()},
            "frame": "same as tools/corpus.py: slices >= "
                     f"{MIN_SLICE_SERIES} series, freeze first "
                     "ceil(2n/3) series, top-5 abilities per side; "
                     "attack/defense already conditioned in that frame",
            "eligibility": {"min_team_train_bucket": MIN_TEAM_TRAIN,
                            "min_league_train_bucket": MIN_LEAGUE_TRAIN,
                            "min_holdout_bucket": MIN_HOLDOUT},
            "primary_metric": "cast-weighted (team - league) holdout "
                              "share difference, conditional minus "
                              "unconditional on identical holdout casts",
            "uncertainty": f"cluster bootstrap over tendencies, "
                           f"{BOOTSTRAP_REPS} reps, seed {BOOTSTRAP_SEED}; "
                           "four families all reported, per-bucket "
                           "numbers descriptive only",
            "exclusions": "post-round casts excluded from conditional "
                          "buckets (kept in unconditional freeze); "
                          "unknown-bucket casts excluded per family",
        },
        "totals": {
            "series_parsed": len(per_series),
            "utility_casts": total_casts,
            "slices_used": slices_used,
            "tendencies_frozen": frozen,
            "verdicts": {"held": held, "collapsed": collapsed,
                         "untested": untested},
            "act_replication": {"act_total": act_total,
                                "league_same_zone": act_same,
                                "league_different_zone": act_different,
                                "league_unknown": act_unknown},
            "bucket_coverage_all_casts": {
                family: dict(sorted(counter.items()))
                for family, counter in bucket_coverage.items()},
        },
        "families": families,
    }


def write_markdown(report: dict) -> str:
    t = report["totals"]
    pct = lambda v: f"{v:.1%}" if v is not None else "N/A"  # noqa: E731
    pp = lambda v: f"{v * 100:+.2f}pp" if v is not None else "N/A"  # noqa: E731
    lines = [
        "# Conditional deviation — does context widen the "
        "team-vs-league gap?",
        "",
        "Question: the corpus act analysis found team-specific zones "
        "are rare unconditionally (most act tendencies share the "
        "league zone). Does conditioning on match context — round "
        "phase, score state, half, pistol cycle — make a team's "
        "deviation from the league baseline stronger on unseen "
        "series? Attack/defense is already conditioned in the corpus "
        "frame, so it is not re-tested here.",
        "",
        "## Predeclared design (fixed before computing outcomes)",
        "",
        f"- Same frame as [CORPUS.md](CORPUS.md): {t['slices_used']} "
        f"team x map slices with >= {MIN_SLICE_SERIES} series, "
        "tendencies frozen on the first ceil(2n/3) series, top-5 "
        "abilities per side "
        f"({t['tendencies_frozen']} frozen tendencies; "
        f"{t['utility_casts']:,} utility casts parsed, reconciling "
        "with the corpus total).",
        "- Four families, all reported including negative results: "
        + "; ".join(f"**{name}** ({definition})"
                    for name, (_b, definition) in FAMILIES.items())
        + ".",
        "- Per tendency x bucket: conditional team zone = modal sector "
        "of the team's train casts in the bucket; conditional league "
        "zone = modal sector of other teams' train casts in the same "
        "bucket (corpus league definition: faced opponents in the "
        "slice's train series). Both scored on the team's holdout "
        "casts in that bucket.",
        f"- Eligibility fixed a priori: team train bucket >= "
        f"{MIN_TEAM_TRAIN}, league train bucket >= {MIN_LEAGUE_TRAIN}, "
        f"holdout bucket >= {MIN_HOLDOUT} casts. Coverage is reported; "
        "excluded units are counted in the JSON.",
        "- Primary metric: cast-weighted (team − league) holdout share "
        "difference under conditioning **minus** the unconditional "
        "difference on exactly the same holdout casts (paired gain). "
        f"Uncertainty: cluster bootstrap over tendencies "
        f"({BOOTSTRAP_REPS:,} reps, seed {BOOTSTRAP_SEED}). "
        "Per-bucket rows are descriptive only; with four families, a "
        "marginal 95% CI is not conclusive on its own.",
        "- Post-round casts (after team-won-round) are excluded from "
        "conditional buckets but kept in the unconditional freeze; "
        "unknown-bucket casts are excluded per family. Modal ties "
        "break alphabetically (deterministic).",
        "",
        "## Headline: paired gain by family",
        "",
        "| Family | Units | Holdout casts | Coverage | Diff "
        "unconditional | Diff conditional | Gain | Gain 95% CI | "
        "Different-zone rate (cond vs uncond) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for family, fam in report["families"].items():
        s = fam["summary"]
        lines.append(
            f"| {family} | {s['units']:,} | {s['holdout_casts']:,} | "
            f"{pct(fam['holdout_cast_coverage'])} | "
            f"{pp(s['difference_unconditional'])} | "
            f"{pp(s['difference_conditional'])} | **{pp(s['gain'])}** | "
            f"[{pp(s['gain_ci95_low'])}, {pp(s['gain_ci95_high'])}] | "
            f"{pct(s['different_zone_rate'])} vs "
            f"{pct(s['different_zone_rate_unconditional'])} |")
    lines += ["", "Reading: gain > 0 means conditioning widened the "
              "team-vs-league gap on holdout casts; gain ≈ 0 or < 0 "
              "means the extra split bought nothing (or cost sample "
              "size) once both sides get the same conditioning. "
              "Different-zone rate rising without gain means zones "
              "diverge more often but not more accurately.", "",
              "## Interpretation (mechanism, not just the headline)",
              "",
              "Where gain is positive it comes mostly from the "
              "*league* side: the conditional team zone rarely moves "
              "(changed in "
              + ", ".join(
                  f"{name} {pct(fam['summary']['team_zone_changed_rate'])}"
                  for name, fam in report["families"].items())
              + " of units) and the team's own holdout share barely "
              "changes, while the conditional league zone moves more "
              "often and its holdout share falls — conditioning "
              "shrinks the league train bucket (faced opponents only), "
              "so its modal zone is estimated worse. The widened gap "
              "is therefore evidence that a *conditional league "
              "baseline* is weaker, not that the team became more "
              "predictable in absolute terms. Unit gains are also "
              "concentrated: most units gain exactly zero (zones "
              "unchanged) and a small minority carries the family "
              "total, which the cluster-bootstrap CI reflects. "
              "Families cover different eligible subsets "
              "(coverage column), so gains are not directly "
              "comparable across families. Buckets with no eligible "
              "units at the predeclared thresholds (e.g. overtime) "
              "are unsupported by this data at this sample size, "
              "not evidence of no effect.", ""]
    for family, fam in report["families"].items():
        s = fam["summary"]
        dz = s["different_zone_subset"]
        lines += [
            f"## {family}",
            "",
            f"{fam['definition']}. Candidate units "
            f"{fam['candidate_units']:,} "
            f"({fam['candidate_holdout_casts']:,} holdout casts); "
            f"eligible {s['units']:,} units / "
            f"{s['holdout_casts']:,} casts "
            f"(coverage {pct(fam['holdout_cast_coverage'])}); excluded "
            + (", ".join(f"{k} {v:,}" for k, v in
                         sorted(fam["excluded_units"].items()))
               or "none")
            + ".",
            "",
            f"Cast-weighted holdout shares: team "
            f"{pct(s['team_share_conditional'])} vs league "
            f"{pct(s['league_share_conditional'])} conditional; team "
            f"{pct(s['team_share_unconditional'])} vs league "
            f"{pct(s['league_share_unconditional'])} unconditional on "
            f"the same casts. Gain **{pp(s['gain'])}** "
            f"(95% CI [{pp(s['gain_ci95_low'])}, "
            f"{pp(s['gain_ci95_high'])}]); unit gains positive / zero "
            f"/ negative: {s['unit_gain_positive']:,} / "
            f"{s['unit_gain_zero']:,} / {s['unit_gain_negative']:,}. "
            f"Conditional team zone differs from the unconditional "
            f"zone in {pct(s['team_zone_changed_rate'])} of units; "
            f"league zone changes in "
            f"{pct(s['league_zone_changed_rate'])}.",
            "",
            f"Different-zone subset (conditional team zone != league "
            f"zone): {dz['units']:,} units, "
            f"{dz['holdout_casts']:,} casts, team "
            f"{pct(dz['team_share_conditional'])} vs league "
            f"{pct(dz['league_share_conditional'])}.",
            "",
            "| Bucket | Units | Holdout casts | Team share | League "
            "share | Diff cond | Diff uncond | Gain | Diff-zone rate |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for bucket in fam["buckets"]:
            b = fam["by_bucket"][bucket]
            lines.append(
                f"| {bucket} | {b['units']:,} | "
                f"{b['holdout_casts']:,} | "
                f"{pct(b['team_share_conditional'])} | "
                f"{pct(b['league_share_conditional'])} | "
                f"{pp(b['difference_conditional'])} | "
                f"{pp(b['difference_unconditional'])} | "
                f"{pp(b['gain'])} | {pct(b['different_zone_rate'])} |")
        lines.append("")
    act = t["act_replication"]
    lines += [
        "## Replication check and limitations",
        "",
        f"Unconditional freeze replicated inside this pipeline: "
        f"{t['tendencies_frozen']} tendencies "
        f"({t['verdicts']['held']} held / "
        f"{t['verdicts']['collapsed']} collapsed / "
        f"{t['verdicts']['untested']} untested); act grade "
        f"{act['act_total']} with league same-zone "
        f"{act['league_same_zone']}, different-zone "
        f"{act['league_different_zone']}, unknown "
        f"{act['league_unknown']} (compare docs/CORPUS.md; rare "
        "exact-tie league zones can differ by tie-break rule).",
        "",
        "- League baseline = faced opponents in the slice's train "
        "series (corpus definition), not every team in the league; "
        "conditioning shrinks that sample further, which the "
        "eligibility thresholds and coverage numbers make visible.",
        "- Positions are cast positions, not landing spots; zones are "
        "the neutral 3x3 sector grid. Score state is at round start, "
        "not at cast time within the round. Overtime rounds count as "
        "'rest' in pistol_cycle and swap sides each round.",
        "- Conditioning can only help if the conditional modal zone "
        "is estimated well enough on train data; the holdout scoring "
        "penalises overfitting automatically, so a null/negative gain "
        "is a real answer, not a pipeline failure.",
        "- Only aggregates are published; per-unit rows in "
        "[conditional-deviation.json](conditional-deviation.json) "
        "recompute every headline number. Reproduce with "
        "`python3 tools/conditional_deviation.py` against the local "
        "GRID starter clone.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",
                        default=os.environ.get("STL_DATA_DIR",
                                               "../grid-starter"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=0,
                        help="parse only the first N valid series "
                             "(feasibility check; writes nothing)")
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

    per_series: dict = {}
    with Pool(args.workers) as pool:
        for i, result in enumerate(pool.imap_unordered(
                _task, [(str(data_dir), s) for s in todo]), 1):
            per_series[result["series"]] = result
            if i % 100 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} series parsed", flush=True)

    report = build_report(per_series, slices, team_names)
    print(json.dumps(report["totals"], indent=2))
    for family, fam in report["families"].items():
        s = fam["summary"]
        print(f"{family}: units={s['units']} casts={s['holdout_casts']} "
              f"coverage={fam['holdout_cast_coverage']} "
              f"diff_uncond={s['difference_unconditional']} "
              f"diff_cond={s['difference_conditional']} "
              f"gain={s['gain']} CI=[{s['gain_ci95_low']},"
              f"{s['gain_ci95_high']}] "
              f"diff_zone={s['different_zone_rate']} vs "
              f"{s['different_zone_rate_unconditional']}")
    if args.limit:
        print("--limit feasibility run: nothing written")
        return
    (ROOT / "docs" / "conditional-deviation.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")
    (ROOT / "docs" / "conditional-deviation.md").write_text(
        write_markdown(report), encoding="utf-8")
    print("wrote docs/conditional-deviation.json and "
          "docs/conditional-deviation.md")


if __name__ == "__main__":
    main()
