# 经营任务对象和行动分派规则

更新时间：2026-06-29

## 0. 外部资料核验

核验日期：2026-07-02。

本文件不是凭空设计一个待办系统，而是参考成熟协同、CRM、项目管理和平台开放能力后，收敛出适合本地生活经营复盘的任务对象。重点结论是：外部系统通常允许创建、更新、分派、关联业务对象和推进状态，但它们不会替业务系统判断“为什么要做”。本项目应把任务上下文、证据、置信度和人工确认点保留在内部对象里，再按商家的实际协同工具选择低风险回写。

| 资料 | 核验到的公开做法 | 对本项目的启发 |
| --- | --- | --- |
| [飞书开放平台：创建任务](https://open.feishu.cn/document/task-v2/task/create?lang=zh-CN) | 任务可包含标题、时间、成员和自定义字段；读取详情接口还要求调用身份具备访问权限。 | 第一版可以把飞书任务作为外部分派通道，但内部仍要保存证据链、来源结论和确认问题，不能只依赖飞书任务标题。 |
| [飞书开放平台：多维表格概述](https://open.feishu.cn/document/server-docs/docs/bitable-v1/bitable-overview?lang=zh-CN) 与 [新增记录](https://open.feishu.cn/document/server-docs/docs/bitable-v1/app-table-record/create) | 多维表格适合在线协同数据和个性化应用构建；新增记录需要 app_token、table_id、编辑权限并遵循频率限制。 | 对还没有任务系统的商家，第一版可先把任务同步到飞书多维表格；写入失败不能影响内部任务生成，要保留待重试状态。 |
| [Asana Create a task](https://developers.asana.com/reference/createtask) 与 [Update a task](https://developers.asana.com/reference/updatetask) | 创建任务需要写权限和 workspace；更新任务时只应提交要改的字段，避免覆盖其他人后续修改。 | 外部任务回写要采用字段级更新和外部版本记录，避免把店长、投手在协同工具里的处理记录覆盖掉。 |
| [Jira Cloud Issues API](https://developer.atlassian.com/cloud/jira/platform/rest/v2/api-group-issues/) | Jira 把编辑字段和状态流转分开；状态推进需要先获取可用 transition，再执行 transition。 | 本项目的 `status` 流转要显式建模；不能把“改字段”误当成“任务完成”，关闭任务必须经过允许的状态流转和验收条件。 |
| [HubSpot Tasks API](https://developers.hubspot.com/docs/api-reference/legacy/crm/activities/tasks/guide) | CRM 任务包含截止时间、负责人、主题、状态、优先级、类型，并可关联联系人、公司等记录。 | 本项目任务必须关联经营对象，例如门店、套餐、广告计划、达人或客户来源，否则无法在下一次复盘判断动作是否有效。 |
| [巨量引擎商业开放平台：入门指南](https://open.oceanengine.com/labels/34) 与 [Marketing API 接口](https://open.oceanengine.com/labels/7/docs/1696710498372623) | 调用 Marketing API 前需要注册开发者、创建应用并申请对应接口权限。 | 投流相关任务第一版只生成检查任务、确认任务和执行草案；即使未来获得广告 API 权限，也必须把预算、出价、暂停等动作放在人工审批之后。 |
| [抖音开放平台：团购核销能力](https://developer.open-douyin.com/docs/resource/zh-CN/dop/ability/life-service-ability/life.capacity/verify.introduce) 与 [技术服务商接入](https://developer.open-douyin.com/docs/resource/zh-CN/dop/ability/life-service-ability/life.capacity/guide) | 生活服务开放能力围绕商家和服务商系统接入，覆盖团购券核销、账单查询等经营事实。 | 行动分派要把“核查核销异常”“补核销证据”“确认门店承接”拆成任务，不把核销 API 当成任务系统，也不越权修改平台状态。 |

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
| `acceptance_criteria` | array | 是 | 验收条件，至少写清关闭任务前要看到哪些事实或人工确认。 |
| `external_task_refs` | array | 否 | 外部协同系统引用，例如飞书任务、多维表格记录、Jira issue、HubSpot task。 |
| `blocking_task_ids` | array | 否 | 被哪些补数据或确认任务阻塞。 |
| `review_backlink` | string | 否 | 回到来源复盘或下一次复盘的链接/文件路径。 |
| `resolution_note` | string | 否 | 任务关闭时填写，记录处理结果和实际发现。 |
| `result_evidence_refs` | array | 否 | 任务处理后新增的证据，例如新快照、新截图、新核销明细。 |
| `created_at` | datetime | 是 | 创建时间。 |
| `updated_at` | datetime | 是 | 更新时间。 |

### 3.1 最小 JSON 结构

第一版实现时，任务对象至少要能序列化为以下形状。字段命名保持稳定，后续外部系统字段映射只做适配，不反向污染内部对象。

```json
{
  "task_id": "task_20260702_verify_001",
  "title": "补齐美团昨日核销明细",
  "source_review_id": "daily_review_20260702",
  "source_conclusion_id": "conclusion_verification_drop_001",
  "task_type": "fill_data",
  "business_object_type": "verification",
  "business_object_id": "",
  "owner_role": "data_owner",
  "owner_name": "",
  "priority": "P1",
  "due_at": "2026-07-02T18:00:00+08:00",
  "status": "open",
  "confidence": "needs_confirmation",
  "evidence_refs": [
    {
      "evidence_id": "ev_gap_meituan_verify_20260701",
      "source_system": "meituan",
      "source_object": "verification",
      "source_field": "verification_detail_export",
      "time_range": "2026-07-01",
      "snapshot_id": "snap_gap_20260702_0900",
      "interpretation": "昨日日报只有核销汇总，没有券码级明细，无法判断核销下降来自门店承接还是导出缺失。"
    }
  ],
  "human_confirmation": {
    "required_from": ["operations"],
    "question": "确认美团后台昨日是否已导出券码级核销明细。",
    "allowed_after_confirmation": "补齐数据后重新计算门店核销率，不直接生成门店整改结论。"
  },
  "expected_outcome": "下一次每日复盘可按门店和套餐拆分昨日美团核销变化。",
  "acceptance_criteria": [
    "已上传或同步 2026-07-01 美团券码级核销明细。",
    "数据快照记录来源、导出人、导出时间和覆盖门店。",
    "每日复盘重新计算核销率后，关闭本任务或转成门店核查任务。"
  ],
  "external_task_refs": [],
  "blocking_task_ids": [],
  "review_backlink": "docs/review-workflows/daily-review.md",
  "resolution_note": "",
  "result_evidence_refs": [],
  "created_at": "2026-07-02T09:00:00+08:00",
  "updated_at": "2026-07-02T09:00:00+08:00"
}
```

### 3.2 任务类型

| `task_type` | 含义 | 允许的动作边界 |
| --- | --- | --- |
| `check` | 核查一个异常或口径冲突 | 只要求人工核查，不直接执行经营动作。 |
| `fill_data` | 补齐缺失数据或字段 | 只补数据、上传截图或补人工登记。 |
| `confirm` | 对强假设做人工确认 | 确认后才能升级为执行草案。 |
| `execute_draft` | 生成待审批的执行草案 | 可以给预算调整、暂停推广、达人跟进等草案，但不自动执行。 |
| `follow_up` | 跟进已发生动作的结果 | 用于追踪达人履约、门店整改、素材复拍等。 |
| `escalate` | 升级给老板或负责人决策 | 只用于高金额、高风险或跨角色冲突事项。 |

### 3.3 状态流转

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

### 3.4 外部协同系统映射

内部 `Task` 是主记录，外部系统只是通知、协作和状态同步通道。第一版支持三种落地方式，商家选择一种即可。

| 落地方式 | 适用商家 | 写入字段 | 不写入字段 | 同步策略 |
| --- | --- | --- | --- | --- |
| 飞书任务 | 团队已经用飞书处理日常运营，负责人有飞书账号 | 标题、负责人、截止时间、描述、提醒、自定义字段摘要 | 原始证据快照、平台敏感字段、客户手机号、完整订单明细 | 内部生成任务后创建飞书任务；外部完成后回写 `status`、`resolution_note` 和完成时间。 |
| 飞书多维表格 | 轻量团队、代运营团队、还没有正式任务系统 | 任务字段、角色、优先级、截止时间、证据摘要、下一次复盘问题 | 大批量明细数据、敏感客户信息、可直接执行平台动作的按钮 | 写入一行任务记录；多维表格只做协作视图，内部保留任务 ID 和状态流转。 |
| Jira/Asana/HubSpot | 已有项目管理、CRM 或服务流程的成熟商家 | 标题、负责人、截止时间、优先级、关联对象、状态 | 本项目内部置信度规则、完整证据链、平台权限 token | 只做字段级更新；状态推进前先读取外部可用状态或 transition，避免覆盖人工处理。 |

外部系统写入失败时，内部任务仍然创建，但 `external_task_refs` 保持空，并追加一条同步失败证据。复盘输出要把这类任务标为“已生成，未通知到外部系统”，避免商家以为负责人已经收到。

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

### 7.1 生成规则

任务生成器应按以下顺序处理复盘结论。顺序很重要，因为先补证据再执行，能避免把 AI 假设变成错误动作。

| 输入条件 | 生成结果 | 例子 |
| --- | --- | --- |
| 结论缺少关键字段或来源快照 | `fill_data` | “美团核销下降”没有券码级明细时，先派给 `data_owner` 补导出。 |
| 证据存在但口径冲突 | `check` 或 `confirm` | 抖音显示退款上升，收银系统未同步退款，派给 `finance` 核对结算口径。 |
| 强假设需要业务判断 | `confirm` | 小红书内容带来搜索辅助，但没有客户口述来源，派给 `operations` 确认是否作为下周选题依据。 |
| 已证实且低风险 | `follow_up` 或 `check` | 达人已发布未挂团购券，派给 `creator_bd` 跟进挂券。 |
| 已证实但涉及预算、报价、暂停推广、套餐调整 | `execute_draft` + `human_confirmation` | 广告计划疑似超过毛利线，只生成暂停草案和财务确认，不自动改预算。 |
| 高金额、高合规、高口碑风险或跨角色冲突 | `escalate` | 医美项目差评集中出现、退款激增，升级给 `boss` 和 `operations`。 |

### 7.2 去重与合并

任务生成前必须检查同一经营对象、同一异常规则、同一时间窗口是否已有未关闭任务。

| 场景 | 处理方式 |
| --- | --- |
| 同一广告计划连续两天超过毛利线，昨日任务未完成 | 不新建重复任务，提升优先级或追加新证据到原任务。 |
| 同一门店同时出现核销下降和差评上升，但证据指向不同问题 | 分成两个任务：店长核查承接、客服初筛差评。 |
| 多个平台都缺同一天数据 | 合并成一个 `fill_data` 任务，`evidence_refs` 分别列出抖音、美团、小红书缺口。 |
| 一个结论涉及多个角色 | 只设一个主 `owner_role`，其他角色进入 `human_confirmation.required_from`。 |

### 7.3 生成示例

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
  "acceptance_criteria": [
    "财务确认该套餐扣除折扣、平台佣金和履约成本后的可投毛利。",
    "投手补充该计划近 3 日消耗、成交、核销和退款口径。",
    "运营确认是否生成暂停或降预算草案。"
  ],
  "external_task_refs": [],
  "blocking_task_ids": [],
  "review_backlink": "docs/review-workflows/ad-review.md",
  "resolution_note": "",
  "result_evidence_refs": [],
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

### 8.1 关闭验收

任务不能只因为外部系统状态变成“已完成”就关闭。内部关闭要同时满足：

1. `status` 是 `done` 或 `dismissed`。
2. `resolution_note` 说明实际处理结果，不只是“已处理”。
3. 高风险或强假设任务已完成 `human_confirmation`。
4. `acceptance_criteria` 至少逐条标记满足、未满足或不适用。
5. 如果任务产生了新证据，必须写入 `result_evidence_refs`。
6. 下一次复盘能读到 `next_review_question` 或等价追踪问题。

### 8.2 本地生活场景回写例子

| 已关闭任务 | 回写到复盘的问题 | 判断方式 |
| --- | --- | --- |
| 店长完成“核查周末套餐核销下降” | 核销下降是否来自员工承接，而不是平台流量变化？ | 对比任务处理后 3 日核销率、预约到店率和差评关键词。 |
| 投手完成“暂停草案确认” | 暂停低毛利计划后，净收入是否改善？ | 对比广告消耗、核销 GMV、退款、毛利和自然订单变化。 |
| 达人 BD 完成“跟进未挂券达人” | 挂券后是否带来订单或搜索辅助？ | 对比内容发布时间、挂券时间、团购访问、搜索词和客户口述来源。 |
| 数据负责人补齐“美团核销明细” | 原异常是否仍成立？ | 重新跑每日复盘异常规则，若异常消失则关闭或驳回复盘结论。 |

## 9. 第一版验收标准

`Task` 对象和分派规则可用的标准：

- 任意一份每日、投流或达人复盘报告，都能生成结构一致的任务清单。
- 每条任务都能追溯到来源结论和证据。
- 每条任务都有单一负责人角色、截止时间和人工确认点。
- 高风险任务只生成草案和确认要求，不直接触发平台动作。
- 下一次复盘能读取上次任务状态，并判断动作是否有效。
- 外部系统同步失败不丢任务，内部仍能展示、重试和回写。
- 同一异常不会无限生成重复任务，必须能合并、升级或追加证据。
- 已关闭任务能解释实际发现：结论成立、结论不成立、证据不足、已转交其他角色，至少四者之一。

### 9.1 人工验收清单

用一组模拟数据验收时，至少覆盖以下 8 条任务：

| 编号 | 输入异常 | 期望任务 |
| --- | --- | --- |
| A1 | 抖音广告消耗上升但核销 GMV 未上升 | `ad_operator` 的 `check` 任务，带财务确认点。 |
| A2 | 美团只有核销汇总，没有券码明细 | `data_owner` 的 `fill_data` 任务。 |
| A3 | 小红书内容曝光上升，但订单归因缺失 | `operations` 的 `confirm` 任务，不生成确定性转化结论。 |
| A4 | 达人已发布但未挂券 | `creator_bd` 的 `follow_up` 任务。 |
| A5 | 退款率超过毛利承受线 | `boss` 或 `finance` 的 `escalate` 任务。 |
| A6 | 门店预约未到店升高 | `store_manager` 的 `check` 任务，验收看预约到店率。 |
| A7 | 客服未登记客户来源 | `customer_service` 的 `fill_data` 任务。 |
| A8 | 同一广告计划连续两日异常 | 不重复建任务，只追加证据并提升优先级。 |

## 10. 暂缓事项

第一版不做以下能力：

- 不做复杂团队协同、评论区、甘特图或完整项目管理功能。
- 不自动改预算、不自动发私信、不自动发布内容、不自动改套餐。
- 不把平台后台、飞书、企微、SCRM 的任务系统全部复制一遍。
- 不从没有证据的闲聊建议直接生成执行任务。
- 不用爬虫或绕过平台规则的方式补证据。
