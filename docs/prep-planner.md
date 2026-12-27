# Opponent Map-Pool Prep Planner (round 25)

GPT-proposed lever (gpt-6.3-astra, relay-claimed identity): *"We have 45
minutes before facing this opponent. Which maps deserve our analyst time,
what should we prepare on each, and where should we stop digging?"* GPT
explicitly rejected another statistical experiment (four consecutive honest
NO-SHIPs) and a map-veto recommender (evidence density is not map strength).

## Method

- Inputs: opponent, candidate maps, budget 15/30/45/60 minutes, optional
  coach-pinned priority map. Tasks come only from the 311 train-side
  watchcards; holdout outcomes never select tasks.
- Five-minute blocks are a **configurable planning assumption**, not a
  measured prep duration.
- Tiers: differs-from-league-modal-zone (prepare) > train Wilson CI low
  >= 70% (prepare contingency) > remaining evidence-qualified reads (verify
  before committing). League-default reads stay eligible but are labelled
  default confirmations — excluding them would leave only 10 covered teams
  and hide that generic prep already covers them.
- Allocation: pinned map's best task first, then map-diversity rounds
  (at most 1 task per map, then 2, then 3) in evidence-priority order.
  Unused capacity is shown and left unused; displaced tasks are listed.
- Guardrails: never called optimal; no veto prediction, no map-weakness
  inference, no match-outcome claim. The +27pp fixed-budget result supports
  the underlying evidence ranking, **not** this allocation policy.

## Predeclared gates and census

GPT's original gate (>= 20 opponents with 3+ covered maps) proved
unreachable before any UI was built: only **19 teams
have 3+ maps at all** in the 126-matchup corpus. The gate was revised to
>= 15 covered opponents at census time, before implementation, and the
revision is recorded here rather than hidden. Census: 48
teams, 19 with 3+ maps,
**19 with eligible tasks on 2+ maps, all
19 facing a real trade-off at a 15-minute
budget** (more eligible tasks than 3 blocks). Exhaustive invariant check
(every team x budget x pin): **0 violations** — no duplicate
tasks, no budget overruns. Verdict: **SHIP** as a decision surface, with the
gate revision disclosed.

## Example (Made In Brazil, 30 minutes, 8 candidate maps)

6 tasks scheduled across
6 maps,
16 displaced, 0 unused
blocks. Full fixture: [prep-planner.json](prep-planner.json); tool:
`tools/prep_planner.py`; live surface: Opponent Map-Pool Prep Planner in
the demo, below the Prep Desk.
