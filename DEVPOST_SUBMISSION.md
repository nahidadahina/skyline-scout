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
  telemetry (validation errors name line and field); JSON report,
  heatmap PNG with provenance footer, and printable coach-brief
  exports. 11 unit tests.
- **Real GRID validation:** our adapter maps the official GRID
  starter data onto the schema, validated on Sentinels / Lotus
  (14 series, 292 rounds, 5,182 events, incl. two series vs
  Cloud9). Defensive `poison-cloud` is cast from one sector in
  119/136 events (88%, 95% CI 81-92%, avg t+1.3s); `razorvine`
  173/270 (64%, CI 58-70%). Positions are cast positions (GRID
  provides no landing locations), Operator rows are damage/kill
  engagements, and only aggregates are committed per the data
  licence.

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
- Data rights: GRID starter data is hackathon-use only with no
  redistribution, so the adapter reads a local clone outside the
  repo, derived extracts stay git-ignored, and only aggregate
  statistics/charts ship. A labelled synthetic dataset keeps the
  demo runnable offline with no download.

## Accomplishments
A complete coach workflow — filter, see the heat, read the evidence,
get the counter-call, export the report — in a single offline app with
no install step beyond Python.

## What we learned
Coaches don't need more charts; they need fewer, defensible claims.
Every number in Skyline Scout carries its sample size.

## What's next
Calibrated real-map callouts replacing the neutral sector grid (one
map verified with a coach before expanding), round-by-round replay
scrubbing, and more GRID slices (more teams/maps, attack-side
executes) through the same adapter.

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
