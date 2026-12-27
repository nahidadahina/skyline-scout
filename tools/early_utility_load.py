#!/usr/bin/env python3
"""Early Utility Load (round 22, GPT-proposed design).

Design credit: external GPT reviewer (relay-claimed gpt-6.3-astra)
proposed this lever after its first choice (defense formation atlas,
15% self-estimated pass) was rejected for sparsity/non-executability.
GPT forecast for EUL: delta balanced accuracy +1.3pp, log-loss +1.6%,
18% chance of passing all gates, and an explicit honest conclusion
that no direction merits >=30%.

Question: does an opponent's cross-map early utility expenditure
habit predict whether they will spend heavily in the opening 25s on
this map, beyond map/segment norms and their same-map history?
Decision enabled: defensive opening posture (absorb vs contest)
chosen before the round. Predicts resource expenditure intensity,
not landing spots, direction, or round outcome.

Frozen method (GPT spec; implementation choices fixed before scoring):
- 126 eligible team x map slices (>=8 series), chronological split
  as corpus.py (first ceil(2n/3) series train, rest holdout).
- Unit: regulation round (1-24); label High = attacking team utility
  casts in [0,25)s after freezetime end >= 6. Attacking team read
  from cast side within the half; halves with no casts contribute
  no rounds. Round segment = position in half 1-4/5-8/9-12.
- STOP RULE (GPT): if train High rate outside 25-75%, stop, report
  coverage only, do not retune the >=6 threshold.
- Eligibility: team x map train attack rounds >=30 and other-map
  train attack rounds >=60.
- Baseline B*: logit = logit(map x segment rate shrunk 30 rounds
  toward global) + shrunk same-map team deviation (team x map rate
  shrunk 40 rounds toward map rate, logit difference).
- Challenger: B* + 0.5 * cross-map deviation (team all-other-map
  rate shrunk 40 toward global, logit difference vs global).
- Classification threshold = train High rate for both models.
- Metrics: balanced accuracy delta (pp), relative log-loss
  improvement, switch coverage/net gain, per-slice sign share,
  coverage of all holdout attack rounds in eligible slices.
- Uncertainty: 10,000 whole-series cluster bootstrap (seed 2207).
  Placebo: 2,000 permutations (seed 2208) of cross-map team rates
  among eligible teams; baseline unchanged.
- Ship gates (GPT): holdout rounds>=1000; delta BA>=2.0pp; CI
  lower>0.5pp; log-loss improvement>=2.5%; switch coverage>=12%
  and net>=12pp; >=40 slices with >=30 holdout rounds and both
  classes>=5, >=60% positive; placebo p<=0.01; coverage>=65%.

Aggregates only; raw GRID data stays outside the repo.

Usage:
    python3 tools/early_utility_load.py [--data-dir ../grid-starter]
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
from corpus import load_meta  # noqa: E402
from grid_adapter import SIDE_MAP, stream_zst, _ts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MIN_SLICE_SERIES = 8
WINDOW_S = 25.0
HIGH_CASTS = 6
BOOT_REPS, BOOT_SEED = 10000, 2207
PLACEBO_REPS, PLACEBO_SEED = 2000, 2208
KEYS = ("player-used-ability", "game-started-round",
        "round-ended-freezetime")


def half_of(round_no):
    if 1 <= round_no <= 12:
        return 1
    if 13 <= round_no <= 24:
        return 2
    return None


def segment_of(round_no):
    pos = (round_no - 1) % 12 + 1
    return 0 if pos <= 4 else (1 if pos <= 8 else 2)


def label_high(cast_count):
    return 1 if cast_count >= HIGH_CASTS else 0


def shrink_rate(hits, n, prior, strength):
    return (hits + strength * prior) / (n + strength)


def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def parse_series(data_dir, series_id):
    """Attack rounds: [{series, team, map, round, casts25}]."""
    rounds_meta = {}
    sides = {}
    counts = Counter()
    cur_map, game_id, round_no, live_start = "", "", 0, None
    feed = Path(data_dir) / "val" / f"events_{series_id}_grid.jsonl.zst"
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
            elif kind == "player-used-ability" and cur_map \
                    and live_start is not None \
                    and half_of(round_no) is not None:
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                team = str(state.get("teamId"))
                side = SIDE_MAP.get(state.get("side", ""), "defense")
                sides.setdefault((game_id, team, half_of(round_no)), side)
                t = when - live_start
                if side == "attack" and 0 <= t < WINDOW_S:
                    counts[(game_id, round_no, team)] += 1
    rows = []
    for (game, rnd), (map_name, teams) in rounds_meta.items():
        for team in teams:
            if sides.get((game, team, half_of(rnd))) == "attack":
                rows.append({"series": series_id, "team": team,
                             "map": map_name, "round": rnd,
                             "casts25": counts.get((game, rnd, team), 0)})
    return {"series": series_id, "rows": rows}


def _task(args):
    data_dir, sid, cache_dir = args
    cache = Path(cache_dir) / f"{sid}.json" if cache_dir else None
    if cache and cache.exists():
        return {"series": sid,
                "rows": json.loads(cache.read_text(encoding="utf-8"))}
    result = parse_series(data_dir, sid)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(result["rows"]), encoding="utf-8")
    return result


def balanced_accuracy(rows, key, threshold):
    tp = sum(1 for r in rows if r["y"] and r[key] >= threshold)
    fn = sum(1 for r in rows if r["y"] and r[key] < threshold)
    tn = sum(1 for r in rows if not r["y"] and r[key] < threshold)
    fp = sum(1 for r in rows if not r["y"] and r[key] >= threshold)
    if not (tp + fn) or not (tn + fp):
        return None
    return 0.5 * (tp / (tp + fn) + tn / (tn + fp))


def log_loss(rows, key):
    total = 0.0
    for r in rows:
        p = min(max(r[key], 1e-9), 1 - 1e-9)
        total += -(r["y"] * math.log(p) + (1 - r["y"]) * math.log(1 - p))
    return total / len(rows) if rows else None


def build(data_dir, workers=4, cache_dir=None):
    slices, _names, started = load_meta(data_dir)
    eligible = {k: v for k, v in slices.items()
                if len(v) >= MIN_SLICE_SERIES}
    needed = sorted({sid for v in eligible.values() for sid in v},
                    key=lambda s: (started[s], s))
    per_series = {}
    with Pool(workers) as pool:
        for i, result in enumerate(pool.imap_unordered(
                _task, [(str(data_dir), s, cache_dir) for s in needed]), 1):
            per_series[result["series"]] = result["rows"]
            if i % 100 == 0 or i == len(needed):
                print(f"  {i}/{len(needed)} series parsed", flush=True)

    train_rows, hold_rows = [], []
    for (team_id, map_name), series in sorted(eligible.items()):
        k = math.ceil(2 * len(series) / 3)
        for sid in series[:k]:
            train_rows += [r for r in per_series.get(sid, [])
                           if r["team"] == team_id and r["map"] == map_name]
        for sid in series[k:]:
            hold_rows += [r for r in per_series.get(sid, [])
                          if r["team"] == team_id and r["map"] == map_name]
    for r in train_rows + hold_rows:
        r["y"] = label_high(r["casts25"])
        r["seg"] = segment_of(r["round"])

    train_rate = (sum(r["y"] for r in train_rows) / len(train_rows)
                  if train_rows else None)
    report = {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw data",
        "design_credit": "External GPT reviewer (relay-claimed "
                         "gpt-6.3-astra) proposed Early Utility Load, "
                         "thresholds and ship gates after its first "
                         "choice was rejected; implemented and verified "
                         "here. Forecast: delta BA +1.3pp, 18% pass.",
        "train_attack_rounds": len(train_rows),
        "holdout_attack_rounds": len(hold_rows),
        "train_high_rate": round(train_rate, 4) if train_rate else None,
        "mean_casts25_train": round(
            sum(r["casts25"] for r in train_rows) / len(train_rows), 3)
        if train_rows else None,
    }
    if train_rate is None or not (0.25 <= train_rate <= 0.75):
        report.update({
            "verdict": "NO-SHIP",
            "stopped": "train High rate outside 25-75% stop rule; "
                       "threshold not retuned, models not scored",
            "ship_gates": {"train_high_rate_in_25_75": False},
            "caveats": caveats(),
        })
        return report

    # Frozen train statistics.
    def agg(rows, keyfn):
        hits, n = Counter(), Counter()
        for r in rows:
            k = keyfn(r)
            n[k] += 1
            hits[k] += r["y"]
        return hits, n

    ms_hits, ms_n = agg(train_rows, lambda r: (r["map"], r["seg"]))
    map_hits, map_n = agg(train_rows, lambda r: r["map"])
    tm_hits, tm_n = agg(train_rows, lambda r: (r["team"], r["map"]))
    team_hits, team_n = agg(train_rows, lambda r: r["team"])
    global_rate = train_rate

    def cross_rate(team, map_name):
        hits = team_hits[team] - tm_hits[(team, map_name)]
        n = team_n[team] - tm_n[(team, map_name)]
        return hits, n

    def predict(r, cross_override=None):
        ms = shrink_rate(ms_hits[(r["map"], r["seg"])],
                         ms_n[(r["map"], r["seg"])], global_rate, 30)
        map_rate = shrink_rate(map_hits[r["map"]], map_n[r["map"]],
                               global_rate, 30)
        tm = shrink_rate(tm_hits[(r["team"], r["map"])],
                         tm_n[(r["team"], r["map"])], map_rate, 40)
        base = sigmoid(logit(ms) + logit(tm) - logit(map_rate))
        if cross_override is not None:
            cross = cross_override
        else:
            ch, cn = cross_rate(r["team"], r["map"])
            cross = shrink_rate(ch, cn, global_rate, 40)
        chal = sigmoid(logit(base) + 0.5 * (logit(cross)
                                            - logit(global_rate)))
        return base, chal, cross

    scored = []
    for r in hold_rows:
        _ch, cn = cross_rate(r["team"], r["map"])
        if tm_n[(r["team"], r["map"])] < 30 or cn < 60:
            continue
        base, chal, cross = predict(r)
        scored.append({**r, "base": base, "chal": chal, "cross": cross})

    threshold = global_rate
    ba_base = balanced_accuracy(scored, "base", threshold)
    ba_chal = balanced_accuracy(scored, "chal", threshold)
    delta_ba = (100 * (ba_chal - ba_base)
                if ba_base is not None and ba_chal is not None else None)
    ll_base, ll_chal = log_loss(scored, "base"), log_loss(scored, "chal")
    ll_imp = (100 * (ll_base - ll_chal) / ll_base
              if ll_base and ll_chal is not None else None)
    switches = [r for r in scored
                if (r["chal"] >= threshold) != (r["base"] >= threshold)]
    switch_cov = len(switches) / len(scored) if scored else None
    if switches:
        chal_right = sum(1 for r in switches
                         if (r["chal"] >= threshold) == bool(r["y"]))
        base_right = len(switches) - chal_right
        switch_net = 100 * (chal_right - base_right) / len(switches)
    else:
        switch_net = None
    coverage = len(scored) / len(hold_rows) if hold_rows else None

    # Per-slice sign share.
    by_slice = defaultdict(list)
    for r in scored:
        by_slice[(r["team"], r["map"])].append(r)
    slice_rows = [v for v in by_slice.values()
                  if len(v) >= 30 and sum(r["y"] for r in v) >= 5
                  and len(v) - sum(r["y"] for r in v) >= 5]
    pos = 0
    for v in slice_rows:
        b = balanced_accuracy(v, "base", threshold)
        c = balanced_accuracy(v, "chal", threshold)
        if b is not None and c is not None and c > b:
            pos += 1
    slice_share = pos / len(slice_rows) if slice_rows else None

    # Series-cluster bootstrap of delta BA.
    by_series = defaultdict(list)
    for r in scored:
        by_series[r["series"]].append(r)
    cohort = sorted(by_series)
    # Per-series confusion counts [tp, fn, tn, fp] per model: identical
    # bootstrap, without copying rows 10,000 times.
    conf = {}
    for sid, rows in by_series.items():
        entry = []
        for key in ("base", "chal"):
            entry.append([
                sum(1 for r in rows if r["y"] and r[key] >= threshold),
                sum(1 for r in rows if r["y"] and r[key] < threshold),
                sum(1 for r in rows if not r["y"] and r[key] < threshold),
                sum(1 for r in rows if not r["y"] and r[key] >= threshold)])
        conf[sid] = entry

    def ba_from_counts(c):
        tp, fn, tn, fp = c
        if not (tp + fn) or not (tn + fp):
            return None
        return 0.5 * (tp / (tp + fn) + tn / (tn + fp))

    rng = random.Random(BOOT_SEED)
    draws = []
    for _ in range(BOOT_REPS):
        totals = [[0, 0, 0, 0], [0, 0, 0, 0]]
        for _ in cohort:
            entry = conf[rng.choice(cohort)]
            for m in (0, 1):
                for j in range(4):
                    totals[m][j] += entry[m][j]
        b = ba_from_counts(totals[0])
        c = ba_from_counts(totals[1])
        if b is not None and c is not None:
            draws.append(100 * (c - b))
    draws.sort()
    ci = [draws[int(0.025 * (len(draws) - 1))],
          draws[int(0.975 * (len(draws) - 1))]] if draws else [None, None]

    # Placebo: permute cross-map rates among eligible teams.
    team_cross = {}
    for r in scored:
        team_cross.setdefault(r["team"], r["cross"])
    teams = sorted(team_cross)
    rng = random.Random(PLACEBO_SEED)
    ge = 0
    for _ in range(PLACEBO_REPS):
        values = [team_cross[t] for t in teams]
        rng.shuffle(values)
        mapping = dict(zip(teams, values))
        perm = []
        for r in scored:
            _b, chal, _c = predict(r, cross_override=mapping[r["team"]])
            perm.append({**r, "chal": chal})
        c = balanced_accuracy(perm, "chal", threshold)
        if c is not None and delta_ba is not None \
                and 100 * (c - ba_base) >= delta_ba:
            ge += 1
    placebo_p = (1 + ge) / (PLACEBO_REPS + 1)

    gates = {
        "holdout_rounds>=1000": len(scored) >= 1000,
        "delta_ba>=2.0pp": delta_ba is not None and delta_ba >= 2.0,
        "ci_lower>0.5pp": ci[0] is not None and ci[0] > 0.5,
        "logloss_improvement>=2.5%": ll_imp is not None and ll_imp >= 2.5,
        "switch_coverage>=12%": switch_cov is not None
        and switch_cov >= 0.12,
        "switch_net>=12pp": switch_net is not None and switch_net >= 12,
        "slices>=40": len(slice_rows) >= 40,
        "slice_positive>=60%": slice_share is not None
        and slice_share >= 0.60,
        "placebo_p<=0.01": placebo_p <= 0.01,
        "coverage>=65%": coverage is not None and coverage >= 0.65,
    }
    report.update({
        "method": "High = attacking casts in [0,25)s >=6; baseline "
                  "map x segment + shrunk same-map deviation; "
                  "challenger adds half cross-map deviation; "
                  "threshold = train High rate; 10,000 series-cluster "
                  "bootstrap; 2,000 cross-map identity permutations.",
        "scored_holdout_rounds": len(scored),
        "distinct_holdout_series": len(cohort),
        "coverage": round(coverage, 4) if coverage else None,
        "ba_baseline": round(ba_base, 4) if ba_base else None,
        "ba_challenger": round(ba_chal, 4) if ba_chal else None,
        "delta_ba_pp": round(delta_ba, 3) if delta_ba is not None else None,
        "ci95_pp": [round(ci[0], 3), round(ci[1], 3)],
        "logloss_improvement_pct": round(ll_imp, 3)
        if ll_imp is not None else None,
        "switch_coverage": round(switch_cov, 4) if switch_cov else None,
        "switch_net_pp": round(switch_net, 2)
        if switch_net is not None else None,
        "eligible_slices": len(slice_rows),
        "slice_positive_share": round(slice_share, 4)
        if slice_share is not None else None,
        "placebo_p": round(placebo_p, 4),
        "ship_gates": gates,
        "verdict": "SHIP" if all(gates.values()) else "NO-SHIP",
        "caveats": caveats(),
    })
    return report


def caveats():
    return [
        "Cast count is expenditure intensity, not landing spots, "
        "direction, or remaining utility; no win-rate claim.",
        "Attacking team read from cast side within the half; halves "
        "with no casts contribute no rounds, so coverage is of "
        "observable attack rounds in eligible slices.",
        "Challenger differs from baseline only by the cross-map "
        "habit term; a pass would show identity carries signal, "
        "not that absorb/contest posture wins rounds.",
        "Bootstrap cohort is series with >=1 scored round; CI covers "
        "holdout sampling variation for this frozen rule.",
    ]


def render_md(r):
    lines = [
        "# Early Utility Load — absorb or contest the opening?",
        "",
        "Design credit: external GPT reviewer (relay-claimed "
        "`gpt-6.3-astra`) proposed this lever, thresholds and ship "
        "gates after its first choice was rejected for sparsity; "
        "GPT forecast delta BA +1.3pp and 18% pass chance, stating "
        "no direction merits >=30%.",
        "",
        "Does an opponent's cross-map early utility expenditure "
        "habit predict heavy opening spend (>=6 attacking casts in "
        "[0,25)s) on this map, beyond map norms and same-map "
        "history? Decision: defensive absorb-vs-contest posture, "
        "chosen before the round.",
        "",
        f"- Train attack rounds: {r['train_attack_rounds']}; "
        f"High rate {r['train_high_rate']}; mean casts/25s "
        f"{r['mean_casts25_train']}.",
    ]
    if "stopped" in r:
        lines += [f"- **Stopped: {r['stopped']}.**",
                  f"- **Verdict: {r['verdict']}**."]
    else:
        lines += [
            f"- Scored holdout: {r['scored_holdout_rounds']} rounds / "
            f"{r['distinct_holdout_series']} series; coverage "
            f"{r['coverage']}.",
            f"- Balanced accuracy {r['ba_challenger']} vs baseline "
            f"{r['ba_baseline']} — delta **{r['delta_ba_pp']}pp** "
            f"(95% series-cluster CI {r['ci95_pp']}pp); log-loss "
            f"improvement {r['logloss_improvement_pct']}%.",
            f"- Switch coverage {r['switch_coverage']}, net "
            f"{r['switch_net_pp']}pp; slices {r['eligible_slices']} "
            f"({r['slice_positive_share']} positive); placebo "
            f"p={r['placebo_p']}.",
            f"- **Verdict: {r['verdict']}** under predeclared gates "
            f"({'; '.join(k + '=' + str(v) for k, v in r['ship_gates'].items())}).",
        ]
    lines += ["", "## Caveats", ""] + [f"- {c}" for c in r["caveats"]] + [""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",
                        default=os.environ.get("STL_DATA_DIR",
                                               "../grid-starter"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--cache-dir", default=None)
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()
    report = build(data_dir, workers=args.workers,
                   cache_dir=args.cache_dir)
    (ROOT / "docs" / "early-utility-load.json").write_text(
        json.dumps(report, indent=1), encoding="utf-8")
    (ROOT / "docs" / "early-utility-load.md").write_text(
        render_md(report), encoding="utf-8")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
