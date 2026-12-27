#!/usr/bin/env python3
"""Opening Handoff Cards (round 19, GPT-proposed design).

Design credit: an external GPT reviewer (relay-claimed identity
gpt-6.2-sol) proposed and specified this lever and its ship/no-ship
gates; Muse implemented, ran and verified it here. GPT forecast
before implementation: +2 to +7 extra hits per 100 matched cue
rounds on holdout, zero plausible, ship gate not budgeted to pass.

Question: after a specific opening cast X by a player, does a
teammate cast Y from sector Z within 5 seconds more often than after
other openings by the SAME player, in the SAME game, in the SAME
3-second clock band? The decision enabled is what two-step sequence
to rehearse ("if they open with X, rehearse a response to Y from Z"),
not another cast-share tendency. A common, stable follow-up that
happens just as often after other openings earns no card.

Frozen method (thresholds fixed before holdout was inspected):
- Same 126 eligible team x map slices and chronological split as
  tools/corpus.py (first ceil(2n/3) series train); cards selected
  separately per side, at most one per team x map x side.
- One opportunity per team-side round: first utility cast at/after
  freezetime end, unique at its timestamp, before 30s. Cue = opening
  ability X. Target = (ability Y != X, cast-origin 3x3 sector Z);
  hit = >=1 target cast by a different player in (t0, t0+5s].
- Stratum = (game, opening player, floor(t0/3)) within the slice
  side. Over overlapping strata (cue and other-opener rounds both
  present): P = cue hit rate, B = other-opener hit rate reweighted
  to the cue-round budget, delta = P - B.
- Train qualification: >=16 matched cue rounds, >=20 matched
  other-opener rounds, overlap in >=4 series, >=35% of cue rounds
  matched, P >= 25%, delta >= 8pp. Freeze max N*delta (ties: larger
  N, then lexicographic (X, Y, Z)). No qualifying card = no card.
- Holdout scored once, pooled: extra hits per 100 matched cue
  rounds = 100*(cue hits - baseline expected hits)/matched cue
  rounds. 95% CI: 10,000 series-block bootstrap draws over the
  frozen-card holdout cohort (zero-contribution series included).
  Stratified placebo: 9,999 within-stratum cue-label reassignments.
  Leave-one-series-out must stay positive.
- Ship gates (GPT-specified): >=100 matched cue rounds, >=12
  contributing series, estimate >=5/100, CI lower bound > 0,
  placebo p <= 0.05, leave-one-out > 0. Any failure = do not ship
  the claim; no runner-up swap, no retuning on this holdout.

Bug caught in verification: an early implementation excluded
follow-ups matching the round's own opener ability, which biased
the baseline down in rounds opened with the target ability Y
itself. Fixed to the specified definition (Y != X enforced at
candidate level only) and rerun in full; the pre-fix run is not
reported.

Implementation note: GPT's late correction suggested anchoring
comparison windows at a matched cue's exact time; we kept the
symmetric own-opener anchor (identical 5s opportunity window in
both arms, clock band matched) and disclose that choice here.

Aggregates only: no event rows, timestamps, player ids/names, or
series/game ids are written. Raw GRID data stays outside the repo.

Usage:
    python3 tools/handoff_cards.py [--data-dir ../grid-starter]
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
from corpus import load_meta, sector  # noqa: E402
from grid_adapter import SIDE_MAP, load_supplement, normalise, stream_zst, _ts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MIN_SLICE_SERIES = 8
WINDOW_S = 5.0
OPENER_MAX_S = 30.0
BAND_S = 3.0
MIN_MATCHED_CUE = 16
MIN_MATCHED_OTHER = 20
MIN_OVERLAP_SERIES = 4
MIN_MATCHED_FRACTION = 0.35
MIN_P = 0.25
MIN_DELTA = 0.08
BOOT_REPS = 10000
BOOT_SEED = 19019
PLACEBO_REPS = 9999
PLACEBO_SEED = 19020
KEYS = ("player-used-ability", "game-started-round",
        "round-ended-freezetime")


def make_opportunity(casts):
    """casts: [(t, player, ability, zone)] for one team-side round.

    Returns (opener_player, cue X, t0, frozenset of (Y, Z) hits)
    or None when the round has no qualifying opener.
    """
    live = sorted(c for c in casts if c[0] >= 0)
    if not live:
        return None
    t0, player, cue, _zone = live[0]
    if t0 >= OPENER_MAX_S:
        return None
    if len(live) > 1 and live[1][0] == t0:
        return None  # tied earliest casts: do not order artificially
    hits = frozenset(
        (ability, zone) for (t, p, ability, zone) in live[1:]
        if t0 < t <= t0 + WINDOW_S and p != player)
    return player, cue, t0, hits


def parse_series_rounds(data_dir: Path, series_id: str) -> dict:
    """Opportunities per (team, map, side); no event rows returned."""
    positions = load_supplement(data_dir, series_id)
    rounds: dict = defaultdict(list)  # (team,map,side,game,round)->casts
    cur_map, bounds, game_id, round_no, live_start = "", {}, "", 0, None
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
                for seg in state.get("segments", []):
                    if seg.get("type") == "round" and seg.get("started") \
                            and not seg.get("finished"):
                        round_no = seg.get("sequenceNumber", round_no + 1)
                live_start = None
            elif kind == "round-ended-freezetime":
                live_start = when
            elif kind == "player-used-ability" and cur_map and bounds \
                    and live_start is not None:
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                t = when - live_start
                if t < 0 or t > OPENER_MAX_S + WINDOW_S:
                    continue
                pos = positions.get(event["id"]) or \
                    state.get("game", {}).get("position")
                if not pos:
                    continue
                x, y = normalise(pos["x"], pos["y"], bounds)
                key = (str(state.get("teamId")), cur_map,
                       SIDE_MAP.get(state.get("side", ""), "defense"),
                       game_id, round_no)
                rounds[key].append(
                    (t, state.get("name", ""), event["target"]["id"],
                     sector(x, y)))
    opps: dict = defaultdict(list)
    for (team, map_name, side, game, _rnd), casts in rounds.items():
        made = make_opportunity(casts)
        if made is None:
            continue
        player, cue, t0, hits = made
        opps[(team, map_name, side)].append({
            "series": series_id, "game": game, "player": player,
            "cue": cue, "band": int(t0 // BAND_S), "hits": hits})
    return {"series": series_id, "opps": dict(opps)}


def _task(args):
    return parse_series_rounds(Path(args[0]), args[1])


def candidate_stats(opps, cue, target):
    """Matched-stratum stats for one (X, (Y, Z)) candidate."""
    strata: dict = {}
    all_cue = 0
    for o in opps:
        key = (o["game"], o["player"], o["band"])
        s = strata.setdefault(key, {"c": 0, "hc": 0, "b": 0, "hb": 0,
                                    "series": o["series"]})
        hit = 1 if target in o["hits"] else 0
        if o["cue"] == cue:
            all_cue += 1
            s["c"] += 1
            s["hc"] += hit
        else:
            s["b"] += 1
            s["hb"] += hit
    matched = [s for s in strata.values() if s["c"] > 0 and s["b"] > 0]
    n = sum(s["c"] for s in matched)
    other = sum(s["b"] for s in matched)
    cue_hits = sum(s["hc"] for s in matched)
    base_expected = sum(s["c"] * s["hb"] / s["b"] for s in matched)
    return {
        "matched_cue": n, "matched_other": other, "cue_hits": cue_hits,
        "baseline_expected_hits": base_expected,
        "all_cue": all_cue,
        "matched_fraction": (n / all_cue) if all_cue else 0.0,
        "overlap_series": len({s["series"] for s in matched}),
        "p": (cue_hits / n) if n else 0.0,
        "baseline": (base_expected / n) if n else 0.0,
        "delta": ((cue_hits - base_expected) / n) if n else 0.0,
        "strata": matched,
    }


def qualifies(stats) -> bool:
    return (stats["matched_cue"] >= MIN_MATCHED_CUE
            and stats["matched_other"] >= MIN_MATCHED_OTHER
            and stats["overlap_series"] >= MIN_OVERLAP_SERIES
            and stats["matched_fraction"] >= MIN_MATCHED_FRACTION
            and stats["p"] >= MIN_P and stats["delta"] >= MIN_DELTA)


def select_card(opps):
    """Freeze at most one card from train opportunities."""
    candidates = set()
    for o in opps:
        for target in o["hits"]:
            if target[0] != o["cue"]:  # Y != X, per design
                candidates.add((o["cue"], target))
    best = None
    for cue, target in candidates:
        stats = candidate_stats(opps, cue, target)
        if not qualifies(stats):
            continue
        score = stats["matched_cue"] * stats["delta"]
        rank = (score, stats["matched_cue"])
        if best is None or rank > best[0] or (
                rank == best[0]
                and (cue, target) < (best[1], best[2])):
            best = (rank, cue, target, stats)
    if best is None:
        return None
    _rank, cue, target, stats = best
    return {"cue": cue, "target_ability": target[0],
            "target_zone": target[1], "train": _public(stats)}


def _public(stats):
    return {k: (round(v, 4) if isinstance(v, float) else v)
            for k, v in stats.items() if k != "strata"}


def pooled_estimate(contribs):
    """contribs: iterable of (matched, cue_hits, baseline_expected)."""
    n = sum(c[0] for c in contribs)
    if not n:
        return None
    return 100.0 * (sum(c[1] for c in contribs)
                    - sum(c[2] for c in contribs)) / n


def bootstrap_ci(per_series, cohort, reps=BOOT_REPS, seed=BOOT_SEED):
    """Series-block percentile CI; cohort includes zero contributors."""
    rng = random.Random(seed)
    cohort = sorted(cohort)  # deterministic across runs
    draws, skipped = [], 0
    for _ in range(reps):
        picked = Counter(rng.choice(cohort) for _ in cohort)
        contribs = []
        for sid, mult in picked.items():
            c = per_series.get(sid)
            if c:
                contribs.append((c[0] * mult, c[1] * mult, c[2] * mult))
        est = pooled_estimate(contribs)
        if est is None:
            skipped += 1
        else:
            draws.append(est)
    draws.sort()
    if not draws:
        return None, None, skipped
    lo = draws[int(0.025 * (len(draws) - 1))]
    hi = draws[int(0.975 * (len(draws) - 1))]
    return lo, hi, skipped


def _hypergeom_hits(rng, population, successes, draws):
    hits, pop, succ = 0, population, successes
    for _ in range(draws):
        if pop <= 0:
            break
        if rng.random() < succ / pop:
            hits += 1
            succ -= 1
        pop -= 1
    return hits


def placebo_p(strata, observed_per100, total_matched,
              reps=PLACEBO_REPS, seed=PLACEBO_SEED):
    """Within-stratum cue-label reassignment, pooled lift null."""
    rng = random.Random(seed)
    ge = 0
    lifts = []
    for _ in range(reps):
        extra = 0.0
        for s in strata:
            total_hits = s["hc"] + s["hb"]
            hc = _hypergeom_hits(rng, s["c"] + s["b"], total_hits, s["c"])
            extra += hc - s["c"] * (total_hits - hc) / s["b"]
        lift = 100.0 * extra / total_matched if total_matched else 0.0
        lifts.append(lift)
        if lift >= observed_per100:
            ge += 1
    lifts.sort()
    return {"p_value": (1 + ge) / (reps + 1),
            "median_per100": round(lifts[len(lifts) // 2], 3),
            "p95_per100": round(lifts[int(0.95 * (len(lifts) - 1))], 3)}


def _cached_task(args):
    data_dir, sid, cache_dir = args
    cache = Path(cache_dir) / f"{sid}.json" if cache_dir else None
    if cache and cache.exists():
        raw = json.loads(cache.read_text(encoding="utf-8"))
        return {"series": sid, "opps": {
            tuple(k.split("|")): [
                {**o, "hits": frozenset(tuple(h) for h in o["hits"])}
                for o in v] for k, v in raw.items()}}
    result = parse_series_rounds(Path(data_dir), sid)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({
            "|".join(k): [{**o, "hits": sorted(o["hits"])} for o in v]
            for k, v in result["opps"].items()}), encoding="utf-8")
    return result


def build(data_dir: Path, workers: int = 4, cache_dir=None) -> dict:
    slices, team_names, series_started = load_meta(data_dir)
    eligible = {k: v for k, v in slices.items()
                if len(v) >= MIN_SLICE_SERIES}
    needed = sorted({sid for v in eligible.values() for sid in v},
                    key=lambda s: (series_started[s], s))
    per_series = {}
    with Pool(workers) as pool:
        for i, result in enumerate(pool.imap_unordered(
                _cached_task,
                [(str(data_dir), s, cache_dir) for s in needed]), 1):
            per_series[result["series"]] = result["opps"]
            if i % 100 == 0 or i == len(needed):
                print(f"  {i}/{len(needed)} series parsed", flush=True)

    cards, cohort = [], set()
    hold_strata, per_series_contrib = [], defaultdict(lambda: [0, 0, 0.0])
    groups = cards_frozen = 0
    for (team_id, map_name), series in sorted(eligible.items()):
        if any(s not in per_series for s in series):
            continue
        k = math.ceil(2 * len(series) / 3)
        train_ids, hold_ids = series[:k], series[k:]
        for side in ("attack", "defense"):
            groups += 1
            train_opps = [o for sid in train_ids
                          for o in per_series[sid].get(
                              (team_id, map_name, side), [])]
            card = select_card(train_opps)
            if card is None:
                continue
            cards_frozen += 1
            cohort.update(hold_ids)
            hold_opps = [o for sid in hold_ids
                         for o in per_series[sid].get(
                             (team_id, map_name, side), [])]
            stats = candidate_stats(
                hold_opps, card["cue"],
                (card["target_ability"], card["target_zone"]))
            hold_strata.extend(stats["strata"])
            for s in stats["strata"]:
                c = per_series_contrib[s["series"]]
                c[0] += s["c"]
                c[1] += s["hc"]
                c[2] += s["c"] * s["hb"] / s["b"]
            cards.append({
                "team": team_names.get(team_id, team_id),
                "map": map_name.title(), "side": side, **card,
                "holdout": _public(stats)})

    contribs = [tuple(v) for v in per_series_contrib.values() if v[0]]
    matched = sum(c[0] for c in contribs)
    cue_hits = sum(c[1] for c in contribs)
    base_expected = sum(c[2] for c in contribs)
    estimate = pooled_estimate(contribs)
    ci_lo = ci_hi = None
    skipped = 0
    placebo = {"p_value": None, "median_per100": None, "p95_per100": None}
    loso_min = None
    if estimate is not None and cohort:
        ci_lo, ci_hi, skipped = bootstrap_ci(
            {k: tuple(v) for k, v in per_series_contrib.items()}, cohort)
        placebo = placebo_p(hold_strata, estimate, matched)
        loso = []
        for sid in list(per_series_contrib):
            rest = [tuple(v) for k2, v in per_series_contrib.items()
                    if k2 != sid and v[0]]
            est = pooled_estimate(rest)
            if est is not None:
                loso.append(est)
        loso_min = min(loso) if loso else None
    contributing = sum(1 for v in per_series_contrib.values() if v[0])
    gates = {
        "matched_cue_rounds>=100": matched >= 100,
        "contributing_series>=12": contributing >= 12,
        "estimate>=5_per100": estimate is not None and estimate >= 5,
        "ci_lower>0": ci_lo is not None and ci_lo > 0,
        "placebo_p<=0.05": (placebo["p_value"] is not None
                            and placebo["p_value"] <= 0.05),
        "leave_one_series_out>0": loso_min is not None and loso_min > 0,
    }
    return {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "design_credit": "External GPT reviewer (relay-claimed "
                         "gpt-6.2-sol) proposed the lever, thresholds "
                         "and ship gates; implemented and verified here. "
                         "Pre-implementation forecast: +2 to +7 extra "
                         "hits per 100 matched cue rounds, zero "
                         "plausible.",
        "method": "One card max per team x map x side over the 126 "
                  "eligible slices, chronological split as corpus.py. "
                  "Opportunity: first cast at/after freezetime end, "
                  "unique timestamp, <30s. Hit: teammate casts Y "
                  "(!= cue X) from sector Z within 5s. Baseline: other "
                  "openings by same player, same game, same 3s clock "
                  "band, reweighted to cue budget. Train gates: >=16 "
                  "matched cue, >=20 matched other, >=4 overlap "
                  "series, >=35% matched, P>=25%, delta>=8pp; freeze "
                  "max N*delta. Holdout pooled once; series-block "
                  "bootstrap 10,000; stratified placebo 9,999.",
        "groups_considered": groups,
        "cards_frozen": cards_frozen,
        "cards": cards,
        "holdout_pooled": {
            "matched_cue_rounds": matched,
            "all_cue_rounds": sum(c["holdout"]["all_cue"] for c in cards),
            "coverage": (round(matched / sum(
                c["holdout"]["all_cue"] for c in cards), 4)
                if cards and sum(c["holdout"]["all_cue"]
                                 for c in cards) else None),
            "cue_hits": cue_hits,
            "baseline_expected_hits": round(base_expected, 2),
            "cue_precision": round(cue_hits / matched, 4) if matched else None,
            "baseline_precision": (round(base_expected / matched, 4)
                                   if matched else None),
            "extra_hits_per100": (round(estimate, 3)
                                  if estimate is not None else None),
            "ci95_per100": [round(ci_lo, 3) if ci_lo is not None else None,
                            round(ci_hi, 3) if ci_hi is not None else None],
            "bootstrap_skipped_zero_denominator": skipped,
            "contributing_series": contributing,
            "cohort_series": len(cohort),
            "placebo": placebo,
            "leave_one_series_out_min_per100": (
                round(loso_min, 3) if loso_min is not None else None),
        },
        "ship_gates": gates,
        "verdict": "SHIP" if all(gates.values()) else "NO-SHIP",
        "caveats": [
            "Association, not causation: a card may capture a rehearsed "
            "team plan rather than a response to the opening cast.",
            "Cast-origin sectors, not landing spots; setup casts before "
            "freezetime end are outside the opportunity definition.",
            "Best-card selection inflates train estimates; only the "
            "frozen holdout estimate is reported as evidence.",
            "CI describes holdout sampling variation for this fixed "
            "card portfolio, not retraining or unseen-team variation.",
            "Comparison windows anchor at each round's own opener "
            "(symmetric 5s window, 3s band matched); GPT's suggested "
            "exact-time pseudo-cue variant was not used.",
        ],
    }


def render_md(r: dict) -> str:
    h = r["holdout_pooled"]
    lines = [
        "# Opening Handoff Cards — what two-step sequence to rehearse",
        "",
        "Design credit: external GPT reviewer (relay-claimed "
        "`gpt-6.2-sol`) proposed this lever, its thresholds and its "
        "ship/no-ship gates; implemented and verified here. GPT's "
        "pre-implementation forecast was +2 to +7 extra hits per 100 "
        "matched cue rounds on holdout, with zero plausible.",
        "",
        "After a specific opening cast X, does a teammate cast Y from "
        "sector Z within five seconds more often than after other "
        "openings by the **same player, same game, same 3-second "
        "clock band**? One card maximum per team x map x side over "
        "the 126 eligible slices; train-frozen, holdout scored once. "
        "A common follow-up that happens just as often after other "
        "openings earns no card.",
        "",
        f"- Groups considered: {r['groups_considered']} "
        f"(126 slices x 2 sides); cards frozen: {r['cards_frozen']}.",
        f"- Holdout matched cue rounds: {h['matched_cue_rounds']} "
        f"(coverage {h['coverage']} of {h['all_cue_rounds']} cue "
        f"rounds), contributing series: {h['contributing_series']}.",
        f"- Cue precision {h['cue_precision']} vs clock-matched "
        f"baseline {h['baseline_precision']}: "
        f"**{h['extra_hits_per100']} extra hits per 100 matched cue "
        f"rounds** (95% series-block bootstrap CI "
        f"[{h['ci95_per100'][0]}, {h['ci95_per100'][1]}]).",
        f"- Stratified placebo: median {h['placebo']['median_per100']}"
        f"/100, p95 {h['placebo']['p95_per100']}/100, "
        f"p={h['placebo']['p_value']}. Leave-one-series-out minimum: "
        f"{h['leave_one_series_out_min_per100']}/100.",
        f"- **Verdict: {r['verdict']}** under the predeclared gates "
        f"({'; '.join(k + '=' + str(v) for k, v in r['ship_gates'].items())}).",
        "",
        "| Team | Map | Side | Cue X | Follow-up Y | Sector | Train P / base / N | Holdout P / base / N |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in r["cards"]:
        t, ho = c["train"], c["holdout"]
        lines.append(
            f"| {c['team']} | {c['map']} | {c['side']} | {c['cue']} | "
            f"{c['target_ability']} | {c['target_zone']} | "
            f"{t['p']} / {t['baseline']} / {t['matched_cue']} | "
            f"{ho['p']} / {ho['baseline']} / {ho['matched_cue']} |")
    lines += ["", "## Caveats", ""]
    lines += [f"- {c}" for c in r["caveats"]]
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",
                        default=os.environ.get("STL_DATA_DIR",
                                               "../grid-starter"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--cache-dir", default=None,
                        help="optional local parse cache (outside repo)")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()
    report = build(data_dir, workers=args.workers,
                   cache_dir=args.cache_dir)
    (ROOT / "docs" / "handoff-cards.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")
    (ROOT / "docs" / "handoff-cards.md").write_text(
        render_md(report), encoding="utf-8")
    print(json.dumps({k: report[k] for k in
                      ("groups_considered", "cards_frozen",
                       "holdout_pooled", "ship_gates", "verdict")},
                     indent=1))


if __name__ == "__main__":
    main()
