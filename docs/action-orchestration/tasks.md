# 经营任务对象和行动分派规则

更新时间：2026-06-29

## 1. 定位

行动编排层不替商家直接操作平台后台，也不做完整项目管理系统。它只负责把经营复盘里的结论、证据和待确认问题转成可分派、可追踪、可回写复盘的任务。

任务的核心价值不是“多一个待办列表”，而是保留经营动作的上下文：为什么要做、证据来自哪里、如果不处理会影响什么、谁应该确认、下一次复盘如何判断动作是否有效。

## 2. 任务来源

第一版任务只从固定复盘工作流生成，不从自由聊天里随意生成。

| 来源工作流 | 典型任务 | 必须携带的证据 |
| --- | --- | --- |
| 每日经营复盘 | 补数据、核查异常、确认门店承接问题 | 指标变化、时间范围、来源系统、异常规则 |
| 投流复盘 | 检查计划成本、暂停低毛利计划草案、补充退款口径 | 广告计划、消耗、成交/核销、毛利或退款证据 |
| 达人合作复盘 | 跟进未挂券达人、复核履约、判断是否二次合作 | 达人、内容、挂券状态、订单/搜索辅助证据 |
| 素材复盘 | 复拍素材、替换封面、停止疲劳素材 | 素材、曝光点击、转化、投放或自然流量变化 |
| 开环归因复盘 | 补人工来源、核查搜索词、确认客户口述来源 | 来源登记、搜索词、订单/预约/核销链路 |
| 门店承接复盘 | 复核员工话术、排查预约未到店、处理差评 | 门店、员工/班次、预约、核销、评价或退款 |

如果复盘结论没有证据，系统只能生成“补证据任务”或“人工确认任务”，不能生成确定性的执行任务。

## 3. 任务对象

`Task` 是行动编排层的最小稳定对象。连接器、复盘模板和未来 UI 都应围绕这个对象对齐。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `task_id` | string | 是 | 内部唯一 ID，建议使用 `task_YYYYMMDD_source_shortid`。 |
| `title` | string | 是 | 人能直接理解的动作标题，不写空泛口号。 |
| `source_review_id` | string | 是 | 来源复盘 ID，例如每日复盘、投流复盘或达人复盘。 |
| `source_conclusion_id` | string | 是 | 来源结论 ID，用于回溯“为什么生成这条任务”。 |
| `task_type` | enum | 是 | `check`、`fill_data`、`confirm`、`execute_draft`、`follow_up`、`escalate`。 |
| `business_object_type` | enum | 是 | `store`、`offer`、`order`、`verification`、`refund`、`ad_campaign`、`creator`、`content_asset`、`search_term`、`customer_source`。 |
| `business_object_id` | string | 否 | 对应统一经营对象 ID；无法映射时允许为空，但必须说明原因。 |
| `owner_role` | enum | 是 | `boss`、`operations`、`ad_operator`、`store_manager`、`creator_bd`、`customer_service`、`finance`、`data_owner`。 |
| `owner_name` | string | 否 | 具体负责人。第一版可以只有角色，落地商家后再补人名。 |
| `priority` | enum | 是 | `P0`、`P1`、`P2`、`P3`。 |
| `due_at` | datetime | 是 | 截止时间。不能生成没有截止时间的任务。 |
| `status` | enum | 是 | `open`、`in_progress`、`waiting_confirmation`、`blocked_missing_data`、`done`、`dismissed`。 |
| `confidence` | enum | 是 | `verified`、`strong_hypothesis`、`needs_confirmation`。 |
| `evidence_refs` | array | 是 | 证据引用列表，至少 1 条；补数据任务可引用缺口证据。 |
| `human_confirmation` | object | 是 | 需要谁确认、确认什么、确认后允许什么动作。 |
| `expected_outcome` | string | 是 | 下一次复盘要观察的结果。 |
| `resolution_note` | string | 否 | 任务关闭时填写，记录处理结果和实际发现。 |
| `created_at` | datetime | 是 | 创建时间。 |
| `updated_at` | datetime | 是 | 更新时间。 |

### 3.1 任务类型

| `task_type` | 含义 | 允许的动作边界 |
| --- | --- | --- |
| `check` | 核查一个异常或口径冲突 | 只要求人工核查，不直接执行经营动作。 |
| `fill_data` | 补齐缺失数据或字段 | 只补数据、上传截图或补人工登记。 |
| `confirm` | 对强假设做人工确认 | 确认后才能升级为执行草案。 |
| `execute_draft` | 生成待审批的执行草案 | 可以给预算调整、暂停推广、达人跟进等草案，但不自动执行。 |
| `follow_up` | 跟进已发生动作的结果 | 用于追踪达人履约、门店整改、素材复拍等。 |
| `escalate` | 升级给老板或负责人决策 | 只用于高金额、高风险或跨角色冲突事项。 |

### 3.2 状态流转

```text
open
  -> in_progress
  -> waiting_confirmation
  -> done

open
  -> blocked_missing_data
  -> in_progress

open
  -> dismissed
```

状态规则：

- `done` 必须有 `resolution_note`，并记录实际处理结果。
- `dismissed` 必须说明驳回原因，例如证据不足、影响过小、口径误判或已由其他任务覆盖。
- `blocked_missing_data` 必须生成或关联一条 `fill_data` 任务。
- `waiting_confirmation` 必须写清确认人角色和确认问题，不能只写“待确认”。

## 4. 证据引用

任务必须引用证据，而不是只引用一句 AI 结论。

`evidence_refs` 建议结构：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `evidence_id` | string | 证据对象 ID。 |
| `source_system` | string | 抖音生活服务、美团、收银系统、SCRM、人工表等。 |
| `source_object` | string | 订单、核销、退款、广告计划、达人内容、搜索词、评价等。 |
| `source_field` | string | 具体字段或指标名。 |
| `time_range` | string | 证据覆盖时间。 |
| `snapshot_id` | string | 数据快照 ID，用于复盘后追溯。 |
| `interpretation` | string | 这条证据支持什么判断。 |

证据不足时的写法要明确：

- 可以写“当前缺少美团核销明细，无法判断核销下降是否来自未到店”。
- 不可以写“美团承接变差导致核销下降”。

## 5. 优先级规则

优先级由影响金额、风险、时效和证据强度共同决定，不能只按主观紧急程度排序。

| 优先级 | 触发条件 | 处理要求 |
| --- | --- | --- |
| `P0` | 高金额损失、重大口碑风险、平台违规风险、投放明显超过毛利线 | 当日处理，通常需要老板或负责人确认。 |
| `P1` | 明确影响 GMV、核销、退款、获客成本或达人履约 | 24 小时内处理。 |
| `P2` | 有趋势风险但影响还未扩大，或证据仍需补齐 | 3 个工作日内处理。 |
| `P3` | 低影响优化、素材备选、长期观察项 | 下周期复盘前处理或观察。 |

默认优先级建议：

- `verified` 且影响核心收入指标：至少 `P1`。
- `strong_hypothesis` 且可能造成持续损失：至少 `P2`，但必须带确认任务。
- `needs_confirmation`：通常是 `P2` 或 `P3`，除非涉及合规、口碑或高金额风险。

## 6. 角色分派

任务分派看“谁能补证据或改变结果”，不是看谁最方便。

| 负责人角色 | 适合任务 | 不应承担 |
| --- | --- | --- |
| `boss` | 高风险决策、暂停重大活动、跨部门取舍 | 日常补表、低影响素材调整 |
| `operations` | 复盘协调、套餐策略、跨平台动作推进 | 单个平台投放细节 |
| `ad_operator` | 广告计划核查、成本异常、素材投放反馈 | 门店员工承接整改 |
| `store_manager` | 到店承接、核销异常、员工话术、排班产能 | 达人报价判断 |
| `creator_bd` | 达人建联、履约、挂券、二次合作 | 广告计划调价 |
| `customer_service` | 客户来源补充、电话/私信/预约登记、差评初筛 | 经营策略决策 |
| `finance` | 毛利、佣金、退款、结算差异 | 素材创意判断 |
| `data_owner` | 数据缺口、字段口径、快照同步问题 | 经营执行动作 |

如果一个任务需要多个角色，第一版仍只设置一个 `owner_role`，其他角色放进 `human_confirmation.required_from`。这样可以避免任务没人真正负责。

## 7. 从复盘结论生成任务

复盘层输出的每条建议动作，只有满足以下条件才生成任务：

1. 有明确动作动词：核查、补齐、确认、跟进、复拍、暂停草案、调整草案、升级决策。
2. 有对应经营对象或数据缺口。
3. 有至少一条证据引用或缺口证据。
4. 有负责人角色。
5. 有截止时间。
6. 有下一次复盘要观察的结果。

不满足条件的建议动作应退回复盘层重写，或降级为“待确认问题”。

### 7.1 生成示例

```json
{
  "task_id": "task_20260629_ad_cost_001",
  "title": "核查暑期套餐计划是否超过毛利线",
  "source_review_id": "ad_review_20260629",
  "source_conclusion_id": "conclusion_ad_margin_001",
  "task_type": "check",
  "business_object_type": "ad_campaign",
  "business_object_id": "ad_campaign_douyin_123",
  "owner_role": "ad_operator",
  "owner_name": "",
  "priority": "P1",
  "due_at": "2026-06-30T12:00:00+08:00",
  "status": "open",
  "confidence": "strong_hypothesis",
  "evidence_refs": [
    {
      "evidence_id": "ev_20260629_ad_spend_001",
      "source_system": "douyin_life",
      "source_object": "ad_campaign",
      "source_field": "spend",
      "time_range": "2026-06-28",
      "snapshot_id": "snap_douyin_20260629_0800",
      "interpretation": "昨日消耗上升，但核销 GMV 未同步上升，需要结合毛利复核。"
    }
  ],
  "human_confirmation": {
    "required_from": ["finance", "operations"],
    "question": "确认该套餐扣除折扣、佣金和履约成本后是否仍有可投毛利。",
    "allowed_after_confirmation": "生成暂停或降预算草案，不直接改平台预算。"
  },
  "expected_outcome": "下一次投流复盘检查该计划消耗、核销 GMV 和毛利是否回到可接受区间。",
  "resolution_note": "",
  "created_at": "2026-06-29T09:00:00+08:00",
  "updated_at": "2026-06-29T09:00:00+08:00"
}
```

## 8. 复盘回写

任务关闭后，必须回写到下一次复盘，而不是只在任务台里消失。

回写字段：

| 字段 | 说明 |
| --- | --- |
| `task_id` | 被回写的任务。 |
| `final_status` | `done` 或 `dismissed`。 |
| `resolution_note` | 实际做了什么、发现了什么。 |
| `result_evidence_refs` | 动作后的结果证据，例如新快照、新核销数据、新评价记录。 |
| `next_review_question` | 下一次复盘继续追踪的问题。 |

下一次复盘至少要回答：

- 上次 `P0` 和 `P1` 任务是否完成。
- 未完成任务卡在哪里，是缺数据、缺权限、缺负责人，还是结论本身不成立。
- 已完成任务是否带来预期变化。
- 是否出现同一类异常反复生成任务。

## 9. 第一版验收标准

`Task` 对象和分派规则可用的标准：

- 任意一份每日、投流或达人复盘报告，都能生成结构一致的任务清单。
- 每条任务都能追溯到来源结论和证据。
- 每条任务都有单一负责人角色、截止时间和人工确认点。
- 高风险任务只生成草案和确认要求，不直接触发平台动作。
- 下一次复盘能读取上次任务状态，并判断动作是否有效。

## 10. 暂缓事项

第一版不做以下能力：

- 不做复杂团队协同、评论区、甘特图或完整项目管理功能。
- 不自动改预算、不自动发私信、不自动发布内容、不自动改套餐。
- 不把平台后台、飞书、企微、SCRM 的任务系统全部复制一遍。
- 不从没有证据的闲聊建议直接生成执行任务。
- 不用爬虫或绕过平台规则的方式补证据。
