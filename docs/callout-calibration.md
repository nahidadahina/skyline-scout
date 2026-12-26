# Callout calibration: neutral 3×3 sectors → real VALORANT callouts (Lotus, Ascent)

Generated 2026-12-26. Scope: verification + lookup tables only. The demo page, README and `analysis.py` were **not** changed; nothing was pushed.

## Verdict

- **GRID positions and valorant-api.com callout locations are in the same game-world coordinate system** (same origin, same axes, same scale). No flip, swap or offset correction is needed. Evidence: plant/defuse/spawn anchors below, plus every callout anchor (Lotus 28/28, Ascent 22/22) falling inside the GRID map bounds.
- The one real trap is the **minimap projection, which swaps axes**: game `y` drives the horizontal minimap coordinate and game `x` drives the vertical one. Skyline Scout's normalised `x` is game `x`, so sector columns A→C run **bottom→top** on the minimap and rows 1→3 run **left→right**. The 3×3 grid is transposed relative to the minimap image — but semantically it lands on clean bands (below).
- **A single callout label per sector is not justified.** Each sector is ~3.6–4.4k game units across and most contain 2–5 callout anchors. Super-region labels ("C area", "Mid area") are defensible for the homogeneous sectors; mixed/empty sectors must stay neutral or be labelled per-event by nearest-callout on the recovered game coordinates (formula below), not per-sector.
- One prior assumption was **falsified**: defender `toxic-screen` casts on Lotus are not near defender spawn (median 4577 units away); all 71 sampled casts cluster at **B Main** (nearest callout in 71/71, median 1066). Attacker casts cluster at **A Lobby** (71/71, median 678). That tight, single-callout clustering is itself supporting evidence for the coordinate alignment.

## Sources and licence

- Callout names/anchors and minimap parameters: **valorant-api.com** public API, `GET https://valorant-api.com/v1/maps` (fetched 2026-12-26, HTTP 200, 27 maps). Fields used per map: `uuid`, `mapUrl`, `xMultiplier`, `yMultiplier`, `xScalarToAdd`, `yScalarToAdd`, `callouts[]` (`regionName`, `superRegionName`, `location{x,y,z}`).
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

Direct normalised→minimap shortcuts (derived by substitution, verified against the two-step form):

- Lotus: `u = 0.058789 + 0.008676*ny`, `v = 0.896152 - 0.007704*nx`
- Ascent: `u = 0.036895 + 0.009310*ny`, `v = 0.912742 - 0.008680*nx`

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

## Uncertainty and what not to do

- **Callout anchors are label points, not region polygons.** Nearest-anchor assignment can flip between adjacent labels (e.g. Lotus A Site vs A Hut anchors are ~182 units apart; Ascent A Site vs A Rafters). Super-region assignment is much more robust than region assignment.
- **Height (z) is ignored.** Elevated callouts (Ascent A Window/Rafters) share ground footprint with the site below; a 2-D nearest-callout cannot distinguish them.
- **Bounds include non-playable margin**, so corner sectors (esp. Ascent Sector C3, Lotus Sector A1/A3 centres >1700 units from any anchor) cover space no player occupies. Centre-nearest for those is a geometric fact, not a tactical label.
- Sector boundaries cut through real areas (e.g. Lotus Sector B2 contains B Main, B Site and A Link; Sector C2 mixes B Upper, C Link and Defender Spawn). Any per-sector single label will mislabel the events in the minority part — keep the neutral sector name alongside any callout gloss.
- Bounds were verified identical across the 8 scanned series (one distinct value per map); other maps/series were not checked. valorant-api.com is a community API mirroring game data — parameters could change with a map rework; re-fetch before relying on this table after a patch.

## Recommended integration (not implemented here)

1. Keep `Sector A1–C3` as the stable key; add the super-region gloss only for `medium_super_region_only` sectors (Lotus A1/B1/C1/A3/B3/C3; Ascent A1/C1/A2/B2/C2/A3).
2. For event-level callouts, recover game coordinates with the inverse formula above and take the nearest callout anchor, reporting its distance and falling back to the sector name when distance > ~1500 units or when the top two anchors are within ~200 units of each other.
3. If a minimap view is ever drawn, use the swapped-axis projection — plotting normalised (nx, ny) directly as image (x, y) would rotate/reflect the map.

Sources: https://valorant-api.com/v1/maps · https://github.com/cloud9esports/stl-hackathon-2026-grid-starter (bounds/aggregates only)
