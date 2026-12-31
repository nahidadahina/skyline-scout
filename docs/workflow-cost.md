# Workflow-cost对照 — manual support-rule path vs Scout Prep Desk

Predeclared protocol in `tools/workflow_cost.py` (written before running,
reported either way): all 126 opponent x map matchups, identical
deliverable (3-slot prep sheet, 10 fields per filled slot, honest blanks,
evidence bar train n >= 12 and Wilson CI low >= 50%), same input
aggregates. Manual path = support-aware analyst (n>=12 gate, then share)
with spreadsheet + committed aggregate files, completing every field by
hand. Scout path = open deep link, Copy prep sheet. **Operation counts
only — no human time was measured and no minutes-saved claim is made.**

| Path | Ops/matchup median | Mean | Range | Total (126) | Filled slots |
|---|---:|---:|---:|---:|---:|
| Manual support-rule + basic tools | 56 | 48.99 | 14–58 | 6173 | 311 |
| Scout Prep Desk | 2 | 2 | 2–2 | 252 | 311 |

Median operation-count ratio: **28.0x** fewer counted
operations on the Scout path, under the stated counting convention
(a manual lookup counts once regardless of table size, which favours the
manual path; sorting and search friction are not counted at all).

Field completeness (Scout export, measured from shipped watchcards +
callout-evidence join): 3110/3110 fields present;
56 cards carry an explicit "no counterexample in train data"
null instead of a counterexample reference (disclosed, not omitted).
The manual path can reach the same completeness — that is the point of
the count: completeness is bought with per-slot transcriptions, joins
and Wilson computations that Scout precomputes once.

Selection agreement: 301 slots are picked by both paths
(manual 311, Scout 311); the rules differ
(support-gated share vs Wilson ranking with non-redundancy), so the
sheets are not identical — workflow cost is compared at equal
deliverable spec, not equal picks. Yield quality of the two rules is
measured separately in docs/strong-baseline-challenge.md (65.9% vs
66.9%, CI includes 0); this audit measures delivery cost, not quality.

## Honest reading

The strong-baseline result says the *ranking insight* is mostly support
gating. This audit quantifies what remains: turning that insight into a
complete, checkable prep sheet by hand costs a median of
56 counted operations per matchup (inspections, Wilson
computations, transcriptions, evidence joins, template writes), versus
2 user actions in Scout. That is a workflow claim, not an algorithm
claim, and it is not a time-saved measurement: no analyst was timed,
operation counts are a convention, and Scout's one-time precompute/build
cost is excluded just as analyst training is.

## Paste-ready wording (for the copy pack; not yet pasted)

> Workflow-cost audit (predeclared, all 126 matchups, identical
> deliverable): producing a complete 3-slot prep sheet by hand with the
> support rule and basic tools takes a median of 56 counted
> operations per matchup (candidate inspections, Wilson computations,
> field transcriptions, evidence joins); the Scout Prep Desk delivers
> the same spec sheet in 2 user actions (open deep link, copy export),
> with 3110/3110 export fields present and
> counterexample nulls explicit. Operation counts under a stated
> convention — not measured human time, not minutes saved
> (docs/workflow-cost.md).

中文对照：工作流成本审计（预声明、全部 126 对局、同一交付规格）：用支持度规则加基础工具手工做出一份完整的三槽备战单，每对局中位数 56 个计数操作（候选检查、Wilson 计算、字段转录、证据关联）；Scout Prep Desk 用 2 个用户动作（打开深链、复制导出）交付同规格备战单，导出字段 3110/3110 齐全，反例为空时显式标注。这是既定计数口径下的操作数——不是实测真人时间，不是节省分钟数。

## Caveats

- Counting convention, not a timed user study; no coach/analyst timing.
- Manual lookup = 1 regardless of table size (favours manual); no
  sorting/search/error-correction cost counted.
- Scout excludes one-time build/precompute; manual excludes training.
- Cast origin, not landing spot; aggregates only, no raw GRID data.
