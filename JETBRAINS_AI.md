# JetBrains + AI workflow evidence

Honest record of what JetBrains tooling and AI assistance actually did
on Skyline Scout. Nothing here is claimed beyond what was run and
verified; pending items are labelled pending.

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
- **Pending (not yet claimed):** JetBrains AI Ultimate licence codes
  are issued by the hackathon after registration; once redeemed, an
  AI-assisted improvement inside PyCharm will be run and recorded here
  with before/after test results. Formatting alone is not presented
  as an AI contribution.

## Human Review
The entrant set the constraints (zero cost, zero dependencies, no
third-party game assets, no claim without evidence, honest synthetic
data), chose the category, reviewed the demo video, and owns final
submission under their own accounts. AI output was accepted only
after tests and numeric checks passed.

## Verified Result
- Unit tests: see `docs/inspection/inspection-report.md` for the
  latest run (10 tests, all passing at time of writing).
- Planted tendency recovered end-to-end: Trapwire in B Link
  121/168 events (72%, 95% CI 65–78%); Operator early peek 86%.
- Zero third-party packages; `python3 app.py` runs the full product.
