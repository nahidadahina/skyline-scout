# Narrative audit R21 — Gemini external review (2026-12-27)

Scope: read-only audit of `README.md`, `index.html` (hero + honesty box),
and the head of `DEVPOST_SUBMISSION.md`, after Devpost/YouTube landing
(v8-pro2 uploaded and swapped in, Air = Yes, 196 tests). No presentation
file was changed by this round; fixes below are proposals for the parent
agent to apply or reject.

Method: one external Gemini call via the oinkie relay
(`gemini-4-hydrogen`, work content only, 2,847 tokens). A first attempt
with `gemini-4-carbon` timed out at the helper's 120 s limit with no
result returned (billing unknown); the successful call used a leaner
prompt capped at ~1,800 Chinese characters. Competitor details were NOT
supplied to Gemini (repo holds only the first-tier name list in
`docs/cold-eval-rubric.md`), and it was instructed not to invent them.

## Verdict in one paragraph

Payoff-first is now true on all three surfaces at the title/first-line
level, and NO-SHIP disclosure reads as discipline, not failure — but
both are diluted by ordering: the honest-baseline wall and the two
NO-SHIP blocks sit *before* the judge's path to the product (README
30-second path, Devpost feature list), and `index.html` leads its stat
cards with 282 (the thing removed) instead of 66.9 vs 40.0 (the thing
gained). The cheapest wins are reordering and one stale-line cleanup,
not new content. Gemini scores: completeness 8.5/10, narrative
competitiveness 7.5/10. I concur, with index hero slightly higher
(7.0 vs Gemini's 6.5 — its subtitle *is* payoff-first).

## Findings by question

### A. Hero payoff-first?

- **README 7.5/10 (agree).** Title + payoff blockquote (66.9 vs 40.0,
  107–5, placebo p=0.0001) is genuinely first. Dilution: the same
  blockquote appends the JetBrains/196-tests engineering list, and the
  second paragraph is a ~30-line wall mixing 282/158, 61.8 vs 61.1,
  default confirmations, the adopted multi-feature model and its
  ablation negative result. A skimming judge hits the caveats before
  the product.
- **index.html 7.0/10 (Gemini 6.5).** H1 + subtitle lead with
  66.9 vs 40.0 across 817 series — payoff-first holds. But hero body
  order is 282 → 61.8 vs 61.1 → multi-feature → "The filter pays",
  and the first stat card is 282 do-not-act. Payoff is stated three
  times (subtitle, filter-pays line, stat card) yet visually ranked
  behind the rejection count. The 7-different-callout second card is
  the least judge-legible number on the page.
- **Devpost 8.0/10 (agree).** Tagline = three slots; What-it-does
  bullet 1 = payoff, bullet 2 = do-not-act audit. Cleanest causal
  chain of the three. Inspiration paragraph before it is framing, not
  dilution.

### B. Does NO-SHIP placement backfire?

Content: no. Predeclared gates + not-retuned + suppressed is the
strongest credibility signal in the entry and matches the placebo
discipline. Placement: mildly, on two surfaces.

- **README:** two full NO-SHIP paragraphs (~10 lines each) sit before
  the JetBrains line and the 30-second judge path. Move the path up;
  the NO-SHIP blocks can stay full-length after it.
- **Devpost:** the two NO-SHIP bullets interrupt the feature list
  (between prep-backtest and operator profiler). Moving them to a
  closing "tested and held back" pair preserves disclosure and
  restores feature continuity.
- **index.html:** honesty-box placement at the bottom is right, but it
  discloses only Opening Handoff Cards; Opponent Utility Clock is
  absent. Cross-surface inconsistency is the one place a careful
  judge could read selective disclosure. Add two lines.
- Attribution watch: "GPT-proposed" appears on the multi-feature model
  and both NO-SHIP items. Honest and required, but three external-
  proposal credits in the top half can make the entry read as
  reviewer-driven. Mitigation is ordering (own payoff first — already
  true), not removing credit.

### C. Judge 60-second simulation (Gemini, endorsed with one correction)

- 0–10 s: grabs three slots, 66.9 vs 40.0, 107–5. On index, "not a
  win-rate promise" + 282 first card can misframe it as a statistics
  study rather than a prep tool.
- 10–30 s: grabs 282 collapsed / do-not-act. README's dense second
  paragraph risks the misread "61.8 vs 61.1 = barely beats league =
  no value" — the exact inversion of the argument (the value is in
  *which* reads survive, proven by 66.9 vs 40.0, not in the base rate).
- 30–60 s: grabs the gating discipline; on README/Devpost must cross
  negative results to reach features/judge path.
- One-line retell: "A VALORANT scouting tool that statistically
  filters fake habits and compresses each opponent/map into three
  prep slots that survive unseen series." Value is graspable in 60 s;
  the failure mode is misranking (rigor remembered, product forgotten),
  not incomprehension.

Correction to Gemini: it wrote "282 habits that looked strong in
training"; the true figure is 158 of the 282 (≥70% train share). Its
conclusion is unaffected, but do not quote that line.

### D. Narrative gap vs first tier (Cirrus / First Read / Setpiece /
Utility Fingerprint / SHIFT / Strata9)

High uncertainty: only names are on record, no verified competitor
content was audited. At the archetype level Gemini's read is plausible
and I endorse the framing, not the per-name mapping: rival names
promise an offensive deliverable (a read, a setpiece, a fingerprint),
while Skyline's audit/falsification narrative ("what not to prep") is
genuinely differentiated but currently *arranged* defensively —
boundary statements precede the usable artefact. The missing element
is one concrete coach-use picture attached to the three slots
(watchcard → matchday call), which the repo already has
(`docs/watchcards.md`, coach brief example) but the hero never shows.
Do not treat the name-by-name competitor characterisation as evidence.

### E. Top fixes by cost/benefit (proposals only, none applied)

1. **README stale line (trivial, do first):** "Demo video v3 is linked
   from the Devpost submission; v8 … ready to upload and swap in"
   contradicts the landed v8-pro2. A judge who notices reads the whole
   entry as mid-transition. Replace with the current video state.
   (The `DEVPOST_SUBMISSION.md` QUEUED-EDIT header is an internal
   draft note, not judge-facing; updating it is bookkeeping, lower
   priority — but it now also misstates reality.)
2. **README:** move the 30-second judge path above the NO-SHIP blocks
   (ideally right after the payoff blockquote + live-demo link).
3. **index.html:** reorder stat cards to 66.9 vs 40.0 / 107–5 / 282 /
   817 / 7-callout; move "The filter pays" sentence to the top of the
   hero body. No copy changes needed.
4. **index.html honesty box:** add Utility Clock two-liner
   (75.8 vs 75.2, +0.61pp, CI includes 0, suppressed) for
   cross-surface consistency.
5. **Devpost:** relocate the two NO-SHIP bullets to close What-it-does
   as a "tested and held back" pair; optionally add one coach-use
   sentence after the payoff bullet, worded to match watchcard output
   exactly (no new claim).

Do not change: (1) 282 / 61.8 vs 61.1 / both NO-SHIP / "not a win-rate
promise" — this honesty stack is why 66.9 and p=0.0001 are believable;
(2) the three-slots title/tagline — the constraint is the memory hook.

## Adopt / reject judgement on Gemini's output

| Gemini point | Judgement |
|---|---|
| Payoff-first true but diluted by ordering/density | **Adopt** — verified against all three files |
| README 7.5 / Devpost 8.0 hero scores | **Adopt** |
| index 6.5 | **Adjust to 7.0** — subtitle is payoff-first; penalty is card/body order only |
| NO-SHIP backfires by placement, not content; move, never hide | **Adopt** |
| index missing Utility Clock = inconsistency risk | **Adopt** — verified: honesty box has handoff only |
| 60 s retell + misread risks | **Adopt**, except its "282 looked strong" slip (true: 158 of 282) |
| Competitor name→archetype mapping | **Reject as evidence** — names only; keep only the generic "offensive deliverable vs defensive arrangement" framing |
| Top-5 fixes incl. coach-use sentence | **Adopt 1–4 as-is; adopt 5 with wording guardrail** (must match actual watchcard output) |
| Completeness 8.5 / competitiveness 7.5 | **Adopt** as narrative-only scores, not award probability |

## Gemini raw output (gemini-4-hydrogen, verbatim)

> ### A. 三面 Hero Payoff 先行判定、稀释因素与评分
>
> * **README（7.5/10）**：标题直给“三槽位”，首段 blockquote 实现 payoff 先行（66.9%、107-5、placebo p=0.0001），但立刻被同框的工程清单（JetBrains 六 Junie+Air/196 测试）与**第二大段高密度负结果/基线（282/61.8vs61.1/消融负结果）**稀释；30 秒 judge path 被压到中段 NO-SHIP 之后，动线变成“先自证、再指路”。
> * **index（6.5/10）**：Hero 副标题虽有 66.9 vs 40 与 817 系列，但紧跟 `"not win-rate promise"` 踩了急刹车；正文顺序先讲 282、61.8、多特征，最后才出 `"The filter pays 66.9/107-5"`，且 5 张 stat 卡首卡放 `282`，视觉上把“筛掉废话”排在了“产生价值”前面。
> * **Devpost（8.0/10）**：三面中最利落。Tagline 同标题，What-it-does 第一条直接给 payoff、第二条接 do-not-act，因果最顺；稀释点在于后段两条 NO-SHIP 穿插在功能条之间，打断了产品能力连续性。
>
> ### B. NO-SHIP 放置反噬判定、三面建议与一致性
>
> 会反噬——问题不在内容本身，而在**位置抢占了“能做什么”和“怎么验证”的主干道**，容易让评委误判为半成品或信心不足。
>
> * **README**：两段完整 NO-SHIP 压在 30 秒 judge path 之前，明显错位。**建议**：保留全部事实，**移位至 judge path 之后**的独立“Falsification / NO-SHIP”小节，并将正文中段压缩为单句门控结论。
> * **index**：底部 Honesty box 位置合适，但**仅放 Handoff Cards 缺 Utility Clock，与另两面不一致**。评委交叉核对时会怀疑选择性披露。**建议**：在 Honesty box 补齐 Utility Clock（75.8 vs 75.2，+0.61pp CI 含 0 已抑制），两行并列，保持三面同源诚实。
> * **Devpost**：两条 NO-SHIP 夹在功能条中间，像能力清单里插播免责声明。**建议**：保留两项并**移至功能条末尾**，合并为独立的“Held Back (NO-SHIP)”收口段。
>
> ### C. 评委 60 秒阅读轨迹（抓到与误读）
>
> * **0–10 秒**：抓到“每图 3 个备战槽位、66.9% vs 40.0%、107 胜 5 负”；若先看 index，同时被 `"not win-rate promise"` 和首卡 `282` 绊住，易误读为“一个验证统计稳定性的研究实验，而非直接可用的备战工具”。
> * **10–30 秒**：抓到“282 个训练期看似强（≥70%）的习惯在未见比赛崩塌（do-not-act）”；若看 README，因第二段过密混入 61.8 vs 61.1、消融负结果及过期 `"video v3 linked"` 提示，易误读为“基线几乎没赢过联盟平均、项目还停在 v3/v8 交接期”。
> * **30–60 秒**：抓到“团队有严格的统计门控（Handoff/Utility Clock 被抑制）”；但在 README/Devpost 需跨过负结果才看到功能与 30 秒路径，可能误读为“3 槽位之外的功能大多没跑通”。
> * **60 秒后评委复述**：“一个用统计筛掉假习惯、把对手每图浓缩成 3 个抗未见比赛备战槽位的 VALORANT 侦察工具，严谨克制。”
>
> ### D. 与竞品叙事原型差距（仅基于命名，标注高度不确定性）
>
> * **不确定性声明**：竞品（Cirrus / First Read / Setpiece / Utility Fingerprint / SHIFT / Strata9）仅有名单无细节，以下仅就**命名映射的叙事原型**做比对，存在高不确定性。
> * **叙事原型对比**：`First Read`（开局速读）、`Setpiece`（可直接照抄的战术定式）、`Utility Fingerprint`（具象道具画像）、`Cirrus/SHIFT/Strata9`（宏观态势分层）在原型上都属于**“进攻性交付叙事”**——命名即承诺赛场可用动作。
> * **差异化还是防御性**：Skyline Scout 的审计/证伪叙事**本质是稀缺差异化**（在体育/电竞分析普遍过拟合的痛点上建立可信筛选），但**当前排版呈防御性**——把边界声明、61.8 基线和 NO-SHIP 摆在 payoff 之前，显得像在预先辩护。
> * **缺什么**：缺**“从筛掉假习惯到赛场可执行决策”的具象画面**——评委看到了 66.9% 和 p=0.0001，但还缺一句画面感强的说明：教练拿到这 3 个槽位后，赛前具体怎么用。
>
> ### E. Top 5 高性价比修改 + 2 条不要改
>
> **Top 5 修改（按性价比）：**
> 1. **README（清理+调序）**：删 `"video v3 linked, v8 ready to upload"` 改为现行 `v8-pro2`，将 30 秒 judge path 提到第二大段之前。*收益*：立消版本混乱疑虑，直通体验；*风险*：极低。
> 2. **index（正文与首卡重排）**：正文先写 `"The filter pays: 66.9% vs 40.0% (+27pp), 107-5 across 195 slot swaps"` 再讲 282 崩塌；5 stat 卡首卡放 `66.9% vs 40%`。*收益*：10 秒内先锚定收益；*风险*：微调前端顺序。
> 3. **index（补齐 Honesty box）**：在底部 Honesty box 补上 Utility Clock（75.8 vs 75.2，+0.61pp CI 含 0 已抑制）。*收益*：消除三面口径不一的审慎风险；*风险*：底部多两行字。
> 4. **Devpost（剥离穿插 NO-SHIP）**：把功能条中间的两条 NO-SHIP 移至功能条末尾独立小节。*收益*：恢复产品能力叙述的连贯性；*风险*：无。
> 5. **README（补 1 句槽位落地画面）**：在 payoff 后补一句贴合真实输出的说明，例如：`"Each slot pairs a cross-match validated opponent habit with its matchday prep callout."` *收益*：拉齐与“Setpiece/First Read”类原型的战术直觉感；*风险*：措辞须严格匹配实际输出，不可超卖。
>
> **2 条不要改：**
> 1. **不要删改或弱化 282 崩塌、61.8vs61.1、两条 NO-SHIP 与 `"not win-rate promise"`**：这是区分真验证与过拟合看板的核心护城河，真实门控正是 196 测试与 placebo p=0.0001 可信的根基。
> 2. **不要改“每对手每图 3 个备战槽位”的核心标题**：3 槽位克制且符合赛前认知上限，比“全量面板”更有记忆点。
>
> ### F. 完整度与竞争力评分
>
> * **完整度：8.5/10**——196 测试、817 系列、placebo 检验、外部多特征对比与双 NO-SHIP 门控全链路扎实，仅差过期视频提示清理与 index 口径对齐。
> * **竞争力：7.5/10**——证伪纪律在黑客松极其稀缺，只需把“先防御自证、再给收益”翻转为“先给收益与战术画面、再亮诚实底线”，竞争力会显著抬升。
