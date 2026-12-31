# Reproduce the headline in one click (frozen-ledger scope)

Open this repository in PyCharm and run the shared configuration
**Reproduce Headline Results** (`.run/Reproduce Headline Results.run.xml`),
or from any terminal:

```bash
python3 tools/reproduce_headline.py
```

Zero dependencies, no network, no credentials. Exit code is 0 only if
every consistency check passes, so the run is a real gate, not a
screenshot.

## What it recomputes

From the committed aggregate ledgers only —
[`prep-budget.json`](prep-budget.json) (fixed-budget slot outcomes) and
[`paired-ledger.json`](paired-ledger.json) (per-slice paired
comparison) — the script re-derives and checks, count by count:

| Claim | Recomputed from | Published |
|---|---|---|
| Evidence yield, K=3 | 253 held / 378 slots | 66.9% |
| Naive-frequency yield, K=3 | 151 held / 378 slots = 39.947% (stored rate 0.3995) | 40.0% |
| Yield gain | (253 − 151) / 378 | **+27.0pp** |
| Slot accounting | +102 held = 75 fewer untested + 27 fewer collapsed | matches [`yield-decomposition.md`](yield-decomposition.md) |
| Paired ledger | wins/ties/losses across 126 slices; total +102 held slots cross-checked against the budget ledger | **78 / 44 / 4** |
| Shapley split | coverage 57.4% → 77.2%, held-among-tested 69.6% → 86.6%; each factor's change × the other's average | **+15.5pp coverage / +11.5pp conditional quality**, summing exactly to the gain |

Stored rates inside the JSON are also checked against the counts they
summarise, so a hand-edited headline or a stale ledger fails loudly
with the mismatching line named.

## Scope — what this does not claim

This is **aggregate-ledger reproduction, not raw-data reproduction**.
The GRID starter data is licensed: raw files and per-event extracts
are not in this repository and are not redistributed, so tendency
extraction, the chronological train/holdout split, and per-slice
ranking cannot be re-run from a fresh checkout. What anyone can verify
here is that the frozen, publicly distributable aggregate counts
reproduce the published arithmetic exactly and that the two ledgers
agree with each other. The upstream method is documented in
[`CORPUS.md`](CORPUS.md) and [`EVALUATION_PROTOCOL.md`](EVALUATION_PROTOCOL.md);
validated yield is selection under a prep budget, not prediction
accuracy, win rate, or coach adoption. Cast positions, not landing
spots; untested reads stay in the denominator (unknown, not failure).

中文说明：在 PyCharm 里点共享运行配置 **Reproduce Headline Results**
（或终端跑 `python3 tools/reproduce_headline.py`），即可从仓库内可公开
分发的冻结聚合账本复算 +27.0pp（66.9% vs 40.0%）、配对 78/44/4 与
Shapley 拆解 +15.5/+11.5pp，28 项一致性检查全过才退出码 0。范围仅限
聚合账本算术：GRID 原始数据受授权约束、不在仓库内分发，倾向提取、
训练/留出切分与逐切片排序不在此复跑，不冒充原始数据全流程复现。
