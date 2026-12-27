# AI-Powered Workflow Story — Skyline Scout

> Bonus prize write-up (Best AI-Powered Workflow Story). Everything
> below actually happened and is checkable in this repository;
> pending items are labelled pending.

## JetBrains evidence chain (30-second Bonus check)

| Step | JetBrains tool | Verified outcome |
|---|---|---|
| IDE development | PyCharm Community 2025.2.3, committed `.idea/` + inspection report | Reproducible IDE workflow; formatter output logged, not dressed up as AI |
| Junie CLI task 1 | Junie 26.12.2, AI Ultimate | Holdout review: split/count/CI bugs fixed, 12 -> 16 tests |
| Junie CLI tasks 2-6 | Junie, scoped per task | Cross-team comparison, corpus/expansion reviews, docs checker, replay core; suite to 76, each re-verified |
| JetBrains Air | Entrant-run cloud tasks, only this repo authorized | PR #1 Operator-profiling review (76 -> 81); PR #2 shrinkage ranking production feature (230 -> 239 tests) |
| Human oversight | Entrant + agent review | AI claims accepted only after tests/numeric checks; collapsed habits and baseline caveats kept in-product |
| External reviewers | GPT/Gemini panel (relay-claimed identities) | Reviewers, not the workflow engine: GPT proposed the multi-feature experiment, the opening-handoff test, the utility-clock test and the opening-sector-recency test; implementation, evaluation and caveats were done and documented here |

Full ledger with per-task scope and test deltas: JETBRAINS_AI.md.

## The setup

One human entrant, one AI coding agent (Muse), **PyCharm Community
Edition 2025.2.3** as the JetBrains IDE, and a panel of external
models used as independent reviewers. The human set constraints that
shaped every AI decision: zero cost, zero dependencies, no
third-party game assets, honest data labelling, and — the product
principle — **no tactical claim without visible evidence**.

## The loop that built it: propose → review → verify → ship

1. **Rules-first planning.** The agent read the official rules and
   Submission Specifics, then mapped Category 1's blueprint (Utility
   Placement & Ability Analysis + Operator Tendency Profiler) onto a
   scope a solo entrant could finish.
2. **Statistics before UI.** The evidence layer came first: zone
   assignment, Wilson confidence intervals, timing buckets, and an
   evidence bar (≥45% share, ≥12 events) below which the tool refuses
   to recommend. Each piece landed with unit tests.
3. **Multi-model review panel.** External GPT/Gemini models (via a
   relay; identities as claimed by the relay) independently scored
   the product as judges and reviewed the code. Their findings were
   implemented, not just noted: strict CSV validation naming line
   and field, header normalisation, NaN/inf rejection, per-player
   Operator profiles, event-vs-round denominator clarity, self-scout
   mode, coach exports, and the tactical brief card. Panel scores
   were used only as background sanity checks (panel scores are not evidence) — and the panel
   was also the source of the harshest deductions, which drove the
   next round of work.
4. **Real data, honestly.** When the official GRID starter data
   turned out to be a public repo (no application needed), the agent
   wrote an adapter mapping cast positions onto the schema and
   validated on Sentinels/Lotus (14 series, 292 rounds, 5,182
   events) and Cloud9/Lotus (13 series, 289 rounds, 4,985 events).
   The traps were named in-product: GRID gives cast positions, not
   landing spots; real maps use a neutral 3x3 sector grid instead of
   invented callouts; derived extracts stay git-ignored per licence.
5. **Holdout validation.** A later review round asked the question
   pooled statistics can't answer: does the habit survive unseen
   series? `tools/validate.py` freezes tendencies on the first 10
   series and measures them unchanged on the rest
   ([docs/VALIDATION.md](docs/VALIDATION.md)). Sentinels'
   poison-cloud habit held (84% train → 95% holdout, 37/39);
   Cloud9's boom-bot habit collapsed (76% → 25%) and stays in the
   table — failures are evidence too.
6. **Video as a decision chain.** The entrant rejected the first
   demo cut ("too slow, too stiff"); narration was re-recorded at a
   natural 142 WPM and the cut rebuilt around one scouting decision
   on real GRID data (final v8-pro2 cut public on YouTube and linked from the submitted Devpost entry).
7. **How AI review challenged our most flattering metric.** The pipeline then parsed
   the full starter corpus (817/817 series, 1,342,453 casts, 160
   teams, 13 maps), froze 1,260 tendencies across 126 slices
   (61.8% held vs a 61.1% league baseline), graded them for action
   (act 190), calibrated callout super-regions on 12 maps, and
   An adversarial multi-model review then attacked the headline:
   did an "act" grade identify something distinctive about an
   opponent, or merely confirm a league-wide habit? The baseline
   decomposition answered it — 173 of 190 act habits are
   league-generic (now labelled default confirmations), only 3 are
   different-zone signals (team zone 93.1% vs league zone 0.0% of
   101 holdout casts, docs/act-cases.md), and 282 tendencies
   collapsed into do-not-act. Instead of burying that, we rebuilt
   the product narrative around it: deviations first, collapse
   warnings prominent, defaults demoted. The best use of AI here
   was not generating code faster; it was finding where our claim
   exceeded our evidence before a judge did.

8. **Adopting a rival model's experiment — and saying so.** An external
   GPT reviewer proposed a multi-feature hierarchical team-conditional
   model (map/side, ability, phase, half, score state, pistol cycle)
   against the league-conditional baseline. We implemented, ran and
   documented it rather than claiming the idea: **2.251% lower relative
   log-loss (95% CI [1.984%, 2.535%])** on 136,546 holdout casts
   (126 slices, 227 holdout series; top-1 38.780% vs 37.502%;
   [docs/feature-model.md](docs/feature-model.md)). The write-up keeps
   the caveats attached — opponent-conditioned league baseline,
   frozen-fit CI, prior exploration limiting confirmatory claims — and
   the result is reported as an adopted benchmark that confirms a
   modest personalization gain, not as our original model proposal and
   not as a rescue of the 282 do-not-act collapses. Crediting the
   source is part of the workflow story: the panel's job was to find
   what we were missing, including a better experiment.

9. **Letting the reviewer set the ship gate — and honouring NO-SHIP.**
   Round 19, GPT led: it proposed Opening Handoff Cards (rehearse a
   two-step sequence: opening cast X -> teammate Y from sector Z
   within 5s, vs same-player/game/clock-band baseline), froze the
   thresholds and six ship gates, and forecast +2..+7 extra hits per
   100 matched cue rounds. We implemented it verbatim (catching and
   fixing a baseline-bias bug in our own code before reporting):
   7 cards froze over 252 groups, holdout estimate +5.8/100 — inside
   the forecast — but on only 30 matched rounds / 8 series, 95% CI
   [-7.8, 20.6], placebo p=0.27. Five of six gates failed, verdict
   NO-SHIP, cards not recommended, no retuning on the holdout
   ([docs/handoff-cards.md](docs/handoff-cards.md)). A workflow that
   only ships wins is marketing; this one publishes its rejections.

10. **Round 20, same discipline on timing.** GPT proposed Opponent
    Utility Clock (team-specific 6-second opening-cast windows vs
    league-standard windows, six predeclared gates, forecast +7..+13pp
    lift). Implemented verbatim: 83 clocks evaluated over 37 opponents,
    1,025 holdout observations, coverage 75.8% vs 75.2% (+0.61pp, CI
    [-0.92, 2.36]pp) because opening casts cluster in the first six
    seconds and 61/83 windows coincide with league. NO-SHIP, signal
    suppressed, Gemini narrative review framed it inside the do-not-act
    restraint story ([docs/utility-clock.md](docs/utility-clock.md)).

11. **Round 21, recency vs frequency.** GPT proposed Opening Sector
    Recency: do recency-weighted votes (4,3,2,1) over an opponent's
    last four opening utility origins predict the next opening sector
    better than equal-weighted frequency? It forecast lift
    −1.0..+2.5pp and only a 12% pass chance against a ≥3pp gate.
    Implemented verbatim: 4,969 holdout targets / 227 series, lift
    +0.14pp (CI [−0.75, 1.03]pp) — inside the forecast, far below
    the usefulness bar. NO-SHIP, not retuned
    ([docs/opening-sector-recency.md](docs/opening-sector-recency.md)).
    Three GPT-designed levers, three published rejections: the gate,
    not the proposer, decides what ships.

12. **Round 22, cross-map habit vs same-map history.** GPT's first
    choice (defense formation atlas, 15% self-estimated pass) was
    rejected for sparsity; its fallback, Early Utility Load, asked
    whether cross-map opening-spend habit predicts heavy opening
    spend (>=6 attacking casts in 25s) beyond map norms and
    same-map history, forecast +1.3pp / 18% pass. Implemented
    verbatim: 3,444 holdout attack rounds, delta balanced accuracy
    -0.71pp (CI [-1.72, 0.23]pp, placebo p=0.43) — the cross-map
    term actively hurt. NO-SHIP, not retuned
    ([docs/early-utility-load.md](docs/early-utility-load.md)).
    Gemini narrative review compressed the four NO-SHIPs in the
    README and moved the judge path above the evidence wall.

13. **Round 25, stop testing, start allocating.** After four NO-SHIPs
    GPT judged another statistical experiment negative expected value
    and proposed the Opponent Map-Pool Prep Planner instead: allocate
    15-60 analyst minutes across candidate maps from the 311 train
    watchcards. Its >=20-opponent gate proved unreachable at census
    (only 19 teams have 3+ maps); revised to >=15 before any UI was
    built and disclosed, not hidden. Shipped with exhaustive invariant
    checks (0 violations) and Python/JS parity tests; Gemini placed it
    after the headline, not in the hero, to avoid wrapper skepticism
    ([docs/prep-planner.md](docs/prep-planner.md)).

## Where JetBrains tooling fit

- PyCharm's formatter (`bin/format.sh` with the committed
  `jetbrains-codestyle.xml` scheme) formatted the Python sources;
  the committed `.idea/` project and `docs/inspection/` report make
  the IDE workflow reproducible. Formatting is not dressed up as an
  AI contribution.
- The codebase is deliberately PyCharm-friendly: typed, docstringed,
  dependency-free Python the IDE can analyse completely, with the
  unit-test suite (239 tests) runnable from the IDE.
- **Junie run (2026-12-26):** after redeeming the hackathon's
  All Products Pack + AI Ultimate codes, Junie CLI 26.12.2 reviewed
  the holdout validation, found and fixed split/count/CI bugs, and
  added edge-case regression tests: 12 -> 16 tests, all passing,
  headline holdout numbers unchanged. Five more Junie tasks followed:
  the cross-team comparison feature (16 -> 23 tests), corpus-tool
  review, expansion-tool review, and a docs consistency checker
  (23 -> 52 tests), and the sixth implemented the replay-scrubbing
  pure-logic core (suite 76 at that point), each scoped to
  named files and independently re-verified. Recorded in
  [JETBRAINS_AI.md](JETBRAINS_AI.md).
- **JetBrains Air cloud task (2026-12-27):** the entrant personally
  logged in at air.jetbrains.cloud, authorized only this repository,
  and ran a Junie cloud task reviewing Operator profiling edge cases.
  It added 5 tests (timing-bucket boundaries, empty/no-Operator
  events, style thresholds, unnamed-player exclusion, tie handling),
  found no production bug, and landed as PR #1
  (branch `air/operator-profiling-review-and-tests-01a2b354-1`,
  commit `68ecc16`), merged by the entrant: suite 76 -> 81 tests,
  all passing, `analysis.py` unchanged.

## What the human decided

Category, constraints, the evidence-bar principle, data-honesty
labelling, rejecting the stiff video cut, and final submission
under their own accounts. AI proposed and implemented; nothing
shipped without tests and numeric checks passing.

## Lesson

AI is fastest when acceptance criteria are statistical, not
aesthetic: "recover the planted tendency with a confidence
interval", "freeze the rule and test it on series you haven't seen"
are checks an agent can pass or fail objectively — and a review
panel of other models is a cheap way to find out what a judge will
deduct before the judge does.
