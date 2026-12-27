"""R44 default-aware ranking (GPT predeclared gate, round 44).

Question: does the R43 distinctiveness finding (league-default
tendencies held 79.7% vs team-specific 31.6%) improve the fixed-budget
prep backtest when folded into the ranking itself?

Gate frozen BEFORE computing (gpt-6.3-astra via relay, 2026-12-27):
formula B only -- score = train Wilson CI low + 0.10 if league
same-zone, -0.10 if different-zone, 0 if unknown; no switching or
retuning. SHIP requires ALL of: K=3 validated yield >= 72.0%
(evidence baseline 66.9%); paired opponent-cluster bootstrap
(10,000 resamples) 95% CI lower bound on K=3 yield improvement
>= +2.0pp; K=5 and K=10 regress <= 1.0pp vs evidence baseline;
K=3 waste rate decreases >= 2.0pp; matched stratification by
train-sample bins (1-4, 5-9, 10-19, 20-49, 50+) overlap-weighted
same-zone held-rate advantage >= 10pp with cluster-bootstrap 95%
CI lower bound > 0. Any failure = NO-SHIP.

Mandatory caveat (GPT): this retrospective improvement reuses the
holdout that motivated the ranking adjustment and therefore
constitutes exploratory evidence, not independent out-of-sample
confirmation. Aggregates only; cast-origin zones, not landing spots.
"""
import json
import random
from collections import defaultdict
from pathlib import Path

from tools.coach_decision_sim import load_rows
from tools.prep_budget import group_rows, rank_evidence, _score, _tie

ROOT = Path(__file__).resolve().parent.parent
BUDGETS = (3, 5, 10)
BINS = ((1, 4), (5, 9), (10, 19), (20, 49), (50, None))


def score(r):
    adj = 0.10 if r["league_same_zone"] is True else (
        -0.10 if r["league_same_zone"] is False else 0.0)
    return r["train_ci_low"] + adj


def rank_default_aware(rows):
    return sorted(rows, key=lambda r: (-score(r), -r["train_sample"],
                                       -r["train_share"], _tie(r)))


def evaluate(groups, k, ranker):
    allocated = k * len(groups)
    selected = [r for rs in groups.values() for r in ranker(rs)[:k]]
    return _score(selected, allocated)


def cluster_bootstrap_diff(groups, k, resamples=10000, seed=44):
    """Paired opponent-cluster bootstrap of default-aware minus
    evidence K-slot validated yield (held per allocated slot)."""
    by_team = defaultdict(list)
    for (team, _map), rs in groups.items():
        by_team[team].append(rs)
    teams = sorted(by_team)
    per = {}
    for team in teams:
        held_e = held_d = slots = 0
        for rs in by_team[team]:
            held_e += sum(r["verdict"] == "held"
                          for r in rank_evidence(rs)[:k])
            held_d += sum(r["verdict"] == "held"
                          for r in rank_default_aware(rs)[:k])
            slots += k
        per[team] = (held_d - held_e, slots)
    rng = random.Random(seed)
    diffs = []
    for _ in range(resamples):
        num = den = 0
        for _ in teams:
            d, s = per[teams[rng.randrange(len(teams))]]
            num += d
            den += s
        diffs.append(num / den)
    diffs.sort()
    return [round(diffs[int(0.025 * resamples)], 4),
            round(diffs[int(0.975 * resamples) - 1], 4)]


def _bin_of(n):
    for lo, hi in BINS:
        if n >= lo and (hi is None or n <= hi):
            return (lo, hi)
    return None


def _stratified_advantage(rows):
    """Overlap-weighted same-zone minus different-zone held rate
    across train-sample bins. Weight per bin = harmonic overlap
    n_same*n_diff/(n_same+n_diff) on holdout-tested tendencies."""
    num = den = 0.0
    detail = []
    for lo, hi in BINS:
        sel = [r for r in rows if _bin_of(r["train_sample"]) == (lo, hi)
               and r["verdict"] in ("held", "collapsed")]
        same = [r for r in sel if r["league_same_zone"] is True]
        diff = [r for r in sel if r["league_same_zone"] is False]
        entry = {"bin": f"{lo}-{hi}" if hi else f"{lo}+",
                 "same_tested": len(same), "diff_tested": len(diff),
                 "same_held_rate": None, "diff_held_rate": None}
        if same and diff:
            sr = sum(r["verdict"] == "held" for r in same) / len(same)
            dr = sum(r["verdict"] == "held" for r in diff) / len(diff)
            w = len(same) * len(diff) / (len(same) + len(diff))
            num += w * (sr - dr)
            den += w
            entry.update(same_held_rate=round(sr, 4),
                         diff_held_rate=round(dr, 4),
                         overlap_weight=round(w, 2))
        detail.append(entry)
    return (num / den if den else None), detail


def stratification_bootstrap(rows, resamples=10000, seed=44):
    by_team = defaultdict(list)
    for r in rows:
        by_team[r["team"]].append(r)
    teams = sorted(by_team)
    rng = random.Random(seed)
    vals = []
    for _ in range(resamples):
        sample = [r for _ in teams
                  for r in by_team[teams[rng.randrange(len(teams))]]]
        adv, _ = _stratified_advantage(sample)
        if adv is not None:
            vals.append(adv)
    vals.sort()
    return [round(vals[int(0.025 * len(vals))], 4),
            round(vals[int(0.975 * len(vals)) - 1], 4)]


def build(rows=None, resamples=10000):
    rows = load_rows() if rows is None else rows
    groups = group_rows(rows)
    budgets = {}
    for k in BUDGETS:
        ev = evaluate(groups, k, rank_evidence)
        da = evaluate(groups, k, rank_default_aware)
        budgets[str(k)] = {
            "evidence": ev,
            "default_aware": da,
            "yield_diff_pp": round(
                (da["validated_yield"] - ev["validated_yield"]) * 100, 2),
            "waste_diff_pp": round(
                (da["waste_rate"] - ev["waste_rate"]) * 100, 2),
        }
    ci = cluster_bootstrap_diff(groups, 3, resamples=resamples)
    adv, detail = _stratified_advantage(rows)
    adv_ci = stratification_bootstrap(rows, resamples=resamples)
    checks = {
        "k3_yield_ge_72": budgets["3"]["default_aware"]
            ["validated_yield"] >= 0.72,
        "k3_bootstrap_ci_low_ge_2pp": ci[0] >= 0.02,
        "k5_regress_le_1pp": budgets["5"]["yield_diff_pp"] >= -1.0,
        "k10_regress_le_1pp": budgets["10"]["yield_diff_pp"] >= -1.0,
        "k3_waste_down_ge_2pp": budgets["3"]["waste_diff_pp"] <= -2.0,
        "stratified_advantage_ge_10pp": adv is not None and adv >= 0.10,
        "stratified_ci_low_gt_0": adv_ci[0] > 0,
    }
    return {
        "source": "docs/grid-corpus-summary.json aggregates only; "
                  "no raw GRID data",
        "formula": "score = train Wilson CI low + 0.10 league same-zone "
                   "/ -0.10 different-zone / 0 unknown (frozen, GPT gate)",
        "slices": len(groups),
        "budgets": budgets,
        "k3_yield_diff_cluster_bootstrap_ci95": ci,
        "stratification": {
            "bins": detail,
            "overlap_weighted_advantage_pp":
                round(adv * 100, 2) if adv is not None else None,
            "cluster_bootstrap_ci95": adv_ci,
        },
        "gate_checks": checks,
        "verdict": "SHIP" if all(checks.values()) else "NO-SHIP",
        "caveat": "This retrospective improvement reuses the holdout "
                  "that motivated the ranking adjustment and therefore "
                  "constitutes exploratory evidence, not independent "
                  "out-of-sample confirmation.",
    }


def main():
    out = build()
    (ROOT / "docs" / "default-aware-ranking.json").write_text(
        json.dumps(out, indent=2) + "\n")
    b = out["budgets"]
    lines = [
        "# Default-aware ranking (R44)",
        "",
        "GPT predeclared gate (frozen before computing): formula B "
        "(train CI low +0.10 league same-zone / -0.10 different-zone / "
        "0 unknown); SHIP requires K=3 yield >=72.0%, opponent-cluster "
        "bootstrap (10,000) CI low >=+2.0pp, K=5/K=10 regression "
        "<=1.0pp, K=3 waste down >=2.0pp, matched stratification "
        "overlap-weighted advantage >=10pp with CI low >0. "
        f"Verdict: **{out['verdict']}**.",
        "",
    ]
    for k in ("3", "5", "10"):
        e, d = b[k]["evidence"], b[k]["default_aware"]
        lines.append(
            f"- K={k}: evidence yield {e['validated_yield']:.1%} "
            f"(waste {e['waste_rate']:.1%}) -> default-aware "
            f"{d['validated_yield']:.1%} (waste {d['waste_rate']:.1%}); "
            f"diff {b[k]['yield_diff_pp']:+.2f}pp yield, "
            f"{b[k]['waste_diff_pp']:+.2f}pp waste.")
    s = out["stratification"]
    lines += [
        f"- K=3 yield-diff cluster-bootstrap 95% CI: "
        f"[{out['k3_yield_diff_cluster_bootstrap_ci95'][0]:+.3f}, "
        f"{out['k3_yield_diff_cluster_bootstrap_ci95'][1]:+.3f}].",
        f"- Matched stratification (train-sample bins): overlap-weighted "
        f"same-zone advantage {s['overlap_weighted_advantage_pp']:+.2f}pp, "
        f"cluster-bootstrap 95% CI [{s['cluster_bootstrap_ci95'][0]:+.3f}, "
        f"{s['cluster_bootstrap_ci95'][1]:+.3f}].",
        "- Gate checks: " + ", ".join(
            f"{k}={'pass' if v else 'FAIL'}"
            for k, v in out["gate_checks"].items()) + ".",
        "",
        out["caveat"] + " Cast-origin zones, not landing spots; "
        "retrospective audit, not coach feedback or match-outcome "
        "evidence.",
        "",
    ]
    (ROOT / "docs" / "default-aware-ranking.md").write_text(
        "\n".join(lines))
    print(json.dumps({"verdict": out["verdict"], "budgets": {
        k: (v["evidence"]["validated_yield"],
            v["default_aware"]["validated_yield"]) for k, v in b.items()},
        "ci": out["k3_yield_diff_cluster_bootstrap_ci95"],
        "strat_pp": s["overlap_weighted_advantage_pp"],
        "strat_ci": s["cluster_bootstrap_ci95"],
        "checks": out["gate_checks"]}, indent=2))


if __name__ == "__main__":
    main()
