# Act-grade deep cases — where team-specific scouting beats the league pattern

Of **190 act-grade tendencies** in the corpus (held on holdout, >=20 holdout casts, Wilson CI low >= 50%), the league baseline — modal cast sector of other teams on the same map/side/ability over the slice's train series — picks the **same zone for 172**, a **different zone for only 4**, and does not exist for **14** (no other-team casts in the train series). Cast-weighted holdout share, team zone vs league zone on the same tendencies: all act with league data **83.8% vs 82.1%** (176 tendencies, 6,663 holdout casts); different-zone subset **91.7% vs 1.7%** (4 tendencies, 121 holdout casts).

The honest headline is double-edged: most act-grade habits are generic league patterns a coach could prep without team-specific scouting — and the few that are not are extreme (league zone collects almost nothing). This page lists **every** different-zone act case in the corpus, ranked by score = (team holdout share - league holdout share) x holdout sample, plus three act cases with no league baseline at all, and three counterexamples. Machine-readable version: [act-cases.json](act-cases.json); full ranking and per-tendency league fields: [grid-corpus-summary.json](grid-corpus-summary.json); method: [CORPUS.md](CORPUS.md).

## Team-specific act cases (league zone differs) — all of them

### 1. FlyQuest Red — Haven defense, toxic-screen from Sector B2 (no single super-region label) [act_different_zone]

- Slice: 12 series (8 train / 4 holdout). Train 23/24 = 95.8% -> holdout 49/52 = 94.2% (Wilson CI 84.4%-98.0%), grade **act**.
- League comparison: league zone Sector A2, league holdout 0/52 = 0.0%; difference +0.942, score 49.
- Callout annotation: Sector B2 on Haven is mixed/empty in the calibration map (label_confidence=low); no single super-region label is claimed — brief the sector only.
- Coach action: Plan the Haven attack around a Viper wall cast from Sector B2, not the league-typical Sector A2: expect the wall setup/timing from B2, bait or force the wall early before committing to a site hit, and clear B2 on rotations. Sector B2 has no single callout super-region in the calibration map, so brief it as 'Sector B2' and pin the exact wall line on VOD.
- Caveat: Toxic Screen's cast sector is where Viper stood, not where the wall runs; the wall line itself must come from VOD. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

### 2. Evil Geniuses — Lotus defense, poison-cloud from Sector B1 (C super-region) [act_different_zone]

- Slice: 8 series (6 train / 2 holdout). Train 71/72 = 98.6% -> holdout 23/26 = 88.5% (Wilson CI 71.0%-96.0%), grade **act**.
- League comparison: league zone Sector B2, league holdout 0/26 = 0.0%; difference +0.885, score 23.
- Callout annotation: All callout anchors inside Sector B1 on Lotus are in the C super-region (label_confidence=medium_super_region_only): the sector may be briefed as 'C super-region', not as any single callout.
- Coach action: Expect the defensive Poison Cloud to be cast from Sector B1 (C super-region on Lotus) rather than the league-typical Sector B2: time C-side entries around the orb (force it early or wait out its fuel), and do not assume the orb covers the same choke a B2-cast orb would. Confirm the landing spot on VOD before building a set play around it.
- Caveat: Poison Cloud is thrown/launched, so cast sector and landing sector can differ more than for placed utility. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

### 3. G2 Esports — Split defense, toxic-screen from Sector B1 (no single super-region label) [act_different_zone]

- Slice: 8 series (6 train / 2 holdout). Train 54/54 = 100.0% -> holdout 22/23 = 95.7% (Wilson CI 79.0%-99.2%), grade **act**.
- League comparison: league zone Sector B2, league holdout 0/23 = 0.0%; difference +0.957, score 22.
- Callout annotation: Sector B1 on Split is mixed/empty in the calibration map (label_confidence=low); no single super-region label is claimed — brief the sector only.
- Coach action: Brief the Split attack for a Viper wall cast from Sector B1, not the league-typical Sector B2: prepare wall-timing plays (bait, wait out, or hit before the wall is up) aimed at a B1 setup, and check B1 when clearing for the Viper. Neither sector has a single callout super-region, so keep the brief at sector level until VOD pins the wall line.
- Caveat: Toxic Screen's cast sector is where Viper stood, not where the wall runs. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

### 4. Wadadaa — Sunset defense, shear from Sector B1 (no single super-region label) [act_different_zone]

- Slice: 9 series (6 train / 3 holdout). Train 26/28 = 92.9% -> holdout 17/20 = 85.0% (Wilson CI 64.0%-94.8%), grade **act**.
- League comparison: league zone Sector C2, league holdout 2/20 = 10.0%; difference +0.750, score 15.
- Callout annotation: Sector B1 on Sunset is mixed/empty in the calibration map (label_confidence=low); no single super-region label is claimed — brief the sector only.
- Coach action: Expect the defensive Shear to be cast from Sector B1 rather than the league-typical Sector C2: probe B1-side approaches with utility before committing bodies through them, and do not spend the same clearing utility on C2 that a generic Sunset prep would. Verify the exact Shear placement on VOD; neither sector carries a single super-region label.
- Caveat: Shear's cast sector shows where it was deployed from; the trigger line's exact position needs VOD. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

## Act cases with no league baseline (generic prep says nothing)

These are not proven different from a league pattern — no other team in the train series cast the ability on that map/side, usually because opposing compositions lacked the agent. They are listed separately so the different-zone count above is never inflated.

### 1. G2 Esports — Haven defense, toxic-screen from Sector A2 (C super-region) [act_no_league_baseline]

- Slice: 12 series (8 train / 4 holdout). Train 12/12 = 100.0% -> holdout 40/42 = 95.2% (Wilson CI 84.2%-98.7%), grade **act**.
- League comparison: no league baseline (no other-team casts in train series).
- Callout annotation: All callout anchors inside Sector A2 on Haven are in the C super-region (label_confidence=medium_super_region_only): the sector may be briefed as 'C super-region', not as any single callout.
- Coach action: No league baseline exists here (no other team in the train series cast Toxic Screen on Haven defense), so generic prep says nothing: brief from this team's own habit — wall cast from Sector A2 (C super-region on Haven) in 40 of 42 holdout casts. Time C-side hits around that wall and verify the wall line on VOD.
- Caveat: Absence of a league baseline reflects opponent compositions in the train series (no opposing Viper casts), not proof that no other team plays this way. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

### 2. Teevee — Haven attack, alarmbot from Sector B3 (no single super-region label) [act_no_league_baseline]

- Slice: 13 series (9 train / 4 holdout). Train 4/6 = 66.7% -> holdout 45/52 = 86.5% (Wilson CI 74.7%-93.3%), grade **act**.
- League comparison: no league baseline (no other-team casts in train series).
- Callout annotation: Sector B3 on Haven is mixed/empty in the calibration map (label_confidence=low); no single super-region label is claimed — brief the sector only.
- Coach action: No league baseline (no other team in the train series cast Alarmbot on Haven attack): brief from the team's own habit — Alarmbot cast from Sector B3 on attack, i.e. flank/info coverage originating in B3. Clear or destroy the bot before late-round flanks through that sector and note its timing; B3 has no single super-region label, so pin the exact spot on VOD.
- Caveat: Absence of a league baseline reflects opponent compositions in the train series, not proof of uniqueness league-wide. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

### 3. Wadadaa — Ascent attack, shear from Sector A2 (B super-region) [act_no_league_baseline]

- Slice: 11 series (8 train / 3 holdout). Train 63/73 = 86.3% -> holdout 32/36 = 88.9% (Wilson CI 74.7%-95.6%), grade **act**.
- League comparison: no league baseline (no other-team casts in train series).
- Callout annotation: All callout anchors inside Sector A2 on Ascent are in the B super-region (label_confidence=medium_super_region_only): the sector may be briefed as 'B super-region', not as any single callout.
- Coach action: No league baseline (no other team in the train series cast Shear on Ascent attack): brief from the team's own habit — Shear cast from Sector A2 (B super-region on Ascent) on attack. Expect B-side flank/post-plant Shear coverage originating in A2, probe before retaking through it, and confirm the exact placement on VOD.
- Caveat: Absence of a league baseline reflects opponent compositions in the train series, not proof of uniqueness league-wide. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

## Counterexamples

### 1. Team Liquid Visa — Haven defense, cyber-cage from Sector A2 (C super-region) [generic_act_same_zone]

- Slice: 21 series (14 train / 7 holdout). Train 91/132 = 68.9% -> holdout 74/118 = 62.7% (Wilson CI 53.7%-70.9%), grade **act**.
- League comparison: league zone Sector A2, league holdout 74/118 = 62.7%; difference +0.000, score 0.
- Callout annotation: All callout anchors inside Sector A2 on Haven are in the C super-region (label_confidence=medium_super_region_only): the sector may be briefed as 'C super-region', not as any single callout.
- Coach action: This is an act-grade habit, but the league modal zone is the same Sector A2 (C super-region on Haven): standard league prep already covers it. Build the usual C-side cage-timing plan; do not spend team-specific anti-strat time here.
- Caveat: Same-zone does not mean weak — the habit held on 74/118 holdout casts. It means the edge is generic, not scouted. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

### 2. Made In Brazil — Split defense, toxic-screen from Sector B1 (no single super-region label) [collapsed_do_not_act]

- Slice: 17 series (12 train / 5 holdout). Train 61/102 = 59.8% -> holdout 0/56 = 0.0% (Wilson CI 0.0%-6.4%), grade **do-not-act**.
- League comparison: league zone Sector B2, league holdout 47/56 = 83.9%; difference -0.839, score -47.
- Callout annotation: Sector B1 on Split is mixed/empty in the calibration map (label_confidence=low); no single super-region label is claimed — brief the sector only.
- Coach action: Do not build anything around the old Sector B1 wall habit: it collapsed to 0/56 on holdout while the league-typical Sector B2 collected 83.9% of casts — the setup moved to the generic spot. Re-scout current series before briefing a wall plan.
- Caveat: A collapsed tendency is evidence the habit moved, not evidence about where it will be next series. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

### 3. Gentle Mates (2) — Haven attack, high-gear from Sector B3 (no single super-region label) [watch_different_zone]

- Slice: 8 series (6 train / 2 holdout). Train 238/341 = 69.8% -> holdout 47/82 = 57.3% (Wilson CI 46.5%-67.5%), grade **watch**.
- League comparison: league zone Sector C2, league holdout 6/82 = 7.3%; difference +0.500, score 41.
- Callout annotation: Sector B3 on Haven is mixed/empty in the calibration map (label_confidence=low); no single super-region label is claimed — brief the sector only.
- Coach action: Different-zone is not automatically act-grade: this habit held (47/82 from Sector B3 vs league Sector C2) but its CI crosses 50%, so note it and verify on VOD before committing utility to a B3-specific plan.
- Caveat: Watch grade = held but not proven more-likely-than-not at 95% confidence; treat as a lead, not a plan. Cast position, not landing/setup location: GRID gives where the ability was cast from, and a 3x3 sector is coarse (roughly a third of the map per axis). Use the sector to aim VOD review and timing plans, not as an exact lineup or trap location.

## Caveats

- Positions are cast positions; GRID provides no landing or setup locations. Cast sector != landing sector, especially for thrown/launched utility.
- Zones are a neutral 3x3 sector grid: one sector spans roughly a third of the map per axis. A super-region label is only claimed where docs/callout-map.json marks the sector medium_super_region_only; mixed/empty sectors and uncalibrated maps (Summit) get no callout label.
- The league baseline pools other teams from the slice's train series only (the opponents faced), not every team in the corpus; a null league baseline usually means opposing compositions never cast that ability on that map/side.
- Holdout shares are measured on the slice's later series; rosters, patches and compositions change, so act grade is evidence about the sampled period, not a guarantee.
