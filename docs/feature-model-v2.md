# Feature model v2 — economy / player / prev-round ablation

Primary ablation (dF vs d, cast-weighted, same 126-slice holdout as v1): economy: -0.151% relative log-loss gain for d+economy vs d (95% paired frozen-fit series-bootstrap CI [-0.183%, -0.121%], Holm p=1.0000) — not supported (no gain); prev_round: -0.270% relative log-loss gain for d+prev_round vs d (95% paired frozen-fit series-bootstrap CI [-0.316%, -0.228%], Holm p=1.0000) — not supported (no gain); player: -0.156% relative log-loss gain for d+player vs d (95% paired frozen-fit series-bootstrap CI [-0.196%, -0.115%], Holm p=1.0000) — not supported (no gain). Secondary eF-vs-e and cF-vs-c comparisons, subgroups and smoothing sensitivity below; the joint model is exploratory. Same-holdout reuse makes this follow-up validation, not fresh confirmation. Interpretation: none of the three features adds predictive signal beyond phase/half/score/pistol at this cell granularity — every architecture (c/d/e), weighting, and feature bucket moves the same way, and heavier smoothing only shrinks the loss toward the base model, the signature of splitting already-sparse exact cells (mean team exact support falls from 7.3 casts) without compensating information. This does not prove economy, previous-round outcome, or player identity are behaviourally irrelevant; it bounds what this frozen-count architecture can extract from them on this holdout.

## Population

- parsed series: 817
- eligible slices: 126
- holdout slices: 126
- holdout series: 227
- holdout casts: 136,546
- valid corpus casts: 1,332,369
- excluded post round: 10,084
- excluded invalid: 0
- economy unknown corpus: 0
- prev unknown corpus: 0
- player unknown corpus: 0
- setup casts corpus: 315,506
- setup economy known corpus: 315,506

Base c/d/e cast log-loss replication vs feature-model.json (abs diff): c 0.00e+00, d 0.00e+00, e 4.44e-16.

## Verdicts (primary: dF vs d, cast-weighted)

| Feature | Δ log-loss | Relative gain % [95% CI] | Holm p | Verdict |
|---|---:|---:|---:|---|
| economy | 0.002384 | -0.151 [-0.183, -0.121] | 1.0000 | not supported (no gain) |
| prev_round | 0.004267 | -0.270 [-0.316, -0.228] | 1.0000 | not supported (no gain) |
| player | 0.002460 | -0.156 [-0.196, -0.115] | 1.0000 | not supported (no gain) |

## Cast Weighted log-loss by model

| Model | Log-loss | Top-1 | Brier | ECE |
|---|---:|---:|---:|---:|
| c | 1.625468 | 37.502% | 0.736836 | 3.869% |
| d | 1.581263 | 39.557% | 0.718954 | 3.307% |
| e | 1.588873 | 38.780% | 0.723759 | 2.781% |
| c_economy | 1.627594 | 37.418% | 0.737427 | 4.061% |
| d_economy | 1.583647 | 39.571% | 0.719368 | 3.425% |
| e_economy | 1.609952 | 38.055% | 0.731015 | 3.410% |
| c_prev_round | 1.629140 | 37.414% | 0.737716 | 4.164% |
| d_prev_round | 1.585530 | 39.562% | 0.719773 | 3.526% |
| e_prev_round | 1.602062 | 38.382% | 0.727896 | 3.238% |
| c_player | 1.625513 | 37.506% | 0.736849 | 3.872% |
| d_player | 1.583723 | 39.534% | 0.719236 | 3.541% |
| e_player | 1.594942 | 38.558% | 0.725935 | 2.996% |
| c_all | 1.629577 | 37.383% | 0.737978 | 4.195% |
| d_all | 1.587336 | 39.510% | 0.720160 | 3.663% |
| e_all | 1.616467 | 37.811% | 0.733298 | 3.769% |

Δ log-loss is model minus baseline (negative is better); positive gain favours the model. Brackets: paired 95% CIs.

| Comparison | Kind | Δ log-loss [CI] | Gain % [CI] |
|---|---|---:|---:|
| d economy vs d | primary | 0.002384 [0.001903, 0.002911] | -0.151 [-0.183, -0.121] |
| d prev round vs d | primary | 0.004267 [0.003589, 0.005008] | -0.270 [-0.316, -0.228] |
| d player vs d | primary | 0.002460 [0.001815, 0.003089] | -0.156 [-0.196, -0.115] |
| e economy vs e | secondary | 0.021080 [0.018494, 0.023778] | -1.327 [-1.495, -1.165] |
| e prev round vs e | secondary | 0.013189 [0.011503, 0.015138] | -0.830 [-0.953, -0.726] |
| e player vs e | secondary | 0.006070 [0.004170, 0.008099] | -0.382 [-0.509, -0.263] |
| c economy vs c | secondary | 0.002126 [0.001788, 0.002476] | -0.131 [-0.152, -0.110] |
| c prev round vs c | secondary | 0.003672 [0.003153, 0.004220] | -0.226 [-0.259, -0.195] |
| c player vs c | secondary | 0.000045 [-0.000005, 0.000099] | -0.003 [-0.006, 0.000] |
| d all vs d | exploratory | 0.006073 [0.004885, 0.007444] | -0.384 [-0.470, -0.310] |
| e all vs e | exploratory | 0.027594 [0.024657, 0.030685] | -1.737 [-1.932, -1.553] |
| c all vs c | exploratory | 0.004109 [0.003485, 0.004754] | -0.253 [-0.291, -0.215] |

## Slice Weighted log-loss by model

| Model | Log-loss | Top-1 | Brier | ECE |
|---|---:|---:|---:|---:|
| c | 1.622204 | 37.665% | 0.735931 | 7.001% |
| d | 1.570432 | 39.959% | 0.715165 | 6.472% |
| e | 1.584135 | 38.964% | 0.722347 | 6.329% |
| c_economy | 1.624208 | 37.563% | 0.736502 | 7.081% |
| d_economy | 1.572555 | 39.959% | 0.715509 | 6.385% |
| e_economy | 1.605975 | 38.176% | 0.730003 | 6.434% |
| c_prev_round | 1.625743 | 37.557% | 0.736812 | 7.078% |
| d_prev_round | 1.574393 | 39.959% | 0.715912 | 6.468% |
| e_prev_round | 1.597839 | 38.538% | 0.726753 | 6.317% |
| c_player | 1.622234 | 37.667% | 0.735938 | 7.028% |
| d_player | 1.572969 | 39.924% | 0.715491 | 6.522% |
| e_player | 1.589701 | 38.753% | 0.724406 | 6.438% |
| c_all | 1.626078 | 37.531% | 0.737039 | 7.093% |
| d_all | 1.575991 | 39.906% | 0.716241 | 6.488% |
| e_all | 1.612271 | 37.947% | 0.732220 | 6.653% |

Δ log-loss is model minus baseline (negative is better); positive gain favours the model. Brackets: paired 95% CIs.

| Comparison | Kind | Δ log-loss [CI] | Gain % [CI] |
|---|---|---:|---:|
| d economy vs d | primary | 0.002124 [0.001754, 0.002578] | -0.135 [-0.164, -0.112] |
| d prev round vs d | primary | 0.003961 [0.003432, 0.004607] | -0.252 [-0.293, -0.219] |
| d player vs d | primary | 0.002538 [0.001955, 0.003021] | -0.162 [-0.192, -0.125] |
| e economy vs e | secondary | 0.021840 [0.019568, 0.024142] | -1.379 [-1.526, -1.236] |
| e prev round vs e | secondary | 0.013704 [0.012175, 0.015168] | -0.865 [-0.957, -0.769] |
| e player vs e | secondary | 0.005566 [0.004184, 0.007294] | -0.351 [-0.461, -0.264] |
| c economy vs c | secondary | 0.002004 [0.001727, 0.002300] | -0.124 [-0.142, -0.107] |
| c prev round vs c | secondary | 0.003539 [0.003139, 0.003952] | -0.218 [-0.243, -0.194] |
| c player vs c | secondary | 0.000030 [-0.000023, 0.000105] | -0.002 [-0.007, 0.001] |
| d all vs d | exploratory | 0.005560 [0.004609, 0.006680] | -0.354 [-0.424, -0.294] |
| e all vs e | exploratory | 0.028136 [0.025405, 0.030820] | -1.776 [-1.947, -1.602] |
| c all vs c | exploratory | 0.003874 [0.003370, 0.004420] | -0.239 [-0.272, -0.208] |

## Subgroups (cast-weighted, point estimates)

Player subgroups are seen/unseen in the slice's team training series only; no player-level rows. Player seen in league training for 16.34% of holdout casts.

### economy

| Bucket | Holdout casts | Share | Δ LL (dF−d) | Δ LL (eF−e) |
|---|---:|---:|---:|---:|
| advantage | 27,107 | 19.85% | 0.002602 | 0.027834 |
| big_advantage | 30,167 | 22.09% | 0.003918 | 0.017722 |
| big_deficit | 24,750 | 18.13% | 0.002398 | 0.020063 |
| deficit | 23,599 | 17.28% | 0.001722 | 0.025133 |
| even | 30,923 | 22.65% | 0.001191 | 0.016155 |

### prev_round

| Bucket | Holdout casts | Share | Δ LL (dF−d) | Δ LL (eF−e) |
|---|---:|---:|---:|---:|
| first | 5,784 | 4.24% | 0.003658 | 0.002949 |
| lost | 61,975 | 45.39% | 0.003448 | 0.015611 |
| won | 68,787 | 50.38% | 0.005057 | 0.011868 |

### player

| Bucket | Holdout casts | Share | Δ LL (dF−d) | Δ LL (eF−e) |
|---|---:|---:|---:|---:|
| seen_team | 111,911 | 81.96% | 0.003002 | 0.004851 |
| unseen_team | 24,635 | 18.04% | 0.000000 | 0.011605 |

## Smoothing sensitivity (cast log-loss, point estimates)

| Feature | dF s35 | dF s70 | dF s140 | eF a15 | eF a30 | eF a60 |
|---|---:|---:|---:|---:|---:|---:|
| economy | 1.586298 | 1.583647 | 1.582403 | 1.607625 | 1.609952 | 1.614244 |
| prev_round | 1.589765 | 1.585530 | 1.583398 | 1.599454 | 1.602062 | 1.608036 |
| player | 1.586338 | 1.583723 | 1.582455 | 1.590100 | 1.594942 | 1.602128 |

## Exact-cell training support (cast-weighted over holdout casts)

| Quantity | Mean | Zero fraction | P50 | P95 |
|---|---:|---:|---:|---:|
| base_team_exact | 7.341 | 0.388 | 2.0 | 33.0 |
| base_league_exact | 4.919 | 0.467 | 1.0 | 22.0 |
| economy_team_exact | 2.296 | 0.565 | 0.0 | 11.0 |
| economy_league_exact | 1.430 | 0.646 | 0.0 | 7.0 |
| prev_round_team_exact | 4.429 | 0.458 | 1.0 | 20.0 |
| prev_round_league_exact | 2.879 | 0.535 | 0.0 | 13.0 |
| player_team_exact | 4.281 | 0.609 | 0.0 | 21.0 |
| player_league_exact | 0.062 | 0.986 | 0.0 | 0.0 |
| all_team_exact | 1.220 | 0.750 | 0.0 | 6.0 |
| all_league_exact | 0.016 | 0.993 | 0.0 | 0.0 |

## Design review record

Reviewer: gpt-6.1-sol via the oinkie GPT relay (second opinion, not ground truth); design only, no raw data sent.

Adopted:

- Primary comparison switched from eF vs e to dF vs d (d is the strongest existing predictor); eF vs e and cF vs c secondary, absolute log-losses reported so improvement over e is never mistaken for a deployable improvement.
- Holm adjustment across the three primary feature tests; joint all-features model labelled exploratory.
- Player seen-in-team-train / unseen subgroup diagnostics and seen-in-league fraction (aggregates only); per-bucket log-loss deltas for economy and prev_round.
- Smoothing sensitivity (strength 35/140, alpha 15/60) as point estimates, since fixed strengths are not feature-neutral and splitting cells changes shrinkage.
- Economy described as round-start initial resource advantage with unambiguous half-open bucket boundaries; snapshot is the game-started-round state preceding the round's casts.
- Holdout reuse disclosed: follow-up validation, not a fresh confirmatory test; frozen-fit bootstrap limits stated.
- Absolute log-loss delta reported alongside relative gain; evidence / meaningful / deployable kept distinct.

Not adopted / deferred:

- Training-only inner validation to tune per-feature smoothing (deferred: fixed predeclared defaults plus sensitivity instead, to avoid another selection layer on a reused holdout).
- Own/opponent economy tiers instead of difference (difference predeclared; low-low vs high-high conflation noted as a limitation, pistol feature partially separates it).
- Alternative shrinkage chain team (base,F) -> team base -> league (dF already shrinks toward the team conditional d, which covers the same concern for the primary comparison).
- Team/time-block bootstrap sensitivity and nested rolling-origin evaluation (noted as future confirmation on later series).

## Methods and limitations

- Same protocol as feature-model.md: slices >= 8 series, chronological ceil(2n/3) freeze, league = other teams on the same map in the slice's training series, post_round excluded, unknown buckets retained, base ladder strengths 9..60, alpha 30.
- Economy = casting-team minus opponent team netWorth at round start (game-started-round), buckets diff<-15000, [-15000,-5000), [-5000,5000], (5000,15000], >15000, unknown. Thresholds fixed from domain scale and feature distribution before outcomes.
- Prev_round from the previous round's team-won-round winner in the same game: won/lost, first for round 1, unknown when the winner or round number is missing. Round 13 and overtime keep won/lost; correlation with score/pistol/economy is redundancy, not leakage, and one-at-a-time gains are not unique contributions.
- Player = caster actor.id (unknown if missing), in-memory only; no player-level output. League counts exclude the target team, so c_player backs off to c except for transferred players.
- Per feature F: cF/dF smooth the exact (base,F) cell toward c/d with strength 70; eF smooths team exact (base,F) toward cF with alpha 30. Joint model adds economy, prev_round, player levels at strengths 70/80/90. Sensitivity point estimates at strength 35/140 and alpha 15/60.
- Primary: dF vs d cast-weighted log-loss (d is the strongest existing model). Paired percentile bootstrap over holdout series clusters (all slice rows of a series resampled together), 5,000 reps, seed 20260217, frozen fits. Holm adjustment across the three primary one-sided p-values. Supported = gain > 0 and Holm p < 0.05; meaningful = relative gain >= 0.1%.
- The v1 holdout is reused, so this is follow-up validation, not fresh confirmation. Intervals exclude training uncertainty and shared-training-history dependence. Economy difference conflates low-low with high-high rounds. Player identity captures roster/role stability, not a causal player effect.
