# 第三方电商内容与 AI 公司进展整理

更新时间：2026-06-13  
目的：梳理前面提到的第三方公司近两年进展，判断哪些方向是真风口，哪些方向更适合作为开源项目切入。

## 总体判断

第三方电商内容工具确实是 2024-2026 的创业热点，但热点不是“内容生成器”单点，而是三条线叠加：

1. **Creator commerce / 达人营销基础设施**：品牌把达人从“PR 曝光”转成可衡量的销售渠道，ShopMy、Agentio、AhaCreator、A创、Wavith 都在这里。
2. **Commerce AI agent / 商家经营智能体**：客服、销售、经营诊断、自动营销变成 agent，qeen.ai、Siena、Gorgias、Shopify Sidekick 是代表。
3. **AI workflow / model routing 底座**：Dify、n8n、OpenRouter、Together、Replicate 证明“模型 + 工作流 + 插件生态”本身也有强资本叙事。

对本项目最有启发的是：不要只做 SaaS 界面，而要做“电商经营模型服务层 + 工作流”。界面只是入口，真正可复用的是达人匹配模型、建联模型、投放诊断模型、经营沙盘模型、内容优化模型。

## 1. Commerce AI Agent

| 公司 | 最新进展 | 做什么 | 启发 |
| --- | --- | --- | --- |
| qeen.ai | 2025 年获 1000 万美元种子轮，Prosus Ventures 领投，总融资约 1200 万美元。定位为中东电商 agentic AI 平台。 | 面向电商商家的 autonomous AI agents，覆盖内容生成、营销、会话销售等。 | 垂直电商 agent 可以融资，但必须绑定明确的增长结果，不是泛聊天机器人。 |
| Siena AI | 2023 年获 470 万美元融资；官网已从客服机器人扩展为 commerce CX agents，包含客服、购物、社媒、QA、VoC。 | 用 AI agent 处理电商客户体验，强调“有同理心”的品牌化回复和跨渠道。 | 客服 agent 正在从“省人力”升级为“销售转化 + 客户洞察”。 |
| Gorgias | 2024 年获 2900 万美元 Series C-2；当前官网主打“Helpdesk + AI Agent”，称覆盖大量 Shopify 品牌。 | Shopify/DTC 客服工作台，AI Agent 可处理订单、退款、地址修改、售前转化等。 | 成熟 SaaS 正在把 AI agent 做成已有工作流的一层能力。开源项目不要硬碰客服全栈，适合做模型/评测/私有化插件。 |
| Shopify Sidekick / Agentic Commerce | Shopify 官方推出 Sidekick、Magic，并在开发者文档中推进 agentic commerce、Universal Cart 等能力。 | 平台原生 AI 助手与面向 AI agent 的商品目录/购物车/结账能力。 | 平台正在收回“经营助手”入口；第三方机会要放在跨平台和垂直模型上。 |

## 2. 达人建联与 Creator Commerce

| 公司 | 最新进展 | 做什么 | 启发 |
| --- | --- | --- | --- |
| ShopMy | 2025 年 1 月宣布 7750 万美元 Series B，Bessemer 与 Bain Capital Ventures 领投。 | Creator marketing + affiliate commerce，把达人推荐变成可衡量的销售渠道。 | “达人即效果广告渠道”是明确风口，核心壁垒是创作者网络、转化归因、品牌预算。 |
| Agentio | 2025 年 11 月宣布 4000 万美元 Series B，总融资 5600 万美元，估值 3.4 亿美元。 | AI-native creator-led advertising platform，最初偏 YouTube，继续扩到 Meta/Reels 等。 | 达人营销正在广告化、自动化、平台化，不只是 CRM。 |
| Manychat | 2025 年获 1.4 亿美元增长资金，总融资 1.633 亿美元。 | 社媒与消息平台自动化，覆盖 Instagram、WhatsApp、Messenger 等。 | 私信/评论/DM 自动化是强需求，但平台权限和合规是大约束。 |
| Wavith | 2026 官网显示定位为“AI 驱动的达人建联工作台”，有 Edge/Chromium 扩展，强调 AI 找达人、私信触达、候选池、A/B 模板、回复统计。 | 面向抖音语境的浏览器侧达人建联工作台。 | 最接近本项目的轻量切入形态：浏览器插件 + 云端候选池 + AI 建联。 |
| AhaCreator | 官网定位 AI-powered influencer marketing platform，强调全球创作者合作；公开页面显示与飞书、蓝色光标等合作案例。中文媒体称覆盖多国、多平台达人资源。 | 海外达人营销 AI agent / 双边平台。 | 国内出海团队正在把“达人营销工具”升级成“AI 员工 + 全球达人网络”。 |
| A创 AutoChuang | 官网称 TikTok 官方首推 AI 自动化达人营销 Agent，覆盖找达人、批量建联、履约跟进、资产管理、数据复盘。 | TikTok Shop 达人营销自动化工具。 | TikTok Shop 出海达人运营是非常具体的付费场景；官方 API/ISV 关系会成为壁垒。 |
| CreatorIQ / GRIN / Aspire / Upfluence / Modash | 老牌 influencer marketing SaaS，CreatorIQ 强企业治理与品牌安全，GRIN 2026 推自助访问，Aspire 强 ecommerce creator/affiliate 工作流。 | 企业级达人营销管理、发现、履约、付款、报告。 | 这些产品证明需求成熟，但也说明通用 SaaS 已拥挤；新项目应走 AI-native、跨平台、开源私有化或垂直类目。 |

## 3. AI 内容与 UGC 广告

| 公司 | 最新进展 | 做什么 | 启发 |
| --- | --- | --- | --- |
| Creatify | 2025 年宣布 1550 万美元 Series A，总融资约 2300 万美元，并推出 AI ad agent / AdMax。 | 从商品 URL 生成视频广告、变体测试、广告策略建议。 | “生成素材”正在升级为“生成 + 测试 + 优化”的闭环。 |
| Arcads | 2025 年 12 月宣布 1600 万美元种子轮，定位高转化 AI marketing videos。 | AI UGC 视频广告，面向营销团队批量生成真人风格素材。 | 视频广告生成非常热，但壁垒容易被模型平台压低，必须接投放数据和迭代闭环。 |
| HeyGen | 2024 年宣布 6000 万美元 Series A，估值超 5 亿美元；主打 AI 视频、avatar、翻译、企业视频。 | AI 数字人和视频生成。 | 更像底层创意供应商，适合作为内容模型供应方，不适合本项目正面竞争。 |
| Captions | 2024 年 6000 万美元 Series C，总融资超 1 亿美元，估值约 5 亿美元。 | AI 视频编辑、字幕、翻译、AI actor。 | 创作者/营销视频编辑赛道融资强，但和电商经营模型之间需要靠广告效果数据连接。 |

## 4. Social Commerce / Live Shopping

| 公司 | 最新进展 | 做什么 | 启发 |
| --- | --- | --- | --- |
| Whatnot | 2025 年 1 月获 2.65 亿美元 Series E，估值约 49.7 亿美元；2025 年 10 月又获 2.25 亿美元 Series F，估值约 115 亿美元。 | 西方直播购物平台，起家于收藏品，扩展到更多类目。 | 社交/直播电商如果跑通网络效应，资本强烈买单，但它是平台型机会，不适合开源工具直接复制。 |
| Flip | 2025 年推出最高 1 亿美元创作者股权激励；但 2025 年后续报道显示其关停，曾估值超 10 亿美元。 | TikTok-like 社交购物/评论平台。 | 反例很重要：补贴和创作者激励不能替代留存、交易效率和平台网络效应。 |

## 5. AI Workflow / Model Platform

| 公司 | 最新进展 | 做什么 | 启发 |
| --- | --- | --- | --- |
| Dify | 2026 年 3 月宣布 3000 万美元 Series Pre-A，定位开源 agentic workflow / LLM app 平台。 | RAG、workflow、agent、模型管理、可观测性。 | 开源 + 企业版路径可行；本项目可借鉴“workflow/skill 市场”而不是重做通用 Dify。 |
| n8n | 2025 年 10 月宣布 1.8 亿美元 Series C，总融资 2.4 亿美元，估值 25 亿美元。 | 工作流自动化与 AI orchestration。 | 自动化平台已成为 AI agent 落地的基础设施；电商项目要做垂直节点和模板，而不是通用自动化。 |
| Flowise | YC 背书的开源低代码 GenAI 开发平台，主打可视化构建 agents 和 LLM workflows。 | 低代码 agent builder。 | 社区强，但安全与部署治理会是企业痛点；电商私有化要把权限、审计、密钥隔离做好。 |
| OpenRouter | 2026 年 5/6 月宣布 1.13 亿美元 Series B，CapitalG 领投，模型路由/API marketplace 方向升温。 | 一个 API 调用多模型，做路由、计费、模型选择。 | “Model as a Service”基础层已经有巨头和独角兽；本项目应做 commerce model layer，不做通用模型超市。 |
| Together AI | 2025 年 2 月宣布 3.05 亿美元 Series B，估值 33 亿美元，主打 open-source model inference/cloud。 | 模型推理、训练、GPU/AI cloud。 | 算力层资本密集，和本项目不是同一战场。 |
| Replicate | 2024 年公开报道显示获 4000 万美元 Series B；官网强调一行 API 运行/微调/部署模型。 | 模型运行和部署 API。 | 可作为底层供应商；本项目的差异应在电商决策模型和业务数据结构。 |

## 6. 中国电商/跨境 SaaS 参考

| 公司 | 最新进展 | 做什么 | 启发 |
| --- | --- | --- | --- |
| 聚水潭 | 2025 年 10 月在港交所上市，股票代码 6687.HK；此前多次递表，市场份额领先。 | 中国电商 SaaS ERP，覆盖订单、仓储、库存、发货等核心运营。 | ERP 是成熟红海，不适合开源项目从零挑战；可作为数据源/连接对象。 |
| 店小秘 | 官网称 180 万+ 跨境卖家使用，覆盖 70+ 平台，并有赛狐、BigSeller、17TRACK 等产品矩阵。 | 跨境 ERP，多平台刊登、订单、仓储、客服、财务。 | 轻量免费入口 + 多平台覆盖很强；开源项目要避开基础 ERP，做 AI 经营模型。 |
| 领星 ERP | 官网动态称 2025 跨境 SaaS 报告中市场占有率第一，并发布 TMS 物流管理系统；历史上完成 B/C 轮融资。 | 亚马逊/跨境精细化运营 ERP，财务、广告、供应链、物流。 | 跨境卖家已经为精细化运营付费，AI 模型服务可以作为 ERP 之上的智能层。 |

## 7. 方向判断

### 真风口

- Creator-led advertising：ShopMy、Agentio、AhaCreator、A创都说明达人营销正在广告化。
- Commerce AI agent：qeen.ai、Siena、Gorgias、Shopify 说明 AI agent 已从客服走向销售和经营。
- Workflow/model infrastructure：Dify、n8n、OpenRouter 说明“模型 + 工作流 + 插件”会成为新基础设施。

### 容易泡沫化

- 纯 AI 素材生成：Creatify、Arcads、HeyGen、Captions 都很强，但如果没有投放和转化闭环，容易卷成模板/价格战。
- 纯社交购物平台：Whatnot 是成功样本，Flip 是失败样本。平台型网络效应很难靠工具项目复刻。
- 自动群发/自动建联：需求强，但平台风控和账号安全风险高，必须 human-in-the-loop。

### 最适合本项目的切入

1. 达人建联模型：达人画像、匹配度、合作策略、话术生成、跟进状态。
2. 经营沙盘模型：GMV/利润/库存/广告/佣金的情景模拟。
3. 投放体检模型：不自动执行，先做异常诊断、预算建议、人工审批。
4. Skill/plugin 生态：平台适配器、模型包、模板、评分规则都可社区贡献。

## 8. 来源

- qeen.ai seed round: https://techcrunch.com/2025/02/04/google-and-deepmind-alums-raises-10m-for-qee/
- Siena AI: https://www.siena.cx/
- Siena AI seed: https://techcrunch.com/2023/11/16/siena-ai-4-7m-ai-customer-service-agent/
- Gorgias: https://www.gorgias.com/
- Gorgias AI Agent docs: https://docs.gorgias.com/en-US/ai-agent-explained-497772
- Gorgias funding: https://www.cmswire.com/the-wire/gorgias-raises-29m-in-new-funding-to-lead-the-new-era-of-ai-powered-customer-experience-for-ecommerce/
- Shopify agentic commerce docs: https://shopify.dev/docs/agents
- Shopify Sidekick: https://www.shopify.com/sidekick
- ShopMy Series B: https://shopmy.us/blog/post/shopmy-raises-%2477.5m-to-pioneer-performance-first-approach
- Agentio Series B: https://www.agentio.com/blog/agentio-series-b
- Manychat funding: https://manychat.com/blog/manychat-raises-140m/
- Wavith: https://wavith.thiflow.com/
- AhaCreator: https://www.ahacreator.com/
- A创 AutoChuang: https://www.autochuang.com/
- Creatify Series A: https://creatify.ai/blog/announcing-our-15-5m-series-a-a-new-chapter-for-creatify
- Arcads seed: https://www.arcads.ai/blog/arcads-raises-16m-seed
- HeyGen Series A: https://www.heygen.com/blog/announcing-our-series-a
- Captions Series C: https://captions.ai/blog/captions-announces-series-c-to-invest-usd100m-in-ai-video-research-in-new-york
- Whatnot Series E: https://techcrunch.com/2025/01/08/livestream-shopping-app-whatnot-raises-265m-pinning-valuation-at-nearly-5b/
- Whatnot Series F: https://news.crunchbase.com/venture/ecommerce-unicorn-whatnot-raises-seriesf/
- Flip creator fund: https://techcrunch.com/2025/01/24/flip-launches-a-creator-fund-that-grants-up-to-100m-of-equity/
- Dify funding: https://dify.ai/blog/dify-raises-30m-tomorrow-s-organizations-will-be-built-by-people-and-agents
- n8n Series C: https://blog.n8n.io/series-c/
- Flowise: https://flowiseai.com/
- OpenRouter Series B: https://openrouter.ai/blog/series-b/
- Together AI Series B: https://www.together.ai/blog/together-ai-announcing-305m-series-b
- Replicate: https://replicate.com/home
- 聚水潭上市: https://www.cicc.com/news/details311_134605.html
- 店小秘: https://www.dianxiaomi.com/
- 领星: https://www.lingxing.com/news
