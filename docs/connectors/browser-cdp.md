# Browser CDP 辅助连接器策略

更新时间：2026-06-29  
核验范围：Chrome DevTools Protocol、Chrome remote debugging 安全变化、Playwright CDP 连接能力、下载与页面证据采集能力。

## 1. 结论

CDP 可以用于本项目的连接器体系，但它不应该被定义成“官方 API 连接器”，也不能被包装成绕过平台权限的爬虫。更合适的定位是：**用户本地登录、用户可见、只读优先、保留证据的浏览器辅助连接器**。

它解决的问题不是“平台不给 API，我就偷偷拿数据”，而是“商家后台本来已经允许商家查看和导出数据，助手帮助商家更稳定、更可追溯地完成取数”。官方 API 仍然是第一优先级；CDP 是 API 不完整、审批慢、服务商权限暂时拿不到时的过渡层和补充层。

## 2. 外部资料核验

| 来源 | 核验日期 | 关键事实 | 对本项目的启发 |
| --- | --- | --- | --- |
| Chrome DevTools Protocol 官方文档：https://chromedevtools.github.io/devtools-protocol/ | 2026-06-29 | CDP 是 Chrome/Chromium 暴露给开发工具的调试协议，覆盖 Page、Network、Runtime、Browser 等域。 | CDP 的能力足够支撑页面导航、网络监听、截图、下载监听和 DOM 读取，但它本质是调试协议，不是业务开放 API。 |
| Chrome DevTools Protocol Monitor：https://developer.chrome.com/docs/devtools/protocol-monitor?hl=zh-cn | 2026-06-29 | Chrome DevTools 自身也通过 CDP 与浏览器通信，可以查看 DevTools 发出的协议命令。 | 可以把 CDP 连接器设计成“浏览器操作可审计”的模式，记录使用过的协议域和动作类型。 |
| Chrome remote debugging 安全说明：https://developer.chrome.com/blog/remote-debugging-port | 2026-06-29 | Chrome 136 起调整 remote debugging 行为，使用默认用户数据目录时 `--remote-debugging-port` 和 `--remote-debugging-pipe` 不再生效，要求使用独立 `--user-data-dir`。 | 本项目必须使用独立浏览器 profile，不能连接用户日常 Chrome 默认目录；这也是账号隔离和风险隔离的产品要求。 |
| Playwright `connectOverCDP` 文档：https://playwright.dev/docs/api/class-browsertype#browser-type-connect-over-cdp | 2026-06-29 | Playwright 支持通过 CDP 连接已有 Chromium 浏览器，但文档提示该方式相比 Playwright 协议能力较低。 | 可以用 Playwright 管理 CDP 会话和页面操作，但不要把它当成完整浏览器自动化万能层。 |
| Playwright 下载处理文档：https://playwright.dev/docs/downloads | 2026-06-29 | Playwright 能等待下载事件、取得下载文件和保存路径。 | CDP 辅助连接器第一版应优先做“点导出 -> 监听下载 -> 归档原始文件 -> 记录证据”，而不是优先抓接口响应。 |

## 3. 连接器分层

本项目的连接器应分四档，CDP 位于第三档：

1. **Official API Connector**：抖音开放平台、美团开放平台、小红书开放平台。优先使用，适合稳定同步、授权审计和长期生产运行。
2. **SaaS API Connector**：聚水潭、收银系统、SCRM、飞书表格、企业微信、BI 或数据仓库。适合接商家内部经营事实。
3. **Browser-assisted CDP Connector**：用户本地浏览器登录后，助手辅助进入后台、选择条件、导出报表、监听下载、采集页面证据。
4. **Manual Import Connector**：Excel、CSV、人工登记表。作为兜底，不应成为长期主线。

CDP 的产品价值在于补齐官方 API 与真实商家后台之间的空档。它不是更强的 API，而是更贴近运营现场的取数助手。

## 4. 适合使用 CDP 的场景

### 4.1 后台报表导出

用户自己登录抖音来客、抖店、小红书千帆、小红书聚光、美团商家后台后，连接器可以在用户确认下：

- 打开指定后台页面。
- 选择门店、日期范围、订单状态、核销状态、广告账户或达人合作筛选项。
- 点击平台后台已有的导出按钮。
- 等待下载完成。
- 将原始文件归档到项目数据目录。
- 记录页面 URL、筛选条件、导出时间、文件名、文件 hash 和截图。

这是 CDP 第一版最应该做的能力，因为它和商家原有后台操作一致，风险较低，证据链清楚。

### 4.2 页面可见数据采集

当某些后台只展示汇总指标、暂不提供导出时，可以在用户确认下采集页面可见数据：

- 当前页面标题、URL、时间范围和筛选条件。
- 页面表格中的可见行。
- 页面卡片中的汇总指标。
- 页面截图。

这类数据必须标记为 `source_type: browser_cdp_visible_page`，置信度低于官方 API 和导出文件，因为页面展示可能有分页、懒加载、隐藏筛选和前端格式化。

### 4.3 网络响应辅助采集

在极少数情况下，可以监听浏览器 Network 响应来辅助识别报表数据，但必须满足四个条件：

1. 用户已经登录并可在页面上看到同类数据。
2. 只监听当前后台域名下的报表请求，不扩大到无关域名。
3. 不保存 cookie、token、authorization header 或登录凭证。
4. 文档和日志中明确记录这是浏览器辅助采集，不等同于官方 API 授权。

这类能力不应作为第一版默认能力，更适合在用户明确授权、官方 API 暂不可用、页面导出能力不足时使用。

## 5. 明确禁止

CDP 连接器不得用于：

- 绕过平台开放平台权限、验证码、风控或付费能力。
- 批量爬取平台数据。
- 偷取、保存或复用 cookie、token、session、authorization header。
- 自动发私信、自动改预算、自动发布内容、自动下单、自动核销、自动退款。
- 伪装成人类操作进行高频点击或规避限制。
- 连接暴露到公网的 remote debugging 端口。
- 默认连接用户日常 Chrome profile。

只要一个动作会改变平台侧经营状态，就不应该由 CDP 自动执行。未来如需支持，也必须走“草稿 -> 人工确认 -> 平台内用户手动执行或官方 API 审批执行”的路径。

## 6. 安全与合规要求

### 6.1 浏览器 profile 隔离

CDP 连接器必须使用独立 Chrome/Chromium 用户目录，例如：

```text
data/browser-profiles/{merchant_id}/
```

不能使用用户默认 Chrome 目录。这样做有三层理由：

- 避免读取用户日常浏览器里的个人 cookie 和浏览记录。
- 符合 Chrome 对 remote debugging 的新安全约束。
- 方便商家按项目、门店或账号隔离登录状态。

### 6.2 本地端口限制

remote debugging 只能绑定本机地址：

```text
127.0.0.1
```

不要绑定 `0.0.0.0`，不要把调试端口暴露给局域网或公网。日志中只记录端口号和会话 ID，不记录敏感请求头。

### 6.3 凭证处理

项目不保存平台账号密码，不保存登录二维码，不保存 cookie/token。浏览器 profile 中的登录态由用户本机浏览器持有，连接器只在本次用户授权的会话中辅助操作。

### 6.4 操作透明

每次 CDP 取数前，需要显示：

- 平台名称。
- 目标后台页面。
- 计划读取或导出的数据类型。
- 日期范围。
- 是否会点击导出按钮。
- 是否会截图。
- 是否会监听网络响应。

用户确认后才执行。执行结果必须生成同步日志。

## 7. 数据与证据模型

CDP 连接器输出不能直接进入复盘结论，应先转为证据对象。

建议字段：

| 字段 | 说明 |
| --- | --- |
| `source_type` | `browser_cdp_download`、`browser_cdp_visible_page`、`browser_cdp_network_response` |
| `platform` | `douyin_life`、`douyin_shop`、`meituan`、`xiaohongshu_qianfan`、`xiaohongshu_ads` 等 |
| `merchant_id` | 本项目内部商家 ID |
| `operator_id` | 发起取数的人 |
| `browser_profile_id` | 独立浏览器 profile ID |
| `page_url` | 取数页面 URL，必要时脱敏 query |
| `page_title` | 页面标题 |
| `filters` | 日期、门店、套餐、状态、广告账户等筛选条件 |
| `captured_at` | 取数时间 |
| `artifact_path` | 下载文件、截图或快照路径 |
| `artifact_sha256` | 原始文件或截图 hash |
| `confidence` | `high`、`medium`、`low` |
| `limitations` | 分页、前端汇总、字段缺失、无法确认口径等限制 |

置信度建议：

- `browser_cdp_download`：中高。用户后台导出文件可复核，但仍低于官方 API，因为导出字段和筛选条件可能受页面状态影响。
- `browser_cdp_visible_page`：中。适合辅助证据，不适合单独支撑财务口径。
- `browser_cdp_network_response`：中低。除非字段、筛选和页面展示能交叉验证，否则只能作为辅助证据。

## 8. 第一版 MVP

第一版只做“浏览器辅助导出”，不做网络响应抓取。

### 输入

- 平台：抖音生活服务、抖店、美团商家后台、小红书千帆、小红书聚光中的一个。
- 数据类型：订单、核销、退款、广告报表、团购券、达人合作报表中的一个。
- 日期范围。
- 门店或账号范围。
- 用户确认。

### 流程

1. 启动独立浏览器 profile。
2. 用户自行登录平台后台。
3. 连接器打开预设后台页面。
4. 用户确认页面和账号正确。
5. 连接器设置日期和筛选条件。
6. 连接器点击后台已有导出按钮。
7. 连接器等待下载完成。
8. 连接器保存原始文件、截图和同步日志。
9. 连接器把文件交给对应平台 parser 或人工字段映射流程。

### 输出

- 原始导出文件。
- 页面截图。
- 同步日志。
- `SourceSnapshot` 证据对象。
- 后续解析任务。

## 9. 与官方 API 的关系

CDP 不替代官方 API。一个平台连接器可以同时有两条路径：

```text
connector/douyin-life
├── official-api
└── browser-cdp
```

选择规则：

- 能走官方 API 的稳定字段，优先走官方 API。
- 官方 API 权限未开通、审核中、字段缺失时，可用 CDP 辅助导出。
- CDP 产生的数据必须保留较强证据链，并标记来源类型。
- 一旦官方 API 覆盖同类数据，CDP 路径退为校验和应急取数。

这样设计可以让项目早期接近真实商家后台，又不把长期架构绑死在浏览器自动化上。

## 10. 后续文档任务

CDP 策略应进入后续 10 个最小文件任务：

- `docs/connectors/douyin-life.md`：为抖音生活服务/抖店分别写 `official-api` 与 `browser-cdp` 两条接入路径。
- `docs/connectors/meituan.md`：为美团到店/团购/核销写后台导出与官方服务商接口的对照。
- `docs/connectors/xiaohongshu.md`：区分千帆、聚光、蒲公英的官方 API、后台导出和 CDP 可辅助范围。
- `docs/semantic-layer/evidence-model.md`：补充 `browser_cdp_*` 证据来源类型和置信度规则。

CDP 的存在会让连接器更贴近真实运营，但必须始终受证据、权限、人工确认和平台边界约束。
