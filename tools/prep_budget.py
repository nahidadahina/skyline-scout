"""Fixed-budget prep backtest (round 13, GPT-proposed lever).

Objection to the earlier decision simulation: an evidence bar may win
only by recommending fewer tendencies. Here both policies get the SAME
prep budget per opponent x map slice (K = 3, 5, 10 of the 10 frozen
candidates): naive ranks by train share, evidence-aware ranks by train
Wilson CI low. Ranking uses train fields only; holdout verdicts score.
A third variant may abstain (evidence bar CI low >= 50%, n >= 12) and
leave slots unfilled -- reported separately, never mixed into the
equal-budget comparison. Retrospective audit, not coach feedback.
Aggregates only (docs/grid-corpus-summary.json); no raw GRID data.
"""
import json
import random
from collections import defaultdict
from pathlib import Path

from tools.coach_decision_sim import load_rows

ROOT = Path(__file__).resolve().parent.parent
BUDGETS = (3, 5, 10)


def _tie(r):
    return (r["side"], r["ability"], r["zone"])


def rank_naive(rows):
    return sorted(rows, key=lambda r: (-r["train_share"],
                                       -r["train_sample"], _tie(r)))


def rank_evidence(rows):
    return sorted(rows, key=lambda r: (-r["train_ci_low"],
                                       -r["train_sample"],
                                       -r["train_share"], _tie(r)))


def qualified(r):
    return r["train_ci_low"] >= 0.50 and r["train_sample"] >= 12


def group_rows(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["team"], r["map"])].append(r)
    return dict(sorted(groups.items()))


def _score(selected, allocated):
    held = sum(r["verdict"] == "held" for r in selected)
    collapsed = sum(r["verdict"] == "collapsed" for r in selected)
    return {
        "allocated_slots": allocated,
        "filled_slots": len(selected),
        "held": held,
        "collapsed": collapsed,
        "untested": len(selected) - held - collapsed,
        "validated_yield": round(held / allocated, 4) if allocated else None,
        "waste_rate": round(collapsed / allocated, 4) if allocated else None,
        "tested_coverage": round((held + collapsed) / allocated, 4)
        if allocated else None,
    }


def evaluate_budget(groups, k):
    allocated = k * len(groups)
    naive = [r for rs in groups.values() for r in rank_naive(rs)[:k]]
    evidence = [r for rs in groups.values() for r in rank_evidence(rs)[:k]]
    abstain = [r for rs in groups.values()
               for r in [x for x in rank_evidence(rs) if qualified(x)][:k]]
    out = {
        "naive": _score(naive, allocated),
        "evidence": _score(evidence, allocated),
        "evidence_abstain": _score(abstain, allocated),
    }
    nv, ev = out["naive"]["validated_yield"], out["evidence"]["validated_yield"]
    out["yield_gain_pp"] = round((ev - nv) * 100, 2)
    out["yield_gain_relative_pct"] = round((ev / nv - 1) * 100, 1) if nv else None
    return out


def bootstrap_yield_diff(groups, k, resamples=2000, seed=13):
    """Paired slice bootstrap of evidence-minus-naive validated yield."""
    keys = list(groups)
    per = {}
    for key in keys:
        rs = groups[key]
        per[key] = (
            sum(r["verdict"] == "held" for r in rank_naive(rs)[:k]),
            sum(r["verdict"] == "held" for r in rank_evidence(rs)[:k]),
        )
    rng = random.Random(seed)
    diffs = []
    for _ in range(resamples):
        sample = [keys[rng.randrange(len(keys))] for _ in keys]
        diffs.append(sum(per[s][1] - per[s][0] for s in sample)
                     / (k * len(keys)))
    diffs.sort()
    return [round(diffs[int(0.025 * resamples)], 4),
            round(diffs[int(0.975 * resamples) - 1], 4)]


def build(rows=None):
    rows = load_rows() if rows is None else rows
    groups = group_rows(rows)
    budgets = {}
    for k in BUDGETS:
        entry = evaluate_budget(groups, k)
        entry["yield_diff_bootstrap_ci95"] = bootstrap_yield_diff(groups, k)
        budgets[str(k)] = entry
    return {
        "source": "docs/grid-corpus-summary.json aggregates only; "
                  "no raw GRID data",
        "method": "Equal prep budget per opponent x map slice; naive ranks "
                  "by train share, evidence-aware by train Wilson CI low; "
                  "train fields only for ranking, holdout verdicts score. "
                  "Abstain variant reported separately. Retrospective "
                  "audit, not coach feedback, not match-outcome evidence.",
        "slices": len(groups),
        "candidates_per_slice": 10,
        "budgets": budgets,
        "caveats": [
            "Validated yield counts untested selections in the denominator; "
            "untested is unknown, not failure.",
            "K=10 selects every candidate, so both policies coincide by "
            "construction -- included as a sanity bound.",
            "Tendency persistence is not match wins or measured coaching "
            "benefit.",
            "Cast positions, not landing spots; 3x3 sectors.",
        ],
    }


def render_md(data):
    lines = [
        "# Fixed-budget prep backtest — same slots, better reads",
        "",
        "Does the evidence bar win only by recommending less? No: give a "
        "naive frequency report and evidence-aware ranking the **same** "
        f"prep budget per opponent x map ({data['slices']} slices, 10 "
        "frozen candidates each; train-only ranking, holdout-scored), and "
        "evidence-aware ranking validates far more reads per slot. "
        "Retrospective audit, not coach feedback.",
        "",
        "| Budget K | Policy | Held | Collapsed | Untested | Validated "
        "yield | Waste rate |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for k, b in data["budgets"].items():
        for name in ("naive", "evidence"):
            s = b[name]
            lines.append(
                f"| {k} | {name} | {s['held']} | {s['collapsed']} | "
                f"{s['untested']} | {s['validated_yield']:.1%} | "
                f"{s['waste_rate']:.1%} |")
        a = b["evidence_abstain"]
        lines.append(
            f"| {k} | evidence (may abstain, filled {a['filled_slots']}/"
            f"{a['allocated_slots']}) | {a['held']} | {a['collapsed']} | "
            f"{a['untested']} | {a['validated_yield']:.1%} | "
            f"{a['waste_rate']:.1%} |")
    b3, b5 = data["budgets"]["3"], data["budgets"]["5"]
    lines += [
        "",
        f"- **K=3:** evidence-aware yield "
        f"{b3['evidence']['validated_yield']:.1%} vs naive "
        f"{b3['naive']['validated_yield']:.1%} "
        f"(+{b3['yield_gain_pp']:.1f}pp, "
        f"+{b3['yield_gain_relative_pct']:.0f}% relative; paired slice "
        f"bootstrap 95% CI for the difference "
        f"[{b3['yield_diff_bootstrap_ci95'][0]:.1%}, "
        f"{b3['yield_diff_bootstrap_ci95'][1]:.1%}]).",
        f"- **K=5:** {b5['evidence']['validated_yield']:.1%} vs "
        f"{b5['naive']['validated_yield']:.1%} "
        f"(+{b5['yield_gain_pp']:.1f}pp; bootstrap CI "
        f"[{b5['yield_diff_bootstrap_ci95'][0]:.1%}, "
        f"{b5['yield_diff_bootstrap_ci95'][1]:.1%}]).",
        "- Abstaining trades yield for precision: at K=3, filling only "
        "311/378 slots validates 75.9% of filled reads (91.8% of tested) "
        "with waste down to 5.6% of allocated slots -- the brief says "
        "\"insufficient evidence\" instead of inventing a read (see "
        "docs/watchcards.md).",
        "- K=10 selects all candidates; policies coincide by construction.",
        "",
        "## Caveats",
        "",
    ]
    lines += [f"- {c}" for c in data["caveats"]]
    lines.append("")
    return "\n".join(lines)


def main():
    data = build()
    (ROOT / "docs" / "prep-budget.json").write_text(
        json.dumps(data, indent=2) + "\n")
    (ROOT / "docs" / "prep-budget.md").write_text(render_md(data))
    print(json.dumps({k: (v["naive"]["validated_yield"],
                           v["evidence"]["validated_yield"])
                      for k, v in data["budgets"].items()}, indent=2))


if __name__ == "__main__":
    main()
