# Validation (expanded, 26 slices) — does the habit survive unseen series?

Original 4 slices keep the original rule (train = first 10 observed series). New slices: train = first ceil(2n/3) series by `started_at`, holdout = the rest. Verdict: **held** = holdout share ≥ 50%, **collapsed** = holdout share < 50%, **untested** = no holdout casts. Collapses stay in the table. Positions are cast positions (GRID provides no landing locations); zones are a neutral 3x3 sector grid.

## Summary

Across 26 slices × 2 sides, 260 frozen tendencies: **96 held**, **63 collapsed**, **101 untested**.

| Team | Map | Side | Train series | Holdout series | Held | Collapsed | Untested |
|---|---|---|---|---|---|---|---|
| Sentinels | Lotus | defense | 10 | 4 | 4 | 0 | 1 |
| Sentinels | Lotus | attack | 10 | 4 | 2 | 0 | 3 |
| Cloud9 | Lotus | defense | 10 | 3 | 1 | 1 | 3 |
| Cloud9 | Lotus | attack | 10 | 3 | 3 | 0 | 2 |
| G2 Esports | Lotus | defense | 10 | 2 | 2 | 0 | 3 |
| G2 Esports | Lotus | attack | 10 | 2 | 2 | 1 | 2 |
| G2 Esports | Ascent | defense | 10 | 2 | 1 | 2 | 2 |
| G2 Esports | Ascent | attack | 10 | 2 | 2 | 2 | 1 |
| Leviatan | Lotus | defense | 12 | 5 | 0 | 0 | 5 |
| Leviatan | Lotus | attack | 12 | 5 | 2 | 2 | 1 |
| Leviatan | Haven | defense | 11 | 5 | 1 | 0 | 4 |
| Leviatan | Haven | attack | 11 | 5 | 1 | 0 | 4 |
| NRG | Lotus | defense | 8 | 3 | 3 | 0 | 2 |
| NRG | Lotus | attack | 8 | 3 | 3 | 0 | 2 |
| MIBR (1) | Lotus | defense | 7 | 3 | 2 | 1 | 2 |
| MIBR (1) | Lotus | attack | 7 | 3 | 4 | 0 | 1 |
| MIBR (1) | Icebox | defense | 6 | 2 | 3 | 2 | 0 |
| MIBR (1) | Icebox | attack | 6 | 2 | 4 | 1 | 0 |
| Sentinels | Split | defense | 8 | 3 | 4 | 1 | 0 |
| Sentinels | Split | attack | 8 | 3 | 1 | 3 | 1 |
| Sentinels | Pearl | defense | 7 | 3 | 0 | 5 | 0 |
| Sentinels | Pearl | attack | 7 | 3 | 1 | 4 | 0 |
| G2 Esports | Haven | defense | 8 | 4 | 3 | 2 | 0 |
| G2 Esports | Haven | attack | 8 | 4 | 1 | 4 | 0 |
| Cloud9 | Haven | defense | 6 | 2 | 0 | 1 | 4 |
| Cloud9 | Haven | attack | 6 | 2 | 2 | 1 | 2 |
| 100 Thieves | Bind | defense | 6 | 2 | 2 | 2 | 1 |
| 100 Thieves | Bind | attack | 6 | 2 | 2 | 1 | 2 |
| Evil Geniuses | Lotus | defense | 6 | 2 | 4 | 0 | 1 |
| Evil Geniuses | Lotus | attack | 6 | 2 | 2 | 1 | 2 |
| KRÜ Esports | Haven | defense | 6 | 3 | 3 | 0 | 2 |
| KRÜ Esports | Haven | attack | 6 | 3 | 1 | 1 | 3 |
| Team Liquid Visa | Haven | defense | 14 | 7 | 1 | 0 | 4 |
| Team Liquid Visa | Haven | attack | 14 | 7 | 1 | 0 | 4 |
| Team Liquid Visa | Split | defense | 14 | 6 | 2 | 2 | 1 |
| Team Liquid Visa | Split | attack | 14 | 6 | 2 | 1 | 2 |
| Team Liquid Visa | Fracture | defense | 7 | 3 | 2 | 1 | 2 |
| Team Liquid Visa | Fracture | attack | 7 | 3 | 1 | 2 | 2 |
| G2 Gozen | Haven | defense | 8 | 3 | 0 | 0 | 5 |
| G2 Gozen | Haven | attack | 8 | 3 | 1 | 0 | 4 |
| G2 Gozen | Split | defense | 7 | 3 | 3 | 2 | 0 |
| G2 Gozen | Split | attack | 7 | 3 | 2 | 2 | 1 |
| VISA KRÜ Blaze | Lotus | defense | 11 | 5 | 1 | 2 | 2 |
| VISA KRÜ Blaze | Lotus | attack | 11 | 5 | 1 | 2 | 2 |
| VISA KRÜ Blaze | Bind | defense | 7 | 3 | 0 | 4 | 1 |
| VISA KRÜ Blaze | Bind | attack | 7 | 3 | 1 | 1 | 3 |
| Shopify Rebellion Gold | Haven | defense | 6 | 2 | 1 | 0 | 4 |
| Shopify Rebellion Gold | Haven | attack | 6 | 2 | 4 | 0 | 1 |
| FlyQuest Red | Haven | defense | 8 | 4 | 1 | 0 | 4 |
| FlyQuest Red | Haven | attack | 8 | 4 | 1 | 1 | 3 |
| Karmine Corp GC | Lotus | defense | 6 | 3 | 3 | 2 | 0 |
| Karmine Corp GC | Lotus | attack | 6 | 3 | 2 | 3 | 0 |

## Sentinels — Lotus (original slice)

### defense (train 10 series → holdout 4, first-10; held 4, collapsed 0, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 105/105 (100%) | 40/40 (100%, 95% CI 91%-100%) | held | 13/13 | 145/157 |
| poison-cloud | Sector B1 | 82/97 (84%) | 37/39 (95%, 95% CI 83%-99%) | held | 12/13 | 115/157 |
| dimensional-drift | Sector C2 | 2/3 (67%) | no holdout casts | untested | 1/2 | 2/157 |
| razorvine | Sector B1 | 125/188 (66%) | 48/82 (58%, 95% CI 48%-69%) | held | 8/12 | 104/157 |
| viper's-pit | Sector C2 | 5/8 (62%) | 3/3 (100%, 95% CI 44%-100%) | held | 8/11 | 8/157 |

### attack (train 10 series → holdout 4, first-10; held 2, collapsed 0, untested 3)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector A3 | 84/85 (99%) | 38/38 (100%, 95% CI 91%-100%) | held | 13/13 | 122/135 |
| fast-lane | Sector A3 | 6/7 (86%) | no holdout casts | untested | 1/1 | 6/135 |
| high-gear | Sector A2 | 42/51 (82%) | no holdout casts | untested | 1/1 | 10/135 |
| shear | Sector A2 | 41/57 (72%) | 15/28 (54%, 95% CI 36%-70%) | held | 10/12 | 56/135 |
| fakeout | Sector B1 | 11/16 (69%) | no holdout casts | untested | 1/2 | 11/135 |

## Cloud9 — Lotus (original slice)

### defense (train 10 series → holdout 3, first-10; held 1, collapsed 1, untested 3)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 36/36 (100%) | 35/35 (100%, 95% CI 90%-100%) | held | 7/7 | 71/134 |
| cyber-cage | Sector B1 | 35/40 (88%) | no holdout casts | untested | 2/2 | 20/134 |
| boom-bot | Sector B3 | 16/21 (76%) | 4/16 (25%, 95% CI 10%-50%) | collapsed | 3/7 | 20/134 |
| armageddon | Sector B1 | 5/8 (62%) | no holdout casts | untested | 2/5 | 5/134 |
| spycam | Sector B1 | 19/31 (61%) | no holdout casts | untested | 2/2 | 19/134 |

### attack (train 10 series → holdout 3, first-10; held 3, collapsed 0, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| shear | Sector A2 | 49/49 (100%) | 35/37 (95%, 95% CI 82%-98%) | held | 7/7 | 75/155 |
| toxic-screen | Sector A3 | 40/44 (91%) | 35/35 (100%, 95% CI 90%-100%) | held | 7/7 | 75/155 |
| trapwire | Sector A2 | 39/59 (66%) | no holdout casts | untested | 2/2 | 27/155 |
| poison-cloud | Sector A3 | 23/35 (66%) | 18/28 (64%, 95% CI 46%-79%) | held | 5/7 | 41/155 |
| spycam | Sector A2 | 23/39 (59%) | no holdout casts | untested | 1/2 | 23/155 |

## G2 Esports — Lotus (original slice)

### defense (train 10 series → holdout 2, first-10; held 2, collapsed 0, untested 3)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 122/122 (100%) | 24/24 (100%, 95% CI 86%-100%) | held | 12/12 | 146/146 |
| shock-bolt | Sector B3 | 8/12 (67%) | no holdout casts | untested | 1/1 | 6/146 |
| fast-lane | Sector B3 | 4/7 (57%) | no holdout casts | untested | 1/1 | 4/146 |
| owl-drone | Sector B3 | 5/9 (56%) | no holdout casts | untested | 1/1 | 5/146 |
| seize | Sector B3 | 17/31 (55%) | 9/12 (75%, 95% CI 47%-91%) | held | 3/5 | 26/146 |

### attack (train 10 series → holdout 2, first-10; held 2, collapsed 1, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector A3 | 100/100 (100%) | 19/19 (100%, 95% CI 83%-100%) | held | 12/12 | 119/119 |
| hunter's-fury | Sector A3 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/119 |
| poison-cloud | Sector A3 | 48/82 (58%) | 9/17 (53%, 95% CI 31%-74%) | held | 5/12 | 57/119 |
| dimensional-drift | Sector A2 | 8/14 (57%) | 0/3 (0%, 95% CI 0%-56%) | collapsed | 3/10 | 8/119 |
| fast-lane | Sector A3 | 5/10 (50%) | no holdout casts | untested | 0/1 | 5/119 |

## G2 Esports — Ascent (original slice)

### defense (train 10 series → holdout 2, first-10; held 1, collapsed 2, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| dimensional-drift | Sector B1 | 1/1 (100%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 1/2 | 1/103 |
| zero-point | Sector C2 | 56/95 (59%) | no holdout casts | untested | 5/6 | 42/103 |
| razorvine | Sector A1 | 107/184 (58%) | 19/36 (53%, 95% CI 37%-68%) | held | 7/12 | 70/103 |
| gatecrash | Sector B1 | 25/48 (52%) | 20/42 (48%, 95% CI 33%-62%) | collapsed | 2/6 | 36/103 |
| frag-ment | Sector C2 | 19/37 (51%) | no holdout casts | untested | 3/6 | 19/103 |

### attack (train 10 series → holdout 2, first-10; held 2, collapsed 2, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| shear | Sector A2 | 124/129 (96%) | 22/24 (92%, 95% CI 74%-98%) | held | 12/12 | 136/144 |
| hunter's-fury | Sector A2 | 5/6 (83%) | 2/2 (100%, 95% CI 34%-100%) | held | 5/6 | 7/144 |
| armageddon | Sector C2 | 6/8 (75%) | no holdout casts | untested | 4/6 | 6/144 |
| dimensional-drift | Sector A2 | 5/7 (71%) | 0/3 (0%, 95% CI 0%-56%) | collapsed | 2/6 | 5/144 |
| shrouded-step | Sector C2 | 58/88 (66%) | 7/16 (44%, 95% CI 23%-67%) | collapsed | 7/12 | 57/144 |

## Leviatan — Lotus

### defense (train 12 series → holdout 5, ceil(2n/3)=12 of 17; held 0, collapsed 0, untested 5)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| aftershock | Sector B1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/188 |
| special-delivery | Sector B3 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/188 |
| armageddon | Sector A2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/188 |
| flashpoint | Sector B2 | 3/4 (75%) | no holdout casts | untested | 1/1 | 3/188 |
| guided-salvo | Sector B3 | 5/8 (62%) | no holdout casts | untested | 1/1 | 3/188 |

### attack (train 12 series → holdout 5, ceil(2n/3)=12 of 17; held 2, collapsed 2, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| armageddon | Sector B1 | 2/2 (100%) | no holdout casts | untested | 1/1 | 2/166 |
| steel-garden | Sector B1 | 1/1 (100%) | 1/3 (33%, 95% CI 6%-79%) | collapsed | 1/3 | 2/166 |
| shear | Sector A2 | 11/12 (92%) | 23/32 (72%, 95% CI 55%-84%) | held | 3/3 | 31/166 |
| relay-bolt | Sector B1 | 6/8 (75%) | 3/14 (21%, 95% CI 8%-48%) | collapsed | 1/3 | 9/166 |
| trapwire | Sector A2 | 111/169 (66%) | 17/22 (77%, 95% CI 57%-90%) | held | 11/12 | 86/166 |

## Leviatan — Haven

### defense (train 11 series → holdout 5, ceil(2n/3)=11 of 16; held 1, collapsed 0, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| dimensional-drift | Sector B1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/160 |
| stealth-drone | Sector C2 | 25/31 (81%) | no holdout casts | untested | 3/3 | 25/160 |
| convergent-paths | Sector C2 | 3/4 (75%) | no holdout casts | untested | 1/2 | 3/160 |
| spycam | Sector A2 | 86/120 (72%) | 9/10 (90%, 95% CI 60%-98%) | held | 11/12 | 93/160 |
| refract | Sector C2 | 15/25 (60%) | no holdout casts | untested | 2/2 | 13/160 |

### attack (train 11 series → holdout 5, ceil(2n/3)=11 of 16; held 1, collapsed 0, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| spycam | Sector B3 | 113/152 (74%) | 7/11 (64%, 95% CI 35%-85%) | held | 12/12 | 113/187 |
| armageddon | Sector C2 | 2/3 (67%) | no holdout casts | untested | 2/3 | 2/187 |
| dimensional-drift | Sector A2 | 2/3 (67%) | no holdout casts | untested | 1/1 | 2/187 |
| rolling-thunder | Sector C2 | 9/15 (60%) | no holdout casts | untested | 6/11 | 9/187 |
| convergent-paths | Sector A2 | 3/5 (60%) | no holdout casts | untested | 1/2 | 3/187 |

## NRG — Lotus

### defense (train 8 series → holdout 3, ceil(2n/3)=8 of 11; held 3, collapsed 0, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| fast-lane | Sector B3 | 3/3 (100%) | no holdout casts | untested | 2/2 | 3/117 |
| toxic-screen | Sector B2 | 44/45 (98%) | 33/33 (100%, 95% CI 90%-100%) | held | 7/7 | 77/117 |
| from-the-shadows | Sector B3 | 7/9 (78%) | 2/3 (67%, 95% CI 21%-94%) | held | 7/9 | 9/117 |
| poison-cloud | Sector B1 | 34/44 (77%) | 30/33 (91%, 95% CI 76%-97%) | held | 7/7 | 58/117 |
| relay-bolt | Sector B3 | 12/16 (75%) | no holdout casts | untested | 2/2 | 12/117 |

### attack (train 8 series → holdout 3, ceil(2n/3)=8 of 11; held 3, collapsed 0, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| viper's-pit | Sector B2 | 1/1 (100%) | 1/2 (50%, 95% CI 10%-90%) | held | 2/3 | 2/117 |
| toxic-screen | Sector A3 | 45/46 (98%) | 28/28 (100%, 95% CI 88%-100%) | held | 7/7 | 73/117 |
| shear | Sector A2 | 76/86 (88%) | 21/27 (78%, 95% CI 59%-89%) | held | 10/11 | 83/117 |
| fast-lane | Sector A3 | 8/11 (73%) | no holdout casts | untested | 2/2 | 8/117 |
| high-gear | Sector A2 | 36/57 (63%) | no holdout casts | untested | 1/2 | 10/117 |

## MIBR (1) — Lotus

### defense (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 2, collapsed 1, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 33/33 (100%) | 14/14 (100%, 95% CI 78%-100%) | held | 4/4 | 47/116 |
| poison-cloud | Sector B1 | 24/30 (80%) | 11/12 (92%, 95% CI 65%-98%) | held | 4/4 | 32/116 |
| turret | Sector B2 | 11/14 (79%) | no holdout casts | untested | 1/1 | 10/116 |
| tailwind | Sector B1 | 7/9 (78%) | no holdout casts | untested | 1/1 | 6/116 |
| boom-bot | Sector B3 | 13/18 (72%) | 8/17 (47%, 95% CI 26%-69%) | collapsed | 4/6 | 21/116 |

### attack (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 4, collapsed 0, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector A3 | 28/28 (100%) | 14/14 (100%, 95% CI 78%-100%) | held | 4/4 | 42/108 |
| shear | Sector A2 | 22/22 (100%) | 31/31 (100%, 95% CI 89%-100%) | held | 4/4 | 42/108 |
| alarmbot | Sector A2 | 5/5 (100%) | no holdout casts | untested | 1/1 | 4/108 |
| steel-garden | Sector B1 | 2/2 (100%) | 1/2 (50%, 95% CI 10%-90%) | held | 3/4 | 3/108 |
| nightfall | Sector B3 | 2/2 (100%) | 2/3 (67%, 95% CI 21%-94%) | held | 3/4 | 4/108 |

## MIBR (1) — Icebox

### defense (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 3, collapsed 2, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector A2 | 61/61 (100%) | 23/23 (100%, 95% CI 86%-100%) | held | 8/8 | 84/84 |
| turret | Sector B3 | 61/71 (86%) | 20/24 (83%, 95% CI 64%-93%) | held | 8/8 | 76/84 |
| hunter's-fury | Sector B3 | 5/6 (83%) | 0/2 (0%, 95% CI 0%-66%) | collapsed | 4/7 | 5/84 |
| viper's-pit | Sector B3 | 2/3 (67%) | 1/2 (50%, 95% CI 10%-90%) | held | 3/5 | 3/84 |
| snake-bite | Sector A3 | 19/31 (61%) | 6/13 (46%, 95% CI 23%-71%) | collapsed | 5/8 | 25/84 |

### attack (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 4, collapsed 1, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B1 | 48/48 (100%) | 24/24 (100%, 95% CI 86%-100%) | held | 8/8 | 72/72 |
| reckoning | Sector A2 | 11/11 (100%) | 4/6 (67%, 95% CI 30%-90%) | held | 6/7 | 15/72 |
| viper's-pit | Sector B3 | 1/1 (100%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 1/2 | 1/72 |
| lockdown | Sector A2 | 4/5 (80%) | 2/2 (100%, 95% CI 34%-100%) | held | 6/7 | 6/72 |
| owl-drone | Sector A2 | 30/48 (62%) | 12/18 (67%, 95% CI 44%-84%) | held | 6/8 | 42/72 |

## Sentinels — Split

### defense (train 8 series → holdout 3, ceil(2n/3)=8 of 11; held 4, collapsed 1, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 81/82 (99%) | 33/36 (92%, 95% CI 78%-97%) | held | 11/11 | 114/118 |
| poison-cloud | Sector B2 | 75/83 (90%) | 32/36 (89%, 95% CI 75%-96%) | held | 11/11 | 106/118 |
| rolling-thunder | Sector C1 | 4/7 (57%) | 2/3 (67%, 95% CI 21%-94%) | held | 6/10 | 6/118 |
| viper's-pit | Sector B2 | 1/2 (50%) | 1/2 (50%, 95% CI 10%-90%) | held | 2/4 | 2/118 |
| dimensional-drift | Sector C2 | 6/13 (46%) | 1/4 (25%, 95% CI 5%-70%) | collapsed | 3/11 | 7/118 |

### attack (train 8 series → holdout 3, ceil(2n/3)=8 of 11; held 1, collapsed 3, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector C2 | 72/73 (99%) | 26/26 (100%, 95% CI 87%-100%) | held | 11/11 | 98/99 |
| poison-cloud | Sector C3 | 51/67 (76%) | 10/22 (46%, 95% CI 27%-65%) | collapsed | 8/11 | 60/99 |
| rolling-thunder | Sector C2 | 5/7 (71%) | 0/2 (0%, 95% CI 0%-66%) | collapsed | 3/7 | 5/99 |
| dimensional-drift | Sector C2 | 8/14 (57%) | 0/4 (0%, 95% CI 0%-49%) | collapsed | 3/9 | 8/99 |
| viper's-pit | Sector C2 | 1/2 (50%) | no holdout casts | untested | 1/2 | 1/99 |

## Sentinels — Pearl

### defense (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 0, collapsed 5, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| razorvine | Sector B1 | 88/146 (60%) | 22/57 (39%, 95% CI 27%-52%) | collapsed | 5/10 | 68/112 |
| shear | Sector B1 | 47/79 (60%) | 15/34 (44%, 95% CI 29%-60%) | collapsed | 5/10 | 58/112 |
| arc-rose | Sector B1 | 47/82 (57%) | 13/30 (43%, 95% CI 27%-61%) | collapsed | 4/10 | 52/112 |
| steel-garden | Sector C3 | 5/9 (56%) | 1/3 (33%, 95% CI 6%-79%) | collapsed | 5/10 | 6/112 |
| stars | Sector C3 | 231/461 (50%) | 51/168 (30%, 95% CI 24%-38%) | collapsed | 3/10 | 72/112 |

### attack (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 1, collapsed 4, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| armageddon | Sector B3 | 9/13 (69%) | 1/5 (20%, 95% CI 4%-62%) | collapsed | 3/10 | 10/115 |
| nova-pulse | Sector B3 | 11/19 (58%) | 2/6 (33%, 95% CI 10%-70%) | collapsed | 3/10 | 13/115 |
| stealth-drone | Sector A1 | 37/78 (47%) | 9/24 (38%, 95% CI 21%-57%) | collapsed | 2/10 | 46/115 |
| steel-garden | Sector B3 | 6/13 (46%) | 0/5 (0%, 95% CI 0%-43%) | collapsed | 1/9 | 6/115 |
| dimensional-drift | Sector B2 | 8/18 (44%) | 5/7 (71%, 95% CI 36%-92%) | held | 3/10 | 13/115 |

## G2 Esports — Haven

### defense (train 8 series → holdout 4, ceil(2n/3)=8 of 12; held 3, collapsed 2, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector A2 | 12/12 (100%) | 40/42 (95%, 95% CI 84%-99%) | held | 5/5 | 52/130 |
| viper's-pit | Sector B2 | 1/1 (100%) | 0/2 (0%, 95% CI 0%-66%) | collapsed | 1/3 | 1/130 |
| nightfall | Sector A2 | 1/1 (100%) | 1/3 (33%, 95% CI 6%-79%) | collapsed | 2/4 | 2/130 |
| from-the-shadows | Sector C2 | 1/1 (100%) | 2/3 (67%, 95% CI 21%-94%) | held | 3/4 | 3/130 |
| poison-cloud | Sector B1 | 10/11 (91%) | 20/38 (53%, 95% CI 37%-68%) | held | 3/5 | 30/130 |

### attack (train 8 series → holdout 4, ceil(2n/3)=8 of 12; held 1, collapsed 4, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector C3 | 9/9 (100%) | 35/35 (100%, 95% CI 90%-100%) | held | 5/5 | 44/114 |
| nightfall | Sector B2 | 1/1 (100%) | 1/6 (17%, 95% CI 3%-56%) | collapsed | 1/5 | 2/114 |
| from-the-shadows | Sector B3 | 1/1 (100%) | 0/2 (0%, 95% CI 0%-66%) | collapsed | 1/3 | 1/114 |
| dimensional-drift | Sector B3 | 10/12 (83%) | 1/5 (20%, 95% CI 4%-62%) | collapsed | 6/11 | 11/114 |
| snake-bite | Sector B3 | 3/5 (60%) | 6/26 (23%, 95% CI 11%-42%) | collapsed | 1/5 | 9/114 |

## Cloud9 — Haven

### defense (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 0, collapsed 1, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| hunter's-fury | Sector B1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/80 |
| neural-theft | Sector A2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/80 |
| rolling-thunder | Sector B2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/80 |
| viper's-pit | Sector C2 | 1/1 (100%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 1/2 | 1/80 |
| cyber-cage | Sector A2 | 20/22 (91%) | no holdout casts | untested | 2/2 | 11/80 |

### attack (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 2, collapsed 1, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| neural-theft | Sector B2 | 3/3 (100%) | no holdout casts | untested | 2/2 | 3/92 |
| toxic-screen | Sector C3 | 43/45 (96%) | 23/23 (100%, 95% CI 86%-100%) | held | 6/6 | 66/92 |
| turret | Sector B3 | 45/59 (76%) | 11/14 (79%, 95% CI 52%-92%) | held | 5/5 | 54/92 |
| lockdown | Sector A2 | 3/4 (75%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 3/5 | 3/92 |
| spycam | Sector B3 | 16/24 (67%) | no holdout casts | untested | 2/2 | 16/92 |

## 100 Thieves — Bind

### defense (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 2, collapsed 2, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| dimensional-drift | Sector C3 | 2/2 (100%) | 0/2 (0%, 95% CI 0%-66%) | collapsed | 2/4 | 2/85 |
| toxic-screen | Sector B1 | 62/65 (95%) | 20/20 (100%, 95% CI 84%-100%) | held | 8/8 | 82/85 |
| poison-cloud | Sector B1 | 51/66 (77%) | 18/21 (86%, 95% CI 65%-95%) | held | 8/8 | 67/85 |
| thrash | Sector B1 | 3/4 (75%) | no holdout casts | untested | 2/3 | 3/85 |
| viper's-pit | Sector C2 | 3/4 (75%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 3/5 | 3/85 |

### attack (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 2, collapsed 1, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| viper's-pit | Sector B3 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/85 |
| toxic-screen | Sector A2 | 66/68 (97%) | 15/17 (88%, 95% CI 66%-97%) | held | 8/8 | 81/85 |
| boom-bot | Sector B1 | 25/39 (64%) | 5/12 (42%, 95% CI 19%-68%) | collapsed | 6/8 | 29/85 |
| dizzy | Sector B1 | 25/42 (60%) | no holdout casts | untested | 2/3 | 20/85 |
| orbital-strike | Sector B2 | 5/9 (56%) | 2/2 (100%, 95% CI 34%-100%) | held | 4/7 | 7/85 |

## Evil Geniuses — Lotus

### defense (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 4, collapsed 0, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 64/64 (100%) | 21/21 (100%, 95% CI 84%-100%) | held | 8/8 | 85/85 |
| poison-cloud | Sector B1 | 71/72 (99%) | 23/26 (88%, 95% CI 71%-96%) | held | 8/8 | 82/85 |
| armageddon | Sector C2 | 5/6 (83%) | 2/2 (100%, 95% CI 34%-100%) | held | 5/6 | 7/85 |
| viper's-pit | Sector B1 | 4/5 (80%) | 2/2 (100%, 95% CI 34%-100%) | held | 5/6 | 6/85 |
| headhunter | Sector B3 | 9/13 (69%) | no holdout casts | untested | 1/1 | 3/85 |

### attack (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 2, collapsed 1, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector A3 | 70/70 (100%) | 20/20 (100%, 95% CI 84%-100%) | held | 8/8 | 90/90 |
| viper's-pit | Sector A1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/90 |
| poison-cloud | Sector A3 | 65/74 (88%) | 16/19 (84%, 95% CI 62%-94%) | held | 7/8 | 79/90 |
| trademark | Sector A2 | 9/12 (75%) | no holdout casts | untested | 1/1 | 8/90 |
| nightfall | Sector B1 | 9/13 (69%) | 1/3 (33%, 95% CI 6%-79%) | collapsed | 3/8 | 10/90 |

## KRÜ Esports — Haven

### defense (train 6 series → holdout 3, ceil(2n/3)=6 of 9; held 3, collapsed 0, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| armageddon | Sector C2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/89 |
| from-the-shadows | Sector A2 | 3/4 (75%) | 1/2 (50%, 95% CI 10%-90%) | held | 4/6 | 4/89 |
| trapwire | Sector A2 | 100/139 (72%) | 33/54 (61%, 95% CI 48%-73%) | held | 8/9 | 72/89 |
| stealth-drone | Sector C2 | 5/7 (71%) | no holdout casts | untested | 1/1 | 5/89 |
| recon-bolt | Sector C2 | 56/79 (71%) | 27/39 (69%, 95% CI 54%-81%) | held | 7/8 | 66/89 |

### attack (train 6 series → holdout 3, ceil(2n/3)=6 of 9; held 1, collapsed 1, untested 3)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| special-delivery | Sector B2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/97 |
| hunter's-fury | Sector C3 | 4/5 (80%) | 1/4 (25%, 95% CI 5%-70%) | collapsed | 4/8 | 5/97 |
| spycam | Sector B3 | 56/81 (69%) | 35/47 (74%, 95% CI 60%-85%) | held | 8/9 | 80/97 |
| rolling-thunder | Sector C2 | 2/3 (67%) | no holdout casts | untested | 2/3 | 2/97 |
| stealth-drone | Sector C2 | 2/3 (67%) | no holdout casts | untested | 1/1 | 2/97 |

## Team Liquid Visa — Haven

### defense (train 14 series → holdout 7, ceil(2n/3)=14 of 21; held 1, collapsed 0, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| viper's-pit | Sector B2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/187 |
| poison-cloud | Sector A1 | 9/10 (90%) | no holdout casts | untested | 1/1 | 9/187 |
| toxic-screen | Sector B2 | 10/12 (83%) | no holdout casts | untested | 1/1 | 10/187 |
| guided-salvo | Sector C2 | 21/30 (70%) | no holdout casts | untested | 3/3 | 20/187 |
| cyber-cage | Sector A2 | 91/132 (69%) | 74/118 (63%, 95% CI 54%-71%) | held | 11/17 | 98/187 |

### attack (train 14 series → holdout 7, ceil(2n/3)=14 of 21; held 1, collapsed 0, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector C3 | 12/12 (100%) | no holdout casts | untested | 1/1 | 12/229 |
| contingency | Sector A3 | 3/3 (100%) | no holdout casts | untested | 1/1 | 3/229 |
| kill-contract | Sector A2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/229 |
| spycam | Sector B3 | 84/114 (74%) | 55/74 (74%, 95% CI 63%-83%) | held | 15/17 | 137/229 |
| turret | Sector B3 | 41/59 (70%) | no holdout casts | untested | 4/4 | 39/229 |

## Team Liquid Visa — Split

### defense (train 14 series → holdout 6, ceil(2n/3)=14 of 20; held 2, collapsed 2, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| regrowth | Sector C1 | 1/1 (100%) | 0/9 (0%, 95% CI 0%-30%) | collapsed | 1/5 | 1/218 |
| rolling-thunder | Sector C1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/218 |
| toxic-screen | Sector B2 | 136/148 (92%) | 68/70 (97%, 95% CI 90%-99%) | held | 19/20 | 204/218 |
| dark-cover | Sector A2 | 25/33 (76%) | 21/45 (47%, 95% CI 33%-61%) | collapsed | 2/3 | 24/218 |
| poison-cloud | Sector B2 | 105/149 (70%) | 57/66 (86%, 95% CI 76%-93%) | held | 19/20 | 159/218 |

### attack (train 14 series → holdout 6, ceil(2n/3)=14 of 20; held 2, collapsed 1, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| rolling-thunder | Sector C2 | 2/2 (100%) | no holdout casts | untested | 1/1 | 2/196 |
| from-the-shadows | Sector C2 | 2/2 (100%) | 1/2 (50%, 95% CI 10%-90%) | held | 2/3 | 3/196 |
| armageddon | Sector C1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/196 |
| viper's-pit | Sector A3 | 1/1 (100%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 1/2 | 1/196 |
| toxic-screen | Sector C2 | 134/142 (94%) | 50/54 (93%, 95% CI 82%-97%) | held | 20/20 | 184/196 |

## Team Liquid Visa — Fracture

### defense (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 2, collapsed 1, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| steel-garden | Sector B1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/99 |
| cyber-cage | Sector B1 | 74/108 (68%) | 19/46 (41%, 95% CI 28%-56%) | collapsed | 4/9 | 50/99 |
| incendiary | Sector B1 | 21/33 (64%) | 7/14 (50%, 95% CI 27%-73%) | held | 6/10 | 28/99 |
| spycam | Sector B1 | 44/73 (60%) | 14/28 (50%, 95% CI 33%-67%) | held | 4/9 | 52/99 |
| razorvine | Sector B1 | 12/20 (60%) | no holdout casts | untested | 1/1 | 6/99 |

### attack (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 1, collapsed 2, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| shear | Sector A2 | 12/12 (100%) | no holdout casts | untested | 1/1 | 11/101 |
| trapwire | Sector A2 | 57/93 (61%) | 37/66 (56%, 95% CI 44%-67%) | held | 8/9 | 84/101 |
| rolling-thunder | Sector B1 | 5/10 (50%) | 2/6 (33%, 95% CI 10%-70%) | collapsed | 3/8 | 7/101 |
| boom-bot | Sector C3 | 4/8 (50%) | no holdout casts | untested | 1/3 | 4/101 |
| orbital-strike | Sector A1 | 3/6 (50%) | 1/6 (17%, 95% CI 3%-56%) | collapsed | 2/8 | 4/101 |

## G2 Gozen — Haven

### defense (train 8 series → holdout 3, ceil(2n/3)=8 of 11; held 0, collapsed 0, untested 5)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| poison-cloud | Sector C1 | 9/9 (100%) | no holdout casts | untested | 1/1 | 9/124 |
| dimensional-drift | Sector C1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/124 |
| orbital-strike | Sector B2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/124 |
| seekers | Sector C1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/124 |
| viper's-pit | Sector C2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/124 |

### attack (train 8 series → holdout 3, ceil(2n/3)=8 of 11; held 1, collapsed 0, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector C3 | 10/10 (100%) | no holdout casts | untested | 1/1 | 10/111 |
| orbital-strike | Sector B2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/111 |
| turret | Sector B3 | 15/17 (88%) | no holdout casts | untested | 1/1 | 10/111 |
| gatecrash | Sector B3 | 3/4 (75%) | no holdout casts | untested | 1/1 | 3/111 |
| spycam | Sector B3 | 14/19 (74%) | 16/32 (50%, 95% CI 34%-66%) | held | 3/6 | 30/111 |

## G2 Gozen — Split

### defense (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 3, collapsed 2, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 60/68 (88%) | 28/31 (90%, 95% CI 75%-97%) | held | 10/10 | 88/101 |
| poison-cloud | Sector B2 | 54/67 (81%) | 25/28 (89%, 95% CI 73%-96%) | held | 10/10 | 77/101 |
| shear | Sector C2 | 3/4 (75%) | 4/28 (14%, 95% CI 6%-32%) | collapsed | 1/4 | 7/101 |
| high-gear | Sector C2 | 3/4 (75%) | 5/21 (24%, 95% CI 11%-45%) | collapsed | 1/4 | 7/101 |
| shrouded-step | Sector A2 | 20/30 (67%) | 18/27 (67%, 95% CI 48%-81%) | held | 5/7 | 29/101 |

### attack (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 2, collapsed 2, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| steel-garden | Sector C2 | 1/1 (100%) | 1/3 (33%, 95% CI 6%-79%) | collapsed | 2/3 | 2/116 |
| toxic-screen | Sector C2 | 73/87 (84%) | 23/29 (79%, 95% CI 62%-90%) | held | 9/10 | 96/116 |
| showstopper | Sector C2 | 4/5 (80%) | no holdout casts | untested | 2/3 | 4/116 |
| viper's-pit | Sector C1 | 2/3 (67%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 2/4 | 2/116 |
| poison-cloud | Sector C3 | 34/55 (62%) | 10/19 (53%, 95% CI 32%-73%) | held | 5/10 | 43/116 |

## VISA KRÜ Blaze — Lotus

### defense (train 11 series → holdout 5, ceil(2n/3)=11 of 16; held 1, collapsed 2, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector B2 | 115/115 (100%) | 12/12 (100%, 95% CI 76%-100%) | held | 12/12 | 127/167 |
| from-the-shadows | Sector B1 | 8/10 (80%) | 2/6 (33%, 95% CI 10%-70%) | collapsed | 6/12 | 10/167 |
| stealth-drone | Sector B2 | 22/31 (71%) | 19/43 (44%, 95% CI 30%-59%) | collapsed | 7/10 | 41/167 |
| razorvine | Sector B1 | 39/58 (67%) | no holdout casts | untested | 3/3 | 22/167 |
| boom-bot | Sector B2 | 28/44 (64%) | no holdout casts | untested | 4/6 | 28/167 |

### attack (train 11 series → holdout 5, ceil(2n/3)=11 of 16; held 1, collapsed 2, untested 2)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector A3 | 95/95 (100%) | 12/12 (100%, 95% CI 76%-100%) | held | 12/12 | 107/144 |
| armageddon | Sector C1 | 2/2 (100%) | 0/5 (0%, 95% CI 0%-43%) | collapsed | 2/7 | 2/144 |
| shear | Sector A2 | 25/31 (81%) | no holdout casts | untested | 3/3 | 24/144 |
| turret | Sector A2 | 23/34 (68%) | no holdout casts | untested | 3/3 | 21/144 |
| nightfall | Sector B3 | 4/6 (67%) | 1/7 (14%, 95% CI 3%-51%) | collapsed | 2/8 | 5/144 |

## VISA KRÜ Blaze — Bind

### defense (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 0, collapsed 4, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| regrowth | Sector C2 | 1/1 (100%) | 0/5 (0%, 95% CI 0%-43%) | collapsed | 1/3 | 1/88 |
| showstopper | Sector C1 | 1/1 (100%) | 1/4 (25%, 95% CI 5%-70%) | collapsed | 1/4 | 2/88 |
| viper's-pit | Sector C1 | 1/1 (100%) | 0/1 (0%, 95% CI 0%-79%) | collapsed | 1/2 | 1/88 |
| armageddon | Sector C3 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/88 |
| trademark | Sector B2 | 1/1 (100%) | 12/29 (41%, 95% CI 26%-59%) | collapsed | 2/4 | 13/88 |

### attack (train 7 series → holdout 3, ceil(2n/3)=7 of 10; held 1, collapsed 1, untested 3)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| steel-garden | Sector B1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/105 |
| armageddon | Sector B1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/105 |
| dimensional-drift | Sector B1 | 10/11 (91%) | no holdout casts | untested | 5/6 | 10/105 |
| toxic-screen | Sector A2 | 52/58 (90%) | 3/28 (11%, 95% CI 4%-27%) | collapsed | 4/8 | 55/105 |
| trademark | Sector A2 | 9/11 (82%) | 23/29 (79%, 95% CI 62%-90%) | held | 3/4 | 32/105 |

## Shopify Rebellion Gold — Haven

### defense (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 1, collapsed 0, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| neural-theft | Sector A2 | 2/2 (100%) | no holdout casts | untested | 2/2 | 2/76 |
| kill-contract | Sector B2 | 2/2 (100%) | no holdout casts | untested | 1/1 | 2/76 |
| contingency | Sector A1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/76 |
| dimensional-drift | Sector C2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/76 |
| toxic-screen | Sector A2 | 25/29 (86%) | 13/25 (52%, 95% CI 34%-70%) | held | 4/5 | 38/76 |

### attack (train 6 series → holdout 2, ceil(2n/3)=6 of 8; held 4, collapsed 0, untested 1)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector C3 | 32/32 (100%) | 25/25 (100%, 95% CI 87%-100%) | held | 5/5 | 57/92 |
| viper's-pit | Sector B2 | 1/1 (100%) | 1/2 (50%, 95% CI 10%-90%) | held | 2/3 | 2/92 |
| turret | Sector B3 | 27/31 (87%) | 22/29 (76%, 95% CI 58%-88%) | held | 5/5 | 49/92 |
| kill-contract | Sector A2 | 4/5 (80%) | no holdout casts | untested | 1/2 | 4/92 |
| lockdown | Sector C2 | 3/4 (75%) | 2/3 (67%, 95% CI 21%-94%) | held | 3/5 | 5/92 |

## FlyQuest Red — Haven

### defense (train 8 series → holdout 4, ceil(2n/3)=8 of 12; held 1, collapsed 0, untested 4)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| stealth-drone | Sector C2 | 5/5 (100%) | no holdout casts | untested | 1/1 | 5/141 |
| armageddon | Sector B2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/141 |
| dimensional-drift | Sector A1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/141 |
| toxic-screen | Sector B2 | 23/24 (96%) | 49/52 (94%, 95% CI 84%-98%) | held | 6/6 | 72/141 |
| spycam | Sector A2 | 47/51 (92%) | no holdout casts | untested | 5/5 | 47/141 |

### attack (train 8 series → holdout 4, ceil(2n/3)=8 of 12; held 1, collapsed 1, untested 3)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| toxic-screen | Sector C3 | 17/17 (100%) | 50/50 (100%, 95% CI 93%-100%) | held | 6/6 | 67/130 |
| armageddon | Sector A3 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/130 |
| dimensional-drift | Sector B2 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/130 |
| lockdown | Sector A2 | 1/1 (100%) | 0/4 (0%, 95% CI 0%-49%) | collapsed | 1/5 | 1/130 |
| viper's-pit | Sector C1 | 1/1 (100%) | no holdout casts | untested | 1/1 | 1/130 |

## Karmine Corp GC — Lotus

### defense (train 6 series → holdout 3, ceil(2n/3)=6 of 9; held 3, collapsed 2, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| spycam | Sector B1 | 52/75 (69%) | 21/29 (72%, 95% CI 54%-85%) | held | 8/9 | 67/92 |
| cyber-cage | Sector B1 | 75/116 (65%) | 32/49 (65%, 95% CI 51%-77%) | held | 8/9 | 59/92 |
| from-the-shadows | Sector B1 | 3/5 (60%) | 1/2 (50%, 95% CI 10%-90%) | held | 4/7 | 4/92 |
| fast-lane | Sector B1 | 12/23 (52%) | 1/11 (9%, 95% CI 2%-38%) | collapsed | 2/9 | 11/92 |
| hunter's-fury | Sector C2 | 5/10 (50%) | 0/4 (0%, 95% CI 0%-49%) | collapsed | 2/9 | 5/92 |

### attack (train 6 series → holdout 3, ceil(2n/3)=6 of 9; held 2, collapsed 3, untested 0)

| Ability | Zone | Train | Holdout | Verdict | Series majority | Cast rounds / eligible |
|---|---|---|---|---|---|---|
| trapwire | Sector A2 | 95/110 (86%) | 46/48 (96%, 95% CI 86%-99%) | held | 9/9 | 75/83 |
| from-the-shadows | Sector A2 | 4/8 (50%) | 0/2 (0%, 95% CI 0%-66%) | collapsed | 2/7 | 4/83 |
| fast-lane | Sector A3 | 17/35 (49%) | 11/20 (55%, 95% CI 34%-74%) | held | 4/8 | 28/83 |
| rolling-thunder | Sector B3 | 3/7 (43%) | 1/4 (25%, 95% CI 5%-70%) | collapsed | 2/8 | 4/83 |
| cyber-cage | Sector A2 | 35/90 (39%) | 18/48 (38%, 95% CI 25%-52%) | collapsed | 0/8 | 40/83 |
