# 乐药云智库 API（知识库检索与导出）

> **页面**：`https://leyohrai.helplook.net/`

> **账号归属**：通用（集团 AI 知识库）

**快速执行：** `python scripts/ly_b云智库/ly_b1云智库API执行器.py --list-actions`

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | 乐药云智库（helplook 知识库平台） |
| 板块名称 | 乐药云智库 |
| 页面 URL | `https://leyohrai.helplook.net/` |
| 账号权限 | 通用（集团 AI 知识库） |
| 登录鉴权 | `python auth/ly_0登录器.py --reuse`（执行器自动注入 `Authorization: Bearer` / `x-auth-token`，无需手工拼头） |
| CLI 执行命令 | `python scripts/ly_b云智库/ly_b1云智库API执行器.py --list-actions`（查 action）<br>`python scripts/ly_b云智库/ly_b1云智库API执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 按需查询兜底（云智库永不蒸馏、查询结果不回写知识卡）；**支持导出单篇为 PDF**（异步任务） |

> **用途**：云智库是**知识库**，用于「流程/制度/应知应会」类检索，不是业务数据源。
> 登录：`python auth/ly_0登录器.py --status`；未登录返回 `LOGIN_REQUIRED`，不自动扫码。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 二级 | §2.1 | 连接与鉴权 |
| 二级 | §2.2 | 接口总表（15 个 action） |
| 二级 | §2.3 | 请求/响应明细 |
| 二级 | §2.4 | CLI action 一览 |
| 二级 | §2.5 | **参数与限制（翻页/排序/缺参/响应结构）** |
| 一级 | §3 | 业务操作 |
| 一级 | §4 | 数据导出（**导出 PDF**） |
| 一级 | §5 | 字段对照 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |

## 2. 信息查询

### 2.1 连接与鉴权

| 项 | 值 |
|---|---|
| 站点 | `https://leyohrai.helplook.net` |
| 只读域名 `BASE_GET` | `https://api-get.helplook.net` |
| AI 问答域名 `BASE_API` | `https://api.helplook.net` |
| tenant_id | `8980`（**所有接口必带**，缺失会返回测试站数据） |
| uuid | `iKMAE54kytaWpL7Z401jh`（客户端固定标识，搜索必带） |
| 请求头 | `x-auth-token`（登录器 token）+ `Referer: {SITE}/` + 浏览器 UA + `Accept: application/json` |

### 2.2 接口总表（15 个 action，覆盖前端全部只读能力）

| # | action | 方法 | 路径 | 用途 | 关键参数 |
|---|---|---|---|---|---|
| 1 | `search` | GET | `/foreground/tannant/search-tannant` | 关键词搜索 | `keyword`、`page`、`pagesize`、`uuid`、`search_item=all` |
| 2 | `categories` | GET | `/foreground/content/get-list` | 一级栏目（也是登录校验） | `data_type=1` |
| 3 | `category_tree` | GET | `/foreground/content/get-category-list` | **分类树**（比一级栏目更细） | — |
| 4 | `category_docs` | GET | `/foreground/content/get-list-by-category` | **按分类取文档**（分页） | `slug`、`page`、`pagesize` |
| 5 | `detail` | GET | `/foreground/content/get-content` | 文档详情（HTML 正文） | `slug` |
| 6 | `tags` | GET | `/foreground/content/get-tag` | 标签列表 | — |
| 7 | `tag_docs` | GET | `/foreground/content/get-content-by-tag` | 按标签取文档 | `tag_name`、`page`、`pagesize` |
| 8 | `sections` | GET | `/foreground/content/get-section-list` | 文档章节（锚点）列表 | `slug` |
| 9 | `section_content` | GET | `/foreground/content/get-content-by-section` | 按章节取正文片段 | `slug` |
| 10 | `versions` | GET | `/foreground/content/get-version-list` | 版本历史 | `slug` |
| 11 | `read_history` | GET | `/foreground/content/user-read-list` | 我的阅读记录 | `page`、`pagesize` |
| 12 | `share_auth` | GET | `/foreground/content/share-auth` | 生成分享私链 | `content_id` |
| 13 | `export_pdf` | **POST** | `/foreground/content/export-pdf` | **提交导出 PDF 任务** | body `{content_id}` → `taskId` |
| 14 | `task_status` | GET | `/foreground/content/status` | 轮询导出任务 | `task_id` |
| 15 | `stream` | GET | `/foreground/chats/stream`（`BASE_API`） | AI 问答（SSE 逐 token） | `question`（`token` 自动注入） |

> **未纳入**（写操作，避免误触）：`feedback/save`、`feedback/score`、`feedback/upload`、`content/incr-click`、`tannant/change-language`。

### 2.3 请求/响应明细

#### 2.3.1 `search` 搜索

```bash
--action search --set keyword=出库 --set page=1 --set pagesize=10
```
- `data.list[]`：`name`（**含 `<em>` 高亮，需剥离**）、`slug`、`type`（`1`=目录 / `2`=文档）、`summary`（常为 `null`）
- `data.total`、`data.page`、`data.page_size`
- 分页：`total_pages = (total + pagesize - 1) // pagesize`

#### 2.3.2 `categories` / `category_tree` 栏目与分类

```bash
--action categories            # 一级栏目：list[] {name, slug, type, id} + expand_all
--action category_tree         # 分类树（层级更细）
--action category_docs --set slug=8wLGik --set pagesize=20
```
- `categories` → `data = {list, expand_all}`
- **`category_tree` → `data` 直接是 `list`（不是 `{list:...}`）**，实测 **1501 组**，每项 `{id, name, slug}`
- `category_docs` → `data = {list, total, page, page_size}`（结构同 search）

#### 2.3.3 `detail` 详情

```bash
--action detail --set slug=cgxvb4yqlknxhfmw
```
- 返回 **30 个字段**（见 §5.1），核心：`id`（数字，导出用）、`slug`、`name`、`content.content`（HTML）、`tags`、`update_time`
- 正文里的图片/附件是 `https://resource-wangsu.helplook.net/...` 直链

#### 2.3.4 `tags` / `sections` / `versions`

```bash
--action tags                                   # 标签列表
--action sections --set slug=<slug>              # 章节锚点
--action versions --set slug=<slug>              # 历史版本
```

#### 2.3.5 `stream` AI 问答

```bash
--action stream --set question=出库流程是什么
```
- **`token` 由执行器自动注入**（`defaults` 里是 `token=@token`，核心从凭证取），无需手传
- `tannant_id=8980`、`content_ids=`（可空）同样有默认
- SSE 流式，**逐 token** 返回（每行 `data: <片段>`），遇到 `[REASONING START]` 表示开始推理
- 超时建议 120 秒；`--out` 落盘的是 SSE 原文（非 JSON，需自行按 `data:` 拆行）

### 2.4 CLI action 一览

| action | 参数 | 说明 |
|---|---|---|
| `search` | `keyword`、`page`、`pagesize` | 关键词搜索 |
| `categories` | — | 一级栏目 |
| `category_tree` | — | 分类树 |
| `category_docs` | `slug`、`page`、`pagesize` | 按分类取文档 |
| `detail` | `slug` | 文档详情 |
| `tags` | — | 标签列表 |
| `tag_docs` | `tag_name`、`page`、`pagesize` | 按标签取文档 |
| `sections` | `slug` | 章节列表 |
| `section_content` | `slug` | 按章节取正文 |
| `versions` | `slug` | 版本历史 |
| `read_history` | `page`、`pagesize` | 阅读记录 |
| `share_auth` | `content_id` | 生成分享私链 |
| `export_pdf` | `content_id` | 提交导出（返回 taskId） |
| `task_status` | `task_id` | 轮询导出状态 |
| `stream` | `question` | AI 问答（SSE） |

通用参数：`--out <file>`（响应落盘）、`--dry-run`、`--timeout`、`--no-auto-login`

### 2.5 参数与限制（实测，2026-11-21）

> 以下全部为**实测数据**，不是推断。改参数前先看这一节。

#### 2.5.1 翻页

| 参数 | 取值 | 实测行为 |
|---|---|---|
| `page` | **从 1 开始** | `page=0` → 返回 0 条且 **`total` 变成 0**（假空结果）；`page` 超出末页 → 返回 0 条但 `total` 仍正确 |
| `pagesize` | 1~1000 | 无硬上限：`pagesize=1000` 直接返回全部 231 条（搜索）/ 200 条（分类请求 200 时返回 200） |
| 建议 | `pagesize ≤ 100` | 超过后单次响应体变大，无收益 |

**末页计算**：`total_pages = ceil(total / pagesize)`；搜索「出库」total=231、pagesize=10 → 24 页（第 24 页只有 1 条）。

#### 2.5.2 排序：**不支持**

对 `search` 与 `category_docs` 逐一实测 9 个候选参数名，**结果顺序全部不变**：

```text
sort=add_time / sort=update_time / order=desc / order=asc
order_by=add_time / orderBy=add_time / sort_by=add_time
sortType=desc / direction=desc / sort_field=add_time
→ 全部无效（顺序与基线完全一致）
```

**结论**：前端 JS 里的 `sort`/`order`/`desc` 均为库代码（Vue 响应式、SQL 高亮），不是接口参数。
**需要排序时由 Agent 侧处理**（取回后在本地按 `add_time`/`update_time`/`user_read_num` 排）。

#### 2.5.3 `search_item` 不生效

`all` / `content` / `title` / `doc` / `catalog` / 不传 —— **六种取值 total 全部 = 231**。
保留该参数只为兼容前端，**传任意值等价**。

#### 2.5.4 缺参行为（危险项）

| 缺少参数 | 实测结果 | 危险度 |
|---|---|---|
| `tannant_id` | `code=506 访问的站点不存在` | 安全（明确报错） |
| `keyword` | **不报错，返回全量结果** | ⚠️ 高 |
| `slug`（分类） | **不报错，返回该租户全部文档**（实测 total=12556） | ⚠️ **极高** |
| `uuid` | 不报错，正常返回 | 低（可省略） |

> **务必显式传 `slug`/`keyword`**：漏传不会报错，而是返回上万条，容易一次拉爆上下文。

#### 2.5.5 响应结构不一致（易踩）

| 接口 | 成功响应 | 失败响应 |
|---|---|---|
| `search`、`category_docs` | `{"data":{list,total,page,page_size}}` —— **无顶层 `code`** | `{"code":1000,"msg":"缺少参数X"}` |
| `get-content`、`get-category-list` 等 | `{"code":200,"msg":"Success","data":{...}}` | 带非 200 的 `code` |

**判定成功的正确写法**：`"data" in resp and (resp.get("code") in (None, 200))`，不能只判 `code == 200`（搜索成功时没有 `code`）。

> **取全量数据用 `--out`**：JSON 响应会**直接落解析后的对象**（`{data,msg,code}`），免二次解析；
> 非 JSON（如 `stream` 的 SSE）则落 `{status,content_type,bytes,text}`。

#### 2.5.6 大数据量板块

| 分类 slug | 名称 | 文档总数 |
|---|---|---|
| `8wLGik` | 公司介绍 | **12556** |

单分类可达上万篇，`category_docs` 必须分页取，禁止一次 `pagesize=999999`。


## 3. 业务操作

本板块为**纯查询**板块，前端无写操作入口。
未纳入的写接口（反馈/评分/阅读计数/切换语言）不在执行器 action 里，避免误触。

## 4. 数据导出

**支持导出单篇文档为 PDF**（异步任务，约 2 秒完成）。

```bash
# ① 提交（content_id 取自 detail 的 data.id，数字）
--action export_pdf --set content_id=486908
→ {"data":{"taskId":"export_pdf_8980_6b01472859d7b","isComplete":"0","status":"0"}}

# ② 轮询（1~2 秒间隔，上限 10 次）
--action task_status --set task_id=export_pdf_8980_6b01472859d7b
→ {"data":{"isComplete":"1","status":"1",
   "result":{"cdn_url":"https://resource-wangsu.helplook.net/.../整散出库流程_xxx.pdf",
             "filename":"整散出库流程_xxx.pdf"}}}

# ③ 下载 cdn_url（带 Referer: {SITE}/）
```

**坑**：
- `content_id` 是**数字 id**，传 `slug`/`string_id` 会报 `code=1 文章不存在`
- 必须是 **POST + JSON body**，GET 传参一律失败
- 目前**只支持单篇导出**，无批量/整库导出接口

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照

### 5.1 `detail` 响应字段（30 个，平台级元数据）

| 字段 | 类型 | 说明 | 用途 |
|---|---|---|---|
| `id` | int | 内容 ID | **导出必用**（`content_id`） |
| `string_id` | str | 短 ID | — |
| `slug` | str | URL 标识 | **详情/搜索/分类必用** |
| `name` | str | 标题 | 展示 |
| `type` | int | `1`=目录 `2`=文档 | 过滤 |
| `status` | int | 状态 | — |
| `parent_id` / `parent_name` / `parent_slug` / `parent_type` | — | 父节点信息 | 定位所属栏目 |
| `order` | int | 排序 | — |
| `cover` / `cover_alt` | str | 封面图与替代文本 | — |
| `desc` | str | 描述 | 摘要 |
| `website` / `contact` | str | 官网/联系方式 | — |
| `seo_title` / `seo_keyword` / `seo_desc` | str | SEO 元信息 | — |
| `author` | str | 作者 | — |
| `published_time` / `add_time` / `update_time` | int | 发布时间戳 / 创建 / 更新 | 判断新旧 |
| `corp_auth_id` / `verify_code_auth_id` | int | 访问控制 ID | 权限判断 |
| `editor_type` | int | 编辑器类型 | — |
| `tags` | array | 标签列表 | 分类检索 |
| `content.content` | str | **HTML 正文** | 正文提取 |
| `user_read_num` | int | 阅读数 | 热度参考 |
| `is_auth` | int | 是否需授权 | 权限判断 |

### 5.2 字段入库判定

| 判定项 | 结论 |
|---|---|
| 字段数量 | 30 个，**全站共用一套**（不是每板块一套） |
| 字段语义 | 平台元数据（id/slug/seo_*/cover），**非业务指标**（无金额/数量/维度） |
| 检索需求 | 用户问「出库流程」→ 用 `search`/`category_tree`，不会问「slug 字段在哪」 |
| **结论** | **不入 `fields` 表**（文档 §5.1 写全即可）；`docs`/`cards` 照常入库供路由 |

### 5.3 错误/状态码

| 错误/状态 | 含义 | 动作 |
|---|---|---|
| `LOGIN_REQUIRED` | 未登录 | `python auth/ly_0登录器.py --reuse`，AI 不代扫码 |
| `TOKEN_EXPIRED` / `code=507` | token 失效 | 重跑登录器；CLI 自动重登并重试一次 |
| `code=1 文章不存在` | `content_id` 传错（传了 slug） | 改用 `detail` 返回的数字 `id` |
| `code=506 站点不存在` | 缺 `tannant_id` | 所有接口必带 `tannant_id=8980` |
| `code=1000 缺少参数 X` | 缺必填参数 | 按 message 补 |
| `code=518 task_id 不能为空` | 轮询没带 `task_id` | 用 `export_pdf` 返回的 taskId |
| `NETWORK_ERROR` | 网络/超时 | 检查网络与域名可达性，重试 |
| `BUSINESS_ERROR` | 业务错误 | 读 message 并按参数复核 |

退出码：`0=成功`；`1=业务错误`；`2=参数错误`；`3=需要登录`；`4=网络/超时`。

> 公共池 API（`https://lyzsk.cfdaili.top/api/pool`）是另一套知识池服务，不是云智库 API，本技能不纳入；云智库查询结果永不蒸馏进知识卡。


## 6. 问题处理

**目标站点**：`https://leyohrai.helplook.net/`

### 6.1 基本说明

若遇多轮思考且询问用户依旧无法解决的问题，则使用 GitHub 上的 **Scrapling** 项目对**目标站点**进行逆向分析：优先下载其源码，梳理其依赖以及被依赖的全景链路；然后从其前端开始拆解，逐步延伸到后端服务器、数据库等，梳理整个网页默认加载的、以及需要进一步跳转才能加载的静态与动态文本，以及所有交互控件（查询按钮、分类按钮、导出按钮等各类功能按钮）的接口及其参数和限制。

同时建立本次用户、Agent 的会话记录文档：一边记录关键点，一边设计分析计划，一边自我审查；然后按分析计划进行分析，并规划、编写 API 文档；进一步设计测试，测试所编写 API 文档的接口与参数是否完整（按「站点信息、信息查询、业务操作、数据导出、字段对照、问题处理」六段核对），并按「用户易读、Agent 易用、链路优异」多维度评分完善，最后交付。

**本板块已做过的逆向**：前端 JS `cdn-customer.helplook.net/_hl/BGJxD_tY.js` 里提取到 30 个 `/foreground/*` 接口，本文已覆盖全部只读能力；记录见 `任务区/云智库api文档/`。

### 6.2 核心原则

1. **鼓励多思考，不轻易放弃**：缺什么补什么，包括环境依赖、辅助工具等，都可自行规划。
2. **优先下载源码分析**：特别注意需要二次、三次等多次跳转才能获取的内容。
3. **源码无法分析时直接调起浏览器做 UI 实测**：不要遗漏任何界面及其子界面（二级、三级等）与多次跳转界面的功能。
4. **不重复分析，避免全量分析**：按需精准分析——仅在证实某部分不完善或确有问题时，才针对该部分取证。
5. **需要登录时告知用户**：不擅自绕过鉴权或伪造凭证。
6. **用户有单独要求时，按用户要求处理**。
7. **第一性原理**：具备针对性，有轻重、有计划执行，多维测试、严格校验。
8. **直到有 100% 把握**：保证 100% 接口及参数清晰、完善，再交付。

### 6.3 实测发现的三个坑（2026-11-21）

#### 坑 1：`category_docs` 返回的 `slug` 可能失效（`code=526`）

实测：`category_docs` 里同一批文档，有的 slug 可用、有的不可用。

| 文档 | 分类里的 slug | `detail` 结果 |
|---|---|---|
| 常用发票异常问题处理 | `chang-yong-fa-piao-yi-chang-wen-ti-chu-li` | ✅ 正文 4733 字符 |
| OA预算功能介绍 | `yu-suan-xiang-guan-OA-cao-zuo`（**与标题不符**） | ❌ `code=526` |

**原因**：文档改名后，分类索引里的旧 slug 未同步。

**兜底方案（实测）**：
- `id` / `content_id` / `string_id` **都不能替代 slug**（服务端忽略，返回父栏目「公司介绍」）
- `check-slug` 对无效 slug 也返回 `result:"1"`，**无法用来预检**
- **唯一可行**：`code=526` 时，用 `search --set keyword=<文档名>` 重新拿到有效 slug

```bash
# 遇到 526 时的正确姿势
--action search --set keyword=OA预算功能介绍 --set pagesize=3
```

#### 坑 2：PDF 下载必须对中文 URL 做 percent-encode

`export_pdf` 返回的 `cdn_url` 含中文文件名（如 `整散出库流程_xxx.pdf`），直接请求会抛：

```text
UnicodeEncodeError: 'ascii' codec can't encode characters
```

**正确做法**：

```python
import urllib.parse, urllib.request
safe = urllib.parse.quote(cdn_url, safe=":/?=&%#")
urllib.request.urlopen(urllib.request.Request(safe, headers={"Referer": SITE + "/"}))
# 实测：398.9 KB 下载成功
```

#### 坑 3：`category_tree` 的 `data` 是数组

见 §2.3.2。取数时不要假设 `data.list`。

