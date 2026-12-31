# Prep-budget sensitivity (existing frozen results, no new selection)

Question: does the three-slot conclusion depend on choosing K=3?
Answer from the already-frozen fixed-budget backtest (`docs/prep-budget.md`,
126 slices, train-only ranking, holdout-scored; retrospective audit, not
coach feedback):

| Budget K | Naive yield | Evidence-aware yield | Gap |
|---:|---:|---:|---:|
| 3 | 40.0% (151/378) | 66.9% (253/378) | +27.0pp, 95% CI [22.0, 32.0]pp |
| 5 | 38.6% (243/630) | 55.6% (350/630) | +17.0pp, 95% CI [13.5, 20.6]pp |
| 10 | 36.3% (457/1260) | 36.3% (457/1260) | 0 by construction (all candidates selected) |

The gap narrows as budget grows, as expected: with more slots both policies
are forced into weaker reads. K=3 is the product's stated prep budget, not a
searched optimum; K=1/2/4 were not computed and are not claimed. Untested
counts in the denominator; untested is unknown, not failure. Cast positions,
not landing spots.
