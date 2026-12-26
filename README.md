# Skyline Scout — VALORANT Tactical Scouting, Utility Placement & Operator Profiler

Built for **Cloud9 x JetBrains: Sky's The Limit Hackathon 2026**, Category 1 (VAL/GC).

Coaches burn hours scrubbing VODs to learn where an opponent's Sentinel
utility sits and when their Operator player peeks. Skyline Scout turns
round-event telemetry into an instantly readable game plan:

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

## Data honesty

The bundled dataset (`data/sample_events.csv`, 1,402 events) is
**synthetic**: seeded simulation with fictional teams (Team Nova,
Team Quartz, Team Harbor) and original abstract maps (Harbor, Foundry,
Summit). No Riot Games assets, artwork, or real match data are included.
It plants realistic habits — e.g. Team Nova's Trapwire in B Link in
121/168 rounds (72%) — so the full pipeline can be evaluated offline.

To scout a real opponent, import a telemetry CSV with columns:
`match_id, round_no, team, map, side, event_type (utility|operator),
ability, player_role, x, y (0–100 normalised), round_time_s, round_won`
plus optional `player` (or `player_id`) for per-player profiles.
GRID exports can be mapped onto this schema; GRID data is optional per
the hackathon rules.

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
refactoring over the typed, dependency-free codebase; commit the
generated `.idea` folder as supporting evidence, per the hackathon's
encouragement. See `AI_SHOWCASE.md` for the AI-assisted workflow story.

## Project layout

```
app.py                  stdlib-only web server + JSON API
analysis.py             pure analytics (heatmaps, tendencies, anti-strat)
static/                 dashboard (vanilla HTML/CSS/JS, canvas heatmap)
data/sample_events.csv  synthetic demo dataset
tools/generate_sample.py  seeded data generator
tests/test_analysis.py  unit tests
docs/                   verification log + heatmap evidence image
```
