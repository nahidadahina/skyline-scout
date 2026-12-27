---
title: "We let AI set the ship gate — and honoured four NO-SHIPs"
published: false
description: "How a solo entrant built Skyline Scout with PyCharm, six Junie CLI tasks, one JetBrains Air cloud task, and a multi-model review panel that kept rejecting its own ideas."
tags: hackathon, jetbrains, ai, valorant
---

# We let AI set the ship gate — and honoured four NO-SHIPs

*Best AI-Powered Workflow Story entry — Cloud9 x JetBrains Hackathon.
Project: [Skyline Scout](https://github.com/nahidadahina/skyline-scout) ·
[Live demo](https://nahidadahina.github.io/skyline-scout/) ·
[Demo video](https://youtu.be/sUrdp_GPAf0).
Everything below actually happened and is checkable in the repository;
pending items are labelled pending.*

## The setup

One human entrant, one directing AI coding agent, **PyCharm Community
Edition 2025.2.3** as the JetBrains IDE, **Junie CLI 26.12.2** under
JetBrains AI Ultimate, one **JetBrains Air** cloud task run personally
by the entrant, and a panel of external GPT/Gemini models (via a relay;
identities as claimed by the relay) used as independent reviewers.

The human set constraints that shaped every AI decision: zero cost,
zero dependencies, no third-party game assets, honest data labelling,
and the product principle — **no tactical claim without visible
evidence**. Skyline Scout turns official GRID data (817 series,
1,342,453 utility casts) into evidence-graded prep decisions for
VALORANT coaches: three prep slots per opponent, per map, ranked by
what holds on unseen series.

## JetBrains evidence chain

| Step | JetBrains tool | Verified outcome |
|---|---|---|
| IDE development | PyCharm Community 2025.2.3, committed `.idea/` + inspection report | Formatter output logged in `docs/verification.log`, not dressed up as AI |
| Junie CLI task 1 | Junie 26.12.2, AI Ultimate | Holdout review: chronological-split, observed-round and missing-sample CI bugs fixed, 12 → 16 tests |
| Junie CLI task 2 | Junie, scoped files | Cross-team same-ability comparison shipped end-to-end, 16 → 23 tests |
| Junie CLI tasks 3–5 | Junie, scoped per task | Corpus-tool review, expansion-tools review, docs-consistency checker; suite 36 → 43 → 52, each re-verified |
| Junie CLI task 6 | Junie, scoped files | Aggregate-replay scrubbing core with explicit not-a-real-round labelling, 52 → 61 tests |
| JetBrains Air | Entrant-run cloud tasks, only this repo authorized | PR #1 Operator-profiling review (76 → 81 tests); PR #2 empirical-Bayes shrinkage ranking production feature (230 → 239 tests) |
| Human oversight | Entrant + directing agent | AI claims accepted only after tests and numeric checks; collapsed habits and baseline caveats kept in-product |

Full ledger with per-task scope and test deltas: `JETBRAINS_AI.md` in
the repository. Current suite: **239 unit tests, all passing**
(`python3 -m unittest discover -s tests`).

## The loop: propose → review → verify → ship (or don't)

1. **Statistics before UI.** Zone assignment, Wilson confidence
   intervals, timing buckets, and an evidence bar (≥45% share, ≥12
   events) below which the tool refuses to recommend. Each piece
   landed with unit tests.
2. **Junie as a scoped reviewer, not an autopilot.** Every Junie task
   named its files, forbade dependency and headline-number changes,
   and was independently re-verified: diff against a pre-run snapshot,
   full suite re-run, outputs checked against committed aggregates.
   Junie found real bugs — split handling, binomial extremes,
   timezone-aware ordering — precisely because the scope was narrow
   enough to check.
3. **Air as the entrant's own run.** The entrant personally logged in,
   authorized only the `skyline-scout` repository, ran a Junie cloud
   task reviewing the Operator profiler, reviewed the diff, and merged
   PR #1 (76 → 81 tests). Reviewers later judged a test-only PR as
   token effort, so the entrant ran a second, substantive Air task —
   empirical-Bayes shrinkage ranking, a production feature — reviewed
   the diff and merged PR #2 (230 → 239 tests, all passing).
4. **The panel attacks the headline.** External GPT/Gemini reviewers
   scored the product as judges. Their harshest finding: of 190
   act-grade tendencies, 173 merely confirm league-wide habits
   (61.8% held vs a 61.1% league baseline), only 3 point elsewhere,
   and 282 tendencies collapsed on unseen series. We rebuilt the
   narrative around that instead of burying it: deviations first,
   collapse warnings prominent, defaults demoted. The best use of AI
   here was finding where our claim exceeded our evidence before a
   judge did.
5. **Adopting a rival model's experiment — and saying so.** A GPT
   reviewer proposed a hierarchical team-conditional model against the
   league-conditional baseline. We implemented and documented it rather
   than claiming the idea: 2.251% lower relative log-loss (95% CI
   [1.984%, 2.535%]) on 136,546 holdout casts, caveats attached.
6. **Letting the reviewer set the ship gate — four times.** GPT then
   led four consecutive experiments, each with predeclared gates and
   a published forecast: Opening Handoff Cards (placebo p=0.27),
   Opponent Utility Clock (+0.61pp, CI includes 0), Opening Sector
   Recency (+0.14pp vs a ≥3pp gate), Early Utility Load (−0.71pp, the
   cross-map term actively hurt). All four verdicts: **NO-SHIP, not
   retuned on the holdout.** A workflow that only ships wins is
   marketing; this one publishes its rejections.
7. **Knowing when to stop.** After four NO-SHIPs, GPT judged another
   statistical experiment negative expected value and proposed product
   surfaces instead — Opponent Prep Desk, Counterplay Board, Map-Pool
   Prep Planner — while Gemini set narrative placement and honest
   wording. When three rounds of fixed-rubric cold evaluation moved
   only within noise, we stopped adding features and said so.

## What the numbers say

With the same 3 prep slots per matchup, evidence-aware ranking
validated **66.9%** of reads versus **40.0%** for naive frequency
(+27.0pp, 95% CI [22.0, 32.0]pp); its 195 slot swaps produced 107
wins against 5 losses on unseen series, and a blind placebo test
(10,000 verdict shuffles) gives p=0.0001. These are retrospective
audits, not coach feedback and not win-rate promises — GRID provides
cast positions, not landing spots, and the product says so everywhere.

## What we learned

Coaches don't need more charts; they need fewer, defensible claims.
The same turned out to be true of AI workflows: scoped tasks, visible
evidence, predeclared gates, and a human who can say no. Junie and Air
earned their place not by generating more code, but by surviving
verification — and the panel earned its place by being willing to
kill its own ideas.

*AI assistance disclosure: this story and the project were produced
with AI coding agents under human direction, as detailed above and in
`AI_SHOWCASE.md` / `JETBRAINS_AI.md`.*
