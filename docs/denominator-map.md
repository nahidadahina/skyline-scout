# Denominator map — every headline number, one population each

Judges see 817, 126, 1,260, 438, 209, 378 and 311 in different places.
They are different populations, not contradictions. This page maps each
number to its denominator.

| Number | Population | Where it is used |
|---|---|---|
| 817 | All GRID series in the corpus (1,342,453 utility casts) | Corpus scale |
| 126 | Opponent × map slices with ≥8 series, frozen for holdout | Backtest matchups |
| 1,260 | Frozen tendencies across the 126 slices (10 per slice) | Candidate pool |
| 739 | Tendencies with a holdout sample (457 held + 282 collapsed); 521 untested stay out | Held-rate denominator: 457/739 = 61.8% |
| 438 | Tested league-default tendencies (349 held) | 349/438 = 79.7% |
| 209 | Tested team-specific tendencies (66 held) | 66/209 = 31.6% |
| 613 | League-unknown tendencies in the 1,260 pool (labels exist only for tested tendencies) | Retrospective floor caveat |
| 378 | Allocated prep slots per policy (126 matchups × K=3), untested included | Yield denominator: Scout 253/378 = 66.9%, naive 151/378 = 40.0%, strong baseline 249/378 = 65.9% |
| 311 | Filled watchcard slots of the 378 (67 honestly blank); also 255/311 carry a counterexample reference | Delivered briefs, not yield |
| 301/311 | Slots where Scout and the manual support-gate path agree | Divergence audit |
| 10 → 8 | Scout-only divergent slots: 10 selected, 8 holdout-tested (8/8 held), 2 untested and excluded from the held rate | Divergence audit; manual-only 10 selected, 7 tested (5/7 held) |

Rules that keep these honest: untested is unknown, not failure, and stays
in the 378 yield denominator; held rates use tested denominators only
(739, 438, 209); cohort labels are retrospective, so team-specific shares
of all 378 slots are floors. Validated yield is not a win rate.
