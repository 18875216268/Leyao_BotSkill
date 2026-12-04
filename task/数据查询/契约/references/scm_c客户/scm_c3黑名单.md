# 黑名单（业务对象文档）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 药师帮供应链平台 |
| 板块名称 | 黑名单（业务对象文档） |
| 页面 URL | `https://scm.ysbang.cn/web-scm-admin/web/index.html#/drugstore-management/control-drugstore-group` |
| 账号权限 | 通用（自营账号与摇钱树账号均可用） |
| 登录鉴权 | `python auth/scm_0登录器.py --reuse`；执行器自动注入 `cms_token/provideridm` 与公共参数 `ex/version/ua/lastBuildTime/platform/token` |
| CLI 执行命令 | `python scripts/scm_c客户/scm_c3黑名单执行器.py --list-actions`（查 action）<br>`python scripts/scm_c客户/scm_c3黑名单执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 黑名单（业务对象文档）（scm_c客户）；完整参数与限制见下文各章节 |

**补充**

> 药帮帮聚合文档：按实际存在的「信息查询 / 业务操作 / 数据导出 / 字段对照」组织；原文内容完整保留，原标题降级为子标题。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 一级 | §3 | 业务操作 |
| 一级 | §4 | 数据导出 |
| 一级 | §5 | 字段对照 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |

## 2. 信息查询


### 黑名单管理（API）

> 黑名单是**独立全局表**，不属于任何控销组（`blackList` 不带 `storeGroupId`）。
> 两类鉴权：① `scm-setting`（JSON）用 **SCM token**；② `provider.php`（legacy 表单）用同一登录会话的 **`PHPSESSID` + `X-Requested-With`**。见 `SKILL.md §5` 与本文 §公共参数。
> 接口清单见 `scm_c3黑名单.md §3.3`；字段/值域见 `scm_c3黑名单.md §3`。

#### 1. 读取

> 分页统一用 `pageNo` + `pageSize`（三套分页体系见 本文 §分页）。

##### 1.1 搜索黑名单

`POST /scm-setting/saleControl/blackList`

| 参数 | 说明 |
|---|---|
| `keyword` | 关键字（药店名/ID 等） |
| `orderByNum` / `orderFieldNum` | 固定 `-1`（默认不排序） |
| `pageNo` / `pageSize` | 分页 |

```json
{ "keyword": "", "orderByNum": -1, "orderFieldNum": -1, "pageNo": 1, "pageSize": 20,
  "token": "<token>", "platform": "scm-admin", "version": "1.0.3", "ua": "<UA>",
  "ex": "ControlDrugstoreGroup", "lastBuildTime": "2026-11-09 20:28" }
```

返回 `data.results[]`；字段含义见 `scm_c3黑名单.md §3.1`（药店 ID / 编码 / 名称 / 地址 / 时间 / 维度 / 备注）。

##### 1.2 维度配置开关

`POST /scm-setting/saleControl/inBlackListProductTypeConfig`（无业务参数）→ `data:true`。

## 3. 业务操作


#### 2. 写入

> 默认只读；写操作须按 `SKILL.md §5` 授权，并遵守文末红线。

##### 2.1 添加

**① 按药店 ID / 编码（legacy）**

```text
POST /provider.php/SaleControl/batchAddProviderStoreWhitelist
Headers: X-Requested-With: XMLHttpRequest
         provideridm: <md5(<当前 providerId>)>
         Cookie: PHPSESSID=<有效会话>
Body(form): idtype=0&sotre_code=<药店ID或编码>   # 多行用 \n 分隔；真实样本不带 token
# → {"info":"操作成功","status":1}
```

- `sotre_code` 为服务端原拼写（**含错字，须原样**）；支持多个药店，用**换行 `\n`** 分隔（如 `1314213\n1317577\n1320169`）。
- 实测（摇钱树账号）：`idtype=0&sotre_code=<药店ID>`（**不带 token**）→ 成功入榜（1478→1479），确认无需 token。
- 缺 `X-Requested-With` 会返回整页 HTML。
- 若返回「存在空行」：**先去掉多余字段（尤其 `token`）**重试（真实样本只有 `idtype` + `sotre_code`）；仍失败再 `GET` 一次选店页建立会话上下文后重试，或改走「选店 → 添加」链路。

**② 按名称添加未下单药店（legacy）**

```text
# 1) 搜候选
POST /provider.php/Admin/SaleControl/addnoOrderStore
Body(form): storeName=<药店全称>&type=1&storeGroupId=0&token=<token>
# 返回候选（含 add_store('<id>', ...)）

# 2) 确认添加
POST /provider.php/Admin/SaleControl/doAddnoOrderStore
Body(form): id=<候选药店ID>&type=1&storeGroupId=0&token=<token>
# → {"info":"操作成功", ...}
```

**③ 选店（添加前浏览候选）**

选店页表单字段（实测）：

| 字段 | 含义 |
|---|---|
| `branch_id` | 药店 ID |
| `provider_code` | 药店编码 |
| `storeName` | 药店名称 |
| `province` / `city` / `district` | 省 / 市 / 区（区域 ID，级联同 `getCity`/`getNextArea`） |
| `branchType` | 药店状态 |
| `provider_id` | 供应商 ID（由当前凭证的 `providerId` 取得，勿硬编码） |
| `pagesize` | 每页条数 |
| `is_add` / `del_sids` / `tmp_ids` / `store_group_id` | 内部字段，一般留空 |

```text
POST /provider.php/Admin/SaleControl/providerStoreWhitelist
Body(form): branch_id=&provider_code=&storeName=
            &province=36443&city=38724&district=38828
            &branchType=&is_add=2&provider_id=<当前providerId>&pagesize=10
# → HTML 候选行（checkbox name=<id>、code、title）；选定后按 ① 添加
```

##### 2.2 删除

**① 单个删除**

```text
POST /scm-setting/saleControl/delStore
{ "storeId": 3105569, ...公共参数 }
# → {"code":"40001","message":"删除成功"}
```
> 键名是 `storeId`（整数），**不是 `branchId`**。

**② 批量删除（Excel 文件）**

弹出「批量删除」弹窗，上传 xlsx：**A 列表头 `药店ID`**，下方一行一个药店 ID；**每次不超过 3000 条**。

```text
POST /scm-setting/saleControl/batchDelBackList
Content-Type: multipart/form-data
fields:
  file = <黑名单删除.xlsx>   # 含表头「药店ID」+ ID 行
  token / platform / version / ua / ex / lastBuildTime = 公共参数
# → {"code":"40001","message":"success",
#     "data":{"rightCount":1,"errorCount":0,
#             "header":["药店ID","失败原因"],
#             "filename":"批量导入黑名单删除失败数据.xlsx"}}
```

> ⚠️ multipart 的 `file` 部分**不可显式设置 `Content-Type`**（设了会 `40002 服务器开小差`）；文件必须是 `.xlsx`（CSV 不被接受）。判据读 `rightCount/errorCount`。

##### 2.3 修改

| 内容 | 接口 | 参数 |
|---|---|---|
| 备注 | `POST /scm-setting/saleControl/updateStore` | `drugstoreBranchId`、`note` |
| 黑名单维度 | `POST /scm-setting/saleControl/updateBlackListProductType` | `drugstoreBranchId`、`blacklistProductType`（`0` 全部 / `1` 自采 / `2` 非自采） |

→ `{"code":"40001","message":"修改成功"}`。对非黑名单药店改维度 → `40003 修改失败`。
> ⚠️ 实测（摇钱树账号）：改维度返回 `40003 当前店铺不可修改黑名单维度`（账号/店铺配置限制，非参数错误）；改备注不受影响。

## 4. 数据导出

### 4.0 本板块导出的形态

> **同步导出**：调用后**直接返回文件流**，**不进入「导出任务列表」**。
>
> **判据**（实测）：响应 `summary` 含 `binary`，无 `code` 包络，**不产生 `recordId`**。
> **执行**：`--action <导出action> --out 文件.xlsx`
> **不需要轮询任务列表，也不受导出限流约束。**



#### 3. 导出

`POST /scm-setting/saleControl/exportBlackList`，参数同 `blackList`（`keyword`、`orderByNum`、`orderFieldNum`、`pageNo`、`pageSize`）。

- **直接导出**：响应体即 xlsx，`Content-Type: application/octet-stream`，`Content-Disposition: attachment; filename=黑名单药店导出列表.xlsx`；**不走导出任务列表**。
- 导出列：`药店ID, 药店编码, 药店名称, 添加时间, 备注, 黑名单维度`。

### 导出任务（本板块不适用）

> **本板块导出是同步的**：调用后直接返回文件流（`summary` 含 `binary`），
> **不进「导出任务列表」，不产生 `recordId`，无需轮询，不受导出限流约束。**

## 5. 字段对照


#### 4. 错误码与红线

| 码 | 含义 |
|---|---|
| `40001` | 成功（批量以 `rightCount/errorCount` 为准） |
| `40002` | 服务器开小差（常见于 multipart 文件被显式设 content-type / 非 xlsx） |
| `40003` | 删除失败 / 修改失败 / `当前店铺不可修改黑名单维度`（改维度受限，账号或店铺配置） |
| `40004` | 包含重复数据，请去重后提交 |

**写操作红线**：
1. 写前快照 `blackList.totalRecord` 与现有 ID 集合；
2. 仅对「基线之外、明确已知」的药店执行增/删/改；
3. 写后复验 `totalRecord` 回到基线，且除目标 ID 外无现有项被改动。

> legacy `PHPSESSID` 会过期（表现为 302 跳登录页），重新 `python auth/scm_0登录器.py --reuse` 刷新即可；一次登录同时覆盖 `scm-setting` 与 legacy。

### 动态字典与枚举（摘要）

> **值随账号配置变化，必须运行时取，禁止硬编码**（各字典的 path / 返回结构 / 参数规则见
> `references/通用/scm系统公共.md §4`；执行器未实现的用 `--path /scm-goods/xxx` 直调）。

**本板块执行器已封装 2 个**：

```text
--action getPriceTypes                  → [{priceType, priceTypeName}]  价格档位
--action getWarehouseListByProviderId   → 发货仓列表
```

**其余 11 个字典**（均在 `/scm-goods/wholesaleDrug/` 下）：
`getStoreTypeGroup`（供货对象）· `getDeliverAlones`（开单组合）· `getDiscountType`（阶梯价/赠品）·
`getBusiScopeForProvider` / `getBusiScopeList`（经营范围）· `getDeliveryProviders`（配送商）·
`getAllGroupTheme`（端口主题）· `getAreaGroupDropList`（商圈）· `wsListRankFilterOptions`（排名区间）·
`getStoreTypeGroupForClinic`（诊所供货对象）· `getStoreGroupList`（分组）

**关键规则**：

- **价格档位**：`priceType` = 导出列 `unitPriceN` 的下标 N；`priceTypeName` = 该列的 CSV 列名。
  **导出列 = 基础列（64）+ 每档一列，动态生成，禁止写死列名。**
- **档位随账号动态**：档数与代号由平台端配置，**必须运行时调 `getPriceTypes`**，禁止写死。
- **能力开关**：进入页面先调 `--action getProviderInfo4List2`，按返回决定显示哪些筛选字段/导出入口/导出列
  （字段含义见公共文档 §4.2）。

### 认证与公共参数（摘要）

> **全部由执行器核心自动注入**：`token`（取 `cms_token or token`）、`platform=scm-admin`、
> `version=1.0.3`、`ua`、`lastBuildTime`、`Referer`、`provideridm`。
> **Agent 只需 `--action <name>`，不用手工拼任何公共参数。**
>
> - **分页**：五套约定见公共文档 §2 —— `page`+`pageSize` / `pageNo`+`pageSize` /
>   `page`+`pagesize`（全小写）/ `current`+`size`。**写错参数名会被静默忽略，返回第 1 页**。
> - **状态码**：`40001` 成功 / `40000` 登录失效 / `40020` token 无效或缺 `cmsToken` / `40003` 提交过频 / `40004` 参数异常
> - **编码**：请求 UTF-8 JSON；导出 CSV 为 **GBK**
>
> **完整约定**（认证三要素 / `token` vs `cms_token` 取舍 / 请求头 / 登录流程 / 快速自检 / 分页五套归属）
> 见 `references/通用/scm系统公共.md` §1、§2、§5、§6

## 6. 问题处理


### 6.1 基本说明

若遇多轮思考且询问用户依旧无法解决的问题，则使用 GitHub 上的 **Scrapling** 项目对**目标站点**进行逆向分析：优先下载其源码，梳理其依赖以及被依赖的全景链路；然后从其前端开始拆解，逐步延伸到后端服务器、数据库等，梳理整个网页默认加载的、以及需要进一步跳转才能加载的静态与动态文本，和所有交互控件（查询按钮、分类按钮、导出按钮等各类功能按钮）对应的接口及其参数与限制。

同时建立本次用户、Agent 的会话记录文档：一边记录关键点，一边设计分析计划，一边自我审查；然后按分析计划进行分析，并规划、编写 API 文档；进一步设计测试，测试所编写 API 文档的接口与参数是否完整（按「站点信息、信息查询、业务操作、数据导出、字段对照、问题处理」六段核对），并按「用户易读、Agent 易用、链路优异」进行多维度评分与完善，最后交付用户。

### 6.2 核心原则

1. **鼓励多思考，不轻易放弃**：缺什么补什么，包括环境依赖、辅助工具等，都可自行规划。
2. **优先下载源码分析**：特别注意需要二次、三次等多次跳转才能获取的内容。
3. **源码无法分析时直接调起浏览器做 UI 实测**：不要遗漏任何界面及其子界面（二级、三级等）与多次跳转界面的功能。
4. **不重复分析，避免全量分析**：按需精准分析——仅在证实某部分不完善或确有问题时，才针对该部分取证。
5. **需要登录时告知用户**：不擅自绕过鉴权或伪造凭证。
6. **用户有单独要求时，按用户要求处理**。
7. **第一性原理**：具备针对性，有轻重、有计划执行，多维测试、严格校验。
8. **直到有 100% 把握**：保证 100% 接口及参数清晰、完善，再交付。