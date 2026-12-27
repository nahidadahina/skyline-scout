# JetBrains depth pack — fresh-checkout workflow

This page documents the shared JetBrains artefacts in this repository and
the exact sequence a judge or contributor can run from a fresh checkout
in PyCharm, with no manual configuration editing and no secrets. The
artefacts are functional, not decorative: each one either launches the
product, runs the verification suite, exercises the HTTP API with
assertions, or constrains how an AI agent may change the code. Their
portability (relative `$PROJECT_DIR$` paths, inherited module SDK, no
credentials, no machine-specific paths) is guarded by
`tests/test_jetbrains_depth.py`.

## The artefacts

| Artefact | What it does |
|---|---|
| `.junie/guidelines.md` | Standing instructions Junie reads before working in this repo: zero-dependency rule, evidence bar, licensed-data boundary, code map, run/verify commands, and the honesty rule that a guidelines file is not execution evidence. |
| `.run/Skyline_Scout_app.run.xml` | Shared PyCharm run configuration **Skyline Scout (app.py)**: launches `$PROJECT_DIR$/app.py` with the project root as working directory and the module SDK inherited (`IS_MODULE_SDK=true`, empty `SDK_HOME`). |
| `.run/All_tests_unittest.run.xml` | Shared run configuration **All tests (unittest)**: runs the standard-library `unittest` module in module mode with `discover -s tests -v` from the project root. |
| `.run/Check_docs.run.xml` | Shared run configuration **Check docs**: launches `$PROJECT_DIR$/tools/check_docs.py`, which verifies published headline numbers against the committed aggregate JSON and exits nonzero on any mismatch. |
| `requests/skyline-scout.http` | JetBrains HTTP Client requests against `http://127.0.0.1:8765/api/report` with `client.test` assertions for a valid filtered report, the default report, and an invalid-`mode` request that must return 400. |

The committed `.idea/` module (`skyline-scout`) and
`jetbrains-codestyle.xml` (88-column right margin) complete the setup:
PyCharm opens the project with the right module and style without the
contributor recreating them.

## Fresh checkout → running report (no config editing)

1. Clone the repository and open the folder in PyCharm. The `.idea/`
   module and the three `.run/` configurations appear automatically. If
   PyCharm prompts for a Python interpreter, select any Python 3.12
   interpreter; that is the only machine-local choice, and it is stored
   by the IDE, not in the shared files. There are no dependencies to
   install and no environment variables or keys to set.
2. Run **Skyline Scout (app.py)**. Expected console line:
   `Skyline Scout running at http://127.0.0.1:8765  (Ctrl+C to stop)`.
   Opening that URL shows the dashboard over the bundled synthetic
   sample (`data/sample_events.csv`, fictional teams/maps, labelled as
   such in every report's `dataset` field).
3. Open `requests/skyline-scout.http` and run the requests in order:
   - **Valid report** (`team=Team Nova&map=Harbor&side=defense&
     mode=opponent`) must return HTTP 200 JSON with
     `evidence.events > 0`, `filters` echoing the request, a
     `tendencies` array, and `facets.teams` containing `Team Nova`.
   - **Default report** (no parameters) must return HTTP 200 with
     `filters.mode` defaulting to `opponent` and a non-empty
     `anti_strat` list.
   - **Invalid report** (`mode=bogus`) must return HTTP 400 with an
     `error` field naming `mode` — validation is part of the contract,
     not an afterthought.
   Each request carries `client.test` assertions, so the HTTP Client
   reports pass/fail per assertion instead of leaving eyeballing to the
   reader.
4. Run **All tests (unittest)**. The whole `tests/` suite must pass,
   including `tests/test_jetbrains_depth.py`, which re-checks that the
   run configurations stay portable, point at files that exist, and
   that the HTTP file keeps its valid/invalid assertions.
5. Run **Check docs** after any change to published numbers. Every line
   must print `OK`; a `FAIL` line names the source, the expected value
   from the aggregate JSON, and the value found in the text.

The same steps work without the IDE — `python3 app.py`,
`python3 -m unittest discover -s tests`, `python3 tools/check_docs.py`,
and any HTTP client against the same URLs — because the JetBrains files
wrap the project's real entry points rather than IDE-only machinery.

## Troubleshooting

- **Port 8765 already in use:** another copy of `app.py` is still
  running; stop it (Ctrl+C in its run console) and relaunch. The port
  is fixed in `app.py` (`PORT = 8765`) and in the `@host` variable at
  the top of `requests/skyline-scout.http`; change both together if you
  must move it.
- **HTTP requests fail to connect:** the server is not running yet —
  start **Skyline Scout (app.py)** first; the `.http` file does not
  launch it for you.
- **Run configuration shows a missing interpreter:** select a Python
  3.12 interpreter for the module once in PyCharm settings. Do not edit
  an absolute interpreter path into the shared `.run/` files; that would
  break the next fresh checkout and is exactly what
  `tests/test_jetbrains_depth.py` rejects.

## What this pack does not claim

These files make the JetBrains workflow reproducible; they are not, by
themselves, evidence that Junie, JetBrains Air, the PyCharm GUI, or the
HTTP Client executed anything. Actual Junie/Air runs for this project
are recorded separately in `JETBRAINS_AI.md` with the task given, the
files changed, and the independently re-run test counts. If a future
change is made with Junie under `.junie/guidelines.md`, record it there
the same way — task, diff scope, and verified result — rather than
pointing at the guidelines file as proof.
