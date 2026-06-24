---
name: local-commerce-diagnosis
description: Use when 本地生活/到店商家需要诊断 GMV 下滑、核销率低、退款升高、广告成本变高、达人没效果、素材疲劳、搜索词不转化、门店承接差、差评投诉、unknown 来源过高和经营问题根因。
---

# 本地生活经营诊断

## 定位

用于把一个明确症状拆成原因树、证据等级、验证动作和修复动作。它不是日报，也不是完整经营分析；如果用户还没给出症状，先帮助定义症状。

默认 human-in-the-loop：只输出诊断假设和验证方案，不自动修复、不自动改预算、不自动联系客户或达人。

## 快速参考

| 任务 | 先做什么 | 读取/调用 |
| --- | --- | --- |
| 用户只说“有问题” | 先定义症状 | `references/diagnosis-trees.md` |
| 用户给症状关键词 | 先选问题树 | `assets/scripts/pick_diagnosis_tree.py` |
| 用户给问题登记表 | 参考字段 | `references/examples/diagnosis-intake-template.csv` |
| 症状是来源不清 | 调用归因 skill | `local-commerce-attribution-desk` |
| 症状是 GMV/利润 | 调用经营分析 skill | `local-commerce-business-analysis` |

## 调用格式

```bash
python .codex/skills/local-commerce-diagnosis/assets/scripts/pick_diagnosis_tree.py "GMV 下滑"
```

## 诊断流程

1. 定义症状：指标、门店、项目、平台、时间段、变化幅度。
2. 找变化点：流量、转化、客单、核销、退款、成本、产能、评价。
3. 建原因树：平台、达人、素材、价格、门店、竞品、季节/天气、数据缺口。
4. 分证据等级：确定原因、可能原因、待验证原因。
5. 给动作：止血动作、验证动作、长期修复动作。

## 输出结构

| 问题 | 证据 | 可能原因 | 验证动作 | 修复动作 | 负责人 |
| --- | --- | --- | --- | --- | --- |

补充说明必须包含：

```markdown
## 确定原因
## 可能原因
## 待验证原因
## 24 小时止血动作
## 7 天验证计划
## 需要补的数据
```

## 禁止事项

- 不把所有问题都归因到投放。
- 不在没有数据时给确定结论。
- 不忽略门店履约、评价、库存/产能。
- 不把“再多投预算”当默认答案。
- 不跳过验证动作。
