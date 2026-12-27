# Skyline Scout — Junie project guidelines

These guidelines are the standing instructions for Junie (and any other
coding agent) working in this repository. They describe how this project
actually works; follow them instead of inventing a new stack or workflow.
Reading this file is not evidence that Junie executed a task — only claim
a Junie/Air run when that run really happened and its output was checked.

## What this project is

Skyline Scout turns Valorant round-event records (utility placements and
Operator setups) into coach-ready tactical tendencies: heatmap grids,
frequency estimates with Wilson confidence intervals, Operator timing
profiles, and rule-based anti-strat / self-scout suggestions. It is a
hackathon entry that must run offline at a booth with zero setup friction.

## Hard constraints (do not break these)

- **Zero third-party dependencies.** Python standard library only in
  `analysis.py`, `app.py`, `tools/`, and `tests/`. Do not add pip
  packages, a `requirements.txt`, a virtualenv requirement, or a build
  step. If a feature seems to need a library, implement the small piece
  needed with the standard library or ask first.
- **No secrets, no API keys, no accounts.** The app runs fully offline:
  `python3 app.py`, then `http://127.0.0.1:8765`. Never add credentials,
  tokens, or machine-specific absolute paths (home-directory or
  drive-letter paths) to code, run configurations, HTTP requests, or
  docs. Shared JetBrains files use the `$PROJECT_DIR$` macro so a fresh
  checkout works
  on any machine.
- **No licensed raw data in git.** GRID starter data and anything under
  `data/grid_local/` are licensed and gitignored — never commit raw
  `.zst`/`.jsonl`/`.parquet`/`.sqlite`/`.duckdb` files or per-event GRID
  dumps. Only the committed aggregate JSON under `docs/` may be used for
  published numbers.
- **Honest labelling.** The bundled `data/sample_events.csv` is synthetic
  (fictional teams/maps) and must stay labelled as such. Aggregate-derived
  artefacts (e.g. the replay prototype) must say they are not a real
  round. Never present synthetic or aggregate numbers as real telemetry.

## Evidence rules (the product's core promise)

- Every tendency claim shows hits/sample, distinct-round counts, and a
  Wilson 95% confidence interval. Event-based shares and round-based
  counts are different denominators — never mix them in one percentage.
- Recommendations require the evidence bar: **>=45% share over >=12
  events**. Below the bar, say the sample is too thin; never show a
  missing sample as 0% (use `None` / "no sample").
- Confidence-interval overlap is descriptive, not a significance test.
  Do not upgrade wording to "significant" without an actual test.
- Published headline numbers must match the committed aggregate JSON.
  After touching README/`index.html` numbers or any `docs/*.json`
  aggregate, run `python3 tools/check_docs.py` and fix every FAIL before
  finishing. Do not hand-edit a headline to match a stale aggregate or
  vice versa — find which side is wrong.

## Code map

- `analysis.py` — pure, framework-free analytics. `parse_csv` validates
  strictly and raises `ValueError` naming line + field; keep that
  behaviour. `analyze(events, team, map_name, side, player, mode,
  ability)` returns the JSON-serialisable report; `mode` must be
  `"opponent"` or `"self"` and anything else raises `ValueError`.
  `facets(events)` returns the distinct filter values.
- `app.py` — standard-library `ThreadingHTTPServer` on `127.0.0.1:8765`.
  `GET /api/report` accepts `team`, `map`, `side`, `player`, `mode`
  (default `opponent`), and `ability` query parameters; invalid input
  returns HTTP 400 with `{"error": ...}`. `POST /api/upload` accepts a
  CSV body (1 byte–5 MB) and replaces the in-memory dataset. Static
  files are served only from `static/` — keep the path-traversal guard.
- `static/` — the local dashboard served by `app.py`. `index.html` +
  `demo/` at the repo root are the static GitHub Pages demo; they are
  separate surfaces, so a UI change may need to land in both.
- `tools/` — offline generators/checkers (validation, corpus, prep,
  `check_docs.py`, ...). Tools read committed aggregates or local-only
  GRID data and write `docs/*.json`/`docs/*.md`; keep them runnable from
  any working directory.
- `tests/` — `unittest` only, no pytest. Tests must not need network,
  secrets, or licensed data; use fixtures and the bundled sample.

## How to run and verify (fresh checkout)

1. Open the project in PyCharm. The committed `.idea/` module and the
   shared configurations in `.run/` are picked up automatically; if
   PyCharm asks for an interpreter, pick any Python 3.12 interpreter —
   the run configurations inherit the module SDK and contain no
   machine-specific paths, so no configuration editing is needed.
2. Run **Skyline Scout (app.py)** from `.run/` (or `python3 app.py`),
   then open `http://127.0.0.1:8765`.
3. Open `requests/skyline-scout.http` in the JetBrains HTTP Client and
   run the requests: the valid report request must return 200 with
   evidence/facets, and the invalid-`mode` request must return 400 with
   an `error` field. The file contains `client.test` assertions for both.
4. Run **All tests (unittest)** from `.run/` (or
   `python3 -m unittest discover -s tests`). The whole suite must pass.
5. Run **Check docs** from `.run/` (or `python3 tools/check_docs.py`)
   after any change to published numbers.

## Working rules for agents

- Scope each task to the files named in the task. Do not reformat or
  "clean up" unrelated files; the committed `jetbrains-codestyle.xml`
  scheme (88-column right margin) is the style reference.
- Add or update a `unittest` for every behaviour change, including the
  failure path (invalid mode, bad CSV line, missing sample). A change
  without a test that would have caught the old behaviour is unfinished.
- Verify before claiming: run the full test suite and, when numbers
  changed, `tools/check_docs.py`; report the actual counts/output you
  saw. "Should pass" is not a result.
- Do not claim Junie, JetBrains Air, PyCharm GUI, or HTTP Client
  execution that did not actually happen in the session you are
  reporting. Configuration files existing in the repo is not execution
  evidence.
- Keep changes reversible and reviewable: small diffs, no generated
  binaries, no edits to `DEVPOST_SUBMISSION.md` or submission copy
  unless the task explicitly asks for them.
