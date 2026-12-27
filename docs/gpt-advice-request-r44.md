你是黑客松评审与产品策略顾问。请基于下面全部事实，给出如何提高【竞争力】和【Bonus】的具体建议。不要泛泛而谈，不要重复我们已做过/已证伪的事，不要建议造假。

## 背景与规则
- Devpost Cloud9 x JetBrains 黑客松，Category 1 VALORANT 战术侦察，截止 2027-01-13 03:00 北京时间，截止前可编辑。
- 现金 $25,000、7 名额：3 类别各 Best $6,000 + Runner-up $2,000，另 Best AI-Powered Workflow Story $1,000。
- 官方五项等权：JetBrains 技术实现、Design、Impact、Idea、Presentation；并列先比 JetBrains 技术实现。Bonus 只看 JetBrains IDE/Junie/Air 使用是否清晰完整。
- 裁判可只看文案、图片、视频，不保证运行项目。
- 硬约束：零成本、不绑卡不充值、不上传聊天记录、不造假教练反馈/落点/VOD；GRID 数据仅黑客松期间构建、禁止再分发、数据文件及衍生提取不入仓，聚合结果/图表/截图可提交；技能释放位置非落点，须诚实标注。用户接下来几天上课没空，账号类手动步骤攒成一次；评分按“Devpost 文案已粘、画廊已上传”口径，不扣呈现债。真实教练反馈用户已排除去争取，AI 模拟教练已做且显著标注 simulated、不能冒充。

## 当前冷评（固定 rubric 五模型，假定文案已粘）
演进：r21 8.76/8.04/8.80；r26 9.02/8.24/8.94；r30 9.12/8.32/8.98；r31 9.10/8.32/9.00；r32 9.28/8.32/8.96；r36 9.02/8.26/8.94；r40 9.06/8.24/8.90；r43 9.04/8.08/8.92；r44 8.76/8.00/8.88（完整度/竞争力/Bonus，<0.3 算噪声）。
保守获奖线估：竞争力 8.6–8.8、Bonus 8.7+。Bonus 在线上，竞争力差约 0.6–0.8。用户要求两个都重点拉。
五模型一致扣分：无真实教练反馈、cast/aim 非落点、聚合/插值回放非逐帧真实回合、无 VOD 直达、held 61.8% vs league 61.1%、战术产出薄于第一梯队；R43 distinctiveness（team-specific held 31.6% vs league-default 79.7%）被评审当拖累。

## 作品 Skyline Scout 已做的一切
- 零依赖 Python 服务器 + 原生 JS 仪表盘，GitHub Pages live demo，公开仓 MIT，335/335 测试。
- 合成数据 1,402 条明确标注；GRID 全量 817/817 series、1,342,453 utility casts、17,044 Operator engagements、2,054 games、40,769 rounds、160 teams、13 maps。真实地图 3×3 中性扇区 + super-region/callout 校准，合成与真实明确区分。
- 留出验证：126 个 ≥8 series 切片、1,260 冻结倾向：457 held / 282 collapsed / 521 untested；有样本 held 61.8%、cast 加权 65.6%；league 基线 61.1%/64.4%。行动分级 act 190 / watch 267 / do-not-act 282 / no-evidence 521；act 同区 173、异区 3、无基线 14；282 do-not-act 中 158 条训练期 ≥70% share。
- callout 分箱：sector 异区 3、callout 异区 7、super-region 异区 8；叙事 callout sharpen where、sector judge whether。
- 多特征模型：136,546 holdout casts，收缩模型 vs league 条件 log-loss -2.251%（CI 1.984–2.535），top1 38.8 vs 37.5；team 条件回退更好 0.48% 已披露；economy/prev_round/player 消融全变差诚实报告。
- 教练决策模拟：朴素 prep 浪费 158 槽精度 66.2%，证据栏浪费 31 精度 88.1%（非教练反馈已标注）。固定预算：3 槽 validated yield 66.9 vs 40.0（+27pp CI 22–32），K=5 55.6 vs 38.6；watchcards 311，84/126 对局三条合格 reads，5 对局留白。换位审计 107W5L83平；placebo 10,000 次 p=0.0001；稳定性审计；每图备战清单 10 图。
- 产品面：道具热力图、证据倾向卡、Operator 画像、per-player 画像、证据门槛反制、自侦察、战术简报、跨队对比、筛选、CSV 强校验、教练导出、回合回放双模式（2s-bin 聚合标注+本地真实回合 gitignored）、Interactive Opponent Prep Desk（126 对手×地图、深链、五问卡、Copy/Print）、Counterplay Board（Observe/Verify/Discuss/Abandon + 手动 Monitor/Prepare/Pass）、Map-Pool Prep Planner（预算/取舍/议程）、Blind Prep Challenge（3 轮种子深链）、AI 模拟教练面板（标注 simulated，信任 5.5–6/10）、callout 命名 311/311 + 代表/反例回合引用（evidence reference 非 VOD）、中性示意布局、Aim 投影验证 SHIP（log-loss -16.45%，top1 +8.5pp，投影扇区非落点）、Operator 经济画像 SHIP（log-loss +3.51%，engagements 非购买）、60fps 插值回放原型（标注 interpolated aggregate）、SSE 实时事件流（1000 事件 10 重连零缺口，本地功能）、aim 距离扫掠、首屏叙事重构（38 词 hero、三步工作流、差异化表）、视频 v9 141 秒专业英文旁白已上传换链、画廊 8 张图、证据索引 E1–E33、CI 模板（live 路径被 GitHub App 403 拦截未激活）。
- 诚实 NO-SHIP 已披露：Opening Handoff、Utility Clock、Recency、Early Utility Load、序列倾向（数据伪影）、per-player aim fingerprint（+2.19% 未过 5% 门）、校准置信（ECE 33.2pp）、distinctiveness audit（league-default 79.7 vs team-specific 31.6）、default-aware ranking（69.0 未过 72 门）。SHIP 的后续：反事实备战、稳定性压力、证据审计、校准分箱、弃权前沿、可复现清单。
- JetBrains/Bonus：PyCharm Community formatter 全量格式化、.idea/、inspection 报告、.junie/guidelines.md、.run/ 三配置、.http 请求文件本地验证；Junie 六轮真实任务；JetBrains Air 两任务均建 PR 并合并（PR #1 Operator 审查、PR #2 收缩排序）；All Products Pack + AI Ultimate 已兑换；Bonus 故事已发 Dev.to《We let AI set the ship gate — and honoured four NO-SHIPs》并填入 Devpost；Junie/Air/Bonus 均 Yes。Junie CLI 第七轮因凭据无法供 CLI 未跑成，未假跑。
- 竞品：第一梯队约 6 个（Cirrus、First Read、Setpiece、Utility Fingerprint、SHIFT、Strata9），争夺圈约 10 个；VECTRA 有 817/817、144 万 3D casts、Blender 沙盘、Operator 购买预测 AUC 0.9257；StrataVal 有 SVG CAD 战术台；C9 Sightline 有 3D aim-ray/弹道投影/经济分层；SiteSight、TacVector 有 aim 与 buy tier。公开页未发现竞品有真实教练反馈；落点全场无人有真落点。
- 待用户一次性落地（评分假定已做）：粘文案包 v2（测试数同步 335）、上传画廊 06–08、Save→Submit；CI 需手动建文件或给 App workflow 权限。

## 请你回答
1. 竞争力从 8.00 拉向 8.6+：还剩哪些真实杠杆？按预期增益/成本/风险排序，给每项预声明验证门和失败判据。区分“裁判只看文案图片视频时能感知”与“只有跑代码才感知”。
2. Bonus 8.88 如何守住并拉高：JetBrains/Junie/Air 叙事与证据还缺什么？哪些是真使用、哪些只是配置堆砌会被看穿？
3. 我们是否在自伤：NO-SHIP/负结果披露、61.8 vs 61.1、distinctiveness 31.6 vs 79.7 的呈现方式是否该改？如何在不造假前提下重构叙事重心？
4. 明确说哪些事不要再做（边际为负/稀释焦点），以及若只剩 3 天、只剩用户一次 10 分钟操作，分别优先做什么。
5. 给一个可执行的未来几天排期（每 40 分钟一轮自动推进 + 主动连续推进），并估计每项对竞争力/Bonus 的增益区间与置信度，不要承诺分数。
用中文回答，具体、可执行。
