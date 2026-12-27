# Full-sample paired ledger (K=3, protocol frozen before running)

Protocol: docs/EVALUATION_PROTOCOL.md (same budget/baseline/split/metric
as docs/prep-budget.md; no new filters). Paired unit = one opponent x
map slice, difference = evidence held minus naive held out of 3 slots.

- Slices: 126 (missing: 0)
- Wins / ties / losses: **78 / 44 / 4**
- Median paired difference: **+1 held slot** (+33.3pp of slice yield)
- Mean: +0.81 slots; total +102 held slots (253 vs 151)
- Predeclared gate (median > 0 and wins > losses): **PASS** — the
  aggregate 66.9% vs 40.0% advantage is consistent across slices, not
  concentrated in a few matchups.

Retrospective audit on frozen holdout verdicts; not match outcomes,
coach adoption, or prediction accuracy. Data: docs/paired-ledger.json.
