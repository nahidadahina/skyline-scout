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
| Not used | JetBrains Air (declared honestly) |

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
  JetBrains Air was not used.

## Human Review
The entrant set the constraints (zero cost, zero dependencies, no
third-party game assets, no claim without evidence, honest synthetic
data), chose the category, reviewed the demo video, and owns final
submission under their own accounts. AI output was accepted only
after tests and numeric checks passed.

## Verified Result
- Unit tests: see `docs/inspection/inspection-report.md` for the
  latest run (16 tests, all passing).
- Planted tendency recovered end-to-end: Trapwire in B Link
  121/168 events (72%, 95% CI 65–78%); Operator early peek 86%.
- Real GRID validation on three slices (Sentinels + Cloud9 + G2 Esports, Lotus)
  with chronological holdout: see `docs/VALIDATION.md`.
- Zero third-party packages; `python3 app.py` runs the full product.
