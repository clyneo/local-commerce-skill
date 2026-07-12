# 证据、来源、置信度和人工确认模型

更新时间：2026-07-12

## 1. 定位

证据模型是经营语义层和复盘工作流之间的共同底座。它不负责替代平台后台、不负责执行经营动作，也不把 CSV、截图或 API 原始响应直接交给 AI 下判断；它负责把不同来源的事实保留下来，转成可追溯、可引用、可复核的证据对象。

本项目要做的是平台后台和商家已有 SaaS 之上的经营复盘层、决策证据层和行动分派层。因此每条经营结论都必须能回答四个问题：这条结论依赖哪些事实，事实来自哪个系统和字段，事实覆盖哪个时间范围，以及哪些部分仍然需要人工确认。没有这些信息，系统只能生成补证据任务，不能生成确定性的经营动作建议。

## 2. 本次补充核验来源

核验日期：2026-07-12。

本次补充围绕 MCP / Agentic Skill Connector 的证据建模，不重新扩写 TikTok 案例本身。已核验资料及对本项目的启发如下：

- TikTok for Business 官方博客：[Introducing TikTok Agentic Hub: AI Skills to streamline your ad workflows](https://ads.tiktok.com/business/en/blog/tiktok-agentic-hub-ai-agents-skills-mcp)，核验 Agentic Hub built on TikTok for Business MCP，把广告创建、管理、分析和优化包装成 AI Skills。对本项目的启发：外部 skill 输出应成为可引用的“调用证据”，但不能直接等同于平台事实。
- TikTok Business App Center：[AI Skills / Agentic Hub](https://ads.tiktok.com/apps_and_agents/agentic-hub)，核验广告主需要先连接 TikTok for Business MCP server，再安装或使用 AI Skills。对本项目的启发：证据模型必须记录 `mcp_server_id`、`skill_name`、授权账号和权限范围。
- Social Media Today：[TikTok launches Agentic Hub](https://www.socialmediatoday.com/news/tiktok-launches-agentic-hub/824169/)，核验行业报道将其描述为集中化 AI Skills hub，并覆盖 campaign creation、creative generation、performance analysis、audience insights、catalog/product management 等任务。对本项目的启发：这些能力属于高影响经营建议来源，默认进入草稿和人工确认链路。
- Model Context Protocol 官方规范：[Tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)，核验 MCP server 可以向模型暴露可调用 tools；工具调用是外部系统交互入口。对本项目的启发：每次 tool call 都应保存输入、输出、调用人、时间和原始响应位置。
- OpenAI Apps SDK 官方文档：[Define tools](https://developers.openai.com/apps-sdk/plan/tools)，核验 tool guardrails 包括 read-only、destructive、open-world 等提示。对本项目的启发：证据模型要保存这些风险标记，但不能只凭标记放开写入。
- Google Ads API 官方文档：[Developer token](https://developers.google.com/google-ads/api/docs/api-policy/developer-token)，核验成熟广告 API 通过 developer token、access level 和审核控制生产账号能力。对本项目的启发：外部 agentic skill 的证据需要记录账号、scope、访问级别和是否允许影响生产账户。
- HubSpot 官方文档：[Scopes](https://developers.hubspot.com/docs/apps/developer-platform/build-apps/authentication/scopes)，核验 SaaS API 用 scopes 限定 endpoint 和账号数据访问。对本项目的启发：统一用 `permission_scope` 记录“拿到了什么权限、没拿到什么权限”。
- Shopify 官方文档：[Work with protected customer data](https://shopify.dev/docs/apps/launch/protected-customer-data)，核验受保护客户数据需要单独申请并说明用途。对本项目的启发：涉及客户来源、手机号、私信、预约记录等敏感证据时，要把敏感字段访问和脱敏状态写入快照。
- Tableau 官方文档：[Access Scopes for Connected Apps](https://help.tableau.com/current/online/en-us/connected_apps_scopes.htm)，核验 BI/报表类 connected app 也通过 scopes 限定 REST API 操作。对本项目的启发：即使只是分析或报表读取，也要保存 scope 与可执行动作边界。
- W3C 官方规范：[PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/)，核验 provenance 至少要区分 Entity、Activity、Agent 以及 Usage、Generation、Derivation 等关系。对本项目的启发：证据模型不能只存“结果”，还要存是谁、通过什么活动、基于哪些输入生成了结果。
- OpenLineage 官方规范：[Object Model](https://openlineage.io/docs/spec/object-model/) 与 [Facets & Extensibility](https://openlineage.io/docs/spec/facets/)，核验数据血缘事件用 Run、Job、Dataset 和可扩展 facets 记录输入、输出和上下文。对本项目的启发：第一版不做完整血缘平台，但要保留可扩展的事件日志字段，后续才能接入同步日志和审计。
- Google Ads API 官方文档：[Change Event](https://developers.google.com/google-ads/api/docs/change-event)，核验广告账户变更事件会记录变更资源、操作、用户和新旧字段值。对本项目的启发：涉及任务状态、审批、草稿生成和外部 skill 输出时，要保存变更前后状态，而不是只保留最新结论。

## 3. 核心原则

第一版证据模型遵循以下边界：

- 保留来源，不抹平口径。抖音生活服务、美团、收银系统、SCRM、人工表和客服登记可以描述同一件事，但不能被提前混成一个“真相字段”。
- 区分事实、推断和待确认问题。平台字段和原始快照是事实，跨平台归因通常是推断，客户口述来源和门店承接原因常常需要人工确认。
- 先引用证据，再写结论。复盘报告、诊断结论和行动任务都只能引用证据对象，不能只引用一句 AI 摘要。
- 证据不足时要显式暴露缺口。缺字段、缺时间段、缺权限、缺退款口径、缺人工来源登记，都应成为可分派的补证据任务。
- 外部 AI Skill 不是事实来源本身。MCP tool、Agentic Hub Skill、第三方 agent 或平台 AI 助手输出，只能作为 `agentic_skill_output` 或 `external_recommendation` 进入证据链；它引用的原始平台字段、商家字段和输入快照必须单独保留。
- 高风险动作只生成草案和确认要求。预算调整、暂停推广、达人二次合作、套餐策略变化等动作必须有人工确认点。

## 4. 对象关系

证据模型由七类对象组成：

| 对象 | 作用 | 典型消费者 |
| --- | --- | --- |
| `SourceSnapshot` | 记录一次数据抓取、导入或人工登记的原始来源快照 | 连接器、同步日志、审计追溯 |
| `AgenticSkillInvocation` | 记录一次 MCP tool 或外部 AI Skill 调用的输入、输出、权限和风险标记 | MCP / Agentic Skill Connector、审计追溯、审批流 |
| `EvidenceAuditEvent` | 记录快照、skill 调用、证据、结论和任务的生成或状态变更 | 审计追溯、同步日志、任务回看 |
| `EvidenceItem` | 从快照中抽取出的可引用事实或缺口 | 复盘模板、诊断规则、任务生成器 |
| `EvidenceRef` | 在结论或任务里引用证据的轻量结构 | `ReviewConclusion`、`Task` |
| `ReviewConclusion` | 带证据和置信度的复盘结论 | 每日复盘、投流复盘、达人复盘 |
| `ConfirmationRequest` | 对待确认问题或高风险动作的人工确认要求 | 任务台、复盘回写 |

关系上，`SourceSnapshot` 是原始证据入口，`AgenticSkillInvocation` 是外部 skill 调用记录，`EvidenceAuditEvent` 记录关键对象的生成、变更和审批活动，`EvidenceItem` 是可复用证据单元，`ReviewConclusion` 聚合多个证据形成判断，`Task.evidence_refs` 引用这些证据并把行动分派给角色。

## 5. SourceSnapshot

`SourceSnapshot` 记录“这批数据从哪里来、什么时候来、覆盖什么范围、是否完整”。第一版不要求存储完整原始数据文件，但必须能追溯到原始文件、接口响应、截图或人工表记录。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `snapshot_id` | string | 是 | 内部唯一 ID，建议使用 `snap_{source}_{YYYYMMDD_HHMM}`。 |
| `source_system` | enum | 是 | `douyin_life`、`meituan`、`xiaohongshu`、`pos`、`erp`、`scrm`、`manual_sheet`、`customer_service`、`agentic_skill`、`other`。 |
| `source_channel` | enum | 是 | `official_api`、`merchant_backend_export`、`saas_export`、`browser_cdp_export`、`manual_entry`、`screenshot`、`message_record`、`mcp_tool_call`、`agentic_skill_output`、`derived`。 |
| `source_account_id` | string | 否 | 平台账号、商家账号或 SaaS 租户 ID。 |
| `connector_type` | enum | 是 | `official_api`、`saas_api`、`browser_cdp`、`mcp_agentic_skill`、`manual_import`、`derived`。 |
| `permission_scope` | array | 否 | 本次快照使用的授权范围、角色、scope 或工具权限，例如 `ads.reporting.read`、`catalog.read`、`tableau:content:read`。 |
| `sensitive_fields` | array | 否 | 涉及手机号、客户姓名、私信、预约备注、支付信息等敏感字段时填写；未获取敏感字段也应写 `none`。 |
| `store_ids` | array | 否 | 覆盖门店；无法确定门店时为空并在质量问题中说明。 |
| `time_range_start` | datetime | 是 | 数据覆盖开始时间。 |
| `time_range_end` | datetime | 是 | 数据覆盖结束时间。 |
| `captured_at` | datetime | 是 | 抓取、导入或登记时间。 |
| `raw_uri` | string | 否 | 原始文件、对象存储、截图或日志位置。 |
| `schema_version` | string | 是 | 当前解析结构版本。 |
| `quality_flags` | array | 是 | 数据质量标记，例如 `missing_fields`、`partial_time_range`、`duplicate_rows`。 |
| `operator_note` | string | 否 | 人工导入或截图来源的说明。 |

`source_channel` 用来区分同一系统的不同数据路径。例如美团后台导出和服务商接口都可能来自 `meituan`，但授权稳定性、字段完整性和可审计程度不同，不能混为一种证据强度。MCP / Agentic Skill Connector 产生的输出也必须先落为 `SourceSnapshot`，并通过 `connector_type = mcp_agentic_skill` 与普通官方 API、SaaS API 或人工导入区分。

## 6. AgenticSkillInvocation

`AgenticSkillInvocation` 记录一次外部 AI Skill、MCP tool 或平台 agentic workflow 的调用。它不是替代 `SourceSnapshot` 的对象，而是把“谁在什么权限下调用了哪个 skill、输入了哪些证据、得到了什么输出、输出能不能推动动作”记录清楚。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `invocation_id` | string | 是 | 内部唯一 ID，建议使用 `skill_{provider}_{YYYYMMDD_HHMM}_{shortid}`。 |
| `provider` | string | 是 | 外部能力提供方，例如 `tiktok_for_business`、`openai_app`、`hubspot`、`merchant_internal_agent`。 |
| `mcp_server_id` | string | 否 | MCP server 或连接器实例 ID；非 MCP skill 可为空。 |
| `skill_name` | string | 是 | Skill 或 tool 名称，例如 `performance_analysis`、`creative_diagnostics`、`catalog_check`。 |
| `skill_version` | string | 否 | 平台或第三方提供的版本；无法取得时写 `unknown` 并在限制中说明。 |
| `tool_annotations` | object | 否 | MCP/OpenAI tool 风险提示，例如 `readOnlyHint`、`destructiveHint`、`idempotentHint`、`openWorldHint`。这些只是提示，不能替代服务端权限校验。 |
| `execution_mode` | enum | 是 | `read_only_analysis`、`generate_recommendation`、`generate_draft`、`propose_write`、`write_action`。第一版禁止直接 `write_action`。 |
| `invoked_by` | string | 是 | 发起调用的人、系统任务或复盘 workflow。 |
| `approved_by` | string | 否 | 涉及预算、投放、商品、客户触达等高风险建议时的人工批准人。 |
| `source_account_id` | string | 否 | 被调用平台或 SaaS 的账号、广告账户、商家主体或租户 ID。 |
| `permission_scope` | array | 是 | 本次调用实际可用的 scope、角色、资产权限或访问级别。 |
| `input_snapshot_ids` | array | 是 | 输入给 skill 的快照 ID；不能只写自然语言 prompt。 |
| `output_snapshot_id` | string | 是 | skill 输出落盘后的 `SourceSnapshot.snapshot_id`。 |
| `raw_request_uri` | string | 否 | 输入 payload、prompt、工具参数或审计日志位置。 |
| `raw_response_uri` | string | 否 | 原始响应、报告、草稿或审计日志位置。 |
| `confidence_policy` | enum | 是 | `suggestion_only`、`requires_source_evidence`、`can_support_hypothesis`、`requires_human_approval`。 |
| `human_approval_required` | boolean | 是 | 输出是否必须经人工确认后才能生成任务或草稿。 |
| `invoked_at` | datetime | 是 | 调用时间。 |
| `limitations` | array | 是 | 例如缺失版本、无法取得原始字段、只覆盖 TikTok Ads、未包含线下核销。 |

第一版规则：

- `execution_mode = write_action` 暂缓实现。预算修改、广告投放、商品上下架、价格库存、客户触达和达人付款相关输出只能是 `generate_draft` 或 `propose_write`。
- 只要 `tool_annotations.openWorldHint = true` 或 `destructiveHint = true`，默认 `human_approval_required = true`。
- `readOnlyHint = true` 只说明工具自称不改状态；证据模型仍要保留调用输入、输出和权限范围。
- `permission_scope` 必须写到具体资产或能力级别，不能只写“已授权”。例如 `ads.reporting.read` 比“广告权限”更可审计。
- 如果 skill 输出没有可追溯输入快照，只能生成 `data_gap` 或 `needs_confirmation` 证据，不能作为经营结论依据。

## 6.1 EvidenceAuditEvent

`EvidenceAuditEvent` 记录“谁在什么时候通过什么活动让证据链发生了变化”。它借鉴 W3C PROV 的 Entity / Activity / Agent 思路，但第一版只保留经营复盘需要的轻量字段，不做完整 RDF、血缘图或审计系统。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `event_id` | string | 是 | 内部唯一 ID，建议使用 `audit_{YYYYMMDD_HHMM}_{shortid}`。 |
| `event_type` | enum | 是 | `snapshot_captured`、`skill_invoked`、`evidence_created`、`conclusion_created`、`confirmation_requested`、`confirmation_updated`、`task_created`、`task_status_changed`、`data_gap_closed`、`manual_override`。 |
| `activity_name` | string | 是 | 人可读活动名称，例如“导入美团核销 CSV”“调用 TikTok performance_analysis skill”“店长确认退款原因”。 |
| `actor_type` | enum | 是 | `system`、`operator`、`store_manager`、`finance`、`ad_operator`、`creator_bd`、`external_skill`。 |
| `actor_id` | string | 否 | 内部用户、角色、系统任务或外部 skill 标识；无法取得时写 `unknown` 并说明限制。 |
| `target_object_type` | enum | 是 | `SourceSnapshot`、`AgenticSkillInvocation`、`EvidenceItem`、`ReviewConclusion`、`ConfirmationRequest`、`Task`。 |
| `target_object_id` | string | 是 | 被创建或变更的对象 ID。 |
| `input_object_refs` | array | 否 | 本次活动使用的输入对象，例如快照、证据、结论或任务 ID。 |
| `output_object_refs` | array | 否 | 本次活动生成的输出对象 ID。 |
| `previous_state` | object | 否 | 状态变更前的关键字段；创建事件可为空。 |
| `new_state` | object | 否 | 状态变更后的关键字段；删除或作废事件必须说明原因。 |
| `permission_scope` | array | 否 | 本次活动使用的权限范围；人工确认可写角色权限或门店范围。 |
| `approval_status` | enum | 否 | `not_required`、`pending`、`approved`、`rejected`、`overridden`。 |
| `occurred_at` | datetime | 是 | 事件发生时间。 |
| `raw_log_uri` | string | 否 | 原始日志、审批记录、表单记录、接口响应或截图位置。 |
| `limitations` | array | 是 | 审计限制，例如无法取得外部平台操作人邮箱、只保留脱敏字段。 |

第一版规则：

- 每次生成 `SourceSnapshot`、`AgenticSkillInvocation`、`ReviewConclusion`、`ConfirmationRequest` 或 `Task`，都应同步生成一条 `EvidenceAuditEvent`。
- 每次人工确认、任务状态变更、数据缺口关闭、外部建议被采纳或驳回，都必须记录 `previous_state` 和 `new_state`。
- `manual_override` 只能由明确角色触发，必须写明覆盖原因、影响对象和后续复核要求。
- 如果外部平台只能提供最终状态，不能提供类似 Google Ads ChangeEvent 的新旧值，`limitations` 必须写明“缺少变更前状态”，该事件不能单独支撑高置信度结论。
- `EvidenceAuditEvent` 只证明“发生过一次活动或状态变更”，不自动证明经营结论正确；结论仍必须引用 `EvidenceItem`。

## 7. EvidenceItem

`EvidenceItem` 是复盘可以引用的最小证据单元。它可以是一条事实，也可以是一个明确的数据缺口。

| 字段 | 类型 | 是否必填 | 说明 |
| --- | --- | --- | --- |
| `evidence_id` | string | 是 | 内部唯一 ID，建议使用 `ev_{YYYYMMDD}_{topic}_{shortid}`。 |
| `snapshot_id` | string | 是 | 来源快照 ID。 |
| `source_system` | enum | 是 | 与 `SourceSnapshot.source_system` 对齐。 |
| `source_object` | enum | 是 | `store`、`offer`、`order`、`verification`、`refund`、`ad_campaign`、`creator`、`content_asset`、`search_term`、`customer_source`、`agentic_skill_invocation`、`review`、`task`、`data_gap`。 |
| `source_object_id` | string | 否 | 来源系统中的对象 ID；无法取得时为空。 |
| `semantic_object_type` | enum | 否 | 映射后的统一经营对象类型。 |
| `semantic_object_id` | string | 否 | 映射后的统一经营对象 ID。 |
| `source_field` | string | 是 | 原始字段、指标或人工登记项。 |
| `metric_value` | number/string/boolean | 否 | 原始值或标准化后的值。 |
| `metric_unit` | string | 否 | 元、次、单、人、百分比等。 |
| `time_range` | string | 是 | 证据覆盖时间，用人可读格式保留。 |
| `evidence_type` | enum | 是 | `platform_fact`、`merchant_fact`、`manual_record`、`agentic_skill_output`、`external_recommendation`、`derived_metric`、`conflict`、`data_gap`。 |
| `interpretation` | string | 是 | 这条证据支持什么判断或暴露什么缺口。 |
| `input_evidence_refs` | array | 否 | 当证据来自 agentic skill 或 derived metric 时，记录参与生成的输入证据。 |
| `approval_status` | enum | 否 | `not_required`、`pending`、`approved`、`rejected`；外部建议和高风险动作草案必须填写。 |
| `limitations` | array | 是 | 证据限制，例如只含支付订单、不含退款后净额。 |
| `created_at` | datetime | 是 | 证据对象创建时间。 |

### 7.1 证据类型

| `evidence_type` | 含义 | 例子 |
| --- | --- | --- |
| `platform_fact` | 平台后台或官方接口给出的事实 | 抖音生活服务核销金额、美团评价数、小红书聚光消耗 |
| `merchant_fact` | 商家已有系统里的经营事实 | 收银实收、ERP 成本、SCRM 会员复购 |
| `manual_record` | 人工登记或客服记录 | 客户口述来源、电话预约来源、门店员工备注 |
| `agentic_skill_output` | 外部 MCP tool 或 AI Skill 给出的分析结果 | TikTok Agentic Hub 输出某广告计划素材疲劳判断 |
| `external_recommendation` | 外部系统生成的行动建议或草稿 | 平台 AI 建议加预算、第三方 agent 建议补 catalog 字段 |
| `derived_metric` | 从多个事实计算出的指标 | 核销率、退款率、毛利后 ROAS |
| `conflict` | 两个以上来源出现口径冲突 | 平台核销和收银实收不一致 |
| `data_gap` | 缺失、断档或无法授权的数据 | 缺少某日美团退款明细 |

`derived_metric` 必须能追溯到参与计算的输入证据；`agentic_skill_output` 必须能追溯到 `AgenticSkillInvocation` 和 `input_snapshot_ids`；`external_recommendation` 必须记录人工审批状态；`conflict` 必须列出冲突双方；`data_gap` 必须说明缺什么、影响什么判断、建议由谁补。

## 8. EvidenceRef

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

## 9. 置信度

复盘结论和任务都使用三档置信度，避免把推断写成确定事实。

| 置信度 | 定义 | 可生成的任务 |
| --- | --- | --- |
| `verified` | 至少一个关键事实来自稳定来源，且没有未解释的关键冲突 | `check`、`execute_draft`、`follow_up`、`escalate` |
| `strong_hypothesis` | 有多条证据指向同一判断，但仍缺关键确认或存在轻微口径限制 | `check`、`confirm`、`fill_data`、`execute_draft` 草案 |
| `needs_confirmation` | 证据不足、来源单一、存在冲突或主要依赖人工口述 | `confirm`、`fill_data`、`check` |

置信度不是由 AI 主观决定，而由证据组合决定。第一版可按以下规则落地：

- 只有单一人工记录，默认不高于 `needs_confirmation`。
- 只有单一 agentic skill 输出或外部 AI 建议，默认不高于 `needs_confirmation`。
- 有平台事实和商家事实互相印证，且时间范围一致，可以达到 `verified`。
- agentic skill 输出如果明确引用了平台事实、商家事实和输入快照，且只是解释原因或生成行动草稿，最多支持到 `strong_hypothesis`；要达到 `verified`，仍需事实证据本身满足验证条件。
- 有平台事实但缺退款、毛利或门店承接证据，通常是 `strong_hypothesis`。
- 有关键字段缺失或口径冲突未解释，不能标为 `verified`。
- 涉及预算、停投、达人合作费用、套餐策略、商品上下架、价格库存、客户触达或口碑风险时，即使置信度为 `verified`，仍需要人工确认后执行。

## 10. ReviewConclusion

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

## 11. ConfirmationRequest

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

## 12. 证据到任务的生成规则

从复盘结论生成任务时，证据模型提供以下硬约束：

1. `Task.evidence_refs` 至少引用 1 条 `EvidenceItem`，补数据任务可以引用 `data_gap` 证据。
2. 如果 `ReviewConclusion.confidence = needs_confirmation`，只能生成 `confirm`、`fill_data` 或 `check` 任务。
3. 如果存在未解释的 `conflicting_evidence_refs`，必须先生成 `check` 或 `fill_data` 任务，不能直接生成 `execute_draft`。
4. 如果 `recommended_actions` 来自 `external_recommendation` 或 `agentic_skill_output`，必须先检查 `AgenticSkillInvocation.human_approval_required` 和 `approval_status`。
5. 如果 `recommended_actions` 涉及预算、停投、私信、发布内容、改套餐、改库存、改价格、商品上下架、客户触达或达人付款，只能生成待审批草案，不直接执行。
6. 如果 skill 输出缺少 `input_snapshot_ids`、`permission_scope` 或 `raw_response_uri`，只能生成补证据任务，不能生成经营执行任务。
7. 任务关闭后必须回写新的证据，例如补齐后的快照、人工确认记录、整改后核销数据、新评价记录或已审批的草稿结果。
8. 任务创建、审批、状态变更和关闭都必须生成 `EvidenceAuditEvent`；没有审计事件的任务不能作为下一次复盘的“已处理”依据。

## 13. 示例

```json
{
  "snapshot": {
    "snapshot_id": "snap_douyin_life_20260629_0800",
    "source_system": "douyin_life",
    "source_channel": "merchant_backend_export",
    "source_account_id": "merchant_001",
    "connector_type": "manual_import",
    "permission_scope": ["merchant_backend_export"],
    "sensitive_fields": ["none"],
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

### 13.1 Agentic skill 输出示例

```json
{
  "agentic_skill_invocation": {
    "invocation_id": "skill_tiktok_20260712_0930_a1b2",
    "provider": "tiktok_for_business",
    "mcp_server_id": "mcp_tiktok_ads_merchant_001",
    "skill_name": "performance_analysis",
    "skill_version": "unknown",
    "tool_annotations": {
      "readOnlyHint": true,
      "destructiveHint": false,
      "idempotentHint": true,
      "openWorldHint": true
    },
    "execution_mode": "generate_recommendation",
    "invoked_by": "ad_review_20260712",
    "approved_by": null,
    "source_account_id": "ad_account_001",
    "permission_scope": ["ads.reporting.read", "creative.read"],
    "input_snapshot_ids": [
      "snap_tiktok_ads_20260712_0900",
      "snap_douyin_life_20260712_0905"
    ],
    "output_snapshot_id": "snap_agentic_skill_20260712_0930",
    "raw_request_uri": "raw/agentic_skill/20260712_0930_request.json",
    "raw_response_uri": "raw/agentic_skill/20260712_0930_response.json",
    "confidence_policy": "can_support_hypothesis",
    "human_approval_required": true,
    "invoked_at": "2026-07-12T09:30:00+08:00",
    "limitations": ["只覆盖广告账户内表现解释，未直接包含线下到店承接记录。"]
  },
  "evidence_item": {
    "evidence_id": "ev_20260712_skill_creative_fatigue_001",
    "snapshot_id": "snap_agentic_skill_20260712_0930",
    "source_system": "agentic_skill",
    "source_object": "agentic_skill_invocation",
    "source_object_id": "skill_tiktok_20260712_0930_a1b2",
    "semantic_object_type": "ad_campaign",
    "semantic_object_id": "ad_campaign_summer_001",
    "source_field": "performance_analysis.recommendation",
    "metric_value": "暂停低点击素材并补拍门店实景素材",
    "metric_unit": "recommendation",
    "time_range": "2026-07-05 至 2026-07-11",
    "evidence_type": "external_recommendation",
    "input_evidence_refs": [
      {
        "evidence_id": "ev_20260712_ads_ctr_drop_001",
        "source_system": "douyin_life",
        "source_object": "ad_campaign",
        "source_field": "ctr"
      }
    ],
    "approval_status": "pending",
    "interpretation": "外部 Skill 认为素材疲劳可能影响点击率，但缺少门店承接和核销后的利润证据，只能生成投手复核草案。",
    "limitations": ["不能证明核销下降完全由素材疲劳导致。"],
    "created_at": "2026-07-12T09:35:00+08:00"
  }
}
```

### 13.2 审计事件示例

```json
{
  "evidence_audit_event": {
    "event_id": "audit_20260712_0940_c3d4",
    "event_type": "confirmation_requested",
    "activity_name": "投流复盘生成暂停低点击素材的人工确认点",
    "actor_type": "system",
    "actor_id": "ad_review_20260712",
    "target_object_type": "ConfirmationRequest",
    "target_object_id": "confirm_20260712_ad_budget_001",
    "input_object_refs": [
      "ev_20260712_skill_creative_fatigue_001",
      "conclusion_ad_20260712_001"
    ],
    "output_object_refs": ["task_20260712_ad_check_001"],
    "previous_state": null,
    "new_state": {
      "status": "open",
      "required_from": ["ad_operator", "operations"],
      "approval_status": "pending"
    },
    "permission_scope": ["task.create", "review.generate"],
    "approval_status": "pending",
    "occurred_at": "2026-07-12T09:40:00+08:00",
    "raw_log_uri": "raw/audit/20260712_0940_confirmation.json",
    "limitations": ["外部 Skill 只提供建议，不包含线下核销后的利润确认。"]
  }
}
```

## 14. 第一版验收标准

证据模型第一版可用的标准：

- 任意一条复盘结论都能追溯到 `EvidenceItem` 和 `SourceSnapshot`。
- 任意一条外部 AI Skill 建议都能追溯到 `AgenticSkillInvocation`、输入快照、输出快照、权限范围和人工审批状态。
- 任意一次证据、结论、确认或任务状态变更都能追溯到 `EvidenceAuditEvent`，并能看到活动名称、操作者、输入对象、输出对象和关键状态变化。
- 任意一条任务的 `evidence_refs` 都能解释“为什么生成这条任务”。
- 证据不足时，系统能生成补证据或人工确认任务，而不是硬写经营结论。
- 平台事实、商家事实、人工记录、外部 Skill 输出、外部建议、推断指标和数据缺口能被区分展示。
- 下一次复盘能读取任务回写的新证据，判断上次动作是否有效。

## 15. 暂缓事项

第一版不做以下能力：

- 不实现完整数据血缘系统或复杂审计平台。
- 不要求所有平台字段一次性标准化完毕。
- 不把截图 OCR、爬虫或绕过平台规则的数据抓取作为主路径。
- 不用证据模型替代商家财务结账、平台结算或法律合规判断。
- 不把 AI 生成的解释本身当作平台事实；AI 解释只能作为外部输出引用证据，并受置信度和人工确认规则约束。
- 不接入直接执行写动作的 agentic workflow；第一版只保留分析、建议、草稿和审批。
