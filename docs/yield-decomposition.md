# Where the +27.0pp comes from — yield decomposition (post-hoc explanatory audit)

Status: retrospective, explanatory decomposition of the already-frozen
fixed-budget result in `docs/prep-budget.md`. Nothing was re-ranked,
re-thresholded, or re-scored. The frozen tendencies, train/holdout
split, K=3 budget, naive baseline rule (rank by train share), and
evidence ranking are exactly as previously declared. This page only
explains the composition of a result that already existed; it is not
a new experiment and adds no new inferential claim.

## The accounting identity (K=3, 126 slices, 378 slots per policy)

| Policy | Held | Collapsed | Untested | Yield (held/378) |
|---|---:|---:|---:|---:|
| Naive frequency | 151 | 66 | 161 | 40.0% |
| Evidence ranking | 253 | 39 | 86 | 66.9% |
| Difference | **+102** | **−27** | **−75** | **+27.0pp** |

Denominator discipline: untested reads stay in the denominator for
both policies (untested = no holdout sample, unknown — not failure).
Missing holdout evidence is never imputed. The two policies select
different reads, so this is an accounting decomposition of slot
outcomes, not a claim that the same 75 reads were "converted".

Reading of the identity: of the +102 additional held slots, 75
(73.5%) correspond to slots that naive ranking spent on reads with
no holdout evidence at all, and 27 (26.5%) correspond to slots naive
ranking spent on reads that collapsed. Evidence ranking wins first
by not spending scarce prep slots where nothing can be verified.

## Coverage vs conditional quality (Shapley decomposition)

Yield = tested coverage × held rate among tested reads.

| Component | Naive | Evidence | Difference |
|---|---:|---:|---:|
| Tested coverage (tested/378) | 217/378 = 57.4% | 292/378 = 77.2% | +19.8pp |
| Held among tested | 151/217 = 69.6% | 253/292 = 86.6% | +17.1pp |
| Yield | 40.0% | 66.9% | +27.0pp |

Shapley split of the +27.0pp (interaction shared equally):

- **Coverage effect: +15.5pp (57%)** — choosing reads that actually
  have holdout evidence to check against.
- **Conditional-quality effect: +11.5pp (43%)** — among tested
  reads, the evidence-ranked picks held more often.

So the honest one-line claim is: **most of the gain is wasted-slot
avoidance, the rest is better picks among verifiable reads.** It is
not a claim that the system predicts tendencies 27% better, and it
is not a win-rate, accuracy, or time-saved measurement.

## Consistency at K=5 (same frozen ledger, larger budget)

Naive 243 held / 114 collapsed / 273 untested (38.6%) vs evidence
350 / 89 / 191 (55.6%): +107 held = 82 fewer untested + 25 fewer
collapsed. Same composition, smaller pp gain because a larger budget
forces both policies deeper into weak evidence. At K=10 both
policies select everything and coincide by construction.

## Abstention variant (precision over yield)

Filling only 311 of 378 slots: 236 held / 21 collapsed / 54 untested
among filled slots — 75.9% of filled reads validated, 91.8% of
tested filled reads held, waste 5.6% of allocated slots. The brief
says "insufficient evidence" instead of inventing a read.

## League-default vs team-specific context (candidate level, not K=3 picks)

From `docs/distinctiveness-audit.md` (all 1,260 frozen tendencies,
tested subsets): league-default held 349/438 = 79.7%; team-specific
held 66/209 = 31.6%; evidence-qualified subset 90.8% vs 50.0%.
Of 190 act-grade tendencies, 173 are same-zone league-default
confirmations, 14 have no baseline, 3 point elsewhere. This explains
*why* coverage-first ranking works — verifiable, league-consistent
reads are where holdout evidence exists — but it is candidate-level
context, not a per-pick attribution of the K=3 gain, and the
team-specific cohort's smaller median train sample (n=5 vs 55) is a
disclosed confounder. A per-pick cohort split of the 378 K=3 slots
was not computed here; claiming one without the ledger join would be
fabrication.

## Paste-ready honest wording (Devpost / README)

> Where does the +27.0pp come from? Mostly wasted-slot avoidance.
> Of the 102 extra validated reads (253 vs 151 of 378 slots), 75
> correspond to slots naive frequency ranking spent on reads with no
> holdout evidence at all, and 27 to reads that collapsed. A Shapley
> split attributes +15.5pp to choosing verifiable reads (tested
> coverage 77.2% vs 57.4%) and +11.5pp to better picks among tested
> reads (held 86.6% vs 69.6%). Post-hoc decomposition of the frozen
> result — selection under a prep budget, not prediction accuracy,
> win rate, or coach adoption.

中文对照：+27.0pp 主要来自少浪费槽位。102 条多验证的读里，75 条对应朴素排序花在完全没留出证据的读上，27 条对应已坍塌的读。Shapley 拆分：+15.5pp 来自选可验证的读，+11.5pp 来自已验证读里挑得更好。这是冻结结果的事后拆解，不是胜率或准确率。

## Boundaries

- Post-hoc explanatory audit on reused holdout verdicts; no new
  ranking, threshold, or filter was introduced or tuned.
- Slot-outcome accounting across two different selections; not a
  causal conversion claim about individual reads.
- Tendency persistence is not match wins, coaching benefit, or time
  saved. Cast positions, not landing spots; 3x3 sectors.
