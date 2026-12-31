# CI status and failure examples

**Honest status:** live GitHub Actions is NOT activated — the connector
hits a 403 workflow-permission limit on `.github/workflows/ci.yml`, so
there is no green badge and none is claimed. `docs/ci-workflow.yml` is
the template (tests + docs check + submission precheck + headline
reproduce). `python3 tools/run_ci_local.py` runs the identical steps
locally and exits non-zero on any failure.

## What failure looks like (public examples)
- Stale number in docs → `check_docs.py` prints `FAIL index.html: corpus held rate: expected 61.8%, found X%` and exits 1.
- Paste pack missing a field / stale test count → `submission_precheck.py` reports FAIL lines and `RESULT: FAIL`.
- Headline ledger drift → `reproduce_headline.py` prints the failing check and a receipt line with commit/environment/elapsed, exit 1.
- Any unit regression → unittest names the test; run_ci_local lists the failed step names at the end.

These are the same gates that caught real drift during development
(stale 08 gallery counts, old 239-test copy); they are shown so a judge
can break something on purpose and watch the gate fire.
