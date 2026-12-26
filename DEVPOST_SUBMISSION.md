# Devpost submission draft — Skyline Scout

> Draft only. Nothing has been submitted. Final submission uses the
> entrant's own Devpost / GitHub / YouTube accounts.
> Category: **Category 1 (VAL/GC): VALORANT Tactical Scouting, Utility
> Placement & Operator Profiler**
> Deadline: Jan 12, 2027, 11:00 am Pacific (Jan 13, 03:00 Beijing)

## Project name
Skyline Scout

## Tagline
Turn opponent telemetry into evidence-backed anti-strats, Operator
tendencies, and utility heatmaps — with optional self-scouting.

## Inspiration
Before every match, VALORANT and Game Changers coaches scrub hours of
VODs to answer two questions: where does their Sentinel utility live,
and when does their Operator player peek? The answers exist in telemetry,
but raw event dumps don't coach anyone. We built the tool that turns
those events into calls a coach can make in the veto room.

## What it does
- Utility placement heatmap over abstract map callouts, Operator setups
  plotted on top.
- Tendency cards that always show their evidence: hits/sample, share,
  95% Wilson confidence interval, average set time, round win rate.
  Example from the bundled sample: "Trapwire → B Link, 121/168 rounds
  (72%, 95% CI 65–78%), set at ~t+12s."
- Operator profiler: timing buckets, favourite angles, primary holder,
  aggression style (aggressive forward angles vs patient pixel angles).
  Optional `player`/`player_id` CSV data enables per-player profiles,
  with role-level fallback and no invented identities.
- Anti-strat generator that only speaks when a tendency clears an
  evidence bar (≥45% share, ≥12 events), and quotes its own numbers;
  shares are event-based with distinct-round counts and a methodology
  note in the UI.
- Self-scout mode: flags our own predictable habits before an opponent
  exploits them.
- Filters by opponent/map/side/player; strict CSV import for real
  telemetry (validation errors name line and field; GRID exports map
  onto the schema); JSON report, heatmap PNG with provenance footer,
  and printable coach-brief exports. 9 unit tests.

## How we built it
Python standard library only — zero dependencies, runs offline with
`python3 app.py`. `analysis.py` holds pure, unit-tested analytics
(zone assignment, Wilson intervals, heatmap binning, rule-based
anti-strat); `app.py` serves a vanilla JS/canvas dashboard. Developed
with **PyCharm Community Edition 2025.2.3**: all Python sources were
formatted with PyCharm's formatter using the committed code-style
scheme, and the typed, dependency-free codebase is built for PyCharm
inspections and its test runner. AI coding agents assisted
with implementation, independent product/code review, and copy editing,
tests, and docs under human direction — see `AI_SHOWCASE.md`.

## Challenges
- Honest uncertainty: a 3/4 habit must not look like a 121/168 habit.
  Wilson intervals plus a minimum-evidence bar solved the presentation
  and the recommendation logic.
- Data rights: no Riot assets and no real match data ship with the
  demo. We generated a seeded synthetic dataset with fictional
  teams/maps and clearly label it in the UI; real scouting happens via
  CSV import.

## Accomplishments
A complete coach workflow — filter, see the heat, read the evidence,
get the counter-call, export the report — in a single offline app with
no install step beyond Python.

## What we learned
Coaches don't need more charts; they need fewer, defensible claims.
Every number in Skyline Scout carries its sample size.

## What's next
GRID telemetry importer and end-to-end validation on authorised real
data, round-by-round replay scrubbing, and calibrated real-map
callouts (one map verified with a coach before expanding).

## Built with
Python, vanilla JavaScript, HTML/CSS canvas, PyCharm Community Edition.

## Try it
- Code repository: https://github.com/nahidadahina/skyline-scout
- Working demo: run `python3 app.py`, open http://127.0.0.1:8765
  (or hosted demo URL — to be added)
- Demo video: <YOUTUBE URL — to be added, < 3 minutes>

## Methodology write-up
Events are normalised to a 0–100 plane and assigned to named tactical
zones. For each ability we compute the modal zone, its share of that
ability's rounds, and a Wilson score interval. Operator rounds are
bucketed by setup time and zone to classify aggression. Anti-strat
calls are generated only from tendencies passing an evidence threshold,
and each call cites its supporting statistics.
