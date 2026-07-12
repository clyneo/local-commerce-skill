# 证据、来源、置信度和人工确认模型

更新时间：2026-06-29

## 1. 定位

证据模型是经营语义层和复盘工作流之间的共同底座。它不负责替代平台后台、不负责执行经营动作，也不把 CSV、截图或 API 原始响应直接交给 AI 下判断；它负责把不同来源的事实保留下来，转成可追溯、可引用、可复核的证据对象。

本项目要做的是平台后台和商家已有 SaaS 之上的经营复盘层、决策证据层和行动分派层。因此每条经营结论都必须能回答四个问题：这条结论依赖哪些事实，事实来自哪个系统和字段，事实覆盖哪个时间范围，以及哪些部分仍然需要人工确认。没有这些信息，系统只能生成补证据任务，不能生成确定性的经营动作建议。

## 2. 核心原则

第一版证据模型遵循以下边界：

- 保留来源，不抹平口径。抖音生活服务、美团、收银系统、SCRM、人工表和客服登记可以描述同一件事，但不能被提前混成一个“真相字段”。
- 区分事实、推断和待确认问题。平台字段和原始快照是事实，跨平台归因通常是推断，客户口述来源和门店承接原因常常需要人工确认。
- 先引用证据，再写结论。复盘报告、诊断结论和行动任务都只能引用证据对象，不能只引用一句 AI 摘要。
- 证据不足时要显式暴露缺口。缺字段、缺时间段、缺权限、缺退款口径、缺人工来源登记，都应成为可分派的补证据任务。
- 高风险动作只生成草案和确认要求。预算调整、暂停推广、达人二次合作、套餐策略变化等动作必须有人工确认点。

## 3. 对象关系

证据模型由五类对象组成：

| 对象 | 作用 | 典型消费者 |
| --- | --- | --- |
| `SourceSnapshot` | 记录一次数据抓取、导入或人工登记的原始来源快照 | 连接器、同步日志、审计追溯 |
| `EvidenceItem` | 从快照中抽取出的可引用事实或缺口 | 复盘模板、诊断规则、任务生成器 |
| `EvidenceRef` | 在结论或任务里引用证据的轻量结构 | `ReviewConclusion`、`Task` |
| `ReviewConclusion` | 带证据和置信度的复盘结论 | 每日复盘、投流复盘、达人复盘 |
| `ConfirmationRequest` | 对待确认问题或高风险动作的人工确认要求 | 任务台、复盘回写 |

关系上，`SourceSnapshot` 是原始证据入口，`EvidenceItem` 是可复用证据单元，`ReviewConclusion` 聚合多个证据形成判断，`Task.evidence_refs` 引用这些证据并把行动分派给角色。

## 4. SourceSnapshot

`SourceSnapshot` 记录“这批数据从哪里来、什么时候来、覆盖什么范围、是否完整”。第一版不要求存储完整原始数据文件，但必须能追溯到原始文件、接口响应、截图或人工表记录。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `snapshot_id` | string | 是 | 内部唯一 ID，建议使用 `snap_{source}_{YYYYMMDD_HHMM}`。 |
| `source_system` | enum | 是 | `douyin_life`、`meituan`、`xiaohongshu`、`pos`、`erp`、`scrm`、`manual_sheet`、`customer_service`、`other`。 |
| `source_channel` | enum | 是 | `official_api`、`merchant_backend_export`、`saas_export`、`manual_entry`、`screenshot`、`message_record`、`derived`。 |
| `source_account_id` | string | 否 | 平台账号、商家账号或 SaaS 租户 ID。 |
| `store_ids` | array | 否 | 覆盖门店；无法确定门店时为空并在质量问题中说明。 |
| `time_range_start` | datetime | 是 | 数据覆盖开始时间。 |
| `time_range_end` | datetime | 是 | 数据覆盖结束时间。 |
| `captured_at` | datetime | 是 | 抓取、导入或登记时间。 |
| `raw_uri` | string | 否 | 原始文件、对象存储、截图或日志位置。 |
| `schema_version` | string | 是 | 当前解析结构版本。 |
| `quality_flags` | array | 是 | 数据质量标记，例如 `missing_fields`、`partial_time_range`、`duplicate_rows`。 |
| `operator_note` | string | 否 | 人工导入或截图来源的说明。 |

`source_channel` 用来区分同一系统的不同数据路径。例如美团后台导出和服务商接口都可能来自 `meituan`，但授权稳定性、字段完整性和可审计程度不同，不能混为一种证据强度。

## 5. EvidenceItem

`EvidenceItem` 是复盘可以引用的最小证据单元。它可以是一条事实，也可以是一个明确的数据缺口。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `evidence_id` | string | 是 | 内部唯一 ID，建议使用 `ev_{YYYYMMDD}_{topic}_{shortid}`。 |
| `snapshot_id` | string | 是 | 来源快照 ID。 |
| `source_system` | enum | 是 | 与 `SourceSnapshot.source_system` 对齐。 |
| `source_object` | enum | 是 | `store`、`offer`、`order`、`verification`、`refund`、`ad_campaign`、`creator`、`content_asset`、`search_term`、`customer_source`、`review`、`task`、`data_gap`。 |
| `source_object_id` | string | 否 | 来源系统中的对象 ID；无法取得时为空。 |
| `semantic_object_type` | enum | 否 | 映射后的统一经营对象类型。 |
| `semantic_object_id` | string | 否 | 映射后的统一经营对象 ID。 |
| `source_field` | string | 是 | 原始字段、指标或人工登记项。 |
| `metric_value` | number/string/boolean | 否 | 原始值或标准化后的值。 |
| `metric_unit` | string | 否 | 元、次、单、人、百分比等。 |
| `time_range` | string | 是 | 证据覆盖时间，用人可读格式保留。 |
| `evidence_type` | enum | 是 | `platform_fact`、`merchant_fact`、`manual_record`、`derived_metric`、`conflict`、`data_gap`。 |
| `interpretation` | string | 是 | 这条证据支持什么判断或暴露什么缺口。 |
| `limitations` | array | 是 | 证据限制，例如只含支付订单、不含退款后净额。 |
| `created_at` | datetime | 是 | 证据对象创建时间。 |

### 5.1 证据类型

| `evidence_type` | 含义 | 例子 |
| --- | --- | --- |
| `platform_fact` | 平台后台或官方接口给出的事实 | 抖音生活服务核销金额、美团评价数、小红书聚光消耗 |
| `merchant_fact` | 商家已有系统里的经营事实 | 收银实收、ERP 成本、SCRM 会员复购 |
| `manual_record` | 人工登记或客服记录 | 客户口述来源、电话预约来源、门店员工备注 |
| `derived_metric` | 从多个事实计算出的指标 | 核销率、退款率、毛利后 ROAS |
| `conflict` | 两个以上来源出现口径冲突 | 平台核销和收银实收不一致 |
| `data_gap` | 缺失、断档或无法授权的数据 | 缺少某日美团退款明细 |

`derived_metric` 必须能追溯到参与计算的输入证据；`conflict` 必须列出冲突双方；`data_gap` 必须说明缺什么、影响什么判断、建议由谁补。

## 6. EvidenceRef

`EvidenceRef` 是结论和任务中引用证据的轻量结构，应与 `docs/action-orchestration/tasks.md` 中的 `Task.evidence_refs` 保持一致。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `evidence_id` | string | 是 | 被引用的证据对象 ID。 |
| `source_system` | string | 是 | 来源系统。 |
| `source_object` | string | 是 | 来源对象。 |
| `source_field` | string | 是 | 来源字段或指标。 |
| `time_range` | string | 是 | 覆盖时间。 |
| `snapshot_id` | string | 是 | 来源快照。 |
| `interpretation` | string | 是 | 该证据在当前结论或任务里的解释。 |

同一条 `EvidenceItem` 可以被多个结论引用，但每次引用的 `interpretation` 可以不同。比如“退款率上升”在投流复盘中可能支持成本异常判断，在门店承接复盘中可能支持套餐体验待核查判断。

## 7. 置信度

复盘结论和任务都使用三档置信度，避免把推断写成确定事实。

| 置信度 | 定义 | 可生成的任务 |
| --- | --- | --- |
| `verified` | 至少一个关键事实来自稳定来源，且没有未解释的关键冲突 | `check`、`execute_draft`、`follow_up`、`escalate` |
| `strong_hypothesis` | 有多条证据指向同一判断，但仍缺关键确认或存在轻微口径限制 | `check`、`confirm`、`fill_data`、`execute_draft` 草案 |
| `needs_confirmation` | 证据不足、来源单一、存在冲突或主要依赖人工口述 | `confirm`、`fill_data`、`check` |

置信度不是由 AI 主观决定，而由证据组合决定。第一版可按以下规则落地：

- 只有单一人工记录，默认不高于 `needs_confirmation`。
- 有平台事实和商家事实互相印证，且时间范围一致，可以达到 `verified`。
- 有平台事实但缺退款、毛利或门店承接证据，通常是 `strong_hypothesis`。
- 有关键字段缺失或口径冲突未解释，不能标为 `verified`。
- 涉及预算、停投、达人合作费用、套餐策略或口碑风险时，即使置信度为 `verified`，仍需要人工确认后执行。

## 8. ReviewConclusion

`ReviewConclusion` 是复盘报告里的结论对象。它不能只写自然语言总结，必须带证据、置信度、待确认问题和可生成任务的动作边界。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `conclusion_id` | string | 是 | 内部唯一 ID。 |
| `review_id` | string | 是 | 所属复盘 ID。 |
| `workflow_type` | enum | 是 | `daily_review`、`ad_review`、`creator_review`、`material_review`、`attribution_review`、`store_review`。 |
| `business_question` | string | 是 | 本结论回答的经营问题。 |
| `statement` | string | 是 | 结论正文，必须避免超出证据。 |
| `confidence` | enum | 是 | `verified`、`strong_hypothesis`、`needs_confirmation`。 |
| `evidence_refs` | array | 是 | 至少 1 条证据引用。 |
| `conflicting_evidence_refs` | array | 否 | 存在冲突时列出。 |
| `missing_evidence` | array | 否 | 还缺哪些证据。 |
| `recommended_actions` | array | 是 | 可生成任务的动作建议。 |
| `created_at` | datetime | 是 | 创建时间。 |

复盘模板必须把结论分为“已证实、强假设、待确认”三类展示。这样老板和运营负责人能在会上知道哪些结论可以直接进入动作草案，哪些只能先补数据或做人工确认。

## 9. ConfirmationRequest

`ConfirmationRequest` 用来记录人工确认点。它既可以挂在结论上，也可以挂在任务的 `human_confirmation` 字段上。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `confirmation_id` | string | 是 | 内部唯一 ID。 |
| `required_from` | array | 是 | 需要确认的角色，例如 `finance`、`operations`、`store_manager`。 |
| `question` | string | 是 | 需要人工回答的问题。 |
| `reason` | string | 是 | 为什么不能由系统直接判断。 |
| `allowed_after_confirmation` | string | 是 | 确认后允许升级成什么动作。 |
| `expires_at` | datetime | 否 | 超时后是否重新复盘或降级。 |
| `status` | enum | 是 | `open`、`confirmed`、`rejected`、`expired`。 |

确认问题必须具体。例如“确认暑期套餐扣除佣金、折扣和履约成本后是否仍有可投毛利”，比“请确认投流问题”更适合进入任务台。

## 10. 证据到任务的生成规则

从复盘结论生成任务时，证据模型提供以下硬约束：

1. `Task.evidence_refs` 至少引用 1 条 `EvidenceItem`，补数据任务可以引用 `data_gap` 证据。
2. 如果 `ReviewConclusion.confidence = needs_confirmation`，只能生成 `confirm`、`fill_data` 或 `check` 任务。
3. 如果存在未解释的 `conflicting_evidence_refs`，必须先生成 `check` 或 `fill_data` 任务，不能直接生成 `execute_draft`。
4. 如果 `recommended_actions` 涉及预算、停投、私信、发布内容、改套餐、改库存、改价格，只能生成待审批草案，不直接执行。
5. 任务关闭后必须回写新的证据，例如补齐后的快照、人工确认记录、整改后核销数据或新评价记录。

## 11. 示例

```json
{
  "snapshot": {
    "snapshot_id": "snap_douyin_life_20260629_0800",
    "source_system": "douyin_life",
    "source_channel": "merchant_backend_export",
    "source_account_id": "merchant_001",
    "store_ids": ["store_001"],
    "time_range_start": "2026-06-28T00:00:00+08:00",
    "time_range_end": "2026-06-28T23:59:59+08:00",
    "captured_at": "2026-06-29T08:00:00+08:00",
    "raw_uri": "raw/douyin_life/20260629_0800.csv",
    "schema_version": "evidence_v1",
    "quality_flags": [],
    "operator_note": "商家后台导出昨日核销和退款数据。"
  },
  "evidence_item": {
    "evidence_id": "ev_20260629_verification_drop_001",
    "snapshot_id": "snap_douyin_life_20260629_0800",
    "source_system": "douyin_life",
    "source_object": "verification",
    "source_object_id": "offer_123",
    "semantic_object_type": "offer",
    "semantic_object_id": "offer_summer_123",
    "source_field": "verified_gmv",
    "metric_value": 12600,
    "metric_unit": "CNY",
    "time_range": "2026-06-28",
    "evidence_type": "platform_fact",
    "interpretation": "暑期套餐昨日核销 GMV 低于近 7 日均值，需要结合投流和退款复核。",
    "limitations": ["仅代表平台核销金额，不含收银系统实收差异。"],
    "created_at": "2026-06-29T08:10:00+08:00"
  },
  "review_conclusion": {
    "conclusion_id": "conclusion_daily_offer_001",
    "review_id": "daily_review_20260629",
    "workflow_type": "daily_review",
    "business_question": "暑期套餐昨日核销下降是否需要处理？",
    "statement": "暑期套餐昨日平台核销 GMV 下降，但还缺少收银实收和退款后净额，当前只能判断为强假设。",
    "confidence": "strong_hypothesis",
    "evidence_refs": [
      {
        "evidence_id": "ev_20260629_verification_drop_001",
        "source_system": "douyin_life",
        "source_object": "verification",
        "source_field": "verified_gmv",
        "time_range": "2026-06-28",
        "snapshot_id": "snap_douyin_life_20260629_0800",
        "interpretation": "支持核销下降这个事实，但不足以解释原因。"
      }
    ],
    "conflicting_evidence_refs": [],
    "missing_evidence": ["收银实收", "退款后净额", "门店承接记录"],
    "recommended_actions": ["生成补数据任务，由 finance 补齐退款后净额。"],
    "created_at": "2026-06-29T09:00:00+08:00"
  }
}
```

## 12. 第一版验收标准

证据模型第一版可用的标准：

- 任意一条复盘结论都能追溯到 `EvidenceItem` 和 `SourceSnapshot`。
- 任意一条任务的 `evidence_refs` 都能解释“为什么生成这条任务”。
- 证据不足时，系统能生成补证据或人工确认任务，而不是硬写经营结论。
- 平台事实、商家事实、人工记录、推断指标和数据缺口能被区分展示。
- 下一次复盘能读取任务回写的新证据，判断上次动作是否有效。

## 13. 暂缓事项

第一版不做以下能力：

- 不实现完整数据血缘系统或复杂审计平台。
- 不要求所有平台字段一次性标准化完毕。
- 不把截图 OCR、爬虫或绕过平台规则的数据抓取作为主路径。
- 不用证据模型替代商家财务结账、平台结算或法律合规判断。
- 不把 AI 生成的解释本身当作证据；AI 解释只能引用证据。
