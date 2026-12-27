#!/usr/bin/env python3
"""Opening Sector Recency (round 21, GPT-proposed design).

Design credit: external GPT reviewer (relay-claimed gpt-6.3-astra)
proposed this lever, thresholds and ship gates; implemented and
verified here. GPT forecast before implementation: 3,800-6,500
eligible targets, 160-220 series, 700-1,500 disagreements, lift
-1.0 to +2.5pp, 12% chance of passing all gates.

Question: does the ORDER of an opponent's recent opening utility
origins predict their next opening sector better than frequency
alone? Decision enabled: before each round, choose one sector to
prioritise for early information gathering, and whether to favour
the latest pattern over the most frequent recent pattern.

Frozen method (GPT spec, thresholds fixed before holdout scored):
- 126 eligible team x map slices (>=8 series), chronological split
  as corpus.py (first ceil(2n/3) series train, rest holdout).
- Unit team-map-round; regulation target rounds 5-12 and 17-24,
  history reset at each half and map. A round's label is the
  cast-origin sector of the team's earliest cast in [0,20)s after
  freezetime end; no cast, invalid sector, or simultaneous earliest
  casts spanning sectors = unknown.
- Eligible target: known label and >=3 known openings in the
  preceding four rounds (same half). Recency votes weight the four
  rounds 4,3,2,1 newest-to-oldest; baseline votes 1,1,1,1; unknowns
  ignored (weight lost, not shifted). Ties break identically by
  frozen team-map-side training sector frequency, then ascending
  sector name. Training frequencies use labelled regulation rounds
  (1-24) from the slice's train series; <30 labelled rounds for a
  team-map-side = uniform frequencies.
- Primary metric: pooled paired top-1 accuracy difference (pp) over
  every eligible holdout target, agreements included. Uncertainty:
  10,000 whole-series cluster bootstrap replicates (seed 4107,
  series resampled jointly across slices, cohort = series with >=1
  eligible target), percentile 95% CI. Placebo: 2,000 permutations
  (seed 4108) reordering opening labels including unknowns within
  each (series, game, team, half), rebuilding eligibility and both
  predictions with frozen tie frequencies; one-sided
  p = (1 + #null lifts >= observed) / 2001.
- Ship gates (GPT): >=2,000 eligible targets across >=100 distinct
  holdout series; >=500 prediction disagreements; lift >=3.0pp;
  bootstrap lower bound >0pp; placebo p <=0.01. Any failure =
  NO-SHIP, no retuning.

Aggregates only; raw GRID data stays outside the repo. Cast origin,
not landing spot.

Usage:
    python3 tools/opening_sector_recency.py [--data-dir ../grid-starter]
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
MAX_T = 20.0
TARGET_ROUNDS = frozenset(list(range(5, 13)) + list(range(17, 25)))
RECENCY_WEIGHTS = (4, 3, 2, 1)  # newest to oldest
MIN_KNOWN_HISTORY = 3
MIN_TRAIN_LABELLED = 30
BOOT_REPS, BOOT_SEED = 10000, 4107
PLACEBO_REPS, PLACEBO_SEED = 2000, 4108
KEYS = ("player-used-ability", "game-started-round",
        "round-ended-freezetime")


def half_of(round_no):
    if 1 <= round_no <= 12:
        return 1
    if 13 <= round_no <= 24:
        return 2
    return None


def label_from_earliest(casts):
    """casts: [(t, sector)] in [0,20). Label or None (unknown)."""
    live = [(t, s) for t, s in casts if 0 <= t < MAX_T]
    if not live:
        return None
    t0 = min(t for t, _s in live)
    sectors = {s for t, s in live if t == t0}
    if len(sectors) != 1:
        return None
    only = next(iter(sectors))
    return only if only.startswith("Sector ") else None


def predict(history, weights, train_freq):
    """history: labels newest-to-oldest (None = unknown).

    Returns predicted sector or None when no known history.
    Ties: higher train frequency, then ascending sector name.
    """
    votes = Counter()
    for label, w in zip(history, weights):
        if label is not None:
            votes[label] += w
    if not votes:
        return None
    best = max(votes.values())
    tied = [s for s, v in votes.items() if v == best]
    tied.sort(key=lambda s: (-train_freq.get(s, 0), s))
    return tied[0]


def eligible_targets(labels):
    """labels: {round_no: label-or-None} for one team-game.

    Yields (round_no, history newest-to-oldest) for eligible targets.
    """
    for r in sorted(TARGET_ROUNDS):
        if labels.get(r) is None:
            continue
        history = [labels.get(r - k) for k in (1, 2, 3, 4)]
        if sum(1 for h in history if h is not None) < MIN_KNOWN_HISTORY:
            continue
        yield r, history


def score_labels(label_sets, freq_for):
    """Score eligible targets.

    label_sets: iterable of dicts with keys series, team, map, side,
    labels {round: label}. freq_for(team, map, side) -> Counter.
    Returns (per_series, totals) where per_series[sid] =
    [targets, recency_hits, baseline_hits, disagreements].
    """
    per_series = defaultdict(lambda: [0, 0, 0, 0])
    for ls in label_sets:
        freq = freq_for(ls["team"], ls["map"], ls["side"])
        for r, history in eligible_targets(ls["labels"]):
            target = ls["labels"][r]
            rec = predict(history, RECENCY_WEIGHTS, freq)
            base = predict(history, (1, 1, 1, 1), freq)
            row = per_series[ls["series"]]
            row[0] += 1
            row[1] += 1 if rec == target else 0
            row[2] += 1 if base == target else 0
            row[3] += 1 if rec != base else 0
    totals = [sum(v[i] for v in per_series.values()) for i in range(4)]
    return dict(per_series), totals


def lift_pp(totals):
    n, rec, base, _d = totals
    return 100.0 * (rec - base) / n if n else None


def bootstrap_ci(per_series, reps=BOOT_REPS, seed=BOOT_SEED):
    cohort = sorted(per_series)
    if not cohort:
        return [None, None]
    rng = random.Random(seed)
    draws = []
    for _ in range(reps):
        weights = Counter(rng.choice(cohort) for _ in cohort)
        n = sum(per_series[s][0] * w for s, w in weights.items())
        if not n:
            continue
        diff = sum((per_series[s][1] - per_series[s][2]) * w
                   for s, w in weights.items())
        draws.append(100.0 * diff / n)
    draws.sort()
    if not draws:
        return [None, None]
    return [draws[int(0.025 * (len(draws) - 1))],
            draws[int(0.975 * (len(draws) - 1))]]


def parse_series(data_dir, series_id):
    """Per (team, map, side, game): {round: label-or-None}, rounds 1-24.

    Only round labels leave the worker; no event rows, player names
    or timestamps are returned.
    """
    positions = load_supplement(data_dir, series_id)
    rounds_meta = {}  # (game, round) -> (map, [team ids])
    earliest = {}  # (game, round, team) -> [t, {sectors}, side]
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
                teams = [str(t.get("id")) for t in state.get("teams", [])
                         if t.get("id") is not None]
                if game_id and half_of(round_no) is not None:
                    rounds_meta[(game_id, round_no)] = (cur_map, teams)
                live_start = None
            elif kind == "round-ended-freezetime":
                live_start = when
            elif kind == "player-used-ability" and cur_map and bounds \
                    and live_start is not None \
                    and half_of(round_no) is not None:
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                t = round(when - live_start, 3)
                if t < 0 or t >= MAX_T:
                    continue
                pos = positions.get(event["id"]) or \
                    state.get("game", {}).get("position")
                if not pos:
                    continue
                x, y = normalise(pos["x"], pos["y"], bounds)
                key = (game_id, round_no, str(state.get("teamId")))
                sec = sector(x, y)
                side = SIDE_MAP.get(state.get("side", ""), "defense")
                cur = earliest.get(key)
                if cur is None or t < cur[0]:
                    earliest[key] = [t, {sec}, side]
                elif t == cur[0]:
                    cur[1].add(sec)
    # Assemble label sets per (team, map, side, game). Side is taken
    # from the team's earliest cast in the half (constant within a
    # half); a half with no qualifying cast at all yields no set and
    # contributes no eligible targets either way.
    sides = {}
    for (game, rnd, team), (_t, _secs, side) in earliest.items():
        sides.setdefault((game, team, half_of(rnd)), side)
    sets = {}
    for (game, rnd), (map_name, teams) in rounds_meta.items():
        for team in teams:
            side = sides.get((game, team, half_of(rnd)))
            if side is None:
                continue
            key = (team, map_name, side, game)
            label_set = sets.setdefault(key, {
                "series": series_id, "team": team, "map": map_name,
                "side": side, "game": game, "labels": {}})
            cur = earliest.get((game, rnd, team))
            if cur is None:
                label_set["labels"][rnd] = None
            else:
                label_set["labels"][rnd] = label_from_earliest(
                    [(cur[0], s) for s in cur[1]])
    return {"series": series_id, "sets": list(sets.values())}


def _task(args):
    data_dir, sid, cache_dir = args
    cache = Path(cache_dir) / f"{sid}.json" if cache_dir else None
    if cache and cache.exists():
        raw = json.loads(cache.read_text(encoding="utf-8"))
        for ls in raw:
            ls["labels"] = {int(k): v for k, v in ls["labels"].items()}
        return {"series": sid, "sets": raw}
    result = parse_series(Path(data_dir), sid)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(result["sets"]), encoding="utf-8")
    return result


def build(data_dir, workers=4, cache_dir=None):
    slices, team_names, series_started = load_meta(data_dir)
    eligible = {k: v for k, v in slices.items()
                if len(v) >= MIN_SLICE_SERIES}
    needed = sorted({sid for v in eligible.values() for sid in v},
                    key=lambda s: (series_started[s], s))
    per_series_sets = {}
    with Pool(workers) as pool:
        for i, result in enumerate(pool.imap_unordered(
                _task, [(str(data_dir), s, cache_dir) for s in needed]), 1):
            per_series_sets[result["series"]] = result["sets"]
            if i % 100 == 0 or i == len(needed):
                print(f"  {i}/{len(needed)} series parsed", flush=True)

    # Frozen training frequencies per (team, map, side) and the
    # holdout label sets, both from the slice split. A label set
    # belongs to exactly one slice (its team x map).
    train_freq = defaultdict(Counter)
    holdout_sets = []
    for (team_id, map_name), series in sorted(eligible.items()):
        k = math.ceil(2 * len(series) / 3)
        train_ids, hold_ids = series[:k], series[k:]
        for sid in train_ids:
            for ls in per_series_sets.get(sid, []):
                if ls["team"] == team_id and ls["map"] == map_name:
                    for label in ls["labels"].values():
                        if label is not None:
                            train_freq[(team_id, map_name,
                                        ls["side"])][label] += 1
        for sid in hold_ids:
            for ls in per_series_sets.get(sid, []):
                if ls["team"] == team_id and ls["map"] == map_name:
                    holdout_sets.append(ls)

    def freq_for(team, map_name, side):
        freq = train_freq.get((team, map_name, side), Counter())
        return freq if sum(freq.values()) >= MIN_TRAIN_LABELLED \
            else Counter()

    per_series, totals = score_labels(holdout_sets, freq_for)
    n, rec_hits, base_hits, disagreements = totals
    lift = lift_pp(totals)
    ci = bootstrap_ci(per_series)

    # Placebo: reorder labels (unknowns included) within each
    # (series, game, team, half); frozen frequencies unchanged.
    rng = random.Random(PLACEBO_SEED)
    null_lifts = []
    ge = 0
    for _ in range(PLACEBO_REPS):
        shuffled = []
        for ls in holdout_sets:
            labels = dict(ls["labels"])
            for half, rounds in ((1, range(1, 13)), (2, range(13, 25))):
                present = [r for r in rounds if r in labels]
                values = [labels[r] for r in present]
                rng.shuffle(values)
                for r, v in zip(present, values):
                    labels[r] = v
            shuffled.append({**ls, "labels": labels})
        _ps, null_totals = score_labels(shuffled, freq_for)
        null_lift = lift_pp(null_totals)
        if null_lift is None:
            continue
        null_lifts.append(null_lift)
        if lift is not None and null_lift >= lift:
            ge += 1
    null_lifts.sort()
    placebo_p = (1 + ge) / (PLACEBO_REPS + 1) if lift is not None else None

    distinct_series = len(per_series)
    gates = {
        "eligible_targets>=2000": n >= 2000,
        "distinct_holdout_series>=100": distinct_series >= 100,
        "disagreements>=500": disagreements >= 500,
        "lift>=3.0pp": lift is not None and lift >= 3.0,
        "bootstrap_lower>0pp": ci[0] is not None and ci[0] > 0,
        "placebo_p<=0.01": placebo_p is not None and placebo_p <= 0.01,
    }
    return {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "design_credit": "External GPT reviewer (relay-claimed "
                         "gpt-6.3-astra) proposed the lever, thresholds "
                         "and ship gates; implemented and verified here. "
                         "Forecast: 3,800-6,500 targets, 160-220 series, "
                         "700-1,500 disagreements, lift -1.0 to +2.5pp, "
                         "12% pass chance.",
        "method": "Label = cast-origin sector of team's earliest cast "
                  "in [0,20)s after freezetime end (unknown if none, "
                  "invalid, or simultaneous earliest casts span "
                  "sectors). Targets: regulation rounds 5-12/17-24 "
                  "with known label and >=3 known openings in the "
                  "preceding four same-half rounds. Recency votes "
                  "4,3,2,1 newest-to-oldest vs equal votes 1,1,1,1; "
                  "ties by frozen team-map-side training sector "
                  "frequency (>=30 labelled train rounds else "
                  "uniform), then ascending sector name. Pooled "
                  "paired top-1 lift on chronological holdout of the "
                  "126 eligible slices; 10,000 whole-series cluster "
                  "bootstrap (seed 4107); 2,000 within-half label "
                  "permutations (seed 4108).",
        "eligible_targets": n,
        "distinct_holdout_series": distinct_series,
        "disagreements": disagreements,
        "recency_accuracy": round(rec_hits / n, 4) if n else None,
        "baseline_accuracy": round(base_hits / n, 4) if n else None,
        "lift_pp": round(lift, 3) if lift is not None else None,
        "ci95_pp": [round(ci[0], 3) if ci[0] is not None else None,
                    round(ci[1], 3) if ci[1] is not None else None],
        "placebo": {
            "reps": PLACEBO_REPS,
            "p_value": round(placebo_p, 4) if placebo_p is not None else None,
            "null_median_pp": (round(null_lifts[len(null_lifts) // 2], 3)
                               if null_lifts else None),
            "null_p95_pp": (round(null_lifts[int(0.95 * (len(null_lifts) - 1))], 3)
                            if null_lifts else None),
        },
        "ship_gates": gates,
        "verdict": "SHIP" if all(gates.values()) else "NO-SHIP",
        "caveats": [
            "Cast origin is neither landing location nor proof of "
            "player presence next round; live observability of the "
            "opening sector must be validated before deployment.",
            "Half permutations also disrupt economy progression; a "
            "positive result establishes predictive order dependence, "
            "not deliberate repetition.",
            "Side for a team-game-half is read from that half's "
            "earliest qualifying cast (constant within a half); "
            "halves with no qualifying cast contribute no targets.",
            "Bootstrap cohort is series with >=1 eligible target, "
            "resampled jointly across slices; CI covers holdout "
            "sampling variation for this frozen rule, not retraining.",
        ],
    }


def render_md(r):
    lines = [
        "# Opening Sector Recency — favour the latest pattern?",
        "",
        "Design credit: external GPT reviewer (relay-claimed "
        "`gpt-6.3-astra`) proposed this lever, its thresholds and ship "
        "gates; implemented and verified here. GPT forecast: "
        "3,800–6,500 eligible targets, 160–220 series, 700–1,500 "
        "disagreements, lift −1.0 to +2.5pp, 12% pass chance.",
        "",
        "Before each round an IGL picks one sector to prioritise for "
        "early information. Does the **order** of the opponent's last "
        "four opening utility origins (recency votes 4,3,2,1) predict "
        "the next opening sector better than equal-weighted frequency "
        "of the same four rounds? Pooled over regulation rounds "
        "5–12/17–24 on the chronological holdout; ties broken by "
        "frozen training sector frequency.",
        "",
        f"- Eligible targets: {r['eligible_targets']} across "
        f"{r['distinct_holdout_series']} holdout series; prediction "
        f"disagreements: {r['disagreements']}.",
        f"- Top-1 accuracy: recency **{r['recency_accuracy']}** vs "
        f"frequency **{r['baseline_accuracy']}** — lift "
        f"**{r['lift_pp']}pp** (95% whole-series cluster bootstrap CI "
        f"{r['ci95_pp']}pp).",
        f"- Within-half label-permutation placebo: median "
        f"{r['placebo']['null_median_pp']}pp, p95 "
        f"{r['placebo']['null_p95_pp']}pp, p={r['placebo']['p_value']}.",
        f"- **Verdict: {r['verdict']}** under predeclared gates "
        f"({'; '.join(k + '=' + str(v) for k, v in r['ship_gates'].items())}).",
        "",
        "## Caveats",
        "",
    ] + [f"- {c}" for c in r["caveats"]] + [""]
    return "\n".join(lines)


def main():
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
    (ROOT / "docs" / "opening-sector-recency.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")
    (ROOT / "docs" / "opening-sector-recency.md").write_text(
        render_md(report), encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "eligible_targets", "distinct_holdout_series", "disagreements",
        "recency_accuracy", "baseline_accuracy", "lift_pp", "ci95_pp",
        "placebo", "ship_gates", "verdict")}, indent=1))


if __name__ == "__main__":
    main()
