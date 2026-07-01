# 统一经营对象和字段口径

更新时间：2026-07-01

## 1. 定位

统一经营对象是连接器层和复盘层之间的翻译层。它不替代抖音来客、美团商家后台、小红书千帆、收银、ERP、SCRM 或飞书表格，也不把不同系统的字段直接拼成一张大宽表。它负责把平台事实、商家事实、广告归因、达人辅助影响和人工确认记录映射到一套稳定对象，并保留来源、口径、时间范围和证据引用。

本项目的定位是平台后台和商家已有 SaaS 之上的经营复盘层、决策证据层和行动分派层。因此语义层的第一版目标不是“字段越多越好”，而是让每日复盘、投流复盘、达人复盘和任务分派能稳定回答这些问题：同一个门店、套餐、订单、核销、退款、广告计划、达人内容和客户来源，在不同系统中分别叫什么；哪些字段能被官方或 SaaS 证据支持；哪些字段只是推断；哪些字段必须由运营、店长、财务或老板确认后才能进入经营结论。

## 2. 外部资料核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 抖音生活服务门店信息查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/life.capacity.shop/shop.query | 2026-07-01 | 生活服务能力以已认领门店、POI、商户授权和能力权限为边界。 | `Store` 不能只有门店名，必须保留平台门店 ID、商家内部门店 ID、授权账号和映射置信度。 |
| 抖音生活服务订单查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/order.query/query | 2026-07-01 | 订单详情查询围绕订单 ID、第三方订单号、订单状态和商户授权展开。 | `Order` 需要同时保存来源订单号、第三方订单号、标准状态、原始状态和证据快照。 |
| 抖音生活服务退款单列表：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/groupon-refund/refund-list-query | 2026-07-01 | 退款单按状态、商户、创建或完成时间查询，存在分页、限流和延迟。 | `Refund` 要按独立对象建模，不能只作为订单状态字段；日报要保留回补窗口和数据新鲜度。 |
| 美团技术服务合作中心：https://developer.meituan.com/ | 2026-07-01 | 到店、团购、核销类能力通常需要合作中心、服务商、商家授权和场景能力。 | `ConnectorGrant`、`Verification`、`SettlementLedger` 必须保留授权主体、门店/项目映射和接口能力状态。 |
| 美团团购券查询入口：https://developer.meituan.com/docs/api/tuangou-coupon-queryListByDate | 2026-07-01 | 团购券是到店履约的关键对象，完整字段需登录合作中心和开通能力后核验。 | 语义层第一版要保留 `Coupon`/券码状态，但明文券码不进入复盘报告。 |
| 小红书电商开放平台文档中心：https://open.xiaohongshu.com/document/developer/file/4 | 2026-07-01 | 文档中心覆盖授权、签名、限流、消息推送、服务市场审核和数据安全材料。 | 小红书对象要拆分千帆交易、聚光广告、蒲公英达人合作，不能用一个 `xiaohongshu_order` 泛化所有事实。 |
| 小红书聚光开放平台入门：https://ad.xiaohongshu.com/openApiDoc?articleId=2777 | 2026-07-01 | Marketing API 用于把客户自有平台和广告投放平台整合，形成广告数据闭环。 | `AdCampaign` 和 `AdPerformance` 只证明投放表现和平台归因，不直接证明真实到店或核销。 |
| 飞书多维表格概述：https://open.feishu.cn/document/server-docs/docs/bitable-v1/bitable-overview?lang=zh-CN | 2026-07-01 | 多维表格用 `app_token`、`table_id` 和记录承载结构化业务台账。 | 人工来源、达人履约、毛利规则和门店异常应保存表、字段、记录 ID、维护人和更新时间。 |
| 企业微信客户详情 API：https://developer.work.weixin.qq.com/document/path/92114 | 2026-07-01 | 客户详情和来源受客户联系权限、应用可见范围和跟进人范围限制。 | `CustomerSourceSignal` 必须区分企微添加来源、客户口述来源、平台归因和员工登记来源。 |
| 银豹开放平台销售单据 API：https://pospal.cn/openplatform/ticketapi.html | 2026-07-01 | 销售单据可按单号、uid、会员、退货、网单号和分页回传参数查询。 | `MerchantOrder` 是商家侧真实到店和收银证据，不能被平台支付订单替代。 |
| Square Orders API：https://developer.squareup.com/docs/orders-api/what-it-does | 2026-07-01 | 成熟 POS/支付 API 把订单、line item、税费、折扣、履约、支付和退款分对象处理。 | 本项目应把订单、核销、退款、费用和履约拆开，不用单一 GMV 字段承载全部经营含义。 |
| Shopify Admin API order 与 return/refund 文档：https://shopify.dev/docs/api/admin-graphql/latest/objects/Order 和 https://shopify.dev/docs/api/admin-graphql/latest/objects/Return | 2026-07-01 | 成熟电商 API 将订单、退款、退货、履约和金额集拆成不同对象并保留状态流转。 | `Refund`、`Verification`、`SettlementLedger` 应独立建模，历史净收入允许因退款回补而重算。 |
| HubSpot CRM Associations API：https://developers.hubspot.com/docs/api-reference/crm-associations-v3/guide | 2026-07-01 | CRM 对象之间通过 association 表达联系人、公司、交易和活动的关系。 | 客户来源、预约、核销、会员和达人内容之间应通过证据化关联表达，避免把弱关联写成确定归因。 |
| Microsoft Power BI 语义模型文档：https://learn.microsoft.com/power-bi/transform-model/desktop-relationships-understand 和 https://learn.microsoft.com/power-bi/transform-model/desktop-measures | 2026-07-01 | BI 语义模型强调表关系、度量值和口径定义，而不是只堆字段。 | 本项目要把核心指标写成可复用口径，复盘模板引用指标定义，不在每份报告里重新解释 GMV。 |

## 3. 设计原则

第一版语义层遵循五条原则。

一是对象先于平台。`Order`、`Verification`、`Refund`、`Offer`、`AdCampaign` 等对象按经营含义定义，平台字段只是来源映射。抖音订单、美团券、小红书订单和 POS 销售单据不能各自生成一套复盘逻辑。

二是来源不被抹平。每个对象都必须保存 `source_system`、`source_object_id`、`source_snapshot_id` 和 `evidence_ids`。平台事实、商家事实、人工记录和推断指标可以关联，但不能提前合并成一个所谓真相字段。

三是金额口径固定。第一版统一以 `*_cent` 保存金额，币种默认 `CNY`。报告里可以展示元，但对象层不保存浮点金额。支付 GMV、核销 GMV、账单应收、退款后净收入和毛利必须分字段。

四是时间口径显式。支付时间、核销时间、退款申请时间、退款完成时间、账单日期、广告报表日期、内容发布时间、人工登记时间不能混用。复盘模板必须说明每个指标用哪个时间字段聚合。

五是人工确认是对象属性，不是备注。门店映射、项目映射、毛利规则、客户来源、达人履约和高风险动作都要保存确认人、确认时间、确认状态和置信度，供证据模型和任务模型引用。

## 4. 通用字段

除特殊说明外，所有核心对象建议包含以下通用字段。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `id` | string | 是 | 内部统一 ID，建议按对象前缀生成，例如 `store_`、`offer_`、`order_`。 |
| `merchant_id` | string | 是 | 内部商家 ID，是多商家隔离的第一边界。 |
| `source_system` | enum | 是 | `douyin_life`、`douyin_shop`、`meituan`、`xiaohongshu_qianfan`、`xiaohongshu_juguang`、`xiaohongshu_pgy`、`pos`、`erp`、`scrm`、`manual_sheet` 等。 |
| `source_account_id` | string | 否 | 来源账号、店铺、商户、广告账户、SaaS 租户或表格 app。 |
| `source_object_id` | string | 否 | 来源系统对象 ID；没有稳定 ID 时保存导出行号、表格记录 ID或 hash。 |
| `source_snapshot_id` | string | 是 | 对应 `SourceSnapshot`，用于追溯原始 API、导出文件、截图或表格记录。 |
| `evidence_ids` | array | 是 | 该对象生成或更新所依赖的 `EvidenceItem`。 |
| `data_freshness` | enum | 是 | `fresh`、`delayed`、`backfilled`、`partial`、`unknown`。 |
| `quality_flags` | array | 是 | `field_missing`、`mapping_missing`、`amount_diff`、`scope_missing`、`manual_only`、`pii_redacted` 等。 |
| `created_at` | datetime | 是 | 内部创建时间。 |
| `updated_at` | datetime | 是 | 内部更新时间。 |

## 5. 核心枚举

| 枚举 | 取值 | 用途 |
| --- | --- | --- |
| `platform` | `douyin_life`、`douyin_shop`、`meituan`、`dianping`、`xiaohongshu`、`pos`、`erp`、`scrm`、`manual` | 标记经营事实来源平台或系统。 |
| `business_line` | `local_life_groupbuy`、`voucher`、`appointment_service`、`instant_retail`、`ecommerce`、`offline_pos`、`ad_marketing`、`creator_seeding` | 区分同一平台下的业务线，避免把到店核销和电商发货混合。 |
| `mapping_confidence` | `confirmed`、`probable`、`conflict`、`unmapped` | 门店、套餐、员工、客户来源等映射状态。 |
| `source_fact_type` | `platform_fact`、`merchant_fact`、`ad_attribution`、`creator_signal`、`manual_record`、`derived_metric`、`data_gap` | 与证据模型中的证据类型对齐。 |
| `object_confidence` | `verified`、`strong_hypothesis`、`needs_confirmation` | 对象是否足以进入确定结论。 |

## 6. Merchant

`Merchant` 是商家主体，不等同于平台账号。一个商家可以拥有多个平台账号、多个门店、多个广告账户和多个 SaaS 租户。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `merchant_id` | string | 是 | 内部商家 ID。 |
| `merchant_name` | string | 是 | 商家或品牌名称。 |
| `legal_entity_name` | string | 否 | 企业主体；用于授权、合同和合规审计。 |
| `business_categories` | array | 是 | 餐饮、美业、健身、亲子、摄影、宠物、维修、教育体验、医美咨询等。 |
| `operating_regions` | array | 否 | 城市、商圈或区域。 |
| `system_inventory_status` | enum | 是 | `not_started`、`partial`、`completed`，表示 POS/ERP/SCRM/表格盘点是否完成。 |
| `primary_owner_role` | enum | 是 | `boss`、`operations`、`agency_manager` 等。 |

验收标准：能说明该商家有哪些抖音、美团、小红书、POS、ERP、SCRM 和人工表来源；不能把不同商家的授权、门店和任务混在一起。

## 7. ConnectorGrant

`ConnectorGrant` 记录一次外部系统授权或可用数据出口，是所有同步和证据的权限边界。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `grant_id` | string | 是 | 授权记录 ID。 |
| `connector` | enum | 是 | `douyin_life_api`、`meituan_api`、`xiaohongshu_qianfan_api`、`pospal_api`、`feishu_bitable`、`manual_csv` 等。 |
| `developer_type` | enum | 是 | `service_provider`、`merchant_self_built`、`merchant_internal`、`table_owner`、`manual_import`。 |
| `scopes` | array | 是 | 授权范围，按对象读写拆分。 |
| `visible_store_ids` | array | 否 | 来源系统可见门店。 |
| `visible_staff_ids` | array | 否 | SCRM/POS 可见员工或跟进人。 |
| `token_expires_at` | datetime | 否 | 令牌过期时间；导出或人工表可为空。 |
| `grant_status` | enum | 是 | `active`、`expired`、`revoked`、`scope_missing`、`blocked_by_review`、`quota_exhausted`。 |
| `confirmed_by` | string | 否 | 老板、运营负责人或系统 owner。 |
| `confirmed_at` | datetime | 否 | 授权确认时间。 |

验收标准：每条 API、导出、表格或人工数据都能追到授权或数据提供人；授权失效时生成重授权或补数据任务，而不是把缺数据解释成经营下降。

## 8. Store

`Store` 是经营复盘的门店对象。它用于门店承接、核销归属、评价、员工动作、产能和区域表现。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `store_id` | string | 是 | 内部门店 ID。 |
| `store_name` | string | 是 | 统一展示名称。 |
| `platform_store_refs` | array | 是 | 抖音 POI、美团/点评门店、小红书店铺/门店、POS 门店、ERP 组织等引用。 |
| `merchant_store_code` | string | 否 | 商家内部编码。 |
| `city` / `district` / `trade_area` | string | 否 | 城市、行政区、商圈。 |
| `address` | string | 否 | 地址，报告可脱敏到商圈。 |
| `business_category` | string | 是 | 门店业态。 |
| `operating_status` | enum | 是 | `open`、`paused`、`closed`、`unknown`。 |
| `capacity_profile_id` | string | 否 | 产能规则，如每日可接待人次、项目工位、技师排班。 |
| `mapping_confidence` | enum | 是 | `confirmed`、`probable`、`conflict`、`unmapped`。 |
| `confirmed_by` / `confirmed_at` | string/datetime | 否 | 门店映射确认人和时间。 |

门店映射规则：抖音 POI、美团门店、点评门店、POS 门店和 ERP 组织只有在名称、地址、城市、商圈或人工确认一致时才能合并到同一个 `store_id`。如果一个平台门店对应多个线下门店，必须标记为 `conflict`，核销进入待确认池，不参与门店排名。

## 9. Offer

`Offer` 是套餐、团购券、代金券、次卡、门票、预约服务、无物流商品或线下服务项目的统一对象。它回答“商家到底卖的是什么，以及能不能计算毛利”。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `offer_id` | string | 是 | 内部项目 ID。 |
| `offer_name` | string | 是 | 统一项目名。 |
| `offer_type` | enum | 是 | `package`、`voucher`、`times_card`、`ticket`、`appointment`、`no_logistics_service`、`retail_item`、`other`。 |
| `platform_offer_refs` | array | 是 | 抖音商品、美团团购项目、小红书商品/SKU、POS 商品、ERP 商品等引用。 |
| `sale_price_cent` | integer | 否 | 对外售价；多 SKU 时保存默认或最低售价，明细放在 `OfferSku`。 |
| `face_value_cent` | integer | 否 | 代金券或券面额。 |
| `applicable_store_ids` | array | 否 | 可用门店。 |
| `merchant_item_id` | string | 否 | POS/ERP 商品或服务项目。 |
| `gross_margin_rule_id` | string | 否 | 对应毛利规则。 |
| `valid_from` / `valid_to` | datetime | 否 | 售卖或可用周期。 |
| `mapping_confidence` | enum | 是 | `confirmed`、`probable`、`conflict`、`unmapped`。 |

项目映射规则：平台套餐必须映射到收银项目或财务确认的毛利规则后，才能输出毛利、ROAS 或加码建议。没有毛利规则时，复盘只能谈 GMV、核销和退款，不能谈利润。

## 10. Order

`Order` 表示支付或下单事实。它不等同于核销，也不等同于真实到店。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `order_id` | string | 是 | 内部订单 ID。 |
| `platform` | enum | 是 | 来源平台或系统。 |
| `business_line` | enum | 是 | 到店团购、预约服务、电商、线下 POS 等。 |
| `source_order_id` | string | 是 | 平台订单号、POS 单据号或表格记录 ID。 |
| `third_party_order_id` | string | 否 | 与 POS、ERP 或平台互通的外部订单号。 |
| `store_id` | string | 否 | 下单或归属门店；无法确定时为空并生成映射任务。 |
| `offer_id` | string | 否 | 对应项目；无法确定时为空。 |
| `customer_hash` | string | 否 | 脱敏客户 ID，不保存明文手机号或微信号。 |
| `paid_at` | datetime | 否 | 支付时间。 |
| `created_at_source` | datetime | 否 | 来源系统创建时间。 |
| `source_order_status` | string | 是 | 来源状态原文。 |
| `standard_order_status` | enum | 是 | `created`、`paid`、`cancelled`、`partially_refunded`、`refunded`、`completed`、`unknown`。 |
| `paid_amount_cent` | integer | 否 | 实付金额。 |
| `gross_amount_cent` | integer | 否 | 原价或应收金额。 |
| `discount_amount_cent` | integer | 否 | 优惠金额。 |
| `coupon_count` | integer | 否 | 订单内券数。 |

订单聚合规则：支付 GMV 使用 `paid_at` 和 `paid_amount_cent`；核销 GMV 不能从 `Order` 计算，必须使用 `Verification`。小红书广告转化订单、抖音支付订单、美团团购券和 POS 单据可以关联，但默认不互相覆盖。

## 11. Coupon

`Coupon` 表示团购券、券码、次卡权益或核销凭证。第一版只保存脱敏标识和状态，不在报告中展示明文券码。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `coupon_id` | string | 是 | 内部券 ID。 |
| `source_coupon_id_hash` | string | 是 | 来源券码或券 ID 的 hash。 |
| `order_id` | string | 否 | 关联订单。 |
| `offer_id` | string | 否 | 关联项目。 |
| `coupon_status` | enum | 是 | `issued`、`available`、`verified`、`expired`、`refunded`、`cancelled`、`unknown`。 |
| `valid_from` / `valid_to` | datetime | 否 | 可用期。 |
| `verified_at` | datetime | 否 | 已核销时的核销时间。 |
| `verified_store_id` | string | 否 | 已核销门店。 |

券对象的价值是解释状态链：已支付但未核销、已核销但账单未生成、已退款或撤销、跨店核销、过期未用。复盘不能只看订单金额。

## 12. Verification

`Verification` 是到店核销、服务履约或券码使用事实。它是本地生活复盘中比订单更接近“真实到店”的对象。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `verification_id` | string | 是 | 核销事件 ID。 |
| `coupon_id` | string | 否 | 关联券。 |
| `order_id` | string | 否 | 关联订单。 |
| `offer_id` | string | 否 | 关联项目。 |
| `verified_store_id` | string | 是 | 实际核销门店。 |
| `verified_at` | datetime | 是 | 核销时间。 |
| `verified_amount_cent` | integer | 否 | 核销金额或入账金额，需标注来源口径。 |
| `coupon_count` | integer | 否 | 核销张数。 |
| `operator_id` | string | 否 | POS、前台、收银员或系统操作员。 |
| `settlement_status` | enum | 否 | `not_generated`、`estimated`、`settled`、`exception`、`unknown`。 |
| `verification_source` | enum | 是 | `platform_api`、`merchant_backend_export`、`pos_ticket`、`manual_record`。 |
| `object_confidence` | enum | 是 | 依据平台、POS、账单是否互相印证而定。 |

核销口径规则：核销 GMV 按 `verified_at` 聚合。若只有平台核销而没有 POS 入账，结论最多是平台事实；若平台核销、POS 单据和账单一致，可升级为高置信度经营事实。

## 13. Refund

`Refund` 表示退款、售后、撤销核销、退货或反结账。它必须独立于订单和核销，因为退款常常晚于支付和核销发生。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `refund_id` | string | 是 | 内部退款 ID。 |
| `source_refund_id` | string | 是 | 来源退款单、售后单、撤销单或 POS 退货单。 |
| `order_id` | string | 否 | 关联订单。 |
| `verification_id` | string | 否 | 关联核销。 |
| `offer_id` | string | 否 | 关联项目。 |
| `refund_status` | enum | 是 | `requested`、`processing`、`approved`、`rejected`、`completed`、`cancelled`、`unknown`。 |
| `requested_at` | datetime | 否 | 申请时间。 |
| `completed_at` | datetime | 否 | 完成时间。 |
| `refund_amount_cent` | integer | 是 | 退款金额。 |
| `refund_reason` | string | 否 | 原始原因脱敏或分类后保存。 |
| `handled_by` | string | 否 | 客服、店长、系统或平台。 |
| `freshness_note` | string | 否 | 回补、延迟或账务重算说明。 |

退款聚合规则：退款率按复盘问题选择分母。若分析“当日支付质量”，用支付订单对应的后续退款回补；若分析“当日现金流”，用 `completed_at` 统计当日完成退款。报告必须说明采用哪种口径。

## 14. SettlementLedger

`SettlementLedger` 表示账单、分账、商家应收、平台费用、达人佣金、补贴和对账状态。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `ledger_id` | string | 是 | 对账行 ID。 |
| `source_bill_id` | string | 否 | 平台账单、SaaS 对账单或财务单据。 |
| `bill_date` | date | 是 | 账单日期。 |
| `store_id` | string | 否 | 结算归属门店。 |
| `offer_id` | string | 否 | 结算归属项目。 |
| `order_id` / `verification_id` | string | 否 | 可关联时保存。 |
| `gross_amount_cent` | integer | 否 | 券售价、核销金额或原始账单金额。 |
| `merchant_receivable_cent` | integer | 否 | 商家应收。 |
| `platform_fee_cent` | integer | 否 | 平台服务费、佣金或手续费。 |
| `subsidy_cent` | integer | 否 | 平台或商家补贴。 |
| `creator_commission_cent` | integer | 否 | 达人佣金或推广佣金。 |
| `settlement_status` | enum | 是 | `pending`、`estimated`、`settled`、`exception`、`unknown`。 |
| `reconciliation_status` | enum | 是 | `matched`、`amount_diff`、`missing_platform`、`missing_saas`、`not_checked`。 |

净收入规则：`net_revenue_cent = merchant_receivable_cent - refund_amount_cent - known_cost_items` 只在账单、退款和成本均有证据时作为高置信度结论；缺账单时只能输出估算。

## 15. AdCampaign 与 AdPerformance

广告对象分两层：`AdCampaign` 表示账户、计划、单元、创意结构；`AdPerformance` 表示某个日期或时间段的报表事实。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `ad_campaign_id` | string | 是 | 内部广告计划 ID。 |
| `ad_platform` | enum | 是 | `oceanengine`、`meituan_promotion`、`xiaohongshu_juguang`、`other`。 |
| `ad_account_id` | string | 是 | 广告账户。 |
| `source_campaign_id` | string | 是 | 来源计划、项目或推广 ID。 |
| `campaign_name` | string | 否 | 计划名称。 |
| `objective` | enum | 否 | `sales`、`lead`、`traffic`、`content_seeding`、`search_capture`、`unknown`。 |
| `linked_offer_ids` | array | 否 | 关联套餐或商品。 |
| `linked_store_ids` | array | 否 | 关联门店。 |
| `status` | enum | 否 | `active`、`paused`、`ended`、`unknown`。 |

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `ad_performance_id` | string | 是 | 报表行 ID。 |
| `ad_campaign_id` | string | 是 | 关联计划。 |
| `date` | date | 是 | 报表日期。 |
| `cost_cent` | integer | 是 | 消耗。 |
| `impressions` | integer | 否 | 曝光。 |
| `clicks` | integer | 否 | 点击。 |
| `conversions` | integer | 否 | 平台归因转化，必须保留口径。 |
| `leads` | integer | 否 | 留资或线索数。 |
| `report_template_id` | string | 是 | 报表模板或参数快照。 |
| `attribution_note` | string | 是 | 平台归因窗口、转化事件和限制。 |

广告复盘规则：广告消耗和平台转化是广告事实，不是核销事实。只有当广告计划与订单、预约、核销、客户来源或活动码形成证据链时，才能升级为强假设或已证实结论。

## 16. Creator、ContentAsset 与 CreatorCollaboration

达人和内容对象用于记录蒲公英、抖音达人、探店 KOC/KOL、人工合作台账和内容投后数据。

| 对象 | 关键字段 | 口径 |
| --- | --- | --- |
| `Creator` | `creator_id`、`platform`、`source_creator_id`、`creator_name`、`category_tags`、`audience_city`、`risk_tags` | 记录达人身份和适配度，不把粉丝数直接等同于转化能力。 |
| `ContentAsset` | `content_asset_id`、`platform`、`source_content_id`、`content_url`、`content_type`、`published_at`、`linked_offer_ids`、`linked_store_ids`、`content_status` | 记录笔记、短视频、直播、挂券或组件状态。 |
| `CreatorCollaboration` | `collaboration_id`、`creator_id`、`content_asset_id`、`quoted_price_cent`、`final_cost_cent`、`planned_publish_at`、`published_at`、`status`、`performance_snapshot_id`、`compliance_confirmed_by` | 记录从邀约、报价、发布到投后数据的履约链路。 |

达人复盘规则：达人曝光、互动和发布状态默认是辅助影响证据。未挂券、未按时发布、内容删除、投后数据缺失和高监管行业合规问题应生成达人 BD 或运营确认任务，不直接归因为成交下降。

## 17. CustomerSourceSignal

`CustomerSourceSignal` 表示客户来源信号。它不等同于成交归因。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `signal_id` | string | 是 | 来源信号 ID。 |
| `customer_hash` | string | 否 | 脱敏客户 ID。 |
| `signal_type` | enum | 是 | `platform_attribution`、`customer_stated`、`wecom_add_source`、`staff_registered`、`campaign_code`、`creator_content`、`search_term`、`appointment_source`。 |
| `source_channel` | enum | 是 | `douyin`、`meituan`、`xiaohongshu`、`wecom`、`phone`、`walk_in`、`referral`、`other`。 |
| `source_detail` | string | 否 | 搜索词、达人、笔记、广告计划、群、活动码或口述内容。 |
| `captured_at` | datetime | 是 | 添加、登记、预约或到店时间。 |
| `captured_by` | string | 否 | 前台、客服、系统、客户自填或平台。 |
| `linked_order_id` / `linked_verification_id` | string | 否 | 能关联到订单或核销时保存。 |
| `confidence` | enum | 是 | `low`、`medium`、`high`、`very_high`。 |
| `needs_confirmation` | boolean | 是 | 是否需要人工确认。 |

来源置信度规则：只有客户口述或员工登记，通常为 `low`；有 SCRM 来源和预约记录可到 `medium`；有来源信号、预约、POS 到店和平台核销互相印证，才可到 `high` 或 `very_high`。小红书种草、达人曝光和广告点击不能单独升级为确定成交来源。

## 18. CostItem 与 MarginRule

`CostItem` 和 `MarginRule` 用于回答“这笔收入是否值得加码”。没有成本和费用口径时，系统不能给毛利后 ROAS 或利润建议。

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `cost_item_id` | string | 是 | 成本项 ID。 |
| `cost_type` | enum | 是 | `material`、`labor`、`platform_fee`、`creator_commission`、`ad_spend`、`rent_allocated`、`other`。 |
| `related_object_type` | enum | 是 | `offer`、`order`、`verification`、`ad_campaign`、`creator_collaboration`、`store`。 |
| `related_object_id` | string | 是 | 关联对象。 |
| `amount_cent` | integer | 是 | 成本金额。 |
| `cost_period_start` / `cost_period_end` | datetime | 否 | 成本覆盖时间。 |
| `cost_source` | enum | 是 | `erp`、`finance_sheet`、`platform_bill`、`manual_estimate`、`boss_confirmed`。 |
| `confidence` | enum | 是 | `confirmed`、`estimated`、`stale`、`missing`。 |

| 字段 | 类型 | 是否必填 | 口径 |
| --- | --- | --- | --- |
| `margin_rule_id` | string | 是 | 毛利规则 ID。 |
| `offer_id` | string | 是 | 适用项目。 |
| `material_cost_cent` | integer | 否 | 材料或商品成本。 |
| `labor_cost_cent` | integer | 否 | 服务人工成本。 |
| `platform_fee_rate` | number | 否 | 平台服务费率。 |
| `creator_commission_rate` | number | 否 | 达人佣金率。 |
| `valid_from` / `valid_to` | datetime | 是 | 生效时间。 |
| `confirmed_by` / `confirmed_at` | string/datetime | 是 | 财务或老板确认。 |
| `confidence` | enum | 是 | `confirmed`、`estimated`、`stale`、`missing`。 |

## 19. Appointment、Review 与 StaffAction

这三个对象不是第一批连接器都能拿到，但对本地生活复盘很关键。

| 对象 | 关键字段 | 使用场景 |
| --- | --- | --- |
| `Appointment` | `appointment_id`、`customer_hash`、`store_id`、`offer_id`、`scheduled_at`、`appointment_status`、`source_signal_id`、`handled_by` | 连接小红书私信、电话、企微、预约系统和最终到店核销。 |
| `Review` | `review_id`、`platform`、`store_id`、`offer_id`、`rating`、`review_time`、`tags`、`reply_status`、`content_summary` | 支撑口碑、服务、门店承接和退款原因复盘；报告默认不展示用户明文。 |
| `StaffAction` | `staff_action_id`、`staff_id`、`role`、`store_id`、`action_type`、`action_at`、`related_order_id`、`related_customer_hash` | 记录前台核销、客服补来源、店长确认异常、达人 BD 跟进等人工动作。 |

## 20. Task 引用边界

`Task` 的完整字段在 `docs/action-orchestration/tasks.md` 中定义。语义层只要求所有可分派任务必须能引用一个经营对象或数据缺口：

| 任务对象字段 | 来源 |
| --- | --- |
| `business_object_type` | 本文定义的对象类型，例如 `store`、`offer`、`verification`、`refund`、`ad_campaign`、`creator`、`customer_source`。 |
| `business_object_id` | 对象 ID；无法映射时为空，但 `quality_flags` 必须包含 `mapping_missing` 或 `data_gap`。 |
| `evidence_refs` | 来自 `docs/semantic-layer/evidence-model.md` 的 `EvidenceRef`。 |
| `expected_outcome` | 下一次复盘要观察的指标或对象状态。 |

任务生成示例：如果美团核销下降但 POS 单据未同步，语义层应产生 `data_gap` 证据和 `fill_data` 任务，`business_object_type = store` 或 `offer`；不能直接生成“门店承接变差”的执行任务。

## 21. 关键指标口径

| 指标 | 公式 | 聚合时间 | 必需对象 | 置信度要求 |
| --- | --- | --- | --- | --- |
| 支付 GMV | `sum(Order.paid_amount_cent)` | `paid_at` | `Order` | 平台或 POS 支付事实即可，但不能代表到店。 |
| 核销 GMV | `sum(Verification.verified_amount_cent)` | `verified_at` | `Verification` | 平台核销或 POS 核销；跨系统一致时置信度更高。 |
| 核销率 | `核销券数 / 可核销券数` 或 `核销订单数 / 支付订单数` | 需声明窗口 | `Coupon`、`Order`、`Verification` | 必须说明分母，不同平台不可直接混用。 |
| 退款金额 | `sum(Refund.refund_amount_cent)` | `completed_at` 或订单回补窗口 | `Refund` | 需说明按完成时间还是归属订单时间。 |
| 退款率 | `退款金额 / 支付 GMV` 或 `退款订单数 / 支付订单数` | 需声明窗口 | `Order`、`Refund` | 有售后回补窗口才可用于趋势判断。 |
| 商家应收 | `sum(SettlementLedger.merchant_receivable_cent)` | `bill_date` | `SettlementLedger` | 缺账单时不得等同于核销 GMV。 |
| 净收入估算 | `商家应收 - 退款 - 已知费用` | 账单期或复盘期 | `SettlementLedger`、`Refund`、`CostItem` | 缺财务口径时为强假设。 |
| 毛利 | `净收入 - 材料成本 - 人工成本 - 平台费 - 达人佣金` | 财务确认周期 | `CostItem`、`MarginRule` | 必须有财务或老板确认规则。 |
| 广告 ROAS | `平台归因成交 / 广告消耗` | 广告报表日期 | `AdPerformance` | 只代表平台归因，不代表真实核销。 |
| 毛利后 ROAS | `毛利 / 广告消耗` | 需对齐支付、核销、退款、成本窗口 | `AdPerformance`、`Verification`、`Refund`、`CostItem` | 没有核销和成本证据不得输出。 |
| 达人履约率 | `已发布且数据可用合作数 / 应发布合作数` | 合作周期 | `CreatorCollaboration`、`ContentAsset` | 支撑履约复盘，不直接代表成交。 |
| 客户来源高置信占比 | `high 或 very_high CustomerSourceSignal / 全部来源信号` | 登记或到店时间 | `CustomerSourceSignal`、`Appointment`、`Verification` | 口述来源过高时需抽检。 |

## 22. 映射与异常规则

| 异常 | 识别方式 | 处理 |
| --- | --- | --- |
| 门店未映射 | 平台门店、POS 门店或表格门店无法对应 `store_id` | 对象保留但不进入门店排名；生成运营/店长确认任务。 |
| 项目未映射 | 平台套餐、小红书 SKU 或 POS 商品无 `offer_id` | 可统计来源系统金额，不输出套餐毛利和项目 ROI。 |
| 订单有支付无核销 | `Order.paid` 但无对应 `Verification` | 进入未核销池；不能判断真实到店。 |
| 核销有 POS 无平台 | POS 有核销或入账，但平台无对应券/订单 | 生成平台-POS 对账任务。 |
| 退款回补历史订单 | 新 `Refund.completed_at` 对应历史订单 | 重算历史净收入和退款率，复盘标注回补。 |
| 广告花费无核销提升 | `AdPerformance.cost_cent` 上升，核销或预约无提升 | 生成投手和运营联合检查任务，不自动停投。 |
| 达人内容无挂券或无投后 | `ContentAsset` 已发布但缺挂券/组件/投后数据 | 生成达人 BD 跟进任务。 |
| 客户来源只有口述 | `CustomerSourceSignal.signal_type = customer_stated` 且无预约/核销印证 | 降级为待确认，不做确定归因。 |
| 成本规则缺失 | `Offer.gross_margin_rule_id` 为空或 `MarginRule.confidence = missing` | ROI、毛利和加码建议降级为强假设或不输出。 |

## 23. 第一版对象优先级

P0 必须实现或至少在文档、样例和导入校验中支持：`Merchant`、`ConnectorGrant`、`Store`、`Offer`、`Order`、`Coupon`、`Verification`、`Refund`、`SettlementLedger`、`AdCampaign`、`AdPerformance`、`CustomerSourceSignal`、`CostItem`、`MarginRule`、`Task`。

P1 支持：`Creator`、`ContentAsset`、`CreatorCollaboration`、`Appointment`、`Review`、`StaffAction`。

P2 支持：库存、排班、会员生命周期、完整财务凭证、复杂多触点归因图。这些对象对后续有价值，但第一版不应阻塞每日、投流和达人复盘。

## 24. 第一版验收标准

语义层第一版可用的标准如下：

1. 任意一条抖音、美团、小红书、POS、ERP、SCRM 或飞书表数据，都能映射到本文对象之一，或明确生成 `data_gap`。
2. 任意一个 `Store` 和 `Offer` 都能说明来源系统、来源 ID、映射状态和人工确认人；未确认对象不进入高置信结论。
3. 支付 GMV、核销 GMV、退款、商家应收、净收入、毛利、广告消耗、达人成本和客户来源信号都有独立字段和公式，不被混成一个“成交额”。
4. 任意一个复盘结论都能通过对象的 `evidence_ids` 追溯到 `EvidenceItem` 和 `SourceSnapshot`。
5. 跨平台冲突能保留下来并进入任务池，而不是在语义层被强行合并。
6. 涉及预算、停投、达人二次合作、套餐策略、价格、库存、核销、退款和客户触达的建议，只能生成任务草案和人工确认点。
7. 下一份 `daily-review.md` 可以直接引用这些对象和指标，产出结构稳定的每日经营复盘，而不是重新定义字段。

## 25. 暂缓事项

第一版不做完整主数据治理平台、不做复杂数据血缘系统、不做自动归因引擎、不做平台执行后台，也不要求一次性覆盖所有平台字段。只要对象、证据、口径、人工确认和任务分派能闭环，就可以支撑真实商家的周会和日常经营复盘。
