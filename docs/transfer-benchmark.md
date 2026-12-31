# Transfer benchmark — does the discipline travel?

No paid data, no human feedback, no new collection: this page re-reads
audits already in the repo as a before/after transfer check, with
reproduce commands. Honest label: retrospective, same licensed corpus,
not an external deployment.

| Transfer axis | Result (existing audit) | Source |
|---|---|---|
| Naive → evidence ranking (same 378 slots) | 40.0% → 66.9% validated (+27.0pp, CI [22,32]) | docs/prep-budget.md |
| Naive → simple support gate | 40.0% → 65.9% (96% of gap is discipline, not model) | docs/strong-baseline-challenge.md |
| League-default vs team-specific reads | 79.7% (349/438) vs 31.6% (66/209) held | docs/distinctiveness-audit.md |
| Budget sensitivity | K=3 +27.0pp, K=5 +17.0pp, K=10 0 by construction | docs/budget-sensitivity.md |
| Workflow transfer | median 56 counted manual ops → 2 actions (counts, not time) | docs/workflow-cost.md |

Reproduce: `python3 tools/reproduce_headline.py` (28/28, receipt line).
What this does NOT show: transfer to a new league, patch, or live
coaching use — no real landing spots (cast/aim only) and no coach
feedback; both limits stay on the label.
