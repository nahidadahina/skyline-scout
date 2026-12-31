# Prep wizard — 56 counted operations in at most 10 steps

DeepSeek suggested collapsing the manual workflow into a ≤10-step
wizard. The Prep Desk already is that wizard; rebuilding the frontend
this late risks regressions for presentation gain only, so this guide
maps the counted manual operations (median 56 per matchup,
docs/workflow-cost.md — operation counts, not measured time) onto the
existing surface. The 2-action shortcut stays first.

## Shortcut (2 actions)
1. Open the deep link (team + map prefilled, sheet already rendered).
2. Copy / print the 3-slot sheet.

## Full path (10 steps, each replaces a counted manual block)
1. Pick opponent + map (replaces per-map filtering).
2. Read the 3 slots with evidence grades (replaces share sorting + support counting).
3. Check honest blanks — do not fill them (replaces weak-read triage).
4. Open counterexample anchor on any slot (replaces VOD hunting for disconfirming rounds).
5. Verify team-specific reads before acting (31/378 slots; fragility warning).
6. Counterplay exit per read: Observe / Verify / Discuss / Abandon.
7. Map-pool planner if time-boxing across maps.
8. Blind challenge if you want the heuristic sanity check.
9. Export / copy the matchday sheet.
10. Reproduce the headline numbers before quoting them (`tools/reproduce_headline.py`).
