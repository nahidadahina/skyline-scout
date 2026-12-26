# Operator engagements across the GRID slices

Operator rows are Operator damage/kill *engagements* — the closest observable proxy in the GRID feed — not claimed setups or purchases. A thin sample means few observed engagements, never that a team does not buy the Operator. Zones are a neutral 3x3 sector grid, not calibrated callouts. Aggregates only; regenerate with `python3 tools/operator_profile.py`.

**Merged: 73 engagements** across 3 Lotus slices. Timing buckets: 0-20s 23, 20-40s 19, 40-70s 13, 70s+ 18 (early 0-20s share 32%). Sides: attack 6, defense 67. Top sectors: Sector B1 23 (32%), Sector C3 14 (19%), Sector B3 12 (16%), Sector B2 8 (11%).

The merged line is dominated by the slice with the most observed engagements (Sentinels 14/73 (19%), Cloud9 6/73 (8%), G2 Esports 53/73 (73%)), so read it as a pooled sample description, not a league-wide Operator profile. Engagements are also heavily defense-skewed in this pooled sample, which reflects where Operator damage/kills were observed, not where Operators were bought.

## Per team

| Team | Engagements | 0-20s | 20-40s | 40-70s | 70s+ | Early share | Top sector | Round win rate |
|---|---|---|---|---|---|---|---|---|
| Sentinels | 14 | 4 | 4 | 4 | 2 | 29% | Sector B1 (57%) | 93% |
| Cloud9 | 6 | 0 | 4 | 0 | 2 | 0% | Sector C3 (67%) | 67% |
| G2 Esports | 53 | 19 | 11 | 9 | 14 | 36% | Sector B1 (28%) | 87% |

## Per player

| Player | Engagements | 0-20s | 20-40s | 40-70s | 70s+ | Early share | Top sector | Round win rate | Sample note |
|---|---|---|---|---|---|---|---|---|---|
| G2 Esports / JAWGEMO | 42 | 17 | 10 | 9 | 6 | 40% | Sector B1 (29%) | 83% | usable sample |
| G2 Esports / leaf | 9 | 2 | 1 | 0 | 6 | 22% | Sector B1 (33%) | 100% | thin sample — describe, don't profile |
| Sentinels / Zellsis | 7 | 1 | 4 | 2 | 0 | 14% | Sector B1 (71%) | 100% | thin sample — describe, don't profile |
| Cloud9 / OXY | 6 | 0 | 4 | 0 | 2 | 0% | Sector C3 (67%) | 67% | thin sample — describe, don't profile |
| Sentinels / zekken | 5 | 3 | 0 | 2 | 0 | 60% | Sector B1 (60%) | 80% | thin sample — describe, don't profile |
| Sentinels / bang | 2 | 0 | 0 | 0 | 2 | 0% | Sector B2 (100%) | 100% | thin sample — describe, don't profile |
| G2 Esports / Player 1 | 2 | 0 | 0 | 0 | 2 | 0% | Sector B3 (100%) | 100% | thin sample — describe, don't profile |

Player names are as they appear in the feed; anonymised entries (e.g. "Player 1") are kept verbatim and never resolved to a guessed identity. Round win rate is the share of engagement rounds the player's team went on to win — correlation in a small sample, not a causal claim about the Operator.
