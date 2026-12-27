# Devpost submission draft — Skyline Scout

> Submitted 2026-12-26 under the entrant's own accounts; editable
> until the deadline. Unified edit done 2026-12-26 22:02 (Junie =
> Yes briefly, live demo, video v3 https://youtu.be/DezLWGm1AKw).
> QUEUED UNIFIED EDIT (paste once, when convenient; scoring assumes
> this is already applied): full corpus 817/817 valid series /
> 1,342,453 utility casts / 160 teams / 13 maps; holdout on 126
> slices, 1,260 tendencies (457 held / 282 collapsed / 521 untested,
> 61.8% of tested held vs 61.1% league baseline); action grades
> act 190 / watch 267 / do-not-act 282 / no-evidence 521; callout
> calibration on 12 maps (super-region, anchor-verified); Junie six
> CLI tasks + two JetBrains Air cloud tasks (PR #1 and PR #2 merged, Air = Yes);
> narrative rebuilt around baseline deviations / do-not-act; aggregate-derived replay-scrubbing
> prototype on the live demo (labelled not a real round); act deep cases (docs/act-cases.md: 173/190 act habits are
> league-generic, 3 different-zone cases 93.1% vs 0.0%); callout-level
> binning rerun (docs/callout-binning.md: 7 different-callout act
> signals, stability trade-off stated); adopted GPT-proposed multi-feature
> model (docs/feature-model.md: hierarchical team-conditional vs
> league-conditional +2.251% relative log-loss, 95% CI [1.984%, 2.535%],
> 136,546 holdout casts, caveats stated); coach decision simulation (docs/coach-decision-sim.md: naive prep wastes 158 slots at 66.2% precision, evidence bar 31 at 88.1%, retrospective audit not coach feedback); JetBrains evidence chain front-loaded in AI_SHOWCASE/JETBRAINS_AI; fixed-budget prep backtest (docs/prep-budget.md: same 3 slots/matchup, evidence-aware validated yield 66.9% vs naive 40.0%, +27.0pp bootstrap CI [22.0,32.0]pp) + opponent watchcards (docs/watchcards.md: 84/126 three-read, 5 honest blank, 311 cards; interactive Opponent Prep Desk in the live demo: any of 126 matchups, copy/print/deep-link prep sheet, 5 honest blanks, docs/prep-desk.md; Counterplay Board: Observe/Verify/Discuss/Abandon-the-read prompts with manual coach decisions Monitor/Prepare contingency/Pass, team-brief export excluding Passed, docs/counterplay-board.md); replacement audit (docs/replacement-audit.md: 195 swaps, 107 wins vs 5 losses, specificity-first tested and rejected); blind placebo falsification (docs/blind-placebo.md: 10,000 within-matchup verdict shuffles, gain +102 held vs placebo mean +0.07, p=0.0001; stricter opponent-swap inconclusive by construction, disclosed); 301 tests; tech levers round 35 (60fps frame replay interpolated aggregate, SSE stream cursor resume, aim distance sweep plateau, docs/aim-sweep.md); paste package docs/devpost-paste-v2.txt; blind prep challenge (docs/blind-challenge.md: 12 same-ability held-vs-collapsed pairs matched on train evidence, 3-round judge interaction, curated contrasts disclosed, not prevalence); map-pool prep planner (docs/prep-planner.md: GPT-proposed 15-60min allocation across candidate maps from 311 train watchcards, 19 opponents covered on 2+ maps, all trading off at 15min, gate revised 20->15 disclosed, non-optimal heuristic, not a veto claim); opening handoff cards (docs/handoff-cards.md: GPT-proposed two-step sequence test, 7 cards frozen/252 groups, holdout +5.8/100 matched cue rounds but only 30 rounds, CI [-7.8,20.6], placebo p=0.27, NO-SHIP under predeclared gates, not retuned); opponent utility clock (docs/utility-clock.md: GPT-proposed 6s timing windows, 83 clocks/1,025 holdout obs, 75.8% vs 75.2% +0.61pp CI [-0.92,2.36], NO-SHIP, suppressed); opening sector recency (docs/opening-sector-recency.md: GPT-proposed recency votes 4,3,2,1 vs equal frequency over last four opening origins, 4,969 holdout targets/227 series, 50.13% vs 49.99% +0.14pp CI [-0.75,1.03], NO-SHIP under predeclared >=3pp gate, not retuned); early utility load (docs/early-utility-load.md: GPT-proposed cross-map opening-spend habit, 3,444 holdout attack rounds, delta balanced accuracy -0.71pp CI [-1.72,0.23], placebo p=0.43, NO-SHIP, not retuned); video v8 rendered (payoff-first cut, script in VIDEO_SCRIPT.md). Upload v8 (preferred over v7/v6; do not upload v4/v5) and swap the Devpost demo-video URL. The bullets below are the paste-ready
> text.
> Category: **Category 1 (VAL/GC): VALORANT Tactical Scouting, Utility
> Placement & Operator Profiler**
> Deadline: Jan 12, 2027, 11:00 am Pacific (Jan 13, 03:00 Beijing)

## Project name
Skyline Scout

## Tagline
Three prep slots per opponent, per map — ranked by what holds.

## Inspiration
A frequent utility pattern is not necessarily an opponent weakness —
it may simply be how the league plays the map. Before every match,
coaches scrub hours of VODs to learn where Sentinel utility is cast from and
when the Operator peeks; Skyline Scout tests which of those habits are
actually opponent-specific, which are league defaults, and which have
already collapsed — so the match-prep call rests on evidence, not
impressions.

## What it does
- **The payoff:** with the same 3 prep slots per matchup, evidence-aware
  ranking validated **66.9%** of reads versus **40.0%** for naive frequency
  (+27.0pp, 95% CI [22.0, 32.0]pp), and its 195 slot swaps produced
  **107 wins against 5 losses** on unseen series (blind placebo p=0.0001).
  Built with PyCharm, six scoped Junie CLI tasks and two JetBrains Air
  cloud tasks merged as PR #1 and PR #2; zero dependencies, 301 unit tests.
- **Do-not-act audit (the headline):** the expensive scouting mistake
  is prepping for a habit that already moved. We froze 1,260 tendencies
  across 126 team×map slices and measured them unchanged on unseen
  series: **282 collapsed** and are graded **do not act** — 158 of them
  had looked strong in training (≥70% share), exactly what a naive
  frequency report would build a game plan around; 521 are
  **no evidence**, not quiet failures. Survivors are measured against
  a league baseline (61.8% held vs 61.1% baseline — most habits are
  league meta, supporting evidence rather than the pitch): of 190
  act-grade tendencies, 173 are same-zone **default confirmations**,
  14 have no baseline, and only 3 point elsewhere (team zone 93.1% vs
  league zone 0.0% of holdout casts — striking but small-sample,
  101 casts, presented as such).
- **Callout-level binning rerun:** same frame with casts binned by
  nearest callout anchor (300 anchors, 13 maps incl. Summit) instead
  of the 3x3 sector grid. Finer bins surface more team-specific act
  signals (7 different-callout vs 3 different-sector, 268 vs 101
  holdout casts, 87.7% vs 1.5% league share) and widen the
  team-vs-league cast-weighted gap (+3.2pp vs +1.2pp), at lower
  stability (41.0% held vs 38.9% league; act 117 vs 190) — reported
  side by side in docs/callout-binning.md, neither cherry-picked.
- **Multi-feature model (adopted experiment, disclosed as such):** the
  design came from an external GPT reviewer; we implemented, ran and
  documented it. A hierarchical team-conditional model (map/side,
  ability, phase, half, score state, pistol cycle; team counts shrunk
  toward the league prior) beats the league-conditional baseline by
  **2.251% lower relative log-loss (95% CI [1.984%, 2.535%])** on
  **136,546 holdout casts** (126 slices, 227 holdout series; top-1
  38.780% vs 37.502%; docs/feature-model.md). Caveats ride along:
  "league" = other teams in the same training series
  (opponent-conditioned), frozen-fit CI, prior exploration limits
  confirmatory claims. Read: the team-specific edge is real but
  modest — it does not rescue the 282 collapsed tendencies. Follow-up ablation (docs/feature-model-v2.md): economy / player / previous-round features each worsened holdout log-loss (−0.15% to −0.27%, Holm-corrected); negative result reported, model unchanged.
- Utility placement heatmap over abstract map callouts, Operator setups
  plotted on top.
- Tendency cards that always show their evidence: hits/sample, share,
  95% Wilson confidence interval, average set time, round win rate.
  Example from the bundled sample: "Trapwire → B Link, 121/168 rounds
  (72%, 95% CI 65–78%), set at ~t+12s."
- **Fixed-budget prep backtest + watchcards:** same 3 prep slots per
  opponent×map (126 matchups), evidence-aware ranking validates
  **66.9%** of reads vs naive frequency **40.0%** (+27.0pp, bootstrap
  CI [22.0, 32.0]pp; K=5 55.6% vs 38.6%) — filtering hard leaves more
  to prep, not less. Watchcards: 84/126 matchups get three
  evidence-qualified reads, 5 an honest blank (insufficient evidence),
  311 cards (docs/prep-budget.md, docs/watchcards.md). Replacement audit: 195 swapped slots, 107 wins vs 5 losses on unseen series, 78/126 matchups improve; specificity-first (opponent-fingerprint) ranking tested and rejected — different-zone qualified reads held 50% vs 90.8% league-default (docs/replacement-audit.md). Blind placebo: 10,000 verdict shuffles, +102 held vs placebo mean +0.07 (p=0.0001); opponent-swap inconclusive by construction, disclosed (docs/blind-placebo.md).
- **Opening Handoff Cards (GPT-proposed, NO-SHIP):** what two-step
  sequence to rehearse — after opening cast X, does a teammate cast Y
  from sector Z within 5s more often than after other openings by the
  same player/game/clock band? Predeclared gates, forecast +2..+7/100:
  7 cards froze over 252 groups, holdout estimate +5.8 extra hits per
  100 matched cue rounds but on only 30 rounds / 8 series (95% CI
  [-7.8, 20.6], placebo p=0.27), failing five of six ship gates.
  Reported as tested-and-rejected, not retuned (docs/handoff-cards.md).
- **Opponent Utility Clock (GPT-proposed, NO-SHIP):** team-specific
  6-second opening-cast timing windows vs league-standard windows:
  83 clocks evaluated, 1,025 holdout observations, coverage 75.8%
  vs 75.2% (+0.61pp, CI [-0.92, 2.36]pp) — 61/83 windows coincide
  with league because opening casts cluster in the first six
  seconds. Failed predeclared gates, suppressed, not retuned
(docs/utility-clock.md).
- **Opening Sector Recency (GPT-proposed, NO-SHIP):** does the order
  of the opponent's last four opening utility origins (recency votes
  4,3,2,1) predict the next opening sector better than equal-weighted
  frequency? 4,969 holdout targets across 227 series: 50.13% vs
  49.99% top-1 accuracy, lift +0.14pp (95% CI [-0.75, 1.03]pp) —
  inside GPT's forecast (-1.0..+2.5pp, 12% pass chance), far below
  the predeclared >=3pp usefulness gate. Tested-and-rejected, not
  retuned (docs/opening-sector-recency.md).
- **Opponent Map-Pool Prep Planner (GPT-proposed, round 25):** when match prep time is tight, turns the ranked scouting evidence into a transparent 15-60 minute map-by-map checklist — what to prepare, what to verify, and what gets cut — using a non-optimal time-budgeting heuristic, never a veto or map-strength claim, where holdout never selects tasks and every displaced watchcard stays visible (19 opponents covered on 2+ maps, all trading off at 15 minutes; docs/prep-planner.md).
- Operator profiler: timing buckets, favourite angles, primary holder,
  aggression style (aggressive forward angles vs patient pixel angles).
  Optional `player`/`player_id` CSV data enables per-player profiles,
  with role-level fallback and no invented identities.
- Anti-strat generator that only speaks when a tendency clears an
  evidence bar (≥45% share, ≥12 events), and quotes its own numbers;
  shares are event-based with distinct-round counts and a methodology
  note in the UI.
- Self-scout mode: flags our own predictable habits before an opponent
  exploits them.
- Filters by opponent/map/side/player; strict CSV import for real
  telemetry (validation errors name line and field); JSON report,
  heatmap PNG with provenance footer, and printable coach-brief
  exports. 301 unit tests.
- **Real GRID validation:** our adapter maps the official GRID
  starter data onto the schema, validated on Sentinels / Lotus
  (14 series, 292 rounds, 5,182 events, incl. two series vs
  Cloud9). Defensive `poison-cloud` is cast from one sector in
  119/136 events (88%, 95% CI 81-92%, avg t+1.3s); `razorvine`
  173/270 (64%, CI 58-70%). Positions are cast positions (GRID
  provides no landing locations), Operator rows are damage/kill
  engagements, and only aggregates are committed per the data
  licence. A second slice runs the unchanged pipeline on Cloud9 /
  Lotus (13 series, 289 rounds, 4,985 events), and a third slice
  G2 Esports / Lotus (12 series, 265 rounds, 4,846 events;
  defensive toxic-screen 146/146 and attack toxic-screen 119/119,
  both 100%), and a fourth slice on a second map, G2 Esports /
  Ascent (12 series, 247 rounds, 4,899 events; attack shear cast
  from one sector in 146/153 events, 95%, 95% CI 91-98%).
  **Full corpus:** every valid series in the starter data parsed in a
  single pass — **817/817 series, 1,342,453 utility casts, 17,044
  Operator engagements, 160 teams, 13 maps** (tools/corpus.py,
  docs/CORPUS.md), verified to reproduce all 26 slice aggregates
  exactly. Operator engagements pooled across the three Lotus slices: 73,
  G2/JAWGEMO-dominated, thin samples flagged
  (docs/operator-profile.md); the Ascent slice alone adds 87 more
  (early-peek share only 9%). The unchanged pipeline now covers
  **26 team×map slices (209 unique series, 111,406 slice-event records summed across slices,
  6,399 rounds, 8 maps, VCT Americas + Game Changers)**.
  GRID coordinates are game world coordinates: the transform to
  valorant-api.com minimap callouts is anchor-verified on
  Lotus/Ascent (plant/defuse/spawn; mirrored transforms fail), and
  sectors carry super-region labels only where homogeneous on
  **12 calibrated maps** (Lotus rows = C/B/A site bands; Ascent
  columns = B/Mid/A; docs/callout-calibration.md).
- **Holdout validation:** tendencies frozen on the first 10 series
  and measured unchanged on the rest (docs/VALIDATION.md).
  Sentinels poison-cloud held (84% train → 95% holdout, 37/39);
  Cloud9 boom-bot collapsed (76% → 25%) and stays in the table;
  G2 toxic-screen held at 100% on both sides while dimensional-drift
  collapsed 57% → 0/3, also kept. On Ascent (second map) attack
  shear held 96% → 92% (22/24) while dimensional-drift again
  collapsed 71% → 0/3 and defensive zero-point/frag-ment had no
  holdout casts after a composition change — all kept in the table.
  Across all 26 slices, 260 frozen tendencies: **96 held /
  63 collapsed / 101 untested** (96 of 159 tested tendencies held (60.4%) at ≥50% on unseen series;
  docs/VALIDATION-EXPANDED.md). Attack toxic-screen is
  near-deterministic for NRG/Evil Geniuses/MIBR (98–100% → 100%)
  yet collapsed 90% → 11% for VISA KRÜ Blaze on Bind — the tool
  reports both, which is the point. At corpus scale (126 slices with
  >=8 series, 1,260 frozen tendencies): **457 held / 282 collapsed /
  521 untested; 61.8% of tested tendencies held**, collecting 65.6%
  of holdout casts — against a league baseline (other teams' modal
  sector) of 61.1% / 64.4%, reported honestly: at sector granularity
  most habits are league-wide meta, so every tendency carries an
  action grade (**act 190 / watch 267 / do-not-act 282 /
  no-evidence 521**) instead of a bare claim. Inside the 190
  act-grade tendencies, the league baseline picks the same zone for
  173 and a different zone for only 3 (14 have no league baseline);
  cast-weighted holdout share is 83.8% vs 82.4% overall and
  93.1% vs 0.0% on the different-zone subset — most act habits are
  generic meta, the team-specific few are extreme, and every one is
  listed with coach actions and counterexamples in
  docs/act-cases.md.

- **Conditional deviation, honestly:** four predeclared condition
families (round phase, score state, half, pistol cycle) were tested
in the same frozen/holdout frame ([docs/conditional-deviation.md](docs/conditional-deviation.md)).
Half (+2.97pp, 95% CI +1.35 to +5.02) and score state (+2.01pp,
CI +0.44 to +3.52) widen the team-vs-league gap; round phase and
pistol cycle do not (CIs include 0). The mechanism matters: the gain
comes mostly from the league baseline getting weaker in smaller
condition buckets, not from teams becoming more predictable — so we
report it as a baseline caveat, not a selling point.

## How we built it
Python standard library only — zero dependencies, runs offline with
`python3 app.py`. `analysis.py` holds pure, unit-tested analytics
(zone assignment, Wilson intervals, heatmap binning, rule-based
anti-strat); `app.py` serves a vanilla JS/canvas dashboard. Developed
with **PyCharm Community Edition 2025.2.3**: all Python sources were
formatted with PyCharm's formatter using the committed code-style
scheme, and the typed, dependency-free codebase is built for PyCharm
inspections and its test runner. AI coding agents assisted
with implementation, independent product/code review, and copy editing,
tests, and docs under human direction — see `AI_SHOWCASE.md`.
Junie CLI ran six real tasks; two JetBrains Air cloud tasks (entrant
logged in personally, only this repo authorized) merged as PR #1
(Operator profiling review, 76 -> 81 tests) and PR #2 (empirical-Bayes
shrinkage ranking production feature, 230 -> 239 tests).

## Challenges
- Honest uncertainty: a 3/4 habit must not look like a 121/168 habit.
  Wilson intervals plus a minimum-evidence bar solved the presentation
  and the recommendation logic.
- Data rights: GRID starter data is hackathon-use only with no
  redistribution, so the adapter reads a local clone outside the
  repo, derived extracts stay git-ignored, and only aggregate
  statistics/charts ship. A labelled synthetic dataset keeps the
  demo runnable offline with no download.

## Accomplishments
A complete coach workflow — filter, see the heat, read the evidence,
get the counter-call, export the report — in a single offline app with
no install step beyond Python.

## What we learned
Coaches don't need more charts; they need fewer, defensible claims.
Every number in Skyline Scout carries its sample size.

## What's next
Finer tactical resolution inside the sector (landing/setup
positions GRID does not provide, verified against VOD), real
round replay from event streams (today's scrubbing prototype is
aggregate-derived and labelled as such), coach feedback on the
act-grade briefs, and deeper conditional-deviation analysis
(score state, round phase) on top of the baseline audit.

## Built with
Python, vanilla JavaScript, HTML/CSS canvas, PyCharm, Junie CLI + JetBrains Air (JetBrains AI Ultimate).

## Try it
- Code repository: https://github.com/nahidadahina/skyline-scout
- Live demo (static, real aggregates): https://nahidadahina.github.io/skyline-scout/
- Working demo: run `python3 app.py`, open http://127.0.0.1:8765
- Demo video: v9 uploaded by the entrant and linked on the Devpost entry (141s, payoff-first, AI disclosure ticked)

## Methodology write-up
Events are normalised to a 0–100 plane and assigned to named tactical
zones. For each ability we compute the modal zone, its share of that
ability's rounds, and a Wilson score interval. Operator rounds are
bucketed by setup time and zone to classify aggression. Anti-strat
calls are generated only from tendencies passing an evidence threshold,
and each call cites its supporting statistics.
