# 每日经营复盘模板

更新时间：2026-07-02

## 1. 定位

每日经营复盘是本项目第一批固定工作流之一。它不替代抖音生活服务、美团、小红书、收银、ERP、SCRM、飞书表格或广告后台，也不做自由聊天式经营顾问。它的职责是在每天开店前或收店后，把昨日经营事实、跨平台口径差异、需要人工确认的问题和今日待办动作组织成一份可开会、可派活、可回写的复盘报告。

本工作流站在平台后台和商家已有 SaaS 之上，服务经营复盘层、决策证据层和行动分派层。平台后台负责产生订单、核销、退款、广告、达人、评价和客户触达事实；商家 SaaS 负责产生收银、成本、会员、预约和人工登记事实；每日复盘负责回答这些事实之间的关系：昨日收入是否真实增长，核销是否跟得上支付，退款是否回补历史订单，广告消耗是否超过毛利承受线，达人或小红书内容是否只是辅助影响，门店承接是否需要店长今天处理。

第一版目标不是生成漂亮日报，而是稳定产出三类结果：

- 经营结论：按“已证实、强假设、待确认”分层，所有结论都引用证据。
- 数据缺口：缺少哪个系统、哪个字段、哪个时间段，影响哪些判断。
- 行动任务：每条任务有负责人角色、截止时间、证据来源、人工确认点和下一次复盘验收标准。

## 2. 外部资料核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 抖音生活服务订单查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/order.query/query | 2026-07-02 | 生活服务订单查询以商户授权、订单号、订单状态和分页查询为边界。 | 每日复盘不能只看订单支付，要保存订单来源、查询时间、分页完整性和状态口径。 |
| 抖音生活服务核销历史查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/life.capacity.verify/verify.history.query | 2026-07-02 | 核销是独立履约事实，通常需要门店、券、核销时间和状态信息。 | 日报必须把支付 GMV 和核销 GMV 分开，核销下降要优先进入门店承接和到店履约检查。 |
| 抖音生活服务退款单列表：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/groupon-refund/refund-list-query | 2026-07-02 | 退款按退款单和时间状态查询，可能晚于支付或核销发生。 | 日报必须保留退款回补窗口，不能把当日退款简单归因为当日投流质量。 |
| 美团技术服务合作中心：https://developer.meituan.com/ | 2026-07-02 | 美团接口能力以合作中心、服务商、商家授权和具体业务场景开通为边界。 | 美团日报输入应区分服务商 API、商家后台导出和人工补录，缺权限时生成补授权任务。 |
| 美团团购券查询入口：https://developer.meituan.com/docs/api/tuangou-coupon-queryListByDate | 2026-07-02 | 到店团购履约围绕券、订单、核销和有效期状态展开，完整字段需按能力开通后核验。 | 美团维度不能只看订单数，要关注已售未核销、核销券数、过期、退款和跨店映射。 |
| 小红书聚光开放平台：https://ad.xiaohongshu.com/openApiDoc?articleId=2777 | 2026-07-02 | 聚光 Marketing API 面向广告投放与报表整合，提供广告侧数据闭环。 | 小红书广告消耗和转化只作为广告事实，不能单独证明到店核销或真实成交来源。 |
| 小红书电商开放平台文档中心：https://open.xiaohongshu.com/document/developer/file/4 | 2026-07-02 | 小红书开放平台覆盖授权、签名、限流、消息推送、服务市场审核和数据安全要求。 | 千帆交易、聚光广告、蒲公英达人合作要分来源建证据，不合并成一个“小红书成交”。 |
| 飞书多维表格概述：https://open.feishu.cn/document/server-docs/docs/bitable-v1/bitable-overview?lang=zh-CN | 2026-07-02 | 多维表格通过 `app_token`、`table_id`、记录和字段承载结构化业务台账。 | 人工来源、门店异常、达人履约和成本规则可以先落飞书表，但必须记录表、字段、记录 ID 和维护人。 |
| Shopify Analytics 报表：https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports | 2026-07-02 | 成熟电商后台会按销售、订单、退款、客户、库存等主题组织报表，并保留时间和指标口径。 | 每日复盘应按业务问题分模块，而不是把所有指标堆成一张宽表。 |
| Square Orders API：https://developer.squareup.com/docs/orders-api/what-it-does | 2026-07-02 | 成熟 POS/支付 API 将订单、商品行、税费、折扣、履约、支付和退款拆分处理。 | 本项目语义层要继续坚持订单、核销、退款、账单和成本拆对象，日报按对象组合结论。 |
| Microsoft Power BI 语义模型关系：https://learn.microsoft.com/power-bi/transform-model/desktop-relationships-understand | 2026-07-02 | BI 语义模型强调表关系、过滤方向和度量口径，避免指标被错误关联。 | 每日复盘引用 `Store`、`Offer`、`Verification`、`Refund` 等对象关系，冲突映射不进入高置信结论。 |
| Google Ads API 报表与 Recommendations：https://developers.google.com/google-ads/api/docs/reporting/overview 和 https://developers.google.com/google-ads/api/docs/recommendations | 2026-07-02 | 成熟广告 API 把报表查询和建议分开，建议也需要客户选择是否应用。 | 投流相关日报只能生成检查或执行草案，不能自动改预算、停投或应用平台建议。 |

## 3. 适用场景与运行节奏

### 3.1 适用商家

适用于餐饮、美业、健身、亲子、摄影、宠物、教育体验、维修、医美合规咨询、到店零售等本地生活商家。尤其适用于同时经营抖音、美团、小红书和线下门店，并且还依赖收银、ERP、SCRM、飞书表格或人工登记补充事实的团队。

### 3.2 复盘时间

| 复盘时点 | 数据范围 | 主要用途 | 输出要求 |
| --- | --- | --- | --- |
| 开店前晨会 | 昨日 00:00-23:59，加退款和任务回写补充 | 确定今日优先事项、补数据、安排店长/投手/客服/达人 BD 工作 | 10 分钟内能读完，P0/P1 任务必须明确。 |
| 收店后晚复盘 | 当日截至复盘时间的支付、核销、退款、广告和门店异常 | 发现当日异常，提前生成次日补证据和确认任务 | 允许数据不完整，但必须标注 `partial`。 |
| 活动或节假日加跑 | 活动日或高峰日小时级/半日级数据 | 防止投流、核销、差评或产能风险失控 | 只做异常和任务，不重写完整日报。 |

默认第一版以“昨日完整日”为主。若连接器只能拿到部分平台或部分门店数据，日报仍可生成，但所有受影响结论降级，并生成 `fill_data` 或 `confirm` 任务。

## 4. 输入数据契约

每日复盘引用 `docs/semantic-layer/core-entities.md` 中的统一经营对象，以及 `docs/semantic-layer/evidence-model.md` 中的 `SourceSnapshot`、`EvidenceItem`、`ReviewConclusion` 和 `ConfirmationRequest`。

### 4.1 P0 输入

| 输入对象 | 必需字段 | 典型来源 | 缺失后的处理 |
| --- | --- | --- | --- |
| `Store` | `store_id`、`store_name`、`platform_store_refs`、`mapping_confidence` | 抖音 POI、美团门店、POS 门店、人工门店表 | 门店排名和承接判断降级，生成门店映射确认任务。 |
| `Offer` | `offer_id`、`offer_name`、`offer_type`、`platform_offer_refs`、`gross_margin_rule_id` | 团购套餐、代金券、小红书商品、POS 项目、ERP 项目 | 可做 GMV/核销复盘，但不能输出毛利和加码建议。 |
| `Order` | `paid_at`、`paid_amount_cent`、`standard_order_status`、`store_id`、`offer_id` | 抖音、美团、小红书、POS、后台导出 | 支付 GMV 缺失时只能做核销/门店复盘，不能判断销售增长。 |
| `Coupon` | `coupon_status`、`valid_from`、`valid_to`、`order_id`、`offer_id` | 美团/抖音券、后台导出、服务商接口 | 无法判断已售未核销、过期风险和履约漏斗。 |
| `Verification` | `verified_at`、`verified_store_id`、`verified_amount_cent`、`verification_source` | 抖音核销、美团核销、POS 入账、人工核销表 | 核销 GMV 和到店判断降级，优先生成补核销明细任务。 |
| `Refund` | `completed_at` 或 `requested_at`、`refund_amount_cent`、`refund_status`、`offer_id` | 平台退款、POS 退货、客服售后表 | 退款率、净收入和投流质量判断降级。 |
| `AdPerformance` | `date`、`cost_cent`、`campaign_id`、`conversions`、`attribution_note` | 巨量本地推、聚光、美团推广、广告后台导出 | 广告异常只保留为数据缺口，不能判断投放是否有效。 |
| `CustomerSourceSignal` | `signal_type`、`source_channel`、`captured_at`、`confidence` | SCRM、企微、电话、前台登记、飞书表 | 归因和渠道协同判断降级，unknown 占比进入补登记任务。 |
| `Task` | `status`、`owner_role`、`due_at`、`resolution_note`、`result_evidence_refs` | 上一次复盘任务台 | 无法追踪行动效果，日报必须提示“上次任务未回写”。 |

### 4.2 P1 输入

| 输入对象 | 用途 | 进入高置信结论的条件 |
| --- | --- | --- |
| `SettlementLedger` | 商家应收、平台费、佣金、账单差异 | 账单日期、门店/项目映射、退款和费用口径一致。 |
| `CostItem` / `MarginRule` | 毛利、毛利后 ROAS、套餐是否值得加码 | 财务或老板确认，且规则未过期。 |
| `CreatorCollaboration` / `ContentAsset` | 达人履约、挂券、内容辅助影响 | 发布状态、挂券状态、投后数据和合作成本可追溯。 |
| `Review` | 差评、口碑、服务异常 | 评价时间、门店、项目和内容摘要可追溯，敏感内容已脱敏。 |
| `Appointment` | 电话/私信/预约到店链路 | 预约来源、处理人、到店/核销可关联。 |
| `StaffAction` | 店长、前台、客服处理动作 | 操作人、操作时间、关联订单/客户/门店明确。 |

### 4.3 数据快照要求

每个来源每天至少生成一条 `SourceSnapshot`。快照必须记录 `source_system`、`source_channel`、`time_range_start`、`time_range_end`、`captured_at`、`schema_version` 和 `quality_flags`。

第一版建议的每日快照命名：

```text
snap_douyin_life_YYYYMMDD_0800
snap_meituan_YYYYMMDD_0800
snap_xiaohongshu_juguang_YYYYMMDD_0800
snap_pos_YYYYMMDD_0800
snap_manual_sheet_YYYYMMDD_0800
```

如果同一来源上午和晚上各导入一次，`captured_at` 不同，报告必须区分完整日复盘和当日部分复盘，不能用晚间 `partial` 数据覆盖晨会完整结论。

## 5. 预检清单

日报生成前先做预检。预检失败不阻塞报告生成，但决定哪些结论可以写成已证实。

| 检查项 | 通过标准 | 失败标记 | 失败处理 |
| --- | --- | --- | --- |
| 时间范围完整 | P0 来源覆盖复盘日 00:00-23:59 | `partial_time_range` | 相关指标标注 `partial`，生成补快照任务。 |
| 平台授权有效 | 连接器 `grant_status = active` | `scope_missing`、`expired` | 生成重授权或服务商跟进任务。 |
| 门店映射 | 核心门店 `mapping_confidence = confirmed` | `mapping_missing`、`mapping_conflict` | 未确认门店不进入门店排名。 |
| 项目映射 | 核心套餐/券/项目可映射 `offer_id` | `offer_unmapped` | 不输出项目毛利和套餐 ROI。 |
| 重复数据 | 同一来源订单、券、核销、退款无重复主键 | `duplicate_rows` | 去重后保留限制说明，严重时生成数据 owner 检查任务。 |
| 退款回补 | 退款能关联订单、核销或项目 | `refund_unlinked` | 当日退款只做现金流事实，不做投流质量结论。 |
| 任务回写 | 上次 P0/P1 任务有状态和处理说明 | `task_not_written_back` | 日报显示未回写任务，并分派运营补充。 |

## 6. 指标口径

### 6.1 每日核心指标

| 指标 | 公式 | 聚合时间 | 证据来源 | 结论限制 |
| --- | --- | --- | --- | --- |
| 支付 GMV | `sum(Order.paid_amount_cent)` | `Order.paid_at` | 平台订单、POS 销售单据 | 只代表支付或下单，不代表真实到店。 |
| 核销 GMV | `sum(Verification.verified_amount_cent)` | `Verification.verified_at` | 平台核销、POS 入账、人工核销表 | 没有 POS 或账单印证时是平台履约事实。 |
| 支付订单数 | `count(Order where status in paid/completed)` | `paid_at` | 平台订单、POS 单据 | 不同平台订单粒度可能不同，需按平台拆看。 |
| 核销券数/次 | `sum(Verification.coupon_count)` 或 `count(Verification)` | `verified_at` | 核销明细 | 团购券、次卡和预约服务不能无说明混加。 |
| 未核销金额 | `paid_amount_cent - linked verified_amount_cent` | 支付窗口加可用期 | 订单、券、核销 | 只用于风险池，不等同于损失。 |
| 退款金额 | `sum(Refund.refund_amount_cent)` | `completed_at` 或订单回补窗口 | 退款单、POS 退货、客服售后 | 报告必须说明是当日完成退款还是历史订单回补。 |
| 广告消耗 | `sum(AdPerformance.cost_cent)` | `AdPerformance.date` | 巨量/美团/聚光报表 | 只代表广告事实，不直接证明到店。 |
| 平台 ROAS | `platform_attributed_revenue / ad_cost` | 广告报表日期 | 广告报表 | 仅平台归因，不能作为毛利后加码依据。 |
| 毛利后 ROAS | `毛利 / ad_cost` | 需对齐核销、退款、成本窗口 | 广告、核销、退款、成本 | 缺毛利规则或退款回补时不得输出为已证实。 |
| 高置信来源占比 | `high/very_high CustomerSourceSignal / all signals` | `captured_at` 或到店时间 | SCRM、人工表、预约、核销 | unknown 高时先补登记，不做渠道归因结论。 |
| 上次 P0/P1 完成率 | `done P0/P1 tasks / due P0/P1 tasks` | 任务截止时间 | 任务台 | 没有 `resolution_note` 的任务不能算完成。 |

### 6.2 对比基准

每日复盘至少保留三个基准，不同结论选择不同基准：

| 基准 | 用途 | 注意事项 |
| --- | --- | --- |
| 昨日 vs 前日 | 快速发现突变 | 节假日、天气、活动日要标注，不直接归因。 |
| 昨日 vs 近 7 日同口径均值 | 判断是否异常 | 新开门店、新套餐、投放刚启动时样本不足。 |
| 昨日 vs 上周同星期 | 处理工作日/周末差异 | 活动日、节假日和门店临时停业需要排除或标注。 |

高风险指标可增加近 14 日或近 30 日基准，但第一版日报不应为每个指标堆满趋势图。只有触发异常规则的指标进入解释和任务生成。

## 7. 异常规则

异常规则以生成问题和任务为目标，不直接替商家下结论。

| 异常 | 触发条件 | 默认置信度 | 优先角色 | 默认任务 |
| --- | --- | --- | --- | --- |
| 支付涨、核销不涨 | 支付 GMV 高于 7 日均值 20% 以上，核销 GMV 未增长或下降 | `strong_hypothesis` | `operations`、`store_manager` | 检查是否有可用期、预约排队、门店承接或未核销风险。 |
| 核销跌幅异常 | 核销 GMV 低于上周同星期 20% 以上，且非门店停业 | `strong_hypothesis` | `store_manager` | 店长核查昨日到店、员工话术、预约和核销漏记。 |
| 退款回补异常 | 当日完成退款高于 7 日均值 30% 以上，或集中在单套餐/门店 | `needs_confirmation` | `customer_service`、`finance` | 分类退款原因，补关联订单和处理人。 |
| 广告消耗升、核销不升 | 广告消耗上升 20% 以上，核销/预约无同步提升 | `strong_hypothesis` | `ad_operator` | 检查计划、素材、落地页、毛利线和退款口径。 |
| 毛利规则缺失 | 有广告或达人费用，但 `MarginRule` 缺失/过期 | `needs_confirmation` | `finance` | 补齐套餐成本、佣金、平台费和老板确认。 |
| 达人已发布无挂券 | `ContentAsset` 已发布但缺挂券、组件或投后数据 | `needs_confirmation` | `creator_bd` | 跟进达人补挂券或补投后截图。 |
| 小红书互动升但来源 unknown 高 | 小红书内容/广告互动上升，同时人工来源 unknown 超过阈值 | `needs_confirmation` | `customer_service` | 前台/客服补来源登记，抽查客户口述。 |
| 门店差评或退款集中 | 单门店评价/退款/投诉集中高于基准 | `strong_hypothesis` | `store_manager` | 店长复核服务流程、排班和项目体验。 |
| POS 与平台不一致 | 平台核销和 POS 入账金额差异超过容忍阈值 | `needs_confirmation` | `finance`、`data_owner` | 对账并标注差异原因，未解释前不输出净收入结论。 |
| 上次任务未回写 | 到期 P0/P1 任务无状态或处理说明 | `verified` | `operations` | 补任务处理结果和结果证据。 |

阈值第一版可以按商家配置，默认不写死为全行业标准。对日单量较小的商家，异常判断优先使用绝对值下限，例如“至少 5 单/5 张券/500 元差异”，避免小样本误报。

## 8. 输出结构

每日复盘输出固定为五个部分，供晨会和任务台使用。

```markdown
# YYYY-MM-DD 本地生活每日经营复盘

## 1. 今日先看
## 2. 昨日经营事实
## 3. 已证实结论
## 4. 强假设
## 5. 待确认和缺口
## 6. 今日任务清单
## 7. 上次任务回写
```

### 8.1 今日先看

用于 1 分钟读完。最多 5 条，必须包含优先级和负责人角色。

写法示例：

```text
P1｜店长今日 12:00 前核查万达店核销下降：抖音和美团核销均低于上周同星期，但 POS 昨日排班少 1 人，当前是强假设，需要店长确认是否为承接不足。
```

禁止写法：

```text
门店需要提升承接能力。
```

### 8.2 昨日经营事实

只写事实和口径，不解释原因。

| 模块 | 必填内容 | 说明 |
| --- | --- | --- |
| 数据覆盖 | 来源系统、时间范围、快照数量、缺口 | 让读者先知道哪些系统已接入。 |
| 收入与履约 | 支付 GMV、核销 GMV、支付订单、核销券数、未核销池 | 支付和核销分开展示。 |
| 退款与售后 | 退款金额、退款单数、集中门店/套餐、回补说明 | 区分当日现金流和历史订单回补。 |
| 投流 | 分平台消耗、平台转化、核销联动、毛利限制 | 不把平台 ROAS 写成最终经营结果。 |
| 达人/内容/搜索 | 新发布、挂券状态、互动、搜索词或来源信号 | 只展示能进入证据链的信号。 |
| 门店承接 | 门店核销、评价、预约、产能/排班异常 | 需要门店映射确认。 |

### 8.3 已证实结论

`verified` 结论要求至少有稳定来源事实，且关键冲突已解释。可以生成 `check`、`follow_up`、`execute_draft` 草案或 `escalate` 任务，但涉及高风险动作仍需人工确认。

字段要求：

| 字段 | 要求 |
| --- | --- |
| `business_question` | 具体经营问题，例如“万达店昨日核销下降是否成立”。 |
| `statement` | 不超过证据范围。 |
| `evidence_refs` | 至少 1 条，建议 2 条以上。 |
| `impact` | 金额、单量、门店、项目或任务影响。 |
| `recommended_actions` | 只写可分派动作。 |

### 8.4 强假设

`strong_hypothesis` 用于多条证据方向一致，但缺关键确认或存在口径限制的情况。强假设可以推动核查、补证据和执行草案，但不能被写成最终事实。

常见强假设：

- 广告消耗上升但核销未同步，可能是计划质量或承接问题。
- 支付 GMV 增长但未核销池扩大，可能是预约排期或可用期导致。
- 达人内容发布后品牌词搜索上升，可能存在辅助种草影响。
- 某门店退款集中，可能与服务体验或员工话术有关。

### 8.5 待确认和缺口

`needs_confirmation` 和 `data_gap` 必须展示在报告中，不能藏在附录。每个缺口都要说明影响什么判断、谁能补、截止时间。

| 缺口类型 | 示例 | 默认负责人 |
| --- | --- | --- |
| 缺授权 | 美团核销明细接口未开通，只能看后台截图 | `data_owner` / `operations` |
| 缺字段 | POS 单据缺平台券码或第三方订单号 | `finance` / `data_owner` |
| 缺人工登记 | 昨日 38% 客户来源为 unknown | `customer_service` |
| 缺毛利 | 暑期套餐未确认材料和人工成本 | `finance` / `boss` |
| 映射冲突 | 美团“人民广场店”对应两个 POS 门店 | `operations` / `store_manager` |
| 任务未回写 | 上次 P1 达人补挂券任务无处理结果 | `operations` / `creator_bd` |

## 9. 结论对象结构

日报中的每条结论建议落成 `ReviewConclusion`，字段如下。

```json
{
  "conclusion_id": "conclusion_daily_20260702_store_001",
  "review_id": "daily_review_20260702",
  "workflow_type": "daily_review",
  "business_question": "万达店昨日核销下降是否需要今日处理？",
  "statement": "万达店昨日抖音和美团核销 GMV 均低于上周同星期，POS 入账也同步下降，核销下降事实成立；原因仍需店长确认排班和预约承接。",
  "confidence": "verified",
  "evidence_refs": [
    {
      "evidence_id": "ev_20260702_douyin_verify_store_001",
      "source_system": "douyin_life",
      "source_object": "verification",
      "source_field": "verified_amount_cent",
      "time_range": "2026-07-01",
      "snapshot_id": "snap_douyin_life_20260702_0800",
      "interpretation": "抖音生活服务万达店昨日核销低于上周同星期。"
    },
    {
      "evidence_id": "ev_20260702_pos_store_001",
      "source_system": "pos",
      "source_object": "verification",
      "source_field": "store_receipts_cent",
      "time_range": "2026-07-01",
      "snapshot_id": "snap_pos_20260702_0800",
      "interpretation": "POS 入账同步下降，支持核销下降不是单个平台导出缺失。"
    }
  ],
  "conflicting_evidence_refs": [],
  "missing_evidence": ["昨日排班", "预约未到店原因"],
  "recommended_actions": [
    "生成店长核查任务，今日 12:00 前确认排班、预约和员工承接情况。"
  ],
  "created_at": "2026-07-02T09:00:00+08:00"
}
```

## 10. 任务生成规则

日报不直接执行平台动作，只生成 `docs/action-orchestration/tasks.md` 定义的任务对象。

| 结论置信度 | 允许任务 | 不允许任务 |
| --- | --- | --- |
| `verified` | `check`、`follow_up`、`execute_draft`、`escalate` | 自动停投、自动改价、自动发私信、自动发布内容。 |
| `strong_hypothesis` | `check`、`confirm`、`fill_data`、带审批的 `execute_draft` | 把假设当事实执行高风险动作。 |
| `needs_confirmation` | `confirm`、`fill_data`、`check` | 预算、套餐、达人合作、门店整改的执行草案。 |

### 10.1 每日任务 SLA

| 任务类型 | 默认截止 | 典型负责人 | 验收标准 |
| --- | --- | --- | --- |
| P0 口碑/合规/高金额风险 | 当日 2 小时内 | `boss`、`operations`、`store_manager` | 有处理说明和新的证据引用。 |
| P1 核销、退款、广告异常 | 当日 18:00 前 | `ad_operator`、`store_manager`、`finance` | 异常原因被确认或降级，有下一步动作。 |
| P2 数据缺口和映射确认 | 3 个工作日内 | `data_owner`、`operations` | 补齐快照、字段或人工确认记录。 |
| P3 优化和观察项 | 下次周复盘前 | 相关角色 | 有观察结果或明确暂缓原因。 |

### 10.2 任务示例

```json
{
  "task_id": "task_20260702_store_verify_001",
  "title": "核查万达店昨日核销下降原因",
  "source_review_id": "daily_review_20260702",
  "source_conclusion_id": "conclusion_daily_20260702_store_001",
  "task_type": "check",
  "business_object_type": "store",
  "business_object_id": "store_wanda_001",
  "owner_role": "store_manager",
  "owner_name": "",
  "priority": "P1",
  "due_at": "2026-07-02T12:00:00+08:00",
  "status": "open",
  "confidence": "verified",
  "evidence_refs": [
    {
      "evidence_id": "ev_20260702_douyin_verify_store_001",
      "source_system": "douyin_life",
      "source_object": "verification",
      "source_field": "verified_amount_cent",
      "time_range": "2026-07-01",
      "snapshot_id": "snap_douyin_life_20260702_0800",
      "interpretation": "昨日核销下降，需要门店确认承接原因。"
    }
  ],
  "human_confirmation": {
    "required_from": ["store_manager", "operations"],
    "question": "确认昨日是否存在排班不足、预约未到店、员工未主动引导核销或活动可用期误解。",
    "allowed_after_confirmation": "根据确认结果生成门店承接整改或客服回访任务。"
  },
  "expected_outcome": "下一次每日复盘检查万达店核销 GMV、预约到店率和相关退款是否恢复。"
}
```

## 11. 角色分工

| 角色 | 每日复盘中负责什么 | 不负责什么 |
| --- | --- | --- |
| `boss` | 高金额、高风险、套餐策略、毛利确认、跨角色取舍 | 日常导表、低影响素材调整。 |
| `operations` | 组织复盘、解释跨平台口径、推动任务回写、确认优先级 | 单独承担广告计划细节或门店员工整改。 |
| `ad_operator` | 广告计划、消耗、素材投放、平台归因和预算草案 | 单独判断真实核销、毛利和门店承接。 |
| `store_manager` | 到店核销、预约、员工话术、排班、差评和退款现场原因 | 广告归因、达人报价和成本口径。 |
| `creator_bd` | 达人履约、挂券、投后截图、二次合作建议 | 广告预算和门店承接整改。 |
| `customer_service` | 电话/私信/企微来源登记、预约、差评初筛、客户口述来源 | 最终经营策略和成本确认。 |
| `finance` | 退款、账单、平台费、达人佣金、毛利规则 | 内容创意和投流素材判断。 |
| `data_owner` | 连接器、导出、字段映射、快照完整性、数据缺口 | 经营动作执行。 |

## 12. 报告样例

```markdown
# 2026-07-02 本地生活每日经营复盘

## 1. 今日先看

1. P1｜店长 12:00 前核查万达店核销下降：抖音、美团和 POS 入账均低于上周同星期，核销下降事实成立，但原因仍缺排班和预约承接证据。
2. P1｜投手 18:00 前检查暑期套餐计划：昨日消耗上升 26%，平台归因订单未同步增长，缺毛利后 ROAS，先核查不自动停投。
3. P2｜客服今日补来源登记：昨日 41% 到店客户来源为 unknown，小红书互动上升但无法判断辅助转化。

## 2. 昨日经营事实

- 数据覆盖：抖音生活服务、美团后台导出、POS、飞书人工来源表已导入；小红书聚光只拿到广告消耗，蒲公英投后缺失。
- 支付 GMV：按支付时间统计，抖音和美团合计较前日上升；核销 GMV 按核销时间统计，万达店下降。
- 退款：当日完成退款集中在亲子套餐，其中 3 单关联上周订单，属于历史回补。
- 投流：暑期套餐计划消耗上升，但平台归因和核销未同步上升；缺毛利规则，不能输出加码或停投结论。

## 3. 已证实结论

- 万达店昨日核销下降成立。证据：抖音核销、美团核销、POS 入账三方均下降；限制：原因仍需店长确认。

## 4. 强假设

- 暑期套餐广告可能出现消耗效率下降。证据：广告消耗上升且核销未同步；缺口：毛利规则和退款回补未确认。

## 5. 待确认和缺口

- 蒲公英达人投后数据缺失，无法判断昨日小红书内容对搜索和到店的辅助影响。负责人：creator_bd，截止：2026-07-03 12:00。

## 6. 今日任务清单

| 优先级 | 任务 | 负责人 | 截止 | 验收 |
| --- | --- | --- | --- | --- |
| P1 | 核查万达店核销下降原因 | store_manager | 12:00 | 补排班、预约和员工承接说明 |
| P1 | 检查暑期套餐广告计划 | ad_operator | 18:00 | 给出消耗、转化、核销和毛利缺口说明 |
| P2 | 补蒲公英达人投后截图 | creator_bd | 次日 12:00 | 上传截图并形成新证据 |

## 7. 上次任务回写

- 已完成：客服补 2026-07-01 来源登记，unknown 从 48% 降至 31%，但小红书来源仍缺预约关联。
- 未完成：达人 A 挂券状态未回写，今日保留 P2 跟进。
```

## 13. 校验清单

生成日报前后都可以用以下清单做人工或脚本校验。

| 校验项 | 通过标准 |
| --- | --- |
| 文件结构 | 报告包含今日先看、经营事实、已证实、强假设、待确认、任务、回写。 |
| 证据引用 | 每条结论至少有 1 条 `EvidenceRef`，缺口结论引用 `data_gap` 证据。 |
| 置信度 | 所有结论只使用 `verified`、`strong_hypothesis`、`needs_confirmation`。 |
| 口径说明 | 支付、核销、退款、广告、毛利和来源均写明聚合时间或限制。 |
| 任务字段 | 每条任务有 owner、priority、due_at、expected_outcome 和 human_confirmation。 |
| 高风险动作 | 停投、改价、改套餐、达人二次合作、私信触达只生成草案或确认任务。 |
| 回写闭环 | 上次 P0/P1 任务必须展示状态；没有状态则生成运营补回写任务。 |

## 14. 第一版验收标准

`daily-review.md` 第一版可用的标准：

1. 给定抖音、美团、小红书、POS、SCRM、飞书表或人工 CSV 的昨日数据，能稳定生成结构一致的日报。
2. 支付 GMV、核销 GMV、退款、广告消耗、客户来源、门店承接和任务回写都有明确口径，不互相替代。
3. 任意结论都能追溯到 `EvidenceItem` 和 `SourceSnapshot`，证据不足时只生成补证据或确认任务。
4. 任意任务都能落到 `Task` 对象，包含负责人角色、截止时间、证据、人工确认点和下次复盘验收标准。
5. 涉及预算、停投、改价、达人合作、私信、发布内容和门店整改的建议，不自动执行，只生成草案、核查或确认任务。
6. 老板或运营负责人能在 10 分钟晨会中用这份日报决定今日 P0/P1 事项，而不是再去多个后台手工拼结论。

## 15. 暂缓事项

第一版暂不做以下能力：

- 不做自动投放、自动停投、自动改价、自动发布内容或自动私信。
- 不做完整 BI 仪表盘和复杂拖拽报表。
- 不做自动多触点归因，只保留来源信号和置信度。
- 不做全量财务结账，只引用账单、成本和毛利规则作为经营证据。
- 不把 AI 生成的解释当作证据；AI 只能组织、引用和解释已有证据。
