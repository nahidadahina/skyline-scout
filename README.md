# Skyline Scout — VALORANT Tactical Scouting, Utility Placement & Operator Profiler

Built for **Cloud9 x JetBrains: Sky's The Limit Hackathon 2026**, Category 1 (VAL/GC).

Coaches burn hours scrubbing VODs to learn where an opponent's Sentinel
utility sits and when their Operator player peeks. Skyline Scout turns
round-event telemetry into an instantly readable game plan — evidence,
not impressions. On real GRID data it finds, for example, that
Sentinels cast defensive poison-cloud from one sector in 119/136
events (88%) — and proves the habit survives unseen series
(84% on the first 10 series, 95% on the held-out last 4;
[docs/VALIDATION.md](docs/VALIDATION.md)).

![Sentinels on Lotus cast-sector heatmap](docs/grid-heatmap.svg)

**30-second judge path:** `python3 app.py`, open
<http://127.0.0.1:8765>, Team Nova on Harbor is preloaded — read the
tactical brief card, flip to self-scout, export the coach brief.

- **Utility placement heatmap** over abstract map callouts, with Operator
  setups plotted as diamonds.
- **Tendency cards with evidence** — every habit shows hits/sample, share,
  a 95% Wilson confidence interval, average set time, and round win rate.
  No pattern is presented without its sample size.
- **Operator profiler** — timing buckets (0–20s / 20–40s / 40–70s / 70s+),
  favourite angles, primary holder, and an aggression style label.
  With the optional `player`/`player_id` CSV column it profiles each
  player individually; without identity data it stays honestly
  role-level and never invents names.
- **Tactical brief card** — top-3 tendencies ranked decision-ready
  first, each with a concrete adjustment, confidence label, and
  low-sample warning; self-scout weaknesses on the same card.
- **Anti-strat calls** — rule-based counter-play generated only from
  tendencies that clear an evidence bar (≥45% share over ≥12 events),
  quoting event-based shares plus distinct-round counts.
- **Self-scout mode** — the same evidence bar turned inward: flags our
  own predictable setups and Operator tells an opponent would exploit.
- **Filters** by opponent, map, side, and player; **strict CSV import**
  (validation errors name the line and field); **exports** for the
  coaching staff: JSON report, heatmap PNG with provenance footer, and
  a printable coach brief.

![Utility heatmap evidence](docs/heatmap-evidence.svg)

Demo video v2 (decision-chain cut, 119s) is linked from the Devpost submission.
JetBrains + AI workflow evidence: [JETBRAINS_AI.md](JETBRAINS_AI.md).

## Run it (zero dependencies)

Requires Python 3.10+. No packages, no API keys, works offline.

```bash
python3 app.py
# open http://127.0.0.1:8765
```

Run the tests:

```bash
python3 -m unittest discover tests -v
```

Regenerate the bundled sample data:

```bash
python3 tools/generate_sample.py
```

## Real GRID data (validated) + synthetic sample

**Real data:** `tools/grid_adapter.py` maps the official GRID starter
data (Sky's The Limit 2026) onto the Skyline Scout schema. Validated
end-to-end on **Sentinels, Lotus, 14 series / 292 rounds / 5,182
events** (including two series vs Cloud9). Headline defensive
tendencies (cast positions — GRID does not provide landing locations):

- `poison-cloud` cast from Sector B1 in **119/136 events (88%,
  95% CI 81–92%)**, average t+1.3s
- `razorvine` cast from Sector B1 in **173/270 (64%, CI 58–70%)**,
  average t+2.4s, 69% round win rate
- `toxic-screen` cast from Sector B2 in **145/145 (100%)** during setup

A second slice runs the unchanged pipeline on **Cloud9, Lotus,
13 series / 289 rounds / 4,985 events**
(`docs/grid-cloud9-lotus-aggregate.json`), and
`tools/validate.py` runs a chronological holdout on both slices:
tendencies frozen on the first 10 series, measured unchanged on the
rest — including the habits that collapse (Cloud9 boom-bot 76% →
25%), because a scouting tool that hides its misses is just
impressions with charts.

Aggregate results: `docs/grid-sentinels-lotus-aggregate.json`;
real cast-position heatmap: `docs/grid-heatmap.svg`. Operator rows
are Operator damage/kill *engagements* (only 14 in this slice — the
brief card flags the thin sample instead of over-claiming), and real
maps use a neutral 3x3 sector grid rather than uncalibrated callouts.

Licence: the GRID starter data is for hackathon project building
only, no redistribution. The data repo lives outside this project,
derived extracts go to the git-ignored `data/grid_local/`, and only
aggregates/charts are committed. Reproduce with:

```bash
STL_DATA_DIR=../grid-starter python3 tools/grid_adapter.py \
  --team Sentinels --team-id 1079 --map lotus \
  --series 2748757,2748765,2775960,2775974,2775991,2808412,2808414,2808423,2819681,2819690,2819696,2819703,2843062,2843070
# then import data/grid_local/sentinels_lotus.csv in the dashboard
```

**Synthetic sample:** the bundled dataset
(`data/sample_events.csv`, 1,402 events) is seeded simulation with
fictional teams/maps, clearly labelled, so the full pipeline also
runs offline with no data download. Any telemetry CSV with columns
`match_id, round_no, team, map, side, event_type (utility|operator),
ability, player_role, x, y (0–100 normalised), round_time_s, round_won`
plus optional `player` can be imported the same way.

## Methodology

1. **Normalise** every utility cast / Operator setup to (x, y) on a
   0–100 plane and assign it to a named tactical zone.
2. **Aggregate** per ability: the modal zone, its share of that ability's
   rounds, and a Wilson interval so small samples look appropriately
   uncertain instead of falsely precise.
3. **Profile** Operator rounds by timing bucket and zone to separate
   aggressive early-peek players from patient pixel-angle holders.
4. **Recommend** only evidence-backed counters, each quoting its own
   numbers ("121/168 rounds, 72%, 95% CI 65–78%") so a coach can trust
   or dismiss the call in seconds.

## JetBrains tooling

Developed with **PyCharm Community Edition 2025.2.3** (free). All Python
sources were formatted with PyCharm's own formatter using the committed
code-style scheme:

```bash
<pycharm>/bin/format.sh -s jetbrains-codestyle.xml \
  analysis.py app.py tests/test_analysis.py tools/generate_sample.py
# 4 file(s) scanned. 4 file(s) formatted.
```

Open the folder in PyCharm to get inspections, the unit-test runner, and
refactoring over the typed, dependency-free codebase; the committed `.idea` folder is supporting evidence, per the hackathon's
encouragement. See `AI_SHOWCASE.md` for the AI-assisted workflow story.

## Project layout

```
app.py                  stdlib-only web server + JSON API
analysis.py             pure analytics (heatmaps, tendencies, anti-strat)
static/                 dashboard (vanilla HTML/CSS/JS, canvas heatmap)
data/sample_events.csv  synthetic demo dataset
tools/generate_sample.py  seeded data generator
tools/grid_adapter.py     GRID starter-data adapter (real telemetry)
tools/validate.py         chronological holdout validation (aggregates)
tests/test_analysis.py  unit tests
docs/                   verification log, heatmap evidence, aggregate results
.idea/                  PyCharm project files (committed as evidence)
JETBRAINS_AI.md         JetBrains + AI workflow evidence record
```
