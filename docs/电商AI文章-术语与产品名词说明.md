# 电商 AI 文章：术语与产品名词说明

整理时间：2026-06-21

这份文档是给《电商 AI Agent 不严肃讨论》配套用的术语说明。它不追求百科全书式完整，而是解释文章里容易卡住读者的概念：这个词是什么意思，它为什么出现在电商 AI 讨论里，以及相关产品或官方页面在哪里。

---

## 一、核心概念

| 名词 | 简明定义 | 在文章里的含义 |
| --- | --- | --- |
| AI Agent | 能围绕目标调用工具、读取上下文、执行多步任务的 AI 系统。它不只是回答问题，还要能把任务拆成步骤。 | 文中说的电商 Agent，不是泛聊天机器人，而是能理解订单、商品、库存、广告、达人和客服上下文的经营助手。 |
| Commerce Agent | 面向电商场景的 AI Agent，通常接入店铺、订单、商品目录、客服、广告或营销工具。 | 重点不是“会聊天”，而是能在购物、售后、转化和经营决策之间做判断。 |
| SaaS | Software as a Service，软件即服务。用户通过浏览器或客户端使用云端软件，按订阅或用量付费。 | 文中反复提醒“不要先做 SaaS”，意思不是不要界面，而是不要从页面和功能模块开始幻想产品壁垒。 |
| Commerce Operating Models | 电商经营模型。把商家日常经营里的判断逻辑沉淀成可复用的模型、规则、口径和工作流。 | 这是文章的核心概念。达人怎么选、预算怎么调、内容怎么测、利润怎么拆，都属于经营模型。 |
| Commerce Model as a Service | 电商经营模型服务。把上述经营模型做成可调用服务，供 SaaS、插件、工作流或本地系统调用。 | 不是做 OpenRouter 那种通用模型 API，而是做“懂电商业务口径”的模型层。 |
| Model Layer | 模型层。位于底层大模型和上层应用界面之间，负责把业务输入转成判断、建议、风险和解释。 | 文中说“模型才是骨头”，指的就是这一层，而不是页面本身。 |
| Workflow | 工作流。由多个步骤组成的任务链，比如导入数据、清洗字段、打分、生成话术、人工确认、记录结果。 | 电商 Agent 不应只是一问一答，它需要 workflow 才能进入真实运营。 |
| Skill / Model Pack | 可复用的小能力包。可以是一套规则、一组 prompt、一个数据转换器、一个诊断模型或一个平台适配器。 | 开源项目可以把“小红书达人评分”“TikTok Shop 建联话术”“投放异常诊断”等做成 skill。 |
| Human-in-the-loop | 人在回路中。AI 给出建议或草稿，但关键动作需要人工确认。 | 用于控制自动群发、自动投放、客服高风险回复等场景，降低平台风控和经营风险。 |
| Model Infrastructure | 模型基础设施。提供模型调用、推理、路由、部署和计费能力的平台。 | OpenRouter、Together、Replicate 属于这一层。文章认为电商项目不该正面卷这一层。 |
| Agentic Workflow | 带有 Agent 能力的工作流。流程不只是固定节点，还能根据上下文选择工具或路径。 | Dify、n8n 这类产品代表了这个方向。电商项目可以借鉴它们的编排方式。 |

---

## 二、电商经营和广告指标

| 名词 | 说明 | 为什么重要 |
| --- | --- | --- |
| GMV | Gross Merchandise Volume，商品交易总额。通常表示一定时间内成交金额，但不同平台是否扣除退款、取消订单，口径可能不同。 | GMV 是电商经营最常见指标，但不能只看总额，要拆成流量、转化率、客单价等因素。 |
| 流量 | 进入商品页、店铺、直播间或广告落地页的用户访问量。 | GMV 下降时，要先判断是流量少了，还是流量质量变差了。 |
| 转化率 / CVR | Conversion Rate，转化率。常见算法是订单数或成交人数除以访问人数或点击人数。 | CVR 变化通常对应商品页、价格、评价、库存、客服承接或流量质量问题。 |
| CTR | Click-through Rate，点击率。广告或内容曝光后产生点击的比例。 | CTR 下降常常说明素材、标题、首帧、商品吸引力或人群匹配出了问题。 |
| ROAS | Return on Ad Spend，广告投入产出比。通常是广告带来的收入除以广告花费。 | ROAS 是投放复盘的关键指标，但不能脱离毛利、退款、库存和佣金看。 |
| 客单价 | 每笔订单平均金额，常见算法是销售额除以订单数。 | GMV 可以由客单价拉动，也可能由低价促销拉动；两者对利润含义不同。 |
| 毛利 / 毛利率 | 收入扣除商品成本后的利润，以及它占收入的比例。 | 平台广告建议可能看起来能拉 GMV，但如果毛利不够，增长反而可能亏钱。 |
| 库存天数 | 当前库存除以日均销量，估算还能卖几天。 | 如果库存只能支撑 3 天，盲目加预算可能导致断货和投放浪费。 |
| 归因 | 把成交、点击或转化分配给某个广告、渠道、达人或内容的规则。 | 达人营销、广告投放和内容种草都绕不开归因。不同平台口径不同，容易互相打架。 |
| 素材疲劳 | 同一广告素材被目标人群看多后，点击率、转化率或互动表现下降。 | AI 内容生成很多，但真正有价值的是判断素材什么时候失效，以及下一轮怎么改。 |

---

## 三、达人和内容电商名词

| 名词 | 说明 | 在文章里的含义 |
| --- | --- | --- |
| Creator Commerce | 创作者电商。通过达人、内容、推荐链接、佣金和社交平台影响购买决策的商业模式。 | 文章认为这是最近两年电商 AI 热潮的重要来源之一。 |
| Creator Advertising | 创作者广告。把达人内容当作一种可购买、可投放、可衡量的广告库存。 | Agentio 的叙事更接近这个方向：达人不是通讯录，而是广告库存。 |
| Influencer CRM | 达人关系管理系统。用于管理达人资料、沟通、合作状态、寄样、报价、合同和复盘。 | 传统 influencer CRM 更重管理；新一代产品会把 AI 和效果归因加进去。 |
| Creator Network | 创作者网络。平台或产品积累的一组创作者供给，可以用于品牌合作、推广和分发。 | ShopMy 这类公司的壁垒之一在于 creator network，而开源项目早期很难复制。 |
| Creator Ad Network | 创作者广告网络。把创作者内容资源包装成广告库存，供品牌规模化购买。 | 这是 Agentio 一类公司可能走向的方向。 |
| Affiliate Commerce | 联盟/分销电商。创作者或渠道通过专属链接、折扣码、佣金机制推动销售。 | ShopMy 等产品会把创作者推荐和销售归因绑定起来。 |
| CPS | Cost Per Sale，按销售付费。达人或渠道按成交结果拿佣金。 | 电商达人合作里常见的佣金模式。 |
| UGC | User-generated Content，用户生成内容。广告语境里常指看起来像真实用户分享的素材。 | AI UGC 视频工具试图规模化生产“真人分享感”的广告素材。 |
| AI UGC | 用 AI 生成或辅助生产的 UGC 风格素材。 | Creatify、Arcads 等产品会靠近这个方向。核心问题不是生成，而是生成后的投放效果。 |

---

## 四、产品和平台名词

### 4.1 达人、内容和 Creator Commerce

| 产品/公司 | 产品介绍 | 产品页 |
| --- | --- | --- |
| Wavith | AI 驱动的达人建联工作台。公开产品页强调从找达人、候选池、私信文案到跟进回复的运营链路，支持浏览器扩展形态，主要价值在把达人建联这种高频人工动作流程化。 | https://wavith.thiflow.com/ |
| ShopMy | Creator marketing / affiliate commerce 平台，连接品牌与创作者，通过商品推荐、佣金和销售结果来衡量创作者合作。文章里用它说明“达人推荐正在效果广告化”。 | https://shopmy.us/ |
| Agentio | AI-native creator advertising platform。公开页面强调自动化 Creator advertising，覆盖 YouTube 和 Instagram/Meta 等渠道，把达人合作讲成更接近广告系统的东西。 | https://www.agentio.com/ |
| AhaCreator | 面向全球创作者合作的 AI influencer marketing 平台。公开 overview 页面把流程拆成创建 campaign、influencer matching、outreach & pricing、confirming influencers、producing content、tracking results，说明它不是单纯“找达人”，而是在把达人营销做成可计划、可审批、可追踪的运营链路。 | https://www.ahacreator.com/resources/aha-overview?aha_source=nextjs-website&first_utm_source=Unknown&first_utm_medium=Unknown&first_utm_campaign=Unknown |
| A创 AutoChuang | 面向 TikTok Shop 等跨境场景的达人营销自动化工具，重点在找达人、建联、履约和数据复盘。 | https://www.autochuang.com/ |
| CreatorIQ | 企业级 influencer marketing 平台，面向大品牌提供创作者发现、治理、品牌安全、活动管理和报告。 | https://www.creatoriq.com/ |
| GRIN | Creator management platform，偏品牌自有 creator program 管理，覆盖发现、招募、履约、支付、报告等环节。 | https://grin.co/ |
| Aspire | Creator commerce / influencer marketing 平台，帮助品牌做创作者发现、合作管理、内容和 affiliate 计划。 | https://www.aspire.io/ |
| Modash | Creator discovery 和 influencer analytics 工具，常用于搜索、筛选和分析创作者。 | https://www.modash.io/ |

AhaCreator 的资源页还值得单独解释一下。它把公开资料分成 Overview、101、Insights、Product & Platform、FAQ 和 Calculators，其中预算计算器会估算 creator volume、team capacity 和 annual team cost。这个结构说明它想解决的是达人营销的执行系统问题：预算怎么估、周期怎么排、达人为什么被拒、履约为什么延期、AI 怎么辅助匹配和治理。文章里把它放在 Wavith、ShopMy、Agentio 之间，就是因为它既不像轻量建联插件那样只切一个动作，也不像成熟 creator ad network 那样已经拥有完整广告库存，而是更强调从匹配到履约的流程化。

### 4.2 客服、购物体验和 Commerce Agent

| 产品/公司 | 产品介绍 | 产品页 |
| --- | --- | --- |
| qeen.ai | 面向电商的 AI agents 公司，公开报道中强调帮助电商商家做内容、营销和销售自动化。文章里用它作为 Commerce Agent 融资样本。 | https://www.qeen.ai/ |
| Siena AI | 面向 commerce 的 AI customer experience agents，强调品牌语气、自动化客服和个性化购物支持。 | https://www.siena.cx/ |
| Gorgias | Shopify/DTC 生态常见的客服与 conversational AI 平台，覆盖 helpdesk、AI Agent、Chat、FAQ 和电商工具集成。文章里用它说明客服不只是客服，而是销售和客户体验入口。 | https://www.gorgias.com/ |
| Shopify Sidekick | Shopify 官方 AI 助手，帮助商家围绕店铺运营、内容、数据和操作获得建议或执行辅助。 | https://www.shopify.com/sidekick |
| Shopify Magic | Shopify 的 AI 能力集合，用于生成文本、商品描述、图片和其他商家运营内容。 | https://www.shopify.com/magic |
| Shopify Collabs | Shopify 的 creator / affiliate 合作工具，用于品牌和创作者合作、推荐商品和佣金管理。 | https://www.shopify.com/collabs |
| Shopify Inbox | Shopify 官方聊天工具，用于在线商店客户对话和售前售后沟通。 | https://www.shopify.com/inbox |

### 4.3 内容生成和广告素材

| 产品/公司 | 产品介绍 | 产品页 |
| --- | --- | --- |
| Creatify | AI ad generator，可从商品或 URL 生成广告图片/视频和广告变体。文章里用它说明内容生成正在走向广告闭环。 | https://creatify.ai/ |
| Arcads | AI video ads / AI UGC 广告视频工具，面向营销团队批量生成高转化视频素材。 | https://www.arcads.ai/ |
| HeyGen | AI 视频和数字人平台，提供 avatar、视频翻译、口型同步等能力。对电商来说更像内容生产基础能力。 | https://www.heygen.com/ |
| Captions | AI 视频创作和编辑工具，覆盖字幕、剪辑、AI actor、翻译等创作者工作流。 | https://www.captions.ai/ |

### 4.4 Workflow 和模型基础设施

| 产品/公司 | 产品介绍 | 产品页 |
| --- | --- | --- |
| Dify | 开源 agentic workflow / LLM app 平台，支持 agent、RAG、workflow、模型管理和应用发布。文章里用它说明垂直产品可以把能力拆成 workflow 和 skill。 | https://dify.ai/ |
| n8n | AI workflow automation platform，结合自动化流程和 AI 节点，适合把多个工具/API 串成任务链。 | https://n8n.io/ |
| Flowise | 开源低代码 LLM app / agent builder，用可视化方式构建聊天流、工具调用和 LLM workflow。 | https://flowiseai.com/ |
| OpenRouter | 模型路由和模型调用平台，一个统一接口调用多个 LLM。文章里用它说明“通用 Model as a Service”已经是基础设施战场。 | https://openrouter.ai/ |
| Together AI | 面向开源模型训练、推理和部署的 AI cloud / inference 平台。 | https://www.together.ai/ |
| Replicate | 通过 API 运行、部署和微调模型的平台，覆盖图像、视频、语言等模型。 | https://replicate.com/ |

### 4.5 Meta / Google 广告和购物产品

| 产品/能力 | 产品介绍 | 产品页 |
| --- | --- | --- |
| Meta Advantage+ catalog ads | Meta 的目录广告自动化能力，根据用户兴趣、意图和行为，从商品目录中展示更相关的商品。适用于电商商品推荐和动态广告。 | https://www.facebook.com/business/help/397103717129942 |
| Meta Advantage+ sales campaigns | Meta 的销售目标自动化广告系列，把更多预算分配、受众和投放优化交给系统，帮助广告主优化销售结果。 | https://www.facebook.com/business/help/1362234537597370 |
| Meta Business Messaging | Meta 生态里的商家消息能力，通常涉及 WhatsApp、Messenger、Instagram DM 等入口，用于咨询、售前、售后和转化承接。 | https://www.facebook.com/business/business-messaging |
| Reels | Meta 的短视频内容形态，存在于 Instagram 和 Facebook。对电商来说，它既是内容种草入口，也是广告素材和 creator 内容分发入口。 | https://www.facebook.com/business/marketing/reels |
| Google Performance Max | Google Ads 的自动化广告系列类型，把 Search、YouTube、Display、Discover、Gmail、Maps 等库存放进一个 campaign，由系统做渠道和素材组合优化。 | https://ads.google.com/home/campaigns/performance-max/ |
| Google AI Max for Search | Google 搜索广告的 AI 增强能力，围绕 query 匹配、广告文案和落地页相关性提升搜索广告覆盖与表现。 | https://blog.google/products/ads-commerce/google-ai-max-for-search-campaigns/ |
| Google Merchant Center | Google 的商品数据管理中心，商家把商品 feed、价格、库存、图片等信息提交给 Google Shopping 和广告系统。 | https://www.google.com/retail/solutions/merchant-center/ |
| Google Product Studio | Google 面向商家的 AI 商品图片工具，可生成或编辑商品图、生活方式图等素材。 | https://www.google.com/retail/solutions/product-studio/ |
| Google Asset Studio | Google Ads 的创意资产生成与编辑工具，用 Google AI 帮广告主生成和调整广告素材。 | https://blog.google/products/ads-commerce/generate-creative-assets-google-ai-asset-studio/ |

### 4.6 电商平台和平台原生工具

| 平台/工具 | 产品介绍 | 产品页 |
| --- | --- | --- |
| TikTok Shop | TikTok 的电商平台，连接短视频/直播内容、商品橱窗、达人联盟和交易。 | https://seller.tiktokglobalshop.com/ |
| Amazon Seller Central | Amazon 卖家中心，卖家管理商品、订单、库存、广告入口和经营数据的主要后台。 | https://sell.amazon.com/tools/seller-central |
| Amazon Ads | Amazon 的广告平台，覆盖 Sponsored Products、Sponsored Brands、DSP 等广告产品。 | https://advertising.amazon.com/ |
| Amazon Selling Partner Appstore | Amazon 面向卖家的第三方应用市场，卖家可寻找库存、定价、广告、分析等工具。 | https://sellingpartnerappstore.amazon.com/ |
| Amazon Project Amelia | Amazon 面向卖家的生成式 AI 助手方向，用于帮助卖家回答经营问题和发现业务机会。 | https://sell.amazon.com/blog/project-amelia |
| 阿里妈妈 / 万相台 | 淘宝/天猫生态的营销投放与经营平台，服务商家广告投放、流量经营、商品经营和营销增长。放在文章里看，它代表的是“平台原生 AI 经营系统”：平台把商品、人群、创意、预算和交易结果放在自己的闭环里优化。 | https://www.alimama.com/ |
| 抖音电商罗盘 | 抖音电商的数据分析和经营洞察工具，用于商家查看直播、短视频、商品和交易表现。 | https://school.jinritemai.com/ |
| 巨量千川 | 抖音电商的广告投放平台，服务商品广告、直播间推广和短视频投放。 | https://qianchuan.jinritemai.com/ |
| 小红书聚光 | 小红书商业广告投放平台，支持品牌和商家的站内营销投放。 | https://ad.xiaohongshu.com/ |
| 小红书蒲公英 | 小红书品牌合作平台，连接品牌和创作者，用于内容种草和达人合作。 | https://pgy.xiaohongshu.com/ |

### 4.7 阿里妈妈 / AI 万相术语

| 名词 | 简明定义 | 相关页面 |
| --- | --- | --- |
| 万相台无界 | 阿里妈妈面向淘宝/天猫商家的智能营销与经营产品形态。文章里讨论它，是因为它说明平台方正在把广告后台升级成更完整的经营系统，而不是只做出价和预算工具。 | https://www.alimama.com/ |
| AI 万相 | 阿里妈妈产品全景资料里对智能经营能力的整体称呼，可理解为由多个 Agent 协同的经营智能体引擎。它把商家意图、商品理解、创意生产和投放执行串在一起。 | https://www.alimama.com/index.htm#!/marketing-insight/article-detail?id=6a325a66233eff195bfa0cb1&pkey=insight&skey=industry |
| 万相智识 | 意图识别 Agent。资料中强调从“理解关键词”升级到“理解意图”，结合 AI 搜索行为和电商行为数据，捕捉消费者问题背后的真实需求和潜在需求。 | https://www.alimama.com/index.htm#!/marketing-insight/article-detail?id=6a325a66233eff195bfa0cb1&pkey=insight&skey=industry |
| 万相智品 | 商品理解 Agent。核心是解析商品属性、场景适配力和人群匹配度，把商品翻译成消费者意图能匹配的表达，让同一商品在不同场景里呈现不同卖点。 | https://www.alimama.com/index.htm#!/marketing-insight/article-detail?id=6a32510d00092313300421a0&pkey=insight&skey=industry |
| 万相智造 | 创意生成 Agent。偏文案、视觉、脚本和广告素材生产，目标是批量生成覆盖多场景、多卖点的创意内容。 | https://www.alimama.com/ |
| 万相智投 | 投放优化 Agent。偏预算分配、策略调优、优惠券触发和计划优化，强调把“意图到交易”的最后一段自动化。 | https://www.alimama.com/ |

这几个名词容易被误读成普通广告产品模块。更准确的读法是：万相智识负责理解人和需求，万相智品负责理解货，万相智造负责生成表达，万相智投负责执行和优化。它们合在一起，才是平台原生 AI 经营系统的雏形。这里的定义来自阿里妈妈公开页面、你提供的阿里妈妈产品全景 PDF 资料和万相台相关营销洞察入口；由于阿里妈妈营销洞察链接采用 hash 路由，静态抓取时不能直接拿到完整正文，所以涉及官方文章细节时应保留来源边界。

---

## 五、文章里最容易误读的几组关系

### 1. AI Agent 和 SaaS 不是同一层

SaaS 是交付方式和产品形态，AI Agent 是能力形态。一个 SaaS 可以内置 Agent，一个 Agent 也可以不以 SaaS 页面出现，而是作为插件、API、工作流节点或后台服务存在。文章反对的是“一上来做大而全 SaaS”，不是反对做产品界面。

### 2. Model as a Service 有两种含义

通用 Model as a Service 指 OpenRouter、Together、Replicate 这类模型调用、推理、路由和部署基础设施。文章里的 Commerce Model as a Service 指电商经营模型服务，即达人匹配、投放诊断、经营沙盘、客服转化等业务判断模型。前者解决“调用哪个模型”，后者解决“业务上该怎么判断”。

### 3. 达人建联不是自动群发

达人建联的价值不是把 10000 条私信自动发出去，而是把“谁值得联系、怎么联系、什么时候跟进、合作后怎么复盘”变成可解释流程。自动群发容易触发平台风控，也会伤害品牌形象。

### 4. 内容生成不是内容经营

AI 可以更便宜地生成图片、视频、脚本和广告变体，但内容经营关心的是素材上线后的表现：CTR、CVR、ROAS、评论质量、达人匹配、受众反馈和生命周期。只生成内容，不做复盘和投放闭环，长期壁垒会很薄。

### 5. 平台自动化不等于商家整体最优

Meta、Google、Amazon、抖音、小红书等平台会优化自己生态内的广告和交易目标，但商家的整体目标通常还包括毛利、库存、现金流、达人佣金、退款率和跨平台预算。第三方经营模型层的机会，就在于把平台建议放回商家自己的整体利润模型里重新解释。
