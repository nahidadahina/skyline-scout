# Aim-direction spike — target super-region vs cast-sector baseline

**Verdict: SHIP** (frozen gate: relative log-loss improvement >= 5% OR top-1 +5pp). Aim log-loss 1.6680 vs baseline 1.9963 (16.45% relative improvement); aim top-1 35.39% vs baseline 26.89% (+8.50pp).

## Pre-declared design (frozen before results)

- **label**: 3x3 sector containing cast position + 2000 game units along the horizontal aim direction (interpolated position+view from the ability supplement; pitch ignored; normalised by map bounds and clamped). Aim-projected target sector, not a landing location.
- **aim_model**: P(target sector | side, ability) from training casts
- **baseline**: P(cast sector | side, ability) from the same training casts, predicting the holdout target sector
- **leakage_guard**: holdout view defines the label and is never a feature; identical keys/smoothing for both models
- **smoothing**: side level toward uniform strength 9; (side, ability) toward side distribution strength 20; empty cell returns prior
- **sample**: team x map slices with >=8 locally present valid VAL series; chronological holdout, train first ceil(2n/3); casts require supplement quality=ok, in_grid, interpolated position+view, named player, attacker/defender side, known bounds, horizontal view norm >= 0.10; all round phases included
- **primary_metrics**: cast-weighted holdout log-loss and top-1, pooled over eligible slices, each holdout cast scored once under its own team's slice
- **gate**: SHIP iff relative log-loss improvement >= 5% OR top-1 improvement >= 5pp (cast-weighted); else NO-SHIP. Frozen before results; no tuning to rescue the gate.

## Population

- eligible slices: 126
- slices with holdout casts: 126
- series parsed: 590
- holdout series: 227
- ability events in parsed series: 990,258
- casts included in parsed series: 984,020
- excluded no ok supplement: 5,513
- excluded no map side or name: 0
- excluded near vertical view: 725
- holdout casts scored: 137,155

## Results (same holdout casts for both models)

| Model | Log-loss | Top-1 |
|---|---:|---:|
| Cast-sector baseline | 1.996311 | 26.888% |
| Aim target-sector | 1.667960 | 35.393% |

Slice-weighted (secondary): baseline log-loss 1.9961 / top-1 27.20%; aim log-loss 1.6602 / top-1 35.82%.

Paired holdout-series bootstrap (2000 reps, seed 20261227, frozen fits; secondary, not the gate): relative log-loss improvement 95% CI [15.89%, 17.02%]; top-1 improvement 95% CI [+7.92pp, +9.10pp].

By side (secondary):

| Side | Holdout casts | Baseline LL | Aim LL | Baseline top-1 | Aim top-1 |
|---|---:|---:|---:|---:|---:|
| attack | 69,867 | 2.1802 | 1.7478 | 20.00% | 32.33% |
| defense | 67,288 | 1.8054 | 1.5851 | 34.04% | 38.57% |

Holdout aim target differs from cast sector for 46.3% of casts (sector Chebyshev distance shares: 0: 53.7%, 1: 46.3%, 2: 0.0%). The target sector is an aim projection, not a landing location; no event-level data is published.
