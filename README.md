# Local Commerce Operating Skills

这个仓库存放面向本地生活/到店消费商家的经营分析研究文档和 Codex skills 草稿。当前不做完整 Web SaaS，先把商家在抖音、小红书、美团投流中的归因、复盘、诊断和行动建议沉淀成可复用 skill。

## 当前内容

- `docs/`：前期研究报告与文章草稿，包括电商 AI 经营模型层、竞品与市场调研、第三方公司进展整理。
- `.codex/skills/local-commerce-attribution-desk/`：当前主 skill，本地生活开环归因复盘台。
- `.codex/skills/_planned/`：后续 skill 预留位置。

## 当前 Skill：本地生活开环归因复盘台

这个 skill 面向餐饮、美业、亲子、摄影、健身、宠物、维修、到店服务等本地商家，重点解决一个现实问题：客户到底来自哪个平台、哪个投流计划、哪篇内容、哪个搜索关键词，最后又是在哪里下单、预约、到店、核销。

它默认承认本地生活很多交易不是闭环的：抖音、小红书、美团各自给一段后台数据，门店还要人工汇总电话、私信、预约、团购券、核销、退款和客户口述来源。skill 的核心原则是保留证据等级，不把推断写成确定事实。

主入口：

- `.codex/skills/local-commerce-attribution-desk/SKILL.md`
- `.codex/skills/local-commerce-attribution-desk/references/`
- `.codex/skills/local-commerce-attribution-desk/scripts/audit_attribution_inputs.py`
- `.codex/skills/local-commerce-attribution-desk/assets/manual-source-log-template.csv`

适用问题示例：

- 抖音、小红书、美团三个平台，哪个带来的有效到店更多？
- 客户到底是搜品牌来的，还是搜品类、商圈、痛点关键词来的？
- 小红书没有直接成交，但是否影响了美团搜索和到店？
- 美团核销高，是不是说明所有客户都来自美团？
- 哪些归因能确定，哪些只是推断，下一步要补什么数据？

## 后续预留方向

- `creator-outreach/`：达人建联、达人筛选、合作判断。
- `business-analysis/`：经营分析、利润口径、门店/项目表现。
- `creative-materials/`：素材创意、内容角度、投放素材复盘。
- `inspection/`：日常巡检、异常监控、平台数据检查。
- `review/`：周报/月报/活动复盘。
- `diagnosis/`：问题诊断、原因假设、行动建议。

这些目录目前只是位置，不放半成品 `SKILL.md`，避免未来被误当成可用 skill。
