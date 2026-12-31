---
title: "An AI reviewer proposed the ship gates — we froze them, ran them, and honoured four NO-SHIPs"
published: false
description: "How a solo entrant built Skyline Scout with PyCharm, six scoped Junie CLI tasks, two JetBrains Air cloud tasks, and a review panel whose proposed gates were frozen, run, and honoured."
tags: hackathon, jetbrains, ai, valorant
---

# An AI reviewer proposed the ship gates — we froze them, ran them, and honoured four NO-SHIPs

*Best AI-Powered Workflow Story entry — Cloud9 x JetBrains Hackathon.
Project: [Skyline Scout](https://github.com/nahidadahina/skyline-scout) ·
[Live demo](https://nahidadahina.github.io/skyline-scout/) ·
[Demo video](https://youtu.be/sUrdp_GPAf0).
Everything below actually happened and is checkable in the repository.*

## The setup

One human entrant, one directing AI coding agent, **PyCharm Community
Edition 2025.2.3** as the JetBrains IDE, **Junie CLI 26.12.2** under
JetBrains AI Ultimate, two **JetBrains Air** cloud tasks run
personally by the entrant, and a panel of external GPT/Gemini models
(via a relay; identities as claimed by the relay) used as independent
reviewers. Corrected attribution up front: the reviewer *proposed*
experiment gates; the entrant and directing agent adopted and froze
them before scoring, implemented and evaluated here, and honoured
the verdicts. AI did not decide releases on its own.

The human set constraints that shaped every AI decision: zero cost,
zero dependencies, no third-party game assets, honest data labelling,
and the product principle — **no tactical claim without visible
evidence**. Skyline Scout turns official GRID data (817 series,
1,342,453 utility casts) into evidence-graded prep decisions for
VALORANT coaches: three prep slots per opponent, per map, ranked by
what holds on unseen series.

## JetBrains evidence card (one checkable example per tool)

Full card with task / tool action / artefact / human check / release
decision: `docs/jetbrains-evidence-card.md` in the repository.

- **PyCharm (auxiliary):** the 2025.2.3 formatter ran on four Python
  sources under the committed code-style scheme ("4 file(s) scanned.
  4 file(s) formatted.", recorded in `docs/verification.log`).
  Shared run/HTTP files are reproducible entry points verified by
  curl and tests - not claimed GUI execution, and `.idea/` alone is
  not presented as evidence.
- **Junie (one of six scoped tasks):** holdout review - Junie fixed
  chronological-split, observed-round and missing-sample CI bugs and
  added regression tests (12 -> 16 tests, headlines unchanged),
  independently re-verified before acceptance.
- **JetBrains Air (main example):**
  [PR #2](https://github.com/nahidadahina/skyline-scout/pull/2)
  empirical-Bayes shrinkage ranking, a production feature
  (230 -> 239 tests), reviewed and merged by the entrant; the
  earlier [PR #1](https://github.com/nahidadahina/skyline-scout/pull/1)
  Operator-profiling tests (76 -> 81) are supporting evidence.

Full ledger: `JETBRAINS_AI.md`. Current suite: **342 unit tests, all
passing** (`python3 -m unittest discover -s tests`) - the project's
engineering verification result, not attributed to any single AI
tool.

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
6. **Freezing reviewer-proposed gates — four times.** GPT proposed
   four consecutive experiments with gates and forecasts; we adopted
   and froze the gates before scoring: Opening Handoff Cards (placebo p=0.27),
   Opponent Utility Clock (+0.61pp, CI includes 0), Opening Sector
   Recency (+0.14pp vs a ≥3pp gate), Early Utility Load (−0.71pp, the
   cross-map term actively hurt). All four verdicts: **NO-SHIP, not
   retuned on the holdout** - scoped to these four experiments in
   this story; later NO-SHIP audits are recorded separately. A workflow that only ships wins is
   marketing; this one publishes its rejections.
7. **Knowing when to stop.** After four NO-SHIPs, GPT judged another
   statistical experiment negative expected value and proposed product
   surfaces instead — Opponent Prep Desk, Counterplay Board, Map-Pool
   Prep Planner — while Gemini set narrative placement and honest
   wording. When three rounds of fixed-rubric cold evaluation moved
   only within noise, we stopped adding features and said so.

8. **AI-assisted falsification of our own headline.** External reviewers
   proposed the hardest remaining question — would a support-aware
   analyst match us? We predeclared the strong-baseline protocol before
   running it (same 126 slices, same 3 slots, same candidate pool,
   reported either way) and implemented the challenge script inside the
   PyCharm project, reusing the verification habits from the scoped
   Junie/Air tasks above; Junie and Air did not run this script, and we
   do not claim they did. The result hurt: a simple support gate
   (train n >= 12, then share) validates 65.9% versus Scout's 66.9%,
   capturing 96% of the +27.0pp gap over naive ranking, with the paired
   difference CI including 0. The predeclared guardrail fired: we
   narrowed the headline to "versus naive frequency ranking", moved the
   caveat next to the claim everywhere, and repositioned the product
   value as the auditable workflow (a median of 56 counted manual
   operations per matchup versus 2 user actions; operation counts, not
   measured time). Most AI-workflow stories show AI generating code
   faster. Ours also shows the workflow falsifying its own marketing
   claim — and publishing the narrower truth.

## What the numbers say

In a fixed-budget retrospective simulation - same 3 prep slots per
opponent x map matchup, 378 slots per policy - evidence-aware
ranking validated **66.9%** of reads on unseen series versus
**40.0%** for naive frequency (+27.0pp, 95% CI [22.0, 32.0]pp;
untested reads stay in the denominator). That measures selection
under a budget, not prediction accuracy or match outcomes. Nearby,
overall hold rates were close to the league baseline (61.8% vs
61.1%), and team-specific tendencies held far less often than
league-default ones (31.6% vs 79.7%), so difference alone never
earns a prep slot. A predeclared strong-baseline challenge (support-gated analyst,
65.9%) captures 96% of that gap; Scout's remaining +1.1pp has a CI
including 0, disclosed next to the headline. Retrospective audits,
not coach feedback - GRID
provides cast positions, not landing spots, and the product says so
everywhere.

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
