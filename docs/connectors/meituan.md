# 美团到店 / 团购 / 核销连接器调研

更新时间：2026-07-03
核验范围：美团技术服务合作中心、美团开放平台 OAuth 文档、北极星开放平台迁移说明、美团餐饮/服务零售团购核销公开资料、美团商家后台公开教程、相邻收银/SaaS 对接案例、成熟 API/数据连接器分页与限流实践。

## 1. 结论

美团连接器第一版不能被设计成“直接替商家操作美团后台”的万能接口。更稳妥的路径是把它拆成三层能力：

1. **官方服务商 / 技术服务合作中心路径**：用于具备资质的系统服务商、连锁自研商家或已获美团商务/技术确认的合作方。重点确认团购券查询、验券准备、核销、撤销核销、门店与项目映射、订单/账单/评价等能力是否对当前行业和主体开放。
2. **商家后台导出与 CDP 辅助路径**：用于 API 权限未开通、审批中、字段不完整或仅需对账取数的商家。只做用户可见的报表导出、截图和证据留存，不抓取登录凭证，不绕过权限。
3. **商家已有收银 / ERP / SCRM 路径**：对已经通过银豹、有赞、美团管家、店发发等系统完成美团团购授权和核销的商家，优先从这些系统取得“已核销、已入账、已关联商品/员工/客户”的经营事实，再与美团后台导出或官方 API 交叉校验。

第一版优先读取与复盘有关的数据：门店、团购项目/代金券、券码状态、核销记录、退款/撤销、账单对账、评价、推广消耗或曝光点击数据。默认不自动验券、不自动撤销验券、不自动退款、不自动改推广预算、不自动回复评价。所有写能力只生成待人工确认任务。

## 2. 外部资料核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 美团技术服务合作中心：https://developer.meituan.com/ | 2026-06-30 | 官方入口定位为在安全、合规、有序前提下与合作伙伴开展技术合作，为商家和用户提供服务。 | 美团连接器应按“合作中心能力 + 商家授权 + 场景审核”推进，不能假设任意开发者都能直接调用团购核销接口。 |
| 美团开放平台接入指南：https://open.meituan.com/docs/introduce | 2026-06-30 | 公开搜索结果显示平台基于 OAuth 2.0，第三方应用在用户授权情况下访问美团资源并调用 API。 | 授权对象、scope、access token、refresh token 和授权状态必须成为连接器基础对象。 |
| 美团开放平台 Code 换 Token：https://open.meituan.com/docs/detail?id=2 | 2026-06-30 | 公开结果显示返回 `access_token`、`refresh_token`、`openid` 等，`refresh_token` 有有效期并用于刷新。 | 需要保存 token 到期时间、刷新批次、刷新失败原因和重授权任务。 |
| 美团开放平台刷新 Token：https://open.meituan.com/docs/detail?id=4 | 2026-06-30 | 公开结果显示刷新 access token 会返回新的 refresh token，refresh token 30 天有效且只能使用一次。 | token 刷新要做原子更新和并发锁，避免两个同步任务同时刷新导致授权失效。 |
| 美团开放平台查询授权信息：https://open.meituan.com/docs/detail?id=6 | 2026-06-30 | 公开结果显示可查询是否有授权、scope 列表等。 | 每次同步前应校验授权状态和 scope，不把无权限返回当成“当天无订单”。 |
| 美团开放平台 FAQ：https://open.meituan.com/docs/faq | 2026-06-30 | FAQ 覆盖回调地址校验、access token 生命周期、refresh token 生命周期、OAuth 常见错误码。 | 授权失败、回调校验失败、token 过期应进入数据质量提示和重授权任务，而不是静默失败。 |
| 美团技术服务合作中心团购券日期查询入口：https://developer.meituan.com/docs/api/tuangou-coupon-queryListByDate | 2026-06-30 | 官方 API 文档入口存在，页面内容需要登录/授权后完整查看。 | 可作为团购券批量同步候选接口；字段、分页、权限和 QPS 需在入驻后实测补齐。 |
| 美团技术服务合作中心团购券验券准备入口：https://developer.meituan.com/docs/api/tuangou-coupon-prepare | 2026-06-30 | 官方 API 文档入口存在，公开 URL 指向团购券核销前置准备能力。 | 本项目需要理解“查券/验券准备/核销/撤销”的状态链，但第一版不自动执行核销。 |
| 美团技术服务合作中心团购券核销入口：https://developer.meituan.com/docs/api/tuangou-coupon-consume | 2026-06-30 | 官方 API 文档入口存在，公开 URL 指向团购券核销能力。 | 核销是高风险写操作，只能作为收银系统或人工确认后的执行动作，不作为复盘助手默认能力。 |
| 美团技术服务合作中心撤销核销入口：https://developer.meituan.com/docs/api/dishconnect-tuangou-coupon-cancel | 2026-06-30 | 官方 API 文档入口存在，公开 URL 指向团购券撤销核销能力。 | 撤销核销影响履约、资金和用户权益，第一版只生成异常核销核查任务。 |
| 餐饮开放平台团购业务接口上线通知：https://developer.waimai.meituan.com/home/notice?noticeId=161 | 2026-06-30 | 官方通知显示餐饮开放平台服务商侧已上线团购业务接口，服务商可为商家在收银系统中完成套餐、代金券核销流程。 | 餐饮团购核销更像“收银系统集成能力”，本项目应读取核销结果和对账证据，不抢收银台按钮。 |
| 北极星开放平台迁移通知：https://open.dianping.com/ | 2026-06-30 | 北极星开放平台提示技术及运营服务迁移至美团技术服务合作中心，已合作企业需迁移文档中心和控制台。 | 服务零售/到店综合能力可能经历平台迁移；文档要记录 API 来源、平台版本和迁移状态。 |
| 美团餐饮直连平台迁移通知：https://developer.dianping.com/ | 2026-06-30 | 餐饮直连平台的开发者后台及文档升级至美团技术服务合作中心。 | 旧文档、旧控制台和新合作中心可能并存；连接器账户模型要支持 legacy 与 migrated 状态。 |
| 美团技术团队开放平台 SDK 文章：https://tech.meituan.com/2023/01/05/openplatform-sdk-auto-generate.html | 2026-06-30 | 美团开放平台对外提供外卖、团购、配送等 20 多个业务场景 OpenAPI；接口涉及签名、认证标识、业务契约和 SDK 封装。 | 连接器不应把 HTTP 调用散落在复盘逻辑里，应封装签名、鉴权、重试、日志脱敏和接口版本。 |
| 美团商家中心操作指引上篇：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=207 | 2026-06-30 | 商家中心包含财务管理、账单对账、订单查询、账单下载、下载专区、商品对账等后台功能。 | API 不完整时，CDP/人工导出应优先覆盖订单、账单和商品对账文件，保存筛选条件和下载证据。 |
| 美团商家中心操作指引下篇：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=209 | 2026-06-30 | 经营分析包含商家体检、营业分析、商品分析、流量分析、服务分析、营销分析和报表下载。 | 美团侧经营数据不只是订单；复盘应把流量、服务、评价、营销和商品分析作为辅助证据。 |
| 点金推广公开教程：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=175 | 2026-06-30 | 点金推广按点击计费，受出价和门店综合质量影响；后台可查看流量分析和客流分析。 | 投流复盘不能只看消耗，还要看门店质量、入店转化、下单转化、好评率和非异率。 |
| 美团企业版 API 对接流程：https://h5.dianping.com/app/bep-docs/sky-doc/api.html | 2026-06-30 | 企业版 API 使用 HTTP/REST、公共参数、AES 加密，默认频率 100 次/分钟、100000 次/天。 | 虽然不是到店团购接口，但说明美团生态 API 对签名、公共参数、环境和限频有明确约束；连接器要把限频配置化。 |
| 美团联盟推广操作手册 PDF：https://s3plus.meituan.net/v1/mss_5017c592a8a946d2a54eb62a76ba299c/nebulafile/%E7%BE%8E%E5%9B%A2%E8%81%94%E7%9B%9F%E6%8E%A8%E5%B9%BF%E6%93%8D%E4%BD%9C%E6%89%8B%E5%86%8C.pdf | 2026-06-30 | 联盟 API 首次调用频次统一为 2000 次/天，可申请提升；可配置回调地址和密钥。 | 美团推广侧也存在 API 权限、调用频次和回调配置；推广数据应单独建模，不和到店订单混为同一授权。 |
| 有赞美团券码核销帮助：https://help.youzan.com/displaylist/detail_6_6-2-62938 | 2026-06-30 | 有赞美业支持美团点评授权、门店一对一绑定、扫码核销、订单补录商品、关联手艺人业绩、导出订单与美团对账；部分功能处于内测并需客户成功报名。 | 真实商家更需要“美团券 -> 收银订单 -> 服务项目 -> 员工业绩 -> 对账”的链路；本项目要读取这类链路证据。 |
| 银豹系统接入美团团购：https://blog.pospal.cn/kb/5007 | 2026-06-30 | 银豹支持到店餐饮和服务零售美团团购授权、同步平台项目、关联收银商品、设置入账金额、PC/Android 收银端验券核销。 | 如果商家已有银豹这类收银系统，第一版优先接收银侧核销结果和商品/入账映射，官方美团 API 用于校验。 |
| BookingMeta 美团-大众点评 API 连接：https://helpcenter.bookingmeta.com/hc/zh-cn/articles/14385452729369-%E4%B8%8E%E7%BE%8E%E5%9B%A2-%E5%A4%A7%E4%BC%97%E7%82%B9%E8%AF%84%E9%80%9A%E8%BF%87API%E8%BF%9E%E6%8E%A5 | 2026-06-30 | 对接需要联系美团申请 API、建群对齐 BD/运营/技术、配置 Sandbox/Online、预留报警邮箱手机号、开启商品白名单；异常订单占比过高可能关闭 API 对接。 | 美团到店 API 接入常常是项目制/商务制；连接器验收要包括沙箱、白名单、报警联系人和异常订单治理。 |
| Shopify Admin API 分页：https://shopify.dev/docs/api/admin-rest/usage/pagination | 2026-06-30 | 官方 REST Admin API 使用 cursor-based pagination，Link header 中的 cursor 不应被业务逻辑随意改写。 | 美团连接器也要把分页游标原样持久化到同步批次，不用页码假设替代官方游标。 |
| Stripe API 分页与限流：https://docs.stripe.com/api/pagination 与 https://docs.stripe.com/rate-limits | 2026-06-30 | Stripe 列表接口使用 `limit`、`starting_after`、`ending_before`；官方对请求频率和读取请求有明确限制。 | 同步任务要内置退避、限流、幂等去重，不能为赶日报高频扫全量。 |
| Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview 与 https://fivetran.com/docs/getting-started/glossary | 2026-06-30 | Fivetran 区分初始同步、增量同步和内部进度 cursor；增量同步只更新新增或变化数据。 | 美团连接器要区分首次全量、日常增量、退款/撤销回补、异常重拉，并把每次同步批次写入证据模型。 |

## 3. 账号与角色要求

### 3.1 官方服务商 / 合作中心路径

适用对象：

- 已与美团签约或正在接入的技术服务商、ERP/收银系统、SaaS 服务商。
- 连锁品牌自研系统，且能提交产品说明、软件著作权或美团要求的主体材料。
- 已由美团 BD、运营、技术确认可开通 API 的商家项目。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 主体类型 | 企业主体、技术服务商、连锁自研品牌或其他美团认可主体。 | `ConnectorAccount` 记录主体名称、统一社会信用代码、联系人、审核状态。 |
| 合作入口 | 美团技术服务合作中心或迁移后的北极星/餐饮直连入口。 | 记录 `platform_console = developer.meituan.com`、旧平台来源和迁移状态。 |
| 应用 / 能力 | 按场景申请团购、券码、核销、订单、门店、账单、评价等接口能力。 | 第一版只申请只读和对账能力；核销类写接口默认禁用。 |
| 商家授权 | 商家总账号或美团指定管理员完成授权，部分能力需门店级绑定。 | 保存授权账号、授权门店、scope、授权时间、撤销状态。 |
| 沙箱与验收 | 可能需要 Sandbox 测试、Online 配置、商品白名单、报警联系人。 | `IntegrationChecklist` 中把沙箱通过、白名单、报警邮箱/手机号列为接入验收项。 |

### 3.2 商家后台导出路径

适用对象：

- 没有服务商资质或 API 审批未完成的单店/多店商家。
- 只需要日报、周报、对账、评价和推广复盘，不需要收银端实时核销的团队。
- 已能在美团商家中心、开店宝、大众点评商家后台查看或下载经营数据的运营人员。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 登录账号 | 商家自行登录，账号需有订单、账单、评价、推广或报表下载权限。 | 不保存账号密码、cookie、短信验证码；只记录操作者和取数授权。 |
| 操作透明 | 用户确认平台、门店、日期、数据类型、导出动作和截图范围。 | CDP 辅助取数前生成确认清单。 |
| 证据留存 | 保存下载文件、页面截图、筛选条件、导出时间和文件 hash。 | 输出 `SourceSnapshot`，置信度低于官方 API 但高于手工口述。 |
| 字段映射 | 导出表字段可能随后台版本变化。 | 每次导入先做字段体检，缺字段则进入人工映射任务。 |

### 3.3 商家已有收银 / ERP / SCRM 路径

适用对象：

- 已在银豹、有赞、美团管家、店发发、客如云、二维火等系统中完成美团团购授权和核销的商家。
- 需要把美团券核销与收银订单、商品库存、员工提成、会员、预约、到店服务记录关联的商家。

必要条件：

| 条件 | 要求 | 本项目处理方式 |
| --- | --- | --- |
| 已完成美团授权 | 收银/SaaS 后台能看到美团项目、券码核销、订单和对账记录。 | 连接器优先读取 SaaS 导出或 API，而不是重复做美团授权。 |
| 门店映射 | 美团门店与商家内部门店必须一对一或明确多对一/一对多。 | `store_mappings` 要有 `mapping_confidence` 和人工确认人。 |
| 商品 / 服务映射 | 美团套餐、代金券、次卡要关联收银商品、服务项目或套餐。 | `OfferMapping` 记录美团项目、内部商品、入账金额、毛利口径。 |
| 核销责任链 | 前台、店长、手艺人/服务人员、客服等角色可能参与核销和补录。 | 复盘任务可以分派给店长、前台、客服、财务，不只给运营。 |

## 4. 推荐授权与接入流程

### 4.1 官方 API 路径

1. 判断商家业态：餐饮、茶饮、烘焙、美业、宠物、零售、休闲娱乐、文旅门票等，确认应走“到店餐饮”还是“服务零售/到店综合”能力。
2. 确认接入主体：服务商、自研品牌、单商家，记录主体材料和美团对接人。
3. 在美团技术服务合作中心申请或迁移开发者账号、应用和接口能力。
4. 申请最小权限：门店、团购项目、团购券查询、核销记录、退款/撤销、账单、评价、推广报表。核销执行类权限只在收银场景申请，不作为本项目默认能力。
5. 配置回调地址、签名密钥、报警邮箱、报警手机号、沙箱环境。
6. 引导商家管理员授权账号和门店；如需商品白名单，先选择小范围门店和项目。
7. 完成门店映射：`meituan_shop_id` / `dianping_shop_id` / `merchant_store_id`。
8. 完成项目映射：美团套餐、代金券、次卡、门票映射到内部 `Offer`。
9. 执行最小同步：门店 -> 项目 -> 券码/订单 -> 核销 -> 退款/撤销 -> 账单 -> 评价。
10. 保存 `SourceSnapshot`、`SyncRun`、接口版本、请求参数、分页游标、错误码和同步限制。

第一版 API 路径验收点：

- 至少一个授权账号能拿到门店列表或可核验门店授权。
- 至少一个门店能完成美团门店与商家内部门店绑定。
- 指定日期内能形成券码、核销、退款/撤销、账单的证据链。
- 无权限、scope 缺失、沙箱未过、商品白名单遗漏、接口限频、异常订单关闭风险都能生成任务。

### 4.2 商家后台导出路径

1. 用户登录美团商家后台、开店宝、大众点评商家端或对应行业后台。
2. 选择数据类型：订单、团购券、核销、账单、评价、推广、流量分析、商品分析。
3. 用户确认门店、日期范围、筛选状态和导出动作。
4. 连接器辅助点击后台已有导出按钮，监听下载完成。
5. 保存原始文件、页面截图、URL、筛选条件、导出时间、文件 hash。
6. 执行字段体检：识别日期、门店、订单号、券码、项目名、金额、状态、退款、评价、推广指标。
7. 映射到统一对象，字段缺失或口径不明时生成“补字段/确认口径”任务。

后台导出路径验收点：

- 每个导出文件能追溯到页面、账号、门店、筛选和导出时间。
- 复盘报告标注来源类型为 `browser_cdp_download` 或 `manual_export`。
- 导出文件字段版本变化不会直接进入复盘结论，而是先进入字段体检。
- 页面仅可见汇总数据时，置信度降级为 `medium` 或 `low`。

### 4.3 收银 / SaaS 路径

1. 询问商家是否已经在收银或 ERP 中开通美团团购核销。
2. 获取 SaaS 可用的数据出口：官方 API、开放平台、导出 Excel/CSV、飞书表同步、数据库视图。
3. 读取美团授权门店、团购项目、商品映射、入账金额配置、核销明细、撤销/反结账记录、订单明细、员工业绩、会员/预约信息。
4. 与美团后台或 API 抽样对账：核销券数、核销金额、退款/撤销、门店归属是否一致。
5. 将 SaaS 侧事实标记为 `merchant_saas_fact`，官方美团事实标记为 `platform_fact`，不混用来源。

SaaS 路径验收点：

- 核销记录能关联到收银单据或服务项目。
- 入账金额、商家实收、平台补贴、券面额、优惠差额有明确口径。
- 手艺人/员工/客服/店长承接信息可作为门店承接复盘证据。
- SaaS 与美团平台对不上时生成对账任务，而不是强行合并。

## 5. 可读数据范围

### 5.1 P0 必读对象

| 内部对象 | 美团来源 | 关键字段 | 用途 | 第一版策略 |
| --- | --- | --- | --- | --- |
| `Merchant` | 授权账号、服务商后台、商家后台 | 授权主体、账号、scope、授权时间、失效状态 | 数据隔离、授权审计 | P0 |
| `Store` | 美团/点评门店、收银门店映射 | 美团门店 ID、点评门店 ID、门店名、地址、城市、营业状态、内部门店 ID | 门店复盘、核销归属 | P0 |
| `Offer` | 团购套餐、代金券、次卡、门票、收银商品映射 | 项目 ID、项目名、类型、售价、券面额、适用门店、有效期、可用规则、内部商品 ID | 套餐表现、毛利、核销率 | P0 |
| `Coupon` | 团购券查询、收银验券记录 | 券码脱敏 ID、券状态、关联项目、购买/有效期/核销状态 | 券状态链路 | P0 |
| `Verification` | 核销记录、收银订单、账单 | 核销时间、核销门店、核销金额、核销张数、操作员、撤销状态 | 核销 GMV、门店承接 | P0 |
| `Refund` | 退款、撤销核销、反结账 | 退款/撤销时间、金额、原因、关联券码、处理状态 | 退款率、异常核销 | P0 |
| `SettlementLedger` | 账单对账、商品对账、SaaS 入账 | 账单日期、结算金额、手续费、平台补贴、商家实收、待结算/已结算 | 净收入、财务对账 | P0 |
| `Review` | 评价分析、评价列表 | 评分、内容脱敏、门店、项目、时间、回复状态、标签 | 口碑与服务异常 | P1 |
| `PromotionPerformance` | 点金推广、门店推广、营销分析、联盟 API | 消耗、曝光、点击、入店转化、下单转化、活动效果 | 投流/推广复盘 | P1 |
| `TrafficSignal` | 流量分析、客流分析、搜索/来源报表 | 入店、下单、来源、关键词或来源分类 | 归因辅助 | P2 |

### 5.2 明确拿不到或暂缓的数据

| 数据 / 能力 | 当前判断 | 处理方式 |
| --- | --- | --- |
| 完整用户身份、手机号、支付账号 | 涉及个人信息和平台隐私，公开资料未确认可开放。 | 第一版不读取明文；如后台导出含手机号，进入复盘前脱敏。 |
| 美团搜索关键词的完整明细 | 商家后台可能只给汇总或部分来源，官方开放边界未公开确认。 | 作为 `TrafficSignal` 辅助证据，不单独给确定归因。 |
| 点金推广自动调预算/出价 | 属于高风险经营执行。 | 禁用，只生成投手检查任务。 |
| 自动回复评价 | 涉及消费者沟通和平台规则。 | 禁用，最多生成回复草稿。 |
| 自动验券 / 撤销验券 / 退款 | 改变履约和资金状态。 | 第一版禁用，除非未来嵌入收银台并由人工触发。 |
| 平台排名算法和门店质量内部权重 | 公开资料仅说明部分影响因素。 | 只记录可见指标，不编造权重。 |

## 6. 可写能力与默认禁用项

| 能力 | 官方或相邻系统是否存在 | 第一版策略 | 原因 |
| --- | --- | --- | --- |
| 团购券核销 | 官方 API 和收银系统实践均存在 | 禁用自动执行 | 直接影响履约、资金、消费者权益；应由收银台或人工确认触发。 |
| 撤销核销 / 反结账 | 官方 API 和收银系统实践均存在 | 禁用自动执行 | 有时间、券类型、平台规则限制，错误撤销风险高。 |
| 退款处理 | 后台和部分系统可能支持 | 禁用自动执行 | 涉及资金和客诉责任。 |
| 商品/团购项目映射 | 收银系统实践存在 | 只生成映射确认任务 | 映射错误会导致毛利、库存、员工业绩和套餐表现错误。 |
| 修改团购项目、价格、库存、可用门店 | 平台后台存在，开放边界需另行确认 | 暂缓 | 属于经营执行，不是复盘助手核心。 |
| 点金推广预算/出价/定向修改 | 商家后台存在 | 禁用自动执行 | 预算 owner 和投手需审批。 |
| 评价回复 | 商家后台存在 | 只生成草稿 | 消费者沟通需人工把关。 |

## 7. 敏感权限与审核门槛

| 权限等级 | 典型权限 | 风险 | 处理方式 |
| --- | --- | --- | --- |
| 低 | 门店查询、项目查询、授权状态查询 | 泄露经营配置 | 可申请，但需商家隔离和日志脱敏。 |
| 中 | 团购券查询、订单查询、核销记录、评价列表 | 涉及交易和消费者反馈 | 可申请，复盘展示需脱敏。 |
| 高 | 账单、结算、退款、推广消耗 | 涉及财务与投放成本 | 限制角色访问，财务口径保留证据。 |
| 极高 | 核销、撤销核销、退款处理、改预算、改商品 | 改变经营状态 | 第一版不申请或申请后在本项目中禁用。 |
| 禁止 | 保存账号密码、cookie、绕过验证码、批量爬取 | 平台合规和账号安全风险 | 禁止。 |

审核材料建议：

- 产品说明：定位为经营复盘层、决策证据层、行动分派层，不替代美团后台。
- 数据使用说明：读取哪些对象、用于哪些复盘模板、保存多久、谁可见。
- 权限最小化说明：第一版只读和对账，不自动核销、退款、改预算。
- 商家授权与撤销说明：商家可查看、撤销、重授权。
- 数据安全说明：token 加密、日志脱敏、原始文件 hash、按商家隔离。
- 沙箱/报警说明：回调地址、报警邮箱、报警手机号、异常订单处理 SOP。

## 8. 字段与接口范围

### 8.1 授权与账号

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `grant_id` | 内部生成 | 一次授权记录。 |
| `connector` | 固定值 | `meituan`、`dianping`、`meituan_open_platform`、`meituan_partner_center`。 |
| `source_account_id` | OAuth / 合作中心 | 授权账号或开放平台账号。 |
| `merchant_id` | 内部商家 | 本项目商家 ID。 |
| `scopes` | 授权查询 | 授权范围列表。 |
| `authorized_store_ids` | 授权门店 | 可访问门店列表。 |
| `token_expires_at` | Token 接口 | access token 到期时间。 |
| `refresh_token_expires_at` | Token 接口 | refresh token 到期时间。 |
| `grant_status` | 授权查询 | active、expired、revoked、scope_missing、sandbox_only。 |

### 8.2 门店

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `store_id` | 内部生成 | 统一门店 ID。 |
| `platform` | 固定值 | `meituan` 或 `dianping`。 |
| `source_store_id` | 美团/点评门店 | 平台门店 ID。 |
| `merchant_store_code` | ERP/收银/SaaS | 商家内部门店编码。 |
| `name` | 门店信息 / 导出 | 门店名。 |
| `address` | 门店信息 / 导出 | 地址，进入复盘前可标准化到城市、商圈。 |
| `business_category` | 授权/人工确认 | 餐饮、茶饮、美业、宠物、服务零售等。 |
| `mapping_confidence` | 系统 + 人工 | confirmed、probable、conflict、unmapped。 |

### 8.3 团购项目 / Offer

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `offer_id` | 内部生成 | 统一项目 ID。 |
| `source_offer_id` | 美团项目 / 商品 ID | 平台团购项目或商品 ID。 |
| `offer_type` | 平台项目类型 | package、voucher、times_card、ticket、other。 |
| `title` | 平台项目名 | 团购套餐、代金券、次卡名称。 |
| `sale_price_cent` | 平台/收银 | 券售价，统一以分存储。 |
| `face_value_cent` | 代金券面额 | 用于计算优惠差额。 |
| `applicable_store_ids` | 平台/人工确认 | 可用门店。 |
| `merchant_item_id` | 收银/SaaS | 关联商品、服务或套餐。 |
| `settlement_method` | 收银设置 | 商家实收金额入账、固定入账金额、其他。 |
| `gross_margin_rule_id` | 语义层 | 毛利计算规则。 |

### 8.4 核销 / Verification

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `verification_id` | 内部生成 | 核销事件 ID。 |
| `source_coupon_id_hash` | 券码脱敏 | 不保存明文券码到报告。 |
| `source_order_id` | 平台/收银 | 美团订单或券关联订单。 |
| `offer_id` | 项目映射 | 关联团购项目。 |
| `verified_at` | 核销记录 | 核销时间。 |
| `verified_store_id` | 门店映射 | 核销门店。 |
| `operator_id` | 收银/SaaS | 前台或系统操作员，可为空。 |
| `verified_amount_cent` | 核销记录/入账设置 | 核销金额或入账金额，需标注口径。 |
| `coupon_count` | 核销记录 | 核销张数。 |
| `cancel_status` | 撤销/反结账 | none、cancelled、reversed、unknown。 |
| `evidence_id` | SourceSnapshot | 来源证据。 |

### 8.5 账单 / SettlementLedger

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `ledger_id` | 内部生成 | 对账行 ID。 |
| `source_bill_id` | 账单下载 / API | 平台账单或 SaaS 对账单 ID。 |
| `bill_date` | 账单 | 账单日期。 |
| `store_id` | 门店映射 | 结算归属门店。 |
| `offer_id` | 项目映射 | 关联项目。 |
| `gross_amount_cent` | 账单 | 券售卖金额或核销金额。 |
| `merchant_receivable_cent` | 账单 | 商家应收。 |
| `platform_fee_cent` | 账单 | 平台服务费或佣金。 |
| `subsidy_cent` | 账单 | 平台/商家补贴。 |
| `settlement_status` | 账单 | 待结算、已结算、异常。 |
| `reconciliation_status` | 对账结果 | matched、amount_diff、missing_platform、missing_saas。 |

## 9. 频率、分页与同步限制

公开资料能确认美团生态内存在接口权限、签名、token 生命周期、限频、沙箱/正式环境差异和异常报警要求；但团购券具体接口的分页、QPS、时间窗口和字段需登录合作中心并取得能力后补充实测。第一版按保守同步策略设计：

| 同步对象 | 增量键 | 回补窗口 | 分页策略 | 失败处理 |
| --- | --- | --- | --- | --- |
| 授权状态 | `grant_updated_at` | 每次同步前检查 | 不适用 | 失败则停止业务同步并生成重授权任务。 |
| 门店 | `updated_at` 或全量 | 每日全量轻扫 | 若官方返回分页，保存 cursor/page | 门店缺失不进入门店排名。 |
| 团购项目 | `updated_at` 或全量 | 每日全量轻扫 + 变更回补 | 保存游标和页大小 | 项目缺失进入人工映射池。 |
| 团购券/订单 | 支付/创建/更新时间 | 近 3-7 天回补 | 优先 cursor；无 cursor 则页码 + 时间窗 | 半截数据标记 `partial_success`。 |
| 核销记录 | 核销时间 / 更新时间 | 近 7 天回补，月末加长 | 按门店 + 日期窗口分页 | 对账前必须检查完整性。 |
| 退款/撤销 | 完成时间 / 更新时间 | 近 14-30 天回补 | 单独同步，不只依赖订单状态 | 退款会修正历史净收入。 |
| 账单 | 账单日期 | T+1、T+3、月末重拉 | 按账期分页或文件导出 | 缺账单时净收入降级为强假设。 |
| 评价 | 评价时间 / 更新时间 | 近 7-30 天 | 按门店 + 日期 | 不保存用户敏感身份。 |
| 推广报表 | 报表日期 | 近 7 天 + 月末重拉 | 按账户/门店/计划维度 | 只支撑投流证据，不直接改预算。 |

同步状态建议字段：

| 字段 | 说明 |
| --- | --- |
| `sync_run_id` | 本次同步批次。 |
| `connector` | `meituan_official_api`、`meituan_browser_export`、`merchant_saas_meituan`。 |
| `merchant_id` | 内部商家 ID。 |
| `source_account_id` | 美团授权账号或 SaaS 账号。 |
| `scope` | stores、offers、coupons、verifications、refunds、ledger、reviews、promotion。 |
| `time_window_start` / `time_window_end` | 查询时间窗。 |
| `cursor` / `page_token` / `page_number` | 官方或导出分页状态。 |
| `source_environment` | sandbox、online、legacy、migrated。 |
| `status` | running、success、partial_success、failed、blocked_by_auth。 |
| `raw_snapshot_path` | 原始响应或导出文件归档路径。 |
| `quality_flags` | scope_missing、rate_limited、field_missing、mapping_missing、bill_delay、amount_diff。 |

## 10. 数据质量与异常规则

| 异常 | 识别方式 | 复盘处理 |
| --- | --- | --- |
| 授权失效 | token 刷新失败、授权查询无权限、scope 缺失 | 当天美团数据不可用，生成重授权任务。 |
| 门店未映射 | 美团门店 ID 无内部 `store_id` | 订单/核销进入待映射池，不参与门店排名。 |
| 项目未映射 | 美团项目无内部商品/服务/毛利规则 | 可统计核销 GMV，但不输出毛利结论。 |
| 核销与账单不一致 | 核销金额、张数、账单商家应收不匹配 | 生成财务对账任务，净收入置信度降级。 |
| SaaS 与美团平台不一致 | 收银核销记录与美团后台/账单数量不同 | 生成“收银-平台对账”任务。 |
| 退款/撤销滞后 | 历史订单在后续窗口出现退款或撤销 | 自动重算历史净收入和退款率，报告标注重算。 |
| 推广花费无核销提升 | 点金/门店推广消耗上升但核销或入店转化未提升 | 生成投手检查任务，不自动关停。 |
| 好评率/差评异常 | 评价数量或评分突变 | 生成客服/店长复核任务，需人工看内容。 |
| API 异常订单风险 | 对接订单失败率升高、报警邮件/短信触发 | 暂停相关项目自动同步结论，先处理异常订单。 |

## 11. 合规风险

| 风险 | 场景 | 控制措施 |
| --- | --- | --- |
| 越权读取 | 服务商 token 读取非授权门店或其他商家数据 | 每次请求绑定授权账号和门店，保存授权快照。 |
| 账号安全 | CDP 或导出路径保存账号密码、cookie、验证码 | 禁止保存登录凭证；只使用用户本地登录态。 |
| 自动执行风险 | 自动核销、撤销、退款、改预算 | 默认禁用写能力，复盘只生成任务。 |
| 口径混淆 | 把购买金额、核销金额、商家实收、账单结算、退款后净额混为 GMV | 语义层拆分 `paid_gmv`、`verified_gmv`、`merchant_receivable`、`net_revenue_estimate`。 |
| 迁移版本风险 | 北极星、餐饮直连、技术服务合作中心文档与控制台迁移中 | 每个授权记录保存平台版本和环境。 |
| 个人信息泄露 | 导出文件含用户手机号、昵称、评价内容 | 进入复盘前脱敏；报告只展示必要摘要。 |
| 平台规则误读 | 点金推广、门店质量、搜索排序被错误解释为确定归因 | 只写可见指标和假设，标注置信度。 |
| 异常订单处罚 | API 对接失败或白名单配置错误导致商品下架/接口关闭 | 官方路径必须有沙箱、白名单和报警 SOP。 |

## 12. 第一版接入策略

### 12.1 P0：核销与对账读数闭环

第一版先做：

1. 商家授权和门店映射记录。
2. 团购项目/代金券/次卡同步或导入。
3. 核销记录同步或导入。
4. 退款、撤销、反结账记录同步或导入。
5. 账单/商品对账文件同步或导入。
6. 原始响应、导出文件、页面截图和筛选条件留存。
7. 输出给语义层：`Store`、`Offer`、`Coupon`、`Verification`、`Refund`、`SettlementLedger`。

日报可回答：

- 今天美团核销 GMV、核销券数、退款/撤销金额分别是多少。
- 哪些门店核销下降，证据来自哪些核销记录和账单。
- 哪些项目无法映射到内部商品或毛利规则，不能给毛利结论。
- 美团平台账单和收银系统核销是否对得上。

### 12.2 P1：评价、服务和推广辅助闭环

第二步补：

- 评价列表、评分、回复状态、差评标签。
- 流量分析、入店转化、下单转化、来源结构。
- 点金推广或门店推广的消耗、曝光、点击、推广位、预算。
- 商家体检、服务分析、商品分析中的可导出异常项。

复盘使用原则：

- 推广数据只作为投流证据，不直接声称“某笔核销由推广带来”。
- 评价和服务分析可支撑门店承接假设，但需要店长人工确认。
- 当推广消耗上升但核销下降时，先生成“检查出价、预算、门店质量、转化率、差评”的任务，不自动停投。

### 12.3 P2：官方核销写能力的未来边界

只有在以下条件同时满足时，才考虑接入核销执行：

- 商家明确需要在自有收银台完成美团团购核销。
- 美团官方批准核销能力，沙箱和 Online 验收通过。
- 收银员在收银端主动扫码并确认。
- 本项目只记录核销结果和证据，不由 AI 自动发起核销。
- 撤销核销、退款仍需人工确认和权限校验。

## 13. 第一版不做什么

- 不自动核销美团团购券、代金券、次卡。
- 不自动撤销核销、反结账或退款。
- 不自动修改美团项目、价格、库存、可用门店。
- 不自动调整点金推广预算、出价、定向。
- 不自动回复评价或私信用户。
- 不保存用户手机号、明文券码、账号密码、cookie。
- 不把美团支付订单、核销 GMV、账单商家实收、收银入账金额直接相加。
- 不使用 CDP 绕过美团开放平台、验证码或权限控制。

## 14. 人工确认点

| 节点 | 谁确认 | 确认内容 | 未确认时处理 |
| --- | --- | --- | --- |
| 授权主体 | 老板/运营负责人 | 授权账号、门店、scope、服务商主体 | 不同步官方 API 数据。 |
| 门店映射 | 运营负责人/店长 | 美团门店与内部门店是否一致 | 核销进入待映射池。 |
| 项目映射 | 运营/店长/财务 | 团购项目对应的商品、服务、套餐、入账金额 | 不输出毛利和商品表现结论。 |
| 账单口径 | 财务/运营 | 商家实收、平台补贴、手续费、退款扣减 | 净收入结论降级。 |
| 评价归因 | 客服/店长 | 差评是否来自服务、产品、等位、核销、误购 | 只标异常，不直接扣门店责任。 |
| 推广口径 | 投手/代运营 | 点金推广预算、出价、转化口径和日期 | 只展示消耗，不给 ROI 结论。 |
| 核销异常 | 店长/前台 | 异常券、撤销、反结账、跨店核销原因 | 生成处理任务，不自动撤销。 |

## 15. 验收标准

一个真实商家完成第一版接入后，至少要能验证：

1. 授权记录能说明是哪一个主体、哪一个美团账号、哪些门店、哪些 scope。
2. 每个美团门店都有内部门店映射，或明确处于待确认状态。
3. 每个重点团购项目都有内部商品/服务/套餐映射，或被标记为不可计算毛利。
4. 指定日期内核销、退款/撤销、账单的数量和金额能追溯到 `SourceSnapshot`。
5. 美团平台与收银/SaaS 的核销记录能抽样对账，并给出 matched 或 diff 状态。
6. API 限频、授权失效、字段缺失、导出筛选、分页中断、商品白名单遗漏都能生成数据质量提示。
7. 复盘输出只给结论、证据、置信度、人工确认点和任务，不替商家执行平台操作。

## 16. 后续实现建议

如进入代码实现，先做轻量接口骨架和导入校验，不先做 UI：

```text
src/connectors/meituan/
├── auth.ts                 # 授权、scope、token 生命周期和重授权任务
├── client.ts               # 签名、限流、重试、日志脱敏
├── sync-stores.ts          # 门店同步或导入
├── sync-offers.ts          # 团购项目/代金券/次卡同步或导入
├── sync-verifications.ts   # 核销记录同步或导入
├── sync-refunds.ts         # 退款/撤销同步或导入
├── sync-ledger.ts          # 账单/商品对账同步或导入
├── parse-export.ts         # 后台导出文件字段体检
└── map-to-semantic.ts      # 映射到统一经营对象
```

最小数据表：

| 表 | 作用 |
| --- | --- |
| `connector_grants` | 授权账号、scope、门店、token 状态。 |
| `connector_sync_runs` | 同步批次、时间窗、游标、环境、状态、错误。 |
| `source_snapshots` | API 响应、后台导出、截图、hash、筛选条件。 |
| `store_mappings` | 美团/点评门店与商家内部门店映射。 |
| `offer_mappings` | 美团项目与内部商品/服务/套餐、入账金额、毛利规则映射。 |
| `semantic_verifications` | 统一核销对象。 |
| `semantic_refunds` | 统一退款/撤销对象。 |
| `settlement_ledgers` | 账单、商家实收、平台费用、对账状态。 |
| `data_quality_issues` | 授权、字段、分页、金额、映射和对账异常。 |

下一份连接器文档 `docs/connectors/xiaohongshu.md` 应沿用同一结构，但重点区分千帆、聚光、蒲公英三条路径：交易/店铺经营、广告投放、达人合作，避免把小红书种草辅助影响误写成确定成交归因。

## 17. 2026-07-03 实施补强：首个商家接入票据

本节把前面的调研落成第一版实施票据。票据的目标不是证明“美团接口可以调用”，而是证明某个真实商家的美团到店/团购/核销数据已经具备进入经营复盘层的条件：授权边界清楚、门店和项目映射可追踪、核销与账单可以对账、同步失败可以解释，且所有高风险动作仍停留在人工确认任务里。

### 17.1 本轮核验资料

| 来源 | 核验日期 | 关键事实 | 对本项目的实施启发 |
| --- | --- | --- | --- |
| 美团技术服务合作中心：https://developer.meituan.com/ | 2026-07-03 | 官方技术服务入口仍是美团合作能力、文档中心和控制台的主要承载入口；部分文档页面公开标题可见，详细字段需要登录或入驻后查看。 | `MeituanOnboardingTicket` 必须记录合作中心账号、能力申请状态和文档可见性，不能把未登录可见的接口 URL 当成已获准调用。 |
| 美团开放平台 OAuth 接入说明：https://open.meituan.com/docs/introduce | 2026-07-03 | 公开页面为前端应用，需 JavaScript 才能完整浏览；历史公开摘要显示基于 OAuth 2.0 和用户授权访问资源。 | 实施时必须由商家管理员完成授权，并把 `scope`、token 到期、刷新失败和重授权状态写入同步健康对象。 |
| 美团开放平台刷新 Token：https://open.meituan.com/docs/detail?id=4 | 2026-07-03 | 公开页面需 JavaScript 才能完整浏览；上一轮核验摘要显示刷新会返回新的 token，refresh token 存在有效期和一次性使用风险。 | token 刷新必须串行化，`refresh_lock_owner`、`last_refresh_attempt_at`、`last_refresh_error` 要进入实施票据，避免并发刷新导致授权失效。 |
| 美团技术服务合作中心团购券日期查询：https://developer.meituan.com/docs/api/tuangou-coupon-queryListByDate | 2026-07-03 | 官方 URL 指向团购券按日期查询能力，完整字段、分页和权限需登录合作中心后确认。 | 该能力作为 P0 候选接口；在未拿到权限前，只能把它标为 `candidate_api`，不能承诺字段清单。 |
| 美团技术服务合作中心验券准备：https://developer.meituan.com/docs/api/tuangou-coupon-prepare | 2026-07-03 | 官方 URL 指向团购券验券准备能力。 | 复盘助手需要理解“查券/准备/核销”的状态链，但第一版不调用准备接口发起核销，只读取结果和异常。 |
| 美团技术服务合作中心团购券核销：https://developer.meituan.com/docs/api/tuangou-coupon-consume | 2026-07-03 | 官方 URL 指向核销能力。 | 核销是履约写操作，第一版在本项目中强制 `write_capability_enabled = false`，只生成收银/店长确认任务。 |
| 北极星开放平台迁移通知：https://open.dianping.com/ | 2026-07-03 | 北极星开放平台说明技术及运营服务迁移至美团技术服务合作中心，2025-07-02 后已合作企业可登录新合作中心管理文档与控制台，原平台将逐步下线。 | 授权账号要记录 `platform_generation = legacy_dianping / migrated_partner_center / new_partner_center`，避免旧文档和新控制台混用。 |
| 美团商家中心操作指引上篇：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=207 | 2026-07-03 | 商家中心财务管理含账单对账、订单查询、账单下载、商品对账和下载专区。 | API 未开通时，后台导出路径 P0 覆盖账单、订单、商品对账；每次导出必须保存筛选条件、截图、文件 hash。 |
| 美团商家中心操作指引下篇：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=209 | 2026-07-03 | 经营分析覆盖商家体检、营业分析、商品分析、流量分析、服务分析、营销分析和报表下载。 | 美团经营复盘不能只读核销；P1 要把流量、服务、评价、营销报表作为辅助证据，但不得写成确定归因。 |
| 有赞美团券码核销帮助：https://help.youzan.com/displaylist/detail_6_6-2-62938 | 2026-07-03 | 有赞美业支持美团点评授权、门店一对一绑定、扫码核销、补录商品、关联手艺人业绩、导出订单与美团对账；功能需客户成功报名且部分入口仅总部/区域可见。 | 真实经营证据链是“美团券 -> 收银核销 -> 商品/服务 -> 员工业绩 -> 对账”，本项目应优先读取这条链路，不抢收银端核销按钮。 |
| 银豹系统接入美团团购：https://blog.pospal.cn/kb/5007 | 2026-07-03 | 银豹支持美团团购授权、更新同步美团项目、关联银豹商品、PC/Android 收银端核销；入账金额和优惠金额有明确计算口径。 | `OfferMapping` 不能只存项目名，还要存活动价、券面额、入账金额、优惠金额和内部商品；否则毛利和净收入会算错。 |
| BookingMeta 美团-大众点评 API 连接：https://helpcenter.bookingmeta.com/hc/zh-cn/articles/14385452729369-%E4%B8%8E%E7%BE%8E%E5%9B%A2-%E5%A4%A7%E4%BC%97%E7%82%B9%E8%AF%84%E9%80%9A%E8%BF%87API%E8%BF%9E%E6%8E%A5 | 2026-07-03 | 对接需联系美团申请 API、建群拉齐 BD/运营/技术、配置 Sandbox 和 Online、设置报警邮箱/手机号、商品白名单；异常订单比例过高可能导致 API 关闭或商品下架。 | 美团 API 接入应被当成项目制实施，票据要有美团对接人、沙箱验收、报警联系人、商品白名单和异常订单治理字段。 |
| Shopify REST Admin API 分页：https://shopify.dev/docs/api/admin-rest/usage/pagination | 2026-07-03 | Shopify REST 使用 cursor-based pagination，下一页链接里的 `page_info` 不能被随意改写，分页链接也不建议长期保存。 | 若美团接口返回游标或页码，`SyncRun` 只保存“本批次使用过的游标和下一步状态”，复盘引用同步批次，不把游标当业务主键。 |
| Stripe API 分页与限流：https://docs.stripe.com/api/pagination 与 https://docs.stripe.com/rate-limits | 2026-07-03 | Stripe 列表接口用 `limit`、`starting_after`、`ending_before`；限流返回 429，应退避重试，且大规模分析操作需要控制请求量。 | 美团同步任务必须有 `rate_limit_policy`、指数退避、最大重试次数和“跳过全量扫表”的保护，避免为做日报压垮接口。 |
| Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview | 2026-07-03 | 成熟连接器区分 initial sync、incremental sync、re-sync、rollback sync，并用 cursor 记录同步历史；达到 API 限额时会重排同步。 | v0.1 要区分首次全量、日常增量、退款/撤销回补、人工重拉四类同步，并把 `sync_type` 写入每条复盘证据。 |

### 17.2 `MeituanOnboardingTicket` 字段

| 字段 | 类型 | 必填 | 来源/填写人 | 验收规则 |
| --- | --- | --- | --- | --- |
| `ticket_id` | string | 是 | 系统生成 | 全局唯一，后续授权、同步、复盘和任务都引用它。 |
| `merchant_name` | string | 是 | 老板/运营负责人 | 与美团商家主体、点评门店主体或内部商户主体建立映射；差异必须记录。 |
| `business_category` | enum | 是 | 实施人员 + 商家确认 | 餐饮、茶饮、烘焙、美业、宠物、休闲娱乐、文旅门票、到店零售等；决定接口候选和后台导出路径。 |
| `integration_path` | enum: `partner_center_api` / `merchant_backend_export` / `merchant_saas` / `mixed` | 是 | 实施人员 | `partner_center_api` 未获批时不得启动生产 API 同步；`mixed` 必须说明每类数据的权威来源。 |
| `platform_generation` | enum: `new_partner_center` / `migrated_dianping` / `legacy_dianping` / `unknown` | 是 | 实施人员 | `unknown` 时只能进入导出/人工表试点，不能写“官方 API 已接入”。 |
| `meituan_contacts` | object | API 路径必填 | 商家/服务商 | 至少记录美团 BD、运营、技术或合作中心联系人中的实际可联系人；没有联系人时标记项目制阻塞。 |
| `developer_account_id` | string | API 路径必填 | 服务商/自研商家 | 合作中心或开放平台账号；只保存账号 ID，不保存密码。 |
| `app_or_solution_id` | string | API 路径必填 | 技术负责人 | 对应应用、解决方案或接口能力申请；未审批通过时 `api_status = submitted / blocked / rejected`。 |
| `oauth_grant_status` | enum: `not_started` / `sandbox_granted` / `online_granted` / `expired` / `revoked` / `scope_missing` | 是 | 授权回调/人工确认 | 非 `online_granted` 时，日报只能引用后台导出或 SaaS 事实，不能引用官方 API 事实。 |
| `authorized_store_ids` | array | 是 | 授权查询/后台导出 | 每个美团/点评门店都要进入 `StoreMappingCandidate`；未授权门店不得在复盘中被默认为 0。 |
| `requested_scopes` | array | 是 | 实施人员 | stores、offers、coupons、verifications、refunds、ledger、reviews、promotion 等。 |
| `approved_scopes` | array | API 路径必填 | 授权查询/合作中心 | 缺少 P0 scope 时生成 `scope_gap` 任务。 |
| `sandbox_status` | enum: `not_needed` / `not_started` / `testing` / `passed` / `failed` | API 路径必填 | 技术负责人 | 未 `passed` 时不得写入 `source_environment = online`。 |
| `online_switch_status` | enum: `off` / `partial_whitelist` / `on` / `unknown` | API 路径必填 | 技术负责人 | 商品白名单未覆盖重点项目时，订单/核销只能做抽样验证。 |
| `alert_contacts` | array | API 路径必填 | 商家/服务商 | 至少记录报警邮箱、手机号、内部 owner；缺失时不允许跑无人值守同步。 |
| `backend_export_operator` | string | 导出路径必填 | 商家运营 | 记录实际登录后台并导出的人；不保存账号密码、cookie 或短信验证码。 |
| `merchant_saas_system` | string | SaaS 路径必填 | 商家/实施人员 | 银豹、有赞、客如云、二维火、店发发等；记录版本、导出口和美团授权状态。 |
| `pii_policy_confirmed` | boolean | 是 | 老板/运营负责人 | 未确认脱敏策略时，含手机号、昵称、评价内容的文件不得进入报告。 |
| `first_review_target_date` | date | 是 | 运营负责人 | 用于倒排首次同步、对账、字段体检和人工确认。 |

### 17.3 P0 同步作业拆分

第一版只追求“能支撑每日复盘和周会对账”的闭环，不追求覆盖美团后台全部能力。

| 作业 | 前置条件 | 输入 | 输出对象 | 阻塞条件 | 失败时复盘处理 |
| --- | --- | --- | --- | --- | --- |
| `grant_probe` | 有 API 授权或后台导出确认 | `ticket_id`、账号、scope、门店范围 | `ConnectorGrant`、`GrantSnapshot` | token 过期、scope 缺失、商家撤销授权、合作中心未审批 | 停止官方 API 同步，生成重授权或补 scope 任务。 |
| `store_mapping_probe` | 授权门店或后台门店列表可见 | 美团门店 ID、点评门店 ID、门店名、地址、内部门店表 | `StoreMappingCandidate` | 门店同名不同址、一个美团门店对应多个内部门店、旧点评门店迁移不明 | 门店维度结论降级，只保留全商户汇总。 |
| `offer_mapping_probe` | 项目/团购券列表可见，或 SaaS 已同步项目 | 团购套餐、代金券、次卡、门票、内部商品/服务 | `OfferMapping` | 项目未绑定内部商品、券面额/活动价/入账金额缺失、商品白名单未开 | 不输出毛利和商品表现结论，只输出核销事实。 |
| `coupon_status_sync` | P0 券码或订单查询能力可用 | 日期窗口、门店、项目、券状态 | `CouponStatusSnapshot` | 接口无权限、分页中断、后台只给汇总 | 只引用成功页；缺页进入 `partial_success`。 |
| `verification_sync` | 核销记录来自 API、后台导出或 SaaS | 核销时间窗、门店、项目、券数、金额、操作员 | `Verification` | 核销时间和账单日期口径不一致、撤销状态缺失 | 核销 GMV 可输出，净收入和门店责任降级。 |
| `refund_cancel_sync` | 退款/撤销/反结账记录可见 | 退款完成时间、撤销时间、关联券码或订单 | `Refund`、`Verification.cancel_status` | 历史退款回补窗口不足、撤销原因缺失 | 历史日报标注回补重算；未完成回补时不输出退款率定论。 |
| `settlement_ledger_sync` | 账单下载、商品对账或 SaaS 对账可用 | 账单日期、商家实收、平台费用、补贴、项目 | `SettlementLedger` | T+1/T+3 账单未生成、账单与核销不匹配 | 净收入标为强假设，生成财务对账任务。 |
| `review_service_sync` | 评价/服务分析可导出 | 评分、评价摘要、回复状态、服务标签 | `ReviewSignal` | 评价内容含个人信息、标签口径不明 | 只做服务异常线索，需店长/客服人工确认。 |
| `promotion_signal_sync` | 点金/门店推广/营销分析可导出 | 消耗、曝光、点击、入店、下单、活动效果 | `PromotionPerformance` | 日期口径与核销不一致、计划 ID 不可见 | 只输出投流事实和趋势，不写确定成交归因。 |

### 17.4 复盘前 `MeituanSyncHealth` 输出

每日经营复盘读取美团证据前，连接器必须先产出同步健康对象。它的用途是防止“后台导出缺页、门店没映射、账单未生成、退款滞后”被 AI 写成确定经营结论。

| 字段 | 通过值 | 失败值 | 失败时复盘动作 |
| --- | --- | --- | --- |
| `grant_status` | `active`、`backend_export_confirmed` 或 `merchant_saas_confirmed` | `expired`、`revoked`、`scope_missing`、`unknown` | 停止对应来源结论；生成授权修复任务。 |
| `source_mix_declared` | true | false | 不允许把 API、后台导出和 SaaS 数据合并成单一事实。 |
| `store_mapping_coverage` | `>= 0.95`，且重点门店 100% 映射 | `< 0.95` 或重点门店未映射 | 门店排行、店长责任和门店承接结论降级。 |
| `offer_mapping_coverage` | 重点团购项目 100% 映射，长尾项目可待确认 | 重点项目未映射 | 不输出项目毛利、套餐优化、商品表现结论。 |
| `coupon_sync_completeness` | 所有分页/导出文件成功，或缺口可解释 | 分页中断、文件缺失、时间窗不连续 | 只引用成功窗口；缺口进入数据质量任务。 |
| `verification_ledger_match_rate` | 抽样或全量对账 `>= 0.98` | `< 0.98` 或无法对账 | 核销 GMV 可保留，净收入和财务结论降级。 |
| `refund_backfill_ready` | 近 14-30 天退款/撤销回补完成 | 未回补或只有当日退款 | 退款率、净收入和历史趋势标注“待回补”。 |
| `settlement_freshness` | 账单已覆盖目标营业日，或明确 T+N 延迟 | 账单为空且原因不明 | 不输出“商家实收为 0”；生成财务补账单任务。 |
| `promotion_metric_confirmed` | 投手确认消耗、曝光、点击、转化口径 | 未确认或只有汇总截图 | 投流复盘只列消耗事实，不输出 ROI 和归因结论。 |
| `pii_scrubbed` | true | false | 阻止报告生成，先脱敏手机号、昵称、评价原文和明文券码。 |
| `write_actions_disabled` | true | false | 阻止同步运行；本项目不得自动核销、撤销、退款或改预算。 |

### 17.5 第一版交付物验收

一个三门店餐饮或美业商家完成美团 P0 接入时，交付物不能只是一句“美团数据接好了”，而应至少包含以下证据包：

| 验收物 | 最低内容 | 谁验收 | 不通过时处理 |
| --- | --- | --- | --- |
| 授权/导出证据包 | `ticket_id`、接入路径、授权账号或后台导出操作者、门店范围、scope、授权/导出时间、截图或回调 hash。 | 老板/运营负责人 | 不允许生成确定性美团日报；先补授权或导出确认。 |
| 美团-内部门店映射表 | 美团门店 ID、点评门店 ID、门店名、地址、内部门店 ID、确认人、确认时间、`mapping_status`。 | 运营负责人/店长 | 未映射门店进入待确认池，门店排名降级。 |
| 项目/券-内部商品映射表 | 团购项目 ID、项目名、券类型、券售价、券面额、入账金额、内部商品/服务、毛利规则、白名单状态。 | 运营/财务/店长 | 不输出毛利、套餐优化或商品表现结论。 |
| 核销事实包 | 目标营业日的核销明细、撤销状态、核销金额、券数、门店、项目、来源文件或接口批次。 | 运营负责人 | 缺分页或缺文件时标记 `partial_success`。 |
| 退款/撤销回补包 | 近 14-30 天退款、撤销、反结账记录及其关联订单/券。 | 财务/运营 | 历史净收入和退款率降级为强假设。 |
| 账单对账包 | 账单日期、商家实收、平台费用、补贴、核销张数/金额匹配结果、差异原因。 | 财务 | 生成财务对账任务，不输出净收入定论。 |
| 同步批次日志 | `sync_type`、时间窗、分页游标、成功页数、失败页数、重试次数、限流退避、原始文件 hash。 | 技术负责人 | 复盘只引用成功批次；失败批次生成修复任务。 |
| 复盘引用样例 | 至少 3 条结论，每条写明来源对象、时间窗、置信度、人工确认点和下一步任务。 | 老板/代运营负责人 | 没有证据链的结论不得进入日报。 |

第一版通过标准：接入后第一份日报可以回答“昨天美团核销 GMV、核销券数、退款/撤销、商家实收、门店异常和项目映射缺口分别来自哪些接口、后台导出文件、SaaS 记录、同步批次和人工确认点”。如果只能回答总金额，不能追到授权、门店、项目、分页、账单和源快照，则该连接器仍处于试点未验收状态。

### 17.6 复盘引用样例

| 复盘结论 | 可用证据 | 置信度 | 人工确认点 | 生成任务 |
| --- | --- | --- | --- | --- |
| “A 店 2026-07-02 美团核销 GMV 环比下降 18%，主要来自 99 元双人套餐核销张数下降。” | `Verification` 明细、`OfferMapping`、门店映射、同步批次日志。 | high，前提是 `verification_ledger_match_rate >= 0.98`。 | 店长确认当天是否有排队、缺货、员工承接或套餐停售。 | 店长在次日 12:00 前补充门店承接原因；运营检查套餐页是否被下架或曝光下降。 |
| “美团核销 GMV 没降，但商家实收下降，可能来自平台费用、补贴口径或退款回补。” | `SettlementLedger`、退款/撤销回补包、核销事实包。 | medium，账单 T+N 延迟或退款窗口未完成时降级。 | 财务确认账单日、结算周期、平台补贴和手续费口径。 | 财务在本周五前完成核销-账单差异对账。 |
| “点金推广消耗上升但核销未同步提升，不能直接判定投流无效。” | `PromotionPerformance`、`TrafficSignal`、`Verification` 汇总。 | medium/low，除非投手确认推广转化口径和归因窗口。 | 投手确认出价、预算、推广位置、转化目标和美团后台归因口径。 | 投手检查计划和门店质量指标；复盘层只给暂停/加码建议草稿。 |
| “某美团项目无法计算毛利。” | 项目列表中存在 `offer_mapping_status = unmapped` 或缺少入账金额。 | high。 | 运营和财务确认该项目对应内部商品、服务耗材、入账金额和毛利规则。 | 创建项目映射任务，未完成前所有毛利结论屏蔽。 |

### 17.7 本项目第一版边界

- 允许：读取或导入门店、项目、券状态、核销、退款/撤销、账单、评价、推广报表；保存原始证据；映射到统一经营对象；生成复盘结论、置信度、人工确认问题和任务。
- 允许但降级：在官方 API 不可用时，由商家本地登录后台导出报表；连接器只辅助下载、截图和字段体检，不保存登录凭证，不抓取不可见数据。
- 禁止：自动核销、自动撤销核销、自动退款、自动改推广预算、自动改团购项目、自动回复评价、保存明文券码、保存手机号、保存账号密码/cookie/验证码。
- 暂缓：把美团搜索、评价、流量或推广指标写成确定成交归因；只有在平台提供清晰归因链路且投手/运营确认口径后，才能升级为强证据。

## 18. 2026-07-03 实施补强：v0.1 数据契约

本节承接 17.1 的资料核验，把美团连接器第一版落到可实现的数据契约。目标是让后续代码不需要重新解释“美团数据接入”这句话：每个输入文件、API 批次或 SaaS 导出，都先进入预检、映射、同步健康和复盘引用四个步骤。任何一步缺证据，都生成任务，而不是让 AI 在日报里补想象。

### 18.1 来源权威矩阵

同一个经营对象可能同时来自美团官方 API、商家后台导出和收银/SaaS。第一版不做自动“谁覆盖谁”，而是按对象记录权威来源和降级规则。

| 对象 | P0 首选来源 | 可接受替代来源 | 复盘可写结论 | 降级或阻断条件 |
| --- | --- | --- | --- | --- |
| `Store` | 官方授权门店或商家后台门店列表 | 收银/SaaS 门店映射表 | 可以做门店维度核销和账单汇总 | 门店名称相同但地址不同，或授权门店缺失重点门店时，门店排行阻断。 |
| `Offer` | 团购项目/券/代金券列表 | 银豹、有赞等 SaaS 同步项目 | 可以做项目核销、券种表现和映射缺口 | 缺券售价、券面额、入账金额或内部商品映射时，毛利结论阻断。 |
| `CouponStatus` | 团购券查询或后台券状态导出 | SaaS 验券记录 | 可以说明券状态链路和异常券 | 只有汇总数、无券或订单粒度时，不能做撤销/退款追溯。 |
| `Verification` | 核销明细 API 或后台核销明细 | 收银核销单据 | 可以计算核销券数、核销 GMV、门店核销趋势 | 缺核销时间、门店、项目或撤销状态时，净收入和责任归因降级。 |
| `RefundCancel` | 退款/撤销核销明细 | 收银退货、反结账、财务红冲 | 可以重算退款率和历史净收入 | 回补窗口少于 14 天时，退款趋势只标注为待回补。 |
| `SettlementLedger` | 账单下载、商品对账文件 | SaaS 入账对账、财务表 | 可以计算商家实收、平台费、补贴和差异 | 账单 T+N 未生成或核销金额不匹配时，净收入结论降级为强假设。 |
| `ReviewSignal` | 美团评价/服务分析导出 | 客服表、门店异常表 | 可以作为服务异常线索 | 含明文手机号、昵称、评价原文未脱敏时，报告生成阻断。 |
| `PromotionSignal` | 点金/营销/流量分析导出 | 投手手工日报 | 可以说明消耗、曝光、点击和趋势 | 未确认归因窗口和转化口径时，不输出 ROI 或投流有效性定论。 |

### 18.2 导入前预检清单

每个美团来源在进入语义层前都必须通过预检。预检失败时，文件仍可保存为 `SourceSnapshot`，但不得进入确定性复盘结论。

| 预检项 | 通过标准 | 失败任务 | 负责人 |
| --- | --- | --- | --- |
| 来源身份 | 能说明 `source_type` 是 `partner_center_api`、`merchant_backend_export`、`merchant_saas` 或 `manual_csv`。 | `meituan_source_identity_missing` | 实施人员 |
| 时间窗口 | 有明确开始时间、结束时间、导出/同步时间和营业日归属。 | `meituan_time_window_confirm` | 运营 |
| 门店字段 | 至少有美团/点评门店 ID、门店名、或可映射到内部门店的稳定字段。 | `meituan_store_mapping_required` | 运营/店长 |
| 项目字段 | 核销和账单类数据至少有项目名、券类型、券价或内部项目映射之一。 | `meituan_offer_mapping_required` | 运营/财务 |
| 金额字段 | 金额单位、币种、券面额、商家实收、平台费不能混在同一列。 | `meituan_amount_semantics_confirm` | 财务 |
| 状态字段 | 券状态、核销状态、退款状态、撤销状态需要可枚举。 | `meituan_status_mapping_required` | 运营 |
| 分页完整性 | API 页数、导出文件数量、后台筛选截图和 hash 能互相对应。 | `meituan_partial_sync_review` | 技术负责人 |
| PII 脱敏 | 手机号、券码、昵称、评价原文、地址等已脱敏或被标记为不可进入报告正文。 | `meituan_pii_scrub_required` | 合规/运营 |
| 写能力关闭 | 本项目运行配置明确禁止核销、撤销、退款、改预算、回复评价。 | `meituan_write_guard_required` | 技术负责人 |

### 18.3 语义对象字段契约

以下字段是第一版最小对象契约。后续如果实现代码，应先按这些对象接收 API、后台导出和 SaaS 数据，再映射到 `docs/semantic-layer/core-entities.md` 定义的统一对象。

#### 18.3.1 `MeituanStoreMapping`

| 字段 | 类型 | 必填 | 来源 | 口径 |
| --- | --- | --- | --- | --- |
| `mapping_id` | string | 是 | 内部生成 | 一条门店映射记录。 |
| `meituan_shop_id` | string | 否 | 官方 API / 后台 / SaaS | 美团门店 ID；拿不到时必须说明原因。 |
| `dianping_shop_id` | string | 否 | 官方 API / 后台 / 旧平台 | 点评门店 ID；迁移商家必须保留。 |
| `merchant_store_id` | string | 是 | 商家内部门店表 | 统一门店 ID。 |
| `source_store_name` | string | 是 | 来源系统 | 来源门店名。 |
| `source_store_address` | string | 否 | 来源系统 | 用于同名门店冲突判断。 |
| `mapping_status` | enum | 是 | 规则 + 人工 | `confirmed`、`probable`、`conflict`、`unmapped`。 |
| `confirmed_by` | string | 条件必填 | 运营/店长 | `confirmed` 时必填。 |
| `source_snapshot_id` | string | 是 | 来源快照 | 指向门店列表或映射表证据。 |

#### 18.3.2 `MeituanOfferMapping`

| 字段 | 类型 | 必填 | 来源 | 口径 |
| --- | --- | --- | --- | --- |
| `offer_mapping_id` | string | 是 | 内部生成 | 一条美团项目到内部项目的映射。 |
| `meituan_offer_id` | string | 否 | 官方 API / 后台 | 团购项目、代金券、次卡或门票 ID。 |
| `offer_name` | string | 是 | 来源系统 | 页面或 API 中的项目名。 |
| `offer_type` | enum | 是 | 来源系统 + 人工 | `package`、`voucher`、`times_card`、`ticket`、`other`。 |
| `sale_price_cent` | integer | 否 | 美团/后台/SaaS | 用户购买价格。 |
| `face_value_cent` | integer | 否 | 美团/后台/SaaS | 代金券券面额或项目标价。 |
| `settlement_amount_cent` | integer | 否 | 账单/SaaS/财务 | 商家预计入账金额；缺失时不得输出净收入。 |
| `merchant_offer_id` | string | 条件必填 | POS/ERP/人工 | 内部商品、服务或套餐 ID；做毛利时必填。 |
| `margin_rule_id` | string | 条件必填 | 财务/老板确认 | 输出毛利或 ROI 时必填。 |
| `whitelist_status` | enum | 否 | API 项目实施 | `not_needed`、`pending`、`enabled`、`missing`。 |
| `mapping_status` | enum | 是 | 规则 + 人工 | `confirmed`、`probable`、`conflict`、`unmapped`。 |

#### 18.3.3 `MeituanVerificationFact`

| 字段 | 类型 | 必填 | 来源 | 口径 |
| --- | --- | --- | --- | --- |
| `verification_id` | string | 是 | 内部生成 | 一次核销事实。 |
| `source_type` | enum | 是 | 同步批次 | `api`、`backend_export`、`merchant_saas`、`manual_csv`。 |
| `meituan_order_id` | string | 否 | 美团/后台/SaaS | 订单或券所属订单 ID；缺失时不能做订单级对账。 |
| `coupon_hash` | string | 否 | 脱敏处理 | 券码 hash；禁止保存明文券码。 |
| `merchant_store_id` | string | 是 | 门店映射 | 统一门店 ID。 |
| `offer_mapping_id` | string | 是 | 项目映射 | 统一项目映射。 |
| `verified_at` | datetime | 是 | 来源系统 | 核销发生时间，不等同于账单日期。 |
| `business_date` | date | 是 | 规则生成 | 商家营业日，用于日报。 |
| `verification_amount_cent` | integer | 是 | 来源系统 | 核销金额；需标明是否含平台补贴。 |
| `coupon_count` | decimal | 是 | 来源系统 | 核销券数，允许次卡或多券拆分。 |
| `operator_id` | string | 否 | POS/SaaS/后台 | 前台、店长、收银员或系统操作人。 |
| `cancel_status` | enum | 是 | 退款/撤销回补 | `none`、`cancelled`、`partially_cancelled`、`unknown`。 |
| `evidence_level` | enum | 是 | 规则生成 | `single_source`、`platform_and_saas_matched`、`ledger_matched`。 |

#### 18.3.4 `MeituanSettlementLedgerLine`

| 字段 | 类型 | 必填 | 来源 | 口径 |
| --- | --- | --- | --- | --- |
| `ledger_line_id` | string | 是 | 内部生成 | 一条账单或商品对账行。 |
| `ledger_date` | date | 是 | 账单/后台/SaaS | 账单归属日，可能晚于核销日。 |
| `merchant_store_id` | string | 是 | 门店映射 | 统一门店 ID。 |
| `offer_mapping_id` | string | 否 | 项目映射 | 商品对账可填；汇总账单可为空。 |
| `gross_verification_amount_cent` | integer | 否 | 账单/后台 | 账单侧核销或成交金额。 |
| `merchant_receivable_cent` | integer | 否 | 账单/财务 | 商家应收或实收。 |
| `platform_fee_cent` | integer | 否 | 账单/财务 | 平台服务费、佣金或技术服务费。 |
| `platform_subsidy_cent` | integer | 否 | 账单/财务 | 平台补贴。 |
| `settlement_status` | enum | 是 | 来源系统 | `pending`、`settled`、`reconciled`、`disputed`、`unknown`。 |
| `matched_verification_rate` | decimal | 否 | 对账规则 | 账单与核销匹配率；低于 0.98 时净收入降级。 |

### 18.4 同步健康对象样例

日报和周会报告应先读取同步健康对象，再决定能不能使用美团证据。下面是字段示例，不代表必须使用 JSON 存储。

```json
{
  "connector": "meituan",
  "merchant_id": "m_10001",
  "business_date": "2026-07-02",
  "source_mix_declared": true,
  "grant_status": "backend_export_confirmed",
  "store_mapping_coverage": 1.0,
  "offer_mapping_coverage": 0.86,
  "coupon_sync_completeness": "complete",
  "verification_ledger_match_rate": 0.991,
  "refund_backfill_days": 30,
  "settlement_freshness": "t_plus_1_ready",
  "promotion_metric_confirmed": false,
  "pii_scrubbed": true,
  "write_actions_disabled": true,
  "blocking_quality_issue_ids": [],
  "downgrade_reasons": [
    "offer_mapping_coverage below 0.95: block margin conclusions",
    "promotion metric not confirmed: block ROI conclusions"
  ]
}
```

### 18.5 质量规则到任务的映射

质量规则必须直接生成行动分派，不能只停留在报告提示。

| 规则 ID | 触发条件 | 阻断范围 | 任务标题 | 负责人角色 | 验收标准 |
| --- | --- | --- | --- | --- | --- |
| `MEITUAN_AUTH_SCOPE_MISSING` | P0 scope 缺少门店、项目、券、核销、退款或账单之一。 | 官方 API 事实 | 补齐美团接口权限或改走后台导出 | 技术负责人/美团对接人 | 授权查询显示 scope 已补齐，或实施票据改为导出路径。 |
| `MEITUAN_STORE_UNMAPPED` | 重点门店未确认映射。 | 门店排行、店长责任 | 确认美团门店与内部门店映射 | 运营/店长 | `mapping_status = confirmed`，且有确认人和确认时间。 |
| `MEITUAN_OFFER_UNMAPPED` | 重点项目缺内部商品、入账金额或毛利规则。 | 毛利、ROI、套餐优化 | 补齐美团项目到内部商品映射 | 运营/财务 | 重点项目 100% 有 `merchant_offer_id` 和入账口径。 |
| `MEITUAN_LEDGER_NOT_READY` | 账单未生成、账单日期不覆盖目标营业日或匹配率低。 | 净收入、财务结论 | 完成美团核销与账单对账 | 财务 | `matched_verification_rate >= 0.98`，差异原因已记录。 |
| `MEITUAN_REFUND_BACKFILL_SHORT` | 退款/撤销回补少于 14 天。 | 退款率、历史趋势 | 回补美团退款和撤销核销记录 | 运营/财务 | 近 14-30 天回补完成，历史结论标注重算。 |
| `MEITUAN_PROMOTION_UNCONFIRMED` | 推广数据只有截图或投手未确认口径。 | ROI、投流有效性 | 确认点金/营销指标口径 | 投手 | 消耗、曝光、点击、转化窗口和计划 ID 已确认。 |
| `MEITUAN_PII_UNSCRUBBED` | 导出文件含明文手机号、券码、昵称、评价原文或地址。 | 报告生成 | 脱敏美团导出文件 | 运营/合规 | 明文字段已 hash、移除或仅留原系统链接。 |
| `MEITUAN_WRITE_GUARD_OFF` | 配置允许核销、撤销、退款、改预算或回复评价。 | 全部同步 | 关闭美团写操作配置 | 技术负责人 | 配置审计显示所有高风险写能力为 false。 |

### 18.6 最小日报引用规则

美团证据进入每日经营复盘时，报告只能引用通过健康检查的对象。第一版报告生成器应按以下规则取数：

1. 核销 GMV 使用 `MeituanVerificationFact.verification_amount_cent`，但必须同时引用 `source_snapshot_id`、`sync_run_id`、门店映射和项目映射。
2. 净收入使用 `MeituanSettlementLedgerLine.merchant_receivable_cent`，但只有在账单覆盖目标营业日且 `matched_verification_rate >= 0.98` 时可写成已证实结论。
3. 退款率使用退款/撤销回补后的金额和券数；回补窗口不足时只能写“待回补假设”，不能写确定趋势。
4. 门店异常必须同时满足门店映射已确认和目标门店数据完整；否则只写全店汇总，不派店长责任。
5. 套餐或项目优化建议必须有 `OfferMapping` 和毛利规则；只有核销事实时，只能提出“补项目映射”任务。
6. 推广消耗、曝光、点击可以作为投流事实；没有归因窗口和转化口径时，不得直接写“投流无效”或“投流带来核销”。
7. 评价和服务分析只能作为服务异常线索；涉及用户个人信息的文本默认不进报告正文。

### 18.7 首个商家试点验收样例

以三门店美业商家为例，第一版试点不要求自动跑通官方 API，但要求能完成一次可审计的美团日报：

| 步骤 | 输入 | 产出 | 通过标准 |
| --- | --- | --- | --- |
| 系统盘点 | 美团后台、银豹/有赞、财务账单、门店表 | `MeituanOnboardingTicket` | 接入路径、商家主体、门店范围、负责人和 PII 策略已确认。 |
| 后台导出 | 昨日核销、近 30 天退款/撤销、账单、项目列表、评价/推广报表 | `SourceSnapshot` | 每个文件有导出人、筛选条件、截图、hash 和时间窗口。 |
| 字段体检 | 导出文件与 SaaS 文件 | `DataQualityIssue` | 关键字段缺失生成任务；通过文件进入映射。 |
| 门店/项目映射 | 美团门店、项目、内部商品/服务、入账金额 | `MeituanStoreMapping`、`MeituanOfferMapping` | 重点门店 100%、重点项目 100% 确认；长尾项目可待确认。 |
| 核销/账单对账 | 核销明细、账单、SaaS 入账记录 | `MeituanVerificationFact`、`MeituanSettlementLedgerLine` | 核销金额与账单匹配率不低于 0.98；差异写入任务。 |
| 复盘生成 | 同步健康对象、核销、退款、账单、评价/推广线索 | 美团日报证据段 + 任务清单 | 每条结论都有来源、置信度、人工确认点和负责人。 |

试点通过后，下一步才考虑把官方 API 路径接入代码；未通过时继续使用后台导出或商家 SaaS 路径补证据，不能为了“接 API”跳过门店、项目、账单和退款回补。

## 19. 2026-07-05 实施补强：P0 试点执行票据与日报门禁

本节用于把美团连接器从“知道有哪些路径”推进到“第一个商家如何落地”。本轮动手前重新核验了美团技术服务合作中心、开放平台 OAuth 文档、餐饮开放平台团购接口上线通知、美团商家中心公开教程，以及有赞、银豹、BookingMeta 等成熟系统的接入做法。核验结论保持前文判断：美团能力常见于服务商、行业后台、商家后台导出和收银/SaaS 集成之间，第一版必须围绕授权、导出证据、门店映射、项目映射、核销明细、退款撤销、账单对账和写能力关闭做验收。

### 19.1 本轮新增核验记录

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| 美团技术服务合作中心：https://developer.meituan.com/ | 2026-07-05 | 官方入口面向合作伙伴和行业场景，团购券查询、验券准备、核销、撤销核销等 API 页面存在，但完整字段和权限通常需要登录、入驻或授权后查看。 | 接入票据不能写成“申请美团 API”一句话，必须记录主体、场景、接口能力、授权门店、白名单、沙箱和美团对接人。 |
| 美团开放平台接入指南：https://open.meituan.com/docs/introduce 与 Code 换 Token 文档：https://open.meituan.com/docs/detail?id=2 | 2026-07-05 | OAuth 授权路径依赖用户授权、code 换 token、access token、refresh token 和授权 scope；refresh token 刷新失败会影响后续取数。 | `MeituanOnboardingTicket` 必须记录 token 管理责任和重授权处理方式，同步前先查授权状态，不能把无权限误判为无订单。 |
| 美团开放平台刷新 Token 文档：https://open.meituan.com/docs/detail?id=4 与授权查询文档：https://open.meituan.com/docs/detail?id=6 | 2026-07-05 | 刷新 token 和查询授权信息是 OAuth 连接器的基础动作。 | 第一版即使不写完整 API 客户端，也要在验收物里保留授权状态截图、scope 列表、刷新失败原因和重授权任务。 |
| 餐饮开放平台团购业务接口上线通知：https://developer.waimai.meituan.com/home/notice?noticeId=161 | 2026-07-05 | 团购业务接口用于服务商在收银系统内完成套餐、代金券核销等流程。 | 核销写能力属于收银执行链路，本项目默认只读核销结果和对账证据；自动核销不进入复盘助手 P0。 |
| 美团商家中心操作指引：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=207 与 https://collegewm.meituan.com/sg/post/detail?contentType=0&id=209 | 2026-07-05 | 商家中心覆盖订单查询、账单下载、财务管理、商品对账、经营分析、流量分析、服务分析、营销分析等后台能力。 | API 未开通时，后台导出路径应优先覆盖订单/核销、账单、商品对账、评价、流量和营销报表，并保存筛选条件与截图。 |
| 点金推广公开教程：https://collegewm.meituan.com/sg/post/detail?contentType=0&id=175 | 2026-07-05 | 点金推广按点击计费，后台可查看流量分析、客流分析等数据，效果受出价与门店质量影响。 | 投流复盘不能只把消耗和核销做简单相除，必须保留推广计划、曝光、点击、入店、下单、门店质量和归因窗口确认点。 |
| 有赞美团券码核销帮助：https://help.youzan.com/displaylist/detail_6_6-2-62938 | 2026-07-05 | 有赞美业支持美团点评授权、门店绑定、扫码核销、订单补录商品、关联手艺人业绩和导出对账；部分能力需客户成功报名或内测。 | 对美业等商家，SaaS 侧往往比美团后台更接近经营事实，尤其能补服务项目、员工、会员和业绩归属。 |
| 银豹系统接入美团团购：https://blog.pospal.cn/kb/5007 | 2026-07-05 | 银豹支持美团团购授权、同步平台项目、关联收银商品、设置入账金额、收银端验券核销。 | 项目映射和入账金额不是可选字段；没有它们，报告不能输出毛利、净收入或项目优化结论。 |
| BookingMeta 美团-大众点评 API 连接：https://helpcenter.bookingmeta.com/hc/zh-cn/articles/14385452729369-%E4%B8%8E%E7%BE%8E%E5%9B%A2-%E5%A4%A7%E4%BC%97%E7%82%B9%E8%AF%84%E9%80%9A%E8%BF%87API%E8%BF%9E%E6%8E%A5 | 2026-07-05 | 公开案例把美团 API 对接拆成联系美团、建群、配置 Sandbox/Online、白名单、报警联系人和异常订单治理。 | 试点验收需要接入群、报警联系人、沙箱/线上状态、商品白名单和异常订单阈值，不能只验“接口能返回数据”。 |
| Shopify Admin API 分页：https://shopify.dev/docs/api/admin-rest/usage/pagination、Stripe 分页与限流：https://docs.stripe.com/api/pagination、Fivetran 同步概念：https://fivetran.com/docs/core-concepts/syncoverview | 2026-07-05 | 成熟 API/ELT 产品会显式处理分页 cursor、限流、初始同步、增量同步和同步进度。 | 美团连接器的同步批次必须保存分页/文件序号、时间窗、重试、退避和 cursor；不能为了日报反复全量扫数。 |

### 19.2 P0 试点执行票据

`MeituanPilotTicket` 是实施人员当天必须填完的票据。它不是 CRM 备注，而是后续日报能否引用美团数据的门禁输入。

| 字段 | 必填 | 示例 | 验收标准 |
| --- | --- | --- | --- |
| `ticket_id` | 是 | `mt_pilot_20260705_001` | 唯一且能关联所有源文件、截图、同步批次和任务。 |
| `merchant_id` | 是 | `m_10001` | 与统一经营对象中的商家一致。 |
| `business_type` | 是 | `beauty`、`restaurant`、`fitness` | 用于判断走到店餐饮、服务零售还是后台导出路径。 |
| `connection_path` | 是 | `official_api`、`backend_export`、`merchant_saas`、`mixed` | 不允许填“待定”；不确定时填 `mixed` 并列出当前主路径。 |
| `meituan_contact` | 条件必填 | 美团 BD、运营、技术群或服务商联系人 | 走官方 API 时必填；后台导出路径可填商家后台负责人。 |
| `merchant_admin_owner` | 是 | 老板、运营负责人、店长 | 授权、导出和口径确认的商家侧负责人。 |
| `stores_in_scope` | 是 | 门店 ID、门店名、城市、后台门店名 | 重点门店 100% 列出；同名门店需填地址。 |
| `date_window` | 是 | `2026-07-01` 至 `2026-07-04` | 覆盖首份日报目标日、近 14-30 天退款撤销回补和账单可用日。 |
| `source_plan` | 是 | 核销导出、账单下载、SaaS 入账、评价报表、点金报表 | 每类来源写清谁导出、从哪个后台、按什么筛选条件。 |
| `write_guard` | 是 | `consume=false; cancel=false; refund=false; budget=false; reply=false` | 所有高风险写能力关闭；否则阻断全部复盘生成。 |
| `pii_policy` | 是 | 券码 hash、手机号移除、评价原文不进报告 | 明文手机号、券码、昵称、地址不得进入日报正文。 |
| `acceptance_owner` | 是 | 运营负责人、财务、店长、技术负责人 | 每个验收人至少对应一个验收项。 |

### 19.3 现场取数顺序

第一版试点按“先证据、再映射、再结论”的顺序执行。实施人员不能先让 AI 写日报，再回头找证据。

| 顺序 | 取数动作 | 最低输入 | 产出对象 | 失败时生成任务 |
| --- | --- | --- | --- | --- |
| 1 | 确认授权或导出路径 | `MeituanPilotTicket`、后台负责人、接入路径截图 | `ConnectorGrant` 或 `ExportAuthorization` | `MEITUAN_CONNECTION_PATH_UNCONFIRMED` |
| 2 | 导出或同步门店列表 | 美团/点评门店、SaaS 门店、内部门店表 | `MeituanStoreMapping` | `MEITUAN_STORE_UNMAPPED` |
| 3 | 导出或同步团购项目/代金券/次卡 | 项目名、售价、券面额、适用门店、有效期 | `MeituanOfferMapping` | `MEITUAN_OFFER_UNMAPPED` |
| 4 | 拉取昨日核销明细 | 核销时间、门店、项目、券数、金额、状态 | `MeituanVerificationFact` | `MEITUAN_VERIFICATION_FIELDS_MISSING` |
| 5 | 回补退款和撤销核销 | 近 14-30 天退款、撤销、反结账记录 | `MeituanRefundCancelFact` | `MEITUAN_REFUND_BACKFILL_SHORT` |
| 6 | 下载账单和商品对账 | 账单日、商家实收、平台费、补贴、核销金额 | `MeituanSettlementLedgerLine` | `MEITUAN_LEDGER_NOT_READY` |
| 7 | 读取评价、服务和推广线索 | 评价/服务分析、点金/营销报表、流量分析 | `ReviewSignal`、`PromotionSignal` | `MEITUAN_PROMOTION_UNCONFIRMED` |
| 8 | 生成同步健康对象 | 上述对象、源快照、hash、截图、同步日志 | `MeituanSyncHealth` | `MEITUAN_DAILY_REPORT_BLOCKED` |

### 19.4 后台导出文件验收表

如果官方 API 未开通，后台导出路径也必须像 API 一样有可审计证据。下面是第一版必须保存的文件级元数据。

| 文件类型 | 必须字段 | 必须证据 | 可进入日报的最低条件 |
| --- | --- | --- | --- |
| 门店列表 | 来源门店名、门店 ID 或地址、城市、营业状态 | 后台页面截图、导出文件 hash、导出人、导出时间 | 重点门店映射确认率 100%。 |
| 项目/券列表 | 项目名、项目类型、售价、券面额、适用门店、有效期、状态 | 筛选条件截图、导出文件 hash、后台入口 | 重点项目有内部商品/服务映射和入账金额。 |
| 核销明细 | 核销时间、门店、项目、券数、核销金额、状态、订单/券标识 | 目标日期筛选截图、文件 hash、分页或文件序号 | 核销金额、券数、门店、项目字段齐全；缺一项则只做汇总线索。 |
| 退款/撤销 | 退款/撤销时间、金额、原因、关联订单/券、处理状态 | 近 14-30 天筛选截图、文件 hash | 回补窗口不少于 14 天；否则退款率只写待回补。 |
| 账单/商品对账 | 账单日期、核销金额、商家实收、平台费、补贴、结算状态 | 财务后台截图、账单文件 hash、账单周期 | 与核销明细匹配率不低于 0.98，差异有解释。 |
| 评价/服务分析 | 时间、门店、评分、标签、回复状态、服务指标 | 截图或导出、脱敏处理记录 | 只能作为服务异常线索，不能引用用户个人信息原文。 |
| 点金/推广报表 | 计划 ID/名称、消耗、曝光、点击、入店/下单指标、时间窗 | 投手确认截图、归因窗口说明 | 未确认归因窗口前，不输出 ROI 或“投流带来核销”的确定结论。 |

### 19.5 日报引用门禁

美团数据进入每日经营复盘前，报告生成器或人工复盘人必须先过以下门禁。门禁失败时，日报可以展示“待补证据”，但不能写成确定经营结论。

| 门禁 | 通过条件 | 允许写入的结论 | 不通过时的报告措辞 |
| --- | --- | --- | --- |
| 授权/导出可信 | 有授权状态、scope 或后台导出确认，且来源文件可追溯。 | “美团核销数据来自某批次 API/导出文件。” | “美团数据源未完成确认，本日仅列待补数据任务。” |
| 门店映射完成 | 目标门店 100% `confirmed`。 | “A 店核销下降/上升。” | “存在未确认门店映射，暂不做门店责任判断。” |
| 项目映射完成 | 重点项目 100% 有内部商品/服务和入账口径。 | “某套餐核销变化、毛利风险或项目优化。” | “项目未映射，先补项目和入账口径。” |
| 核销字段齐全 | 有核销时间、门店、项目、金额、券数、状态。 | “昨日核销 GMV、核销券数、项目贡献。” | “核销明细字段不全，只能作为后台汇总线索。” |
| 退款撤销回补 | 回补窗口不少于 14 天，最好 30 天。 | “退款率、撤销核销影响、历史净收入重算。” | “退款撤销未回补，退款率为待验证假设。” |
| 账单匹配 | 核销与账单匹配率不低于 0.98。 | “商家实收、平台费、补贴、净收入。” | “账单未匹配，暂不输出净收入定论。” |
| 推广口径确认 | 投手确认计划、消耗、曝光、点击、归因窗口和转化口径。 | “推广消耗和流量变化。” | “推广归因口径未确认，不能判断投流有效或无效。” |
| 写能力关闭 | 核销、撤销、退款、预算、评价回复等写能力均为 false。 | “本项目仅生成任务，不执行平台操作。” | “写操作护栏未关闭，阻断复盘生成。” |

### 19.6 三门店美业商家首日样例

假设商家有 3 家美业门店，已在银豹或有赞中做美团券核销，同时运营能登录美团商家后台导出账单和推广报表。首日试点不追求官方 API 全量接入，目标是产出一段可审计的美团日报证据。

| 时间 | 负责人 | 动作 | 验收物 |
| --- | --- | --- | --- |
| 09:30 | 实施人员 + 运营负责人 | 填 `MeituanPilotTicket`，确认三家门店、后台账号、SaaS 后台、财务账单和 PII 策略。 | 接入票据完成，写能力关闭。 |
| 10:00 | 运营 | 导出美团门店、项目/券列表、昨日核销明细、近 30 天退款/撤销。 | 4 类 `SourceSnapshot`，含筛选截图和 hash。 |
| 10:40 | 财务 | 导出账单/商品对账，确认商家实收、平台费、补贴、结算周期。 | `SettlementLedger` 文件和账单口径说明。 |
| 11:10 | 店长/运营 | 确认门店映射、项目到内部服务/商品映射、入账金额和毛利规则。 | 重点门店 100% 映射；重点项目 100% 映射。 |
| 11:50 | 实施人员 | 生成同步健康对象和质量问题任务。 | `MeituanSyncHealth`，阻断项为 0 或全部生成任务。 |
| 14:00 | 运营负责人 | 复核日报中的美团证据段。 | 每条结论有来源、置信度、人工确认点和负责人。 |

首日允许输出的结论示例：

- 已证实：`A 店 2026-07-04 美团核销 GMV 为 X 元，来自核销导出文件 mt_verification_20260704.csv，门店和重点项目均已确认映射。`
- 强假设：`B 店美团核销下降可能与 199 元项目核销券数减少有关，但需店长确认当天排班、预约和承接情况。`
- 待确认：`点金计划消耗上升但核销未同步提升，因归因窗口和转化口径未由投手确认，暂不判断投流无效。`

首日禁止输出的结论示例：

- 禁止：`美团投流 ROI 下降，建议马上停投。` 原因：未确认归因窗口、毛利和账单净收入。
- 禁止：`A 店服务差导致核销下降。` 原因：没有评价/服务指标和店长承接确认。
- 禁止：`自动撤销异常核销。` 原因：撤销核销是高风险写操作，不属于复盘助手默认能力。

### 19.7 下一步代码化边界

后续如果要把本文档落成代码，优先实现以下低风险对象和校验脚本，而不是 UI：

1. `MeituanPilotTicket` JSON schema：校验接入路径、门店范围、写能力关闭和 PII 策略。
2. `SourceSnapshot` 元数据校验：校验导出人、时间窗、筛选条件、文件 hash、截图路径和来源类型。
3. `MeituanSyncHealth` 生成器：根据门店映射、项目映射、核销字段、退款回补、账单匹配和推广口径生成阻断/降级原因。
4. `DailyReviewEvidenceGate`：在日报生成前检查 19.5 门禁，失败时输出任务而不是经营结论。

代码仍然只服务于证据、口径和任务分派，不接管美团核销、退款、预算或评价回复等执行动作。
