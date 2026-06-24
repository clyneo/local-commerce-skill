---
name: local-commerce-inspection
description: Use when 本地生活/到店商家需要做每日巡检、平台数据检查、投放异常、订单核销异常、退款差评、达人履约、素材疲劳、门店承接、库存/产能、数据缺口和人工待办清单。
---

# 本地生活经营巡检

## 定位

用于发现“今天会影响经营的异常”。它不是周报，也不是完整诊断；发现异常后，如果需要深挖原因，再调用经营分析、归因、创意或诊断 skill。

默认 human-in-the-loop：只输出异常、证据、影响、负责人和截止时间，不自动停广告、不自动联系达人、不自动回复客户。

## 快速参考

| 任务 | 先做什么 | 读取/调用 |
| --- | --- | --- |
| 用户给日巡检 CSV | 先跑异常规则 | `assets/scripts/run_inspection_checks.py` |
| 用户问每天看什么 | 读取清单 | `references/daily-checklist.md` |
| 用户问异常严重吗 | 读取规则 | `references/anomaly-rules.md` |
| 用户要巡检表 | 给参考样例 | `references/examples/daily-inspection-template.csv` |

## 调用格式

```bash
python .codex/skills/local-commerce-inspection/assets/scripts/run_inspection_checks.py daily_inspection.csv --output inspection.md
```

## 巡检顺序

1. 数据是否齐：抖音、小红书、美团、订单、预约、核销、退款、达人、素材。
2. 投放是否异常：花费、CTR、CVR、CAC、预算耗尽、计划突然停投。
3. 内容是否异常：素材疲劳、负面评论、价格/地址/预约问题集中出现。
4. 交易是否异常：支付、核销、退款、预约断点。
5. 门店是否异常：排班、库存/耗材、服务容量、评价。

## 严重度

| 等级 | 含义 | 处理 |
| --- | --- | --- |
| P0 | 影响今天成交或履约 | 立即人工确认 |
| P1 | 影响本周投放效率或口碑 | 当日处理 |
| P2 | 需要观察或补数据 | 进入待办 |

## 输出结构

```markdown
## 今日巡检结论
## P0/P1/P2 异常
## 证据与影响
## 人工待办
## 需要升级给哪个 skill
```

## 禁止事项

- 不把巡检写成泛泛日报。
- 不输出没有 owner 和截止时间的待办。
- 不在没有基准值时夸大异常。
- 不自动执行平台动作。
