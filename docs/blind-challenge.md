# Blind Prep Challenge (round 27)

Two frozen tendencies, one prep slot: which one held on unseen
series? The live demo deals 3 rounds from the 12 curated pairs
in `docs/blind-challenge.json` (`demo/blind-challenge.js`).

## Why paired

Among strong-train tendencies (train >= 70%, n >= 12, holdout
n >= 20), 168 held vs 17 collapsed — always guessing HELD
scores 90.8%. An
unpaired guessing game would be trivial and dishonest. Each
pair therefore contains exactly one held and one collapsed
tendency of the same ability, matched on train share (gap
<= 8pp) and sample size (ratio <= 2).

## Ship gates (predeclared, all pass)

- 12 pairs, no tendency reused, 6 maps, 17 teams.
- Higher-train-share heuristic: 50.0% on the manifest.
- Larger-train-sample heuristic: 50.0% on the manifest.
- Every value traces to `docs/grid-corpus-summary.json`
  aggregates; zero synthetic records, zero untested tendencies.
- Pre-pick UI renders train fields only; holdout values appear
  only after the pick (the manifest itself is public, like the
  rest of the evidence — inspecting it is inspecting the audit).

## Honest limits

Pairs are retrospectively curated from known holdout outcomes
for UI-masked play (outcomes are in the public manifest —
honor-system blind), not a prospective test or coach
validation; 3-round scores are illustrative only. The 50%
heuristic scores are a curation target on this manifest, not
a model benchmark. Curated contrasts, not prevalence: in the
full corpus most
strong habits hold, and the challenge deliberately over-samples
collapses so the prep-slot decision is real. A challenge score
does not measure scouting skill and is not the 66.9% vs 40.0%
fixed-budget result. Cast origin only — not landing spot, not
intent. Design credit: external GPT reviewer (relay-claimed
gpt-6.3-astra) chose this lever over schematic minimaps, aim
reparse and navigation polish, and set these gates; forecast
competitiveness +0.25..+0.60, 75% gate-pass chance.

Regenerate: `python3 tools/blind_challenge.py` (deterministic,
seed 7). Tests: `tests/test_blind_challenge.py`.
