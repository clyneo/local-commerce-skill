# 小红书千帆 / 聚光 / 蒲公英连接器调研

更新时间：2026-07-12
核验范围：小红书电商开放平台、千帆商家经营后台相关公开文档、小红书商业开放平台、聚光 Marketing API、蒲公英官方平台与帮助中心、相邻 SaaS/BI/API 对接案例、成熟 API 同步实践。

## 1. 结论

小红书连接器不能按“一个小红书后台”来设计。对本地生活商家来说，小红书至少有三条彼此独立的经营证据链：

1. **千帆 / 电商开放平台路径**：用于小红书店铺、商品、无物流商品、订单、售后、库存、财务、会员通和即时零售等交易/履约数据。它能证明“小红书店内发生了什么交易或售后”，但不能自然证明线下到店核销、客户来源或美团/抖音成交归因。
2. **聚光 / 商业开放平台路径**：用于广告账户、计划、单元、创意、消耗、曝光、点击、线索、站内互动和广告转化报表。它能证明“投放侧消耗和平台归因表现”，但不能直接替代商家收银、核销和真实到店数据。
3. **蒲公英路径**：用于品牌与达人/博主合作、选人、报价、合作订单、内容发布、投后数据和合规行业限制。它能证明“达人合作过程和内容表现”，但对本项目应作为种草辅助证据，不能把达人曝光直接写成确定成交。

第一版应做只读和证据留存：读取或导入店铺、商品、订单、售后、广告报表、达人合作订单、内容链接和投后表现；保存授权、导出文件、截图、报表口径和同步批次；不自动改广告预算、不自动创建达人合作订单、不自动私信达人、不自动发布笔记、不自动处理售后、不自动改商品/库存。小红书在本地生活链路中的主要价值是“种草、搜索、线索和辅助转化证据”，必须和抖音、美团、收银/ERP/SCRM 的支付、核销、退款证据分层。

## 2. 外部资料核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 小红书电商开放平台开发者文档：https://open.xiaohongshu.com/document/developer/file/32 | 2026-06-30 | 公开入口说明开发者可注册开放平台账号、创建应用并对接电商开放能力。 | 千帆/店铺交易连接器应从电商开放平台入手，记录开发者主体、应用、授权店铺和权限包。 |
| 小红书开放平台文档中心：https://open.xiaohongshu.com/document/developer/file/4 | 2026-06-30 | 文档中心包含授权流程、签名算法、系统参数、消息推送、接口限流、服务市场审核、开发者协议和数据安全承诺函等栏目。 | 连接器不是只有接口列表，还要把签名、限流、审核、服务市场规范和数据安全材料纳入接入清单。 |
| 小红书软件服务商授权流程：https://open.xiaohongshu.com/document/developer/file/38 | 2026-06-30 | 授权流程公开展示 Web 端授权码 URL 组装方式，授权域名为 `ark.xiaohongshu.com/ark/authorization`，参数包含 `appId`、`redirectUri`、`state`。 | 需要保存授权发起参数、回调状态、授权店铺、scope 和 state 校验结果，不把“拿到 token”当作完整授权。 |
| 小红书签名算法：https://open.xiaohongshu.com/document/developer/file/39 | 2026-06-30 | 开放平台接口调用需要按官方签名算法和系统参数发起请求。 | 客户端封装必须集中处理 app-key、sign、时间戳、环境和日志脱敏，不能散落在复盘逻辑中。 |
| 小红书电商 API 文档目录：https://open.xiaohongshu.com/document/api?apiId=5719&apiNavigationId=5&gatewayId=103&gatewayVersionId=1661&id=24 | 2026-06-30 | 公开目录包含公共 API、订单 API、售后 API、商品 API、库存 API、素材中心 API、物流 API、财务 API、即时零售 API、会员通 API、供货商 API。 | 千帆路径可覆盖店铺交易与履约事实，但第一版只选经营复盘相关读数，不进入物流执行和商品运营执行。 |
| 小红书大学开放平台：https://school.xiaohongshu.com/en/open/ | 2026-06-30 | 官方页面说明开放平台包含平台简介、快速开始、API 文档、联系方式；FAQ 提到订单列表、订单详情、测试/正式环境 host、签名、HTTP 方法和 JSON 格式等问题。 | 接入验收要区分测试环境、正式环境、签名错误、订单导出限制和订单状态变化，不能把 401/403 或订单缺失误判为经营异常。 |
| 小红书开放平台应用开发镜像文档：https://xiaohongshu.apifox.cn/ | 2026-06-30 | 公开镜像列出应用类目：一键搬家、商品优化、打单工具、订单管理、企业 ERP、跨境企业 ERP、商家后台系统；不同类目对应不同 API 和消息权限。 | 需要按业务场景拆应用/权限，企业 ERP 和订单管理可拿订单/售后/库存，不能用商品优化类应用承载完整经营复盘。 |
| 小红书电子面单对接说明：https://open.xiaohongshu.com/document/developer/file/295 | 2026-06-30 | 对接步骤包括注册开放平台服务应用、申请订单接口权限包、添加授权店铺、商家授权、对接线上面单接口。 | 说明小红书接入常见流程是“应用 + 权限包 + 授权店铺 + 商家授权”，本项目也应按这个清单推进。 |
| 小红书聚光平台：https://ad.xiaohongshu.com/ | 2026-06-30 | 聚光定位为小红书一站式广告投放平台，覆盖产品种草、商品销量、客资收集、直播推广、抢占赛道等营销目标。 | 聚光数据进入 `AdPerformance` 和 `LeadSignal`，不能和千帆订单、线下核销混成同一成交口径。 |
| 聚光开放平台 Marketing API 入门指南：https://ad.xiaohongshu.com/openApiDoc?articleId=2777 | 2026-06-30 | 官方公开说明 Marketing API 用于把客户自有平台与小红书广告投放平台整合，构建数据闭环。 | 第一版优先读取广告报表和账户结构，投放管理写能力只生成投手任务。 |
| 聚光开放平台文档：https://ad.xiaohongshu.com/openApiDoc?articleId=3043&uba_index=11&uba_ppre=18.aurora_asset_manage..1712048416043&uba_pre=18.target_package..1712048419713 | 2026-06-30 | 官方公开页面说明聚光满足产品种草、商品销量、客资收集、直播推广等广告诉求，并打通搜索和浏览场景。 | 搜索/浏览广告表现可作为内容种草与搜索承接证据，但仍需商家侧预约、到店、核销来验证实际经营结果。 |
| 小红书商业开放平台文档中心：https://ad-market.xiaohongshu.com/docs-center?articleId=4437&bizType=943 | 2026-06-30 | 公开结果显示 MAPI 接入包含应用授权、刷新 token，`access_token` 有效期 24 小时，可在 `refresh_token` 未过期时刷新。 | 聚光授权要单独记录 token 生命周期和刷新失败任务，不能和千帆店铺授权共用。 |
| 小红书蒲公英平台：https://pgy.xiaohongshu.com/ | 2026-06-30 | 蒲公英官方定位为小红书内容种草与直播合作官方平台。 | 达人合作数据应走蒲公英或后台导出，不使用非授权爬取笔记/达人数据作为默认路径。 |
| 蒲公英帮助中心示例：https://pgy.xiaohongshu.com/help/docs?id=4601&userType=1 | 2026-06-30 | 官方帮助中心涉及品牌/代理在蒲公英平台或 API 创建合作订单时的行业规则提示。 | 达人合作接入要保留行业合规、合作订单和人工审核节点，尤其医药、医疗器械、特殊食品等高监管行业。 |
| 蒲公英小红星任务说明：https://pgy.xiaohongshu.com/help/docs?id=3689&userType=1 | 2026-06-30 | 官方帮助中心说明品牌或代理可在相关任务平台完成任务并获取任务 ID 和密钥。 | 达人/联盟类任务会有外部任务 ID 和密钥，连接器应保存任务来源和凭证状态，不把它混入普通达人合作。 |
| BookingMeta 小红书 API 对接：https://helpcenter.bookingmeta.com/hc/zh-cn/articles/47078996815513-%E4%B8%8E%E5%B0%8F%E7%BA%A2%E4%B9%A6%E9%80%9A%E8%BF%87-API-%E5%AF%B9%E6%8E%A5 | 2026-06-30 | 相邻旅游/票务 SaaS 案例显示，商家需先开通小红书店铺并发布商品，可通过 Web 或千帆 APP 授权；商品需要在后台配置商家编码；仅支持特定无物流商品订单；授权有效期、订单缓冲池、取消/售后处理都有业务限制。 | 真实接入不是抽象 OAuth，要落到店铺、商品编码映射、无物流商品、订单缓冲、客服补全、退改同步和角色权限。 |
| 观远 BI 小红书广告平台对接：https://community.guandata.com/portal.php?aid=396&mobile=2&mod=view | 2026-06-30 | 相邻 BI 连接器实践将聚光、乘风和商业开放平台拆开；开放平台用于创建应用、OAuth 授权和 API 网关；企业主体、专业号、广告身份和应用回调是前置条件。 | 本项目广告连接器要把聚光、乘风/电商广告和 ad-market 授权分开建模，不能只写“小红书广告 API”。 |
| Shopify Admin API 分页：https://shopify.dev/docs/api/admin-rest/usage/pagination | 2026-06-30 | 官方 REST Admin API 使用 cursor-based pagination，业务逻辑不应篡改 Link header 中的 cursor。 | 小红书同步也要持久化官方 cursor/page token 或页码状态，不在复盘层假设分页方式。 |
| Stripe API 分页与限流：https://docs.stripe.com/api/pagination 与 https://docs.stripe.com/rate-limits | 2026-06-30 | 官方列表接口使用 `limit`、`starting_after`、`ending_before`，遇到限流需要退避。 | 小红书订单、售后、广告报表同步要有退避、重试、断点和幂等去重。 |
| Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview | 2026-06-30 | Fivetran 区分初始同步、增量同步和 cursor 记录；无法增量时会重拉。 | 第一版需要把首次全量、日常增量、售后回补、报表重拉和导出重传分开写入证据模型。 |

## 3. 账号与角色要求

### 3.1 千帆 / 电商开放平台路径

适用对象：

- 已开通小红书店铺、千帆商家后台或小红书电商经营能力的商家。
- 有自研系统、ERP、OMS、票务/预约/无物流履约系统的本地生活商家。
- 服务多商家的软件服务商、ERP/打单/订单管理/企业 ERP 类应用开发者。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 开发者主体 | 企业或平台认可主体；按第三方开发者或商家自研申请。 | `ConnectorAccount` 记录主体、开发者类型、应用类目、审核状态。 |
| 应用类目 | 一键搬家、商品优化、打单工具、订单管理、企业 ERP、跨境企业 ERP、商家后台系统等类目权限不同。 | 第一版优先订单管理 / 企业 ERP / 商家后台系统类，避免权限不匹配。 |
| 权限包 | 公共、授权、订单、售后、商品、库存、素材、物流、财务、即时零售、会员通等。 | 只申请复盘所需读权限；发货、售后审核、库存同步等写权限默认禁用。 |
| 授权店铺 | 应用添加授权店铺，商家使用主账号或被授权管理员完成授权。 | 保存店铺 ID、授权账号、授权时间、scope、有效期和撤销状态。 |
| 商品映射 | 无物流/服务类商品需在小红书后台配置商家编码或与外部系统规格映射。 | `OfferMapping` 把小红书商品/SKU 映射到内部套餐、服务项目、票种或预约项目。 |
| 环境与签名 | 测试/正式环境 host、系统参数、签名算法、JSON body 和 HTTP 方法需正确。 | `client` 层统一处理环境、签名、错误码、日志脱敏和重试。 |

### 3.2 聚光 / 商业开放平台路径

适用对象：

- 有小红书聚光广告账户的品牌、代理商、代运营或本地生活商家。
- 需要批量读取广告账户、计划、单元、创意、素材、消耗和报表的团队。
- 希望把小红书广告与抖音、美团、线下预约/核销一起复盘的团队。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 广告身份 | 聚光品牌主、代理商、代运营或平台认可的广告账户管理员。 | `AdAccountGrant` 单独记录广告主体、账户、代理关系和可见范围。 |
| 商业开放平台应用 | 在 `ad-market.xiaohongshu.com` 创建应用、配置回调、完成 OAuth 授权。 | 不复用千帆 token；单独保存 app、secret、token、refresh 状态。 |
| 授权账号 | 公开资料提示授权时需确认当前账号为品牌/代理主账号。 | 授权页前置检查：账号角色、广告账户、scope、授权有效期。 |
| token 生命周期 | 公开资料显示 access_token 有效期 24 小时，可用 refresh_token 刷新。 | 同步任务前检查刷新窗口，刷新失败生成“聚光重授权”任务。 |
| 报表口径 | 广告报表维度和指标需由投手/代理商确认。 | 保存报表模板、指标字段、维度、时间粒度和口径说明。 |

### 3.3 蒲公英 / 达人合作路径

适用对象：

- 通过蒲公英与达人、博主、主播做内容种草或直播合作的品牌/商家。
- 需要复盘达人报价、合作订单、内容发布、挂链/组件、投后表现的运营团队。
- 有高监管行业资质要求的医美、健康、食品、母婴等本地生活商家。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 品牌/代理身份 | 蒲公英平台品牌或代理账号。 | 记录品牌、代理、行业、资质和合作主体。 |
| API 或后台权限 | 蒲公英公开平台为官方入口，部分 OpenAPI 门槛可能需要白名单或消耗门槛。 | 第一版默认支持后台导出/人工导入；API 只在官方开通后启用。 |
| 合作订单 | 合作流程包含选人、报价、下单、内容发布、投后数据、可能的加热订单。 | `CreatorCollaboration` 记录从报价到发布到复盘的状态链。 |
| 行业合规 | 医疗、三品一械等行业创建合作订单时会触发平台规则提示。 | 高风险行业必须增加老板/法务/运营人工确认点。 |
| 内容链接 | 发布笔记、直播、组件、挂链和任务 ID 需要可追溯。 | 保存内容 ID、链接、发布时间、挂载商品/组件和截图证据。 |

## 4. 推荐授权与接入流程

### 4.1 千帆 / 电商开放平台路径

1. 确认商家是否已开通小红书店铺、千帆后台和对应经营类目。
2. 判断商品类型：实物、无物流商品、预约/票务、服务券、即时零售或会员服务；本地生活第一版优先无物流/预约/服务类订单。
3. 确认开发者类型：软件服务商、商家自研、ERP/订单管理工具，选择正确应用类目。
4. 注册开放平台账号，创建应用，配置回调地址、消息推送地址、测试/正式环境。
5. 申请最小权限包：授权、公共、商品查询、订单查询、售后查询、财务/结算查询；库存、发货、售后审核、商品修改先不作为默认能力。
6. 添加授权店铺，引导商家主账号或管理员完成授权。
7. 同步店铺、商品、SKU、商家编码和内部门店/项目映射。
8. 同步订单、订单状态、售后、退款、财务结算或账单；保存原始响应、请求参数、分页状态、接口版本。
9. 对接消息推送时，只用于补充变更提示；日报仍以可重放的批量同步为准。
10. 映射到语义层：`Store`、`Offer`、`Order`、`Refund`、`SettlementLedger`、`CustomerSourceSignal`。

第一版验收点：

- 至少一个授权店铺可以查询店铺/商品/订单或通过后台导出取得同等证据。
- 小红书商品/SKU 能映射到内部套餐、服务项目、票种或预约项目。
- 订单、售后、退款和账单有同一批次证据，不把缺失订单当作 0。
- 无物流商品、预约补全、客服确认、取消/退款规则能被记录为人工确认点。

### 4.2 聚光 / 商业开放平台路径

1. 确认商家是否有聚光广告账户、代理关系和投手/代运营负责人。
2. 在商业开放平台创建应用，配置合法回调地址，选择聚光广告 API / 电商广告 API 场景。
3. 引导品牌或代理主账号完成授权，保存广告账户、授权 scope、token 有效期和刷新状态。
4. 读取账户、计划、单元、创意、素材、日期报表、消耗、曝光、点击、互动、线索和平台转化。
5. 让投手确认报表口径：目标类型、转化事件、归因窗口、搜索/浏览场景、是否包含直播/店铺成交。
6. 按账户、计划、创意和日期同步报表；保存报表参数、维度、指标、接口版本和原始响应。
7. 映射到语义层：`AdCampaign`、`AdGroup`、`AdCreative`、`AdPerformance`、`LeadSignal`、`SearchTermSignal`。

第一版验收点：

- 能说明每条广告数据来自哪个广告账户、哪个计划/创意、哪个日期和哪个报表模板。
- 广告消耗和千帆订单、美团核销、线下预约之间只做证据关联，不做未经证实的确定归因。
- token 刷新失败、账号无权限、报表字段缺失、口径未确认会生成数据质量提示。

### 4.3 蒲公英 / 达人合作路径

1. 确认商家是否通过蒲公英做达人合作，是否具备品牌/代理账号和行业资质。
2. 判断接入方式：官方 API、后台导出、合作订单截图、人工合作台账。
3. 如果开通 API，读取达人档案、报价、合作订单、SPU/组件、内容链接、发布时间、投后累计数据。
4. 如果没有 API，使用浏览器辅助导出或人工表：保存蒲公英页面截图、合作订单号、达人主页、报价、任务状态、内容链接和投后数据截图。
5. 对高监管行业和高预算达人，要求运营/老板/法务确认合作内容、资质和发布状态。
6. 映射到语义层：`Creator`、`CreatorCollaboration`、`ContentAsset`、`CreatorPerformance`、`CostItem`、`CustomerSourceSignal`。

第一版验收点：

- 每个达人合作能追溯到报价、合作订单、内容发布和投后数据。
- 没有挂链、未按时发布、内容删除、口径缺失会进入任务池。
- 达人合作只输出“辅助影响/待验证假设”，除非与订单、预约、核销或客户口述来源形成证据链。

## 5. 可读数据范围

### 5.1 P0 必读对象

| 内部对象 | 小红书来源 | 关键字段 | 用途 | 第一版策略 |
| --- | --- | --- | --- | --- |
| `Merchant` | 千帆店铺、商业开放平台、蒲公英品牌账号 | 主体、店铺、品牌、代理、授权状态 | 数据隔离、授权审计 | P0 |
| `Store` | 千帆店铺、即时零售门店、人工映射 | 店铺/门店 ID、名称、城市、地址、经营类目 | 门店承接和线下映射 | P0，可能需人工补充 |
| `Offer` | 商品 API、千帆商品、商家编码、SPU/组件 | 商品 ID、SKU、标题、价格、服务类型、商家编码 | 套餐/服务项目映射 | P0 |
| `Order` | 订单 API、后台导出、SaaS 接入 | 订单 ID、支付时间、状态、金额、商品/SKU、用户脱敏标识 | 小红书店内交易事实 | P0 |
| `Refund` | 售后 API、取消/退款记录 | 售后单、退款状态、申请/完成时间、金额、原因 | 净收入、售后异常 | P0 |
| `SettlementLedger` | 财务 API、账单下载、SaaS 对账 | 账单日期、结算金额、平台费用、退款扣减 | 财务复盘 | P1 |
| `AdPerformance` | 聚光报表 | 账户、计划、单元、创意、消耗、曝光、点击、互动、线索、转化 | 投流复盘 | P0 for ad review |
| `LeadSignal` | 聚光客资、表单、私信/留资导出 | 线索时间、来源计划、线索状态、门店意向 | 客资承接 | P1，需脱敏 |
| `Creator` | 蒲公英、人工达人表 | 达人 ID、昵称、领域、报价、粉丝/画像指标 | 达人筛选与复盘 | P0 for creator review |
| `CreatorCollaboration` | 蒲公英合作订单、后台截图、人工台账 | 合作订单、报价、任务状态、发布时间、内容链接 | 达人履约证据 | P0 |
| `ContentAsset` | 蒲公英/笔记链接/聚光创意 | 笔记/直播/素材 ID、标题、链接、发布时间、挂载组件 | 内容种草证据 | P0 |
| `CustomerSourceSignal` | 客户口述、私信、搜索、人工来源表 | 来源平台、关键词、笔记/达人、置信度 | 开环归因辅助 | P1 |

### 5.2 明确拿不到或暂缓的数据

| 数据 / 能力 | 当前判断 | 处理方式 |
| --- | --- | --- |
| 平台全量笔记、评论、用户画像抓取 | 公开资料未显示普通商家可通过官方 API 任意读取，且涉及平台规则和个人信息。 | 禁止默认爬取；只保存商家授权可见内容、合作内容链接和截图。 |
| 小红书搜索关键词完整明细 | 聚光可能有搜索/浏览广告数据，普通自然搜索明细开放边界不明确。 | 作为 `SearchTermSignal` 或人工观察项，置信度低于广告报表。 |
| 私信明文、手机号、用户身份 | 涉及个人信息与平台沟通规则。 | 第一版不读取明文字段；线索进入复盘前脱敏或哈希。 |
| 自动发布笔记 / 自动私信达人或用户 | 高合规风险，不属于复盘助手定位。 | 禁用，只生成内容建议或达人跟进任务。 |
| 自动处理售后、退款、拒单、发货 | 改变交易和消费者权益。 | 禁用；如果商家已有 OMS/SaaS，读取处理结果。 |
| 自动创建蒲公英合作订单或支付尾款 | 涉及预算、法务、行业合规和达人合同。 | 禁用，只生成达人 BD / 老板确认任务。 |
| 把小红书曝光直接归因到美团/抖音核销 | 缺少跨平台确定身份链路。 | 只能作为强假设或辅助影响，需要订单、核销、客户口述、搜索词等交叉证据。 |

## 6. 可写能力与默认禁用项

| 能力 | 官方或相邻系统是否存在 | 第一版策略 | 原因 |
| --- | --- | --- | --- |
| 商品创建/上下架/修改价格 | 电商开放平台商品能力存在 | 禁用自动执行 | 会影响售卖状态、价格和平台审核。 |
| 库存同步/增减库存 | 库存 API 能力存在 | 暂缓，默认禁用 | 本项目不是 ERP/OMS，库存错误会直接影响经营。 |
| 订单发货/物流处理 | 物流/订单能力存在 | 禁用 | 本地生活复盘不替代履约系统。 |
| 售后审核/退款处理 | 售后能力存在 | 禁用 | 涉及消费者权益和资金。 |
| 聚光计划/单元/创意创建或修改 | Marketing API 可能支持投放管理 | 禁用自动执行 | 预算、出价、定向和素材需投手/老板确认。 |
| 蒲公英下单、加热、尾款支付 | 相邻公开资料显示存在合作订单相关能力 | 禁用自动执行 | 涉及达人合同、预算和行业合规。 |
| 笔记发布/私信/评论回复 | 平台后台存在部分能力 | 禁用 | 高平台规则风险，且不是复盘层职责。 |

## 7. 敏感权限与审核门槛

| 权限等级 | 典型权限 | 风险 | 处理方式 |
| --- | --- | --- | --- |
| 低 | 店铺查询、商品查询、广告账户查询、内容链接记录 | 泄露经营配置 | 可申请，按商家隔离和日志脱敏。 |
| 中 | 订单查询、售后查询、广告报表、达人合作订单 | 涉及交易、投放成本、合作预算 | 可申请，限制角色访问并保存证据。 |
| 高 | 财务账单、线索/客资、用户地址/手机号、达人报价 | 涉及财务、个人信息和商业敏感数据 | 默认脱敏展示，财务/老板角色可见。 |
| 极高 | 商品/库存/售后/投放/蒲公英下单写操作 | 改变经营状态、资金或消费者权益 | 第一版不申请或申请后在本项目中禁用。 |
| 禁止 | 保存账号密码、cookie、验证码，绕过平台风控抓取笔记/私信 | 平台合规和账号安全风险 | 禁止。 |

审核材料建议：

- 产品说明：经营复盘层、决策证据层、行动分派层，不替代千帆、聚光、蒲公英后台。
- 数据使用说明：读取哪些对象、用于哪些复盘模板、保存多久、谁可见。
- 权限最小化说明：第一版只读和证据留存，不自动售后、不自动改投放、不自动下达人单。
- 商家授权与撤销说明：按店铺、广告账户、品牌/代理账号分别授权和撤销。
- 数据安全说明：token 加密、secret 不落前端、日志脱敏、原始快照 hash、按商家隔离。
- 高监管行业说明：医美、医疗、食品、母婴等达人合作需人工确认资质和内容合规。

## 8. 字段与接口范围

### 8.1 授权与账号

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `grant_id` | 内部生成 | 一次授权记录。 |
| `connector` | 固定值 | `xiaohongshu_qianfan`、`xiaohongshu_juguang`、`xiaohongshu_pgy`。 |
| `source_account_id` | 千帆店铺、聚光广告账户、蒲公英品牌/代理 | 来源账号。 |
| `merchant_id` | 内部商家 | 本项目商家 ID。 |
| `developer_type` | 开放平台应用 | third_party_service_provider、merchant_self_built、brand、agency。 |
| `app_category` | 开放平台应用 | 订单管理、企业 ERP、商家后台系统、聚光广告 API 等。 |
| `scopes` | 授权记录 | 授权范围列表。 |
| `authorized_store_ids` | 千帆授权 | 可访问店铺/门店。 |
| `authorized_ad_account_ids` | 聚光授权 | 可访问广告账户。 |
| `token_expires_at` | 授权接口 | access token 到期时间。 |
| `refresh_token_expires_at` | 授权接口 | refresh token 到期时间。 |
| `grant_status` | 授权查询/同步 | active、expired、revoked、scope_missing、blocked_by_review。 |

### 8.2 商品 / Offer

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `offer_id` | 内部生成 | 统一套餐/服务/商品 ID。 |
| `platform` | 固定值 | `xiaohongshu`。 |
| `source_offer_id` | 商品 API / 千帆后台 | 小红书商品 ID。 |
| `source_sku_id` | 商品 API / 千帆后台 | 小红书 SKU ID。 |
| `merchant_item_code` | 商家编码 / SaaS 映射 | 对接 BookingMeta、ERP、预约系统或收银项目。 |
| `title` | 商品信息 | 商品/服务名称。 |
| `offer_type` | 商品类型 + 人工确认 | physical、no_logistics_service、appointment、voucher、instant_retail。 |
| `sale_price_cent` | 商品 / 订单 | 售价，统一以分存储。 |
| `applicable_store_ids` | 店铺/人工映射 | 可服务门店或线上店铺。 |
| `gross_margin_rule_id` | 语义层 | 毛利规则。 |
| `mapping_confidence` | 系统 + 人工 | confirmed、probable、conflict、unmapped。 |

### 8.3 订单 / Order

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `order_id` | 内部生成 | 统一订单 ID。 |
| `source_order_id` | 订单 API / 导出 | 小红书订单 ID。 |
| `source_shop_id` | 千帆店铺 | 店铺 ID。 |
| `offer_id` | 商品映射 | 对应套餐/服务/商品。 |
| `store_id` | 人工映射 / 即时零售门店 | 线下门店，可为空。 |
| `paid_at` | 订单 | 支付时间。 |
| `order_status` | 订单 | 源状态和标准状态都保存。 |
| `paid_amount_cent` | 订单 | 支付金额。 |
| `fulfillment_type` | 商品/订单 | no_logistics、logistics、appointment、instant_retail。 |
| `customer_hash` | 脱敏处理 | 不保存明文手机号和身份。 |
| `exported_at` | API/导出 | 订单导出或同步时间；用于解释取消限制。 |
| `evidence_id` | SourceSnapshot | 来源证据。 |

### 8.4 售后 / Refund

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `refund_id` | 售后 API / 导出 | 源售后单 ID。 |
| `source_order_id` | 售后 | 关联订单。 |
| `refund_status` | 售后 | 申请、处理中、同意、拒绝、完成等。 |
| `requested_at` | 售后 | 申请时间。 |
| `completed_at` | 售后 | 完成时间。 |
| `refund_amount_cent` | 售后 | 退款金额。 |
| `reason` | 售后 | 原始原因脱敏保留。 |
| `handled_by` | SaaS/人工 | 客服、运营或系统。 |
| `evidence_id` | SourceSnapshot | 来源证据。 |

### 8.5 广告表现 / AdPerformance

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `ad_account_id` | 聚光授权账户 | 广告账户。 |
| `campaign_id` | 聚光报表 | 计划 ID。 |
| `ad_group_id` | 聚光报表 | 单元 ID。 |
| `creative_id` | 聚光报表 | 创意或素材 ID。 |
| `date` | 聚光报表 | 报表日期。 |
| `objective` | 报表/人工确认 | 产品种草、商品销量、客资收集、直播推广等。 |
| `cost_cent` | 聚光报表 | 消耗。 |
| `impressions` | 聚光报表 | 曝光。 |
| `clicks` | 聚光报表 | 点击。 |
| `interactions` | 聚光报表 | 点赞、收藏、评论、关注等，按字段原文保存。 |
| `leads` | 聚光客资 | 留资数量，需脱敏。 |
| `conversions` | 聚光报表 | 平台归因转化，必须保留口径说明。 |
| `report_template_id` | 内部 | 报表参数快照。 |

### 8.6 达人合作 / CreatorCollaboration

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `collaboration_id` | 内部生成 | 合作记录 ID。 |
| `source_order_id` | 蒲公英 / 人工台账 | 合作订单或任务 ID。 |
| `creator_id` | 蒲公英 / 人工台账 | 达人 ID。 |
| `creator_name` | 蒲公英 / 人工台账 | 达人昵称，展示时可按权限脱敏。 |
| `quoted_price_cent` | 蒲公英/人工 | 报价。 |
| `final_cost_cent` | 结算/人工 | 实际成本。 |
| `content_asset_id` | 内容链接 | 笔记/直播/组件。 |
| `planned_publish_at` | 合作订单 | 计划发布时间。 |
| `published_at` | 内容链接/后台 | 实际发布时间。 |
| `status` | 合作订单 | invited、ordered、content_pending、published、data_ready、settled、cancelled。 |
| `performance_snapshot_id` | SourceSnapshot | 投后数据证据。 |
| `compliance_confirmed_by` | 人工确认 | 高风险行业确认人。 |

## 9. 频率、分页与同步限制

公开资料能确认小红书开放能力存在授权、签名、系统参数、测试/正式环境、接口限流、token 生命周期、服务市场审核和权限包差异；但不同 API 的具体 QPS、分页字段和回补窗口需在应用审核和授权后实测补齐。第一版采用保守策略：

| 同步对象 | 增量键 | 回补窗口 | 分页策略 | 失败处理 |
| --- | --- | --- | --- | --- |
| 授权状态 | `grant_updated_at` | 每次同步前检查 | 不适用 | 失败则停止业务同步并生成重授权任务。 |
| 店铺 / 门店 | `updated_at` 或全量 | 每日轻扫 | 保存官方 cursor/page 或页码 | 缺门店不进入门店排名。 |
| 商品 / SKU | `updated_at` 或全量 | 每日全量轻扫 + 变更回补 | 保存分页状态 | 未映射商品不输出毛利和项目表现。 |
| 订单 | 支付/更新时间 | 近 3-7 天回补 | 优先官方 cursor；无 cursor 则时间窗 + 页码 | 半截数据标记 `partial_success`。 |
| 售后 / 退款 | 申请/更新时间 | 近 14-30 天回补 | 单独同步，不只依赖订单状态 | 历史订单净收入重算。 |
| 财务账单 | 账单日期 | T+1、T+3、月末重拉 | 按账期/文件 | 缺账单时净收入降级为强假设。 |
| 广告报表 | 报表日期 | 近 7 天 + 月末重拉 | 按账户、计划、创意、日期 | 只支撑投流证据，不直接改预算。 |
| 达人投后数据 | 合作订单/内容 ID | 发布后 1、3、7、14、30 天 | 按合作订单或内容列表 | 无投后数据则只做履约复盘。 |
| 后台导出 | 导出文件 hash | 按用户选择日期 | 不适用 | 字段体检失败则进入人工映射。 |

同步状态建议字段：

| 字段 | 说明 |
| --- | --- |
| `sync_run_id` | 本次同步批次。 |
| `connector` | `xiaohongshu_qianfan_api`、`xiaohongshu_juguang_api`、`xiaohongshu_pgy_export`、`xiaohongshu_browser_export`。 |
| `merchant_id` | 内部商家 ID。 |
| `source_account_id` | 店铺、广告账户、品牌/代理账号。 |
| `scope` | stores、offers、orders、refunds、ledger、ad_report、creator_orders、content_assets。 |
| `time_window_start` / `time_window_end` | 查询时间窗。 |
| `cursor` / `page_token` / `page_number` | 官方或导出分页状态。 |
| `source_environment` | sandbox、production、qianfan、juguang、pgy、manual_export。 |
| `status` | running、success、partial_success、failed、blocked_by_auth、blocked_by_review。 |
| `raw_snapshot_path` | 原始响应、导出文件或截图归档路径。 |
| `quality_flags` | scope_missing、rate_limited、field_missing、mapping_missing、token_expired、report_metric_unconfirmed。 |

## 10. 数据质量与异常规则

| 异常 | 识别方式 | 复盘处理 |
| --- | --- | --- |
| 授权失效 | token 刷新失败、授权查询无权限、店铺/广告账户不可见 | 当天小红书数据不可用，生成重授权任务。 |
| 应用类目不匹配 | 应用只有商品优化权限，却需要订单/售后 | 停止订单同步，生成“申请正确权限包”任务。 |
| 商品未映射 | 小红书商品/SKU 无内部套餐、服务、票种或预约项目 | 可统计店内订单，不输出门店/毛利结论。 |
| 无物流订单需人工补全 | 订单缺出游日期、服务门店、预约项目或客户确认 | 生成客服/运营补全任务，暂不进入核销口径。 |
| 售后滞后 | 历史订单在后续窗口出现退款/取消 | 重算净收入和退款率，报告标注重算。 |
| 广告口径未确认 | 报表目标、转化事件、归因窗口缺失 | 只展示消耗和曝光，不输出 ROI 结论。 |
| 高消耗无承接 | 聚光消耗上升，但预约、私信、核销或客户口述未提升 | 生成投手 + 运营联合检查任务。 |
| 达人发布异常 | 未按时发布、未挂组件、内容删除、投后数据缺失 | 生成达人 BD 跟进任务，不自动追责。 |
| 种草归因过强 | 只有曝光/互动，无搜索、预约、订单、核销证据 | 结论降级为“待验证假设”。 |
| 导出字段变更 | 后台导出缺少订单号、金额、状态、计划 ID 等字段 | 字段体检失败，进入人工映射。 |

## 11. 合规风险

| 风险 | 场景 | 控制措施 |
| --- | --- | --- |
| 越权读取 | 一个服务商 token 读取非授权店铺、广告账户或品牌数据 | 每次请求绑定授权店铺/账户，保存授权快照。 |
| 凭证泄露 | appSecret、access token、refresh token 打到日志或前端 | secret 后端保存，token 加密，日志只保留授权 ID 和 hash。 |
| 用户隐私 | 订单、线索、私信、地址、手机号、评价内容含个人信息 | 进入复盘前脱敏；报告只展示必要聚合。 |
| 平台规则绕过 | 抓取非授权笔记、评论、私信或达人画像 | 禁止；官方 API、后台导出、人工台账优先。 |
| 口径混淆 | 把广告转化、店铺支付、线下核销、客户口述来源混成一个成交 | 语义层拆分 `platform_fact`、`merchant_fact`、`ad_attribution`、`inferred_signal`。 |
| 自动执行风险 | 自动改投放、自动下达人单、自动售后、自动私信 | 默认禁用写能力，只生成任务和草稿。 |
| 行业合规 | 医美、健康、食品、母婴等达人合作内容违规 | 高风险行业增加资质、法务或老板确认。 |
| 数据延迟误判 | 广告报表、达人投后、售后退款存在回补 | 保存 `data_freshness` 和回补窗口，报告标注未完备。 |

## 12. 第一版接入策略

### 12.1 P0：小红书经营证据读数闭环

第一版先做：

1. 分别记录千帆店铺、聚光广告账户、蒲公英品牌/代理账号授权。
2. 同步或导入商品/SKU/服务项目，并完成人工映射。
3. 同步或导入订单、售后、退款、账单，保存原始响应和导出证据。
4. 同步或导入聚光广告日报，保存报表模板和口径。
5. 同步或导入蒲公英合作订单、达人、内容链接和投后表现。
6. 输出给语义层：`Offer`、`Order`、`Refund`、`AdPerformance`、`CreatorCollaboration`、`ContentAsset`、`CustomerSourceSignal`。

日报可回答：

- 今天小红书店铺支付订单和退款分别是多少，哪些商品/服务还未映射到内部项目。
- 今天聚光消耗、曝光、点击、线索、平台转化发生了什么变化。
- 本周哪些蒲公英达人已发布、未发布、已出投后数据或需要 BD 跟进。
- 哪些小红书线索能与预约、到店、核销或客户口述来源交叉印证。

### 12.2 P1：本地生活辅助归因闭环

第二步补：

- 客户口述来源表：是否来自小红书笔记、达人、搜索词、私信、收藏夹。
- 门店/客服登记：小红书私信或电话预约是否到店。
- 美团/抖音搜索承接：小红书投放/达人发布后，美团/抖音品牌词、套餐词是否变化。
- 达人内容生命周期：发布后 1、3、7、14、30 天的曝光、互动、搜索、预约、核销变化。

复盘使用原则：

- 小红书广告和达人数据通常是“影响证据”，不是“成交事实”。
- 只有当小红书线索与预约、订单、核销、客户口述或唯一活动码能串起来时，才升级为较高置信度。
- 与美团/抖音成交冲突时，不抢归因，只输出“可能辅助影响”和待确认问题。

### 12.3 P2：官方写能力的未来边界

只有在以下条件同时满足时，才考虑接入低风险写回：

- 商家明确需要把内部任务状态或备注回写到自有 SaaS，而不是直接改平台经营状态。
- 官方权限和审核允许，且该写入不影响商品售卖、资金、投放预算、达人合同或消费者权益。
- 每次写入前有人工确认人、审批记录、回滚方案和审计日志。

千帆商品/库存/售后、聚光投放执行、蒲公英下单/付款/私信仍不作为默认能力。

## 13. 第一版不做什么

- 不自动发布小红书笔记、评论或私信。
- 不自动创建、修改、上下架商品或同步库存。
- 不自动处理售后、退款、发货或拒单。
- 不自动调整聚光预算、出价、定向、计划、单元或创意。
- 不自动创建蒲公英合作订单、支付尾款或催达人。
- 不抓取非授权笔记、评论、私信、粉丝画像。
- 不保存用户手机号、地址、明文私信、账号密码、cookie。
- 不把小红书曝光、点击、收藏、搜索直接归因成美团/抖音/线下核销。

## 14. 人工确认点

| 节点 | 谁确认 | 确认内容 | 未确认时处理 |
| --- | --- | --- | --- |
| 店铺授权 | 老板/运营负责人 | 授权店铺、应用、scope、有效期 | 不同步千帆交易数据。 |
| 广告授权 | 投手/代运营/老板 | 聚光账户、代理关系、报表口径、转化事件 | 只展示授权状态，不产出投流结论。 |
| 蒲公英账号 | 达人 BD/运营负责人 | 品牌/代理账号、行业资质、合作权限 | 只允许人工台账导入。 |
| 商品映射 | 运营/店长/财务 | 小红书商品/SKU 对应内部套餐、服务、门店、毛利规则 | 不输出门店和毛利结论。 |
| 无物流订单补全 | 客服/运营 | 出游日期、预约项目、服务门店、客户确认 | 订单留在待确认池。 |
| 广告 ROI 口径 | 投手/财务 | 消耗、转化、客资、核销、毛利是否可比 | ROI 降级为强假设。 |
| 达人履约 | 达人 BD | 是否发布、是否挂组件、是否按脚本、是否出投后数据 | 生成跟进任务。 |
| 归因升级 | 老板/运营负责人 | 是否把小红书来源纳入高置信度归因 | 未确认时只作为辅助影响。 |
| 高监管内容 | 老板/法务/合规 | 资质、文案、禁词、达人行业规则 | 未确认时不建议加码。 |

## 15. 验收标准

一个真实商家完成第一版接入后，至少要能验证：

1. 授权记录能说明是哪一个小红书店铺、聚光广告账户、蒲公英品牌/代理账号，以及各自 scope 和有效期。
2. 小红书商品/SKU 与内部套餐、服务项目、票种或预约项目有映射，或明确处于待确认状态。
3. 指定日期内订单、售后、退款、广告报表和达人合作数据能追溯到 `SourceSnapshot`。
4. 广告报表中的消耗、曝光、点击、线索、平台转化有明确报表模板和口径。
5. 达人合作能追溯到报价、合作订单、内容链接、发布时间和投后数据。
6. 授权失效、权限缺失、签名错误、限流、字段缺失、商品未映射、报表口径未确认都能生成数据质量提示。
7. 复盘输出区分平台事实、商家事实、广告归因、达人辅助影响、客户口述和待确认假设。
8. 系统只给结论、证据、置信度、人工确认点和任务，不替商家执行小红书经营动作。

## 16. 后续实现建议

如进入代码实现，先做轻量接口骨架和导入校验，不先做 UI：

```text
src/connectors/xiaohongshu/
├── qianfan-auth.ts          # 千帆/电商开放平台授权、scope、token 状态
├── qianfan-client.ts        # 签名、系统参数、限流、重试、日志脱敏
├── sync-offers.ts           # 商品/SKU/服务项目同步或导入
├── sync-orders.ts           # 订单同步或导入
├── sync-aftersales.ts       # 售后/退款同步或导入
├── juguang-auth.ts          # 聚光 OAuth、广告账户授权与刷新
├── sync-ad-reports.ts       # 聚光广告报表同步
├── pgy-import.ts            # 蒲公英合作订单/达人/内容导入
├── parse-exports.ts         # 后台导出字段体检
└── map-to-semantic.ts       # 映射到统一经营对象
```

最小数据表：

| 表 | 作用 |
| --- | --- |
| `connector_grants` | 千帆店铺、聚光广告账户、蒲公英品牌/代理授权。 |
| `connector_sync_runs` | 同步批次、时间窗、游标、环境、状态、错误。 |
| `source_snapshots` | API 响应、后台导出、截图、hash、筛选条件。 |
| `offer_mappings` | 小红书商品/SKU 与内部套餐、服务、门店、毛利规则映射。 |
| `semantic_orders` | 统一订单对象。 |
| `semantic_refunds` | 统一售后/退款对象。 |
| `ad_performances` | 聚光广告账户、计划、创意和日报。 |
| `creator_collaborations` | 蒲公英达人合作、报价、状态、内容链接和投后数据。 |
| `customer_source_signals` | 小红书搜索、私信、口述来源和辅助影响证据。 |
| `data_quality_issues` | 授权、字段、分页、口径、映射和归因异常。 |

下一份连接器文档 `docs/connectors/merchant-saas.md` 应沿用“官方/后台/已有 SaaS/人工表”分层结构，重点写清收银、ERP、SCRM、飞书表格如何提供线下核销、预约、客户来源、员工承接和毛利口径，作为小红书种草与真实到店结果之间的校验层。

## 17. 2026-07-05 实施补强：首个商家接入票据与数据契约

本节把前面的调研收束成第一家真实商家可执行的接入票据。小红书在本项目里不能被抽象成单个 connector，而要拆成三份授权、三类证据和一组共同的语义映射：千帆证明店铺交易，聚光证明广告投放，蒲公英证明达人合作与内容履约。三条链路都只能把证据交给复盘层，不能直接替商家确认“成交归因”。

### 17.1 本轮外部核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 小红书电商开放平台开发者文档：https://open.xiaohongshu.com/document/developer/file/32 | 2026-07-05 | 官方入口仍以开放平台应用、开发者身份和电商开放能力为核心。 | 千帆接入票据必须记录开发者主体、应用类型、店铺授权、权限包和审核状态。 |
| 小红书软件服务商授权流程：https://open.xiaohongshu.com/document/developer/file/38 | 2026-07-05 | 授权流程公开说明 Web 授权链路和回调参数，授权不是简单复制 token。 | 接入表单要保存 `state`、回调地址、授权店铺、授权账号和撤销状态，用于解释后续 401/403。 |
| 小红书电商开放平台 API 目录：https://open.xiaohongshu.com/document/api?apiId=5719&apiNavigationId=5&gatewayId=103&gatewayVersionId=1661&id=24 | 2026-07-05 | 公开目录覆盖公共、订单、售后、商品、库存、财务、即时零售、会员通等 API 类目。 | 第一版只拉经营复盘必需读数，库存、售后处理、商品修改等写能力默认禁用。 |
| 聚光开放平台 Marketing API 入门指南：https://ad.xiaohongshu.com/openApiDoc?articleId=2777 | 2026-07-05 | 聚光 Marketing API 用于连接客户自有平台与广告投放平台，支撑投放数据闭环。 | 聚光接入票据独立于千帆，重点记录广告账户、计划、创意、消耗和报表口径。 |
| 小红书商业开放平台文档中心：https://ad-market.xiaohongshu.com/docs-center?articleId=4437&bizType=943 | 2026-07-05 | 公开资料显示商业开放平台包含应用授权和 token 刷新流程，且 token 有生命周期。 | 同步任务前必须检查授权有效期和刷新状态，刷新失败时生成重授权任务，不输出当天广告结论。 |
| 小红书蒲公英平台：https://pgy.xiaohongshu.com/ | 2026-07-05 | 蒲公英是小红书官方内容种草、品牌合作和直播合作平台。 | 达人合作证据优先来自蒲公英后台、官方 API 或商家导出，不默认抓取达人主页和评论。 |
| 蒲公英帮助中心行业规则示例：https://pgy.xiaohongshu.com/help/docs?id=4601&userType=1 | 2026-07-05 | 官方帮助中心围绕合作订单、行业规则和品牌/代理操作提供说明。 | 医美、健康、食品、母婴等本地生活商家要把资质、行业限制和内容确认写入人工确认点。 |
| BookingMeta 小红书 API 对接：https://helpcenter.bookingmeta.com/hc/zh-cn/articles/47078996815513-%E4%B8%8E%E5%B0%8F%E7%BA%A2%E4%B9%A6%E9%80%9A%E8%BF%87-API-%E5%AF%B9%E6%8E%A5 | 2026-07-05 | 相邻 SaaS 案例显示，小红书店铺需先开店、发布商品、完成 API 授权，并在后台配置商品商家编码；无物流商品订单进入缓冲池后还需要补全游玩日期、场次等信息。 | 本项目不能只写“同步订单”，要把商品映射、订单缓冲、客服补全、取消/售后处理和角色菜单权限列为接入验收项。 |
| Shopify Admin API 分页：https://shopify.dev/docs/api/admin-rest/usage/pagination | 2026-07-05 | 官方 API 文档强调 cursor-based pagination，下一页参数应来自响应头或官方游标。 | 小红书同步器要保存官方 cursor/page token 或页码状态，不在复盘层拼接分页。 |
| Stripe API 分页与限流：https://docs.stripe.com/api/pagination 和 https://docs.stripe.com/rate-limits | 2026-07-05 | 成熟 API 以 cursor 遍历列表，并对限流、并发和资源级限制做明确处理。 | 每个同步任务要有退避、重试、幂等键和 `rate_limited` 质量标记。 |
| Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview | 2026-07-05 | 成熟 ELT 产品区分初始同步、增量同步、历史回补和 cursor 状态。 | 第一版同步计划要分首次全量、日常增量、售后回补、广告报表重拉和达人投后补采。 |

### 17.2 `XiaohongshuOnboardingTicket`

首个商家接入时，运营或实施人员先创建一张接入票据，票据通过后才允许进入同步任务。字段建议如下：

| 字段 | 类型 | 必填 | 说明 | 人工确认 |
| --- | --- | --- | --- | --- |
| `ticket_id` | string | 是 | 本项目生成的接入票据 ID。 | 否 |
| `merchant_id` | string | 是 | 内部商家 ID。 | 否 |
| `merchant_industry` | enum | 是 | catering、beauty、fitness、parenting、photo、pet、medical_beauty、education、retail、other。 | 是，高监管行业需老板或合规确认。 |
| `qianfan_shop_ids` | string[] | 条件必填 | 千帆/小红书店铺 ID 或后台店铺名称。 | 是，确认是否为本次复盘范围内店铺。 |
| `qianfan_app_category` | enum | 条件必填 | order_management、enterprise_erp、merchant_backend、other。 | 是，确认是否覆盖订单/售后读权限。 |
| `qianfan_scopes_requested` | string[] | 条件必填 | 公共、授权、商品查询、订单查询、售后查询、财务查询等。 | 是，禁止把发货、售后处理、商品修改作为默认 scope。 |
| `juguang_ad_account_ids` | string[] | 条件必填 | 聚光广告账户 ID 或账户名称。 | 是，投手/代理商确认。 |
| `juguang_report_templates` | object[] | 条件必填 | 报表维度、指标、时间粒度、转化事件、归因窗口。 | 是，未确认时不输出 ROI。 |
| `pgy_brand_or_agency_id` | string | 条件必填 | 蒲公英品牌或代理账号。 | 是，达人 BD 确认。 |
| `pgy_import_mode` | enum | 是 | api、backend_export、manual_sheet、screenshot_only。 | 是 |
| `offer_mapping_owner` | role | 是 | 负责商品/SKU/服务项目映射的人，通常是运营、店长或财务。 | 是 |
| `merchant_item_code_policy` | string | 是 | 小红书商品商家编码与内部套餐、票种、预约项目的编码规则。 | 是 |
| `local_store_mapping_required` | boolean | 是 | 是否要把小红书商品或订单映射到线下门店。 | 是 |
| `source_snapshot_retention_days` | number | 是 | 原始响应、导出文件、截图留存天数。 | 是，涉及个人信息时需脱敏。 |
| `allowed_write_actions` | string[] | 是 | 第一版默认空数组。 | 是，任何写能力需老板审批。 |
| `blocked_reasons` | string[] | 否 | auth_missing、scope_missing、mapping_missing、high_risk_industry_unconfirmed、report_metric_unconfirmed、token_refresh_failed。 | 否 |
| `go_live_decision` | enum | 是 | ready、ready_with_degraded_scope、blocked。 | 是，实施负责人确认。 |

票据的通过标准：

1. 至少有一条可用数据链路：千帆交易、聚光广告或蒲公英合作。只有蒲公英截图时，结论只能用于达人履约复盘，不能进入 GMV 归因。
2. 千帆订单接入前，必须完成商品/SKU 与内部 `Offer` 的映射；无物流/预约类商品必须标记是否需要客服补全游玩日期、场次、门店或客户确认。
3. 聚光接入前，必须由投手确认报表目标、转化事件、归因窗口和是否包含直播/店铺成交；未确认时只展示消耗、曝光、点击。
4. 蒲公英接入前，必须确认合作订单、达人、内容链接、发布时间和投后数据的证据来源；高监管行业必须额外确认资质和内容合规。
5. 第一版 `allowed_write_actions` 为空；如果官方授权里带有写权限，也在本项目连接器层禁用。

### 17.3 P0 同步任务拆分

| 任务 | 触发条件 | 输入 | 输出 | 降级策略 |
| --- | --- | --- | --- | --- |
| `sync_qianfan_grants` | 每次同步前 | app、店铺授权、scope、token 状态 | `ConnectorGrant`、授权快照 | 失败则停止千帆交易同步。 |
| `sync_qianfan_offers` | 首次接入、每日轻扫、商品变更后 | 商品/SKU、商家编码、店铺/服务信息 | `OfferMappingCandidate`、未映射商品清单 | 未映射商品可展示店铺订单，但不输出门店、毛利、套餐结论。 |
| `sync_qianfan_orders` | 每日、运营补采 | 订单列表、订单详情、支付/更新时间窗、分页状态 | `Order`、`SourceSnapshot`、同步游标 | 半截数据标记 `partial_success`，日报不把缺失当 0。 |
| `sync_qianfan_aftersales` | 每日、T+7/T+30 回补 | 售后/退款列表、订单关联 | `Refund`、净收入重算事件 | 售后缺失时净收入降级为强假设。 |
| `sync_juguang_grants` | 每次广告同步前 | 广告账户、OAuth token、refresh 状态 | `AdAccountGrant` | 失败则生成投手/代理商重授权任务。 |
| `sync_juguang_daily_report` | 每日、月末重拉 | 广告账户、计划、单元、创意、日期、报表模板 | `AdPerformance`、`ReportTemplateSnapshot` | 口径缺失时只进入消耗与曝光观察。 |
| `import_pgy_collaborations` | 每日或达人 BD 上传后 | 合作订单、达人、报价、内容链接、投后截图/导出 | `CreatorCollaboration`、`ContentAsset`、`CreatorPerformanceSnapshot` | 无投后数据时只做履约复盘。 |
| `import_xhs_source_signals` | 每日经营复盘前 | 私信/预约导出、客户口述来源表、搜索词台账 | `CustomerSourceSignal` | 未脱敏或字段不全时进入人工清洗。 |
| `map_xhs_to_semantic` | 每批同步后 | 上述对象、商家映射表、证据快照 | 统一经营对象和数据质量问题 | 映射冲突时不覆盖原始事实，生成确认任务。 |

### 17.4 `XiaohongshuSyncHealth`

每日复盘前先生成同步健康对象，复盘模板只读取健康状态为 `ready` 或 `degraded` 的数据。

```json
{
  "merchant_id": "m_1001",
  "date": "2026-07-05",
  "connector": "xiaohongshu",
  "qianfan": {
    "grant_status": "active",
    "offer_mapping_status": "degraded",
    "orders_status": "success",
    "aftersales_status": "partial_success",
    "quality_flags": ["offer_mapping_missing", "aftersales_backfill_pending"]
  },
  "juguang": {
    "grant_status": "active",
    "report_status": "success",
    "metric_definition_status": "confirmed",
    "quality_flags": []
  },
  "pgy": {
    "import_status": "manual_export_received",
    "performance_status": "partial_success",
    "quality_flags": ["post_publish_day_7_missing"]
  },
  "review_readiness": "degraded",
  "blocked_review_sections": ["xhs_gross_margin_by_offer", "creator_roi_confirmed"],
  "required_tasks": [
    {
      "title": "补齐小红书商品与内部套餐映射",
      "owner_role": "运营负责人",
      "due_at": "2026-07-06T12:00:00+08:00",
      "evidence": ["sync_run_xhs_offer_20260705"]
    },
    {
      "title": "回补蒲公英 7 日投后数据截图",
      "owner_role": "达人BD",
      "due_at": "2026-07-08T18:00:00+08:00",
      "evidence": ["pgy_collab_7788"]
    }
  ]
}
```

状态解释：

| 状态 | 含义 | 复盘处理 |
| --- | --- | --- |
| `ready` | 授权、字段、映射、回补窗口均满足当日模板要求。 | 可输出已证实结论。 |
| `degraded` | 核心数据可用，但存在映射、售后、口径或投后缺口。 | 输出结论时标注强假设或待确认，并生成任务。 |
| `blocked` | 授权失效、scope 缺失、字段体检失败或高风险行业未确认。 | 不输出对应复盘段落，只输出补数/重授权/确认任务。 |

### 17.5 数据契约与字段验收样例

首个商家接入时，实施人员要把平台字段映射成以下最小契约，而不是把导出表直接丢给 AI。

| 内部对象 | 小红书来源 | 必填字段 | 质量门禁 | 复盘用途 |
| --- | --- | --- | --- | --- |
| `XhsOfferSource` | 千帆商品/SKU、后台商品导出、商家编码 | `source_offer_id`、`source_sku_id`、`title`、`merchant_item_code`、`price_cent`、`offer_type` | `merchant_item_code` 缺失时不能自动映射内部套餐。 | 套餐表现、毛利、门店承接。 |
| `XhsOrderSource` | 千帆订单 API 或导出 | `source_order_id`、`paid_at`、`paid_amount_cent`、`source_sku_id`、`order_status`、`snapshot_id` | 时间窗、分页、订单状态必须可追溯；缺页时 `partial_success`。 | 小红书店内交易事实。 |
| `XhsAftersalesSource` | 售后/退款 API 或导出 | `refund_id`、`source_order_id`、`refund_amount_cent`、`refund_status`、`requested_at` | 售后需独立回补，不能只从订单状态推断退款。 | 净收入、退款率、客服异常。 |
| `XhsAdReportSource` | 聚光报表 | `ad_account_id`、`campaign_id`、`date`、`cost_cent`、`impressions`、`clicks`、`report_template_id` | 报表模板和转化事件未确认时，不输出 ROI 和成交归因。 | 投流复盘、素材趋势、搜索/浏览辅助信号。 |
| `XhsCreatorSource` | 蒲公英 API、后台导出、人工台账 | `creator_id`、`creator_name`、`collaboration_id`、`quoted_price_cent`、`status`、`content_url` | 没有合作订单或内容链接时，不进入达人履约结论。 | 达人合作复盘。 |
| `XhsContentPerformanceSource` | 蒲公英投后、截图、导出 | `content_url`、`published_at`、`snapshot_at`、`exposure`、`interaction_count` | 只有曝光/互动时只能作为辅助影响，不升级成交事实。 | 内容种草与搜索承接假设。 |
| `XhsLeadSignalSource` | 聚光客资、私信/预约导出、人工来源表 | `signal_at`、`signal_type`、`platform_context`、`customer_hash`、`source_snapshot_id` | 明文手机号、地址、私信内容不得进入复盘报告。 | 客资承接、开环归因。 |

字段验收样例：

| 场景 | 通过 | 不通过 |
| --- | --- | --- |
| 商品映射 | 小红书 SKU `sku_123` 的商家编码能映射到内部 `offer_tea_2p`，且店长确认适用门店。 | 商品标题相似但商家编码为空，系统自动合并到内部套餐。 |
| 无物流/预约订单 | 订单已支付，客服补全预约日期、场次和服务门店，退款回补窗口未发现取消。 | 只有支付订单，无预约日期和服务门店，却进入门店核销排名。 |
| 广告 ROI | 聚光报表口径、客资导出、线下到店或客户口述能串成证据链。 | 只有平台转化数，就写“小红书广告带来核销”。 |
| 达人有效性 | 蒲公英合作订单、内容链接、发布时间、投后数据、品牌词搜索或预约变化一起出现。 | 只有达人曝光增长，就写“达人带来成交”。 |

### 17.6 数据质量规则到行动任务

| 质量规则 | 触发条件 | 任务标题 | 负责人角色 | 验收标准 |
| --- | --- | --- | --- | --- |
| `xhs_auth_expired` | 千帆、聚光或蒲公英授权失效。 | 重新授权小红书账号 | 运营负责人/投手/达人 BD | 新授权快照可见，下一次同步成功。 |
| `xhs_scope_missing` | 应用缺少订单、售后、报表或合作数据权限。 | 申请小红书正确权限包 | 实施负责人 | 权限包截图或审核状态已归档。 |
| `xhs_offer_unmapped` | 商品/SKU 缺少内部套餐或门店映射。 | 补齐小红书商品映射 | 运营负责人/店长 | 所有 P0 商品有 `OfferMapping` 或明确排除原因。 |
| `xhs_order_partial` | 订单同步分页中断、导出字段缺失或时间窗不完整。 | 回补小红书订单数据 | 数据运营 | 指定日期订单同步状态从 `partial_success` 变成 `success`。 |
| `xhs_aftersales_lag` | 近 14-30 天售后回补发现历史退款。 | 重算小红书净收入和退款率 | 财务/运营 | 复盘报告标注重算日期和影响金额。 |
| `xhs_ad_metric_unconfirmed` | 聚光报表目标、转化事件或归因窗口未确认。 | 确认聚光投放报表口径 | 投手/代运营 | 报表模板被投手确认，ROI 结论才允许升级。 |
| `xhs_pgy_performance_missing` | 达人发布后 1/3/7/14/30 日缺投后数据。 | 回补蒲公英达人投后数据 | 达人 BD | 投后截图或导出文件入库，并关联内容链接。 |
| `xhs_high_risk_industry_unconfirmed` | 医美、健康、食品、母婴等行业未确认资质或内容限制。 | 确认小红书内容合规材料 | 老板/法务/运营负责人 | 资质、禁词、内容确认截图归档。 |
| `xhs_attribution_overclaim` | 只有曝光、点击或互动，无预约、到店、核销或客户口述佐证。 | 降级小红书归因结论 | 复盘负责人 | 报告把结论标为辅助影响或待验证假设。 |

### 17.7 第一家商家验收包

第一家商家完成小红书接入后，应交付一个证据包，而不是只交付“已接入”状态：

1. `onboarding_ticket.json`：包含三条链路的授权、scope、人工确认、禁用写能力和 go-live 决策。
2. `source_snapshots/`：至少包含一次千帆商品/订单或后台导出、一次聚光报表或截图、一次蒲公英合作导出或人工台账。
3. `offer_mapping.csv`：小红书商品/SKU、商家编码、内部套餐、适用门店、毛利规则、确认人。
4. `sync_health.json`：当天 `XiaohongshuSyncHealth`，明确 `ready`、`degraded` 或 `blocked`。
5. `data_quality_issues.csv`：所有授权、字段、分页、映射、报表口径、投后回补问题和负责人。
6. `review_citation_examples.md`：至少三条复盘引用样例，分别覆盖交易事实、广告事实和达人辅助影响。

引用样例：

```markdown
- 已证实：2026-07-05 小红书店铺 `shop_abc` 支付订单 18 单，支付金额 12,600 元，来源为千帆订单同步 `sync_run_xhs_order_20260705`；其中 3 单商品映射缺失，暂不进入门店毛利排名。
- 强假设：聚光计划 `campaign_7788` 当日消耗上升 38%，曝光和点击同步上升，但线下预约表尚未回补，暂只判断为种草/客资增长信号，不写成核销增长。
- 待确认：蒲公英达人 `creator_456` 已发布笔记并有 3 日投后截图，但未确认是否挂载正确组件，由达人 BD 在 2026-07-08 18:00 前补证据。
```

验收标准：

- 任何一条小红书结论都能追溯到 `source_snapshot_id`、同步批次、时间窗、字段和人工确认人。
- 千帆、聚光、蒲公英三类数据在报告中分开标注，不混写成单一“小红书成交”。
- 报告必须说明哪些数据能证明交易事实，哪些只能作为广告归因或达人辅助影响。
- 所有 `degraded` 和 `blocked` 状态都生成任务，并写清负责人、截止时间、验收标准。
- 自动执行能力保持关闭；本项目只输出复盘结论、证据、置信度、人工确认点和任务。

## 18. 2026-07-12 复核：进入首版复盘前的门禁

本轮把既有小红书连接器调研接入最新路线分支前，重新核验了官方入口和相邻 SaaS 做法。结论没有改变：小红书不是一个单一数据源，而是千帆交易、聚光广告、蒲公英达人合作三条证据链。首版接入必须先通过门禁，再允许进入每日复盘、投流复盘或达人合作复盘。

### 18.1 本轮外部复核

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 小红书开放平台授权流程（软件服务商）：https://open.xiaohongshu.com/document/developer/file/38 | 2026-07-12 | 官方授权链路仍要求按应用、回调地址、`state` 和商家授权完成，不是静态 token 配置。 | `XiaohongshuOnboardingTicket` 必须保存授权发起参数、回调结果、授权账号和撤销状态。 |
| 小红书开放平台 API 目录：https://open.xiaohongshu.com/document/api?apiId=29632&apiNavigationId=242&apiParentNavigationId=20&gatewayId=278&gatewayVersionId=6249&id=84 | 2026-07-12 | 公开目录继续按公共、订单、售后、商品、库存、素材、物流、财务、即时零售、会员通等能力分组。 | 首版只取订单、售后、商品和必要财务读数；库存、物流、售后处理和商品修改仍不进入默认能力。 |
| 聚光开放平台 Marketing API 入门指南：https://ad.xiaohongshu.com/openApiDoc?articleId=3047&categoryId=761 | 2026-07-12 | Marketing API 面向广告客户把自有平台与小红书广告投放平台打通，公开材料强调数据闭环和投放过程能力。 | 聚光连接器要单独记录广告账户、报表模板、转化事件和归因窗口；不要把平台转化数直接写成线下核销。 |
| 蒲公英医疗及三品一械下单管控：https://pgy.xiaohongshu.com/help/docs?id=4601&userType=1 | 2026-07-12 | 官方帮助中心说明品牌/代理通过蒲公英平台或 API 创建特定行业合作订单时会触发行业规则校验。 | 医美、健康、食品、母婴等本地生活商家必须把资质、内容审核和老板/法务确认写进达人合作任务。 |
| BookingMeta 小红书 API 对接：https://helpcenter.bookingmeta.com/hc/zh-cn/articles/47078996815513-%E4%B8%8E%E5%B0%8F%E7%BA%A2%E4%B9%A6%E9%80%9A%E8%BF%87-API-%E5%AF%B9%E6%8E%A5 | 2026-07-12 | 相邻票务 SaaS 案例显示，小红书商品要配置商家编码，特定订单进入缓冲池后还要补全游玩日期、场次等信息。 | 本项目第一版要把商品映射、无物流/预约补全、订单缓冲和客服补证据列为验收项，而不是只检查 API 可用。 |

### 18.2 `XiaohongshuReviewReadinessGate`

每日复盘或专题复盘读取小红书数据前，先生成一个门禁对象。门禁没有通过时，复盘只能输出补证据任务，不能输出确定性经营结论。

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `gate_id` | string | 是 | 本次门禁检查 ID，例如 `xhs_gate_20260712_merchant001`。 |
| `merchant_id` | string | 是 | 内部商家 ID。 |
| `review_type` | enum | 是 | `daily_review`、`ad_review`、`creator_review`、`attribution_review`。 |
| `qianfan_status` | enum | 是 | `ready`、`degraded`、`blocked`、`not_applicable`。 |
| `juguang_status` | enum | 是 | `ready`、`degraded`、`blocked`、`not_applicable`。 |
| `pgy_status` | enum | 是 | `ready`、`degraded`、`blocked`、`not_applicable`。 |
| `required_source_snapshots` | array | 是 | 本次复盘必须引用的快照 ID，例如订单、广告报表、达人合作截图。 |
| `missing_evidence` | array | 是 | 缺少的授权、字段、报表口径、商品映射、投后数据或人工确认。 |
| `allowed_sections` | array | 是 | 可以输出的复盘段落，例如 `xhs_order_fact`、`xhs_ad_spend_observation`。 |
| `blocked_sections` | array | 是 | 必须隐藏或降级的段落，例如 `xhs_roi_confirmed`、`creator_sales_attribution`。 |
| `generated_tasks` | array | 是 | 因门禁失败生成的补数、确认或重授权任务 ID。 |
| `checked_at` | datetime | 是 | 门禁检查时间。 |

门禁规则：

- `qianfan_status != ready` 时，小红书订单只能作为缺口或后台截图线索，不进入 GMV、净收入、退款率和门店排名。
- `juguang_status != ready` 时，只允许展示广告账户是否可用和缺口任务，不输出 ROI、获客成本或归因结论。
- `pgy_status != ready` 时，只允许展示达人合作履约缺口，不判断达人是否带来成交。
- 只有曝光、点击、互动、收藏或内容投后数据时，最高只能进入 `strong_hypothesis`，并必须引用订单、预约、核销或客户口述来源后才允许升级。
- 任一链路涉及明文手机号、私信、预约备注或客户身份时，必须先确认脱敏策略；未脱敏数据不得进入复盘报告。

### 18.3 首版接入优先级

| 优先级 | 接入内容 | 原因 | 首版动作 |
| --- | --- | --- | --- |
| P0 | 千帆商品/SKU、商家编码、订单、售后、后台导出等交易事实 | 这是小红书店内交易事实和退款事实的基础。 | 先做只读同步或人工导入，强制做 `OfferMapping`。 |
| P0 | 聚光广告账户、计划、创意和日报 | 投流复盘需要消耗、曝光、点击、线索和转化口径。 | 只读报表，报表模板由投手确认。 |
| P1 | 蒲公英合作订单、内容链接、发布时间、投后截图或导出 | 达人复盘要看履约和内容表现，但不能直接证明成交。 | API 未开通时走后台导出或人工台账。 |
| P1 | 私信/预约/客户口述来源的脱敏人工表 | 小红书常作为种草和搜索辅助入口，需要商家侧补来源。 | 先用 Manual Import Connector，字段不全时生成客服补登任务。 |
| 暂缓 | 自动改广告预算、创建达人订单、发布笔记、处理售后、修改商品库存 | 涉及预算、合同、消费者权益、平台规则和高风险写权限。 | 只生成草案与人工确认任务，不直接执行。 |

本轮接入最新路线后，`docs/connectors/xiaohongshu.md` 可以作为阶段一里小红书连接器的基准文档；后续若进入代码实现，应优先抽象 `XiaohongshuOnboardingTicket`、`XiaohongshuSyncHealth` 和 `XiaohongshuReviewReadinessGate` 三个对象，而不是先写一个通用“小红书客户端”。
