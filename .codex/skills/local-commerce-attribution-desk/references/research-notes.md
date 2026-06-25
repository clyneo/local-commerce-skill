# 公开资料与写法依据

本文件用于给本地生活经营技能补背景，不替代平台后台、合同、官方规则或商家自己的原始数据。使用时必须区分四类材料：

| 类型 | 能用来做什么 | 不能做什么 |
| --- | --- | --- |
| 平台/帮助中心 | 确认平台能力、可导出的数据层级、常见指标口径 | 不能推断商家个案一定可见同样字段 |
| 行业报告/媒体 | 理解平台角色、商家经营链路、闭环和非闭环差异 | 不能当作投放规则或结算规则 |
| 运营社区/知乎/代理商文章 | 提炼一线痛点、表格字段、日常工作流 | 不能当作官方承诺 |
| 本 skill 推断 | 形成分析框架、异常阈值、行动建议 | 必须标注“推断/待验证” |

## 参考 skill 写法

参考仓库：

- [acheAIsuiyimen/ache-chaijie-skill](https://github.com/acheAIsuiyimen/ache-chaijie-skill)
- [liangdabiao/amazon-sorftime-research-MCP-skill](https://github.com/liangdabiao/amazon-sorftime-research-MCP-skill)
- [hikari0511/awesome-amazon-ec-skills](https://github.com/hikari0511/awesome-amazon-ec-skills)

可借鉴点：

- 一个仓库承载多个独立 skill，每个 skill 只解决一个经营场景。
- `SKILL.md` 只写触发、边界、最小流程和完成检查；细节沉到 `references/`。
- 脚本放在 `assets/scripts/`，示例表放在 `references/examples/`。
- reference 要包含字段口径、评分规则、输出契约、故障处理，而不是只写理念。
- 任何结论都要带证据等级；缺数据时输出“待补字段”，不能硬归因。

## 公开资料入口

### 抖音/巨量本地推

- [巨量引擎](https://www.oceanengine.com/)：抖音集团官方营销服务入口。
- [抖音来客](https://life.douyin.com/)：抖音生活服务商家经营平台，适合核对上品、经营、履约、营销、达人推广、商家直播等能力入口。
- [巨量本地推平台服务协议](https://lf3-cdn-tos.draftstatic.com/obj/ies-hotsoon-draft/local_ads/0ed94df8-b456-4a75-ac7d-75cd682d37fb.html)：可核对巨量本地推、抖音生活服务/抖音来客、撮合平台等定义。
- [抖音搜索就是本地生意线上突围的答案](https://cc.oceanengine.com/academy/article-detail/2da706e93347492fba8c61b394afdf44)：用于理解搜索、团购、本地推、到店核销之间的链路，不直接引用具体效果数做商家承诺。
- [巨量本地推「搜索广告」全新上线](https://ex.chinadaily.com.cn/exchange/partners/82/rss/channel/cn/columns/sz8srm/stories/WS65bc7310a31026469ab1737c.html)：用于确认本地推搜索广告作为独立搜索链路的公开说明。

### 小红书

- [小红书聚光](https://ad.xiaohongshu.com/)：官方营销平台入口，公开说明聚光覆盖产品种草、商品销量、客资收集、直播推广、抢占赛道等目标，并打通搜索和浏览场景。
- [小红书蒲公英](https://pgy.xiaohongshu.com/)：官方内容种草与直播合作平台入口。
- [聚光帮助中心 - 搜索工具说明](https://ad.xiaohongshu.com/help/docs?id=2767)：用于核对搜索工具、投放工具、盯盘助手等官方文档入口。
- [客资标注及线索管理工具使用说明](https://ad.xiaohongshu.com/help/docs?id=2685)：用于核对客资、线索管理、搜索工具等帮助中心入口。
- [品牌和商家 - 小红书蒲公英](https://pgy.xiaohongshu.com/role-introduce)：用于理解商家找博主做内容种草或商销转化合作的官方入口。

### 美团/大众点评

- [提升门店综合质量，玩转点金推广](https://collegewm.meituan.com/sg/post/detail?contentType=0&id=175)：美团外卖课堂资料，说明点金推广排序受出价与门店综合质量共同影响，综合质量与入店转化率、下单转化率、好评率、非异率等相关。
- [新版商家中心操作指引（下篇）](https://collegewm.meituan.com/sg/post/detail?contentType=0&id=209)：美团外卖课堂资料，说明经营分析、流量分析、营销分析、门店推广、点金推广等商家后台模块。
- [美团商家新闻：2025年商家改进](https://www.meituan.com/news/NN260206199002398)：用于理解商家在视觉、接待、经营分析等数字化能力上的痛点。

### 行业与社区观察

- [知乎搜索：本地生活 商家 归因 投流 美团 抖音 小红书](https://www.zhihu.com/search?type=content&q=%E6%9C%AC%E5%9C%B0%E7%94%9F%E6%B4%BB%20%E5%95%86%E5%AE%B6%20%E5%BD%92%E5%9B%A0%20%E6%8A%95%E6%B5%81%20%E7%BE%8E%E5%9B%A2%20%E6%8A%96%E9%9F%B3%20%E5%B0%8F%E7%BA%A2%E4%B9%A6)：用于找一线痛点，不作为官方规则。
- [抖音 VS 美团到店报告](https://pdf.dfcfw.com/pdf/H3_AP202302221583542649_1.pdf)：用于理解美团“搜索/找店心智”和抖音“内容/兴趣推荐心智”的差异。
- [如何从小红书、美团、大众点评吸引顾客](https://www.youzan.com/blog/articles/56047)：用于提炼“曝光 x 转化 x 复购”的门店增长框架。
- [小红书搜索广告投放实操类资料](https://zhuanlan.zhihu.com/p/707196687)：用于观察搜索广告的买词、笔记相关性和转化承接做法，只作为社区经验。

## 本 skill 的核心判断

非闭环本地生活归因不是找一个“唯一真相”，而是搭一条证据链：

1. 平台上报：平台后台导出的曝光、点击、搜索词、私信、团购支付、线索、核销、退款等。
2. 商家侧记录：电话、私信、企微、预约表、到店问源、前台备注、核销码、客户原话。
3. 时间与地域证据：用户所在城市/商圈、曝光或咨询时间、预约时间、到店时间、门店档期。
4. 内容与关键词证据：达人内容、广告素材、搜索词、客户口述关键词、评论区提问。
5. 推断层：当无法精确连接订单时，只能给概率和置信度，不能把平台上报和推断 GMV 直接相加。

## 常见一线痛点

- 商家要分别打开抖音来客/巨量本地推、小红书聚光/蒲公英、美团/点评后台，再手动汇总到 Excel。
- 用户经常在一个平台种草，在另一个平台搜索买券，最后线下到店核销。
- 小红书和抖音常贡献“搜索词、私信、咨询、心智”，美团/点评更常承接“找店、比价、下单、核销”。
- 前台问源质量决定 unknown 占比；如果只问“你从哪来的”，客户往往回答不稳定。
- 达人探店、搜索投放、团购券、电话咨询、私信预约之间有时间滞后，单日 ROI 容易误判。

## 使用原则

- 优先使用商家后台真实导出和门店手工表。
- 所有输出要拆成“确认归因、辅助归因、推断归因、未知”。
- 所有行动建议默认 human-in-the-loop，不能自动关停广告、自动调价、自动给达人承诺。
- 如果引用平台能力，必须说明“请以当前后台为准”，因为平台字段和产品入口会变化。
