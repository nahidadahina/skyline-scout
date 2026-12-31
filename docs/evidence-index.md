# Evidence index

One row per headline claim: exact claim, source, locator, verification,
caveat. Aggregates only — GRID raw data is not in this repo (licence).
Cast positions are where utility was cast, not landing spots. No claim
below is coach feedback; the simulated panel is AI-simulated.
New here? Start with the [90-second Judge Run](judge-run-r46.md), then
use this index to audit any number it cites.

| ID | Claim | Source | Verification | Caveat |
|---|---|---|---|---|
| E1 | 817/817 series, 1,342,453 casts, 160 teams, 13 maps | [CORPUS.md](CORPUS.md), `grid-corpus-summary.json` | `python3 tools/check_docs.py` | aggregates only |
| E2 | 1,260 frozen: 457 held / 282 collapsed / 521 untested; 61.8% vs league 61.1% | [VALIDATION-EXPANDED.md](VALIDATION-EXPANDED.md) | check_docs + tests | modest edge, supporting not headline |
| E3 | Fixed-budget simulation 66.9% vs naive 40.0% (+27.0pp, CI [22.0,32.0]pp), 3 slots/matchup, 378 slots/policy, untested in denominator | [prep-budget.md](prep-budget.md), `prep-budget.json` | `tests/test_prep_budget_watchcards.py` | selection under budget; not prediction accuracy, win rate, time saved, or coach adoption |
| E4 | 195 swaps, 107 wins vs 5 losses unseen | [replacement-audit.md](replacement-audit.md) | `tests/test_replacement_audit.py` | scouting comparison, not match wins |
| E5 | Placebo p=0.0001, gain +102 vs mean +0.07, 10,000 shuffles | [blind-placebo.md](blind-placebo.md) | `tests/test_blind_placebo.py` | stricter opponent-swap inconclusive, disclosed |
| E6 | 158 collapsed had >=70% train share; sim waste 158->31 | [coach-decision-sim.md](coach-decision-sim.md) | `tests/test_coach_decision_sim.py` | simulation, not coach feedback |
| E7 | Prep Desk 126 matchups, 311 watchcards, 5 honest blanks | [prep-desk.md](prep-desk.md), [watchcards.md](watchcards.md) | `tests/test_prep_desk.py` | train-qualified cards; 66.9% is ranking yield |
| E8 | Counterplay Board manual decisions, Passed excluded | [counterplay-board.md](counterplay-board.md) | `tests/test_counterplay_board.py` | no auto-strategy |
| E9 | Planner 15-60 min, displaced listed, unused left unused | [prep-planner.md](prep-planner.md) | `tests/test_prep_planner.py` | heuristic, not veto claim; gate 20->15 disclosed |
| E10 | Blind Challenge 12 pairs, 3 rounds, heuristics 50% | [blind-challenge.md](blind-challenge.md) | `tests/test_blind_challenge.py` | curated, honor-system, not prevalence |
| E11 | Callout 311/311 nearest-anchor, round refs 311/311, counterexample 255/311, 56 null | [callout-evidence.md](callout-evidence.md) | `tests/test_callout_evidence.py` | evidence references, not VOD links; schematic not map image |
| E12 | Aim projection -16.45% log-loss, +8.50pp top1, 137,155 holdout casts | [aim-spike.md](aim-spike.md), `aim-spike.json` | `tests/test_aim_spike.py` | aim target sector, not landing spot; lower log-loss is better |
| E13 | Operator economy +3.51% log-loss vs side-only, 590 series | [operator-sequence.md](operator-sequence.md) | `tests/test_operator_sequence.py` | damage/kill engagements, not buys/carry/pickup |
| E14 | Self-scout 23 held / 5 squads, 20 league-default, 3 team-specific | [self-scout.md](self-scout.md) | `tests/test_self_scout.py` | descriptive, not exploitable-weakness proof |
| E15 | Simulated coach trust 5.5-6/10, top fix callouts+VOD | [simulated-coach-review.md](simulated-coach-review.md) | `tests/test_simulated_coach_review.py` | AI-simulated, not real coach feedback/testimonials |
| E16 | Feature model +2.251% lower log-loss, CI [1.984,2.535], 136,546 casts; ablations negative | [feature-model.md](feature-model.md), [feature-model-v2.md](feature-model-v2.md) | `tests/test_feature_model.py` | GPT-proposed, disclosed |
| E17 | Four NO-SHIPs: handoff, utility clock, recency, early load | [handoff-cards.md](handoff-cards.md), [utility-clock.md](utility-clock.md), [opening-sector-recency.md](opening-sector-recency.md), [early-utility-load.md](early-utility-load.md) | respective tests | predeclared gates, not retuned |
| E18 | Sequence tendencies NO-SHIP validity (plant artifact) | [operator-sequence.md](operator-sequence.md) | `tests/test_operator_sequence.py` | apparent gain invalidated, not cited |
| E19 | JetBrains: PyCharm formatter, Junie 6 scoped tasks, Air PR #2 main + PR #1 supporting | [jetbrains-evidence-card.md](jetbrains-evidence-card.md), [../JETBRAINS_AI.md](../JETBRAINS_AI.md) | `tests/test_jetbrains_depth.py` + PR links | config files are entry points, not claimed GUI execution; 342 tests not attributed to one AI tool |
| E20 | Hero 38 words, Freeze/Test/Spend, 3 numbers | [hero-restructure.md](hero-restructure.md) | `tests/test_hero.py` | presentation only |
| E21 | Video v9 script 350-390 words, beats E3/E7-E15/E19 | [../VIDEO_SCRIPT.md](../VIDEO_SCRIPT.md) | `tests/test_evidence_index_ci_video.py` | v9 rendered and uploaded by entrant |
| E22 | CI: unittest + check_docs on push/PR, zero deps |  [ci-workflow.yml](ci-workflow.yml) template; live path `.github/workflows/ci.yml` | workflow file + local run | push blocked 403 workflow permission; not live, no green claim |
| E23 | Frame replay 60fps canvas interpolation of 2s bins, fps/p95 readout | `demo/frame-replay.js`, [replay-aggregate.json](replay-aggregate.json) | `tests/test_tech_levers.py` (Node) | interpolated aggregate, not a real round |
| E24 | SSE stream seq/cursor/Last-Event-ID resume, 1000 events, 10 reconnects no dup/gap | `app.py` `/api/stream`, `demo/stream-client.js` | `tests/test_tech_levers.py` | local server only; sample/uploaded dataset replay |
| E26 | Player aim fingerprint NO-SHIP: +2.19% log-loss (gate 5%), 61.0% players positive (gate 65%), shuffled -1.10%, 282 players | [player-aim.md](player-aim.md) | `tests/test_player_aim.py` | aggregate only, no player names; aim sector not landing; weak signal not deployed |
| E25 | Aim distance sweep 0-6000, plateau 1000-3000, 2000 frozen | [aim-sweep.md](aim-sweep.md), `aim-sweep.json` | `tests/test_tech_levers.py` | sensitivity validation, not tuning; not landing spot |
- E27 Counterfactual prep optimizer: docs/counterfactual-prep.md (K=3 +67.5% relative, K=5 +44.0%, K=10 tie by construction; retrospective proxy)
- E28 Stability stress: docs/stability-stress.md (252 contexts, 50,400 perturbations, median Jaccard 1.0, mean 0.7598; synthetic sensitivity)
- E29 Evidence audit: docs/evidence-audit.md (311/311 cards resolve, deterministic receipts; not VOD links)
- E30 Calibrated confidence NO-SHIP: docs/calibrated-confidence.md (GPT predeclared gate; EB prior on modal-selected train shares predicts ~95% held vs 61.9% observed, ECE 33.2pp, Brier skill -46.8%, prep replay 47.1% vs 66.9%; not deployed, selection-bias lesson disclosed)
- E30b Calibration+abstention: docs/calibration-abstention.md (held 46.3%→92.5% across train-share bins; CI-low frontier)
- E31 Repro manifest: docs/repro-manifest.md (SHA256 of aggregate JSONs)
- E32 Distinctiveness audit R43: docs/distinctiveness-audit.md (GPT gate NO-SHIP; league-default held 79.7% 349/438 vs team-specific 31.6% 66/209, qualified 90.8% vs 50.0%, OR 8.5 CI 5.85-12.34; different-zone = fragility warning, not prep-first)
- E33 Default-aware ranking R44: docs/default-aware-ranking.md (GPT gate NO-SHIP; K=3 66.9%->69.0% +2.12pp CI [+0.3,+4.0]pp vs gate 72%/CI-low +2pp/waste -2pp, not deployed; matched stratification overlap-weighted default advantage +30.8pp CI [+22.3,+39.3]pp, not a sample-size artifact; exploratory, reuses motivating holdout)
- E34 Prep-sheet case R44 P1: docs/prep-sheet-case.md + docs/prep-sheet-case.json (predeclared stable-ID selection, 100 Thieves/Haven slice #14/126, naive vs Skyline three slots, highlighted swap spycam out / cyber-cage in, representative+counterexample references, scan audit in JSON; outcomes did not filter selection; figure docs/gallery/00-prep-sheet-case.png is a local gallery upload asset, binary not in GitHub snapshot)
- E35 JetBrains evidence card R44 B1/B2: docs/jetbrains-evidence-card.md (PyCharm formatter auxiliary, Junie holdout-review example, Air PR #2 main + PR #1 link, human check + release decision per tool; corrected ship-gate attribution: reviewer proposed, entrant/agent froze and honoured four NO-SHIPs scoped to those four)
- E36 Two-tier prep board R45: docs/two-tier-prep-board.md (GPT gate; meta-default held 79.7% 349/438 vs team-specific 31.6% 66/209 descriptive R43, cases 100 Thieves Bind A2 66/68 and Gentle Mates (2) Haven B3 238/341 from watchcards.json; presentation only, no new model/ranking, R44 NO-SHIP stands; gallery 09 pending upload)
- E37 Paired ledger R45: docs/paired-ledger.md + docs/paired-ledger.json (protocol frozen before running in docs/EVALUATION_PROTOCOL.md; same K=3 budget/baseline/split/metric as prep-budget; 126 slices, wins/ties/losses 78/44/4, median +1 held slot, mean +0.81, total +102 held slots 253 vs 151, missing 0; predeclared gate PASS; retrospective audit, not match outcomes or coach adoption)

- E38 Strong-baseline challenge: docs/strong-baseline-challenge.md (predeclared; support-gated 249/378 65.9% vs Scout 253/378 66.9% vs naive 151/378; 96% of gap captured, diff CI [-1.3,+3.4]pp includes 0; headline narrowed, not retuned)
- E39 Workflow-cost audit: docs/workflow-cost.md (predeclared, 126 matchups, identical deliverable; manual median 56 counted ops vs Scout 2 actions; fields 3110/3110, counterexample nulls 56 explicit; operation counts, not measured time)

Reproduce locally: `python3 -m unittest discover -s tests` and
`python3 tools/check_docs.py`.
