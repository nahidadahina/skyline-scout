# Leakage & mutation audit (2026-12-31, r6 workflow round)

## Time-travel (leakage) check — limited, disclosed
Public aggregates carry no per-series timestamps, so a date-ordered
train-before-holdout check cannot be re-run from the repo alone.
What is verifiable: ranking uses train fields only, holdout verdicts
only score (docs/prep-budget.json method, EVALUATION_PROTOCOL.md
frozen 2026-12-27). Residual risk: split chronology rests on the
original corpus build, not independently re-auditable here. Stated,
not hidden.

## Mutation spot-check (core module, downgraded scope)
4 hand-injected boundary mutations in analysis.py, tests.test_analysis:
- Wilson z 1.96 -> 1.0: NOT caught
- round_no < 1 -> < 0: NOT caught
- coordinate bound 100 -> 10: caught (26 errors)
- prior_strength <= 0 -> < 0: caught (1 failure)
Mutation score 2/4 on this spot-check. Test count (342) overstates
boundary sensitivity; disclosed as a known gap, no claim otherwise.
