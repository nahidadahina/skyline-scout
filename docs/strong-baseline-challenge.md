# Strong-baseline challenge — does Scout beat a support-aware analyst?

Predeclared before running (full rules in the docstring of `tools/strong_baseline_challenge.py`): same 126 opponent x map slices, same 10 frozen candidates per slice, same K=3 filled slots (378 allocated per policy, no abstention), ranking from pre-freeze train fields only, holdout verdicts score only, untested stays in the denominator. Prior-coverage check: prep-budget / paired-ledger / counterfactual-prep compare only naive share vs Wilson CI low; coach-decision-sim uses unequal threshold policies; blind-placebo permutes labels; default-aware is a Wilson variant (NO-SHIP); replacement-audit tests specificity-first. A same-budget support-first baseline was not covered. All predeclared policies are reported below, whatever the outcome. Reproduction gate passed: naive 151/66/161 and Scout 253/39/86 held/collapsed/untested.

| Policy | Held | Collapsed | Untested | Yield (held/378) | Waste | Tested coverage | Held among tested |
|---|---:|---:|---:|---:|---:|---:|---:|
| Naive frequency (train share) | 151 | 66 | 161 | 40.0% | 17.5% | 57.4% | 69.6% |
| Scout evidence ranking (Wilson CI low) | 253 | 39 | 86 | 66.9% | 10.3% | 77.2% | 86.6% |
| PRIMARY strong baseline: support-gated frequency (n>=12, then share) | 249 | 39 | 90 | 65.9% | 10.3% | 76.2% | 86.5% |
| Sensitivity A: pure support-first (n, then share) | 243 | 55 | 80 | 64.3% | 14.5% | 78.8% | 81.5% |
| Sensitivity B: modal cast count (train hits, then share) | 253 | 46 | 79 | 66.9% | 12.2% | 79.1% | 84.6% |

## Paired comparisons (126 slices, bootstrap 10,000, seed 20261231)

- Primary baseline vs naive: 249 vs 151 held (+98 slots, +25.93pp, 95% CI [+20.37, +31.48]pp; slice W/T/L 75/46/5). The primary baseline alone captures 96.1% of Scout's +102-slot gain over naive.
- Scout vs primary baseline: 253 vs 249 held (+4 slots, +1.06pp, 95% CI [-1.32, +3.44]pp; slice W/T/L 13/104/9; identical picks 329/378 = 87.0%).
- Scout vs pure support-first (n, then share): 253 vs 243 held (+10 slots, +2.65pp, 95% CI [-0.79, +6.08]pp; slice W/T/L 22/89/15; identical picks 269/378).
- Scout vs modal cast count (train hits, then share): 253 vs 253 held (+0 slots, +0.00pp, 95% CI [-2.91, +2.91]pp; slice W/T/L 15/95/16; identical picks 291/378).

## Honest reading

Scout's point estimate stays ahead, but the paired bootstrap CI includes 0, so an incremental yield over this simple support-aware analyst is not demonstrated on this reused holdout.

Sensitivity check, also predeclared: pure support-first validates 243/378 and modal-cast-count ties Scout on held reads (253/378) with more collapsed picks (46 vs 39), so Scout's clearest remaining edge over the simplest count rule is waste avoidance, not yield. This narrows, and does not erase, the fixed-budget result: naive frequency ranking really does waste slots on thin samples, and any support-aware rule recovers most of that. What Scout must then justify is the remaining gap plus the workflow around the ranking (abstention, fragility labels, exportable brief), not the full +27.0pp as if no analyst would ever check sample size. Retrospective audit on a reused holdout; validated yield is not win rate, prediction accuracy, coach adoption, or time saved. Cast origin, not landing spot.

## Paste-ready wording (for the copy pack; not yet pasted)

> We also challenged Scout against a stronger baseline than naive frequency ranking: a support-gated analyst who first requires train sample >= 12, then ranks by train share, with the same 3 slots per matchup and the same candidate pool. That simple rule already validates 249/378 reads (65.9%), versus 151/378 (40.0%) for naive ranking and 253/378 (66.9%) for Scout's Wilson-CI ranking — so support gating alone captures 96% of the +27.0pp headline gap, and Scout's remaining edge over the strong baseline is +1.1pp (paired slice bootstrap 95% CI [-1.3, +3.4]pp, 126 slices). Scout's point estimate stays ahead, but the paired bootstrap CI includes 0, so an incremental yield over this simple support-aware analyst is not demonstrated on this reused holdout. Validated yield counts untested reads in the denominator and is not a win rate.

中文对照：我们还用比朴素频率排序更强的基线挑战了 Scout：一位先要求训练样本 >= 12、再按训练占比排序的支持度门槛分析师，同为每场 3 槽、同一候选池。这个简单规则已能验证 249/378 条（65.9%），朴素排序为 151/378（40.0%），Scout 的 Wilson CI 排序为 253/378（66.9%）——仅支持度门槛就复制了 +27.0pp 标题差距的 96%，Scout 相对强基线的剩余优势为 +1.1pp（126 切片配对 bootstrap 95% CI [-1.3, +3.4]pp）。Scout 点估计仍领先，但配对 bootstrap 置信区间包含 0，因此在这份复用留出集上，尚未证明它相对这个简单支持度感知分析师有增量收益。验证收益把未测试读计入分母，不是胜率。

## Caveats

- Retrospective audit on a reused holdout; not independent out-of-sample confirmation.
- Validated yield is held reads per allocated slot, not win rate, prediction accuracy, coach adoption, or time saved.
- Untested stays in the denominator; untested is unknown, not failure.
- Ranking uses pre-freeze train fields only; league-zone and holdout fields never rank.
- Cast origin, not landing spot; 3x3 sectors.

## Decision-grade reading (added 2026-12-31, post-hoc, no non-inferiority claim)

- **Minimum detectable effect:** the paired CI half-width is about
  2.4pp (SE approx 1.2pp over 126 slices), so this design can only
  reliably detect differences of roughly 3.4pp or larger at 80% power
  (approx 2.8 x SE). The observed +1.1pp is below that floor; detecting
  an effect of that size would need on the order of ten times as many
  slices. Absence of significance here is a power statement, not proof
  of equivalence, and no non-inferiority margin was predeclared, so
  none is claimed.
- **Cost side of the trade:** at equal validated yield within noise,
  the counted-operation cost differs by design: manual median 56
  operations vs 2 user actions per matchup for the same deliverable
  spec ([workflow-cost.md](workflow-cost.md); operation counts, not
  measured time). The decision Scout supports is therefore about
  default discipline and auditability at lower operating cost, not
  about a demonstrated yield edge over a careful analyst.
- **Applicability boundary:** conclusions cover this corpus, this
  3-slot budget, and tendencies with pre-freeze train support; they do
  not extend to landing spots (cast/aim origin only), live matches,
  or coach adoption, none of which were measured.
