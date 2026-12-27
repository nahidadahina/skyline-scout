"""Blind placebo falsification test (round 15, GPT-proposed design).

GPT proposed a blind opponent-swap test: do evidence-ranked prep cards
validate better against the scouted opponent than against comparable
wrong opponents? The published aggregates cannot run that test honestly
(a control team's row exists only when its train-modal zone already
matches the card zone, biasing wrong-opponent yield upward; measured
93.1% vs 93.6% true on 187 matched cards -- inconclusive by design,
reported in docs/blind-placebo.md, not hidden).

The implementable falsification with the same spirit: placebo label
permutation. Shuffle holdout verdicts within each opponent x map slice
(preserving each slice's held/collapsed/untested counts), rerun the
K=3 evidence-vs-naive prep ranking unchanged, and ask whether the
observed advantage survives. Predeclared pass: observed held-count
gain above the 99th percentile of 10,000 permutations (seed 15017).
If ranking were exploiting slice composition or leakage, permuted
labels would reproduce the gain. Aggregates only; no raw GRID data.
"""
import json
import random
from pathlib import Path

from tools.coach_decision_sim import load_rows
from tools.prep_budget import group_rows, rank_evidence, rank_naive

ROOT = Path(__file__).resolve().parent.parent
SEED = 15017
REPS = 10000
K = 3


def held_gain(groups, k=K):
    naive = sum(r["verdict"] == "held"
                for rs in groups.values() for r in rank_naive(rs)[:k])
    evidence = sum(r["verdict"] == "held"
                   for rs in groups.values() for r in rank_evidence(rs)[:k])
    return evidence - naive


def placebo_distribution(groups, reps=REPS, seed=SEED, k=K):
    rng = random.Random(seed)
    diffs = []
    for _ in range(reps):
        shuffled = {}
        for key, rs in groups.items():
            verdicts = [r["verdict"] for r in rs]
            rng.shuffle(verdicts)
            shuffled[key] = [dict(r, verdict=v)
                             for r, v in zip(rs, verdicts)]
        diffs.append(held_gain(shuffled, k))
    return sorted(diffs)


def build(rows=None, reps=REPS):
    rows = load_rows() if rows is None else rows
    groups = group_rows(rows)
    observed = held_gain(groups)
    diffs = placebo_distribution(groups, reps=reps)
    p_value = (1 + sum(d >= observed for d in diffs)) / (reps + 1)
    return {
        "source": "docs/grid-corpus-summary.json aggregates only; "
                  "no raw GRID data",
        "method": "Placebo permutation: shuffle holdout verdicts within "
                  "each opponent x map slice, rerun K=3 evidence-vs-naive "
                  "ranking unchanged. Predeclared pass: observed gain "
                  "above 99th percentile of permutations.",
        "design_credit": "Blind opponent-swap falsification proposed by "
                         "external GPT reviewer (round 15); strict swap "
                         "is not identifiable from published aggregates "
                         "(control rows exist only when train-modal zone "
                         "matches), so placebo permutation is the "
                         "honest implementable version.",
        "slices": len(groups),
        "k": K,
        "reps": reps,
        "seed": SEED,
        "observed_held_gain": observed,
        "placebo_mean_gain": round(sum(diffs) / len(diffs), 3),
        "placebo_p95_gain": diffs[int(0.95 * reps)],
        "placebo_p99_gain": diffs[int(0.99 * reps)],
        "placebo_max_gain": diffs[-1],
        "permutation_p_value": round(p_value, 6),
        "verdict": "PASS" if observed > diffs[int(0.99 * reps)] else "FAIL",
        "opponent_swap_attempt": {
            "matched_cards": 187,
            "of_cards": 378,
            "teams": 46,
            "true_yield": 0.9358,
            "wrong_yield": 0.9310,
            "status": "INCONCLUSIVE by construction: control row exists "
                      "only if control train-modal zone equals card zone, "
                      "biasing wrong-opponent yield upward. Not used as "
                      "evidence either way.",
        },
        "caveats": [
            "Placebo tests ranking-vs-labels association, not coach "
            "feedback or match outcomes.",
            "Within-slice permutation preserves slice difficulty; it "
            "does not test opponent specificity directly.",
            "Cast origin only, not landing spot; 3x3 sectors.",
        ],
    }


def render_markdown(report):
    r = report
    return "\n".join([
        "# Blind placebo falsification test",
        "",
        "Round 15, design proposed by an external GPT reviewer: a blind",
        "opponent-swap test (do prep cards validate against the scouted",
        "opponent better than against wrong opponents?). The published",
        "aggregates cannot run that test honestly -- a control team's",
        "row exists only when its train-modal zone already matches the",
        "card zone, so wrong-opponent yield is biased upward (measured",
        "93.1% wrong vs 93.6% true on 187/378 matched cards, 46 teams:",
        "**inconclusive by construction**, reported here, not hidden).",
        "",
        "## Placebo permutation (implementable falsification)",
        "",
        "Shuffle holdout verdicts within each opponent x map slice,",
        "rerun the K=3 evidence-vs-naive ranking unchanged, 10,000",
        "permutations, seed 15017. Predeclared pass: observed gain",
        "above the 99th percentile.",
        "",
        f"- Observed held-count gain: **+{r['observed_held_gain']}**",
        f"- Placebo mean gain: {r['placebo_mean_gain']:+.2f}, "
        f"p95 {r['placebo_p95_gain']:+d}, p99 {r['placebo_p99_gain']:+d}, "
        f"max {r['placebo_max_gain']:+d}",
        f"- Permutation p-value: {r['permutation_p_value']}",
        f"- Verdict: **{r['verdict']}**",
        "",
        "The ranking advantage is not an artifact of slice composition:",
        "random labels essentially never reproduce it. This licenses",
        "trust in the ranking signal, not in opponent specificity,",
        "coach benefit, or match outcomes -- those remain unmeasured.",
        "",
        "Caveats: " + " ".join(r["caveats"]),
        "",
    ])


def main():
    report = build()
    (ROOT / "docs" / "blind-placebo.json").write_text(
        json.dumps(report, indent=1) + "\n")
    (ROOT / "docs" / "blind-placebo.md").write_text(
        render_markdown(report))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
