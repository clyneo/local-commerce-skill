# Local Commerce Operating Skills

这个仓库存放面向本地生活/到店消费商家的经营分析研究文档和 Codex skills 草稿。当前不做完整 Web SaaS，先把商家在抖音、小红书、美团投流、达人合作、素材创意、门店承接和复盘诊断中的日常工作沉淀成可复用 skill。

默认原则：human-in-the-loop。skill 可以帮助汇总 CSV、拆指标、写话术、做诊断和给行动建议，但不自动发私信、不自动改预算、不自动发布内容、不绕过平台规则。

## 当前内容

- `docs/`：前期研究报告与文章草稿，包括电商 AI 经营模型层、竞品与市场调研、第三方公司进展整理。
- `.codex/skills/local-commerce-attribution-desk/`：本地生活开环归因复盘台，解决“客户到底从哪个平台、投流、内容、关键词来”的问题。
- `.codex/skills/local-commerce-creator-outreach/`：本地生活达人建联工作台，支持达人筛选、报价判断、建联话术、合作管道和履约复盘。
- `.codex/skills/local-commerce-creative-materials/`：本地生活创意素材工坊，支持短视频/图文/团购素材的创意简报、拍摄清单、标题封面和素材疲劳诊断。
- `.codex/skills/local-commerce-business-analysis/`：本地生活经营分析沙盘，支持 GMV、核销、退款、毛利、广告、达人和产能拆解。
- `.codex/skills/local-commerce-inspection/`：本地生活经营巡检，支持每日数据完整性、投流异常、订单核销、退款差评、达人履约和门店承接检查。
- `.codex/skills/local-commerce-review/`：本地生活经营复盘，支持周报、月报、活动复盘、达人复盘、素材复盘和投流复盘。
- `.codex/skills/local-commerce-diagnosis/`：本地生活经营诊断，支持 GMV 下滑、核销率低、广告成本变高、达人没效果、素材疲劳、搜索词不转化等问题树。

## Skill 地图

| Skill | 主要场景 | 可复用资源 |
| --- | --- | --- |
| `local-commerce-attribution-desk` | 开环归因、跨平台搜索词和订单/核销证据链 | 字段体检脚本、人工来源登记样例、平台数据地图 |
| `local-commerce-creator-outreach` | 达人建联、筛选、报价、话术、履约复盘 | 达人管道体检脚本、建联流程、报价 ROI 参考、达人表样例 |
| `local-commerce-creative-materials` | 短视频/图文/团购素材、标题封面、素材复盘 | 素材体检脚本、创意简报、拍摄清单、简报样例 |
| `local-commerce-business-analysis` | 经营日报、GMV 拆解、利润公式、预算沙盘 | 经营字段体检脚本、指标公式、预算情景参考、日报样例 |
| `local-commerce-inspection` | 日常巡检、异常发现、人工待办清单 | 巡检脚本、异常规则、每日巡检样例 |
| `local-commerce-review` | 周/月/活动复盘、达人/素材/投流复盘 | 复盘模板生成脚本、复盘框架、周报样例 |
| `local-commerce-diagnosis` | 经营问题诊断、原因假设、验证动作 | 问题树选择脚本、诊断问题树、问题登记样例 |

## Skill 目录约定

每个 skill 都是独立目录，不设置总控型 `SKILL.md`：

```text
.codex/skills/{skill-name}/
├── SKILL.md                 # 触发条件、角色、流程、输出和边界
├── agents/openai.yaml       # Codex UI 元数据
├── assets/scripts/          # 可运行脚本和轻量工具
└── references/
    ├── *.md                 # 方法论、字段口径、SOP
    └── examples/            # CSV/Markdown 参考样例和模板
```

这个仓库约定把代码脚本放在 `assets/scripts/`，把参考样例放在 `references/examples/`。`SKILL.md` 只保留场景路由和执行步骤，避免一个 skill 吃掉所有上下文。

## 适用商家

适合餐饮、美业、健身、亲子、摄影、宠物、维修、教育体验、医美合规咨询、到店零售和其他本地服务商家。尤其适合交易链路不完全闭环的场景：客户可能先在小红书种草，再去美团搜关键词，最后电话预约或到店核销；平台后台各给一段数据，商家需要人工汇总、对账和推断。

## 工作方式

1. 先看证据：平台后台数据、商家手工来源、订单、预约、核销、退款、评价、达人内容和素材数据要分开保留。
2. 再做拆解：把平台归因、商家侧对账和推断归因分层，不把“猜测”写成“确定事实”。
3. 最后给动作：每条建议都要写清证据、影响、负责人、截止时间和需要人工确认的节点。

## 后续扩展

后面可以继续补：

- 达人库长期维护、达人分层和黑名单/观察名单规则。
- 素材创意库、门店拍摄 SOP、平台差异化脚本。
- 经营分析看板、CSV 到 Markdown/HTML 报告。
- 门店巡检自动提醒，但仍保留人工确认。
- 复盘模板沉淀为周报/月报/活动战役报告。
