# 商家问源与手工汇总 SOP

本 SOP 解决非闭环场景下最头疼的问题：客户到底从哪个平台、哪个投流、哪个关键词、哪个达人来的。目标不是让前台做复杂 CRM，而是把“每天能稳定记录”的最小表跑起来。

## 五张最小表

### 1. 客户问源表

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `date` | 是 | 咨询或到店日期 |
| `store_id` | 是 | 门店 |
| `customer_key` | 否 | 手机号 hash、会员 ID、预约 ID |
| `touchpoint` | 是 | phone / dm / walkin / appointment / redemption |
| `reported_platform` | 是 | douyin / xhs / meituan / dianping / friend / offline / unknown |
| `reported_keyword` | 否 | 客户原话里的搜索词 |
| `reported_creator_or_content` | 否 | 达人名、笔记、视频、直播 |
| `customer_quote` | 是 | 客户原话短句 |
| `staff_id` | 是 | 记录人 |
| `confidence` | 是 | high / medium / low |

### 2. 预约与到店表

| 字段 | 说明 |
| --- | --- |
| `appointment_id` | 预约唯一 ID |
| `customer_key` | 与问源表连接 |
| `store_id` | 门店 |
| `service_item` | 项目/套餐 |
| `appointment_time` | 预约时间 |
| `visit_time` | 实际到店时间 |
| `status` | booked / arrived / no_show / cancelled |
| `staff_note` | 承接问题、客户要求 |

### 3. 订单/核销表

| 字段 | 说明 |
| --- | --- |
| `order_id` | 平台或 POS 订单 |
| `voucher_code_hash` | 券码 hash |
| `platform` | 交易平台 |
| `payment_amount` | 支付金额 |
| `redemption_amount` | 核销金额 |
| `refund_amount` | 退款金额 |
| `gross_margin_rate` | 项目毛利率 |
| `customer_key` | 可连接时填写 |

### 4. 广告/内容表

| 字段 | 说明 |
| --- | --- |
| `platform` | douyin / xhs / meituan |
| `campaign_id` | 计划 |
| `creative_id` | 素材/笔记/视频 |
| `keyword` | 关键词或搜索词 |
| `spend` | 消耗 |
| `impressions` | 曝光 |
| `clicks` | 点击 |
| `messages_or_leads` | 私信/线索 |
| `orders_or_payments` | 平台可见订单 |

### 5. 达人/合作表

| 字段 | 说明 |
| --- | --- |
| `creator_id` / `creator_name` | 达人 |
| `platform` | 平台 |
| `content_id` | 内容 |
| `publish_time` | 发布时间 |
| `cooperation_cost` | 合作成本 |
| `voucher_or_keyword` | 专属券、口令、关键词 |
| `authorization_scope` | 素材授权范围 |
| `status` | 已联系/已报价/已到店/已发布/已复盘 |

## 问源话术

### 电话/私信

```text
我帮你查一下最近可约时间。顺便问下，你是在哪个平台看到我们的？
如果是搜索来的，大概搜了什么词？比如“商圈+项目”“品牌名”“达人名”。
```

### 到店前台

```text
我登记一下来源，方便后面给你发同类优惠。你最早是在哪里看到我们的？
是抖音、小红书、美团/点评、朋友推荐，还是路过？
如果是平台搜索，是搜了什么词或者看到哪条内容来的？
```

### 核销时

```text
这个券是在美团/抖音买的。我再确认一下，你最开始是直接在平台搜到，还是先在别的平台看到内容后过来买券？
```

### 不要这样问

- “你是不是抖音来的？”会诱导答案。
- “从哪来的？”太泛，客户可能回答“附近”。
- “帮我扫个码/评价一下”不能当作真实来源。

## 记录规则

- 客户说平台和关键词时，原话优先，不要改写成运营自己的分类。
- 客户说“我朋友发给我的小红书”，记录 `reported_platform=xhs`，同时在备注写“朋友转发”。
- 客户说“美团买的”，继续追问“最早怎么知道这家店”；交易平台和种草来源要分开。
- 同一个客户多次触点不要覆盖旧记录，新增一行并保留时间。
- 低确定性答案标 `confidence=low`，不要为了好看把 unknown 改成某个平台。

## 每日节奏

| 时间 | 操作 | 负责人 |
| --- | --- | --- |
| 开店前 10 分钟 | 确认昨日订单/核销/退款是否导出，检查问源表是否漏填 | 店长/运营 |
| 午高峰后 | 抽查电话、私信、预约记录，补 `customer_quote` 和 `reported_keyword` | 客服 |
| 闭店前 | 对齐当日 unknown 占比，补问 3-5 个关键订单 | 店长 |
| 次日早上 | 把平台广告、搜索词、核销和问源表合并给分析 skill | 运营 |

## unknown 控制

| unknown 占比 | 等级 | 动作 |
| --- | --- | --- |
| <= 20% | 正常 | 继续抽样 |
| 20%-35% | P2 | 当天提醒前台和客服，补录关键词 |
| 35%-50% | P1 | 店长复盘话术，抽查电话/私信，修表头 |
| > 50% | P0 | 暂停做平台 ROI 强结论，只输出数据缺口和补数计划 |

## 隐私与合规

- 手机号、微信号、身份证、儿童信息不得明文进入分析文件。
- 使用 hash、预约 ID 或平台订单 ID 做连接。
- 敏感行业如医美、健康、亲子、宠物医疗，客户原话只保留来源和需求，不写隐私细节。
- 达人素材二次投放前必须确认授权范围。
