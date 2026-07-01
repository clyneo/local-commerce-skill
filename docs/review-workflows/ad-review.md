# 投流复盘模板

更新时间：2026-07-02

## 1. 定位

投流复盘是本项目第一批固定经营工作流之一。它不替代巨量引擎、巨量本地推、美团推广、点金推广、小红书聚光、千帆、蒲公英、收银、ERP、SCRM 或通用 BI，也不做自动投放系统。它的职责是在广告后台和商家经营系统之上，把广告消耗、平台归因、线下核销、退款、毛利、门店承接和客户来源证据放在同一张复盘框架里，判断“钱花到哪里了，是否带来可验证的经营结果，下一步应该由谁确认或处理”。

本工作流服务经营复盘层、决策证据层和行动分派层。广告平台负责展示计划、预算、出价、曝光、点击、线索和平台归因转化；平台交易后台负责记录订单、券、核销和退款；商家已有 SaaS 负责记录收银、预约、客户来源、毛利、员工承接和财务对账。投流复盘不把任何一个后台的 ROAS 当成最终经营真相，而是要求每条判断都说明证据来源、时间窗口、归因口径、置信度和人工确认点。

第一版稳定产出四类结果：

- 投流事实：分平台、账户、计划、素材、门店和套餐展示消耗、曝光、点击、线索、平台转化和已知口径限制。
- 经营联动：把广告消耗与订单、核销、退款、毛利、预约、客户来源和门店承接关联，但不越过证据做确定归因。
- 风险判断：识别超毛利线、消耗突增无核销、素材疲劳、客资未承接、退款回补、门店承接不足和报表口径缺失。
- 行动任务：生成给投手、运营、财务、店长、客服、达人 BD 或老板的核查、补证据、确认和执行草案任务，不自动改预算、停投、改价或发布内容。

## 2. 外部资料核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 巨量引擎开放平台 Marketing API 入门：https://open.oceanengine.com/labels/34 | 2026-07-02 | 巨量引擎开放平台将 Marketing API 定位为营销投放、报表分析、创意素材和 DMP 人群等自动化营销管理能力。 | 本项目第一版只把巨量侧作为广告结构和报表事实来源；投放管理写能力只生成审批任务。 |
| 巨量引擎 OAuth2.0 授权：https://open.oceanengine.com/labels/7/docs/1803016515293203?origin=metadata | 2026-07-02 | OAuth 用于让应用在不暴露用户密码的情况下获取有限访问或操作权限。 | 广告账户授权必须按商家、广告账户、scope、token 有效期和授权人记录，不能复用生活服务 token。 |
| 巨量引擎自定义报表 API 参数：https://open.oceanengine.com/labels/7/docs/1741387668314126 | 2026-07-02 | 自定义报表参数可从巨量营销平台生成，官方建议不要随意修改前端生成的参数。 | 投流复盘要保存投手确认过的 `report_template_id`，不能由 AI 临时拼指标口径。 |
| 巨量引擎 API 接口目录：https://open.oceanengine.com/labels/7/docs/1696710498372623 | 2026-07-02 | 公开目录覆盖 OAuth、账户、推广、报表、素材等能力。 | 连接器应把账户结构、报表和写操作分开建模，复盘默认只读。 |
| 小红书聚光 Marketing API 入门：https://ad.xiaohongshu.com/openApiDoc?articleId=3047&categoryId=761 | 2026-07-02 | 聚光开放平台提供数据报表能力，面向有技术对接能力的品牌方和代理商，支持批量获取账户报表。 | 小红书广告只证明聚光消耗、互动、线索和平台归因，不能直接证明到店核销。 |
| 小红书聚光平台说明：https://ad.xiaohongshu.com/openApiDoc?articleId=2777&categoryId=761 | 2026-07-02 | 聚光面向产品种草、商品销量、客资收集、直播推广和抢占赛道等目标，并打通搜索和浏览场景。 | 投流复盘要区分种草、搜索承接、客资和商品销量目标，不能用一个 ROAS 解释所有计划。 |
| 小红书聚光开放文档目录：https://ad.xiaohongshu.com/openApiDoc?articleId=3152 | 2026-07-02 | 文档目录包含 OAuth2.0、scope、账户服务、广告、数据报表、素材、门店信息和表单查询等栏目。 | 聚光授权、账户、计划、素材、表单线索和报表应分别进入语义对象和证据模型。 |
| 美团技术服务合作中心：https://developer.meituan.com/ | 2026-07-02 | 美团接口能力以合作中心、服务商、商家授权和业务场景开通为边界。 | 美团推广数据第一版应区分官方合作中心、商家后台导出和收银/SaaS 辅助证据。 |
| 美团点金推广公开教程：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=175 | 2026-07-02 | 点金推广按点击计费，受出价和门店综合质量影响，后台可查看流量分析和客流分析。 | 美团投流复盘不能只查消耗，要同时查门店质量、入店转化、下单转化、评价和核销承接。 |
| Google Ads API Reporting：https://developers.google.com/google-ads/api/docs/reporting/overview | 2026-07-02 | Google Ads API 通过 `GoogleAdsService.SearchStream` 或 `Search` 查询资源、字段、分段和指标。 | 成熟广告 API 将报表查询做成明确资源和字段口径；本项目应保存查询资源、指标、分段和版本。 |
| Google Ads API Recommendations：https://developers.google.com/google-ads/api/docs/recommendations | 2026-07-02 | Recommendations 可查询、应用或关闭，但推荐类型和参数有明确边界。 | 平台建议可以进入“建议证据”，但在本项目中只能变成待审批草案，不能自动应用。 |
| Google Ads API Mutate：https://developers.google.com/google-ads/api/rest/common/mutate | 2026-07-02 | Mutate 用于创建、更新或删除资源，属于写操作。 | 复盘层必须把“报表读取”和“投放修改”隔离；预算、出价、状态修改不在默认能力内。 |
| Meta Ads Insights API：https://developers.facebook.com/documentation/ads-commerce/marketing-api/insights | 2026-07-02 | Insights API 提供广告表现和统计数据，并支持灵活报表选项。 | 投流复盘数据模型应支持按账户、计划、广告组、广告、时间和分组维度查询表现。 |
| Meta Marketing API 异步请求：https://developers.facebook.com/documentation/ads-commerce/marketing-api/asyncrequests | 2026-07-02 | 大量广告请求可使用异步流程，避免同步阻塞。 | 大账户广告报表同步应支持异步任务、状态轮询、分页和 partial 数据标记。 |
| Shopify MarketingEvent API：https://shopify.dev/docs/api/admin-rest/latest/resources/marketingevent | 2026-07-02 | Shopify 通过 marketing event、渠道、UTM 参数和订单归因连接营销活动与流量/订单。 | 本项目应保留 UTM、活动码、落地页、客户来源和订单/核销证据，不把平台归因孤立使用。 |
| Square Orders API：https://developer.squareup.com/docs/orders-api/what-it-does | 2026-07-02 | Square Orders API 将订单行、金额、付款、履约和库存等拆分处理。 | 本地生活广告复盘要继续区分订单、核销、退款、履约和收银事实。 |
| Fivetran 广告报表模型：https://fivetran.com/docs/transformations/data-models/ad-reporting-model/ad-reporting-transform-model | 2026-07-02 | Fivetran 广告模型把不同广告平台标准化为账户、campaign、ad group、ad、keyword/search、点击、消耗和曝光等层级。 | 本项目可借鉴统一广告对象，但必须额外加入核销、退款、毛利和门店承接。 |
| Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview | 2026-07-02 | 同步频率、初始同步、增量同步和任务间隔会影响数据新鲜度。 | 投流日报必须记录广告报表同步时间和回补窗口，不能把未刷新数据当作当天无效果。 |

## 3. 适用场景与运行节奏

### 3.1 适用商家

适用于同时使用抖音生活服务/巨量本地推、美团推广/点金推广、小红书聚光，以及线下门店、收银、ERP、SCRM 或飞书人工来源表的本地生活商家。典型行业包括餐饮、茶饮、美业、健身、亲子、摄影、宠物、维修、教育体验、医美合规咨询、到店零售和文旅票务。

### 3.2 复盘时点

| 复盘时点 | 数据范围 | 主要用途 | 输出要求 |
| --- | --- | --- | --- |
| 每日投流巡检 | 昨日完整日，另保留近 7 日和上周同星期基准 | 发现预算超支、消耗异常、核销未联动、客资未承接和口径缺失 | 输出 P0/P1 任务，不自动改平台。 |
| 周度投流复盘 | 最近 7 日，必要时加 14/30 日趋势 | 判断计划、平台、门店、套餐、素材和关键词是否值得保留、加码、降预算或暂停草案 | 输出老板/运营可审批的投放调整草案。 |
| 活动投流复盘 | 活动预热、爆发、收尾和退款回补窗口 | 判断活动预算是否带来支付、核销、预约、客户来源和毛利改善 | 必须标注活动周期和退款回补。 |
| 高消耗应急复盘 | 小时级或半日级广告消耗、线索和核销 | 防止计划失控、客资积压、门店承接爆掉或高退款风险 | 只生成核查/确认任务，不重写完整周报。 |

第一版默认以“昨日 + 近 7 日 + 上周同星期”做每日投流巡检，以“近 7 日 + 活动窗口 + 退款回补窗口”做周度复盘。没有毛利规则、退款回补或核销证据时，可以复盘消耗事实，但不得输出“值得加码”或“应立即停投”的确定结论。

## 4. 输入数据契约

投流复盘引用 `docs/semantic-layer/core-entities.md` 的统一经营对象，以及 `docs/semantic-layer/evidence-model.md` 的 `SourceSnapshot`、`EvidenceItem`、`ReviewConclusion` 和 `ConfirmationRequest`。

### 4.1 P0 输入

| 输入对象 | 必需字段 | 典型来源 | 缺失后的处理 |
| --- | --- | --- | --- |
| `ConnectorGrant` | `connector`、`source_account_id`、`scopes`、`grant_status`、`token_expires_at` | 巨量引擎、聚光、美团合作中心、后台导出、SaaS | 授权失效时停止高置信复盘，生成重授权任务。 |
| `AdCampaign` | `ad_platform`、`ad_account_id`、`source_campaign_id`、`campaign_name`、`objective`、`linked_offer_ids`、`linked_store_ids`、`status` | 巨量本地推、巨量引擎、美团推广、聚光 | 无计划结构时只能做平台级消耗复盘，不能定位责任计划。 |
| `AdPerformance` | `date`、`cost_cent`、`impressions`、`clicks`、`conversions`、`report_template_id`、`attribution_note` | 广告 API、后台导出、BI 连接器 | 无报表口径时只展示消耗，不输出 ROI 结论。 |
| `Offer` | `offer_id`、`offer_name`、`platform_offer_refs`、`gross_margin_rule_id`、`mapping_confidence` | 平台套餐、团购券、POS 项目、ERP 商品 | 套餐未映射时不能做项目 ROI 和毛利线判断。 |
| `Store` | `store_id`、`platform_store_refs`、`mapping_confidence`、`capacity_profile_id` | 抖音 POI、美团门店、小红书门店、POS 门店 | 门店未映射时不能判断门店承接好坏。 |
| `Order` | `paid_at`、`paid_amount_cent`、`standard_order_status`、`offer_id`、`store_id` | 抖音、美团、小红书、POS | 无订单时广告只能看平台转化，不能判断真实成交。 |
| `Verification` | `verified_at`、`verified_amount_cent`、`verified_store_id`、`offer_id`、`verification_source` | 抖音核销、美团核销、POS 入账、人工核销表 | 无核销时不能判断到店效果，只能生成补核销证据任务。 |
| `Refund` | `requested_at`、`completed_at`、`refund_amount_cent`、`refund_status`、`offer_id` | 平台退款、POS 退货、客服售后表 | 无退款回补时不得输出净收入和毛利后 ROAS。 |
| `CostItem` / `MarginRule` | `amount_cent`、`cost_type`、`valid_from`、`confirmed_by`、`confidence` | ERP、财务表、老板确认 | 缺毛利规则时不得建议加码，只能让财务补规则。 |
| `CustomerSourceSignal` | `signal_type`、`source_channel`、`source_detail`、`captured_at`、`confidence` | SCRM、企微、电话、私信、飞书表、活动码 | unknown 高时不能把广告点击归因为到店，需补来源登记。 |
| `Task` | `status`、`owner_role`、`due_at`、`resolution_note`、`result_evidence_refs` | 上一次投流复盘任务台 | 无任务回写时不能判断上次调整是否有效。 |

### 4.2 P1 输入

| 输入对象 | 用途 | 进入高置信结论的条件 |
| --- | --- | --- |
| `AdCreative` / `ContentAsset` | 判断素材疲劳、封面/标题/卖点、挂券或组件状态 | 计划、素材、日期和投后指标可追溯，且与计划消耗关联。 |
| `SearchTermSignal` | 判断搜索承接、品牌词/套餐词变化 | 来源平台、关键词、日期、曝光/点击/成交或来源登记可追溯。 |
| `LeadSignal` / `Appointment` | 判断客资收集计划是否被客服和门店承接 | 线索、预约、处理人、到店或核销能形成证据链。 |
| `SettlementLedger` | 计算商家应收和净收入 | 账单、核销、退款和费用口径一致，财务已确认。 |
| `CreatorCollaboration` | 区分投流放量和达人/种草辅助影响 | 发布、挂券、投后数据和费用可追溯。 |
| `Review` | 判断广告带来的客群是否导致口碑或退款异常 | 评价时间、门店、项目和内容摘要可追溯，敏感信息已脱敏。 |

### 4.3 数据快照要求

每个平台每天至少生成一条广告 `SourceSnapshot`，并记录 `source_system`、`source_channel`、`source_account_id`、`time_range_start`、`time_range_end`、`captured_at`、`schema_version`、`report_template_id` 和 `quality_flags`。

建议快照命名：

```text
snap_oceanengine_ads_YYYYMMDD_0800
snap_meituan_promotion_YYYYMMDD_0800
snap_xiaohongshu_juguang_YYYYMMDD_0800
snap_pos_YYYYMMDD_0800
snap_manual_source_YYYYMMDD_0800
```

广告报表存在回补和刷新延迟时，复盘必须保留 `data_freshness = delayed` 或 `partial`。例如早上 08:00 的聚光报表只覆盖昨日部分转化，不能覆盖晚间 20:00 的完整复盘结论；美团后台只能导出门店级汇总时，计划级结论要降级。

## 5. 预检清单

| 检查项 | 通过标准 | 失败标记 | 失败处理 |
| --- | --- | --- | --- |
| 广告授权有效 | 广告账户 `grant_status = active`，scope 覆盖账户、计划和报表 | `scope_missing`、`expired` | 生成重授权或投手确认任务。 |
| 报表口径确认 | `report_template_id`、指标、维度、归因窗口和目标类型已由投手确认 | `report_metric_unconfirmed` | 只展示消耗和曝光，不给 ROI 结论。 |
| 计划映射 | 广告计划能映射到 `Offer`、`Store` 或活动 | `campaign_unmapped` | 不输出项目/门店 ROI，生成运营映射任务。 |
| 时间范围完整 | 广告、订单、核销、退款至少覆盖同一复盘日 | `partial_time_range` | 相关结论标注 `partial`。 |
| 毛利规则可用 | 核心投放套餐有有效 `MarginRule` | `margin_missing`、`margin_stale` | 不生成加码/停投草案，只生成财务确认任务。 |
| 退款回补可用 | 退款至少有近 7-30 日回补窗口 | `refund_backfill_missing` | 毛利后 ROAS 和净收入结论降级。 |
| 客资承接可追踪 | 线索、私信、电话或预约有处理状态 | `lead_followup_missing` | 客资类计划只判断线索成本，不判断到店效果。 |
| 上次任务回写 | 上次 P0/P1 投流任务有状态和结果证据 | `task_not_written_back` | 复盘开头展示未回写任务，分派运营补充。 |

预检失败不阻塞报告生成，但决定结论能否进入 `verified`。投流复盘尤其不能因为“广告后台显示 ROAS 高”就跳过核销、退款、毛利和门店承接检查。

## 6. 指标口径

### 6.1 广告事实指标

| 指标 | 公式 | 聚合时间 | 证据来源 | 结论限制 |
| --- | --- | --- | --- | --- |
| 广告消耗 | `sum(AdPerformance.cost_cent)` | 广告报表日期 | 巨量、美团、聚光、后台导出 | 只代表平台消耗事实，不代表经营收益。 |
| 曝光 | `sum(impressions)` | 广告报表日期 | 广告报表 | 可用于判断放量和素材分发，不代表到店。 |
| 点击 | `sum(clicks)` | 广告报表日期 | 广告报表 | 点击口径各平台不同，跨平台比较需谨慎。 |
| 点击率 | `clicks / impressions` | 广告报表日期 | 广告报表 | 主要用于素材和定向假设。 |
| 平台转化 | `sum(conversions)` | 平台归因窗口 | 广告报表 | 必须展示转化事件和归因窗口。 |
| 平台 CPA | `cost_cent / conversions` | 平台归因窗口 | 广告报表 | 无转化或转化事件不明时不得输出。 |
| 平台 ROAS | `platform_attributed_revenue / cost_cent` | 平台归因窗口 | 广告报表 | 只代表平台归因，不等同于核销或毛利。 |
| 线索成本 | `cost_cent / leads` | 广告报表或线索表时间 | 聚光客资、美团线索、客服登记 | 必须继续检查线索承接和到店。 |

### 6.2 经营联动指标

| 指标 | 公式 | 聚合时间 | 必需对象 | 结论限制 |
| --- | --- | --- | --- | --- |
| 支付联动 GMV | 投放关联 `Order.paid_amount_cent` | `paid_at` | `AdCampaign`、`Order`、`Offer` | 需要活动码、平台归因或套餐映射，不能硬归因。 |
| 核销联动 GMV | 投放关联 `Verification.verified_amount_cent` | `verified_at` | `AdCampaign`、`Verification`、`Store` | 最接近到店效果，但可能滞后支付。 |
| 核销/消耗比 | `verified_gmv / ad_cost` | 需说明核销窗口 | `AdPerformance`、`Verification` | 不是平台 ROAS，适合本地生活经营判断。 |
| 毛利后 ROAS | `gross_profit_cent / cost_cent` | 对齐广告、核销、退款、成本窗口 | `AdPerformance`、`Verification`、`Refund`、`MarginRule` | 缺毛利或退款回补时不得标为已证实。 |
| 退款侵蚀率 | `linked_refund_cent / linked_paid_or_verified_gmv` | 退款回补窗口 | `Refund`、`Order`、`Verification` | 适合识别低质量放量。 |
| 客资到店率 | `linked_verifications / leads` 或 `arrived_appointments / leads` | 线索创建到核销窗口 | `LeadSignal`、`Appointment`、`Verification` | 缺客服处理状态时只作为强假设。 |
| unknown 来源占比 | `unknown CustomerSourceSignal / all signals` | 到店或登记时间 | `CustomerSourceSignal` | unknown 高时不得升级广告归因。 |

### 6.3 对比基准

| 基准 | 用途 | 注意事项 |
| --- | --- | --- |
| 昨日 vs 前日 | 快速发现消耗、点击、线索、核销突变 | 活动启动、预算改动和平台学习期要标注。 |
| 昨日 vs 近 7 日均值 | 判断异常和素材疲劳 | 新计划样本不足时只做观察。 |
| 昨日 vs 上周同星期 | 处理周末、工作日和门店客流差异 | 节假日、天气、停业和团购可用期需排除或标注。 |
| 投放前后窗口 | 活动或新素材复盘 | 需要保持可比门店、套餐、预算和渠道口径。 |

## 7. 复盘模块

### 7.1 账户与授权

先确认广告账户是否能被合法读取。每个账户记录 `merchant_id`、`source_account_id`、`ad_platform`、授权人、授权范围、可见门店/项目、token 状态和报表模板。授权缺失时，复盘不能写“该平台无消耗”，只能写“缺少广告数据证据”。

### 7.2 计划与项目映射

广告计划必须尽量映射到 `Offer`、`Store`、活动或客资目标：

- 抖音/巨量：本地团购套餐、门店、直播/短视频素材、线索或经营目标。
- 美团：门店推广、点金推广、团购项目、入店和下单转化。
- 小红书聚光：种草、搜索、客资收集、商品销量、直播推广、门店或落地页表单。

无法映射的计划仍可展示消耗，但不能进入套餐 ROI、门店承接和毛利判断。

### 7.3 消耗与投放效率

先看事实：消耗、曝光、点击、平台转化、线索和平台 ROAS 是否异常。再看经营联动：订单、核销、退款、客资、来源登记和门店承接是否同步变化。最后看动作边界：只要缺毛利、退款或核销证据，就只能生成核查和确认任务。

### 7.4 素材与搜索承接

素材复盘看创意维度的曝光、点击、转化、互动、挂券、封面/标题/卖点和疲劳信号。搜索承接看品牌词、套餐词、门店词和用户来源登记是否变化。小红书种草和达人内容带来的搜索提升，只能作为辅助影响证据；必须结合预约、订单、核销或客户口述才可升级。

### 7.5 毛利与退款

投流不是只看 ROAS。每个可建议加码或降预算的计划，都必须检查：

- 套餐售价、折扣、平台服务费、达人佣金和履约成本。
- 关联订单、核销和退款回补窗口。
- 商家应收或账单口径是否确认。
- 门店是否有足够产能承接放量。

如果广告消耗高、平台 ROAS 高但核销低或退款高，结论应写为强假设或待确认，不得直接写“广告有效”。

### 7.6 门店和客资承接

本地生活广告常见问题不是点击不够，而是到店承接断在客服、预约、前台、排班、券码核销或门店体验。投流复盘必须把高消耗计划关联到门店维度，看预约未到店、未核销、差评、退款、排班和员工话术。

## 8. 异常规则

| 异常 | 触发条件 | 默认置信度 | 优先角色 | 默认任务 |
| --- | --- | --- | --- | --- |
| 消耗突增无核销 | 广告消耗高于 7 日均值 20% 以上，核销 GMV 未增长或下降 | `strong_hypothesis` | `ad_operator`、`operations` | 检查计划、素材、落地页、套餐映射和核销滞后。 |
| 平台 ROAS 高但核销低 | 平台归因成交上升，核销/收银/POS 未同步 | `needs_confirmation` | `ad_operator`、`finance` | 核查归因窗口、退款、核销延迟和账单。 |
| 超毛利线 | 计划消耗超过可投毛利阈值，或毛利后 ROAS 低于商家阈值 | `strong_hypothesis` | `finance`、`boss`、`ad_operator` | 财务确认毛利，生成降预算或暂停草案。 |
| 线索积压 | 线索增长但客服未跟进、预约未创建或到店率下降 | `verified` 或 `strong_hypothesis` | `customer_service`、`operations` | 客服补处理状态，运营检查承接 SOP。 |
| 素材疲劳 | 同一素材近 7 日点击率、转化率或互动率连续下降且频次升高 | `strong_hypothesis` | `ad_operator`、`operations` | 生成素材替换或复拍任务。 |
| 退款侵蚀 | 投放关联套餐退款率高于基准 30% 以上，或退款集中在单门店 | `needs_confirmation` | `customer_service`、`store_manager`、`finance` | 补退款原因和门店体验证据。 |
| 门店承接不足 | 高消耗门店核销未提升，同时预约、排班、差评或未核销池异常 | `strong_hypothesis` | `store_manager` | 店长确认排班、话术、预约和核销流程。 |
| 报表口径缺失 | 缺少归因窗口、转化事件、报表模板或计划映射 | `needs_confirmation` | `ad_operator`、`data_owner` | 补报表口径或重导报表。 |
| 搜索承接断层 | 小红书/达人/广告互动上升，但美团/抖音搜索或来源登记无承接 | `needs_confirmation` | `operations`、`customer_service` | 补来源登记，检查搜索词和团购承接页。 |
| 上次调整无回写 | 上次预算/素材/门店任务到期但没有结果证据 | `verified` | `operations` | 补任务处理结果和新快照。 |

阈值应支持商家配置。小样本商家必须设置绝对值下限，例如“消耗至少 300 元、核销差异至少 5 单或 500 元”，避免 1 单波动触发 P1。

## 9. 输出结构

投流复盘输出固定为七个部分。

```markdown
# YYYY-MM-DD 本地生活投流复盘

## 1. 先看结论
## 2. 数据覆盖与口径
## 3. 投流事实
## 4. 经营联动
## 5. 已证实结论
## 6. 强假设
## 7. 待确认和任务
## 8. 上次投流任务回写
```

### 9.1 先看结论

最多 5 条，每条必须包含优先级、平台/计划/门店/套餐、负责人角色、置信度和下一步动作。

示例：

```text
P1｜投手今日 18:00 前核查抖音暑期套餐计划：昨日消耗较 7 日均值上升 31%，但抖音核销和 POS 入账未同步增长；当前是强假设，需结合退款回补和毛利线后再决定是否降预算。
```

禁止写法：

```text
投流效果不好，需要优化。
```

### 9.2 数据覆盖与口径

必须写清：

- 哪些广告平台、广告账户、计划和日期已同步。
- 每个平台的报表模板、转化事件、归因窗口和刷新时间。
- 哪些订单、核销、退款、毛利、客资和来源数据已覆盖。
- 哪些字段缺失，影响哪些结论。

### 9.3 投流事实

按平台和计划展示消耗、曝光、点击、平台转化、线索、平台 ROAS 和主要变化。只写事实，不解释原因。

### 9.4 经营联动

把广告事实与支付、核销、退款、毛利、客资、来源和门店承接关联。每条关联都要标注证据强度。例如“抖音计划消耗上升 + 暑期套餐核销未升”是强假设；“平台报表显示成交上升”不是已证实核销增长。

### 9.5 结论分层

| 分层 | 要求 | 可生成任务 |
| --- | --- | --- |
| 已证实 | 广告事实和经营事实互相印证，关键冲突已解释 | `check`、`execute_draft`、`follow_up`、`escalate` |
| 强假设 | 多条证据方向一致，但缺毛利、退款、承接或口径确认 | `check`、`confirm`、`fill_data`、带审批的 `execute_draft` |
| 待确认 | 单一平台事实、缺字段、冲突未解释或主要依赖人工口述 | `confirm`、`fill_data`、`check` |

## 10. 结论对象结构

```json
{
  "conclusion_id": "conclusion_ad_20260702_campaign_001",
  "review_id": "ad_review_20260702",
  "workflow_type": "ad_review",
  "business_question": "抖音暑期套餐计划昨日是否应该降预算？",
  "statement": "昨日该计划消耗较近 7 日均值上升 31%，但关联套餐核销 GMV 和 POS 入账未同步增长；当前只能判断为消耗效率下降的强假设，需补退款回补和毛利线后再生成降预算草案。",
  "confidence": "strong_hypothesis",
  "evidence_refs": [
    {
      "evidence_id": "ev_20260702_oceanengine_spend_001",
      "source_system": "oceanengine",
      "source_object": "ad_campaign",
      "source_field": "cost_cent",
      "time_range": "2026-07-01",
      "snapshot_id": "snap_oceanengine_ads_20260702_0800",
      "interpretation": "计划消耗显著高于近 7 日均值。"
    },
    {
      "evidence_id": "ev_20260702_douyin_verify_offer_001",
      "source_system": "douyin_life",
      "source_object": "verification",
      "source_field": "verified_amount_cent",
      "time_range": "2026-07-01",
      "snapshot_id": "snap_douyin_life_20260702_0800",
      "interpretation": "关联套餐核销 GMV 未同步增长。"
    }
  ],
  "conflicting_evidence_refs": [],
  "missing_evidence": ["退款回补窗口", "最新毛利规则", "投手确认的转化事件"],
  "recommended_actions": [
    "生成投手核查任务，今日 18:00 前确认计划、素材、定向和报表口径。",
    "生成财务确认任务，补齐该套餐毛利线后再决定是否降预算。"
  ],
  "created_at": "2026-07-02T09:00:00+08:00"
}
```

## 11. 任务生成规则

投流复盘只生成 `docs/action-orchestration/tasks.md` 定义的任务，不直接执行平台动作。

| 场景 | 默认任务类型 | 负责人 | 验收标准 |
| --- | --- | --- | --- |
| 消耗异常 | `check` | `ad_operator` | 补计划、素材、定向、预算、报表口径说明。 |
| 毛利缺失 | `fill_data` / `confirm` | `finance`、`boss` | 补套餐成本、佣金、平台费和可投毛利线。 |
| 需要降预算/暂停 | `execute_draft` | `ad_operator`，确认人为 `boss`/`operations` | 只生成草案；人工审批后由投手在平台执行。 |
| 客资未承接 | `check` / `follow_up` | `customer_service` | 线索处理状态、预约和到店结果回写。 |
| 门店承接不足 | `check` | `store_manager` | 补排班、预约、核销、员工话术或门店异常说明。 |
| 报表缺字段 | `fill_data` | `data_owner`、`ad_operator` | 重新同步或导出，补 `report_template_id`。 |
| 上次调整待验证 | `follow_up` | `operations` | 新快照能证明调整后的消耗、核销、退款或毛利变化。 |

### 11.1 不允许自动执行的动作

- 自动暂停、开启或修改广告计划。
- 自动改预算、出价、定向、人群包或投放目标。
- 自动替换素材、发布内容或改落地页。
- 自动创建小红书蒲公英合作、达人加热或私信达人。
- 自动改团购套餐、价格、库存、可用门店或核销规则。
- 自动把平台推荐应用到广告账户。

## 12. 角色分工

| 角色 | 投流复盘中负责什么 | 不负责什么 |
| --- | --- | --- |
| `boss` | 高金额预算、停投/加码审批、毛利和策略取舍 | 日常导表和计划细节排查。 |
| `operations` | 组织复盘、确认套餐/门店/活动映射、推动任务回写 | 单独判断广告账户技术细节。 |
| `ad_operator` | 计划、预算、出价、素材、报表口径、平台建议和执行草案 | 单独判断真实核销、毛利和门店承接。 |
| `store_manager` | 到店核销、预约、排班、员工话术、差评和门店产能 | 广告归因和平台报表配置。 |
| `customer_service` | 线索、电话、私信、企微、预约和客户来源登记 | 预算决策和素材投放。 |
| `finance` | 毛利规则、退款、平台费、佣金、账单和可投毛利线 | 素材创意判断。 |
| `creator_bd` | 达人内容是否与投流叠加、是否挂券、是否有投后数据 | 广告出价和账户操作。 |
| `data_owner` | 广告同步、报表模板、字段映射、快照完整性 | 经营动作执行。 |

## 13. 报告样例

```markdown
# 2026-07-02 本地生活投流复盘

## 1. 先看结论

1. P1｜投手 18:00 前核查抖音暑期套餐计划：昨日消耗较近 7 日均值上升 31%，但抖音核销和 POS 入账未同步增长，当前是强假设。
2. P1｜财务今日补暑期套餐毛利线：该计划已连续 2 天消耗超过 800 元，但缺平台费和履约成本，不能输出加码或停投结论。
3. P2｜客服补小红书客资承接：聚光客资成本下降，但 42% 线索无处理状态，无法判断是否带来到店。

## 2. 数据覆盖与口径

- 已同步：巨量本地推、聚光、美团推广昨日广告报表；抖音、美团核销；POS 入账；飞书来源表。
- 缺口：小红书线索处理状态不完整；暑期套餐毛利规则过期；美团推广只有门店级导出，无计划级明细。
- 归因限制：广告平台转化均为平台归因，不等同于线下核销。

## 3. 投流事实

- 抖音暑期套餐计划消耗上升，点击率稳定，平台转化未明显提升。
- 聚光搜索计划线索成本下降，但线索跟进状态缺失。
- 美团推广门店级消耗稳定，入店转化下降，核销未同步下降。

## 4. 经营联动

- 抖音暑期套餐：消耗上升，支付订单小幅增长，核销和 POS 入账未增长；退款回补缺失。
- 小红书聚光：客资增加，但客服未回写预约和到店，不能判断真实效果。

## 5. 已证实结论

- 上次 P1 素材替换任务已执行，替换后计划点击率恢复到近 7 日均值以上；仍需观察核销。

## 6. 强假设

- 抖音暑期套餐计划可能出现消耗效率下降。证据：消耗升、核销未升；缺口：毛利和退款回补。

## 7. 待确认和任务

| 优先级 | 任务 | 负责人 | 截止 | 验收 |
| --- | --- | --- | --- | --- |
| P1 | 核查抖音暑期套餐计划 | ad_operator | 今日 18:00 | 补计划、素材、定向和转化口径说明 |
| P1 | 确认暑期套餐可投毛利线 | finance | 今日 18:00 | 补成本、平台费、佣金和老板确认 |
| P2 | 补小红书客资处理状态 | customer_service | 明日 12:00 | 每条线索有处理状态、预约或无法联系原因 |

## 8. 上次投流任务回写

- 已完成：替换抖音素材 A，点击率恢复；核销效果继续观察 3 天。
- 未完成：美团推广计划级报表未导出，保留 data_owner P2 任务。
```

## 14. 校验清单

| 校验项 | 通过标准 |
| --- | --- |
| 来源 | 外部广告、交易、核销、退款、毛利和来源证据均有 `SourceSnapshot`。 |
| 口径 | 每个平台写明报表模板、转化事件、归因窗口和刷新时间。 |
| 分层 | 结论只使用 `verified`、`strong_hypothesis`、`needs_confirmation`。 |
| 毛利 | 加码、降预算、暂停草案必须有毛利、退款或明确缺口。 |
| 归因 | 不把平台 ROAS、点击、曝光、互动单独写成真实到店效果。 |
| 门店 | 高消耗计划必须检查门店、核销、预约和承接证据。 |
| 任务 | 每条任务有 owner、priority、due_at、evidence_refs、human_confirmation 和 expected_outcome。 |
| 高风险动作 | 停投、改预算、改价、改套餐、改素材发布只生成草案或确认任务。 |
| 回写 | 上次 P0/P1 投流任务必须展示状态；未回写则生成运营补回写任务。 |

## 15. 第一版验收标准

`ad-review.md` 第一版可用的标准：

1. 给定巨量/抖音、美团、小红书聚光、POS、SCRM、飞书表或人工 CSV 的广告和经营数据，能稳定生成结构一致的投流复盘。
2. 广告消耗、曝光、点击、平台转化、线索、支付、核销、退款、毛利、客户来源和门店承接都有明确口径。
3. 任意结论都能追溯到 `EvidenceItem` 和 `SourceSnapshot`，证据不足时只生成补证据或人工确认任务。
4. 任意预算、停投、加码、素材替换、套餐调整和达人加热建议都只能落成 `Task.execute_draft` 或确认任务。
5. 老板、运营负责人和投手能用这份复盘决定“今天先查哪几个计划、哪些预算草案需要审批、哪些数据缺口影响判断”。

## 16. 暂缓事项

第一版暂不做以下能力：

- 不做自动投放、自动停投、自动改预算、自动出价、自动改定向。
- 不做跨平台自动归因或多触点归因模型，只保留证据和置信度。
- 不做完整广告 BI 看板和复杂可视化。
- 不把平台建议或 AI 解释当作证据。
- 不自动发布素材、笔记、短视频、私信或达人合作单。
- 不绕过广告平台、商家后台或 SaaS 的权限和风控。
