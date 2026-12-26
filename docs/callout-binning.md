# Callout-level binning — does finer spatial resolution reveal team-specific habits?

Same frame as [CORPUS.md](CORPUS.md) (126 team x map slices, chronological freeze, top-5 tendencies per side, same verdicts, action grades and league baseline; modal ties break alphabetically, unified across tools). Only the spatial bin changes. Cast positions only: a callout bin means the cast was nearest that callout anchor (valorant-api.com locations, [callout-anchors.json](callout-anchors.json)), not that utility landed there. Summit is included (24 anchors now published).

Parsed 817 series; casts binned: sector 1,342,453, callout 1,342,453, super_region 1,342,453. Nearest-anchor distance: median bucket starts at 500 game units, 68.5% of casts within 1000 units of their assigned callout, 98.2% within 2000.

| Binning | Frozen | Held | Collapsed | Untested | Held rate | League held | Cast-wtd team vs league | act | act same-zone | act different-zone | act no baseline | Different-zone cast-wtd team vs league |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sector | 1260 | 457 | 282 | 521 | 61.8% | 61.1% | 65.6% vs 64.4% | 190 | 173 | 3 | 14 | 93.1% vs 0.0% (3 tendencies, 101 casts) |
| callout | 1260 | 302 | 435 | 523 | 41.0% | 38.9% | 52.5% vs 49.3% | 117 | 101 | 7 | 9 | 87.7% vs 1.5% (7 tendencies, 268 casts) |
| super_region | 1260 | 504 | 230 | 526 | 68.7% | 68.9% | 68.7% vs 67.7% | 178 | 155 | 8 | 15 | 79.1% vs 10.7% (8 tendencies, 335 casts) |

## Top different-zone act cases per binning

### sector

- FlyQuest Red / Haven / defense / toxic-screen: team bin Sector B2 vs league bin Sector A2; train 23/24, holdout 49/52 (94.2%) vs league 0.0%.
- Evil Geniuses / Lotus / defense / poison-cloud: team bin Sector B1 vs league bin Sector B2; train 71/72, holdout 23/26 (88.5%) vs league 0.0%.
- G2 Esports / Split / defense / toxic-screen: team bin Sector B1 vs league bin Sector B2; train 54/54, holdout 22/23 (95.7%) vs league 0.0%.

### callout

- Team Liquid Visa / Split / defense / toxic-screen: team bin Mid Vent vs league bin B Stairs; train 135/148, holdout 68/70 (97.1%) vs league 1.4%.
- FlyQuest Red / Haven / defense / toxic-screen: team bin C Garage vs league bin C Site; train 22/24, holdout 47/52 (90.4%) vs league 0.0%.
- FlyQuest Red / Split / defense / poison-cloud: team bin Mid Mail vs league bin Mid Top; train 39/52, holdout 29/29 (100.0%) vs league 0.0%.
- Zen Esports (2) / Sunset / defense / recon-bolt: team bin A Link vs league bin Defender Side Spawn; train 19/29, holdout 26/37 (70.3%) vs league 8.1%.
- G2 Esports / Split / defense / toxic-screen: team bin B Stairs vs league bin Mid Vent; train 54/54, holdout 22/23 (95.7%) vs league 0.0%.
- Evil Geniuses / Lotus / defense / poison-cloud: team bin C Main vs league bin B Site; train 66/72, holdout 22/26 (84.6%) vs league 0.0%.
- Corinthians Esports (2) / Lotus / defense / poison-cloud: team bin B Site vs league bin C Waterfall; train 12/23, holdout 21/31 (67.7%) vs league 0.0%.

### super_region

- Team Liquid Visa / Split / defense / toxic-screen: team bin Mid vs league bin B; train 135/148, holdout 68/70 (97.1%) vs league 2.9%.
- University War / Sunset / defense / cyber-cage: team bin B vs league bin Mid; train 96/114, holdout 35/45 (77.8%) vs league 4.4%.
- Karmine Corp GC / Lotus / attack / dark-cover: team bin A vs league bin C; train 71/120, holdout 43/67 (64.2%) vs league 22.4%.
- Evil Geniuses / Lotus / defense / poison-cloud: team bin C vs league bin B; train 72/72, holdout 23/26 (88.5%) vs league 0.0%.
- 100 Thieves GC / Ascent / defense / spycam: team bin B vs league bin A; train 70/93, holdout 25/32 (78.1%) vs league 6.2%.
- G2 Esports / Split / defense / toxic-screen: team bin B vs league bin Mid; train 54/54, holdout 22/23 (95.7%) vs league 0.0%.
- Karmine Corp GC / Haven / defense / spycam: team bin C vs league bin A; train 36/50, holdout 32/48 (66.7%) vs league 25.0%.
- 100 Thieves GC / Ascent / defense / shock-bolt: team bin B vs league bin A; train 33/44, holdout 17/24 (70.8%) vs league 12.5%.

Full per-binning aggregates and ranked cases: [callout-binning.json](callout-binning.json). Reproduce: `python3 tools/callout_binning.py`.
