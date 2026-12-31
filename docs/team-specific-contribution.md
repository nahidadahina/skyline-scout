# Team-specific net-contribution audit — what the final 3 slots contain

Predeclared before running (full rules in the docstring of `tools/team_specific_contribution.py`). This is **not** the distinctiveness audit: that measures candidate-level held rates over all 1,260 tendencies (league-default 349/438 = 79.7% vs team-specific 66/209 = 31.6% among tested). This audit measures the final K=3 selections themselves — 378 allocated slots per policy over 126 slices — and where the +102 net held slots versus naive frequency ranking sit by cohort. Cohort = league_same_zone (False team-specific / True league-default / None league-unknown, never merged).

**Label-availability boundary (read first):** in the frozen aggregate, league fields are populated only when a tendency has a holdout sample, so every labelled pick is holdout-tested by construction and every untested pick falls in league-unknown. The labelled team-specific share of all 378 slots is therefore a retrospective floor, not a pre-freeze observable composition; the tested-picks denominator is given alongside. This is slot accounting, not causal attribution.

## Scout K=3 slots by cohort (denominator 378 allocated)

| Cohort | Selected | Share of 378 | Held | Collapsed | Untested | Held among tested | Yield contribution | Share of Scout held | Share of tested picks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Team-specific (different zone) | 31 | 8.2% | 17 | 14 | 0 | 54.8% (17/31) | 4.5pp | 6.7% | 10.6% |
| League-default (same zone) | 235 | 62.2% | 216 | 19 | 0 | 91.9% (216/235) | 57.1pp | 85.4% | 80.5% |
| League-unknown (incl. all untested) | 112 | 29.6% | 20 | 6 | 86 | 76.9% (20/26) | 5.3pp | 7.9% | 8.9% |

## Naive K=3 slots by cohort (same denominator)

| Cohort | Selected | Share of 378 | Held | Collapsed | Untested | Held among tested | Yield contribution |
|---|---:|---:|---:|---:|---:|---:|---:|
| Team-specific (different zone) | 50 | 13.2% | 11 | 39 | 0 | 22.0% (11/50) | 2.9pp |
| League-default (same zone) | 142 | 37.6% | 126 | 16 | 0 | 88.7% (126/142) | 33.3pp |
| League-unknown (incl. all untested) | 186 | 49.2% | 14 | 11 | 161 | 56.0% (14/25) | 3.7pp |

## Net contribution vs naive, by cohort (sums to +102 by identity)

| Cohort | Selected diff | Held diff (slots) | Yield diff | Share of +102 net |
|---|---:|---:|---:|---:|
| Team-specific (different zone) | -19 | +6 | +1.59pp | 5.9% |
| League-default (same zone) | +93 | +90 | +23.81pp | 88.2% |
| League-unknown (incl. all untested) | -74 | +6 | +1.59pp | 5.9% |

Candidate-pool base rates (1,260): team-specific 209, league-default 438, league-unknown 613. Scout's labelled team-specific picks appear in 25/126 slices; of those 31 picks, 17 are evidence-qualified (Wilson CI low >= 50%, n >= 12), of which 11 held and 6 collapsed.

## Honest reading

Opponent-specific reads are a small, fragile part of the final brief, not its engine. Only 31/378 Scout slots (8.2%; 10.6% of tested picks) are labelled team-specific, contributing 17 held reads (4.5pp of the 66.9% yield, 6.7% of Scout's held reads), and their net contribution versus naive is +6 of the +102 net held slots (5.9%). The bulk of the gain sits in league-default slots (+90 of +102; league-unknown +6) — i.e. in choosing verifiable, mostly league-consistent reads and avoiding untested ones — which is exactly why the product labels different-zone reads as verify-in-VOD fragility warnings instead of prep-first recommendations. Anyone buying Scout for opponent-specific secrets is buying the wrong thing; what it sells is disciplined allocation of three prep slots.

## Paste-ready wording (for the copy pack; not yet pasted)

> How much of Scout's brief is actually opponent-specific? Less than the pitch suggests, and we measured it. Of the 378 prep slots in the K=3 backtest (126 matchups x 3), only 31 (8.2%) are labelled team-specific — a different modal cast-origin zone from other teams — contributing 17 validated reads (6.7% of Scout's 253 held) and +6 of the +102 net held slots versus naive frequency ranking; +90 of the +102 sits in league-default slots. The gain mostly comes from league-consistent reads: choosing verifiable tendencies and not wasting slots on untested ones. (Cohort labels are retrospective — league fields exist only for holdout-tested tendencies in the frozen aggregate — so the team-specific share of all slots is a floor; among tested picks it is 10.6%.) Different-zone reads are therefore shipped as fragility warnings to verify in VOD, not as prep-first secrets. Validated yield is not a win rate.

中文对照：Scout 的简报里真正属于对手特异性的部分有多少？比宣传口径少，而且我们测了。K=3 回测的 378 个备战槽（126 场 x 3）中，只有 31 个（8.2%）被标为对手特异性（与其它队伍不同的模态施放起源区），贡献 17 条已验证读（占 Scout 253 条 held 的 6.7%），相对朴素频率排序的 +102 净 held 槽中占 +6。其余增益来自联盟一致与联盟未知读：选可验证的倾向、不把槽位浪费在未测试读上。（队列标签是事后的——冻结聚合中联赛字段只存在于有留出样本的倾向——所以对手特异性占全部槽位的比例是下限；占已测试入选的比例为 10.6%。）因此不同区读在产品里是「先看录像核实」的脆弱性警告，不是优先备战的秘密。验证收益不是胜率。

## Caveats

- Retrospective slot accounting on a reused holdout with a post-hoc cohort label; not causal attribution.
- Different modal cast-origin zone is not tactical uniqueness, intent, landing spot, or coaching value.
- Validated yield is not win rate or coach adoption.
- Untested stays in the 378 denominator; unknown, not failure.
