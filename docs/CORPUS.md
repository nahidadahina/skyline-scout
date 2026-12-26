# Corpus-scale validation — every valid GRID series, every eligible slice

Parsed **817 of 817 valid VALORANT series** from the official GRID starter data (single pass, all maps, both teams): **1,342,453 utility casts**, 17,044 Operator engagements, 2,054 games, 40,769 rounds, 160 teams, 13 maps (Abyss, Ascent, Bind, Breeze, Corrode, Fracture, Haven, Icebox, Lotus, Pearl, Split, Summit, Sunset).

Positions are cast positions (GRID provides no landing locations); zones are the neutral 3x3 sector grid (callout calibration: [callout-calibration.md](callout-calibration.md)). Only aggregates are published; raw/derived event data stays out of the repo per licence.

## Holdout at corpus scale

Every team x map slice with >= 8 series (126 slices of 1094 team x map combinations) got the same frozen-tendency test as the headline slices: top-5 tendencies per side frozen on the first ceil(2n/3) series, measured unchanged on the rest.

**1260 frozen tendencies: 457 held, 282 collapsed, 521 untested.** Of the 739 with holdout casts, **61.8% held** at >=50% share on unseen series.

### Is that better than guessing? Baselines

- Cast-weighted holdout share of the frozen zone: **65.6%** of holdout casts landed in the zone picked on train data. Uniform-sector guessing would collect 11.1%; a zone picked at random from the train distribution would collect ~68.5% (train-distribution Herfindahl). Uniform is a floor, not a peer: map geometry makes sectors nonuniform.
- League baseline: the modal sector of all OTHER teams on the same map/side/ability (train period) would have held 61.2% of tendencies with other-team casts and collected 64.4% of holdout casts; it picks the same zone as team-specific scouting 67.4% of the time for those tendencies.
- Predicting each tendency's holdout share by its train share has mean absolute error **0.296**; predicting the uniform 11.1% for everything has MAE 0.466. Mean train share 78.7% -> mean holdout share 54.0%.
- If no habit ever drifted (true share = train share), sampling noise alone would still produce a held rate of ~92.2%; the observed held rate is 61.8%.

### Action grades (what a coach should do with each tendency)

- **act** (190): held, >=20 holdout casts, Wilson CI low >= 50% — build the anti-strat on it.
- **watch** (267): held but thin sample or CI crosses 50% — note it, verify on VOD before committing utility.
- **do-not-act** (282): collapsed on holdout — the habit moved; re-scout, do not plan around the old zone.
- **no-evidence** (521): no holdout casts — the composition changed; the tool says so instead of guessing.

### Inside the act grade: team-specific or generic?

Of the 190 act tendencies, the league baseline (modal sector of other teams, same map/side/ability) picks the **same zone for 172** and a **different zone for 4** (14 have no league casts). Cast-weighted holdout share, team zone vs league zone on the same tendencies: all act with league data **83.8% vs 82.1%** (6,663 holdout casts); different-zone subset **91.7% vs 1.7%** (4 tendencies, 121 holdout casts). Same-zone act tendencies confirm a generic league pattern; different-zone ones are where team-specific scouting earns its keep. Deep cases with coach actions: [act-cases.md](act-cases.md); full ranking in the JSON (`act_analysis.ranked_team_specific_cases`, scored by share difference x holdout sample).

Per-slice tendencies, verdicts, grades and per-tendency league fields: [grid-corpus-summary.json](grid-corpus-summary.json). Headline slices with full per-series tables: [VALIDATION-EXPANDED.md](VALIDATION-EXPANDED.md).

## Largest slices

| Team | Map | Series | Utility casts | Operator eng. | Held | Collapsed | Untested |
|---|---|---|---|---|---|---|---|
| Team Liquid Visa | Haven | 21 | 7,191 | 101 | 2 | 0 | 8 |
| Fusion | Haven | 21 | 7,914 | 98 | 2 | 2 | 6 |
| Team Liquid Visa | Split | 20 | 7,437 | 182 | 4 | 3 | 3 |
| Made In Brazil | Haven | 20 | 7,271 | 68 | 5 | 0 | 5 |
| Made In Brazil | Split | 17 | 5,099 | 54 | 4 | 6 | 0 |
| Leviatan | Lotus | 17 | 6,355 | 26 | 2 | 2 | 6 |
| Ghost Gaming | Haven | 17 | 6,211 | 37 | 6 | 1 | 3 |
| GIANTX (2) | Haven | 17 | 5,568 | 77 | 4 | 1 | 5 |
| University War | Haven | 16 | 4,914 | 84 | 6 | 2 | 2 |
| Leviatan | Haven | 16 | 5,979 | 100 | 2 | 0 | 8 |
| VISA KRÜ Blaze | Haven | 16 | 5,657 | 77 | 6 | 4 | 0 |
| Nos Sweat Blossom | Lotus | 16 | 4,756 | 26 | 4 | 0 | 6 |
| VISA KRÜ Blaze | Lotus | 16 | 5,015 | 41 | 2 | 4 | 4 |
| VISA KRÜ Blaze | Split | 15 | 4,827 | 125 | 2 | 3 | 5 |
| MYVRA | Lotus | 15 | 5,174 | 30 | 3 | 4 | 3 |
| Sentinels | Lotus | 14 | 5,168 | 14 | 6 | 0 | 4 |
| Team Liquid Visa | Lotus | 14 | 4,559 | 31 | 3 | 5 | 2 |
| Made In Brazil | Lotus | 14 | 5,191 | 37 | 2 | 1 | 7 |
| Bon Bon Bum | Haven | 14 | 4,214 | 74 | 4 | 3 | 3 |
| MYVRA | Haven | 14 | 4,908 | 22 | 1 | 0 | 9 |
| Akave Esports | Haven | 14 | 4,833 | 49 | 6 | 3 | 1 |
| Akave Esports | Pearl | 14 | 5,487 | 58 | 0 | 1 | 9 |
| Zen Esports (2) | Haven | 14 | 5,151 | 43 | 6 | 4 | 0 |
| SEN Otters | Haven | 14 | 5,124 | 64 | 4 | 2 | 4 |
| Cloud9 | Lotus | 13 | 4,979 | 6 | 4 | 4 | 2 |
| Made In Brazil | Fracture | 13 | 5,100 | 15 | 6 | 1 | 3 |
| :3 | Ascent | 13 | 4,287 | 45 | 3 | 7 | 0 |
| Teevee | Haven | 13 | 4,231 | 29 | 4 | 1 | 5 |
| Wadadaa | Lotus | 13 | 4,978 | 200 | 2 | 0 | 8 |
| Nos Sweat Blossom | Haven | 13 | 3,742 | 17 | 2 | 6 | 2 |

(126 eligible slices in total; full table in the JSON.)
