# Self-scout — our own predictable tendencies (Cloud9 + GC)

What would an opponent's watchcard say about *us*? Each item below is a cast-origin tendency that cleared a frozen gate: train n >= 12 with Wilson CI low >= 50%, holdout n >= 10, train and holdout share both >= 50% (direction consistent), a league comparator, and at most one item per (map, side, zone). A team needs >= 3 distinct items; below that the coverage is labelled partial and never padded. Cloud9 and each GC team are reported separately — nothing is pooled across teams.

**Honesty first:** a predictable tendency is not a proven exploitable weakness. This is descriptive, not predictive or causal; no exploitation or round outcome was measured. Cast origin (3x3 sector) is not the landing spot or intent. Items in the league-default zone are generic predictability shared with other teams, not team-specific flaws. Exact per-tendency series counts are not in the aggregates: the "across >= 2 matches" condition is met by a provable lower bound (hits in both the disjoint train and holdout series sets), and the exact count is not claimed.

| Team | Cohort | Gate | Items | Maps covered | League-default / team-specific |
|---|---|---|---:|---|---:|
| Cloud9 | Cloud9 | pass | 5 | Haven, Lotus | 5 / 0 |
| G2 Gozen | GC | pass | 3 | Haven, Split | 3 / 0 |
| Karmine Corp GC | GC | pass | 3 | Haven, Lotus | 3 / 0 |
| Shopify Rebellion Gold | GC | pass | 3 | Haven | 2 / 1 |
| FlyQuest Red | GC | pass | 9 | Ascent, Haven, Lotus, Split | 7 / 2 |

## Cloud9 (Cloud9) — 5 items, gate: pass

Coverage: 20 frozen tendencies examined over Haven, Lotus (only maps with an eligible slice; no claim for other maps); 5 qualified before de-duplication.

- **Predictable cast origin: Lotus attack toxic-screen cast from Sector A3.**
  Evidence: train 28/32 (88%, Wilson CI low 72%); holdout 47/47 (100%, Wilson CI low 92%); direction consistent (held across the chronological split). Denominator: 75/79 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 13 series).
  Comparator: league modal zone Sector A3, league holdout 47/47 (100%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Lotus attack toxic-screen from Sector A3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Lotus defense toxic-screen cast from Sector B2.**
  Evidence: train 26/26 (100%, Wilson CI low 87%); holdout 45/45 (100%, Wilson CI low 92%); direction consistent (held across the chronological split). Denominator: 71/71 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 13 series).
  Comparator: league modal zone Sector B2, league holdout 45/45 (100%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Lotus defense toxic-screen from Sector B2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Lotus attack shear cast from Sector A2.**
  Evidence: train 37/37 (100%, Wilson CI low 91%); holdout 47/49 (96%, Wilson CI low 86%); direction consistent (held across the chronological split). Denominator: 84/86 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 13 series).
  Comparator: league modal zone Sector A2, league holdout 47/49 (96%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Lotus attack shear from Sector A2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Haven attack toxic-screen cast from Sector C3.**
  Evidence: train 43/45 (96%, Wilson CI low 85%); holdout 23/23 (100%, Wilson CI low 86%); direction consistent (held across the chronological split). Denominator: 66/68 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector C3, league holdout 23/23 (100%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Haven attack toxic-screen from Sector C3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Haven attack turret cast from Sector B3.**
  Evidence: train 45/59 (76%, Wilson CI low 64%); holdout 11/14 (79%, Wilson CI low 52%); direction consistent (held across the chronological split). Denominator: 56/73 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector B3, league holdout 11/14 (79%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: moderate descriptive support (holdout CI low >= 50% but < 20 holdout casts).
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Haven attack turret from Sector B3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.

## G2 Gozen (GC) — 3 items, gate: pass

Coverage: 20 frozen tendencies examined over Haven, Split (only maps with an eligible slice; no claim for other maps); 4 qualified before de-duplication; suppressed as redundant: Split defense poison-cloud from Sector B2 (same map/side/zone as a stronger kept item).

- **Predictable cast origin: Split defense toxic-screen cast from Sector B2.**
  Evidence: train 60/68 (88%, Wilson CI low 78%); holdout 28/31 (90%, Wilson CI low 75%); direction consistent (held across the chronological split). Denominator: 88/99 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 10 series).
  Comparator: league modal zone Sector B2, league holdout 28/31 (90%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Split defense toxic-screen from Sector B2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Split attack toxic-screen cast from Sector C2.**
  Evidence: train 73/87 (84%, Wilson CI low 75%); holdout 23/29 (79%, Wilson CI low 62%); direction consistent (held across the chronological split). Denominator: 96/116 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 10 series).
  Comparator: league modal zone Sector C2, league holdout 23/29 (79%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Split attack toxic-screen from Sector C2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Haven attack spycam cast from Sector B3.**
  Evidence: train 14/19 (74%, Wilson CI low 51%); holdout 16/32 (50%, Wilson CI low 34%); direction consistent (held across the chronological split). Denominator: 30/51 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 11 series).
  Comparator: league modal zone Sector B3, league holdout 16/32 (50%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: provisional (held on point estimate, but holdout CI low < 50% -- direction consistent, precision limited).
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Haven attack spycam from Sector B3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.

## Karmine Corp GC (GC) — 3 items, gate: pass

Coverage: 20 frozen tendencies examined over Haven, Lotus (only maps with an eligible slice; no claim for other maps); 4 qualified before de-duplication; suppressed as redundant: Lotus defense cyber-cage from Sector B1 (same map/side/zone as a stronger kept item).

- **Predictable cast origin: Lotus attack trapwire cast from Sector A2.**
  Evidence: train 95/110 (86%, Wilson CI low 79%); holdout 46/48 (96%, Wilson CI low 86%); direction consistent (held across the chronological split). Denominator: 141/158 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 9 series).
  Comparator: league modal zone Sector A2, league holdout 46/48 (96%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Lotus attack trapwire from Sector A2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Lotus defense spycam cast from Sector B1.**
  Evidence: train 52/75 (69%, Wilson CI low 58%); holdout 21/29 (72%, Wilson CI low 54%); direction consistent (held across the chronological split). Denominator: 73/104 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 9 series).
  Comparator: league modal zone Sector B1, league holdout 21/29 (72%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Lotus defense spycam from Sector B1 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Haven attack spycam cast from Sector B3.**
  Evidence: train 49/58 (84%, Wilson CI low 73%); holdout 20/39 (51%, Wilson CI low 36%); direction consistent (held across the chronological split). Denominator: 69/97 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 9 series).
  Comparator: league modal zone Sector B3, league holdout 20/39 (51%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: provisional (held on point estimate, but holdout CI low < 50% -- direction consistent, precision limited).
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Haven attack spycam from Sector B3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.

## Shopify Rebellion Gold (GC) — 3 items, gate: pass

Coverage: 10 frozen tendencies examined over Haven (only maps with an eligible slice; no claim for other maps); 3 qualified before de-duplication.

- **Predictable cast origin: Haven attack toxic-screen cast from Sector C3.**
  Evidence: train 32/32 (100%, Wilson CI low 89%); holdout 25/25 (100%, Wilson CI low 87%); direction consistent (held across the chronological split). Denominator: 57/57 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector C3, league holdout 25/25 (100%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Haven attack toxic-screen from Sector C3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Haven attack turret cast from Sector B3.**
  Evidence: train 27/31 (87%, Wilson CI low 71%); holdout 22/29 (76%, Wilson CI low 58%); direction consistent (held across the chronological split). Denominator: 49/60 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector B3, league holdout 22/29 (76%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Haven attack turret from Sector B3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Haven defense toxic-screen cast from Sector A2.**
  Evidence: train 25/29 (86%, Wilson CI low 69%); holdout 13/25 (52%, Wilson CI low 34%); direction consistent (held across the chronological split). Denominator: 38/54 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector B2, league holdout 12/25 (48%), team minus league +4% — different from the league modal zone and ahead of it on holdout casts: team-specific predictability an opponent scouting this team could prep for.
  Confidence: provisional (held on point estimate, but holdout CI low < 50% -- direction consistent, precision limited).
  Coaching adjustment: Prioritise variation for Haven defense toxic-screen from Sector A2: drill an alternate cast origin and occasionally show the league modal zone (Sector B2) as a change-up, since this tendency is team-specific rather than league-default. Confirm in VOD before changing the default.

## FlyQuest Red (GC) — 9 items, gate: pass

Coverage: 40 frozen tendencies examined over Ascent, Haven, Lotus, Split (only maps with an eligible slice; no claim for other maps); 10 qualified before de-duplication; suppressed as redundant: Lotus attack poison-cloud from Sector A3 (same map/side/zone as a stronger kept item).

- **Predictable cast origin: Haven attack toxic-screen cast from Sector C3.**
  Evidence: train 17/17 (100%, Wilson CI low 82%); holdout 50/50 (100%, Wilson CI low 93%); direction consistent (held across the chronological split). Denominator: 67/67 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 12 series).
  Comparator: league modal zone Sector C3, league holdout 50/50 (100%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Haven attack toxic-screen from Sector C3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Split defense poison-cloud cast from Sector B2.**
  Evidence: train 48/52 (92%, Wilson CI low 82%); holdout 29/29 (100%, Wilson CI low 88%); direction consistent (held across the chronological split). Denominator: 77/81 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 9 series).
  Comparator: league modal zone Sector B2, league holdout 29/29 (100%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Split defense poison-cloud from Sector B2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Haven defense toxic-screen cast from Sector B2.**
  Evidence: train 23/24 (96%, Wilson CI low 80%); holdout 49/52 (94%, Wilson CI low 84%); direction consistent (held across the chronological split). Denominator: 72/76 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 12 series).
  Comparator: league modal zone Sector A2, league holdout 0/52 (0%), team minus league +94% — different from the league modal zone and ahead of it on holdout casts: team-specific predictability an opponent scouting this team could prep for.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Prioritise variation for Haven defense toxic-screen from Sector B2: drill an alternate cast origin and occasionally show the league modal zone (Sector A2) as a change-up, since this tendency is team-specific rather than league-default. Confirm in VOD before changing the default.
- **Predictable cast origin: Ascent defense alarmbot cast from Sector B1.**
  Evidence: train 16/22 (73%, Wilson CI low 52%); holdout 23/24 (96%, Wilson CI low 80%); direction consistent (held across the chronological split). Denominator: 39/46 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector B1, league holdout 23/24 (96%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: stronger descriptive support (holdout CI low >= 50% over >= 20 holdout casts; action grade 'act').
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Ascent defense alarmbot from Sector B1 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Lotus attack toxic-screen cast from Sector A3.**
  Evidence: train 20/20 (100%, Wilson CI low 84%); holdout 12/12 (100%, Wilson CI low 76%); direction consistent (held across the chronological split). Denominator: 32/32 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector A3, league holdout 12/12 (100%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: moderate descriptive support (holdout CI low >= 50% but < 20 holdout casts).
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Lotus attack toxic-screen from Sector A3 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Split defense shrouded-step cast from Sector A2.**
  Evidence: train 18/25 (72%, Wilson CI low 52%); holdout 10/12 (83%, Wilson CI low 55%); direction consistent (held across the chronological split). Denominator: 28/37 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 9 series).
  Comparator: league modal zone Sector A1, league holdout 0/12 (0%), team minus league +83% — different from the league modal zone and ahead of it on holdout casts: team-specific predictability an opponent scouting this team could prep for.
  Confidence: moderate descriptive support (holdout CI low >= 50% but < 20 holdout casts).
  Coaching adjustment: Prioritise variation for Split defense shrouded-step from Sector A2: drill an alternate cast origin and occasionally show the league modal zone (Sector A1) as a change-up, since this tendency is team-specific rather than league-default. Confirm in VOD before changing the default.
- **Predictable cast origin: Ascent attack turret cast from Sector A2.**
  Evidence: train 15/21 (71%, Wilson CI low 50%); holdout 14/20 (70%, Wilson CI low 48%); direction consistent (held across the chronological split). Denominator: 29/41 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector A2, league holdout 14/20 (70%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: provisional (held on point estimate, but holdout CI low < 50% -- direction consistent, precision limited).
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Ascent attack turret from Sector A2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Ascent attack shrouded-step cast from Sector C2.**
  Evidence: train 15/17 (88%, Wilson CI low 66%); holdout 7/10 (70%, Wilson CI low 40%); direction consistent (held across the chronological split). Denominator: 22/27 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector C2, league holdout 7/10 (70%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: provisional (held on point estimate, but holdout CI low < 50% -- direction consistent, precision limited).
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Ascent attack shrouded-step from Sector C2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.
- **Predictable cast origin: Lotus attack shear cast from Sector A2.**
  Evidence: train 17/23 (74%, Wilson CI low 54%); holdout 9/16 (56%, Wilson CI low 33%); direction consistent (held across the chronological split). Denominator: 26/39 eligible casts in total (eligible observations = casts of this ability on this side on this map); train and holdout denominators kept separate above. Matches: >= 2 distinct series by lower bound (exact count not in aggregates; slice context 8 series).
  Comparator: league modal zone Sector A2, league holdout 9/16 (56%), team minus league +0% — league-default zone: the predictability is generic, shared with other teams -- not evidence of a team-specific flaw.
  Confidence: provisional (held on point estimate, but holdout CI low < 50% -- direction consistent, precision limited).
  Coaching adjustment: Drill a second cast-origin variant (or a fake) for Lotus attack shear from Sector A2 so the league-standard default is one option, not the only one; review in VOD whether the origin telegraphs timing. Do not abandon a league-standard setup on this evidence alone.

Source: docs/grid-corpus-summary.json frozen tendencies (same aggregates as docs/watchcards.json and the validation reports), regenerated deterministically by tools/self_scout.py into docs/self-scout.json. Side-pooled docs/grid-*-aggregate.json files use different denominators and were not pooled in.
