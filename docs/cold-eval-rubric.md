# Fixed cold-evaluation rubric (frozen 2026-12-27, round 21)

Purpose: stop score drift between rounds. Every future cold evaluation of
Skyline Scout MUST use this file verbatim as the scoring instruction, the
same landed-state assumptions, the same competitor set and the same weights.
Only the project-evidence block (numbers that actually changed) may be
updated between rounds; rubric text, anchors and weights may not.

## Landed state (assumed true, do not deduct for these)

- Devpost submission is live and submitted (Category 1), editable until
  2027-01-13 03:00 Beijing. Junie = Yes, JetBrains Air = Yes, Bonus = Yes.
- Demo video v9 is uploaded and public on YouTube (141.0s, AI disclosure
  ticked) and linked on Devpost, replacing v8-pro2.
- Public repo github.com/nahidadahina/skyline-scout is pushed and current;
  GitHub Pages demo is live. No "pending upload / pending push" deductions.
- GRID data files are not in the repo (licence); aggregates only. Do not
  deduct for absent raw data; do deduct if claims exceed aggregate evidence.

## Fixed competitor set (same every round)

First tier (~6): Cirrus, First Read, Setpiece, Utility Fingerprint, SHIFT,
Strata9. Runner-up contention circle: ~10 further entries. Judge
competitiveness against this field, not against an average hackathon entry
and not against a hypothetical perfect product.

## Scores (each 0-10, one decimal)

### Completeness (weight in narrative only; report raw)
- 9+: shipped product, live demo, video, docs, tests, evidence chain closed.
- 8: all of the above with minor gaps (e.g. static demo, no coach feedback).
- 7: working product but a major surface missing or stale.
- <=6: prototype / broken links / missing submission pieces.

### Competitiveness (vs fixed competitor set, Category 1 prize odds)
- 8.6-8.8 = conservative prize line (Best/Runner-up contention).
- 8.0: strong entry, just outside prize line.
- 7.0-7.9: credible mid-pack-to-upper entry; structural gaps remain.
- <=6.9: unlikely to place.
Known structural drags to weigh every round (do not double-count):
no coach/user feedback (cannot be fabricated), cast-origin not landing
spots, aggregate replay not frame-level, tactical output thinner than
first-tier rivals, headline held-rate close to league baseline
(61.8% vs 61.1%).

### Bonus (Best AI-Powered Workflow Story, $1,000)
- 8.7+ = conservative bonus prize line.
- Weigh: six scoped Junie CLI tasks, two JetBrains Air cloud tasks merged
  as PR #1 and PR #2, external GPT/Gemini reviewer loop with disclosed NO-SHIP
  results, AI disclosure honesty. Deduct if AI use reads as token or if
  external-model authorship is undisclosed; do not deduct for disclosed
  AI assistance itself.

## Evaluation protocol (same every round)

1. Give each evaluator model this rubric + the current evidence block only.
   No prior-round scores, no leading language, no "we improved X" framing.
2. Ask for JSON: {"completeness": x, "competitiveness": y, "bonus": z,
   "top_drags": [...], "one_line_verdict": "..."}.
3. Report mean and range across models, plus per-model scores. A move of
   <0.3 in the mean is noise, not progress/regression; say so.
4. Record round, date, models used and evidence-block version with scores.

## Evidence block (update numbers only; keep structure)

- Corpus: 817/817 GRID series, 1,342,453 utility casts, 160 teams, 13 maps.
- Frozen tendencies: 1,260 (457 held / 282 collapsed / 521 untested);
  held 61.8% vs league baseline 61.1%.
- Fixed-budget prep: evidence ranking 66.9% vs naive frequency 40.0%
  (+27.0pp, CI [22.0, 32.0]pp); slot swaps 107W-5L; placebo p=0.0001.
- Feature model: +2.251% lower log-loss vs league-conditional
  (CI [1.984, 2.535]); ablations negative, disclosed.
- Watchcards 311; prep briefs 10 maps; coach-decision sim waste 158->31.
- NO-SHIP results disclosed: handoff cards, utility clock, opening sector recency, early utility load (round 22, delta BA -0.71pp).
- Tests: 303 passing. Zero dependencies.
- Product surface (round 36): per-player aim fingerprint evaluated NO-SHIP (282 eligible players, 137,155 holdout casts, player-conditioned +2.19% log-loss vs pooled gate 5%, 61.0% positive gate 65%, shuffled control -1.10%, aggregate only no player names, aim sector not landing, not deployed); plus round 35: tech levers — 60fps canvas frame replay interpolating 2s aggregate bins with fps/p95 readout (interpolated aggregate, not real round), SSE realtime event stream with seq/cursor/Last-Event-ID resume (1000 events, 10 reconnects no dup/gap tested, local server), aim distance sensitivity sweep 0-6000 same holdout (2000 frozen; aim log-loss min near 1000, top1 peak near 1500, relative improvement not comparable across distances, plateau disclosed); Devpost paste package v2 pasted and gallery images 06-08 uploaded (assumed landed per entrant instruction, round 36; do not deduct); plus round 33: evidence index (22 claims E1-E22 mapped to source/verification/caveat), CI workflow template docs/ci-workflow.yml (unittest + check_docs, contents:read, no secrets; live push blocked 403, not active), video v9 rendered and uploaded (366-word script, 141.0s, new features, replaces v8-pro2); plus round 32: demo first-screen narrative restructure (38-word hero conclusion, Freeze/Test unseen/Spend 3 slots workflow, 3 prominent numbers, naive-frequency differentiation table, primary CTA; full audit story collapsed one click away; no new analysis); plus round 31: Operator economy profile SHIP (590 series, 21,194 rounds, economy known 100%, holdout log-loss +3.51% vs side-only; engagements not buys/carry), sequence tendencies NO-SHIP validity (apparent Brier +6.47% invalidated by plant-event capture artifact ~99% post-plant attack wins), aim projection productized in live demo (not landing spot); plus round 30: aim target-sector model (cast+horizontal view projected predeclared 2000 units, 137,155 holdout casts, log-loss -16.45% CI [15.89,17.02], top1 +8.50pp vs cast-sector baseline; aim projection not landing spot), Cloud9/GC self-scout (23 held tendencies/5 squads, 20 league-default generic, 3 team-specific, descriptive not exploitable-weakness proof), JetBrains depth pack (.junie guidelines, shared .run configs, HTTP Client, curl-verified 200/400, not claimed GUI/Junie execution); plus round 29: callout naming + round evidence (311/311 modal nearest-anchor callout in Prep Desk main view, neutral schematic not map image/not to scale, representative round reference 311/311, counterexample 255/311 with 56 explicit nulls, evidence references not VOD links, train-only), plus round-28: AI-simulated coach review panel (4 models role-playing coach/analyst/IGL, trust 5.5-6/10, explicitly AI-simulated not real coach feedback/testimonials, unanimous top fix official callouts + VOD links; does not close no-coach-feedback gap), plus round-27: Blind Prep Challenge (3 rounds, 12 same-ability held-vs-collapsed pairs matched on train evidence, judge spends a prep slot before holdout reveal; curated contrasts, honor-system blind, disclosed not prevalence/coach validation), plus round-25 surface: interactive Opponent Prep Desk (126 matchups, up to 3 watchcards, 311 total, 5 honest blanks, copy/print/deep-link), Counterplay Board (Observe/Verify/Discuss/Abandon prompts, manual coach decisions, team-brief export excluding Passed), plus Opponent Map-Pool Prep Planner — allocates 15/30/45/60 analyst minutes across an opponent's candidate maps from train watchcards (19 opponents covered on 2+ maps, all trade off at 15 min; non-optimal heuristic, not a veto/map-strength claim, unused minutes left unused, displaced tasks listed; GPT gate revised 20->15 at census, disclosed).
- JetBrains: PyCharm formatting, six Junie tasks, Air PR #1 and PR #2 merged (second a production shrinkage-ranking feature, 230->239 tests). Devpost gallery: 8 evidence images uploaded (assumed landed round 36).
