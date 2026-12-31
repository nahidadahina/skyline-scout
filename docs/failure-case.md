# Failure case — when evidence ranking loses to naive frequency

Selection rule (declared in `tools/team_specific_contribution.py`
before running, applied mechanically): among the 4 paired-ledger
negative slices (Scout held < naive held at K=3, out of 126 slices;
78 wins / 44 ties / 4 losses overall), take the largest
naive-minus-Scout held gap; tie-break by more Scout collapsed picks,
then fewer naive collapsed picks, then team A–Z, then map A–Z. The
four negative gaps are 2, 1, 1, 1 held slots. This selects
**Leviatan on Ascent** — the worst-gap case, shown to expose how the
ranking can fail, not as a typical slice. Facts are reproduced by
`tools/team_specific_contribution.py` into `docs/failure-case.json`;
aggregates only, cast origin (not landing spot), 3x3 sectors.

## The two briefs (same 3 slots, same 10 candidates)

Scout evidence ranking (train Wilson CI low): **1 held / 0 collapsed /
2 untested**

| Pick | Train | Wilson CI low | Holdout | Verdict |
|---|---|---:|---|---|
| attack shear, Sector A2 | 41/50 (82%) | 69% | 0 casts | untested |
| attack trapwire, Sector A2 | 6/6 (100%) | 61% | 27/38 (71%) | held |
| defense sonic-sensor, Sector C2 | 42/58 (72%) | 60% | 0 casts | untested |

Naive frequency ranking (train share): **3 held / 0 collapsed /
0 untested**

| Pick | Train | Wilson CI low | Holdout | Verdict |
|---|---|---:|---|---|
| attack trapwire, Sector A2 | 6/6 (100%) | 61% | 27/38 (71%) | held |
| attack cyber-cage, Sector A2 | 3/3 (100%) | 44% | 19/32 (59%) | held |
| attack spycam, Sector A2 | 3/3 (100%) | 44% | 23/26 (88%) | held |

## What the system got wrong

Scout did not pick tendencies that collapsed — it picked two
well-supported tendencies that **never occurred in the holdout at
all**. Attack shear (41/50 in train) and defense sonic-sensor
(42/58) were cast zero times in the holdout series, so both slots
scored untested and still counted in the yield denominator. The
aggregate ledger cannot say why (agent composition, ability usage,
or series mix are all consistent with a zero holdout sample, and
none is asserted here).

That exposes a real boundary of the ranking, not a tuning bug:
Wilson CI low measures uncertainty about the cast-origin share
**conditional on the ability being cast**. It says nothing about
whether the ability will be played in the next series. A high-support
read can therefore be statistically solid and practically absent.
Note also that both failed picks clear the evidence bar
(CI low >= 50%, n >= 12), so the abstention variant would not have
saved this brief either — abstention guards against thin evidence,
not against occurrence risk.

## Why naive won here

Naive spent its slots on two perfect-but-thin 3/3 reads
(cyber-cage, spycam) that Scout's CI ranking pushed below the cut.
Thin does not mean false: both were league-default-zone reads, and
both persisted strongly in holdout (19/32 and 23/26). In this slice
the league-consistent base rate beat the support penalty. That is
partly luck — across all 126 slices naive's thin picks are exactly
what produces its 161 untested and 66 collapsed slots — but it is
instructive luck: when a thin read agrees with the league default,
demoting it purely for sample size can cost a real, recurring habit.

## How a user should limit reliance

- **Check occurrence before spending a slot.** If the agent/ability
  behind a top read has not appeared in the opponent's recent series
  on this map, treat the read as conditional ("if they run it")
  rather than a prep-first commitment, however high its CI low is.
- **Read untested as unknown, not as refuted.** These two picks were
  not shown wrong; they were shown absent. The cost is opportunity
  cost — two of three slots bought no verifiable information.
- **Keep one hedge slot honest.** When the top reads concentrate on
  abilities whose presence is composition-dependent, a
  league-default read with thinner support can be the safer third
  slot. This is user guidance from one disclosed failure, not a
  validated rule, and no threshold was changed because of this case.
- **Verify in VOD.** Cast origin is not the landing spot, and this
  case is a reminder to confirm the ability is still in the
  opponent's current setup before building an anti-strat around it.

## What this case does not show

One worst-gap slice does not reverse the aggregate (78/44/4 paired
slices; 253 vs 151 held of 378), and it does not show naive ranking
is better in general — the strong-baseline challenge
(`docs/strong-baseline-challenge.md`) is the right place to judge
how much of Scout's edge survives a support-aware analyst. What it
shows is a named failure mode — occurrence risk — that the yield
number alone hides. Validated yield is not win rate or coach
adoption.

## README folded-section draft (paste-ready; README not edited here)

<details>
<summary>A disclosed failure case: Leviatan on Ascent</summary>

Evidence ranking does not always win. In 4 of 126 matchups it
validated fewer reads than naive frequency ranking; the worst case
(by a predeclared selection rule) is Leviatan on Ascent. Scout spent
two of three slots on well-supported reads — attack shear (train
41/50) and defense sonic-sensor (42/58) — that were never cast in
the holdout series, so both scored untested: 1/3 held. Naive
frequency ranking instead kept two thin 3/3 league-default reads
(cyber-cage, spycam) that persisted (19/32, 23/26): 3/3 held. The
lesson is a boundary of the method: Wilson CI low measures share
uncertainty conditional on an ability being cast, not whether it
will be played. Check recent agent/ability usage before spending a
prep slot, and read untested as unknown, not refuted. Full audit:
`docs/failure-case.md`. Validated yield is not a win rate.

</details>
