# 本地生活经营 Skills

这个目录下每个文件夹都是一个独立 skill，不设置总控型 `SKILL.md`。

## Skills

| Skill | 用途 | 典型触发 |
| --- | --- | --- |
| `local-commerce-attribution-desk` | 开环归因、来源证据链、搜索词/投流/内容路径拆解 | 客户从哪个平台来、unknown 来源高、跨平台归因 |
| `local-commerce-creator-outreach` | 达人筛选、建联、报价判断、履约复盘 | 找达人、写邀约话术、达人报价值不值 |
| `local-commerce-creative-materials` | 创意简报、短视频/图文脚本、拍摄清单、素材疲劳诊断 | 做素材、改标题封面、素材为什么不转化 |
| `local-commerce-business-analysis` | GMV、核销、毛利、退款、广告、达人、产能分析 | 经营日报、利润公式、预算沙盘 |
| `local-commerce-inspection` | 每日巡检、异常发现、人工待办 | 今天投放/核销/退款/履约有没有异常 |
| `local-commerce-review` | 周/月/活动/达人/素材/投流复盘 | 本周复盘、活动复盘、下阶段计划 |
| `local-commerce-diagnosis` | 经营问题树、原因假设、验证动作 | GMV 下滑、核销低、广告贵、达人没效果 |

## 目录约定

```text
{skill-name}/
├── SKILL.md
├── agents/openai.yaml
├── assets/scripts/
└── references/
    └── examples/
```

- `SKILL.md`：只写触发条件、角色、流程、输出结构和禁止事项。
- `assets/scripts/`：放可运行脚本和轻量工具。
- `references/`：放方法论、字段口径、平台说明和 SOP。
- `references/examples/`：放 CSV/Markdown 样例和模板。

所有 skill 默认 human-in-the-loop，不自动执行平台动作。
