# Evidence scope note (what each audit does and does not show)

- **Divergence audit** (`docs/divergence-audit.md`): lists every slot where
  Scout and the strong support-gate baseline disagree (10 vs 10, held 8/8
  vs 5/7 tested). It is a descriptive slot-by-slot comparison, not a causal
  counterfactual intervention; small counts, no significance claimed.
- **Blind placebo** (`docs/blind-placebo.md`): shuffles holdout verdict
  labels within slices (10,000 permutations, p=0.0001). It tests the
  ranking-vs-labels association, not opponent identity. The true
  opponent-swap test was attempted and is inconclusive by construction
  (wrong-opponent yield biased upward, 93.1% vs 93.6%), reported openly.
  Opponent specificity therefore remains unproven; the measured net
  contribution of team-specific picks is 5.9%.

Neither audit licenses claims about coach benefit or match outcomes.
