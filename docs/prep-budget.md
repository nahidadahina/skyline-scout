# Fixed-budget prep backtest — same slots, better reads

Does the evidence bar win only by recommending less? No: give a naive frequency report and evidence-aware ranking the **same** prep budget per opponent x map (126 slices, 10 frozen candidates each; train-only ranking, holdout-scored), and evidence-aware ranking validates far more reads per slot. Retrospective audit, not coach feedback.

| Budget K | Policy | Held | Collapsed | Untested | Validated yield | Waste rate |
|---:|---|---:|---:|---:|---:|---:|
| 3 | naive | 151 | 66 | 161 | 40.0% | 17.5% |
| 3 | evidence | 253 | 39 | 86 | 66.9% | 10.3% |
| 3 | evidence (may abstain, filled 311/378) | 236 | 21 | 54 | 62.4% | 5.6% |
| 5 | naive | 243 | 114 | 273 | 38.6% | 18.1% |
| 5 | evidence | 350 | 89 | 191 | 55.6% | 14.1% |
| 5 | evidence (may abstain, filled 396/630) | 285 | 38 | 73 | 45.2% | 6.0% |
| 10 | naive | 457 | 282 | 521 | 36.3% | 22.4% |
| 10 | evidence | 457 | 282 | 521 | 36.3% | 22.4% |
| 10 | evidence (may abstain, filled 420/1260) | 297 | 42 | 81 | 23.6% | 3.3% |

- **K=3:** evidence-aware yield 66.9% vs naive 40.0% (+27.0pp, +68% relative; paired slice bootstrap 95% CI for the difference [22.0%, 32.0%]).
- **K=5:** 55.6% vs 38.6% (+17.0pp; bootstrap CI [13.5%, 20.6%]).
- Abstaining trades yield for precision: at K=3, filling only 311/378 slots validates 75.9% of filled reads (91.8% of tested) with waste down to 5.6% of allocated slots -- the brief says "insufficient evidence" instead of inventing a read (see docs/watchcards.md).
- K=10 selects all candidates; policies coincide by construction.

## Caveats

- Validated yield counts untested selections in the denominator; untested is unknown, not failure.
- K=10 selects every candidate, so both policies coincide by construction -- included as a sanity bound.
- Tendency persistence is not match wins or measured coaching benefit.
- Cast positions, not landing spots; 3x3 sectors.
