# TikTok Agentic Hub 参考案例

核验日期：2026-07-12

## 1. 核验来源

本文件只把 TikTok Agentic Hub 当作连接器层和 workflow 设计参考，不把它写成泛市场趋势判断。已核验的公开资料如下：

- TikTok for Business Blog: [Introducing TikTok Agentic Hub: AI Skills to streamline your ad workflows](https://ads.tiktok.com/business/en/blog/tiktok-agentic-hub-ai-agents-skills-mcp)，发布于 2026-06-30。官方博客把 Agentic Hub 定义为基于 TikTok for Business MCP 的 AI-powered advertising solutions marketplace，用来减少 TikTok Ads 创建、管理、分析和优化中的手工操作。
- TikTok Newsroom: [TikTok World '26: Turning Discovery Into Business Growth with AI-Powered Innovations, Vertical Experiences and High Impact Brand Solutions](https://newsroom.tiktok.com/tiktok-world-26-turning-discovery-into-business-growth-with-ai-powered-innovations-vertical-experiences-and-high-impact-brand-solutions?lang=en)，发布于 2026-05-13。新闻稿先披露 TikTok Ads MCP Server 和 TikTok Ads Skills，说明 MCP Server 让开发者和广告主在 TikTok Ads 生态之上构建 AI agents/tools，Ads Skills 则把 campaign creation、performance insights、creative analysis、audience discovery、budget optimization 等工作流做成可复用 building blocks。
- TikTok Business App Center: [Agentic Hub](https://ads.tiktok.com/apps_and_agents/agentic-hub)，作为官方入口，用于进入 Agentic Hub。
- TikTok For Business Help: [About API for Business](https://ads.tiktok.com/help/article/marketing-api?lang=en)，说明 API for Business 支持批量创建和管理 TikTok Ads Manager 广告 campaign、ad group、ad，也支持创意素材上传管理、报表和内容管理。
- TikTok For Business Help: [About Business Center roles and permissions](https://ads.tiktok.com/help/article/about-business-center-roles-and-permissions?lang=en)，说明 Business Center 通过角色和资产权限控制成员可访问的广告账户、Shop、Pixel、Catalog、Audience、Lead、Payment、Reporting 等能力。
- TikTok for Business API Portal: [TikTok for Business API](https://business-api.tiktok.com/portal) 与 [About the Guide](https://business-api.tiktok.com/portal/docs)，作为 TikTok Business API 的官方文档入口；公开摘要显示其包含 Campaign Creation、Reporting、Business Center 等模块。
- TikTok GitHub: [tiktok/tiktok-business-api-sdk](https://github.com/tiktok/tiktok-business-api-sdk)，官方 SDK 描述包含 Authentication、Campaign Creation、Reporting、Business Center 等 API 模块。
- Social Media Today: [TikTok launches Agentic Hub](https://www.socialmediatoday.com/news/tiktok-launches-agentic-hub/824169/)，行业报道核验 Agentic Hub 是集中化 AI Skills hub，直接集成 TikTok 的 MCP server，覆盖 campaign creation、creative generation、performance analysis、audience insights、catalog/product management 等广告任务。
- Model Context Protocol 官方文档: [Introduction](https://modelcontextprotocol.io/docs/getting-started/intro) 与 [Tools specification](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)，用于核验 MCP 是连接 AI applications 与外部 systems 的开放标准，server 可以暴露可由模型调用的 tools。
- Google Ads API 官方文档: [Quick start](https://developers.google.com/google-ads/api/docs/get-started/make-first-call)、[OAuth 2.0 overview](https://developers.google.com/google-ads/api/docs/oauth/overview)、[Access Levels and Permissible Use](https://developers.google.com/google-ads/api/docs/api-policy/access-levels)，作为成熟广告 API 对照：正式取数/写入需要 developer token、OAuth、manager/client account、生产/测试访问级别、配额和审核。

## 2. Agentic Hub 是什么

Agentic Hub 不是单纯的广告 API，也不是普通的素材工具集合。更准确地说，它是在 TikTok Ads 生态之上，把第一方和第三方的 AI Skills 聚合成一个可选用的 marketplace。广告主不必为每个 AI agent 单独理解 TikTok Ads API、资产权限和 campaign 结构，而是在 Hub 中选择已经封装好的 Skill，让 agent 帮助完成某个广告运营任务。

这件事的关键不在于“AI 可以生成建议”，而在于 TikTok 把可调用能力做成了三层：

1. 底层是 TikTok for Business MCP / TikTok Ads MCP Server，提供 agent 与 TikTok Ads 生态交互的标准接口。
2. 中层是 AI Skills，把具体广告运营能力封装成可被 agent 调用的工作流单元。
3. 上层是 Agentic Hub marketplace，让广告主在官方入口里发现、启用、组合第一方或第三方 Skills。

这种结构和传统 API 集成不同。传统 Marketing API 更像给开发者一组 campaign、ad group、creative、reporting、catalog 的接口；Agentic Hub 更像把接口背后的常见业务工作流产品化，降低广告主直接使用 API 的门槛。对本项目来说，这个差异很重要：我们也不应该只停留在“把抖音、美团、小红书数据拉回来”，而应该把复盘、证据判断和行动分派沉淀成可审计 workflow。

## 3. AI Skills 与 TikTok for Business MCP 的关系

MCP 解决的是“agent 如何安全、标准化地连接外部系统和调用工具”的问题；AI Skill 解决的是“某个业务任务该暴露成什么输入、输出、权限和流程”的问题；Agentic Hub 解决的是“广告主如何发现、启用和管理这些 Skill”的问题。

按这个关系理解，TikTok Agentic Hub 给本项目的参考不是“也做一个应用商店”，而是把连接器从纯数据读取扩展成两类能力：

- Data Connector：读取门店、商品、订单、核销、退款、广告、达人、素材、搜索词等事实，并映射到统一经营对象。
- Skill Connector：调用平台或第三方已经封装好的 AI workflow，例如生成广告建议、分析素材疲劳、解释 performance 变化、推荐 audience 或补齐 catalog 操作建议。

本项目第一版仍应把 Data Connector 放在优先级更高的位置，因为经营复盘必须先有可追溯证据。Skill Connector 只能作为证据补充和行动草稿来源，不能直接替代原始平台数据。

## 4. 能力范围与本项目映射

| Agentic Hub / TikTok 能力 | 已核验来源 | 对本项目的映射 |
| --- | --- | --- |
| Campaign creation / setup | TikTok Newsroom、TikTok for Business Blog、API for Business、Business API Portal | 可作为 `MCP / Agentic Skill Connector` 的写入候选，但第一版只保留 campaign 草稿、预算建议和人工审批任务，不自动新建或修改投放计划。 |
| Creative generation / creative analysis | TikTok for Business Blog、TikTok Newsroom、Social Media Today | 映射到素材复盘和投流复盘：保留 AI 生成/分析的素材建议，但必须关联原始素材 ID、投放计划、消耗、点击、转化、核销和退款证据。 |
| Performance analysis / reporting | TikTok for Business Blog、TikTok Newsroom、API for Business | 映射到广告复盘：AI 可以解释消耗、ROAS、CTR、CVR、CPA 的变化，但结论要落到 `AdCampaign`、`ContentAsset`、`Offer`、`Verification`、`Refund` 等内部对象。 |
| Audience insights / audience discovery | TikTok Newsroom、Social Media Today、Business Center roles 中的 Audience 资产权限 | 映射到客户来源和搜索词复盘：只把 audience 建议当作平台归因信号，不能直接推断真实到店来源；需要与商家人工来源登记、电话/私信/预约、线下核销交叉验证。 |
| Catalog / product management | Social Media Today、Business Center roles 中的 Catalog 权限 | 映射到套餐/团购券/商品对象：第一版只读取 catalog/product 状态、缺失字段和异常，不自动改商品、价格、库存或上下架。 |
| Budget optimization | TikTok Newsroom | 映射到行动分派：生成“检查/暂停/加码/降预算”的任务草稿，必须包含毛利线、退款率、门店产能和老板确认点。 |
| Third-party Skills marketplace | TikTok for Business Blog、Social Media Today | 映射到第三方 SaaS/agent 能力目录：记录 Skill 来源、权限、输入、输出、可审计日志和失败回退，不把第三方结论写成平台事实。 |

## 5. 对连接器层的具体启发

项目路线里的 Connector Layer 应从“取数通道”扩展为“证据和能力通道”，但边界要比 TikTok 官方广告生态更保守。建议把连接器分成五类：

- Official API Connector：官方 API 或开放平台授权路径，优先读取事实数据，低风险写入只做内部备注、任务状态或可撤销草稿。
- SaaS API Connector：连接商家已有 ERP、收银、SCRM、会员、飞书表格等系统，重点处理商家事实和线下承接证据。
- Browser CDP Connector：在用户本地登录和显式确认下辅助导出、截图、保存证据，不绕过权限，不做后台状态修改。
- MCP / Agentic Skill Connector：连接平台或第三方暴露的 agentic workflow，例如广告分析、素材分析、audience 建议、catalog 检查；输出必须进入证据模型，标记为“外部 Skill 结论”或“AI 生成建议”。
- Manual Import Connector：处理 CSV、Excel、截图、人工来源登记、口述来源、门店手工表和临时补数。

这五类连接器的输出都不能直接变成最终结论。每条数据和每个 Skill 输出都应先经过 `EvidenceSource`、`SourceSnapshot`、`ConfidenceLevel`、`HumanConfirmation` 的记录，再进入复盘模板。

## 6. 对 skill/workflow 设计的具体启发

TikTok 把 AI Skills 封装在广告主每天会做的任务上，而不是把 AI 放成一个泛问答入口。本项目也应沿这个方向，把 skill 设计成固定经营动作：

- `daily-review`：读取多平台昨日/今日经营证据，输出已证实变化、强假设、待确认问题和任务清单。
- `ad-review`：围绕广告计划、素材、套餐、核销、退款和毛利线复盘，不让 ROAS 单独决定行动。
- `creator-review`：围绕达人内容、挂券、曝光、搜索辅助、到店核销和退款做证据链复盘。
- `catalog-check`：检查团购券/套餐/商品状态、价格、库存、适用门店、售卖时间、核销规则和素材承接是否不一致。
- `audience-source-review`：把平台 audience/人群建议、搜索词、私信/电话/预约、客户口述来源和人工来源登记分层处理。

每个 workflow 都应该有明确输入、输出、权限、证据来源、可写边界和人工确认点。Agentic Hub 的价值在于把任务包装成 Skill；本项目的价值在于把 Skill 输出放回经营证据链，而不是让 AI 直接替商家做经营动作。

## 7. 不应复制的边界

TikTok Agentic Hub 是平台内广告生态产品，天然可以围绕 TikTok Ads 的 campaign、creative、audience、catalog、budget 设计闭环。本项目不是平台方，不能复制这些边界：

- 不做平台广告执行按钮的替代品。即使未来接入广告 API 或 MCP Skill，也默认生成草稿和审批任务，不自动改预算、自动新建 campaign 或自动上架商品。
- 不把平台 AI 结论当成跨平台事实。TikTok 的 performance analysis 只解释 TikTok Ads 内部表现，不能直接说明美团核销下降、小红书种草影响或线下门店承接问题。
- 不做未授权的账号接管。Business Center 角色和资产权限说明了平台能力受账号、成员、资产、财务和 reporting 权限约束，本项目必须记录授权主体和权限范围。
- 不跳过原始证据。AI Skill 的输出只能作为 `skill_generated_evidence` 或 `external_recommendation`，仍要保留数据快照、来源字段、时间范围和人工确认状态。
- 不把 marketplace 做成第一版重点。第一版更重要的是把连接器、语义层、证据模型和复盘模板打通；Skill 目录可以先是内部 YAML/Markdown 规范，不需要先做 UI。

## 8. 第一版落地建议

在本项目路线中，TikTok Agentic Hub 参考案例应落到三个具体动作：

1. 在 Connector Layer 增加 `MCP / Agentic Skill Connector`，并明确它排在 Official API、SaaS API、Browser CDP、Manual Import 之间的关系：它可以调用外部 workflow，但不能绕过事实取数和证据归档。
2. 在 Evidence Model 中预留 `source_type = agentic_skill`，字段至少包含 `provider`、`skill_name`、`skill_version`、`invoked_by`、`input_snapshot_id`、`output_snapshot_id`、`permission_scope`、`human_approval_required`、`confidence_policy`。
3. 在 review workflows 中把 AI Skill 输出当成一个证据来源类别，明确哪些建议可以自动进入任务草稿，哪些必须由老板、投手、店长或达人 BD 人工确认。

这样处理后，本项目不会变成“另一个广告自动化工具”，而是形成更清晰的经营复盘定位：平台和 SaaS 负责执行，本项目负责把事实、AI 结论和人工判断组织成可审计的复盘与行动链路。
