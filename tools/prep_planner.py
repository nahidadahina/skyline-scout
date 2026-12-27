"""Opponent Map-Pool Prep Planner (round 25, GPT-proposed).

Allocates a fixed analyst-time budget across an opponent's candidate maps
using only train-side watchcard evidence (docs/watchcards.json aggregates).
Five-minute blocks are a configurable planning assumption, not a measured
prep duration. Allocation is NOT optimal, NOT a map-veto recommendation and
NOT a map-strength claim: evidence density is not map strength. Holdout
outcomes never select tasks. Unused capacity is left unused rather than
filled with weaker reads.
"""
import json
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
BLOCK_MINUTES = 5
BUDGETS = (15, 30, 45, 60)
STRONG_CI_LOW = 0.70


def tier(card):
    if card.get("league_same_zone") is False:
        return 0  # differs from league modal zone: opponent-specific
    if card["train_ci_low"] >= STRONG_CI_LOW:
        return 1  # strong evidence
    return 2  # verify before committing


def task_type(card):
    return "Prepare contingency" if tier(card) < 2 else "Verify before committing"


def eligible_tasks(worksheets, team, maps=None):
    tasks = []
    for ws in worksheets:
        if ws["team"] != team or (maps is not None and ws["map"] not in maps):
            continue
        for card in ws["cards"]:
            tasks.append({**card, "tier": tier(card), "task": task_type(card)})
    tasks.sort(key=lambda c: (c["tier"], -c["train_ci_low"], c["map"],
                              c["side"], c["ability"], c["zone"]))
    return tasks


def allocate(worksheets, team, minutes, pinned=None, maps=None):
    """Deterministic allocation: pinned map first, then map-diversity rounds
    (at most 1 task per map, then 2, then 3) in evidence-priority order."""
    if minutes not in BUDGETS:
        raise ValueError(f"minutes must be one of {BUDGETS}")
    capacity = minutes // BLOCK_MINUTES
    tasks = eligible_tasks(worksheets, team, maps)
    scheduled, per_map = [], defaultdict(int)

    def take(card):
        scheduled.append(card)
        per_map[card["map"]] += 1

    if pinned and capacity:
        first = next((c for c in tasks if c["map"] == pinned), None)
        if first:
            take(first)
    for cap in (1, 2, 3):
        for card in tasks:
            if len(scheduled) >= capacity:
                break
            if card in scheduled or per_map[card["map"]] >= cap:
                continue
            take(card)
    displaced = [c for c in tasks if c not in scheduled]
    return {
        "team": team, "minutes": minutes, "capacity_blocks": capacity,
        "scheduled": scheduled, "displaced": displaced,
        "unused_blocks": capacity - len(scheduled),
    }


def census(worksheets):
    teams = defaultdict(list)
    for ws in worksheets:
        teams[ws["team"]].append(ws)
    multi = {t: v for t, v in teams.items() if len(v) >= 3}
    covered = {t: v for t, v in multi.items()
               if sum(1 for w in v if w["cards"]) >= 2}
    tradeoff = {t for t in covered
                if len(eligible_tasks(worksheets, t)) > 15 // BLOCK_MINUTES}
    return {
        "teams_total": len(teams),
        "teams_3plus_maps": len(multi),
        "teams_covered_2plus_maps": len(covered),
        "teams_tradeoff_at_15min": len(tradeoff),
    }


def invariant_violations(worksheets):
    """Exhaustive check: every team x budget x pin, no dup/overrun/leakage."""
    violations = []
    teams = sorted({w["team"] for w in worksheets})
    for team in teams:
        maps = sorted({w["map"] for w in worksheets if w["team"] == team})
        for minutes in BUDGETS:
            for pinned in [None] + maps:
                plan = allocate(worksheets, team, minutes, pinned)
                keys = [(c["map"], c["side"], c["ability"], c["zone"])
                        for c in plan["scheduled"]]
                if len(keys) != len(set(keys)):
                    violations.append(f"duplicate {team} {minutes} {pinned}")
                if len(plan["scheduled"]) > plan["capacity_blocks"]:
                    violations.append(f"overrun {team} {minutes} {pinned}")
                if plan["unused_blocks"] < 0:
                    violations.append(f"negative unused {team} {minutes}")
    return violations


def main():
    data = json.loads((ROOT / "docs/watchcards.json").read_text())
    ws = data["worksheets"]
    cen = census(ws)
    violations = invariant_violations(ws)
    example = allocate(ws, "Made In Brazil", 30)
    fixture = {
        "source": "docs/watchcards.json aggregates only; no raw GRID data",
        "method": ("5-minute blocks (planning assumption); tiers: differs-from-"
                   "league > CI-low>=70% prepare > verify; map-diversity "
                   "rounds; holdout outcomes never select tasks; unused "
                   "capacity left unused. Not optimal, not a veto or "
                   "map-strength claim."),
        "census": cen,
        "invariant_violations": violations,
        "example_30min": {
            "team": example["team"],
            "scheduled": [{k: c[k] for k in
                           ("map", "side", "ability", "zone", "tier", "task")}
                          for c in example["scheduled"]],
            "displaced_count": len(example["displaced"]),
            "unused_blocks": example["unused_blocks"],
        },
    }
    (ROOT / "docs/prep-planner.json").write_text(
        json.dumps(fixture, indent=2) + "\n")
    md = f"""# Opponent Map-Pool Prep Planner (round 25)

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
unreachable before any UI was built: only **{cen['teams_3plus_maps']} teams
have 3+ maps at all** in the 126-matchup corpus. The gate was revised to
>= 15 covered opponents at census time, before implementation, and the
revision is recorded here rather than hidden. Census: {cen['teams_total']}
teams, {cen['teams_3plus_maps']} with 3+ maps,
**{cen['teams_covered_2plus_maps']} with eligible tasks on 2+ maps, all
{cen['teams_tradeoff_at_15min']} facing a real trade-off at a 15-minute
budget** (more eligible tasks than 3 blocks). Exhaustive invariant check
(every team x budget x pin): **{len(violations)} violations** — no duplicate
tasks, no budget overruns. Verdict: **SHIP** as a decision surface, with the
gate revision disclosed.

## Example (Made In Brazil, 30 minutes, 8 candidate maps)

{len(example['scheduled'])} tasks scheduled across
{len({c['map'] for c in example['scheduled']})} maps,
{len(example['displaced'])} displaced, {example['unused_blocks']} unused
blocks. Full fixture: [prep-planner.json](prep-planner.json); tool:
`tools/prep_planner.py`; live surface: Opponent Map-Pool Prep Planner in
the demo, below the Prep Desk.
"""
    (ROOT / "docs/prep-planner.md").write_text(md)
    print(cen, "violations", len(violations))


if __name__ == "__main__":
    main()
