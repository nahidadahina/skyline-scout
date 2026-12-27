# Evaluation protocol — full-sample paired ledger (frozen before running, 2026-12-27)

Per gpt-6.3-astra r45 advice. Reuse exactly the existing fixed-budget
comparison (docs/prep-budget.md): K=3 slots per opponent x map slice,
126 slices, naive ranks by train share, evidence-aware ranks by train
Wilson CI low, train fields only for ranking, frozen holdout verdicts
score, untested stays in the denominator. No new filters, no best-team
selection, no threshold sweep.

Paired unit: one slice. Per-slice difference = evidence held count
minus naive held count (out of 3 allocated slots; also reported in pp
of validated yield). Disclose all: wins / ties / losses, median and
mean difference, sample size, missing slices.

Success gate (predeclared): median paired difference > 0 AND wins >
losses — only then claim cross-sample consistency. Failure gate: if
not met, keep only the aggregate 66.9% vs 40.0% claim and state the
gain may be concentrated. If paired data cannot be recovered, cancel
the item rather than invent a new experiment.
