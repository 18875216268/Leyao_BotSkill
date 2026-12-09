# 客户标签管理 API 契约（PMS 客户管理）

> 页面：`https://pms.ysbang.cn/#/customer-management/customer-label`（PMS → 客户管理 → 客户标签管理）
> 账号隔离：文中 `<当前 providerId>`、`<标签id>` 等均为占位；`providerId`/`token`/`buildTime` 由执行器按登录态动态注入，禁止硬编码。
> 执行器：`scripts/pms_g客户管理/pms_g1客户标签管理执行器.py`（一文档一执行器，ACTIONS 与本文契约守恒）。

---

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 客户标签管理（客户管理线） |
| 页面 URL | `https://pms.ysbang.cn/#/customer-management/customer-label` |
| API 主域名 | `https://pms.leyopharm.com`；执行器按核心 `BASE_BY_PREFIX` 统一路由：`/operation-service/` 与 `/pms_operation/` 均走该域名（与 pms_cTMS 既有执行器一致）；`/pms-main/` 走登录器凭证的 PMS 基址，可用 `--base` 覆盖 |
| 账号权限 | PMS 账号按登录态可见 provider 动态确定；标签层级下拉取当前账号可见公司 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/buildTime/providerId/timestamp` |
| CLI 执行命令 | `python scripts/pms_g客户管理/pms_g1客户标签管理执行器.py --list-actions`（查 action）<br>`python scripts/pms_g客户管理/pms_g1客户标签管理执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 权限位 | `customer_tags_define`（新增/编辑/删除）、`cust_tag_export`（导出）、`cust_tag_view`（查看） |
| 说明 | 客户标签管理（pms_g客户管理）；27 个 action，查询/字典/详情/分类/权限/导出/写操作；完整参数与边界见下文各章节 |

### 1.2 公共约定

所有请求 body 自动注入公共参数：
```json
{"token": "<登录态token>", "buildTime": "<构建时刻>"}
```
- 分类/字典类接口只带公共参数；查询类带筛选 + `page/pageSize`；导出类复用筛选但**不带分页**。
- 成功码 `code=40001`（message 操作成功）；响应体 `data` 形态随端点不同。
- 所有 `providerId` 由登录态解析，**禁止硬编码**；多公司账号需用户指定标签层级。

### 1.3 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询（主列表、字典下拉、分类列表、权限列表、批量任务、详情） |
| 一级 | §3 | 业务操作（新增/编辑/删除标签、分类增删改、权限保存） |
| 一级 | §4 | 数据导出（主列表导出、客户列表异步导出、批量上传） |
| 一级 | §5 | 字段对照（筛选项、列表字段、枚举、客户类型/药店过滤） |
| 一级 | §6 | 问题处理（边界、易错点） |
| 一级 | §7 | 边界与局限 |

---

## 2. 信息查询

### 2.1 主列表 `labelList`

`POST /operation-service/customerLabel/labelList/v100`

请求体（账号值占位）：
```json
{
  "providerId": "<当前providerId>",
  "labelName": "",
  "businessSceneIds": [],
  "categoryId": "",
  "creator": "",
  "updateMethod": "",
  "updateStatusList": [],
  "ctimeStart": "", "ctimeEnd": "",
  "modifySubmitTimeStart": "", "modifySubmitTimeEnd": "",
  "updateCompleteTimeStart": "", "updateCompleteTimeEnd": "",
  "page": 1, "pageSize": 10,
  "token": "<token>", "buildTime": "<BT>"
}
```
- 筛选项 11 个（详见 §5.1）；文本 `labelName`、数字 `categoryId`（取 `category/list` 返回的数字 id）、数组 `businessSceneIds`/`updateStatusList`、标量 `creator`/`updateMethod`。
- `providerId`：单公司取当前；`archType=1 且 isAllBind` 时取 `-1`（全部）。
- 时间范围：三组 range 拆成 `xxxStart/xxxEnd`，值补 ` 00:00:00` / ` 23:59:59`；单组跨度 >93 天拦截。
- 响应：`data.list[]` + `data.count`（映射为 total）。列表行字段见 §5.2。

### 2.2 字典下拉（只读，仅公共参数）

| action | 端点 | 用途 | 返回枚举 |
|---|---|---|---|
| `providerList` | `POST /operation-service/customerLabel/provider/list/v100` | 标签层级（公司） | `{total, list:[{providerId,name}]}` |
| `listBusinessScene` | `POST /operation-service/customerLabel/listBusinessScene/v100` | 业务场景 | `-1`无 / `1`客户分析 / `2`CSO / `3`TMS采购 / `4`TMS运营 |
| `listUpdateMethod` | `POST /operation-service/customerLabel/listUpdateMethod/v100` | 更新形式（只读） | `1`手动 / `2`自动 |
| `categoryList` | `POST /operation-service/customer-label-category/list/v100` | 分类 | `[{id,name}]` |
| `labelOptions` | `POST /operation-service/customerLabel/labelOptions/v100` | 标签选项（预留端点） | 未使用 |
| `getSubProviderList` | `POST /pms-main/merpUser/getSubProviderList/v2050` | 创建人远程搜索候选（`filterable+remote`，需输入关键词加载） | 用户列表；选中后 `labelList.creator=<用户id>` |
| `getRoleTypeInfo` | `POST /pms-main/merpUser/getRoleTypeInfo/v486` | 权限弹窗角色类型信息 | 角色候选字典 |
| `getUserFavoriteList` | `POST /pms-main/merpUser/getUserFavoriteList/v1011` | 下拉附加字典 | 收藏/常用字典 |

### 2.3 分类列表（管理页）

`POST /operation-service/customer-label-category/list/v100`，body `{"name":"",token,buildTime}`；`name` 为搜索关键词。返回 `[{id,name}]`。

### 2.4 业务场景权限列表

| 端点 | 请求体 | 返回 |
|---|---|---|
| `POST /operation-service/customerLabel/pageBusinessSceneRoles/v100` | `{"page":1,"pageSize":10}` | 各场景 `{sceneId,sceneName,manageableRoles:[{roleId,roleName}]}` |
| `POST /operation-service/customerLabel/pageMerpRolesForBusinessScene/v100` | `{"isOpenPage":0}` | 全部角色候选 `{list:[{roleId,roleName}]}` |

### 2.5 批量任务列表

`POST /operation-service/customerLabel/userImportLogList/v100`，body 仅公共参数（只读，仅本人近 1 个月）。列：任务名称/申请时间/完成导入导出时间/任务进度/操作（下载）。进度文案：等待中 / 处理失败 / 标签删除任务取消 / 预计完成时间。

### 2.6 查看详情（标签详情）

列表行「查看」→ 路由 `customer-label-detail?id=<标签id>&type=1`（`type=1` 查看，`type=2` 编辑）。详情页加载两组只读接口：
- `POST /operation-service/customerLabel/labelInfo/v100`，body `{"id":<标签id>}` → 标签定义全字段（名称/层级/分类/业务场景/更新形式/区域/客户类型/备注等）。
- `POST /operation-service/customerLabel/customerList/v100`，body 见 §5.4 → 该标签下客户列表（分页 `current/size`）。

---

## 3. 业务操作（写操作 · 须用户授权 + 留回滚 + 写后复验）

> 以下均为写操作：须用户显式授权，优先建立独立测试对象验证、验证后清理，写后复验终态；不改动既有对象。

### 3.1 新增标签 `addLabel`

`POST /operation-service/customerLabel/addLabel/v100`，body = 表单 model 全字段：
```json
{
  "name": "<标签名称>",
  "providerId": "<当前providerId>",
  "categoryId": 1,
  "businessSceneIds": [],
  "updateMethod": "",
  "areaCodeList": [0],
  "clientTypes": [6666],
  "customerTypeList": [6666],
  "drugstoreFilterMode": 1,
  "remark": "",
  "token": "<token>", "buildTime": "<BT>"
}
```
返回：新标签 id（`data:<新id>`，账号动态，禁止写死）。

**必填**：`name`（≤20字）、`providerId`、`categoryId`、`areaCodeList`（区域范围）、`clientTypes`（客户类型，数组非空）、`drugstoreFilterMode`（指定药品ID，取值 `0/1/2`）。
**选填**：`businessSceneIds`（业务场景，数组）、`updateMethod`（更新形式 1手动/2自动）、`remark`（备注 ≤200字）。
**联动**：客户类型「全部」= `clientTypes:[6666]` + `customerTypeList:[6666]`（6666 为全选哨兵）；区域「全国」= `areaCodeList:[0]`，指定地区时为地区编码数组。`drugstoreFilterMode` 三值见 §5.3。

### 3.2 编辑/删除标签
- 编辑：`POST /operation-service/customerLabel/editLabel/v100`，body = 新增全字段 + `id`。
- 删除：`POST /operation-service/customerLabel/delLabel/v100`，body `{"id":<标签id>}`；UI 有二次确认。
- 详情客户列表逐条删除：`POST /pms_operation/web/customerLabel/delCustomer/pv12220`，body `{"id":<客户关联id>}`。

### 3.3 分类管理（5 端点）
| action | 端点 | body | 说明 |
|---|---|---|---|
| `categoryList` | `customer-label-category/list/v100` | `{"name":""}` | 分类列表（id/name） |
| `catAdd` | `customer-label-category/add/v100` | `{"name":"<分类名称>"}` | 新建分类（名 ≤20字） |
| `catUpdate` | `customer-label-category/update/v100` | `{"id":<id>,"name":"<分类名称>"}` | 编辑分类 |
| `catCheckExistTag` | `customer-label-category/check-exist-tag/v100` | `{"id":<id>}` | 删除前校验分类下是否有标签，返回 `{beExist:0/1}` |
| `catDelete` | `customer-label-category/delete/v100` | `{"id":<id>}` | 删除分类（beExist=1 时应拦截） |

### 3.4 业务场景权限
- 列表：`POST /operation-service/customerLabel/pageBusinessSceneRoles/v100`，body `{"page":1,"pageSize":10}` → `{list:[{sceneId,sceneName,manageableRoles:[{roleId,roleName}]}]}`。
- 角色候选：`POST /operation-service/customerLabel/pageMerpRolesForBusinessScene/v100`，body `{"isOpenPage":0}` → 全部角色列表。角色为**多选列表**（角色名含层级命名，如 `集团_商品中心_分析员`），非树结构。
- 保存：`POST /operation-service/customerLabel/saveBusinessSceneRoles/v100`，body `{"sceneId":<场景id>,"roleIds":[<角色id>...]}`。

---

## 4. 数据导出

| action | 端点 | 类型 | body | 说明 |
|---|---|---|---|---|
| `labelListExport` | `customerLabel/labelListExport/v100` | download | 复用主列表筛选条件（不含 page/pageSize） | 主列表导出，文件名 `客户标签管理导出.xlsx` |
| `customerListAsyncExport` | `pms_operation/web/customerLabel/customerListAsyncExport/v100` | POST | `{"labelId":<标签id>}` | 详情页「导出客户列表」，异步 |
| `userImportLogList` | `customerLabel/userImportLogList/v100` | POST | 公共参数 | 批量任务列表（仅本人近1个月），含进度/下载 |

异步导出进「批量任务列表」查看进度与下载链接。

批量上传客户（详情页「批量上传」）：入口先调 `POST /operation-service/customerLabel/checkLabelImportBusy/v100`，body `{"labelId":<标签id>}`，检查是否已有进行中的导入任务防并发；实际上传走 `POST /operation-service/customerLabel/uploadCustomerFile/v100`（`multipart`，写操作，需 `--file` 指定文件）。

---

## 5. 字段对照

### 5.1 主列表筛选项（11 项）
| 界面字段 | 参数名 | 形态 | 说明 |
|---|---|---|---|
| 标签层级 | `providerId` | 标量 | 登录态解析；`archType==1 && isAllBind` 时 = -1 |
| 标签名称 | `labelName` | 标量 | 模糊匹配 |
| 分类 | `categoryId` | 数字 ID | 取 `category/list` 返回的数字 id |
| 业务场景 | `businessSceneIds` | 数组 | 多选；候选取 `listBusinessScene` |
| 创建人 | `creator` | 标量 | 用户选择器，远程搜索候选取 `getSubProviderList` |
| 更新形式 | `updateMethod` | 标量 | 1/2；候选取 `listUpdateMethod` |
| 创建时间 | `ctimeStart/ctimeEnd` | 标量 | 由 `ctimeRange` 拆出 |
| 修改提交时间 | `modifySubmitTimeStart/End` | 标量 | 由 `modifySubmitTimeRange` 拆出 |
| 更新完成时间 | `updateCompleteTimeStart/End` | 标量 | 由 `updateCompleteTimeRange` 拆出 |
| 状态 | `updateStatusList` | 数组 | 多选：0更新中 / 1已更新 |
| 分页 | `page/pageSize` | 标量 | 默认 1/10 |

- 时间范围拆分：`start="<date> 00:00:00"`、`end="<date> 23:59:59"`；单组范围 >93 天拦截。

### 5.2 列表返回字段（`labelList` data.list[]）
`id`、`name`、`providerId/provider`（层级）、`ctime/createBy/labelCreatorUserId`、`modifySubmitTime/updateBy`、`updateCompleteTime`、`updateStatus/updateStatusDesc`（状态）、`customerNum`、`vipFlag`、`beShowDeleteBtn/beShowEditBtn`（按后端权限返回）、`categoryId/categoryName`、`businessSceneList`、`updateMethod/updateMethodDesc`、`remark`、`areaCodeList/areaList`（区域，树形）、`businessIdsStr`。
`data` 另含 `list`、`count`（映射为 total）。

### 5.3 枚举
| 枚举 | 取值 |
|---|---|
| 业务场景 | -1 无业务场景 / 1 客户分析 / 2 CSO / 3 TMS采购 / 4 TMS运营 |
| 更新形式 | 1 手动 / 2 自动 |
| 客户类型（界面顺序） | 全部 / 零售单体 / 第三终端 / 连锁总部（批零一体）/ 连锁加盟 / 连锁总部（纯连锁）/ 商业公司 / 民营医院 / 其他；「全部」传 6666 |
| 指定药店ID（`drugstoreFilterMode`） | `1`=仅包含 / `2`=仅排除 / `0`=不指定（注意与界面「仅包含/仅排除/不指定」展示顺序一致，但数值与顺序不同） |
| 区域范围 | `areaCodeList:[0]`=全国；指定地区为编码数组 |

### 5.4 客户列表（`customerList`，详情页）
入参 `{"keyword":"","providerId":"<当前>","labelId":<标签id>,"current":1,"size":10}`；分页用 `current/size`（非 page/pageSize，注意区分）。

---

## 6. 问题处理与易错点

1. **两套分页参数**：主列表用 `page/pageSize`，详情客户列表用 `current/size`，不可混用。
2. **导出不带分页**：`labelListExport` 复用筛选但去掉 page/pageSize，导出全部命中。
3. **时间字段 6 个**：三组 range 拆成 start/end，跨度 ≤93 天；日期要补时分秒。
4. **双 id 哨兵**：客户类型「全部」同时写 `clientTypes` 与 `customerTypeList` 两个字段，均为 6666；区域全国为 `[0]`。
5. **categoryId 传数字 ID**：界面显示名称，请求体传 `category/list` 返回的数字 id。
6. **分类删除前校验**：先 `check-exist-tag`（`beExist`），有标签时不可删。
7. **权限角色为多选列表**：弹窗为角色多选列表（角色名带层级命名如 `集团_商品中心_分析员`），`roleIds` 为选中角色 ID 数组；非树结构。
8. **操作列默认隐藏**：列表操作列 `is-hidden`，查看/编辑/删除按钮需通过 DOM 或展开才可见（`beShowEditBtn/beShowDeleteBtn` 由后端权限控制）。
9. **labelOptions 未使用**：`labelOptions/v100` 当前前端无调用点，属预留端点。
10. **写操作纪律**：所有新增/编辑/删除/权限保存必须先授权、留回滚、写后复验。

---

## 7. 边界与局限

- 写端点（`addLabel`/`editLabel`/`delLabel`/分类 CRUD/`saveBusinessSceneRoles`/`uploadCustomerFile`/`delCustomer`）须用户显式授权 + `--confirm-write`；测试用独立对象、测后清理复验终态。
- 未覆盖：批量上传 Excel 模板列格式、`saveBusinessSceneRoles` 真实提交、`labelOptions` 调用点——如需使用须先核验，不臆断。
- 93 天跨度校验：date picker 限制可选范围，超范围无法提交。
- 每页条数/下一页：参数结构 `page/pageSize` 明确，虚拟表格逐项交互为次要路径。
- 真实账号 ID/姓名/LY 号不入文档，`providerId`/`token`/`buildTime` 由执行器按登录态动态注入。
