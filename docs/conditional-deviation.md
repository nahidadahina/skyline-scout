# Conditional deviation — does context widen the team-vs-league gap?

Question: the corpus act analysis found team-specific zones are rare unconditionally (most act tendencies share the league zone). Does conditioning on match context — round phase, score state, half, pistol cycle — make a team's deviation from the league baseline stronger on unseen series? Attack/defense is already conditioned in the corpus frame, so it is not re-tested here.

## Predeclared design (fixed before computing outcomes)

- Same frame as [CORPUS.md](CORPUS.md): 126 team x map slices with >= 8 series, tendencies frozen on the first ceil(2n/3) series, top-5 abilities per side (1260 frozen tendencies; 1,342,453 utility casts parsed, reconciling with the corpus total).
- Four families, all reported including negative results: **round_phase** (cast time relative to freezetime end: setup = before it ended, early = 0-20s, mid = 20-50s, late = >50s); **score_state** (caster's team score minus opponent score at the start of the cast's round); **half** (round number 1-12 / 13-24 / 25+); **pistol_cycle** (rounds 1,13 / rounds 2,14 / all other rounds (overtime counts as rest)).
- Per tendency x bucket: conditional team zone = modal sector of the team's train casts in the bucket; conditional league zone = modal sector of other teams' train casts in the same bucket (corpus league definition: faced opponents in the slice's train series). Both scored on the team's holdout casts in that bucket.
- Eligibility fixed a priori: team train bucket >= 10, league train bucket >= 10, holdout bucket >= 5 casts. Coverage is reported; excluded units are counted in the JSON.
- Primary metric: cast-weighted (team − league) holdout share difference under conditioning **minus** the unconditional difference on exactly the same holdout casts (paired gain). Uncertainty: cluster bootstrap over tendencies (2,000 reps, seed 20261227). Per-bucket rows are descriptive only; with four families, a marginal 95% CI is not conclusive on its own.
- Post-round casts (after team-won-round) are excluded from conditional buckets but kept in the unconditional freeze; unknown-bucket casts are excluded per family. Modal ties break alphabetically (deterministic).

## Headline: paired gain by family

| Family | Units | Holdout casts | Coverage | Diff unconditional | Diff conditional | Gain | Gain 95% CI | Different-zone rate (cond vs uncond) |
|---|---|---|---|---|---|---|---|---|
| round_phase | 439 | 10,120 | 71.5% | +0.30pp | +0.57pp | **+0.28pp** | [-0.25pp, +0.91pp] | 13.9% vs 8.4% |
| score_state | 422 | 7,792 | 55.1% | +0.94pp | +2.95pp | **+2.01pp** | [+0.44pp, +3.52pp] | 13.7% vs 8.3% |
| half | 391 | 8,656 | 61.2% | +0.99pp | +3.96pp | **+2.97pp** | [+1.35pp, +5.02pp] | 13.3% vs 8.7% |
| pistol_cycle | 401 | 10,390 | 73.5% | +1.37pp | +1.53pp | **+0.16pp** | [-0.42pp, +0.86pp] | 12.7% vs 10.2% |

Reading: gain > 0 means conditioning widened the team-vs-league gap on holdout casts; gain ≈ 0 or < 0 means the extra split bought nothing (or cost sample size) once both sides get the same conditioning. Different-zone rate rising without gain means zones diverge more often but not more accurately.

## Interpretation (mechanism, not just the headline)

Where gain is positive it comes mostly from the *league* side: the conditional team zone rarely moves (changed in round_phase 8.4%, score_state 1.2%, half 1.0%, pistol_cycle 1.0% of units) and the team's own holdout share barely changes, while the conditional league zone moves more often and its holdout share falls — conditioning shrinks the league train bucket (faced opponents only), so its modal zone is estimated worse. The widened gap is therefore evidence that a *conditional league baseline* is weaker, not that the team became more predictable in absolute terms. Unit gains are also concentrated: most units gain exactly zero (zones unchanged) and a small minority carries the family total, which the cluster-bootstrap CI reflects. Families cover different eligible subsets (coverage column), so gains are not directly comparable across families. Buckets with no eligible units at the predeclared thresholds (e.g. overtime) are unsupported by this data at this sample size, not evidence of no effect.

## round_phase

cast time relative to freezetime end: setup = before it ended, early = 0-20s, mid = 20-50s, late = >50s. Candidate units 1,540 (14,145 holdout casts); eligible 439 units / 10,120 casts (coverage 71.5%); excluded holdout_below_min 858, league_train_below_min 103, team_train_below_min 140.

Cast-weighted holdout shares: team 75.6% vs league 75.1% conditional; team 74.7% vs league 74.4% unconditional on the same casts. Gain **+0.28pp** (95% CI [-0.25pp, +0.91pp]); unit gains positive / zero / negative: 17 / 403 / 19. Conditional team zone differs from the unconditional zone in 8.4% of units; league zone changes in 11.6%.

Different-zone subset (conditional team zone != league zone): 61 units, 1,019 casts, team 40.4% vs league 34.7%.

| Bucket | Units | Holdout casts | Team share | League share | Diff cond | Diff uncond | Gain | Diff-zone rate |
|---|---|---|---|---|---|---|---|---|
| setup | 226 | 6,582 | 77.6% | 77.3% | +0.33pp | +0.18pp | +0.15pp | 10.6% |
| early | 148 | 2,837 | 81.2% | 80.4% | +0.85pp | +0.63pp | +0.21pp | 4.0% |
| mid | 35 | 394 | 36.8% | 35.0% | +1.78pp | +0.51pp | +1.27pp | 40.0% |
| late | 30 | 307 | 31.6% | 30.0% | +1.63pp | -0.65pp | +2.28pp | 56.7% |

## score_state

caster's team score minus opponent score at the start of the cast's round. Candidate units 1,499 (14,145 holdout casts); eligible 422 units / 7,792 casts (coverage 55.1%); excluded holdout_below_min 672, league_train_below_min 199, team_train_below_min 206.

Cast-weighted holdout shares: team 66.6% vs league 63.7% conditional; team 67.0% vs league 66.1% unconditional on the same casts. Gain **+2.01pp** (95% CI [+0.44pp, +3.52pp]); unit gains positive / zero / negative: 27 / 382 / 13. Conditional team zone differs from the unconditional zone in 1.2% of units; league zone changes in 8.5%.

Different-zone subset (conditional team zone != league zone): 58 units, 1,272 casts, team 47.8% vs league 29.7%.

| Bucket | Units | Holdout casts | Team share | League share | Diff cond | Diff uncond | Gain | Diff-zone rate |
|---|---|---|---|---|---|---|---|---|
| leading | 182 | 3,737 | 67.1% | 63.1% | +4.04pp | +0.48pp | +3.56pp | 18.1% |
| tied | 39 | 455 | 64.4% | 62.4% | +1.98pp | -1.32pp | +3.30pp | 17.9% |
| trailing | 201 | 3,600 | 66.4% | 64.4% | +1.94pp | +1.69pp | +0.25pp | 9.0% |

## half

round number 1-12 / 13-24 / 25+. Candidate units 1,102 (14,145 holdout casts); eligible 391 units / 8,656 casts (coverage 61.2%); excluded holdout_below_min 414, league_train_below_min 146, team_train_below_min 151.

Cast-weighted holdout shares: team 68.9% vs league 64.9% conditional; team 68.5% vs league 67.5% unconditional on the same casts. Gain **+2.97pp** (95% CI [+1.35pp, +5.02pp]); unit gains positive / zero / negative: 22 / 364 / 5. Conditional team zone differs from the unconditional zone in 1.0% of units; league zone changes in 6.1%.

Different-zone subset (conditional team zone != league zone): 52 units, 1,312 casts, team 51.4% vs league 25.2%.

| Bucket | Units | Holdout casts | Team share | League share | Diff cond | Diff uncond | Gain | Diff-zone rate |
|---|---|---|---|---|---|---|---|---|
| first | 235 | 5,499 | 69.3% | 66.2% | +3.07pp | +0.85pp | +2.22pp | 11.5% |
| second | 156 | 3,157 | 68.1% | 62.6% | +5.51pp | +1.24pp | +4.28pp | 16.0% |
| overtime | 0 | 0 | N/A | N/A | N/A | N/A | N/A | N/A |

## pistol_cycle

rounds 1,13 / rounds 2,14 / all other rounds (overtime counts as rest). Candidate units 1,426 (14,145 holdout casts); eligible 401 units / 10,390 casts (coverage 73.5%); excluded holdout_below_min 840, league_train_below_min 78, team_train_below_min 107.

Cast-weighted holdout shares: team 68.9% vs league 67.3% conditional; team 69.0% vs league 67.6% unconditional on the same casts. Gain **+0.16pp** (95% CI [-0.42pp, +0.86pp]); unit gains positive / zero / negative: 7 / 387 / 7. Conditional team zone differs from the unconditional zone in 1.0% of units; league zone changes in 3.5%.

Different-zone subset (conditional team zone != league zone): 51 units, 1,063 casts, team 44.7% vs league 29.7%.

| Bucket | Units | Holdout casts | Team share | League share | Diff cond | Diff uncond | Gain | Diff-zone rate |
|---|---|---|---|---|---|---|---|---|
| pistol | 19 | 220 | 64.5% | 60.9% | +3.64pp | +1.36pp | +2.27pp | 31.6% |
| post_pistol | 13 | 92 | 44.6% | 62.0% | -17.39pp | -6.52pp | -10.87pp | 46.2% |
| rest | 369 | 10,078 | 69.2% | 67.5% | +1.66pp | +1.44pp | +0.22pp | 10.6% |

## Replication check and limitations

Unconditional freeze replicated inside this pipeline: 1260 tendencies (457 held / 282 collapsed / 521 untested); act grade 190 with league same-zone 173, different-zone 3, unknown 14 (compare docs/CORPUS.md; rare exact-tie league zones can differ by tie-break rule).

- League baseline = faced opponents in the slice's train series (corpus definition), not every team in the league; conditioning shrinks that sample further, which the eligibility thresholds and coverage numbers make visible.
- Positions are cast positions, not landing spots; zones are the neutral 3x3 sector grid. Score state is at round start, not at cast time within the round. Overtime rounds count as 'rest' in pistol_cycle and swap sides each round.
- Conditioning can only help if the conditional modal zone is estimated well enough on train data; the holdout scoring penalises overfitting automatically, so a null/negative gain is a real answer, not a pipeline failure.
- Only aggregates are published; per-unit rows in [conditional-deviation.json](conditional-deviation.json) recompute every headline number. Reproduce with `python3 tools/conditional_deviation.py` against the local GRID starter clone.
