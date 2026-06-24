# 商家日常归因采集 SOP

本文件用于帮助本地生活商家建立轻量数据采集，而不是搭复杂 BI。

## 五张最小表

| 表 | 频率 | 核心字段 |
| --- | --- | --- |
| `ads_daily.csv` | 每日/每周 | date, platform, store, campaign, content_id, keyword, spend, impressions, clicks, leads, platform_orders, platform_gmv |
| `orders.csv` | 每日 | order_id, coupon_id, phone_hash, platform, store, service, paid_at, paid_amount, refund_amount, order_status |
| `redemptions.csv` | 每日 | redemption_id, coupon_id, order_id, phone_hash, store, service, redeemed_at, redeemed_amount, staff |
| `leads.csv` | 每日 | lead_id, phone_hash, platform, campaign, content_id, keyword, lead_at, contact_type, follow_status |
| `manual_source_log.csv` | 每班/每日 | date, store, phone_hash, first_heard_from, last_touch_before_purchase, customer_words, service, staff, linked_order_id, linked_coupon_id |

## 门店问源话术

不要只问“你从哪来的”，太容易得到“网上看到的”。建议拆成三问：

1. “你最早是在哪个平台知道我们的？抖音、小红书、美团、大众点评、朋友推荐，还是路过？”
2. “这次下单/预约前，最后一次看的是哪里？搜了什么词，或者看了哪篇/哪个视频？”
3. “你当时大概搜的是店名、项目名、附近/商圈，还是优惠团购？”

记录原话，不要替客户归纳。例：写“在小红书搜国贸儿童摄影看到笔记，后来去美团买券”，不要只写“小红书”。

## 每日 10 分钟动作

1. 导出三平台昨日投流数据。
2. 导出昨日订单、退款、核销。
3. 门店前台补齐昨日 manual_source_log。
4. 检查 unknown 占比，超过 30% 时当天提醒门店补问源。
5. 检查券码/订单号/手机号哈希是否能跨表连接。

## 每周复盘动作

- 看 A 级强证据：哪些平台/计划直接带来支付和核销。
- 看 B 级较强推断：哪些小红书笔记、抖音内容、达人探店可能辅助了美团或线下成交。
- 看 C 级弱相关：投流后品牌词、品类词、门店咨询是否同步变化。
- 看 unknown：不是归因垃圾桶，而是下周采集改进清单。

## 命名规范

建议统一命名：

```text
平台_门店_项目_目标_日期
douyin_望京店_肩颈按摩_到店核销_2026w26
xiaohongshu_三里屯店_证件照_私信咨询_2026w26
meituan_朝阳店_亲子摄影_团购核销_2026w26
```

项目/套餐名称跨平台要尽量一致。否则“99 元肩颈体验”“肩颈放松体验券”“颈肩理疗套餐”会被误判成三个项目。

## 隐私规则

- 用手机号哈希或客户 ID 连接表，不在报告中展示原始手机号。
- 不要求员工把聊天截图、个人微信、客户隐私直接上传到公开仓库。
- 对外报告只展示聚合结果和脱敏样本。
