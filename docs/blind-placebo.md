# Blind placebo falsification test

Round 15, design proposed by an external GPT reviewer: a blind
opponent-swap test (do prep cards validate against the scouted
opponent better than against wrong opponents?). The published
aggregates cannot run that test honestly -- a control team's
row exists only when its train-modal zone already matches the
card zone, so wrong-opponent yield is biased upward (measured
93.1% wrong vs 93.6% true on 187/378 matched cards, 46 teams:
**inconclusive by construction**, reported here, not hidden).

## Placebo permutation (implementable falsification)

Shuffle holdout verdicts within each opponent x map slice,
rerun the K=3 evidence-vs-naive ranking unchanged, 10,000
permutations, seed 15017. Predeclared pass: observed gain
above the 99th percentile.

- Observed held-count gain: **+102**
- Placebo mean gain: +0.07, p95 +15, p99 +21, max +32
- Permutation p-value: 0.0001
- Verdict: **PASS**

The ranking advantage is not an artifact of slice composition:
random labels essentially never reproduce it. This licenses
trust in the ranking signal, not in opponent specificity,
coach benefit, or match outcomes -- those remain unmeasured.

Caveats: Placebo tests ranking-vs-labels association, not coach feedback or match outcomes. Within-slice permutation preserves slice difficulty; it does not test opponent specificity directly. Cast origin only, not landing spot; 3x3 sectors.
