# Coach Brief (example) — Sentinels on Lotus

*Generated-style one-pager from real GRID aggregates. Evidence base: 14 series,
292 rounds, 5,182 events (`grid-sentinels-lotus-aggregate.json`). Positions are
**cast positions** (GRID provides no landing locations); zones are a neutral
3×3 sector grid, **not map callouts** — treat a sector as "where the habit
lives", then map it to your own callouts before calling it in a round.
Confidence labels follow the pipeline rule (sample size + 95% Wilson CI width);
holdout = habit frozen on the first 10 series, measured on the last 4
(`VALIDATION.md`).*

## Defense — the three habits to plan around

| # | Tendency | Evidence | 95% CI | Confidence | Holdout | Counter |
|---|---|---|---|---|---|---|
| 1 | toxic-screen → Sector B2, cast ~t+0.0s | 145/145 events, 145 rounds | 97–100% | high | 105/105 → 40/40 (100%) | Pre-clear Sector B2 with recon/flash around t+0s before committing. |
| 2 | poison-cloud → Sector B1, cast ~t+1.3s | 119/136 events, 115 rounds | 81–92% | high | 82/97 (84%) → 37/39 (95%) | Pre-clear Sector B1 with recon/flash around t+1s before committing. |
| 3 | razorvine → Sector B1, cast ~t+2.4s | 173/270 events, 104 rounds | 58–70% | high | 125/188 (66%) → 48/82 (58%) | Pre-clear Sector B1 with recon/flash around t+2s before committing. |

Round win rates when the habit fires: toxic-screen 62%, poison-cloud 66%,
razorvine 69% — these setups are working for them, so the pre-clear is worth
the utility. Note habits #2 and #3 stack in the same sector within ~1s of
each other: one early recon/flash timing covers both questions.

**Operator (thin sample — hypothesis, not a plan):** only 10 defensive
Operator engagements in the slice; 8/10 (80%) from Sector B1, early peek
(0–20s) in 20%, style label "patient pixel angles", 90% round win rate.
Pipeline adjustment: default with utility first into Sector B1. Do not build
a round around 10 engagements — verify in VOD first.

## Attack — what to expect when they hit

| Tendency | Evidence | 95% CI | Confidence | Holdout |
|---|---|---|---|---|
| toxic-screen → Sector A3, cast ~t+0.0s | 122/123 events, 122 rounds | 96–100% | high | 84/85 (99%) → 38/38 (100%) |
| high-gear → Sector A2, cast ~t+3.0s | 42/51 events, but only 10 hit rounds of 11 | 70–90% | high* | no holdout casts |
| fakeout → Sector B1, cast ~t+36.9s | 11/16 events, 11 rounds | 44–86% | low | no holdout casts |

\* high-gear's 42 events concentrate in 10 rounds, so the event share flatters
it — the round count is the honest denominator here. Counter for the one
bankable habit: pre-clear Sector A3 with recon/flash around t+0s before
committing.

## Low-sample warnings — do not call these

- **viper's-pit → Sector C2 (defense):** 8/11 events (73%, 95% CI 43–90%),
  confidence **low**. Holdout was 3/3, but 11 events cannot support a plan.
- **dimensional-drift → Sector C2 (defense):** 2/3 events, no holdout casts.
  Noise until scouted further.
- **fakeout → Sector B1 (attack):** 11/16 events (69%, CI 44–86%),
  confidence **low**, no holdout casts. Treat as a hypothesis.

## Bottom line for the coach

Two defensive habits are close to certain and survived unseen series
(toxic-screen B2 at 100%, poison-cloud B1 at 88% → 95% holdout): spend the
early recon/flash there by default. Razorvine B1 (64%) is a real but softer
third layer in the same sector. Everything else on this page is labelled
with exactly how much evidence backs it — if a number looks thin, it is,
and the brief says so instead of hiding it.

*Sources: `grid-sentinels-lotus-aggregate.json` (tendencies, brief card,
operator profile), `grid-validation.json` / `VALIDATION.md` (holdout).
Aggregates only; no raw GRID data is reproduced.*
