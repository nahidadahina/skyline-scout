# Skyline Scout — Three Prep Slots Per Opponent, Per Map, Ranked by What Holds

Built for **Cloud9 x JetBrains: Sky's The Limit Hackathon 2026**, Category 1 (VAL/GC).

> **The payoff, in a fixed-budget retrospective simulation:** with the
> same 3 prep slots per opponent x map matchup (126 matchups, 378 slots
> per policy), evidence-aware ranking validated **66.9%** of reads on
> unseen series versus **40.0%** for naive frequency ranking
> (**+27.0pp, 95% CI [22.0, 32.0]pp**). "Validated" means the frozen
> tendency held on holdout series; untested reads stay in the
> denominator. This measures selection under a prep budget - not
> prediction accuracy, match win rate, time saved, or coach adoption
> ([docs/prep-budget.md](docs/prep-budget.md)).
>
> Two nearby numbers answer different questions. Across all tested
> tendencies, hold rates were close to the league baseline
> (**61.8% vs 61.1%**): the stronger result above is narrower -
> choosing which reads fill a fixed budget. And team-specific
> (different-zone) tendencies were far less stable in the audit
> (**31.6% held vs 79.7%** for league-default), so "different from
> the league" is treated as a fragility warning to verify, never by
> itself a reason to spend a prep slot
> ([docs/distinctiveness-audit.md](docs/distinctiveness-audit.md)).
>
> Audit one decision end to end:
> [prep-sheet case](docs/prep-sheet-case.md) - first slice meeting a
> predeclared selection rule; one slot changed, both picks held
> (OUT 59%, IN 53%, −6pp, no demonstrated uplift in this case). The
> flagship proof is the aggregate above plus the full-sample paired
> ledger: evidence ranking won 78 slices, tied 44, lost 4, median
> +1 held slot per slice ([docs/paired-ledger.md](docs/paired-ledger.md)).

**Judging in 90 seconds?** [Follow the Judge Run](docs/judge-run-r46.md) — why swap, when not, where the evidence is, with three executable action cards. **30-second judge path:** [two-tier prep board](docs/two-tier-prep-board.md) · [prep-sheet case](docs/prep-sheet-case.md) ·
[live demo](https://nahidadahina.github.io/skyline-scout/) (Prep Desk →
Blind Prep Challenge → frame replay) ·
[evidence index](docs/evidence-index.md) ·
[JetBrains evidence card](docs/jetbrains-evidence-card.md) ·
[gallery pack](docs/gallery/README.md) — or `python3 app.py`, open
<http://127.0.0.1:8765>. Zero dependencies; 342 unit tests (engineering
verification, not attributed to any single AI tool).

Skyline Scout is a VALORANT scouting tool built around the expensive
mistake: **prepping for a habit that already moved.** Across the full
GRID starter corpus (817/817 series, 1,342,453 utility casts), we froze
1,260 tendencies and tested them on unseen series: 457 held,
**282 collapsed (do not act)** — and 158 of the collapsed had looked
strong in training (≥70% share, median 75%), exactly what a naive
frequency report would build a game plan around. Skyline Scout grades
those do-not-act and keeps them out of the brief. What survives is
measured against a league baseline: most habits are league meta
(**61.8% held versus a 61.1% league baseline**, supporting evidence,
not the headline), same-zone act habits are labelled **default
confirmations**, and the few extreme different-zone signals are
presented with their small samples attached. And the team-specific edge
that remains is real but modest: in an adopted external multi-feature
experiment (proposed by a GPT reviewer, implemented and evaluated here —
see [AI_SHOWCASE.md](AI_SHOWCASE.md)), a hierarchical team-conditional
model beats the league-conditional baseline by **2.251% lower relative
log-loss (95% CI [1.984%, 2.535%])** on 136,546 holdout casts across
126 slices / 227 holdout series (top-1 38.780% vs 37.502%;
[docs/feature-model.md](docs/feature-model.md), caveats included). Follow-up ablation ([docs/feature-model-v2.md](docs/feature-model-v2.md)): adding economy, player identity, or previous-round outcome each made holdout log-loss worse (−0.15% to −0.27% vs the strongest model, Holm-corrected) — reported as a negative result; the shipped model stays unchanged.
Zero dependencies, Python standard
library. Example habit, for scale: Sentinels cast defensive
poison-cloud from one sector in 119/136 events (88%) on Lotus, and it
survived unseen series (84% → 95%; [docs/VALIDATION.md](docs/VALIDATION.md)).

![Sentinels on Lotus cast-sector heatmap](docs/grid-heatmap.svg)

**Coach decision simulation:** train-only prep policies scored on the
holdout verdicts — a naive frequency report wastes 158 prep slots on
collapsed habits (66.2% precision); an evidence bar cuts that to 31
(88.1%). Retrospective audit, not coach feedback:
[docs/coach-decision-sim.md](docs/coach-decision-sim.md).
**Per-map prep briefs:** generated checklists for the 10 maps with eligible
slices — prep-first act tendencies and collapsed-habit warnings per map,
plus survival by train sample size (thin-sample <12 held only 36.0% vs
84.1% at 30-79; stability proxy, not proof of opponent adaptation):
[docs/prep-briefs.md](docs/prep-briefs.md) (`tools/prep_briefs.py`).
**Fixed-budget prep backtest + watchcards:** same 3 prep slots per
opponent x map (126 matchups), evidence-aware ranking validates
**66.9%** of reads vs naive frequency **40.0%** (+27.0pp, bootstrap
95% CI [22.0pp, 32.0pp]; K=5: 55.6% vs 38.6%) — the evidence bar does
not win by recommending less: [docs/prep-budget.md](docs/prep-budget.md).
Opponent watchcards turn that into a worksheet: 84/126 matchups get
three evidence-qualified reads, 5 get an honest blank (insufficient
evidence, no recommendation invented), 311 cards:
[docs/watchcards.md](docs/watchcards.md). Before a match, a coach opens one opponent-by-map worksheet — at most three evidence-ranked reads, each naming the ability and cast sector with its train n/N, Wilson CI low and league-default flag, plus an early-round/VOD check to run before prepping any counter; where evidence is thin, the sheet stays honestly blank.
**Interactive Opponent Prep Desk (live demo, first section):** select any of 126 opponent × map matchups to view up to 3 evidence-qualified watchcards (311 total, 5 honest blanks), copy/print the prep sheet, or deep-link directly to a matchup — the headline workflow, usable in the browser, not just documented: [docs/prep-desk.md](docs/prep-desk.md).

**Counterplay Board:** each watchcard becomes Observe / Verify / Discuss / Abandon-the-read prompts with manual, deep-linkable coach decisions (Monitor / Prepare contingency / Pass, default Undecided) exporting to a team brief with Passed cards excluded — evidence-backed observations, coach-selected responses, no auto-strategy: [docs/counterplay-board.md](docs/counterplay-board.md).
**Opponent Map-Pool Prep Planner:** built on the 311 train-side watchcards, allocates 15-60 analyst minutes across an opponent's candidate maps — league-divergent and high-confidence (CI low >= 70%) prep before verify tasks, spread across maps, displaced tasks listed and unfillable minutes left unused, using a transparent, non-optimal time-budgeting heuristic — never a veto or map-strength claim — where holdout never selects tasks: [docs/prep-planner.md](docs/prep-planner.md).
**Callout naming + round evidence (round 29):** all 311 watchcards lead with their modal nearest-anchor callout (public callout names, sector in parentheses) on an original neutral schematic (not a map image, not to scale), each with representative and counterexample series/round/timestamp references — evidence references, not VOD links (255/311 have a train counterexample; 56 explicitly null): [docs/callout-evidence.md](docs/callout-evidence.md).
**Aim target-sector + self-scout + JetBrains depth (round 30):** projecting cast position along the horizontal aim vector by a predeclared 2,000 game units predicts the aim target sector on 137,155 holdout casts with 16.45% lower log-loss and +8.50pp top-1 versus the cast-sector baseline (bootstrap CI [15.89%, 17.02%]) — an aim projection, not a landing spot: [docs/aim-spike.md](docs/aim-spike.md). Cloud9/GC self-scout flags 23 held tendencies across 5 squads, 20 of them league-default generic predictability and only 3 team-specific, descriptive not proof of exploitable weakness: [docs/self-scout.md](docs/self-scout.md). JetBrains workflow evidence is the per-tool card in [docs/jetbrains-evidence-card.md](docs/jetbrains-evidence-card.md), not configuration files.
**AI-simulated coach review panel:** four AI models role-played coach/analyst/IGL personas (trust 5.5–6/10, triage not match calls, unanimous top fix: official callouts + VOD links). **AI-simulated, not real coach feedback**, not testimonials: [docs/simulated-coach-review.md](docs/simulated-coach-review.md).

**Tech levers (round 35):** 60fps canvas frame replay smoothstep-interpolating 2s aggregate bins with live fps/p95 readout (interpolated aggregate, not a real round; `demo/frame-replay.js`); realtime SSE event stream (`GET /api/stream?cursor=N&interval_ms=K`, monotonic seq ids, `Last-Event-ID` resume, 1,000-event + 10-reconnect no-dup/no-gap tested); aim projection distance sensitivity sweep 0–6000 units on the same holdout (2000 frozen, plateau validation, not tuning; [docs/aim-sweep.md](docs/aim-sweep.md)).
**Evidence index + video v9:** every headline claim mapped to source, verification and caveat in [docs/evidence-index.md](docs/evidence-index.md); v9 video (366-word script, rendered and uploaded by the entrant) in [VIDEO_SCRIPT.md](VIDEO_SCRIPT.md).
**First-screen narrative (round 32):** hero conclusion cut to 38 words, three-step Freeze → Test unseen → Spend 3 slots workflow, three prominent numbers, and a differentiation table versus a naive frequency report; full audit story one click away in a collapsed section. Gates enforced by tests: [docs/hero-restructure.md](docs/hero-restructure.md).
**Blind Prep Challenge (live demo):** 3 rounds, two same-ability frozen tendencies matched on train evidence — one held, one collapsed on unseen series; spend the prep slot on train evidence alone, then see the holdout. 12 curated pairs (6 maps, 17 teams), naive heuristics 50% on the manifest; retrospectively curated, honor-system blind, not prevalence or coach validation: [docs/blind-challenge.md](docs/blind-challenge.md).
**Audit appendix (not the product pitch):** distinctiveness and
default-aware ranking audits, including their NO-SHIP verdicts, are
recorded in [docs/distinctiveness-audit.md](docs/distinctiveness-audit.md)
and [docs/default-aware-ranking.md](docs/default-aware-ranking.md);
the one-line limitation is stated next to the headline above.
**Replacement audit:** over naive frequency, evidence ranking swaps 195/378 prep slots (107 wins, 5 losses on unseen series; 78/126 matchups improve, 4 worsen) and rejects specificity-first after opponent-specific reads held 50% vs 90.8% league-default: [docs/replacement-audit.md](docs/replacement-audit.md).

**Blind placebo falsification:** shuffling holdout verdicts within each matchup 10,000 times, the evidence-ranking gain is +102 held vs placebo mean +0.07 (p99 +21, max +32, p=0.0001); a stricter opponent-swap test was inconclusive by construction and is disclosed: [docs/blind-placebo.md](docs/blind-placebo.md).
**Audit appendix — four tested-and-held-back experiments.** Four extensions proposed by an external GPT reviewer, with gates the entrant/agent adopted and froze before scoring, were implemented as specified, failed those gates, and were not retuned or shipped (these four are the ones in the Bonus story; later NO-SHIP audits are recorded separately):
- **Opening Handoff Cards:** 7 cards, 30 matched cue rounds, +5.8/100 (95% CI [-7.8, 20.6], placebo p=0.27), failed 5 of 6 gates ([docs/handoff-cards.md](docs/handoff-cards.md)).
- **Opponent Utility Clock:** personalized windows 75.8% vs league 75.2%, +0.61pp (CI [-0.92, 2.36]pp) against a >=8pp gate ([docs/utility-clock.md](docs/utility-clock.md)).
- **Opening Sector Recency:** 50.13% vs 49.99%, +0.14pp (CI [-0.75, 1.03]pp) against a >=3pp usefulness bar ([docs/opening-sector-recency.md](docs/opening-sector-recency.md)).
- **Early Utility Load:** cross-map opening-spend habit hurt out of sample, delta balanced accuracy -0.71pp (CI [-1.72, 0.23]pp, placebo p=0.43) on 3,444 holdout attack rounds ([docs/early-utility-load.md](docs/early-utility-load.md)).
**JetBrains workflow:** PyCharm + six scoped Junie CLI tasks + two
JetBrains Air cloud tasks (PR #1 and PR #2 merged); the external GPT reviewer is
credited for proposing the multi-feature experiment, implemented and
verified here — evidence ledger in [JETBRAINS_AI.md](JETBRAINS_AI.md).


## Live demo (static, real GRID aggregates)

**<https://nahidadahina.github.io/skyline-scout/>** — tendency cards with
95% CIs for both teams, the full holdout-validation table (including the
habits that collapsed), the cast-sector heatmap, an aggregate-derived
round-replay scrubbing prototype (below), and a one-page
[coach brief example](docs/coach-brief-example.md). Pure HTML/CSS/JS
(`index.html` + `demo/`) reading the committed aggregate JSON in `docs/`;
no backend, no raw data.


Local preview of the same page (needs HTTP so the browser can fetch the
aggregate JSON — `file://` will not work):

```bash
python3 -m http.server 8000
# open http://127.0.0.1:8000
```

- **Utility placement heatmap** over abstract map callouts, with Operator
  setups plotted as diamonds.
- **Tendency cards with evidence** — every habit shows hits/sample, share,
  a 95% Wilson confidence interval, average set time, and round win rate.
  No pattern is presented without its sample size.
- **Operator profiler** — timing buckets (0–20s / 20–40s / 40–70s / 70s+),
  favourite angles, primary holder, and an aggression style label.
  With the optional `player`/`player_id` CSV column it profiles each
  player individually; without identity data it stays honestly
  role-level and never invents names.
- **Tactical brief card** — top-3 tendencies ranked decision-ready
  first, each with a concrete adjustment, confidence label, and
  low-sample warning; self-scout weaknesses on the same card.
- **Anti-strat calls** — rule-based counter-play generated only from
  tendencies that clear an evidence bar (≥45% share over ≥12 events),
  quoting event-based shares plus distinct-round counts.
- **Self-scout mode** — the same evidence bar turned inward: flags our
  own predictable setups and Operator tells an opponent would exploit.
- **Round-replay scrubbing prototype** (live demo, `#replay`) — drag a
  0–100s timeline or press play (1×/4×/10×) and Sentinels' top-5 defensive
  Lotus tendencies reveal in **mean cast-time order** in their modal
  sectors (toxic-screen ~t+0.0s → viper's-pit ~t+63.5s). Honestly labelled
  aggregate-derived (`is_real_round: false` in
  `docs/replay-prototype.json`, rebuilt from the committed aggregate by
  `tools/build_replay.py`): the repo publishes aggregates only, so this
  prototypes the scrubbing interaction without pretending to reconstruct
  any real round, movement, or frame sequence. Placed on the static demo
  rather than the local app so judges see it without running anything.
- **Filters** by opponent, map, side, and player; **strict CSV import**
  (validation errors name the line and field); **exports** for the
  coaching staff: JSON report, heatmap PNG with provenance footer, and
  a printable coach brief.

![Utility heatmap evidence](docs/heatmap-evidence.svg)

Demo video v9 (payoff-first cut, professional narration, new-feature beats) is uploaded by the entrant and linked from the Devpost entry; script in VIDEO_SCRIPT.md.
JetBrains + AI workflow evidence: [JETBRAINS_AI.md](JETBRAINS_AI.md).

## Run it (zero dependencies)

Requires Python 3.10+. No packages, no API keys, works offline.

```bash
python3 app.py
# open http://127.0.0.1:8765
```

Run the tests:

```bash
python3 -m unittest discover tests -v
```

Regenerate the bundled sample data:

```bash
python3 tools/generate_sample.py
```

## Real GRID data (validated) + synthetic sample

**Real data:** `tools/grid_adapter.py` maps the official GRID starter
data (Sky's The Limit 2026) onto the Skyline Scout schema. Validated
end-to-end on **Sentinels, Lotus, 14 series / 292 rounds / 5,182
events** (including two series vs Cloud9). Headline defensive
tendencies (cast positions — GRID does not provide landing locations):

- `poison-cloud` cast from Sector B1 in **119/136 events (88%,
  95% CI 81–92%)**, average t+1.3s
- `razorvine` cast from Sector B1 in **173/270 (64%, CI 58–70%)**,
  average t+2.4s, 69% round win rate
- `toxic-screen` cast from Sector B2 in **145/145 (100%)** during setup

A second slice runs the unchanged pipeline on **Cloud9, Lotus,
13 series / 289 rounds / 4,985 events**
(`docs/grid-cloud9-lotus-aggregate.json`), and a third on
**G2 Esports, Lotus, 12 series / 265 rounds / 4,846 events**
(`docs/grid-g2-esports-lotus-aggregate.json`; defensive
`toxic-screen` cast from Sector B2 in 146/146 events, attack
`toxic-screen` from Sector A3 in 119/119). A fourth slice adds a
second map: **G2 Esports, Ascent, 12 series / 247 rounds / 4,899
events** (`docs/grid-g2-esports-ascent-aggregate.json`), where
attack `shear` is cast from Sector A2 in 146/153 events (95%,
95% CI 91–98%, average t+0.3s) and defensive `razorvine` from
Sector A1 in 126/220 (57%, CI 51–64%). `tools/validate.py` runs
a chronological holdout on all four slices: tendencies frozen on
the first 10 series, measured unchanged on the rest — including the
habits that collapse (Cloud9 boom-bot 76% → 25%; G2 attack
dimensional-drift 57% → 0/3 on Lotus and 71% → 0/3 on Ascent,
both on 2-series holdouts), because a
scouting tool that hides its misses is just impressions with charts.
On Ascent the headline habit survives instead: attack `shear`
96% in training → 92% (22/24) on the held-out series, while
defensive `zero-point`/`frag-ment` have no holdout casts at all
(the composition changed) and are reported as such, not scored.

Aggregate results: `docs/grid-sentinels-lotus-aggregate.json`;
real cast-position heatmap: `docs/grid-heatmap.svg`. Operator rows
are Operator damage/kill *engagements*, not claimed setups: only 14
in the Sentinels slice and 6 for Cloud9 (the brief card flags the
thin sample instead of over-claiming), but 53 for G2 — 42 of them
JAWGEMO. Pooled across the three Lotus slices that is
**73 engagements**
(67 defense / 6 attack; early 0–20s share 32%; top sector B1
23/73), dominated by G2 (53/73), so it is a pooled sample
description, not a league profile:
[docs/operator-profile.md](docs/operator-profile.md), regenerated by
`tools/operator_profile.py`. The Ascent slice alone adds
87 Operator engagements (50 attack / 37 defense; JAWGEMO 35,
BABYBAY 34; early 0–20s share only 9% — patient pixel angles),
reported in its aggregate JSON and not yet folded into that
pooled Lotus profile.

**Full corpus: all 817 valid series.** `tools/corpus.py` parses every
valid VALORANT series in the starter data in a single pass (all maps,
both teams; same event extraction as the adapter, verified to reproduce
all 26 slice aggregates below exactly): **1,342,453 utility casts,
17,044 Operator engagements, 2,054 games, 40,769 rounds, 160 teams,
13 maps**. Chronological holdout validation runs on every team×map
slice with ≥8 series (**126 slices, 1,260 frozen tendencies: 457 held /
282 collapsed / 521 untested**; 61.8% of the 739 tested tendencies held
at ≥50% on unseen series, collecting 65.6% of holdout casts). Baselines
are reported next to the headline, including a league baseline (modal
sector of other teams, same map/side/ability: 61.1% held, 64.4% of
casts) — at sector granularity most habits are league-wide meta, so
tendencies carry action grades (**act 190 / watch 267 / do-not-act 282 /
no-evidence 521**) instead of bare claims:
[docs/CORPUS.md](docs/CORPUS.md) and [docs/act-cases.md](docs/act-cases.md),
[docs/grid-corpus-summary.json](docs/grid-corpus-summary.json).

**Callout-level binning rerun.** Same frame, finer bins: nearest
callout anchor (300 anchors, 13 maps incl. Summit) instead of the 3x3
sector grid. Finer resolution does surface more team-specific act
signals (**7 different-callout vs 3 different-sector**, 268 vs 101
holdout casts, 87.7% vs 1.5% league share; super-region binning: 8),
and the team-vs-league cast-weighted gap widens (+3.2pp vs +1.2pp) —
but stability drops (41.0% held vs 38.9% league, act 117 vs 190), so
callout bins sharpen *where* a habit differs while sector bins better
judge *whether* it survives. Both reported, neither cherry-picked:
[docs/callout-binning.md](docs/callout-binning.md).

**Expanded coverage: 26 team×map slices.** The unchanged pipeline
now runs on 26 slices (209 unique series, 111,406 slice-event records summed across slices,
6,399 rounds, 8 maps, VCT Americas + Game Changers; index in
`docs/grid-expanded-summary.json`, per-slice aggregates in
`docs/grid-*-aggregate.json`). Holdout validation over all 260
frozen tendencies: **96 held / 63 collapsed / 101 untested** —
96 of 159 tested tendencies held (60.4%) at ≥50% on unseen
series, collapses kept in the table
([docs/VALIDATION-EXPANDED.md](docs/VALIDATION-EXPANDED.md)).
Example contrast: attack `toxic-screen` is near-deterministic for
NRG/Evil Geniuses/MIBR (98–100% → 100% on holdout) yet collapsed
90% → 11% for VISA KRÜ Blaze on Bind.

**Multi-feature model (adopted experiment).** A hierarchical
team-conditional model — smoothing from uniform through map/side,
ability, phase, half, score state and pistol cycle, with exact team
counts shrunk toward the league-conditional prior — improves relative
log-loss by **2.251% (95% CI [1.984%, 2.535%])** over the
league-conditional baseline on **136,546 holdout casts** (126 slices,
227 holdout series; top-1 38.780% vs 37.502%). The experiment design
came from an external GPT reviewer; we implemented, ran and documented
it, and report it as an adopted benchmark, not an original proposal.
Caveats, stated in full in [docs/feature-model.md](docs/feature-model.md):
"league" here means other teams in the same training series
(opponent-conditioned, not a representative league), the frozen-fit
bootstrap CI does not capture training uncertainty, and prior
exploration limits confirmatory claims. Team-only conditional (d)
actually scored lower log-loss than hierarchical (e) under both
weightings (cast 1.581263 vs 1.588873), so hierarchical superiority
over team-only conditioning is not demonstrated. It confirms a modest
personalization gain under this protocol — it does not rescue the 282
collapsed tendencies above.

**Conditional deviation, honestly:** four predeclared condition
families (round phase, score state, half, pistol cycle) were tested
in the same frozen/holdout frame ([docs/conditional-deviation.md](docs/conditional-deviation.md)).
Half (+2.97pp, 95% CI +1.35 to +5.02) and score state (+2.01pp,
CI +0.44 to +3.52) widen the team-vs-league gap; round phase and
pistol cycle do not (CIs include 0). The mechanism matters: the gain
comes mostly from the league baseline getting weaker in smaller
condition buckets, not from teams becoming more predictable — so we
report it as a baseline caveat, not a selling point.

**Callout calibration.** GRID coordinates are game world
coordinates; the transform to valorant-api.com minimap callouts is
anchor-verified on 12 maps (Lotus, Ascent, Haven, Split, Bind, Pearl,
Icebox, Fracture, Sunset, Breeze, Abyss, Corrode; plant/defuse/spawn
distances, mirrored transforms fail; Pearl/Sunset/Breeze carry explicit
label-anchor caveats). Sectors are labelled only at
super-region level where homogeneous (e.g. Lotus rows = C/B/A site
bands; Ascent columns = B/Mid/A; mixed sectors stay unlabelled) —
method and per-sector confidence in
[docs/callout-calibration.md](docs/callout-calibration.md),
machine-readable map in `docs/callout-map.json`.

Licence: the GRID starter data is for hackathon project building
only, no redistribution. The data repo lives outside this project,
derived extracts go to the git-ignored `data/grid_local/`, and only
aggregates/charts are committed. Reproduce with:

```bash
STL_DATA_DIR=../grid-starter python3 tools/grid_adapter.py \
  --team Sentinels --team-id 1079 --map lotus \
  --series 2748757,2748765,2775960,2775974,2775991,2808412,2808414,2808423,2819681,2819690,2819696,2819703,2843062,2843070
# then import data/grid_local/sentinels_lotus.csv in the dashboard
# fourth slice (second map), same adapter:
STL_DATA_DIR=../grid-starter python3 tools/grid_adapter.py \
  --team "G2 Esports" --team-id 96 --map ascent \
  --series 2775955,2775962,2775968,2775988,2775993,2775994,2819681,2819682,2819692,2819698,2819704,2843071 \
  --out data/grid_local/g2_ascent.csv \
  --aggregate docs/grid-g2-esports-ascent-aggregate.json
python3 tools/validate.py  # regenerates docs/VALIDATION.md (all 4 slices)
```

**Synthetic sample:** the bundled dataset
(`data/sample_events.csv`, 1,402 events) is seeded simulation with
fictional teams/maps, clearly labelled, so the full pipeline also
runs offline with no data download. Any telemetry CSV with columns
`match_id, round_no, team, map, side, event_type (utility|operator),
ability, player_role, x, y (0–100 normalised), round_time_s, round_won`
plus optional `player` can be imported the same way.

## Methodology

1. **Normalise** every utility cast / Operator setup to (x, y) on a
   0–100 plane and assign it to a named tactical zone.
2. **Aggregate** per ability: the modal zone, its share of that ability's
   rounds, and a Wilson interval so small samples look appropriately
   uncertain instead of falsely precise.
3. **Profile** Operator rounds by timing bucket and zone to separate
   aggressive early-peek players from patient pixel-angle holders.
4. **Recommend** only evidence-backed counters, each quoting its own
   numbers ("121/168 rounds, 72%, 95% CI 65–78%") so a coach can trust
   or dismiss the call in seconds.

## JetBrains tooling

Developed with **PyCharm Community Edition 2025.2.3** (free). All Python
sources were formatted with PyCharm's own formatter using the committed
code-style scheme:

```bash
<pycharm>/bin/format.sh -s jetbrains-codestyle.xml \
  analysis.py app.py tests/test_analysis.py tools/generate_sample.py
# 4 file(s) scanned. 4 file(s) formatted.
```

**Junie CLI 26.12.2 (JetBrains AI Ultimate)** ran six scoped tasks on
this repo and **JetBrains Air** ran two entrant-run cloud tasks merged
as [PR #1](https://github.com/nahidadahina/skyline-scout/pull/1)
(Operator-profiling tests, 76 → 81) and
[PR #2](https://github.com/nahidadahina/skyline-scout/pull/2)
(empirical-Bayes shrinkage ranking, 230 → 239). One checkable example
per tool - task, tool action, artefact, human check, release
decision - is in
[docs/jetbrains-evidence-card.md](docs/jetbrains-evidence-card.md);
the full ledger is [JETBRAINS_AI.md](JETBRAINS_AI.md). Shared `.run/`
and HTTP Client files are reproducible entry points, not claimed GUI
execution, and `.idea/` alone is not presented as evidence.

## Project layout

```
app.py                  stdlib-only web server + JSON API
analysis.py             pure analytics (heatmaps, tendencies, anti-strat)
index.html + demo/      static GitHub Pages demo (reads docs/ aggregates)
static/                 dashboard (vanilla HTML/CSS/JS, canvas heatmap)
data/sample_events.csv  synthetic demo dataset
tools/generate_sample.py  seeded data generator
tools/grid_adapter.py     GRID starter-data adapter (real telemetry)
tools/validate.py         chronological holdout validation (aggregates)
tools/corpus.py           full-corpus aggregate + baselines + action grades
tools/expand_slices.py    26-slice expansion pipeline
tools/check_docs.py       headline-number consistency checker (docs vs JSON)
tools/build_replay.py     replay-prototype JSON from committed aggregates
tools/operator_profile.py cross-slice Operator engagement profile
tools/handoff_cards.py    GPT-proposed opening-handoff test (NO-SHIP, gates predeclared)
tools/opening_sector_recency.py GPT-proposed recency-vs-frequency test (NO-SHIP)
tests/                    342 unit tests (analysis, corpus, tools, docs, replay, conditional, feature model, decision sim, handoff cards, utility clock, opening recency, early utility load, prep planner)
docs/                   verification log, heatmap evidence, aggregate results
.idea/                  PyCharm project files (committed as evidence)
JETBRAINS_AI.md         JetBrains + AI workflow evidence record
```

Round 31: Operator economy profile SHIP (+3.51% holdout log-loss, engagements not buys) and sequence tendencies NO-SHIP on validity audit (plant-event capture artifact) — docs/operator-sequence.md. Aim projection productized in live demo, not a landing spot.

Evaluated in aggregate across 282 eligible players (no player names), the player-conditioned model on aim-projected sector (not landing) is **NO-SHIP**: although it beat the -1.10% shuffled control, its 2.19% holdout log-loss gain and 61.0% positive-player rate fell short of the 5% and 65% gates ([docs/player-aim.md](docs/player-aim.md)).
