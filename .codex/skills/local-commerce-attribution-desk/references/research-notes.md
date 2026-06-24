# 公开资料与参考写法

本文件只提供背景，不代替平台官方后台数据。使用时区分“官方能力/公开资料”“运营社区经验”“分析推断”。

## 参考 skill 写法

- 参考仓库：[acheAIsuiyimen/ache-chaijie-skill](https://github.com/acheAIsuiyimen/ache-chaijie-skill)
- 参考仓库：[liangdabiao/amazon-sorftime-research-MCP-skill](https://github.com/liangdabiao/amazon-sorftime-research-MCP-skill)
- 参考仓库：[hikari0511/awesome-amazon-ec-skills](https://github.com/hikari0511/awesome-amazon-ec-skills)
- 可借鉴点：一个仓库可以承载多个独立 skill；`SKILL.md` 负责触发、路由、边界和完成检查；细节拆到 `references/`；参考样例放到 `references/examples/`；本仓库约定把可运行脚本放到 `assets/scripts/`。
- 不照搬点：本 skill 面向经营归因，不默认生成 HTML 报告；默认 human-in-the-loop，不自动执行投放动作。

## 知乎/运营社区观察的使用方式

建议搜索：

- [知乎搜索：本地生活 商家 归因 投流 美团 抖音 小红书](https://www.zhihu.com/search?type=content&q=%E6%9C%AC%E5%9C%B0%E7%94%9F%E6%B4%BB%20%E5%95%86%E5%AE%B6%20%E5%BD%92%E5%9B%A0%20%E6%8A%95%E6%B5%81%20%E7%BE%8E%E5%9B%A2%20%E6%8A%96%E9%9F%B3%20%E5%B0%8F%E7%BA%A2%E4%B9%A6)
- [知乎搜索：本地生活 订单归因 商家](https://www.zhihu.com/search?type=content&q=%E6%9C%AC%E5%9C%B0%E7%94%9F%E6%B4%BB%20%E8%AE%A2%E5%8D%95%E5%BD%92%E5%9B%A0%20%E5%95%86%E5%AE%B6)
- [知乎搜索：到店商家 客户来源 归因](https://www.zhihu.com/search?type=content&q=%E5%88%B0%E5%BA%97%E5%95%86%E5%AE%B6%20%E5%AE%A2%E6%88%B7%E6%9D%A5%E6%BA%90%20%E5%BD%92%E5%9B%A0)

从这类社区材料只能提炼痛点和做法，不能写成平台规则。常见有效观察：

- 商家经常需要分别打开抖音、小红书、美团后台，再手工汇总到 Excel。
- 客户会在一个平台种草，在另一个平台搜索/买券，最后线下到店核销。
- “客户来源”常依赖客服或前台询问，质量取决于话术和是否记录原话。
- 美团/点评更接近搜索、团购和核销；小红书常贡献种草、搜索词和咨询；抖音常贡献内容触达、直播/短视频、POI 和团购转化。

## 平台资料入口

实际工作时优先使用用户提供的后台导出。需要补背景时，可从这些入口继续查：

- 巨量引擎/抖音生活服务相关产品与帮助中心。
- 小红书聚光、蒲公英、小红书本地生活相关产品与帮助中心。
- 美团商家、点金推广、经营参谋、团购核销相关帮助中心。

写报告时不要声称“官方规则是...”除非已经打开并核对了具体官方页面。
