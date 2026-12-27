# JetBrains evidence card — task, action, artefact, human check, decision

One checkable example per tool. This card deliberately does **not**
stack configuration files as proof of execution, does not count
redeemed licences or Yes/No form answers as evidence, and does not
attribute the current 335-test suite to any AI tool: 335 is the
project's engineering verification result
(`python3 -m unittest discover -s tests`), accumulated across human,
agent, Junie and Air work. Full ledger: [`../JETBRAINS_AI.md`](../JETBRAINS_AI.md).

## PyCharm — formatter run, with reproducible entry points (auxiliary)

| Field | Record |
|---|---|
| Task | Format the Python sources under the committed code-style scheme before the holdout work was reviewed. |
| JetBrains tool action | PyCharm Community Edition 2025.2.3 formatter (`bin/format.sh -s jetbrains-codestyle.xml`) ran on `analysis.py`, `app.py`, `tests/test_analysis.py`, `tools/generate_sample.py`: "4 file(s) scanned. 4 file(s) formatted." |
| Checkable artefact | The formatter output recorded in [`verification.log`](verification.log); the scheme in `jetbrains-codestyle.xml`. Shared `.run/` configurations and `requests/skyline-scout.http` are reproducible entry points for a fresh checkout ([`jetbrains-depth.md`](jetbrains-depth.md)), verified by launching the server and curl (valid `/api/report` 200, invalid `mode` 400) and by `tests/test_jetbrains_depth.py` — they are **not** claimed as a PyCharm GUI or HTTP Client GUI execution, and `.idea/` alone proves nothing. |
| Human check | Formatter output and the API responses were read back; formatting was never dressed up as an AI contribution, and no inspection result is claimed beyond the recorded test/AST checks in `docs/inspection/inspection-report.md`. |
| Release decision | Ship the formatted sources; keep PyCharm as auxiliary workflow evidence, not a headline claim. |

## Junie — one of six scoped CLI tasks (holdout review)

| Field | Record |
|---|---|
| Task | Junie CLI 26.12.2 (JetBrains AI Ultimate): review `holdout_validation`, add edge-case tests (empty train set, collapsing tendency, missing ability), fix bugs found; zero dependencies, headline numbers unchanged. |
| JetBrains tool action | Junie found and fixed chronological-split handling, observed-round counts and missing-sample confidence intervals, rejected negative training sizes, and added regression tests in `analysis.py`, `tools/validate.py`, `tests/test_analysis.py`. |
| Checkable artefact | The changed files and tests in the repository; suite 12 → 16 tests, all passing (`python3 -m unittest discover -s tests`); holdout headlines unchanged (poison-cloud 84% → 95%, boom-bot 76% → 25%). Recorded in [`../JETBRAINS_AI.md`](../JETBRAINS_AI.md). |
| Human check | The entrant's agent re-ran the full suite after the run and read the headline numbers back before accepting the change; each of the six Junie tasks was scoped to named files and independently re-verified the same way. |
| Release decision | Ship: the fixes and tests were kept. The other five tasks (cross-team comparison, corpus review, expansion review, docs checker, replay core) are listed in the ledger, not presented as six separate innovations. |

## JetBrains Air — main example PR #2, plus PR #1

| Field | Record |
|---|---|
| Task | Entrant-run Air cloud task (only this repository authorized): implement empirical-Bayes shrinkage ranking for zone tendencies — a production feature, not tests only — additively in `analysis.py` with tests, raw shares and headline numbers unchanged. |
| JetBrains tool action | Air (Junie cloud agent) implemented `shrunk_share` / `rank_tendencies_shrunk`, wired `tendencies_shrunk` into `analyze()`, and added unit tests; only `analysis.py` + `tests/test_analysis.py` changed. |
| Checkable artefact | [PR #2](https://github.com/nahidadahina/skyline-scout/pull/2), merged by the entrant (merge commit `1f45385`); worked example 3/3 shrinks 1.000 → 0.565 while 119/136 shrinks 0.875 → 0.827, reversing their ranking; suite 230 → 239 tests, all passing. The earlier, smaller Air task is [PR #1](https://github.com/nahidadahina/skyline-scout/pull/1) (Operator-profiling edge-case tests, 76 → 81, no production bug found). |
| Human check | The entrant personally logged in, authorized only `nahidadahina/skyline-scout`, reviewed the diff, and verified locally after syncing the merged files before relying on it. "PR merged" is not claimed as Air independently validating the product conclusions. |
| Release decision | Ship both PRs as merged; PR #2 is the main Air evidence because it changed production behaviour, PR #1 is supporting evidence. |

## Ship-gate attribution (corrected wording)

The external GPT reviewer **proposed** the thresholds and ship gates
for the four experiments in the Bonus story (Opening Handoff Cards,
Opponent Utility Clock, Opening Sector Recency, Early Utility Load),
with forecasts recorded in each experiment doc. The entrant and the
directing agent adopted and froze those gates before scoring,
implemented and evaluated the experiments here, and honoured the
four NO-SHIP verdicts without retuning. AI did not decide releases
on its own, and "four NO-SHIPs" scopes to those four experiments in
the story — later audits (distinctiveness, default-aware ranking,
calibrated confidence, player aim) also returned NO-SHIP and are
recorded separately. Corrected title: **"An AI reviewer proposed
the ship gates — we froze them, ran them, and honoured four
NO-SHIPs."**
