---
name: local-commerce-business-analysis
description: Use when 本地生活/到店商家需要做经营分析、GMV拆解、利润公式、订单/核销/退款/广告/达人/库存/产能 CSV 分析、经营日报、预算沙盘、项目毛利、门店表现、平台表现和人工确认的行动建议。
---

# 本地生活经营分析沙盘

## 定位

用于把订单、广告、核销、退款、成本、达人和产能数据拆成经营结论。它不处理细粒度来源归因；遇到“客户来自哪里”要调用 `local-commerce-attribution-desk`。

默认 human-in-the-loop：只做分析、模拟和建议，不自动改价格、不自动改预算、不自动上下架套餐。

## 快速参考

| 任务 | 先做什么 | 读取/调用 |
| --- | --- | --- |
| 用户给订单/广告/核销/退款 CSV | 先做字段体检 | `assets/scripts/audit_business_inputs.py` |
| 用户问 GMV/利润怎么拆 | 读取公式口径 | `references/metrics-formulas.md` |
| 用户要预算或价格沙盘 | 读取情景假设 | `references/scenario-sandbox.md` |
| 用户要日经营模板 | 给参考样例 | `references/examples/daily-operating-template.csv` |

## 调用格式

```bash
python .codex/skills/local-commerce-business-analysis/assets/scripts/audit_business_inputs.py daily_operating.csv --output business_audit.md
```

## 执行流程

1. 明确时间范围和对象：门店、项目/套餐、平台、投流计划或达人合作。
2. 做字段体检：订单、核销、退款、广告花费、达人花费、直接成本、平台佣金、产能。
3. 统一口径：支付 GMV、核销 GMV、实际收入、毛利、现金流不要混用。
4. 拆驱动：流量、转化、客单、核销、退款、成本、达人、广告、产能。
5. 输出动作：保留、停止、加码、验证，每条都要写 owner、截止时间和人工确认点。

## 基础公式

```text
支付 GMV = 流量 x 支付转化率 x 客单价
核销 GMV = 支付 GMV x 核销率 - 退款
毛利 = 核销收入 - 服务/商品成本 - 达人佣金 - 广告花费 - 平台佣金 - 退款损失
有效获客成本 = (广告花费 + 达人花费) / 有效到店或核销客户数
```

## 输出结构

```markdown
## 一句话结论
## 数据口径
## GMV 拆解
## 毛利拆解
## 关键异常
## 原因假设
## 沙盘情景
## 今日/本周行动
## 待补数据
```

## 禁止事项

- 不只看支付 GMV，必须看核销和退款。
- 不把广告 ROI 当成真实利润。
- 不在缺少成本时给确定利润结论。
- 不忽略门店产能、排班、耗材和预约承接。
