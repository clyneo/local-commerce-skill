# 抖音生活服务 / 抖店连接器调研

更新时间：2026-06-29
核验范围：抖音开放平台生活服务商家应用、抖音来客商家授权、抖店开放平台、巨量引擎 Marketing API、成熟 API/数据连接器的分页、限流、OAuth 和增量同步实践。

## 1. 结论

本项目不应把“抖音连接器”做成一个大而全的操作后台。第一版应拆成三条边界清楚的读数路径：

1. **抖音生活服务商家应用**：作为到店/团购/核销/退款/对账的主路径，优先同步门店、团购商品、订单、券码、核销、退款、账单和商户授权关系。
2. **抖店开放平台**：只在商家同时经营抖店、即时零售或到店自提等交易链路时接入，优先读取店铺、订单、售后、账单、门店和商品，不把它当成本地生活主交易口径。
3. **巨量引擎 Marketing API**：作为广告消耗、计划、创意、账户和报表的相邻数据源，不和生活服务订单口径混写；它只提供投流事实和广告归因证据。

第一版必须先做只读和证据留存：取门店、订单、核销、退款、对账、广告消耗，不做自动创建商品、自动核销、自动退款、自动改预算。即便官方 API 支持写操作，本项目默认也只生成“待人工确认任务”，由商家或代运营在抖音来客、抖店或巨量后台执行。

## 2. 外部资料核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 抖音开放平台-平台入驻：https://open.douyin.com/platform/resource/docs/accession-guide/platform-accession | 2026-06-29 | 开发者类型包含自研开发者、系统服务商；系统服务商审核通过后可获得基于 POI 的商铺、商品库、交易系统等生活服务类专属权限；暂未开放个人开发者申请入驻。 | 本项目若服务多商家，应按系统服务商路线准备；早期单商家试点也要记录主体、资质和权限包，不能假设个人开发者可直接拿到生活服务能力。 |
| 抖音生活服务商家应用文档指引：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/introduction/usage-guide | 2026-06-29 | 生活服务商家应用用于让开发者通过开放平台接口，为 SaaS 系统增加商品发布、核销等生活服务能力。 | 生活服务连接器应被定义为“给商家既有系统补数据和证据”的接口层，而不是替代抖音来客后台。 |
| 抖音开放平台-技术服务商接入：https://developer.open-douyin.com/docs/resource/zh-CN/dop/ability/life-service-ability/life.capacity/guide | 2026-06-29 | 解决方案和能力审核通过后，商家需在抖音来客授权服务商；商家接口需要授权后才可调通和联调。 | 授权流程必须落到“平台审核通过 + 商家在抖音来客授权 + 本项目保存授权快照”，不能只写 OAuth。 |
| 抖音生活服务-门店信息查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/life.capacity.shop/shop.query | 2026-06-29 | 可查询已认领门店列表，用于商家/服务商映射与抖音 POI 的门店关系。 | `Store` 对象必须保存 `poi_id`、抖音来客商户 ID 和商家内部门店 ID 的映射，否则无法做核销、分店表现和门店承接复盘。 |
| 抖音生活服务-同步门店账户：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/life.capacity.shop/poisync | 2026-06-29 | 需要商家在抖音来客的店铺管理中进行第三方应用授权，接口涉及 `poi_id` 和外部门店关系。 | 首次接入要把门店绑定作为独立验收项，不能直接进入订单同步。 |
| 抖音生活服务-餐饮团购订单查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/catering/dining-group-solution/order-query/order_query | 2026-06-29 | 订单查询支持按订单 ID/第三方订单号、订单状态与商户 ID 时间范围、用户 ID 等方式查询；文档列出最大 QPS 100。 | 同步策略应按“状态 + 时间窗口”增量拉取，并把订单状态、券状态和查询时间窗作为证据字段。 |
| 抖音生活服务-通用订单查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/order.query/query | 2026-06-29 | 支持根据订单 ID 或第三方订单号查询订单详情。 | 用于补偿查询和差异核对，不适合作为唯一批量同步入口。 |
| 抖音生活服务-验券准备：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/life.capacity.fulfilment/certificate.prepare | 2026-06-29 | 抖音团购券核销前需要先调用准备接口，查询订单券列表，取得加密券码后再验券；准备和验券调用需要一一对应。 | 本项目第一版不自动核销；但复盘模型必须理解“已支付、可核销、已核销、退款中”等状态链路。 |
| 抖音生活服务-验券：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/life.capacity.fulfilment/certificate.verify | 2026-06-29 | 可用于核销抖音团购券码和三方券码；抖音券码需要先准备再验券。 | 自动验券是高风险写操作，应列为禁用；只可在未来收银系统深度集成中以人工确认或商家收银台触发。 |
| 抖音生活服务-退款单列表查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/groupon-refund/refund-list-query | 2026-06-29 | 退款单可按订单状态、商户 ID、创建或完成时间查询；接口说明平均约 2 秒延迟、负载高时 p99 可达分钟级；单页最大 100 条，单开发者限流 10QPS。 | 退款率和净收入不能按实时强一致口径解释；日报应标注退款同步延迟和补偿窗口。 |
| 抖音生活服务-账单查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/life.capacity.billing/merchantquery | 2026-06-29 | 券码核销 1 小时后生成分账单；未核销、无权限或核销 1 小时内的券码对应分账单可能为空；SLA 最大 QPS 20。 | 到店经营复盘的“核销 GMV”和“预计分账/净收入”必须分口径，不能把核销后 1 小时内的账单空值当成 0 收入。 |
| 抖店开放平台-商家授权：https://op.jinritemai.com/docs/guide-docs/140/583 | 2026-06-29 | 商家后台应用仅限商家自有店铺使用；申请主体需有开发能力并提供软件著作权等要求。 | 抖店路径和生活服务路径的主体、授权和审核要求不同；本项目不能默认同一套应用同时覆盖。 |
| 抖店开放平台-工具型应用授权&订购：https://op.jinritemai.com/docs/guide-docs/145/22 | 2026-06-29 | 测试店铺授权 token 后可进行 API 调用和场景测试；正式店铺需按工具型应用流程完成授权/订购。 | 若要服务多店铺，应走工具型应用授权；早期可只支持商家自有店铺授权导入。 |
| 抖店开放平台-token 生成/刷新：https://op.jinritemai.com/docs/api-docs/162/1600 与 https://op.jinritemai.com/docs/api-docs/162/1601 | 2026-06-29 | 生成 token 后需要定期刷新；店铺授权失效时需重新引导商家完成授权。 | 连接器需要保存 token 到期时间、刷新结果、授权失效原因和重授权任务。 |
| 抖店开放平台-售后列表接口：https://op.jinritemai.com/docs/api-docs/17/1295 | 2026-06-29 | 售后列表支持多种筛选规则；时间参数以秒为单位，金额以分为单位。 | 字段映射必须保留金额单位，统一进入语义层前转换为分或元的固定规范，避免复盘中金额错位。 |
| 抖店开放平台-API 文档目录：https://op.jinritemai.com/docs/api-docs | 2026-06-29 | API 覆盖订单管理、门店管理、售后管理、商品管理、营销管理、物流等类目。 | 抖店能力面很广，本项目只选经营复盘相关读数，不进入发货、物流和店铺装修等执行场景。 |
| 巨量引擎开放平台-入门指南：https://open.oceanengine.com/labels/34 | 2026-06-29 | Marketing API 覆盖营销投放、报表分析、创意素材、DMP 人群管理等自动化营销管理能力。 | 只读广告报表足够支撑本项目第一版投流复盘；写预算、建计划、改出价应留给人工。 |
| 巨量引擎-OAuth2.0 授权：https://open.oceanengine.com/labels/7/docs/1803016515293203?origin=metadata | 2026-06-29 | OAuth 2.0 用于在不暴露用户密码的情况下，让应用获取有限访问或操作权限。 | 广告账户接入要按账号和权限范围记录授权，不能让一个广告 token 支撑所有商家。 |
| 巨量引擎-自定义报表 API 参数：https://open.oceanengine.com/labels/7/docs/1741387668314126 | 2026-06-29 | 自定义报表参数可从巨量营销平台前端生成，官方建议不要随意修改。 | 第一版可让投手在后台配置/确认报表口径，再由连接器拉取固定报表，避免 AI 自造广告指标口径。 |
| Shopify Admin API 分页：https://shopify.dev/docs/api/admin-rest/usage/pagination | 2026-06-29 | REST Admin API 使用基于 cursor 的分页，默认 50，最大 250，`page_info` 需按 Link header 原样使用。 | 抖音连接器也应抽象统一的 `cursor`/`page_token` 同步状态，不把页码和偏移写死在复盘逻辑里。 |
| Stripe API 分页与限流：https://docs.stripe.com/api/pagination 与 https://docs.stripe.com/rate-limits | 2026-06-29 | 列表接口用 `limit`、`starting_after`、`ending_before`；限流应被视为稳定性约束，遇到 429 需退避。 | 同步任务必须有退避、重试、断点和幂等去重，不允许为赶日报高频扫全量。 |
| Square OAuth 权限：https://developer.squareup.com/docs/oauth-api/overview 与 https://developer.squareup.com/docs/oauth-api/square-permissions | 2026-06-29 | OAuth 让应用向商家请求特定权限，最佳实践是只请求应用需要的权限。 | 本项目应用授权页应按“只读复盘所需权限”分组展示，避免一开始申请商品发布、核销、退款等高风险权限。 |
| Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview | 2026-06-29 | 初始同步后进入增量同步，使用 cursor 记录同步历史；无法增量时会重新导入表。 | 连接器设计要把首次全量、增量、回补和重拉分开记录，并在证据模型中保留同步批次。 |

## 3. 账号与角色要求

### 3.1 抖音生活服务商家应用

适用对象：

- 服务多商家的系统服务商。
- 自研系统能力较强的连锁商家。
- 需要将抖音来客的门店、团购、核销、退款和对账数据接入自有系统的商家或服务商。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 开发者主体 | 优先企业主体；系统服务商需通过机构入驻与能力审核。 | 在 `ConnectorAccount` 中记录主体类型、认证状态、应用 ID、审核状态。 |
| 应用类型 | 生活服务商家应用。 | 不和网站应用、移动应用、抖店工具型应用混用。 |
| 能力申请 | 按解决方案申请生活服务开放能力，如门店、订单、核销、退款、对账、商品等。 | 第一版只申请读取与对账相关权限；写能力先记录为 `disabled_by_policy`。 |
| 商家授权 | 商家需在抖音来客完成第三方应用授权。 | 授权后保存授权商户、授权门店、scope、授权时间和失效时间。 |
| 门店绑定 | 需要把抖音 POI/来客门店与商家内部门店映射。 | 首次接入必须人工确认门店映射表。 |

### 3.2 抖店开放平台

适用对象：

- 商家同时经营抖店电商、即时零售、到店自提或本地生活外的抖音交易。
- 已有 ERP/OMS/SCRM 需要把抖店订单与线下门店核销、会员和复购合并复盘。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 应用类型 | 商家后台应用或工具型应用。 | 单商家先走自有店铺；多商家服务再评估工具型应用。 |
| 商家后台应用 | 仅限商家自有店铺，且通常要求开发能力和相关资质。 | 不把它作为服务商多商家接入默认路径。 |
| 工具型应用 | 需要测试店铺授权、应用上架/订购和正式店铺授权。 | 适合作为后续商业化连接器路线，不是第一版必须项。 |
| token 管理 | 生成 token 后需刷新；授权失效需重新授权。 | 同步前检查授权状态，失败时生成“重授权任务”。 |

### 3.3 巨量引擎广告账户

适用对象：

- 商家、代运营或投手管理的巨量本地推、巨量千川、巨量广告账户。
- 需要把广告消耗、点击、线索、转化和素材表现纳入经营复盘的团队。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| OAuth 授权 | 通过巨量引擎开放平台授权广告账户和权限范围。 | `AdAccountGrant` 单独建模，不能复用生活服务 access token。 |
| 报表参数 | 自定义报表参数可在巨量营销平台生成。 | 第一版使用投手确认过的固定报表模板，记录报表参数快照。 |
| 写操作 | API 可覆盖投放管理能力。 | 第一版只读报表，不自动改预算、出价、定向或素材。 |

## 4. 推荐授权流程

### 4.1 生活服务官方 API 路径

1. 开发者完成抖音开放平台账号注册和机构入驻。
2. 创建生活服务商家应用。
3. 在控制台申请解决方案和能力权限，例如门店、订单查询、团购核销对账、退款查询、商品查询。
4. 等待平台审核通过。
5. 引导商家在抖音来客的第三方应用授权入口授权服务商应用。
6. 回调或同步获取授权商户、授权门店、授权 scope、授权时间、授权状态。
7. 执行门店映射：`douyin_poi_id`、`life_account_id`、商家内部 `store_id`、门店名称、地址和营业状态。
8. 执行最小数据同步：门店 -> 商品/套餐 -> 订单 -> 核销/券码状态 -> 退款 -> 对账。
9. 生成 `SourceSnapshot` 和 `SyncRun`，进入语义层映射。

第一版验收点不是“接口能调通”，而是：

- 至少一个授权商户可查到门店列表。
- 至少一个门店能映射到商家内部门店。
- 指定日期范围内订单、核销、退款、账单能形成同一批次证据。
- 无权限、空账单、延迟账单和分页中断都能被记录。

### 4.2 抖店路径

1. 确认商家的抖店经营类型是否和本地生活复盘有关。
2. 单商家试点：评估商家后台应用是否符合主体和资质要求。
3. 多商家服务：评估工具型应用，完成测试店铺授权、接口联调、应用上架/订购和正式店铺授权。
4. 获取并刷新店铺授权 token。
5. 第一版只读店铺、门店、订单、售后、账单、商品基础信息。
6. 将抖店订单映射为 `Order`，售后映射为 `Refund`，但标记 `platform = douyin_shop`，不与 `douyin_life` 订单混同。

### 4.3 广告路径

1. 创建或配置巨量引擎开放平台应用。
2. 引导广告账户管理员完成 OAuth 授权。
3. 拉取已授权广告账户列表，确认账户归属商家、门店或代运营团队。
4. 让投手在巨量营销后台确认自定义报表口径或报表参数。
5. 第一版同步广告账户、计划、创意、消耗、点击、转化、线索、素材基础表现。
6. 只生成投流复盘结论和任务，不自动执行投放调整。

## 5. 可读数据范围

### 5.1 生活服务必读对象

| 内部对象 | 抖音来源 | 关键字段 | 用途 | 第一版优先级 |
| --- | --- | --- | --- | --- |
| `Merchant` | 抖音来客商户根账户、授权商户信息 | `life_account_id`、商户名称、授权状态、主体信息 | 商家授权边界、数据隔离 | P0 |
| `Store` | 门店信息查询、门店账户同步 | `poi_id`、门店名称、地址、城市、营业状态、外部门店 ID | 门店承接复盘、核销归属 | P0 |
| `Offer` | 商品/团购券查询、商品模板、商品发布结果 | 商品 ID、套餐名称、SKU、适用门店、售价、市场价、可用时段、库存 | 套餐表现、毛利和核销率分析 | P1 |
| `Order` | 订单查询 | 订单 ID、第三方订单号、商户 ID、订单状态、支付时间、金额、用户匿名标识、券列表 | GMV、支付订单、异常订单 | P0 |
| `Verification` | 验券准备/验券状态、订单券状态、核销对账 | 券 ID、券状态、核销时间、核销门店、核销金额 | 核销 GMV、核销率、门店承接 | P0 |
| `Refund` | 退款单列表、售后详情 | 退款单 ID、订单 ID、券 ID、退款状态、申请/完成时间、金额、原因 | 退款率、净收入、异常售后 | P0 |
| `SettlementLedger` | 账单查询、提现记录 | 分账单 ID、券 ID、预计分账金额、结算主体、生成时间 | 净收入、毛利和对账 | P1 |
| `CreatorSignal` | 达人带货/内容数据，视开放能力而定 | 达人 ID、内容 ID、带券/挂载信息、曝光或成交指标 | 达人复盘辅助证据 | P2 |
| `AdPerformance` | 巨量引擎报表 | 账户、计划、创意、消耗、点击、转化、线索、日期 | 投流复盘 | P0 for ad review |

### 5.2 抖店可读对象

| 内部对象 | 抖店来源 | 关键字段 | 是否进入第一版 |
| --- | --- | --- | --- |
| `DouyinShopStore` | 店铺/门店管理 API | 店铺 ID、门店 ID、主体、授权状态 | 仅商家需要时 |
| `Order` | 订单管理 API | 订单 ID、状态、金额、创建/支付/完成时间 | 仅与本地生活复盘有关时 |
| `Refund` | 售后管理 API | 售后单 ID、售后状态、退款金额、时间戳、原因 | 仅与净收入/售后有关时 |
| `Offer` | 商品管理 API | 商品 ID、SKU、价格、库存、上下架状态 | 暂缓，除非商家做即时零售 |
| `SettlementLedger` | 账单/资金类接口 | 账单 ID、结算金额、费用项 | P2 |

抖店数据不能默认代表到店团购。语义层必须保留 `platform = douyin_shop` 和 `business_line`，否则会把电商发货订单、到店核销和即时零售混成错误 GMV。

## 6. 可写能力与默认禁用项

| 能力 | 官方能力是否存在 | 本项目第一版策略 | 原因 |
| --- | --- | --- | --- |
| 创建/更新生活服务商品 | 存在商品发布/更新相关接口 | 禁用，只生成商品优化任务 | 涉及平台审核、价格、库存、适用门店和履约责任。 |
| 同步库存 | 存在库存相关接口 | 暂缓 | 库存会影响售卖状态，错误写入风险高。 |
| 验券核销 | 存在验券准备和验券接口 | 禁用自动执行 | 核销直接改变履约状态和资金结算；应由收银台或人工触发。 |
| 退款审批 | 存在退款审批相关接口 | 禁用自动执行 | 涉及消费者权益和资金，必须人工确认。 |
| POI 基础信息更新 | 存在异步更新任务 | 暂缓，只生成门店信息修正任务 | 门店名、地址、电话等属于平台展示和合规信息。 |
| 广告计划/预算/出价修改 | 巨量 API 覆盖投放管理 | 禁用，只生成投手任务 | 广告执行权风险高，且需要预算 owner 审批。 |
| 抖店发货、接单、售后处理 | 抖店 API 覆盖执行能力 | 禁用 | 本项目不是 OMS/ERP，不替代抖店运营后台。 |

## 7. 敏感权限与审核门槛

第一版只申请“复盘必需的最小权限”。权限分级如下：

| 权限等级 | 典型权限 | 风险 | 处理方式 |
| --- | --- | --- | --- |
| 低 | 门店查询、授权商户查询、商品查询、订单详情查询 | 泄露经营数据 | 可申请，但要按商家隔离、日志脱敏。 |
| 中 | 退款单查询、账单查询、广告报表 | 涉及金额、结算、投放成本 | 可申请，需更严格的角色访问控制。 |
| 高 | 商品创建/更新、库存同步、验券、退款审批、广告修改 | 改变平台经营状态或资金状态 | 第一版不申请或申请后禁用。 |
| 极高 | 自动私信、绕过风控、批量爬取、保存登录凭证 | 平台合规风险 | 禁止。 |

审核准备材料建议：

- 开发者主体和应用主体说明。
- 产品说明：本项目定位为经营复盘、证据和任务分派层，不替代商家后台。
- 数据使用说明：读取哪些数据、用于哪些复盘模板、保存多久、谁可见。
- 权限最小化说明：第一版不自动核销、不自动退款、不自动改预算。
- 商家授权与撤销说明。
- 数据安全说明：token 加密、日志脱敏、访问审计、商家隔离。

## 8. 同步限制与数据质量规则

### 8.1 分页与增量

连接器统一保存以下同步状态：

| 字段 | 说明 |
| --- | --- |
| `sync_run_id` | 本次同步批次。 |
| `connector` | `douyin_life`、`douyin_shop`、`oceanengine_ads`。 |
| `merchant_id` | 内部商家 ID。 |
| `source_account_id` | 抖音来客商户 ID、抖店店铺 ID 或广告账户 ID。 |
| `scope` | 本次同步的数据对象，如 `orders`、`refunds`、`ledger`。 |
| `time_window_start` / `time_window_end` | 查询时间窗。 |
| `cursor` / `page_token` | 官方返回的翻页游标。 |
| `last_source_updated_at` | 源系统最新更新时间。 |
| `status` | `running`、`success`、`partial_success`、`failed`。 |
| `raw_snapshot_path` | 原始响应或导出文件归档路径。 |

策略：

- 订单、退款以“更新时间窗口 + 状态”增量拉取，日报保留至少 3 天回补窗口。
- 账单以“核销后延迟生成”处理，核销当天账单缺失不能立刻判为异常。
- 广告报表以日期粒度拉取，按账户、计划、创意维度拆分。
- 深分页失败时记录 `partial_success`，不把半截数据交给复盘层当完整事实。

### 8.2 限流与重试

连接器应内置：

- 单接口 QPS 配置。
- 429、5xx、网络超时的指数退避。
- 幂等去重键：`platform + source_object_type + source_object_id + source_updated_at`。
- 批次级别重试，而不是无限循环扫全量。
- 同步完成后的数量校验：本批订单数、退款数、账单数、重复数、失败页数。

抖音生活服务文档已对部分接口列出 QPS、SLA、分页和延迟，例如退款单列表单页最大 100 条、单开发者限流 10QPS，账单查询券码核销 1 小时后才生成分账单。复盘层必须能读取这些限制，避免把“接口延迟”误判为“经营异常”。

## 9. 合规风险

| 风险 | 场景 | 控制措施 |
| --- | --- | --- |
| 越权读取 | 一个服务商 token 读取非授权商家的门店或订单 | 每次请求绑定授权商户，保存授权快照；禁止跨商家复用 token。 |
| 口径误用 | 把支付 GMV、核销 GMV、分账金额、退款后净额混成一个 GMV | 语义层拆分 `paid_gmv`、`verified_gmv`、`settled_amount`、`net_revenue_estimate`。 |
| 延迟误判 | 退款或账单存在准实时延迟 | 所有日报输出保留 `data_freshness` 和 `known_delay`。 |
| 自动执行风险 | 自动核销、退款、改预算 | 默认禁用写操作；只生成待确认任务。 |
| 凭证泄露 | token、secret、广告账户授权被日志打印 | 只保存密文 token；日志只记录 token hash 后 6 位和授权 ID。 |
| 平台规则绕过 | 用 CDP 或抓包替代开放平台权限 | 官方 API 优先；CDP 只做用户可见导出和证据采集，不保存 cookie 或请求头。 |
| 用户隐私 | 订单中可能含消费者标识、手机号、地址或昵称 | 第一版不展示个人身份字段；进入复盘层前脱敏或哈希。 |

## 10. 语义层字段映射

### 10.1 `Store`

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `store_id` | 内部生成 | 本项目统一门店 ID。 |
| `platform` | 固定值 | `douyin_life`。 |
| `source_store_id` | 抖音 POI / 门店 ID | 与抖音来客门店绑定。 |
| `source_account_id` | 抖音来客商户根账户 ID | 授权和结算边界。 |
| `merchant_store_code` | 商家 ERP/收银门店 ID | 人工确认映射。 |
| `name` | 门店信息查询 | 门店名称。 |
| `address` | 门店信息查询 | 地址，进入复盘前可做城市/商圈标准化。 |
| `mapping_confidence` | 系统计算 + 人工确认 | `confirmed`、`probable`、`conflict`。 |

### 10.2 `Order`

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `order_id` | 内部生成 | 统一订单 ID。 |
| `source_order_id` | 订单查询 | 抖音生活服务订单 ID 或抖店订单 ID。 |
| `third_party_order_id` | 订单查询 | 对接收银/SaaS 时的第三方订单号。 |
| `platform` | 来源连接器 | `douyin_life` 或 `douyin_shop`。 |
| `business_line` | 来源连接器 + 商品类型 | `local_life_groupbuy`、`douyin_shop_retail` 等。 |
| `source_account_id` | 授权商户或店铺 | 数据隔离边界。 |
| `store_id` | 门店映射 | 可为空，缺失时进入人工确认。 |
| `paid_at` | 订单查询 | 支付时间。 |
| `order_status` | 订单查询 | 源系统状态原文和标准状态都保存。 |
| `paid_amount_cent` | 订单查询 | 固定以分存储。 |
| `coupon_count` | 券列表 | 订单内券数量。 |
| `evidence_id` | SourceSnapshot | 来源证据。 |

### 10.3 `Verification`

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `verification_id` | 内部生成 | 核销事件 ID。 |
| `certificate_id` | 券码/券 ID | 脱敏保存，不保存明文短链或二维码。 |
| `source_order_id` | 订单/券状态 | 关联订单。 |
| `verified_at` | 核销状态/账单 | 核销时间。 |
| `verified_store_id` | 门店映射 | 核销门店。 |
| `verified_amount_cent` | 订单/账单 | 核销金额。 |
| `settlement_status` | 账单查询 | 未生成、预计分账、已结算等。 |
| `confidence` | 证据模型 | API 订单 + 账单一致为 high；只有页面导出为 medium。 |

### 10.4 `Refund`

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `refund_id` | 退款单列表 | 源退款单 ID。 |
| `source_order_id` | 退款单列表 | 关联订单。 |
| `certificate_id` | 退款单/券状态 | 关联券。 |
| `refund_status` | 退款单列表 | 申请、审核中、完成、拒绝等。 |
| `requested_at` | 退款单列表 | 申请时间。 |
| `completed_at` | 退款单列表 | 完成时间。 |
| `refund_amount_cent` | 退款单列表 | 金额统一为分。 |
| `reason` | 退款详情 | 原始原因脱敏保留。 |
| `freshness_note` | 同步规则 | 标记准实时延迟。 |

### 10.5 `AdPerformance`

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `ad_account_id` | 巨量授权账户 | 广告账户。 |
| `campaign_id` | 巨量报表 | 计划或项目 ID。 |
| `creative_id` | 巨量报表 | 创意/素材 ID。 |
| `date` | 巨量报表 | 报表日期。 |
| `cost_cent` | 巨量报表 | 消耗。 |
| `clicks` | 巨量报表 | 点击。 |
| `conversions` | 巨量报表 | 转化，必须保留平台口径。 |
| `report_template_id` | 自定义报表参数 | 报表配置快照。 |

## 11. 第一版接入策略

### 11.1 P0：生活服务读数闭环

第一版只做以下闭环：

1. 商家授权状态同步。
2. 门店列表同步与人工映射确认。
3. 按日期窗口同步订单。
4. 同步券状态和核销结果。
5. 同步退款单。
6. 同步核销后账单或分账信息。
7. 保存原始响应、分页游标、时间窗口、授权商户和接口版本。
8. 输出给语义层：`Store`、`Order`、`Verification`、`Refund`、`SettlementLedger`。

日报可回答：

- 今天抖音生活服务支付 GMV、核销 GMV、退款金额分别是多少。
- 哪些门店核销下降，证据来自哪些订单和券。
- 哪些账单因核销未满 1 小时暂缺，不能计入净收入结论。
- 哪些订单无法映射到线下门店，需要店长或运营确认。

### 11.2 P1：广告报表辅助闭环

只读巨量引擎报表，输出：

- 广告账户、计划、创意、日期。
- 消耗、点击、转化、线索或平台回传转化。
- 报表口径和参数快照。
- 与订单/核销的弱关联结论：只作为投流复盘证据，不直接声称“广告带来某订单”，除非平台回传链路明确。

### 11.3 P2：抖店补充闭环

只在商家实际需要时启用：

- 读取抖店订单、售后和账单。
- 标记为 `douyin_shop`，不进入到店核销口径。
- 适用于本地零售、到店自提、即时零售与抖店经营混合的商家。

## 12. 第一版不做什么

- 不自动核销团购券。
- 不自动同意或拒绝退款。
- 不自动创建、修改、上下架商品。
- 不自动调整广告预算、出价、定向和创意。
- 不把抖音来客、抖店、巨量引擎的 GMV 直接相加。
- 不保存消费者明文敏感信息到复盘报告。
- 不使用 CDP 绕过官方 API 权限；如需后台导出，只走用户可见、用户确认、证据留存的浏览器辅助路径。

## 13. 人工确认点

| 节点 | 谁确认 | 确认内容 | 未确认时处理 |
| --- | --- | --- | --- |
| 商家授权 | 老板/运营负责人 | 授权应用、授权范围、授权门店 | 不同步数据。 |
| 门店映射 | 运营负责人/店长 | 抖音 POI 与内部门店是否一一对应 | 订单进入待映射池，不参与门店排名。 |
| 报表口径 | 投手/代运营 | 巨量报表参数和转化口径 | 广告复盘只展示消耗，不给 ROI 结论。 |
| 退款异常 | 客服/店长 | 高退款订单原因和处理状态 | 只标记异常，不归因到产品或门店。 |
| 账单差异 | 财务/运营 | 核销、分账、提现是否一致 | 净收入结论降级为强假设。 |
| 写操作建议 | 老板/对应负责人 | 是否改预算、改套餐、下架、退款 | 只生成任务，不自动执行。 |

## 14. 验收标准

一个真实商家完成接入后，至少要能验证：

1. 授权记录能说明是哪一个主体、哪一个商户、哪些门店、哪些 scope。
2. 门店映射表中每个抖音 POI 都有内部门店 ID 或明确的待确认状态。
3. 指定日期内订单、核销、退款、账单的同步批次可重放、可追踪、可解释分页和延迟。
4. 报告中的每个 GMV、核销率、退款率、净收入假设都能追到 `SourceSnapshot`。
5. 无权限、授权失效、限流、分页失败、账单延迟都能生成数据质量提示，而不是静默缺失。
6. 复盘输出只给结论、证据、置信度和任务，不替商家改平台经营状态。

## 15. 后续实现建议

如果进入代码实现，先增加轻量接口骨架，不先做 UI：

```text
src/connectors/douyin-life/
├── auth.ts              # 授权记录、scope、token 状态，不保存明文 secret
├── client.ts            # 请求封装、限流、重试、日志脱敏
├── sync-stores.ts       # 门店同步
├── sync-orders.ts       # 订单同步
├── sync-refunds.ts      # 退款同步
├── sync-ledger.ts       # 账单同步
└── map-to-semantic.ts   # 映射到统一经营对象
```

最小数据表：

| 表 | 作用 |
| --- | --- |
| `connector_grants` | 平台授权、scope、商户、店铺、广告账户。 |
| `connector_sync_runs` | 同步批次、时间窗、游标、状态、错误。 |
| `source_snapshots` | 原始响应/导出文件、hash、接口、参数。 |
| `store_mappings` | 抖音 POI、抖店门店、商家内部门店映射。 |
| `semantic_orders` | 统一订单对象。 |
| `semantic_verifications` | 统一核销对象。 |
| `semantic_refunds` | 统一退款对象。 |

下一份连接器文档 `docs/connectors/meituan.md` 应沿用同一结构，重点比较美团到店/团购/核销的服务商路径、后台导出路径和平台对评价/搜索/推广数据的开放边界。

## 16. 2026-07-02 实施补强：v0.1 只读接入包

本节不是新增产品愿景，而是把前文调研收敛成第一版可执行的接入包。默认目标是让一个真实本地生活商家在完成授权后，可以把抖音生活服务的门店、套餐、订单、券状态、核销、退款、账单和广告报表事实进入统一语义层，并在每日复盘里回答“哪些结论有证据、哪些只是待确认假设”。本项目仍然不替代抖音来客、抖店、巨量后台或商家既有 SaaS，只保留证据、生成复盘结论和派发人工任务。

### 16.1 增量核验资料

| 来源 | 核验日期 | 公开资料要点 | 对 v0.1 的实施启发 |
| --- | --- | --- | --- |
| 抖音生活服务商家应用概述：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/introduction/overview | 2026-07-02 | 官方说明生活服务面向线下门店，本地生活链路包含线上购买、线下核销、POI 引流；生活服务应用可给 SaaS 系统增加商品发布、核销、结算等能力，并区分自研商家、技术服务商和小程序接入角色。 | 本项目的第一版应优先按“技术服务商/商家自研系统的数据接入”建模，而不是假设普通个人开发者可以直接读取商家经营数据。 |
| 生活服务商家应用 OpenAPI SDK 总览：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/sdk-overview | 2026-07-02 | 官方 SDK 支持 Java、NodeJS、Go；SDK 示例明确 token 需要调用方注入，多实例部署时 token 获取逻辑需要自行处理。 | 连接器必须把 token 生命周期、刷新结果、多实例互刷风险和授权失效记录成 `ConnectorGrant` 状态，不能只在脚本里硬编码 access token。 |
| 餐饮团购订单查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/catering/dining-group-solution/order-query/order_query | 2026-07-02 | 订单查询可按订单 ID/第三方订单号、订单状态加时间范围、用户 ID 等方式查询；SLA 页面列出最大 QPS、页大小和订单状态查询方式。 | v0.1 订单同步走“状态 + 修改时间窗口 + 分页”的增量策略；按 ID 查询只用于补偿和差异核对。 |
| 退款单列表查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/groupon-refund/refund-list-query | 2026-07-02 | 退款查询可按状态、创建时间或完成时间查；官方说明数据准实时、单页最大 100 条，并列出单开发者 QPS 限制。 | 日报不能把退款延迟误判成经营异常；退款同步要保留 `known_delay`、`cursor`、`partial_success` 和 3 天回补窗口。 |
| 查询门店信息：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/life.capacity.shop/shop.query | 2026-07-02 | 门店信息接口用于通过抖音门店 ID 或生活服务商家账户 ID 查询已认领门店，并服务商家/服务商映射与抖音 POI 的关系。 | 门店映射是订单同步前的硬门禁；未映射 POI 的订单只能进入待确认池，不能参与门店排行或店长绩效判断。 |
| 查询商品线上数据：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/product-query/online.get | 2026-07-02 | 商品线上数据包含通过审核后可见的在线/下线数据；服务商与自研商家可见字段存在差异，部分来客创建商品字段会脱敏。 | 套餐/券包同步要记录“字段可见性等级”，不能把服务商角色拿不到的字段当成商品缺失。 |
| 评价查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/catering/dining-group-solution/food-review/query_comment | 2026-07-02 | 餐饮评价接口按游标翻页，并区分已消费/未消费评价等查询条件。 | 评价数据放入 v0.1 P1，不参与核销 GMV 主口径，但可作为门店承接、套餐体验和退款异常的辅助证据。 |
| 抖店商家授权：https://op.jinritemai.com/docs/guide-docs/140/583 与工具型应用授权订购：https://op.jinritemai.com/docs/guide-docs/145/22 | 2026-07-02 | 抖店商家后台应用和工具型应用有不同授权/订购路径，商家授权后才可调用大多数店铺 API。 | 抖店不能和生活服务共用一套授权模型；只有商家同时经营抖店/即时零售/到店自提时才启用 P2。 |
| 巨量引擎商业开放平台：https://open.oceanengine.com/ 与 Refresh Token 文档：https://open.oceanengine.com/labels/34/docs/1696710506097679?origin=left_nav | 2026-07-02 | 巨量开放平台覆盖营销投放、报表分析、创意素材、DMP 等能力；Refresh Token 刷新会返回新的 AccessToken 和 RefreshToken，并更新效期。 | 广告报表必须用独立 `AdAccountGrant`，并记录 refresh token 轮换结果；v0.1 只读报表，不写预算、出价或定向。 |

### 16.2 v0.1 接入前置条件清单

| 检查项 | 需要商家/服务商提供什么 | 未满足时的处理 |
| --- | --- | --- |
| 主体与角色 | 开发者主体、应用类型、是否为自研商家或技术服务商、是否已通过生活服务相关能力审核。 | 标记 `grant_status = blocked_role_missing`，只允许后台导出或人工表导入，不启动 API 同步。 |
| 商家授权 | 抖音来客商户根账户 ID、已授权门店范围、授权时间、授权 scope、授权截图或回调记录。 | 不读取任何订单、券码、退款或账单；生成“完成抖音来客服务应用授权”任务。 |
| 门店映射 | 抖音 POI/门店 ID、来客商户 ID、商家内部门店 ID、门店名称、地址、店长确认人。 | 未确认映射的门店进入 `mapping_status = pending_confirmation`；相关订单只做总量统计，不做分店归因。 |
| 时间口径 | 商家确认日报周期，例如自然日 00:00-23:59、营业日 06:00-次日 05:59 或按门店营业日。 | 默认使用自然日，但所有结论降级为 `medium_confidence`，并提示运营确认口径。 |
| 数据留存 | 原始响应归档路径、脱敏策略、日志可见角色、token 加密方案。 | 不进入生产同步；只能跑沙盒或样例数据。 |
| 广告账号 | 巨量广告账号 ID、授权范围、报表模板、投手确认的转化口径。 | 广告消耗可缺省；投流复盘只输出“缺广告证据”，不计算 ROAS。 |
| 抖店补充 | 商家是否有抖店/即时零售/到店自提业务，以及抖店应用授权方式。 | 默认不启用抖店连接器，避免把电商订单混入生活服务核销口径。 |

### 16.3 P0 同步作业拆分

| 作业 | 输入 | 输出对象 | 分页/频率 | 失败处理 | 人工确认点 |
| --- | --- | --- | --- | --- | --- |
| `sync_grant` | 应用 ID、商户根账户、scope、授权时间、回调或后台授权截图。 | `ConnectorGrant`、`SourceSnapshot` | 授权后立即同步，每日校验一次授权有效性。 | 授权失效生成 `reauthorize_required` 任务，不重试业务接口。 | 老板或运营负责人确认授权范围是否覆盖本次复盘门店。 |
| `sync_stores` | 来客商户根账户 ID、可访问门店范围。 | `Store`、`StoreMappingCandidate` | 授权后全量，每日增量校验。 | 门店接口失败时停止后续订单同步，避免订单无法落门店。 | 店长/运营确认抖音 POI 与内部门店是否一一对应。 |
| `sync_products` | 商品 ID、外部商品 ID、门店或商户范围。 | `Offer`、`OfferVisibilitySnapshot` | 每日 1-2 次；商品变更频繁时按商家确认窗口补拉。 | 字段脱敏或不可见时记录 `visibility_limited`，不判定商品异常。 | 运营确认套餐名称、售卖价、适用门店是否可用于复盘口径。 |
| `sync_orders` | 商户 ID、订单状态、创单/修改时间窗口、分页参数。 | `Order`、`OrderLine`、`SourceSnapshot` | 每小时增量；日报前回补 T-3 天。 | 单页失败记 `partial_success`，按页重试；超过限流进入退避队列。 | 运营确认异常大额订单、第三方订单号缺失和门店缺失映射。 |
| `sync_certificates` | 订单 ID、券 ID、券状态或核销状态查询条件。 | `Verification`、`CertificateStatus` | 每小时增量；订单支付后至少回查到券状态稳定。 | 券状态缺失时不生成核销结论，只生成补查任务。 | 门店确认“已到店但未核销”“已核销但不到账”等差异。 |
| `sync_refunds` | 退款状态、退款创建/完成时间窗口、cursor。 | `Refund`、`RefundReasonSnapshot` | 每小时增量；日报前回补 T-3 天。 | 准实时延迟写入 `known_delay`；不把延迟当退款下降。 | 客服/店长确认高退款套餐原因。 |
| `sync_ledger` | 核销时间窗口、商户 ID、券码或账单查询条件。 | `SettlementLedger`、`SettlementLine` | 每日多次；核销后留出账单生成延迟窗口。 | 当日账单为空时标记 `ledger_pending`，不把净收入记为 0。 | 财务确认分账、服务费、平台扣点和退款扣回。 |
| `sync_ads_report` | 巨量账号、报表模板、日期、计划/创意维度。 | `AdPerformance`、`ReportTemplateSnapshot` | 每日固定拉取；投流复盘前按投手确认模板补拉。 | token 过期先 refresh；报表参数变化时生成“确认报表口径”任务。 | 投手确认消耗、转化目标和线索/核销归因是否可比较。 |

### 16.4 数据质量门禁

进入每日复盘前，抖音连接器必须先产出一份 `DouyinLifeSyncHealth`。只有通过门禁的数据才能用于“已证实结论”；未通过的数据只能生成“强假设”或“待确认问题”。

| 门禁 | 通过标准 | 未通过时复盘降级规则 |
| --- | --- | --- |
| 授权完整性 | `ConnectorGrant.status = active`，scope 覆盖本次需要的门店、订单、退款、账单或广告对象。 | 所有相关指标标记为 `missing_authorization`，不生成经营归因结论。 |
| 门店映射完整性 | 本次有订单/核销的抖音 POI 至少 95% 已映射到内部门店；剩余有待确认列表。 | 门店排行、店长绩效、门店承接结论降级；只保留全商户汇总。 |
| 同步完整性 | 每个同步作业有 `success` 或解释清楚的 `partial_success`，失败页数、失败对象和重试状态可追踪。 | 不输出“下降/增长”的确定结论，只输出“数据不完整，需补拉”。 |
| 时间窗口一致性 | 订单、核销、退款、账单和广告报表使用同一营业日或清楚标注不同时间窗口。 | 跨对象比较降级，例如广告消耗不能直接除以核销 GMV。 |
| 金额单位一致性 | 所有金额统一保存为分，保留原始单位字段和转换日志。 | 金额指标不进入复盘，只生成数据修正任务。 |
| 延迟可解释性 | 退款和账单类对象保留官方延迟说明、最近成功同步时间和回补窗口。 | 当日净收入、退款率和分账结论标记为 `provisional`。 |
| 去重幂等 | 使用 `platform + source_object_type + source_object_id + source_updated_at` 去重，同一同步批次可重放。 | 重复率超过阈值时阻断报表，生成连接器修复任务。 |

### 16.5 复盘可用输出

抖音连接器 v0.1 不直接产出“老板该怎么做”的自然语言结论，而是向语义层交付以下证据包：

| 输出包 | 内容 | 可支撑的复盘问题 | 不可支撑的问题 |
| --- | --- | --- | --- |
| `douyin_life_daily_fact_pack` | 门店、订单、支付金额、券状态、核销、退款、账单和同步健康度。 | 今天抖音生活服务支付 GMV、核销 GMV、退款金额、账单状态分别是多少，哪些门店异常。 | 不能单独证明客户最终来源，也不能证明达人或广告直接带来某笔订单。 |
| `douyin_life_store_exception_pack` | 未映射门店、核销下降门店、退款升高门店、账单缺失门店。 | 哪些门店需要店长确认承接、核销、退款或对账问题。 | 不能直接判定员工服务差，需要评价、客服记录或店长反馈补证据。 |
| `douyin_life_offer_pack` | 套餐/券包在线状态、价格、适用门店、字段可见性。 | 哪些套餐参与核销和退款，哪些套餐字段缺失或不可见。 | 不能自动决定上架、下架或改价，只能生成运营确认任务。 |
| `oceanengine_ads_support_pack` | 广告账号、计划/创意、消耗、点击、平台转化、报表模板快照。 | 投流成本、消耗变化、素材或计划层面的异常。 | 除非平台回传链路明确，否则不能把广告消耗直接归因到具体核销订单。 |

### 16.6 第一版验收样例

用一个三门店餐饮商家做验收时，最小可交付不是“接口能调通”，而是下面这组事实可被复盘层引用：

1. `ConnectorGrant` 显示商家 A 在 2026-07-02 授权了生活服务应用，授权范围覆盖 3 个来客门店，订单/退款/账单/商品查询 scope 可见。
2. `StoreMappingCandidate` 中 3 个抖音 POI 均映射到内部门店 ID；若其中 1 个地址相似但名称不一致，状态必须是 `pending_confirmation`，不能自动合并。
3. 2026-07-01 营业日的订单同步批次可以追踪到每个分页游标、时间窗口、接口名称、源响应 hash 和成功/失败页数。
4. 核销 GMV 下降的结论必须引用 `Order`、`Verification` 和 `SettlementLedger` 三类证据；如果账单因生成延迟为空，只能输出“账单待回补”，不能输出“净收入为 0”。
5. 退款率升高的结论必须列出退款完成时间、退款原因字段可见性、客服/店长待确认任务；没有人工原因确认前，不把责任归到套餐、投流或门店服务。
6. 广告 ROAS 只在投手确认巨量报表模板和转化口径后输出；否则只展示广告消耗和平台转化，结论类型为 `supporting_evidence`。

### 16.7 明确不进入 v0.1 的事项

- 不做自动核销、退款审批、商品上下架、库存同步、价格修改、预算修改、出价修改或定向修改。
- 不保存消费者手机号、券码明文、地址、昵称等身份信息到复盘报告；原始响应如必须归档，需加密、脱敏并限制角色访问。
- 不使用 CDP、抓包或浏览器登录态绕过开放平台权限；后台导出只能作为商家可见页面的辅助证据。
- 不把抖音生活服务、抖店和巨量广告的 GMV/转化简单相加；所有口径必须先进入语义层并标注来源、时间窗口和可信度。
- 不在缺少门店映射、账单延迟、退款回补或广告报表口径确认时生成确定性经营建议。

## 17. 2026-07-03 实施补强：首个商家接入票据

本节把连接器调研落成一张可以交给实施人员、商家运营和后续代码实现共同使用的接入票据。票据目标不是“拿到一个 token”，而是证明某个真实本地生活商家的抖音生活服务数据已经具备进入经营复盘层的条件：授权边界清楚、门店映射可追踪、同步窗口可重放、失败状态可解释、人工确认点可分派。

### 17.1 本轮核验资料

| 来源 | 核验日期 | 公开资料要点 | 对本项目的落地约束 |
| --- | --- | --- | --- |
| 抖音生活服务商家应用概述：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/introduction/overview | 2026-07-03 | 官方把生活服务定义为线下门店本地生活业务，链路包含线上购买、线下核销和 POI 引流；生活服务应用用于给 SaaS 系统增加商品发布、核销、结算等能力，并区分自研商家、技术服务商和小程序接入角色。 | 本项目只把抖音生活服务当成事实和证据来源，不把自己包装成抖音来客替代后台；接入票据必须记录开发者角色和能力审核状态。 |
| 餐饮团购订单查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/catering/dining-group-solution/order-query/order_query | 2026-07-03 | 订单查询支持按订单 ID、第三方订单号、订单状态加时间范围、用户 ID 等方式查询；接口列出 QPS、页大小、cursor、access-token、来客商户根账户 ID 和订单查询 scope。 | `sync_orders` 必须以“状态 + 创建/修改时间窗口 + cursor”为主路径；按 ID 查询只做补偿，不能替代批量增量同步。 |
| 退款单列表查询：https://developer.open-douyin.com/docs/resource/zh-CN/local-life/develop/OpenAPI/general-capabilities/groupon-refund/refund-list-query | 2026-07-03 | 退款查询用于逆向订单核对和差异单确认；支持按退款创建时间或完成时间查询；官方说明准实时延迟、单页 100 条、单开发者 10QPS、cursor 翻页和退款状态枚举。 | 退款率、净收入和退款原因结论必须标记同步延迟与回补窗口；超过 10QPS 或分页失败时只能降级为“待补拉”，不能输出确定性增长/下降结论。 |
| 抖店商家授权：https://op.jinritemai.com/docs/guide-docs/140/583 | 2026-07-03 | 抖店商家后台应用和生活服务商家应用不是同一条授权路径，商家后台应用主要面向自有店铺。 | 接入票据必须把 `douyin_life`、`douyin_shop` 和 `oceanengine_ads` 拆成三组授权，不能用一个“抖音已授权”字段概括。 |
| 巨量引擎 Refresh Token 文档：https://open.oceanengine.com/labels/34/docs/1696710506097679?origin=left_nav | 2026-07-03 | 巨量授权 token 需要刷新并更新有效期；广告 API 能力覆盖报表和营销投放。 | 广告数据只能通过独立 `AdAccountGrant` 进入投流复盘；v0.1 只读报表，预算、出价、定向和素材写操作全部转成投手任务。 |
| Shopify REST Admin API 分页：https://shopify.dev/docs/api/admin-rest/usage/pagination | 2026-07-03 | 成熟 API 把 cursor 分页状态放在响应 header/link 中，并提醒分页参数不能随意改写。 | `SyncCursor` 要原样保存平台返回的 cursor/page 信息、请求参数快照和接口版本，避免日报脚本自行拼页造成漏单。 |
| Stripe API 限流：https://docs.stripe.com/rate-limits | 2026-07-03 | Stripe 要求把限流视作稳定性边界，超过限制返回 429，并建议避免不必要请求负载。 | 抖音连接器必须有全局退避、作业级节流和失败页重试队列；为了赶日报扫全量属于产品禁用行为。 |
| Square OAuth 权限：https://developer.squareup.com/docs/oauth-api/square-permissions | 2026-07-03 | Square 按 API 服务拆分 READ/WRITE 权限，并建议只申请应用真正需要的权限。 | 授权页和实施票据必须按“只读复盘必需、可选辅助、默认禁用写权限”分组，降低商家授权阻力和误操作风险。 |
| Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview | 2026-07-03 | 成熟数据连接器区分 initial sync、incremental sync、re-sync、rollback sync，并用 cursor 记录同步历史。 | v0.1 必须记录首次全量、小时级增量、T-3 回补和人工重拉四种同步类型，复盘引用的事实必须带 `sync_run_id`。 |

### 17.2 `DouyinLifeOnboardingTicket` 字段

| 字段 | 类型 | 必填 | 来源/填写人 | 验收规则 |
| --- | --- | --- | --- | --- |
| `ticket_id` | string | 是 | 系统生成 | 全局唯一，后续授权、同步、复盘和任务都引用它。 |
| `merchant_name` | string | 是 | 老板/运营负责人 | 与营业执照、抖音来客商户名或内部商户名建立映射；不要求三者完全一致，但差异要记录。 |
| `developer_role` | enum: `self_built_merchant` / `technical_service_provider` / `mini_program_partner` / `unknown` | 是 | 实施人员 | `unknown` 时不能启动 API 同步，只能走后台导出或样例数据。 |
| `life_app_review_status` | enum: `not_started` / `submitted` / `approved` / `rejected` | 是 | 实施人员 | 未 `approved` 时不进入生产接口联调。 |
| `life_account_id` | string | 是 | 抖音来客授权记录 | 订单、退款和账单接口都要使用同一商户根账户 ID 或清楚记录分账户限制。 |
| `authorized_store_count` | integer | 是 | 授权回调/后台截图 | 必须大于 0；与商家实际门店数不一致时生成“确认授权门店范围”任务。 |
| `granted_scopes` | string array | 是 | 授权回调/开放平台控制台 | 至少覆盖门店查询、订单查询、退款查询；账单和商品可作为 P1，但缺失时要降级相应结论。 |
| `store_mapping_status` | enum: `not_started` / `partial` / `complete` | 是 | 店长/运营确认 | 未 `complete` 时，门店排行、店长绩效和门店承接结论不得进入“已证实”。 |
| `business_day_window` | object | 是 | 运营负责人 | 记录自然日或营业日边界；未确认时默认自然日并把跨平台比较降级为 `medium_confidence`。 |
| `raw_snapshot_policy` | enum: `encrypted_archive` / `hash_only` / `sample_only` / `missing` | 是 | 技术负责人 | `missing` 时不能进入生产同步；原始响应必须脱敏或加密保存。 |
| `ads_grant_status` | enum: `not_needed` / `pending` / `active` / `expired` | 否 | 投手/广告账户管理员 | 非 `active` 时只展示抖音生活服务交易事实，不计算广告 ROAS。 |
| `douyin_shop_needed` | boolean | 是 | 商家运营负责人 | 仅当商家存在抖店、即时零售或到店自提时启用，默认 false。 |
| `manual_confirmers` | object | 是 | 项目负责人 | 至少包含老板/运营、店长、客服或财务、投手四类角色中的实际责任人。 |

### 17.3 P0 接入作业与阻断条件

| 作业 | 启动前置 | 成功输出 | 阻断条件 | 阻断后动作 |
| --- | --- | --- | --- | --- |
| `preflight_role_check` | 商家提供主体、开发者角色、应用类型和审核状态。 | `ConnectorAccount`，状态为 `ready_for_authorization` 或 `blocked_role_missing`。 | 开发者角色不明、生活服务能力未审核、商家无法确认服务商主体。 | 生成“确认抖音开放平台主体和能力审核”任务；只允许人工表导入。 |
| `capture_life_grant` | 商家在抖音来客授权第三方应用，实施人员保留回调或截图。 | `ConnectorGrant`、授权 scope、授权门店范围、`SourceSnapshot`。 | 授权范围不含订单或退款、授权门店数为 0、无法确认商户根账户。 | 不调用业务接口；生成“重新授权或补充授权范围”任务。 |
| `sync_store_mapping` | `ConnectorGrant.status = active`。 | `StoreMappingCandidate`、`Store`、未匹配门店列表。 | 抖音 POI 与内部门店无法一一对应，或同名多店地址冲突。 | 订单只进总量池；生成店长确认任务。 |
| `initial_orders_backfill` | 门店映射至少覆盖本次试点门店。 | 近 7-30 天 `Order`、`OrderLine`、分页 cursor、源响应 hash。 | cursor 中断、订单接口无权限、时间窗参数不完整、金额单位无法确认。 | 标记 `sync_status = partial_success`；复盘只显示数据缺口。 |
| `initial_refunds_backfill` | 已完成订单回补，退款 scope 可见。 | `Refund`、退款状态、退款完成时间、原因字段可见性。 | 退款接口限流、退款原因字段不可见、只按创建时间未按完成时间回补。 | 退款率结论标记 `provisional`；生成 T-3 回补任务。 |
| `ledger_probe` | 至少有核销或券状态证据。 | `SettlementLedger` 或 `ledger_pending` 说明。 | 账单接口无权限、核销不足 1 小时、分账户账单不可见。 | 净收入和毛利结论降级；财务确认后再补写证据。 |
| `ads_report_probe` | 广告账户管理员授权，投手确认报表模板。 | `AdPerformance`、`ReportTemplateSnapshot`。 | token 过期、报表参数不明、转化目标不可比。 | 投流复盘只列广告消耗，不输出 ROAS 和归因结论。 |

### 17.4 复盘前 `DouyinLifeSyncHealth` 输出

每日复盘读取抖音证据前，连接器必须先交付这份健康对象。它的用途是阻止“不完整数据被 AI 说成确定结论”。

| 字段 | 通过值 | 失败值 | 失败时复盘动作 |
| --- | --- | --- | --- |
| `grant_active` | true | false | 所有抖音生活服务结论标记 `missing_authorization`，只生成重授权任务。 |
| `store_mapping_rate` | `>= 0.95` | `< 0.95` | 保留全商户 GMV；屏蔽门店排行、店长责任和门店承接归因。 |
| `orders_sync_status` | `success` 或可解释的 `partial_success` | `failed` | 不输出订单增长/下降判断，只列补拉范围。 |
| `orders_cursor_complete` | true | false | 订单金额和订单数标记 `incomplete_window`。 |
| `refunds_sync_status` | `success` 或 `partial_success_with_known_delay` | `failed` | 退款率标记 `provisional`；生成客服/运营补拉任务。 |
| `ledger_status` | `ready` 或 `pending_with_delay_reason` | `missing_without_reason` | 净收入、分账、毛利类结论不进入日报主结论。 |
| `amount_unit_checked` | true | false | 所有金额类指标停止输出，直到完成单位修正。 |
| `pii_redaction_checked` | true | false | 复盘报告不展示明细，只保留聚合数和安全修复任务。 |
| `ads_report_confirmed` | true 或 `not_needed` | false | 投流结论只保留消耗事实，不给 ROAS 或核销归因。 |

### 17.5 第一版交付物验收

一个三门店餐饮商家完成 P0 接入时，验收材料应包含以下文件或记录，而不是只口头说明“接口通了”：

| 验收物 | 最低内容 | 谁验收 | 不通过时处理 |
| --- | --- | --- | --- |
| 授权证据包 | `ticket_id`、应用 ID、商户根账户 ID、授权门店、scope、授权时间、授权截图或回调 hash。 | 老板/运营负责人 | 不允许同步订单；先补授权。 |
| 门店映射表 | 抖音 POI、来客门店名、内部门店 ID、地址、店长确认人、确认时间、`mapping_status`。 | 运营负责人/店长 | 未映射门店进入待确认池。 |
| 同步批次日志 | 每个接口的时间窗、分页 cursor、成功页数、失败页数、重试次数、限流退避记录。 | 技术负责人 | 复盘只引用成功批次；失败批次生成修复任务。 |
| 订单/退款/账单事实包 | `Order`、`Verification`、`Refund`、`SettlementLedger` 的脱敏样本和聚合校验。 | 运营/财务 | 金额、时间窗或状态不一致时降级为强假设。 |
| 复盘引用样例 | 至少 3 条结论，每条写明来源对象、时间窗、置信度和人工确认点。 | 老板/代运营负责人 | 没有证据链的结论不得进入日报。 |

通过标准：接入后第一份日报可以明确回答“昨天抖音生活服务支付 GMV、核销 GMV、退款金额、账单状态和门店异常分别来自哪些接口、哪些同步批次、哪些门店映射和哪些人工确认点”。如果只能回答总金额，不能追到授权、分页、门店和源响应快照，则该连接器仍处于试点未验收状态。
