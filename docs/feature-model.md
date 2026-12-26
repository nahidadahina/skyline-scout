# Feature model

Hierarchical versus league conditional: 2.251% relative log-loss gain (95% paired frozen-fit series-bootstrap CI [1.984%, 2.535%]). Stated numerical criterion met: personalization gain versus league conditional demonstrated under this protocol. Team conditional (d) nevertheless achieved lower log-loss than hierarchical (e) under both weightings (cast 1.581263 vs 1.588873; slice 1.570432 vs 1.584135), so hierarchical superiority over team-only conditioning is not demonstrated.

## Population

- parsed series: 817
- eligible slices: 126
- holdout slices: 126
- holdout series: 227
- holdout casts: 136,546
- valid corpus casts: 1,332,369
- excluded post round: 10,084
- excluded invalid: 0

## Cast Weighted

| Model | Log-loss | Top-1 | Brier | ECE |
|---|---:|---:|---:|---:|
| (a) League unconditional | 1.662764 | 35.531% | 0.755964 | 1.820% |
| (b) Team unconditional | 1.630054 | 36.862% | 0.743616 | 1.328% |
| (c) League conditional | 1.625468 | 37.502% | 0.736836 | 3.869% |
| (d) Team conditional | 1.581263 | 39.557% | 0.718954 | 3.307% |
| (e) Hierarchical team conditional | 1.588873 | 38.780% | 0.723759 | 2.781% |

First minus second for absolute deltas; positive relative gain favors first. Brackets show paired 95% CIs.

| Pair | Δ log-loss | Δ top-1 (pp) | Δ Brier | Δ ECE (fraction) | Gain (%) |
|---|---:|---:|---:|---:|---:|
| e vs c | -0.03660 [-0.04132, -0.03219] | 1.27869 [1.01840, 1.55948] | -0.01308 [-0.01501, -0.01129] | -0.01088 [-0.01324, -0.00677] | 2.25135 [1.98366, 2.53482] |
| b vs a | -0.03271 [-0.04216, -0.02368] | 1.33142 [0.60005, 2.05160] | -0.01235 [-0.01623, -0.00856] | -0.00493 [-0.01038, 0.00158] | 1.96724 [1.42427, 2.52811] |
| c vs a | -0.03730 [-0.04232, -0.03226] | 1.97076 [1.65400, 2.29453] | -0.01913 [-0.02115, -0.01721] | 0.02048 [0.01317, 0.02744] | 2.24303 [1.93193, 2.55287] |
| d vs c | -0.04420 [-0.05688, -0.03193] | 2.05499 [1.33712, 2.76135] | -0.01788 [-0.02275, -0.01297] | -0.00562 [-0.01210, 0.00089] | 2.71951 [1.96460, 3.48868] |
| e vs b | -0.04118 [-0.04999, -0.03243] | 1.91803 [1.32427, 2.51431] | -0.01986 [-0.02339, -0.01633] | 0.01453 [0.00875, 0.02082] | 2.52636 [1.99529, 3.06101] |
| e vs d | 0.00761 [-0.00243, 0.01763] | -0.77630 [-1.35764, -0.20483] | 0.00481 [0.00102, 0.00859] | -0.00526 [-0.00997, 0.00081] | -0.48124 [-1.11841, 0.15334] |

## Slice Weighted

| Model | Log-loss | Top-1 | Brier | ECE |
|---|---:|---:|---:|---:|
| (a) League unconditional | 1.659722 | 35.746% | 0.754969 | 6.343% |
| (b) Team unconditional | 1.621278 | 37.235% | 0.740257 | 5.960% |
| (c) League conditional | 1.622204 | 37.665% | 0.735931 | 7.001% |
| (d) Team conditional | 1.570432 | 39.959% | 0.715165 | 6.472% |
| (e) Hierarchical team conditional | 1.584135 | 38.964% | 0.722347 | 6.329% |

First minus second for absolute deltas; positive relative gain favors first. Brackets show paired 95% CIs.

| Pair | Δ log-loss | Δ top-1 (pp) | Δ Brier | Δ ECE (fraction) | Gain (%) |
|---|---:|---:|---:|---:|---:|
| e vs c | -0.03807 [-0.04194, -0.03429] | 1.29907 [1.08748, 1.51177] | -0.01358 [-0.01500, -0.01211] | -0.00672 [-0.00963, -0.00469] | 2.34674 [2.11670, 2.58436] |
| b vs a | -0.03844 [-0.04389, -0.03149] | 1.48821 [0.93770, 1.96328] | -0.01471 [-0.01693, -0.01177] | -0.00383 [-0.00708, 0.00121] | 2.31630 [1.89739, 2.63959] |
| c vs a | -0.03752 [-0.04127, -0.03336] | 1.91818 [1.62604, 2.18490] | -0.01904 [-0.02062, -0.01747] | 0.00658 [0.00557, 0.01234] | 2.26049 [2.00658, 2.49252] |
| d vs c | -0.05177 [-0.05953, -0.04190] | 2.29426 [1.75327, 2.79681] | -0.02077 [-0.02373, -0.01683] | -0.00529 [-0.00917, -0.00068] | 3.19148 [2.58881, 3.66587] |
| e vs b | -0.03714 [-0.04443, -0.03125] | 1.72904 [1.26814, 2.24540] | -0.01791 [-0.02086, -0.01566] | 0.00369 [0.00043, 0.00907] | 2.29095 [1.92862, 2.73487] |
| e vs d | 0.01370 [0.00536, 0.01968] | -0.99520 [-1.42824, -0.51218] | 0.00718 [0.00408, 0.00947] | -0.00143 [-0.00628, 0.00186] | -0.87259 [-1.25730, -0.33915] |

## Cast-weighted training support

One observation per evaluated holdout cast (N=136,546).

| Quantity | Mean | Zero fraction | P5 | P25 | P50 | P75 | P95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| league_ability | 71.1736 | 0.1056 | 0.0000 | 18.0000 | 44.0000 | 93.0000 | 258.0000 |
| team_ability | 83.4702 | 0.1170 | 0.0000 | 22.0000 | 56.0000 | 115.0000 | 267.0000 |
| league_exact | 4.9191 | 0.4669 | 0.0000 | 0.0000 | 1.0000 | 6.0000 | 22.0000 |
| team_exact | 7.3407 | 0.3880 | 0.0000 | 0.0000 | 2.0000 | 8.0000 | 33.0000 |
| prior_weight | 0.8642 | 0.0000 | 0.4762 | 0.7895 | 0.9375 | 1.0000 | 1.0000 |

Model e uses the league prior alone for 38.80% of casts.

## Methods and deviations

- Eligible team-map slices have at least eight distinct available series. Sort by start time then series ID; train on the first ceil(2n/3), freeze counts, and evaluate every valid target-team holdout cast without support filtering.
- League means other teams on the same map in those exact training series, an opponent-conditioned sample rather than a representative league.
- Reuse parser phases including setup; exclude post_round in both populations. Use casting-team leading/tied/trailing sign rather than proposed +/-3 margins. Collapse post_pistol/rest to non_pistol; pistol is regulation rounds 1 and 13. Retain unknown contextual buckets. Parser labels are reused, not independently reconstructed.
- Smooth from uniform through map/side, ability, phase, half, score, pistol with strengths 9, 20, 30, 40, 50, 60. Model e uses exact team counts with 30 equivalent casts from c. Empty cells return their prior.
- Primary: cast-weighted natural log-loss. Top-1 ties use lowest zone ID. Brier sums nine squared errors. ECE uses ten equal-width top-confidence bins. Equal-slice results average finalized within-slice metrics.
- Paired percentile bootstrap: 5,000 replicates, each resampling holdout series with replacement, seed 20260217. Shared series retain all slice rows. Equal-slice replicates average represented slices only, which can shift slice weighting within replicates. Frozen-fit intervals do not capture training uncertainty or all dependence from shared training histories.
- Primary rule: e versus c relative log-loss gain >=1% and its 95% CI above zero. Other comparisons are secondary and exploratory, with unadjusted intervals. Previous exploration limits confirmatory claims.
