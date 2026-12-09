# pms_g客户管理 · PMS 客户标签管理

## 1. 基本信息

| 项 | 内容 |
|---|---|
| **适用权限** | PMS 账号（自营/摇钱树按登录态可见 provider 动态确定），凭证 `auth/pms_0登录器.py` 注入；标签层级下拉取当前账号可见公司 |
| **板块结构** | 1 份契约 `pms_g1客户标签管理.md`，客户标签全链路（查询/字典/权限/分类/详情/导出/写操作）|
| **执行器结构** | `scripts/pms_g客户管理/pms_g1客户标签管理执行器.py`，**27 个 action**（以执行器 ACTIONS 为准）：主查询 `labelList`、详情 `labelInfo`/`customerList`、分类 CRUD、权限、导出等 |
| **响应码** | `code=40001` = 成功（操作成功），不是错误 |

## 2. 什么情况下使用

**业务本质**：给客户（药店/连锁/第三终端等）打**可自动更新的标签**——用规则定义标签（客户类型/区域/业务场景/更新形式），系统按规则圈定客户并持续更新，用于客户分层、精准触达与业务场景授权。与 `scm_c客户`（客户名单本身）不同：本板管的是**标签定义与其下客户**，不是客户主数据。

| 信号 | 典型问法 | 用哪个 action |
|---|---|---|
| 标签列表/筛选 | "查客户标签/标签列表/按分类或业务场景找标签" | `labelList` |
| 标签详情/名下客户 | "某标签包含哪些客户/标签详情/标签定义" | `labelInfo` / `customerList` |
| 分类管理 | "标签分类/新增分类/删分类" | `categoryList` / `catAdd` / `catUpdate` / `catDelete`（删前 `catCheckExistTag`）|
| 业务场景权限 | "业务场景角色/谁能管标签/场景权限" | `pageBusinessSceneRoles` / `pageMerpRolesForBusinessScene` / `saveBusinessSceneRoles` |
| 筛选项候选 | "有哪些业务场景/更新形式/供应商层级/分类" | `listBusinessScene` / `listUpdateMethod` / `providerList` / `categoryList` |
| 创建人搜索 | "按创建人筛标签/选创建人" | `getSubProviderList`（filterable+remote，需输入关键词）|
| 导出标签/客户 | "导出客户标签/导出某标签的客户" | `labelListExport` / `customerListAsyncExport` |
| 批量任务/导入进度 | "批量任务列表/导入导出进度" | `userImportLogList` |
| 新增/编辑/删除标签 | "建标签/改标签/删标签" | `addLabel` / `editLabel` / `delLabel`（写，须授权）|
| 批量上传客户 | "批量传客户进标签/模板" | `checkLabelImportBusy` → `uploadCustomerFile`（写，须授权）|

## 3. 什么情况下不能使用

| ❌ 本板块不适用 | 原因 |
|---|---|
| 查客户主数据（名单/控销组/黑名单） | 那是 `scm_c客户`；本板只管标签及其关联客户 |
| 把 `labelInfo`/`customerList` 的分页混用 | 主列表用 `page/pageSize`，详情客户列表用 `current/size`，两套不可混 |
| 时间筛选跨度超过 93 天 | 前端日期选择器限制，单组 range ≤93 天；拆 start/end 补时分秒 |
| 分类直接删除 | 必须先 `catCheckExistTag`（`beExist`），分类下有标签时不可删 |
| 写操作不授权 | `addLabel`/`editLabel`/`delLabel`/分类 CRUD/`saveBusinessSceneRoles`/`uploadCustomerFile`/`delCustomer` 均为写——须用户明确要求、留回滚、写后复验 |
| 把 `40001` 当错误 | PMS 成功码，正常读 data |
| 硬编码账号/providerId | 登录器动态注入；多公司账号由用户指定标签层级 |
| 把权限弹窗当角色树 | 是**多选角色列表**（角色名带层级命名如 `集团_商品中心_分析员`），非树结构 |

## 4. 业务名词解释

> 分两层：①核心名词（必懂）②主题词典。全量字段在契约 §5。

### 4.1 核心名词（必懂，取错就错）

| 名词 | 业务含义 / 口径边界 |
|---|---|
| **客户标签** | 用规则（客户类型/区域/业务场景/更新形式）定义、由系统圈定客户并持续更新的标记；核心字段：名称（≤20字）/层级/分类/业务场景/更新形式/区域/客户类型/备注 |
| **标签层级 / providerId** | 首个筛选项，供应商选择器，对应当前账号可见公司；`archType=1 且 isAllBind` 时取 `-1`（全部）。账号隔离关键，禁止硬编码 |
| **业务场景** | `-1`无 / `1`客户分析 / `2`CSO / `3`TMS采购 / `4`TMS运营；场景可单独授权角色 |
| **更新形式** | `1`手动 / `2`自动；自动标签按规则周期更新，状态有"更新中/已更新" |
| **更新状态** | `updateStatusList` 多选：`0`更新中 / `1`已更新 |
| **客户类型** | 9 类（全部/零售单体/第三终端/连锁总部批零一体/连锁加盟/连锁总部纯连锁/商业公司/民营医院/其他）；「全部」双写 `clientTypes`+`customerTypeList` 均为 `6666` 哨兵 |
| **指定药店ID（drugstoreFilterMode）** | 定义页三单选：`1`仅包含 / `2`仅排除 / `0`不指定 |
| **区域范围** | `areaCodeList:[0]`=全国；指定地区为编码数组 |
| **分类** | 标签分类，删除前必须 `check-exist-tag` 校验无关联标签 |
| **40001 / buildTime** | 40001=成功码；buildTime 为 PMS 构建时刻公共参数，由执行器注入 |

### 4.2 主题词典（查询与写操作族）

| 词族 | 区别要点 |
|---|---|
| **查询族** | `labelList`（主列表 page/pageSize）vs `customerList`（详情客户 current/size）；`labelInfo` 取标签定义全字段 |
| **字典族** | 业务场景/更新形式/供应商层级/分类/创建人候选；创建人是远程搜索（filterable+remote） |
| **导出族** | `labelListExport` 复用筛选去掉分页；`customerListAsyncExport` 走异步，进度进 `userImportLogList` |
| **写族** | 标签 add/edit/del、分类 add/update/delete、权限 save、客户 upload/del——全部需授权 + 回滚 + 复验 |
| **批量族** | `checkLabelImportBusy` 防并发预检；`uploadCustomerFile` multipart 上传；`userImportLogList` 进度（仅本人近 1 个月）|

## 5. 未解答疑问（引导出口）

**什么情况才查**：
- 某 action 的精确字段/枚举/请求体 → 查 `pms_g1客户标签管理.md`
- 批量上传 Excel 模板列格式、权限保存真实提交 → 契约 §7 标注为未覆盖（写风险项，需授权）
- 需要权威业务定义（标签制度/SOP）→ 查**乐药云智库**（`ly_b云智库/` 的 `search`）

**护栏**：查文档是为理解口径，不是跳过核验——写操作须授权+回滚、导出须认成功码 40001、两套分页不可混；查不到就如实说"未找到定义"，不凭字段名猜语义。
