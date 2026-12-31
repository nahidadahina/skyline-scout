# Agent Maintenance Contract（后续工程沉淀，2026-12-31 新增）

明确标注：本契约是交付后沉淀，**不倒推**声称此前 Junie 六轮/Air 两任务使用过它。
它把 `.junie/guidelines.md` 的散文约束变成机器可检查的边界，供后续编码代理使用。

## 禁止修改（统计管线冻结）
- `analysis.py` 的阈值、排序、Wilson 区间与证据门槛逻辑
- 冻结账本与聚合 JSON（docs/*.json 中的 headline 数字）
- 不得把 cast/aim 写成落点，不得把 +27pp 写成胜率/准确率

## 允许扩展
- `docs/` 新文档、`tools/` 只读检查脚本、画廊图片
- 前端默认视图参数（不改计算逻辑）

## 提交前必须满足
1. 全量测试通过（342 基线，新增如实报告）
2. `python3 tools/check_docs.py` 通过
3. `python3 tools/check_contract.py` 通过（本契约检查）
4. 零第三方依赖、无密钥、无 GRID 原始数据入仓

检查脚本：`tools/check_contract.py`，只读，不改任何文件。
