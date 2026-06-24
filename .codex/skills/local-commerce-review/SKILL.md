---
name: local-commerce-review
description: Use when 本地生活/到店商家需要做周报、月报、活动复盘、达人合作复盘、素材复盘、投流复盘、经营复盘、归因结论整理、阶段性总结和下一阶段人工行动计划。
---

# 本地生活经营复盘

## 定位

用于把一段时间的经营动作复盘成“目标、结果、原因、下轮动作”。它不负责实时巡检，也不负责从原始 CSV 做完整经营拆解；需要数据体检时先调用经营分析或归因 skill。

默认 human-in-the-loop：只输出复盘结论和下一步计划，不自动改预算、不自动发达人、不自动发布素材。

## 快速参考

| 任务 | 先做什么 | 读取/调用 |
| --- | --- | --- |
| 用户要周报/月报/活动复盘 | 读取复盘框架 | `references/review-framework.md` |
| 用户要复盘模板 | 生成或引用模板 | `assets/scripts/create_review_template.py`、`references/examples/weekly-review-template.md` |
| 用户要达人复盘 | 先调用达人建联口径 | `local-commerce-creator-outreach` |
| 用户要素材复盘 | 先调用创意素材口径 | `local-commerce-creative-materials` |
| 用户要归因复盘 | 先调用归因口径 | `local-commerce-attribution-desk` |

## 调用格式

```bash
python .codex/skills/local-commerce-review/assets/scripts/create_review_template.py --period 周 --output weekly_review.md
```

## 执行流程

1. 明确复盘对象：周/月/活动/达人/素材/投流/门店项目。
2. 对照原目标：GMV、核销、毛利、客资、搜索增长、素材测试、达人合作。
3. 拆结果：完成、未完成、超预期、偏差。
4. 解释原因：证据充分的写结论，证据不足的写假设。
5. 给下轮动作：保留、停止、加码、验证，每条有 owner 和截止时间。

## 输出结构

```markdown
## 一句话结论
## 目标与实际
## 指标拆解
## 关键变化与原因
## 达人/素材/投流/门店承接复盘
## 保留、停止、加码、验证
## 下周期行动清单
```

## 禁止事项

- 不只复制数据表。
- 不把未知原因包装成确定结论。
- 不给没有负责人和截止时间的动作。
- 不忽略“这次学到了什么、下次验证什么”。
