# Callout calibration: neutral 3×3 sectors → real VALORANT callouts (12 maps)

Generated 2026-12-26 for Lotus/Ascent; expanded the same day to the remaining ten GRID maps with sufficient local data (Haven, Split, Bind, Pearl, Icebox, Fracture, Sunset, Breeze, Abyss, Corrode). Scope: verification + lookup tables only. The demo page, README and `analysis.py` were **not** changed; nothing was pushed.

## Verdict

- **GRID positions and valorant-api.com callout locations are in the same game-world coordinate system** (same origin, same axes, same scale). No flip, swap or offset correction is needed. Evidence: plant/defuse/spawn anchors below, plus every callout anchor (Lotus 28/28, Ascent 22/22) falling inside the GRID map bounds.
- The one real trap is the **minimap projection, which swaps axes**: game `y` drives the horizontal minimap coordinate and game `x` drives the vertical one. Skyline Scout's normalised `x` is game `x`, so sector columns A→C run **bottom→top** on the minimap and rows 1→3 run **left→right**. The 3×3 grid is transposed relative to the minimap image — but semantically it lands on clean bands (below).
- **A single callout label per sector is not justified.** Each sector is ~3.6–5.3k game units across (Bind's x-span is the widest) and most contain 2–5 callout anchors. Super-region labels ("C area", "Mid area") are defensible for the homogeneous sectors; mixed/empty sectors must stay neutral or be labelled per-event by nearest-callout on the recovered game coordinates (formula below), not per-sector.
- One prior assumption was **falsified**: defender `toxic-screen` casts on Lotus are not near defender spawn (median 4577 units away); all 71 sampled casts cluster at **B Main** (nearest callout in 71/71, median 1066). Attacker casts cluster at **A Lobby** (71/71, median 678). That tight, single-callout clustering is itself supporting evidence for the coordinate alignment.
- **Expansion verdict (10 more maps): identity holds on every map.** Plant/defuse/spawn anchors were re-run per map (plant n=90–507, spawn n=725–3680 per side; table below). No map was left unlabelled for lack of anchors, and no flip/swap survives the combined anchors on any map. Three maps have individual displaced label anchors — Pearl (Site anchors far from plant spots, attacker-spawn anchor outside bounds), Sunset (coarsest set, 17 callouts; B Site/attacker-spawn anchors outside bounds, defender-spawn anchor a median 2699 units from actual defender spawn positions) and Breeze (defender-spawn anchor a median 2846 units away) — so their sector labels are super-region only and coarser near boundaries. Corrode's spawns sit on the bounds x-centreline, so spawn anchors alone cannot rule out an x-mirror there; the plant anchor favours identity (924 vs 1051). Labelled sectors per new map: Split/Abyss 7/9, Bind/Pearl/Fracture 6/9, Haven/Corrode 5/9, Icebox/Sunset/Breeze 4/9; every other sector stays neutral (mixed or empty).

## Sources and licence

- Callout names/anchors and minimap parameters: **valorant-api.com** public API, `GET https://valorant-api.com/v1/maps` (fetched 2026-12-26, HTTP 200; re-fetched for the expansion the same day — Lotus/Ascent entries rebuilt from the fresh fetch are byte-identical to the first pass, so the API data had not changed). Fields used per map: `uuid`, `mapUrl`, `xMultiplier`, `yMultiplier`, `xScalarToAdd`, `yScalarToAdd`, `callouts[]` (`regionName`, `superRegionName`, `location{x,y,z}`).
- GRID side: local starter clone (`~/workspace/grid-starter/`, Sky's The Limit 2026 licence). Only **map bounds and aggregate anchor distances** are reported here — no raw GRID positions or extracts.
- Machine-readable companion: [`callout-map.json`](callout-map.json).

## Transform formulas

```text
# Skyline Scout normalised (nx, ny in 0-100, from tools/grid_adapter.py normalise) -> game world
gx = bounds.min.x + nx/100 * (bounds.max.x - bounds.min.x)
gy = bounds.min.y + ny/100 * (bounds.max.y - bounds.min.y)

# game world -> minimap image fractions (u right, v down) — AXES SWAPPED
u = gy * xMultiplier + xScalarToAdd
v = gx * yMultiplier + yScalarToAdd      # yMultiplier < 0
```

| Map | GRID bounds (game units) | xMultiplier | yMultiplier | xScalarToAdd | yScalarToAdd | Callouts |
|---|---|---|---|---|---|---|
| Lotus | x 300..11000, y -5500..6550 | 7.2e-05 | -7.2e-05 | 0.454789 | 0.917752 | 28 |
| Ascent | x -4850..7550, y -11100..2200 | 7e-05 | -7e-05 | 0.813895 | 0.573242 | 22 |
| Haven | x -3700..7450, y -14100..-1800 | 7.5e-05 | -7.5e-05 | 1.09345 | 0.642728 | 21 |
| Split | x -3450..8300, y -10050..950 | 7.8e-05 | -7.8e-05 | 0.842188 | 0.697578 | 24 |
| Bind | x 100..16100, y -7300..6050 | 5.9e-05 | -5.9e-05 | 0.576941 | 0.967566 | 24 |
| Pearl | x -500..11250, y -6100..6550 | 7.8e-05 | -7.8e-05 | 0.480469 | 0.916016 | 26 |
| Icebox | x -8300..3100, y -5200..7200 | 7.2e-05 | -7.2e-05 | 0.460214 | 0.304687 | 25 |
| Fracture | x 3000..13900, y -6850..4700 | 7.8e-05 | -7.8e-05 | 0.556952 | 1.155886 | 22 |
| Sunset | x -6000..6450, y -5800..6000 | 7.8e-05 | -7.8e-05 | 0.5 | 0.515625 | 17 |
| Breeze | x -1650..11450, y -6200..7200 | 7e-05 | -7e-05 | 0.465123 | 0.833078 | 23 |
| Abyss | x -6000..6000, y -6800..5800 | 8.1e-05 | -8.1e-05 | 0.5 | 0.5 | 23 |
| Corrode | x -6000..6000, y -7100..6500 | 7e-05 | -7e-05 | 0.526158 | 0.5 | 21 |

Direct normalised→minimap shortcuts (derived by substitution, verified against the two-step form):

- Lotus: `u = 0.058789 + 0.008676*ny`, `v = 0.896152 - 0.007704*nx`
- Ascent: `u = 0.036895 + 0.009310*ny`, `v = 0.912742 - 0.008680*nx`
- Haven: `u = 0.035950 + 0.009225*ny`, `v = 0.920228 - 0.008362*nx`
- Split: `u = 0.058288 + 0.008580*ny`, `v = 0.966678 - 0.009165*nx`
- Bind: `u = 0.146241 + 0.007876*ny`, `v = 0.961666 - 0.009440*nx`
- Pearl: `u = 0.004669 + 0.009867*ny`, `v = 0.955016 - 0.009165*nx`
- Icebox: `u = 0.085814 + 0.008928*ny`, `v = 0.902287 - 0.008208*nx`
- Fracture: `u = 0.022652 + 0.009009*ny`, `v = 0.921886 - 0.008502*nx`
- Sunset: `u = 0.047600 + 0.009204*ny`, `v = 0.983625 - 0.009711*nx`
- Breeze: `u = 0.031123 + 0.009380*ny`, `v = 0.948578 - 0.009170*nx`
- Abyss: `u = -0.050800 + 0.010206*ny`, `v = 0.986000 - 0.009720*nx`
- Corrode: `u = 0.029158 + 0.009520*ny`, `v = 0.920000 - 0.008400*nx`

Sanity ranges: Lotus callout anchors project to u 0.075–0.893, v 0.220–0.817; Ascent to u 0.132–0.817, v 0.058–0.887 — all inside the minimap, with attacker/defender spawns at the expected ends (Lotus attacker spawn bottom-centre u≈0.51/v≈0.82, defender top u≈0.58/v≈0.22; Ascent attacker right u≈0.82, defender left u≈0.13). GRID bounds corners project slightly outside the callout range (bounds include margin around the playable area), e.g. Lotus u 0.059–0.926, v 0.126–0.896.

## Anchor validation (aggregate distances, game units)

Aggregate distances only; no raw GRID positions are reproduced. 8 local series scanned (2748757, 2775973, 2843060, 2819681, 2775988, 2775994, 2819682, 2843071); Lotus rounds observed 125, Ascent rounds observed 110 (spawn anchor n = rounds x 5 players per side). Exactly one distinct bounds value per map across all scanned series.

| Map | Anchor | n | Median | Max |
|---|---|---|---|---|
| Lotus | player-completed-plantBomb -> nearest Site callout | 98 | 792 | 1413 |
| Ascent | player-completed-plantBomb -> nearest Site callout | 68 | 952 | 1683 |
| Lotus | player-completed-defuseBomb -> nearest Site callout | 35 | 971 | 1517 |
| Ascent | player-completed-defuseBomb -> nearest Site callout | 23 | 1001 | 1627 |
| Lotus | game-started-round player positions -> own-side Spawn callout (attacker) | 625 | 784 | 1030 |
| Lotus | game-started-round player positions -> own-side Spawn callout (defender) | 625 | 1076 | 1322 |
| Ascent | game-started-round player positions -> own-side Spawn callout (attacker) | 550 | 1040 | 1445 |
| Ascent | game-started-round player positions -> own-side Spawn callout (defender) | 550 | 781 | 1243 |
| Lotus | toxic-screen cast position, attacker -> nearest callout (A Lobby in 71/71) | 71 | 678 | 758 |
| Lotus | toxic-screen cast position, defender -> nearest callout (B Main in 71/71); NOT defender spawn (median 4577 to Defender Side Spawn) | 71 | 1066 | 1129 |

Reading: plants must physically be on a site, defuses on the planted spike, and round-start positions in spawn — all three land within ~0.8–1.1k units (median) of the corresponding callout anchor under the identity transform, and **every** plant is within 2000 units of a Site anchor (Lotus 98/98 within 1500; Ascent 60/68 within 1500, rest within 2000). Nearest-callout for plants is sometimes a site-adjacent label (Lotus C Bend, Ascent A Rafters / B Boat House) because the `Site` anchor is a label point, not the plant-zone centroid — the super-region is always the site's.

Counterfactuals (median plant→nearest-Site distance if a flip/swap were applied): Lotus identity 792 vs mirror-x 1961 / mirror-y 1359 / mirror-both 2705 / swap-xy 8252; Ascent identity 952 vs mirror-x **888** / mirror-y 5500 / mirror-both 5422 / swap-xy 13754. Honest caveat: Ascent plants alone cannot rule out an x-mirror (A/B sites are near-symmetric in game x) — the spawn anchor does (identity medians 1040 attacker / 781 defender vs mirror-x 2762 / 1416). Conversely Lotus attacker spawn alone cannot rule out a y-mirror (784 vs 942; that spawn sits near the bounds y-centre) — defender spawn (1076 vs 2684) and plants (792 vs 1359) do. Combined, every flip/swap is ruled out on both maps. Verification strength: **strong** for origin/axes/scale identity; it does not prove sub-100-unit precision, and none is needed at sector granularity.

## Anchor validation, expansion maps (aggregate distances, game units)

Same method as above. 56 local series scanned (6 evenly-spaced-by-date series selected per target map from `meta/games.csv` ∩ locally present `val/` files; incidental games of other maps in those series also counted). Local games available at scan time: Haven 111, Split 76, Pearl 40, Bind 38, Icebox 36, Sunset 31, Fracture 24, Corrode 22, Breeze 18, Abyss 9 — every target map had enough data, so none was skipped. Exactly one distinct bounds value per map. Cells are n / median / max.

| Map | Games / rounds | Plant → nearest Site | Defuse → nearest Site | Spawn attacker → own Spawn | Spawn defender → own Spawn | Callouts inside bounds |
|---|---|---|---|---|---|---|
| Haven | 35 / 736 | 507 / 285 / 1500 | 135 / 319 / 1428 | 3680 / 764 / 1205 | 3680 / 767 / 1101 | 21/21 |
| Split | 21 / 448 | 288 / 829 / 1863 | 77 / 767 / 1857 | 2240 / 747 / 937 | 2240 / 306 / 792 | 24/24 |
| Bind | 11 / 215 | 132 / 709 / 1190 | 41 / 874 / 1636 | 1075 / 884 / 1471 | 1075 / 538 / 958 | 24/24 |
| Pearl | 12 / 263 | 196 / 1472 / 2329 | 57 / 1398 / 2122 | 1315 / 1292 / 2124 | 1315 / 767 / 1512 | 25/26 |
| Icebox | 10 / 175 | 90 / 1009 / 1742 | 51 / 1108 / 2078 | 875 / 579 / 808 | 875 / 641 / 1270 | 25/25 |
| Fracture | 11 / 204 | 153 / 770 / 1309 | 34 / 748 / 1274 | 1020 / 667 / 1213 | 1020 / 445 / 852 | 22/22 |
| Sunset | 8 / 168 | 115 / 1836 / 2685 | 29 / 1791 / 2343 | 840 / 1021 / 1726 | 840 / 2699 / 3198 | 15/17 |
| Breeze | 7 / 145 | 98 / 888 / 2178 | 24 / 457 / 1460 | 725 / 451 / 801 | 725 / 2846 / 3152 | 23/23 |
| Abyss | 6 / 149 | 127 / 799 / 1573 | 48 / 804 / 1611 | 745 / 502 / 913 | 745 / 358 / 892 | 23/23 |
| Corrode | 8 / 150 | 99 / 924 / 1923 | 36 / 1010 / 1792 | 750 / 388 / 767 | 750 / 316 / 598 | 21/21 |

Reading: seven of the ten maps look like Lotus/Ascent (plant medians 285–1009, spawn medians ≤884 except the displaced anchors below; nearest-callout super-region for plants is always a site super-region). Counterfactual plant medians (identity vs mirror-x / mirror-y / mirror-both / swap-xy): Haven 285 vs 270 / 2400 / 2417 / 12587; Split 829 vs 773 / 4235 / 4273 / 7299 — plant alone cannot rule out mirror-x on either (near-symmetric sites), defender spawn does (Haven 767 vs 2475; Split 306 vs 679). Fracture plants are H-symmetric (770 vs mirror-y 675), both spawns favour identity over every mirror. Corrode spawns sit on the x-centreline (identity 388/316 vs mirror-x 368/323), plant favours identity (924 vs 1051). Bind/Icebox/Abyss/Breeze counterfactuals are decisive by large margins (full numbers in `callout-map.json` → `validation_expansion`).

Displaced label anchors (transform fine, label point far): **Pearl** Site anchors are far from plant spots (plant median 1472, defuse 1398; plants' nearest callouts are site-adjacent A Main/Dugout, B Screen/Hall) and the attacker-spawn anchor is 50 units outside bounds, median 1292 from attacker round-start positions — identity still beats mirror-y on plants (1472 vs 1717) and defender spawn (767 vs 1075). **Sunset** is the coarsest set (17 callouts): B Site (50 units) and attacker-spawn (25 units) anchors fall outside bounds, defender-spawn anchor is a median 2699 from defender round-start positions (still their nearest callout), plant median 1836; mirror-x is ruled out by both spawns (≥9221), identity beats mirror-y on plants (1836 vs 2045) and defender spawn (2699 vs 2862), attacker spawn alone favours mirror-y (1021 vs 573) only because that anchor is displaced. **Breeze** defender-spawn anchor is a median 2846 from defender round-start positions (their nearest callout is often Mid Nest), while plant/defuse/attacker-spawn medians are 888/457/451. These three maps' sector labels below are therefore super-region only and approximate near boundaries; the other seven are at Lotus/Ascent strength.

## Lotus: sector → callout lookup

Orientation: rows are site bands — row 1 = **C**, row 2 = **B / spawns**, row 3 = **A**; columns run attacker-depth (A) → defender-depth (C). E.g. Sector B1 centre is 482 units from C Main; Sector C3 contains A Site/Hut/Top/Drop/Stairs.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | C Lobby (2032); C Mound (2615); C Door (3241) | C Lobby, C Mound | C Lobby / C Bend / C Lobby / C Mound | medium_super_region_only — C area (Lobby, Mound) |
| Sector B1 | C Main (482); C Site (1286); C Bend (1790) | C Main, C Site, C Bend, C Waterfall, C Door | C Bend / C Hall / C Mound / C Link | medium_super_region_only — C area (Main, Site, Bend, Waterfall, Door) |
| Sector C1 | C Hall (1526); C Gravel (1762); C Site (2655) | C Hall, C Gravel | C Hall / C Hall / C Link / C Gravel | medium_super_region_only — C area (Hall, Gravel) |
| Sector A2 | Attacker Side Spawn (727); B Pillars (1489); C Lobby (2209) | Attacker Side Spawn, B Pillars | C Lobby / C Mound / Attacker Side Spawn / A Root | low |
| Sector B2 | B Site (732); B Main (962); A Link (1604) | B Site, B Main, A Link | C Mound / C Link / A Root / B Upper | low |
| Sector C2 | Defender Side Spawn (1264); B Upper (1827); C Gravel (2294) | Defender Side Spawn, B Upper, C Link | C Link / C Gravel / B Upper / Defender Side Spawn | low |
| Sector A3 | A Lobby (1723); A Rubble (2348); A Root (2632) | A Lobby | Attacker Side Spawn / A Root / A Lobby / A Rubble | medium_super_region_only — A area (Lobby) |
| Sector B3 | A Main (526); A Door (664); A Tree (1132) | A Main, A Door, A Tree, A Rubble, A Root | A Root / B Upper / A Rubble / A Site | medium_super_region_only — A area (Main, Door, Tree, Rubble, Root) |
| Sector C3 | A Top (506); A Stairs (1176); A Drop (1580) | A Top, A Stairs, A Drop, A Hut, A Site | B Upper / Defender Side Spawn / A Site / A Drop | medium_super_region_only — A area (Top, Stairs, Drop, Hut, Site) |

Distances are game units from sector centre to the callout anchor point (`callout-map.json` also gives minimap percentage-points and per-corner distances).

## Ascent: sector → callout lookup

Orientation: columns are site bands — column A = **B**, column B = **Mid**, column C = **A**; rows run defender-depth (1) → attacker-depth (3). E.g. Sector B2 centre is 187 units from Mid Courtyard; Sector C3 (A-site column, attacker-depth row) contains **no** callout anchor at all — it is mostly out-of-play margin, and must not be given a callout label.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Site (1405); B Boat House (2037); B Main (3146) | B Site, B Boat House | B Boat House / Defender Side Spawn / B Boat House / B Main | medium_super_region_only — B area (Site, Boat House) |
| Sector B1 | Defender Side Spawn (1076); Mid Market (1542); Mid Pizza (1683) | Defender Side Spawn, Mid Market, Mid Pizza | Defender Side Spawn / Defender Side Spawn / B Main / A Tree | low |
| Sector C1 | A Rafters (933); A Window (1621); A Garden (2167) | A Rafters, A Window, A Garden | Defender Side Spawn / A Rafters / A Tree / A Site | medium_super_region_only — A area (Rafters, Window, Garden) |
| Sector A2 | B Main (1604); Mid Link (2158); B Site (3129) | B Main | B Boat House / B Main / B Lobby / B Lobby | medium_super_region_only — B area (Main) |
| Sector B2 | Mid Courtyard (187); Mid Catwalk (1018); Mid Bottom (1519) | Mid Courtyard, Mid Catwalk, Mid Bottom, Mid Link, Mid Cubby | B Main / A Tree / B Lobby / Mid Top | medium_super_region_only — Mid area (Courtyard, Catwalk, Bottom, Link, Cubby) |
| Sector C2 | A Main (306); A Lobby (1747); A Wine (1891) | A Main, A Lobby, A Wine, A Tree, A Site | A Tree / A Site / Mid Top / A Wine | medium_super_region_only — A area (Main, Lobby, Wine, Tree, Site) |
| Sector A3 | B Lobby (1886); Attacker Side Spawn (2844); Mid Link (4776) | B Lobby | B Lobby / B Lobby / B Lobby / Attacker Side Spawn | medium_super_region_only — B area (Lobby) |
| Sector B3 | Attacker Side Spawn (1292); Mid Top (2537); B Lobby (3155) | Attacker Side Spawn, Mid Top | B Lobby / Mid Top / Attacker Side Spawn / Attacker Side Spawn | low |
| Sector C3 | A Lobby (3158); Mid Top (3452); A Main (4696) | — none — | Mid Top / A Wine / Attacker Side Spawn / A Lobby | very_low |

Distances are game units from sector centre to the callout anchor point (`callout-map.json` also gives minimap percentage-points and per-corner distances).

## Haven: sector → callout lookup

Orientation: columns are site bands — column A = **C**, column C = **A**, column B mixes B/Mid/spawns; rows run defender-depth (1) → attacker-depth (3). Sector C3 contains no anchor.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | C Link (2695); C Site (3086); C Window (3563) | C Link | C Site / Defender Side Spawn / C Site / C Link | medium_super_region_only — C area (Link) |
| Sector B1 | Defender Side Spawn (1261); B Back (1388); A Link (2719) | Defender Side Spawn, B Back | Defender Side Spawn / Defender Side Spawn / C Link / A Link | low |
| Sector C1 | A Link (1896); A Tower (1940); Defender Side Spawn (2728) | A Link, A Tower | Defender Side Spawn / A Tower / A Link / A Tower | medium_super_region_only — A area (Link, Tower) |
| Sector A2 | C Site (1189); C Cubby (1416); C Garage (2022) | C Site, C Cubby, C Window, C Long | C Site / C Link / C Long / Mid Doors | medium_super_region_only — C area (Site, Cubby, Window, Long) |
| Sector B2 | Mid Courtyard (1238); B Site (1281); A Sewer (1578) | Mid Courtyard, B Site, A Sewer, C Garage, A Lobby, Mid Doors | C Link / A Link / Mid Doors / A Lobby | low |
| Sector C2 | A Long (1217); A Site (1464); A Sewer (2139) | A Long, A Site | A Link / A Tower / A Lobby / A Long | medium_super_region_only — A area (Long, Site) |
| Sector A3 | C Lobby (1881); C Long (2623); C Cubby (2726) | C Lobby | C Long / Mid Doors / C Long / Attacker Side Spawn | medium_super_region_only — C area (Lobby) |
| Sector B3 | Attacker Side Spawn (1215); A Garden (1482); Mid Window (1720) | Attacker Side Spawn, A Garden, Mid Window | Mid Doors / A Lobby / Attacker Side Spawn / Attacker Side Spawn | low |
| Sector C3 | A Garden (2627); A Long (3113); A Lobby (3232) | — none — | A Lobby / A Long / Attacker Side Spawn / A Garden | very_low |

## Split: sector → callout lookup

Orientation: columns are site bands — column A = **B**, column B = **Mid/spawns**, column C = **A**; rows run defender-depth (1) → attacker-depth (3). The cleanest banding of the twelve maps; only B1/B2 stay neutral.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Alley (366); B Back (1802); B Site (2066) | B Alley, B Back | B Back / Defender Side Spawn / B Back / B Stairs | medium_super_region_only — B area (Alley, Back) |
| Sector B1 | Defender Side Spawn (800); B Stairs (1995); A Tower (2655) | Defender Side Spawn, B Stairs | Defender Side Spawn / A Screens / B Stairs / A Tower | low |
| Sector C1 | A Screens (951); A Back (1066); A Site (1476) | A Screens, A Back, A Site, A Tower | A Screens / A Back / A Tower / A Site | medium_super_region_only — A area (Screens, Back, Site, Tower) |
| Sector A2 | B Garage (991); B Rafters (1744); B Tower (1818) | B Garage, B Rafters, B Tower, B Site | B Back / B Stairs / B Garage / B Link | medium_super_region_only — B area (Garage, Rafters, Tower, Site) |
| Sector B2 | Mid Top (406); Mid Vent (1075); Mid Mail (1296) | Mid Top, Mid Vent, Mid Mail, Mid Bottom, A Ramps | B Stairs / A Tower / B Link / A Sewer | low |
| Sector C2 | A Main (84); A Rafters (1934); A Ramps (2022) | A Main, A Rafters | A Tower / A Site / A Sewer / A Lobby | medium_super_region_only — A area (Main, Rafters) |
| Sector A3 | B Lobby (1122); B Link (2086); B Garage (3046) | B Lobby, B Link | B Garage / B Link / B Lobby / Attacker Side Spawn | medium_super_region_only — B area (Lobby, Link) |
| Sector B3 | Attacker Side Spawn (1078); Mid Bottom (2078); A Sewer (2854) | Attacker Side Spawn | B Link / A Sewer / Attacker Side Spawn / Attacker Side Spawn | medium_super_region_only — Attacker Side area (Spawn) |
| Sector C3 | A Lobby (1644); A Sewer (2095); A Main (3610) | A Lobby, A Sewer | A Sewer / A Lobby / Attacker Side Spawn / A Lobby | medium_super_region_only — A area (Lobby, Sewer) |

## Bind: sector → callout lookup

Orientation: rows are site bands — row 1 = **B**, row 3 = **A**, row 2 mixes spawns and the A/B exits; columns run attacker-depth (A) → defender-depth (C). Sectors A1/A3 contain no anchor (margin).

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Fountain (2987); B Link (4353); B Short (5076) | — none — | B Fountain / B Fountain / Attacker Side Spawn / B Link | very_low |
| Sector B1 | B Window (1056); B Garden (1168); B Long (1502) | B Window, B Garden, B Long, B Short, B Teleporter, B Fountain | B Fountain / B Elbow / B Link / B Site | medium_super_region_only — B area (Window, Garden, Long, Short, Teleporter, Fountain) |
| Sector C1 | B Hall (471); B Site (2338); B Elbow (3002) | B Hall, B Site, B Elbow | B Elbow / B Hall / B Site / Defender Side Spawn | medium_super_region_only — B area (Hall, Site, Elbow) |
| Sector A2 | Attacker Side Cave (1452); Attacker Side Spawn (2698); A Link (3619) | Attacker Side Cave, Attacker Side Spawn | Attacker Side Spawn / B Link / Attacker Side Spawn / A Lobby | medium_super_region_only — Attacker Side area (Cave, Spawn) |
| Sector B2 | A Cubby (946); B Exit (1404); A Short (1434) | A Cubby, B Exit, A Short, A Teleporter, A Link, A Lamps, B Link | B Link / B Site / A Lobby / A Site | low |
| Sector C2 | Defender Side Spawn (1271); A Lamps (2872); A Tower (3231) | Defender Side Spawn | B Site / Defender Side Spawn / A Site / Defender Side Spawn | medium_super_region_only — Defender Side area (Spawn) |
| Sector A3 | A Lobby (3412); Attacker Side Cave (3750); Attacker Side Spawn (4564) | — none — | Attacker Side Spawn / A Lobby / Attacker Side Spawn / A Exit | very_low |
| Sector B3 | A Bath (1185); A Lobby (2095); A Exit (2122) | A Bath, A Lobby, A Exit, A Site | A Lobby / A Site / A Exit / A Bath | medium_super_region_only — A area (Bath, Lobby, Exit, Site) |
| Sector C3 | A Tower (1387); A Site (2925); A Bath (4372) | A Tower | A Site / Defender Side Spawn / A Bath / A Tower | medium_super_region_only — A area (Tower) |

## Pearl: sector → callout lookup

Orientation: rows are site bands — row 1 = **B**, row 3 = **A**, row 2 = **Mid/defender side**; columns run attacker-depth (A) → defender-depth (C). Sector A3 contains no anchor; the attacker-spawn anchor itself falls just outside bounds. Labels coarser (see validation note).

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Ramp (349); B Main (2620); Mid Shops (2626) | B Ramp | B Ramp / B Main / Attacker Side Spawn / B Link | medium_super_region_only — B area (Ramp) |
| Sector B1 | B Site (1218); B Screen (1343); B Main (1379) | B Site, B Screen, B Main | B Main / B Hall / B Link / B Tower | medium_super_region_only — B area (Site, Screen, Main) |
| Sector C1 | B Tower (1369); B Tunnel (1864); B Hall (2038) | B Tower, B Tunnel, B Hall | B Hall / B Hall / B Tower / Defender Side Spawn | medium_super_region_only — B area (Tower, Tunnel, Hall) |
| Sector A2 | Mid Top (794); Mid Plaza (1404); Mid Shops (1800) | Mid Top, Mid Plaza, Mid Shops, B Club | Attacker Side Spawn / B Link / Attacker Side Spawn / A Restaurant | low |
| Sector B2 | Mid Doors (770); B Link (1194); Mid Connector (1712) | Mid Doors, B Link, Mid Connector | B Link / B Tower / A Restaurant / Defender Side Water | low |
| Sector C2 | Defender Side Records (1725); Defender Side Spawn (1807); Defender Side Water (2164) | Defender Side Records, Defender Side Spawn, Defender Side Water | B Tower / Defender Side Spawn / Defender Side Water / A Secret | medium_super_region_only — Defender Side area (Records, Spawn, Water) |
| Sector A3 | A Art (3272); A Restaurant (3389); Mid Top (3767) | — none — | Attacker Side Spawn / A Restaurant / A Art / A Site | very_low |
| Sector B3 | A Link (947); A Main (1169); A Art (1316) | A Link, A Main, A Art, A Site, A Restaurant | A Restaurant / Defender Side Water / A Site / A Dugout | medium_super_region_only — A area (Link, Main, Art, Site, Restaurant) |
| Sector C3 | A Secret (1316); A Flowers (1935); A Dugout (2158) | A Secret, A Flowers, A Dugout | Defender Side Water / A Secret / A Dugout / A Secret | medium_super_region_only — A area (Secret, Flowers, Dugout) |

## Icebox: sector → callout lookup

Orientation: columns are site bands — column A = **A**, column C = **B**, column B mixes Mid/spawns; rows run attacker-depth (1) → defender-depth (3). Sectors A1/C1 contain no anchor.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | A Belt (2419); Attacker Side Spawn (2803); A Pipes (3592) | — none — | Attacker Side Spawn / Attacker Side Spawn / A Belt / A Pipes | very_low |
| Sector B1 | Attacker Side Spawn (1868); B Garage (2177); B Green (3247) | Attacker Side Spawn, B Garage | Attacker Side Spawn / Attacker Side Spawn / A Pipes / B Green | low |
| Sector C1 | B Cubby (2164); B Green (2940); B Garage (2987) | — none — | Attacker Side Spawn / B Cubby / B Green / B Yellow | very_low |
| Sector A2 | A Nest (269); A Pipes (604); A Belt (2016) | A Nest, A Pipes, A Belt | A Belt / A Pipes / A Site / A Screen | medium_super_region_only — A area (Nest, Pipes, Belt) |
| Sector B2 | Mid Blue (226); B Tube (407); B Snow Pile (1712) | Mid Blue, B Tube, B Snow Pile, Mid Pallet, Mid Boiler | A Pipes / B Green / A Screen / B Hall | low |
| Sector C2 | B Yellow (1332); B Site (1660); B Orange (1961) | B Yellow, B Site, B Orange, B Cubby, B Hall, B Green | B Green / B Yellow / B Hall / B Snowman | medium_super_region_only — B area (Yellow, Site, Orange, Cubby, Hall, Green) |
| Sector A3 | A Rafters (885); A Site (1933); A Screen (2227) | A Rafters, A Site, A Screen | A Site / A Screen / A Rafters / Defender Side Spawn | medium_super_region_only — A area (Rafters, Site, Screen) |
| Sector B3 | B Hut (1385); B Kitchen (1771); Defender Side Spawn (2257) | B Hut, B Kitchen, Defender Side Spawn | A Screen / B Hall / Defender Side Spawn / B Hut | low |
| Sector C3 | B Back (1284); B Snowman (1574); B Fence (1751) | B Back, B Snowman, B Fence | B Hall / B Snowman / B Hut / B Snowman | medium_super_region_only — B area (Back, Snowman, Fence) |

## Fracture: sector → callout lookup

Orientation: rows are site bands — row 1 = **B**, row 3 = **A**, row 2 = **spawns**; Sector C1 contains no anchor.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Tree (829); B Main (1224); B Tunnel (2727) | B Tree, B Main | B Main / B Main / B Tree / B Canteen | medium_super_region_only — B area (Tree, Main) |
| Sector B1 | B Tower (977); B Site (1053); B Tunnel (1360) | B Tower, B Site, B Tunnel, B Generator, B Arcade, B Canteen | B Main / B Tower / B Canteen / B Link | medium_super_region_only — B area (Tower, Site, Tunnel, Generator, Arcade, Canteen) |
| Sector C1 | B Arcade (2043); B Bench (2118); B Tower (3005) | — none — | B Tower / B Arcade / B Link / Attacker Side Bridge | very_low |
| Sector A2 | Attacker Side Spawn (488); A Rope (2801); B Tree (3038) | Attacker Side Spawn | B Tree / B Canteen / Attacker Side Spawn / A Rope | medium_super_region_only — Attacker Side area (Spawn) |
| Sector B2 | Defender Side Spawn (810); B Link (1826); B Generator (2307) | Defender Side Spawn, B Link | B Canteen / B Link / A Rope / A Dish | low |
| Sector C2 | Attacker Side Bridge (1165); B Bench (1922); A Dish (2589) | Attacker Side Bridge, B Bench | B Link / Attacker Side Bridge / A Dish / A Gate | low |
| Sector A3 | A Hall (759); A Main (1259); A Door (1296) | A Hall, A Main, A Door | Attacker Side Spawn / A Rope / A Main / A Main | medium_super_region_only — A area (Hall, Main, Door) |
| Sector B3 | A Site (681); A Drop (858); A Link (1479) | A Site, A Drop, A Link, A Rope | A Rope / A Dish / A Main / A Drop | medium_super_region_only — A area (Site, Drop, Link, Rope) |
| Sector C3 | A Gate (1495); A Dish (1591); A Drop (2777) | A Gate, A Dish | A Dish / A Gate / A Drop / A Gate | medium_super_region_only — A area (Gate, Dish) |

## Sunset: sector → callout lookup

Orientation: row 3 is the A side but only B3/C3 are labelled (A3 empty), row 1 mixes B/Mid/defender spawn, A2/C2 are empty. Coarsest anchor set — treat labels as approximate (see validation note).

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Lobby (1340); B Main (2647); Mid Bottom (2790) | B Lobby, B Main | B Main / B Main / Attacker Side Spawn / Mid Bottom | medium_super_region_only — B area (Lobby, Main) |
| Sector B1 | B Market (607); B Site (2179); B Boba (2199) | B Market, B Boba, Mid Top, Mid Bottom | B Main / B Boba / Mid Bottom / Mid Top | low |
| Sector C1 | Defender Side Spawn (1930); B Boba (2380); Mid Top (3000) | Defender Side Spawn | B Boba / B Boba / Mid Top / Defender Side Spawn | medium_super_region_only — Defender Side area (Spawn) |
| Sector A2 | Mid Tiles (2146); Attacker Side Spawn (2159); B Lobby (2751) | — none — | Attacker Side Spawn / Mid Bottom / Attacker Side Spawn / A Lobby | very_low |
| Sector B2 | Mid Courtyard (1540); Mid Tiles (2047); A Main (2191) | Mid Courtyard, Mid Tiles, A Lobby | Mid Bottom / Mid Top / A Lobby / A Link | low |
| Sector C2 | Defender Side Spawn (2165); Mid Top (3170); A Link (3625) | — none — | Mid Top / Defender Side Spawn / A Link / A Alley | very_low |
| Sector A3 | A Lobby (2941); A Main (3973); A Elbow (4128) | — none — | Attacker Side Spawn / A Lobby / A Lobby / A Elbow | very_low |
| Sector B3 | A Elbow (169); A Site (1138); A Main (1937) | A Elbow, A Site, A Main, A Link | A Lobby / A Link / A Elbow / A Alley | medium_super_region_only — A area (Elbow, Site, Main, Link) |
| Sector C3 | A Alley (1067); A Link (2408); A Site (3476) | A Alley | A Link / A Alley / A Alley / A Alley | medium_super_region_only — A area (Alley) |

## Breeze: sector → callout lookup

Orientation: row 1 = **B** side, row 3 = **A** side, row 2 mixes Mid/spawns; no Mid sector is homogeneous enough to label (B2 also contains B Tunnel). Defender-spawn anchor is displaced (see validation note), which is part of why C2/C3 stay neutral.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Window (1704); B Main (3055); Mid Cannon (3175) | B Window | B Window / B Main / Attacker Side Spawn / Mid Cannon | medium_super_region_only — B area (Window) |
| Sector B1 | B Elbow (1090); B Main (1434); B Site (2288) | B Elbow, B Main, B Site, Mid Cannon | B Main / B Back / Mid Cannon / B Tunnel | low |
| Sector C1 | B Wall (1203); B Back (2422); Defender Side Arches (2670) | B Wall, B Back | B Back / B Back / B Tunnel / Defender Side Arches | medium_super_region_only — B area (Wall, Back) |
| Sector A2 | Mid Bottom (1042); Attacker Side Spawn (1460); Mid Cannon (3335) | Mid Bottom, Attacker Side Spawn | Attacker Side Spawn / Mid Cannon / A Lobby / Mid Hall | low |
| Sector B2 | Mid Pillar (725); Mid Top (1275); Mid Wood Doors (2051) | Mid Pillar, Mid Top, Mid Wood Doors, Mid Hall, B Tunnel | Mid Cannon / B Tunnel / Mid Hall / A Ramp | low |
| Sector C2 | Mid Nest (656); Defender Side Arches (1805); A Ramp (2970) | Mid Nest, Defender Side Arches, A Ramp | B Tunnel / Defender Side Arches / A Ramp / Defender Side Spawn | low |
| Sector A3 | A Shop (1768); A Lobby (2374); Mid Hall (4471) | A Shop, A Lobby | A Lobby / Mid Hall / A Lobby / A Site | medium_super_region_only — A area (Shop, Lobby) |
| Sector B3 | A Pyramids (569); A Site (1360); Mid Wood Doors (2418) | A Pyramids, A Site | Mid Hall / A Ramp / A Site / A Site | medium_super_region_only — A area (Pyramids, Site) |
| Sector C3 | Defender Side Spawn (1488); A Bridge (1682); A Ramp (2982) | Defender Side Spawn, A Bridge | A Ramp / Defender Side Spawn / A Site / Defender Side Spawn | low |

## Abyss: sector → callout lookup

Orientation: columns are site bands — column A = **B**, column B = **Mid/spawns**, column C = **A**; rows run defender-depth (1) → attacker-depth (3). Sector A1 contains no anchor.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Tower (2201); B Link (3086); B Site (3551) | — none — | B Tower / Defender Side Spawn / B Tower / B Link | very_low |
| Sector B1 | Defender Side Spawn (1110); Mid Top (2451); B Link (3086) | Defender Side Spawn | Defender Side Spawn / Defender Side Spawn / B Link / A Link | medium_super_region_only — Defender Side area (Spawn) |
| Sector C1 | A Secret (879); A Security (1946); A Link (2550) | A Secret, A Security | Defender Side Spawn / A Secret / A Link / A Security | medium_super_region_only — A area (Secret, Security) |
| Sector A2 | B Site (798); B Tower (2001); B Main (2074) | B Site, B Tower, B Main, B Danger, B Link | B Tower / B Link / B Danger / Mid Bend | medium_super_region_only — B area (Site, Tower, Main, Danger, Link) |
| Sector B2 | Mid Library (340); Mid Bottom (1147); Mid Catwalk (1188) | Mid Library, Mid Bottom, Mid Catwalk, A Vent, Mid Top, Mid Bend | B Link / A Link / Mid Bend / Mid Catwalk | low |
| Sector C2 | A Site (424); A Tower (1045); A Bridge (1705) | A Site, A Tower, A Bridge, A Link | A Link / A Security / Mid Catwalk / A Bridge | medium_super_region_only — A area (Site, Tower, Bridge, Link) |
| Sector A3 | B Lobby (478); B Nest (1831); B Main (2221) | B Lobby, B Nest | B Danger / Mid Bend / B Lobby / B Lobby | medium_super_region_only — B area (Lobby, Nest) |
| Sector B3 | Attacker Side Spawn (1570); Mid Bend (3127); Mid Bottom (3150) | Attacker Side Spawn | Mid Bend / Mid Catwalk / B Lobby / Attacker Side Spawn | medium_super_region_only — Attacker Side area (Spawn) |
| Sector C3 | A Lobby (808); A Main (2060); Attacker Side Spawn (3296) | A Lobby, A Main | Mid Catwalk / A Bridge / Attacker Side Spawn / A Lobby | medium_super_region_only — A area (Lobby, Main) |

## Corrode: sector → callout lookup

Orientation: columns are site bands — column A = **B**, column B = **Mid/spawns**, column C = **A**; rows run defender-depth (1) → attacker-depth (3). Sector A3 contains no anchor.

| Sector | Centre nearest callouts (distance) | Callout anchors inside sector | Corner nearest (minx,miny)/(maxx,miny)/(minx,maxy)/(maxx,maxy) | Label confidence |
|---|---|---|---|---|
| Sector A1 | B Arch (1000); B Tower (1969); B Elbow (2485) | B Arch, B Tower, B Elbow | B Arch / Defender Side Spawn / B Elbow / B Link | medium_super_region_only — B area (Arch, Tower, Elbow) |
| Sector B1 | Defender Side Spawn (916); Mid Window (1739); Mid Top (3012) | Defender Side Spawn, Mid Window | Defender Side Spawn / Defender Side Spawn / B Link / A Link | low |
| Sector C1 | A Crane (823); A Site (3057); A Elbow (3181) | A Crane | Defender Side Spawn / A Crane / A Link / A Elbow | medium_super_region_only — A area (Crane) |
| Sector A2 | B Site (1553); B Main (1658); B Tower (2669) | B Site, B Main | B Elbow / B Link / B Main / B Lobby | medium_super_region_only — B area (Site, Main) |
| Sector B2 | Mid Bottom (494); Mid Stairs (1182); Mid Top (1530) | Mid Bottom, Mid Stairs, Mid Top, A Link, B Link | B Link / A Link / B Lobby / A Lobby | low |
| Sector C2 | A Yard (600); A Site (1618); A Pocket (1660) | A Yard, A Site, A Pocket, A Elbow, A Main | A Link / A Elbow / A Lobby / A Main | medium_super_region_only — A area (Yard, Site, Pocket, Elbow, Main) |
| Sector A3 | B Lobby (2751); B Main (3712); Attacker Side Spawn (4228) | — none — | B Main / B Lobby / B Lobby / Attacker Side Spawn | very_low |
| Sector B3 | Attacker Side Spawn (1442); B Lobby (2214); Mid Bottom (4060) | Attacker Side Spawn, B Lobby | B Lobby / A Lobby / Attacker Side Spawn / Attacker Side Spawn | low |
| Sector C3 | A Lobby (1667); A Main (3576); Attacker Side Spawn (4275) | A Lobby | A Lobby / A Main / Attacker Side Spawn / A Lobby | medium_super_region_only — A area (Lobby) |
## Uncertainty and what not to do

- **Callout anchors are label points, not region polygons.** Nearest-anchor assignment can flip between adjacent labels (e.g. Lotus A Site vs A Hut anchors are ~182 units apart; Ascent A Site vs A Rafters). Super-region assignment is much more robust than region assignment.
- **Height (z) is ignored.** Elevated callouts (Ascent A Window/Rafters) share ground footprint with the site below; a 2-D nearest-callout cannot distinguish them.
- **Bounds include non-playable margin**, so corner sectors (esp. Ascent Sector C3, Lotus Sector A1/A3 centres >1700 units from any anchor) cover space no player occupies. Centre-nearest for those is a geometric fact, not a tactical label.
- Sector boundaries cut through real areas (e.g. Lotus Sector B2 contains B Main, B Site and A Link; Sector C2 mixes B Upper, C Link and Defender Spawn). Any per-sector single label will mislabel the events in the minority part — keep the neutral sector name alongside any callout gloss.
- Bounds were verified identical across the 8 scanned series (one distinct value per map); other maps/series were not checked.
- Expansion bounds were likewise one distinct value per map across the 56 scanned series, but that is a sample, not every local series; a future map rework could change bounds and/or callout anchors (Sunset/Pearl/Breeze anchor displacement shows label points are not always where play happens). Empty sectors (Haven C3, Bind A1/A3, Pearl A3, Icebox A1/C1, Fracture C1, Sunset A2/C2/A3, Abyss A1, Corrode A3) must stay neutral, as must every `low` sector. valorant-api.com is a community API mirroring game data — parameters could change with a map rework; re-fetch before relying on this table after a patch.

## Recommended integration (not implemented here)

1. Keep `Sector A1–C3` as the stable key; add the super-region gloss only for `medium_super_region_only` sectors (Lotus A1/B1/C1/A3/B3/C3; Ascent A1/C1/A2/B2/C2/A3; Haven A1/C1/A2/C2/A3; Split A1/C1/A2/C2/A3/B3/C3; Bind B1/C1/A2/C2/B3/C3; Pearl A1/B1/C1/C2/B3/C3; Icebox A2/C2/A3/C3; Fracture A1/B1/A2/A3/B3/C3; Sunset A1/C1/B3/C3; Breeze A1/C1/A3/B3; Abyss B1/C1/A2/C2/A3/B3/C3; Corrode A1/C1/A2/C2/C3). Pearl/Sunset/Breeze glosses should carry the coarser-anchor caveat.
2. For event-level callouts, recover game coordinates with the inverse formula above and take the nearest callout anchor, reporting its distance and falling back to the sector name when distance > ~1500 units or when the top two anchors are within ~200 units of each other.
3. If a minimap view is ever drawn, use the swapped-axis projection — plotting normalised (nx, ny) directly as image (x, y) would rotate/reflect the map.

Sources: https://valorant-api.com/v1/maps · https://github.com/cloud9esports/stl-hackathon-2026-grid-starter (bounds/aggregates only)
