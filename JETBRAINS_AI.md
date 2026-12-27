# JetBrains + AI workflow evidence

Honest record of what JetBrains tooling and AI assistance actually did
on Skyline Scout. Nothing here is claimed beyond what was run and
verified; pending items are labelled pending.

## Junie evidence card (30-second check)

| Item | Record |
|---|---|
| Tool | Junie CLI 26.12.2, JetBrains AI Ultimate (hackathon codes redeemed 2026-12-26) |
| Task given | Review `holdout_validation`, add edge-case tests (empty train set, collapsing tendency, missing ability), fix bugs found |
| Bugs Junie found & fixed | Chronological split handling, observed-round counts, missing-sample confidence intervals, negative training size rejection |
| Files changed | `analysis.py`, `tools/validate.py`, `tests/test_analysis.py` |
| Tests | 12 → **16, all passing** (`python3 -m unittest discover -s tests`), re-verified after the run |
| Headline numbers | Unchanged: poison-cloud 84% → 95% holdout, boom-bot 76% → 25% |
| JetBrains Air | Two real cloud tasks run by the entrant (2026-12-27): Operator profiling review PR #1 (76 → 81 tests) and empirical-Bayes shrinkage ranking PR #2 (230 → 239 tests) |

## Problem
Coaches need opponent utility/Operator tendencies as evidence, not
impressions: every claim must show hits/sample, a confidence interval,
and a concrete adjustment — and the tool must run offline with zero
dependencies so any judge can evaluate it.

## AI Assistance
- An AI coding agent (Muse) directed by the human entrant designed the
  statistics-first pipeline (zone assignment, Wilson intervals, timing
  buckets, evidence bar), wrote the Python/JS implementation and unit
  tests, and generated the labelled synthetic dataset.
- External GPT models (via a relay; identities as claimed by the relay)
  independently reviewed the product and code. Their concrete findings
  were implemented: strict CSV validation naming line+field, header
  normalisation, non-finite number rejection, per-player profiles,
  event-vs-round denominator clarity, self-scout mode, coach exports,
  and the tactical brief card.
- AI also drafted the Devpost copy and demo narration; the entrant
  reviewed pacing/vitality and ordered the v2 rework.

## JetBrains tooling (verified)
- **PyCharm Community Edition 2025.2.3** (free) was installed in the
  build environment; its formatter (`bin/format.sh` with the committed
  `jetbrains-codestyle.xml` scheme) formatted all four Python sources:
  `analysis.py app.py tests/test_analysis.py tools/generate_sample.py`
  — "4 file(s) scanned. 4 file(s) formatted." (see
  `docs/verification.log`).
- The committed `.idea/` project files let PyCharm open the project
  with the correct module/SDK settings; `docs/inspection/` holds the
  local inspection report.
- **Junie (JetBrains AI Ultimate, redeemed 2026-12-26):** Junie CLI
  26.12.2 was run against this repository with the task: review
  `holdout_validation`, add edge-case tests (empty train set, tendency
  collapsing in holdout, missing ability), fix bugs found. Junie
  corrected chronological split handling, observed-round counts and
  missing-sample confidence intervals, rejected negative training
  sizes, and added regression tests. Before: 12 tests. After:
  **16 tests, all passing** (`python3 -m unittest discover -s tests`),
  re-verified by the entrant's agent; holdout headline numbers
  unchanged (poison-cloud 84% -> 95%, boom-bot 76% -> 25%).
  JetBrains Air was used later; see the Air section below.

## Human Review
The entrant set the constraints (zero cost, zero dependencies, no
third-party game assets, no claim without evidence, honest synthetic
data), chose the category, reviewed the demo video, and owns final
submission under their own accounts. AI output was accepted only
after tests and numeric checks passed.

## Verified Result
- Unit tests: 184 tests, all passing (76 after Junie round 6, 81 after the Air task, +16 conditional-deviation, +53 feature-model/replay/decision-sim/prep/placebo tests)
  (52 after rounds 3-5, 23 after round 2)
  (`python3 -m unittest discover -s tests`); the inspection report in
  `docs/inspection/inspection-report.md` predates that round.
- Planted tendency recovered end-to-end: Trapwire in B Link
  121/168 events (72%, 95% CI 65–78%); Operator early peek 86%.
- Real GRID validation on three slices (Sentinels + Cloud9 + G2 Esports, Lotus)
  with chronological holdout: see `docs/VALIDATION.md`.
- Zero third-party packages; `python3 app.py` runs the full product.

## Junie round 2 — cross-team same-ability comparison (2026-12-26)

- **Task given to Junie CLI 26.12.2:** implement a cross-team
  same-ability tendency comparison for the dashboard — every team in
  the dataset side by side for one ability, with hits/sample, distinct
  rounds, Wilson 95% CI, a pooled all-teams baseline, delta vs pooled
  and CI-overlap flags — plus unit tests, zero dependencies kept. This
  was chosen over a round-replay scrubbing prototype because a single
  team's tendency cannot distinguish a team-specific tell from a
  league-wide meta habit; the comparison is what makes a tendency
  actionable, and it is testable as a pure function. Teams with no
  sample for the ability must be shown as "no sample — not 0%"
  (share/CI `None`), never as 0%; CI overlap is labelled descriptive,
  not a significance test.
- **Files Junie changed:** `analysis.py` (new pure function
  `compare_ability_across_teams`, wired into `analyze()` as
  `cross_team_comparison`, respecting map/side filters but comparing
  across all teams), `app.py` (`ability` query parameter passed
  through `/api/report`), `static/index.html`, `static/app.js`,
  `static/styles.css` (comparison card with ability selector, CI bars,
  pooled baseline row, explicit no-sample rows), and
  `tests/test_analysis.py` (7 new tests: three-team top zones with
  exact CI values and deterministic tie-break, missing-sample and
  pooled aggregation, auto-pick preferring the ability present in the
  most teams plus map/side filters, `analyze()` integration including
  unknown ability, empty/no-utility data, CI-overlap both outcomes,
  and the `/api/report` ability parameter).
- **Tests:** 16 → **23, all passing**
  (`python3 -m unittest discover -s tests`).
- **Verification (independent of Junie):** the entrant's agent diffed
  every changed file against a pre-run snapshot (only the six files
  above changed; no other project files were touched by Junie),
  re-ran the full suite (23 passing), ran `node --check static/app.js`,
  and sanity-checked the bundled sample end-to-end (e.g. Harbor/defense
  auto-picks Alarm Bot: Team Nova 108/168, 64%, 95% CI 57–71%, Team
  Quartz honestly shown as no sample). Junie additionally reported a
  frontend rendering check and an HTTP smoke test of the dashboard and
  unknown-ability report. Holdout headline numbers unchanged; zero
  third-party packages still holds.

## Junie rounds 3-5 — corpus sprint (2026-12-26/27)

Three further real Junie CLI 26.12.2 tasks, each scoped to named files,
each independently re-verified (full suite re-run, outputs checked
against committed aggregates):

- **Round 3 — corpus tool review.** Task: review the new
  `tools/corpus.py` (full-corpus GRID aggregate, holdout baselines,
  action grades), add `tests/test_corpus.py`, fix real bugs without
  changing schema/method. Junie fixed binomial extremes (p=0/p=1),
  zero-count tendencies, tie ranking (share rounded to 3dp before
  sample tie-break, matching `analysis.zone_tendencies`), zero
  confidence bounds, baseline precision, missing league evidence and
  no-holdout reports. 11 new tests; suite 36 (one pre-existing callout
  test then updated by the agent for the 12-map expansion).
- **Round 4 — expansion tools review.** Task: review
  `tools/expand_slices.py` + `tools/validate_expanded.py`, add
  `tests/test_tools.py`. Junie fixed timezone-aware series ordering,
  unnecessary raw-file checks for frozen slices, rounded-share verdict
  misclassification, misleading threshold display and tested-tendency
  totals; 7 new tests, no filename collisions across the 26 slices;
  suite 43, expansion dry-run clean (26 slices, 209 unique series).
- **Round 5 — docs consistency checker.** Task: create
  `tools/check_docs.py` verifying headline numbers in README/index
  against committed aggregate JSON (exit nonzero on mismatch), plus
  fixture tests. Junie delivered the checker (26 checks passing on the
  real repo) and `tests/test_check_docs.py`; suite **52, all passing**.

Verification independent of Junie: full suite re-run after each round
(36 → 43 → 52 passing); corpus extraction verified to reproduce all 26
committed slice aggregates exactly (`tools/corpus.py --check-slices`,
26/26) before the full 817-series run; headline corpus numbers
(1,342,453 casts, 457/282/521 verdicts, 61.8% held vs 61.1% league
baseline) read back from `docs/grid-corpus-summary.json`. JetBrains Air
Air followed later; see below.

## Junie round 6 — replay scrubbing core (2026-12-27)

- **Task given to Junie CLI 26.12.2:** implement the pure-logic core of
  an aggregate-derived round-replay scrubbing prototype, scoped to
  `analysis.py` + new `tests/test_replay.py` only, zero dependencies.
  Honesty constraint stated in the task: the repo has no per-frame or
  per-round replay data, only aggregate tendencies, so the data
  structures must carry explicit not-a-real-round labelling. Spec:
  `replay_timeline(tendencies, duration_s=100.0)` returning
  `source_kind: "aggregate_mean_cast_times"`, `is_real_round: False`
  and events sorted by (mean cast time, ability) with times clamped
  into the scrub window; strict `sector_cell("Sector B1") -> (1, 0)`
  parsing (non-sector zones -> `None`); `events_visible_at(timeline, t)`
  with inclusive boundary, empty before start, all after end;
  `ValueError` naming the field for non-positive/non-finite duration,
  missing ability/zone/avg_time_s, negative/non-finite avg_time_s and
  non-finite scrub time.
- **Files Junie changed:** `analysis.py` (+50 lines: `sector_cell`,
  `replay_timeline`, `events_visible_at`, inserted after
  `zone_tendencies`; no existing function behaviour changed) and
  `tests/test_replay.py` (9 tests: sorting/tie-break, clamping,
  inclusive visibility, before/after range, sector parsing
  valid/invalid/non-sector, empty input, invalid duration/missing
  field/negative & non-finite times, honesty labelling).
- **Tests:** 52 → **61, all passing** in Junie's run; the entrant's
  agent then added the static-demo UI (`index.html` `#replay` section,
  `demo/replay.js`, `demo/demo.css`), `tools/build_replay.py` +
  `docs/replay-prototype.json` (Sentinels Lotus defense top-5
  tendencies at mean cast times 0.0/1.3/2.4/26.4/63.5s, derived only
  from the committed aggregate) and `tests/test_replay_data.py`
  (provenance vs aggregate, rebuild `--check`, Node checks that the
  JS scrub helpers match the Python semantics): suite **65, all
  passing**.
- **Verification (independent of Junie):** diffed `analysis.py`
  against a pre-run snapshot (only the three new functions added);
  re-ran the full suite (65 passing), `tools/check_docs.py` (all
  headline checks still OK), `node --check` on both demo scripts, and
  an HTTP smoke test of the static page + replay JSON/JS (200s, all
  element ids referenced by `demo/replay.js` present in
  `index.html`). Placement decision: static demo page rather than the
  local app, so judges see the prototype without running anything;
  the prototype is labelled aggregate-derived in the UI, the data
  file and the honesty box, and reconstructs no real round.
  JetBrains Air followed after this round; see below.

## JetBrains Air cloud task — Operator profiling review (2026-12-27)

- **Setup (entrant personally):** logged in at
  <https://air.jetbrains.cloud>, authorized **only** the
  `nahidadahina/skyline-scout` repository, and started a Junie cloud
  task. No other repository was connected.
- **Task given:** review Operator profiling edge cases in
  `analysis.py` (`operator_profile` / `operator_profiles_by_player`)
  and add tests for what was uncovered; fix any real bug found.
- **Result:** no production bug found; `analysis.py` unchanged. Five
  tests added to `tests/test_analysis.py`: timing-bucket boundaries
  (20/40/70s inclusive, just-above moves on), empty and
  no-Operator-events profiles, style thresholds inclusive at
  early-share 0.5/0.25, unnamed-player exclusion with equal-sample
  order preserved, and first-seen tie handling for top zones and
  primary role.
- **Evidence:** PR #1 "Add operator profile tests for buckets,
  styles, and ties" — branch
  `air/operator-profiling-review-and-tests-01a2b354-1`, commit
  `68ecc1695165be7e8f3645dcb146c22eb10b7754`, +70/−1 lines, 1 file,
  merged by the entrant into `main`. Suite **76 → 81 tests, all
  passing** at merge; the same five tests are synced into the local
  checkout so later pushes do not conflict.
- **Honest scope:** one small, real cloud task. It complements the
  six Junie CLI tasks; it is not claimed as more than it was.


## JetBrains Air cloud task 2 — empirical-Bayes shrinkage ranking (2026-12-27)

- **Task given:** substantive production feature, not test-only:
  implement `shrunk_share` / `rank_tendencies_shrunk` in
  `analysis.py`, wire `tendencies_shrunk` into `analyze()` additively
  (raw shares unchanged), with unit tests.
- **Result:** PR #2 merged by the entrant into `main` (merge commit
  `1f45385`); only `analysis.py` + `tests/test_analysis.py` changed.
  Worked example: 3/3 shrinks 1.000 → 0.565 while 119/136 shrinks
  0.875 → 0.827, reversing their ranking. Suite **230 → 239 tests,
  all passing**, verified locally after syncing the merged files.


## Round 30 JetBrains depth pack (2026-12-27)

Repository-native scaffolding added: `.junie/guidelines.md` (data licence,
leakage and honesty rules for future Junie tasks), shared `.run/` PyCharm
run configurations (app, all tests, check_docs; `$PROJECT_DIR$` macros,
inherited SDK, no machine paths), and `requests/skyline-scout.http`
HTTP Client requests with assertions. Verified by launching the server
locally and curl: valid `/api/report` 200, invalid mode 400. This is
configuration + endpoint evidence, not a claimed PyCharm GUI, HTTP Client
GUI, or additional Junie execution. See docs/jetbrains-depth.md.
