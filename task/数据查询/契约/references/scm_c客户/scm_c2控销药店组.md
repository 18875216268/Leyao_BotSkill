# 控销药店组（业务对象文档）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 药师帮供应链平台 |
| 板块名称 | 控销药店组（业务对象文档） |
| 页面 URL | `https://scm.ysbang.cn/web-scm-admin/web/index.html#/drugstore-management/control-drugstore-group` |
| 账号权限 | 通用（自营账号与摇钱树账号均可用） |
| 登录鉴权 | `python auth/scm_0登录器.py --reuse`；执行器自动注入 `cms_token/provideridm` 与公共参数 `ex/version/ua/lastBuildTime/platform/token` |
| CLI 执行命令 | `python scripts/scm_c客户/scm_c2控销药店组执行器.py --list-actions`（查 action）<br>`python scripts/scm_c客户/scm_c2控销药店组执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 控销药店组（业务对象文档）（scm_c客户）；完整参数与限制见下文各章节 |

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


### 控销组管理（API）

> 控销组 = 一批药店的集合。商品侧用 `isRestrict`（0 非控非禁 / 1 控销 / 2 禁销）+ `restrictGroupId` 引用控销组，实现「只让组内客户采购」或「不让组内客户采购」。
> 请求：`POST /scm-setting/saleControl/*`，`application/json`。公共参数 `ex=ControlDrugstoreGroup`（组 CRUD）/ `ControlDrugstoreGroupEdit`（组内药店）、`version=1.0.3`；鉴权见 `SKILL.md §5` 与本文 §公共参数。
> 接口清单见 `scm_c2控销药店组.md §3.2`；字段见 `scm_c2控销药店组.md §2`。

#### 1. 读取

> 分页统一用 `pageNo` + `pageSize`（三套分页体系见 本文 §分页）。

##### 1.1 控销组列表（搜索）

`POST /scm-setting/saleControl/storeGroup`

| 参数 | 说明 |
|---|---|
| `pageNo` / `pageSize` | 分页 |
| `groupName` | 组名关键字（模糊） |
| `storeName` | 包含药店名称（模糊） |
| `branchId` | 包含药店 ID |
| `groupIds` | int 数组，精确组 ID（可选） |

返回：`data.results[]`，每行 `{storeGroupId, groupName, groupDesc, storeNum, noNoverNum, overNum}`。

```json
POST /scm-setting/saleControl/storeGroup
{ "pageNo": 1, "pageSize": 10, "groupName": "", "storeName": "", "branchId": "",
  "groupIds": [], "token": "<token>", "platform": "scm-admin", "version": "1.0.3",
  "ua": "<UA>", "ex": "ControlDrugstoreGroup", "lastBuildTime": "2026-11-09 20:28" }
```

##### 1.2 组内药店列表

`POST /scm-setting/saleControl/getBranchInfoCount`（数量）与 `getBranchInfo`（列表）

| 参数 | 说明 |
|---|---|
| `storeGroupId` | 组 ID（必填） |
| `pageNo` / `pageSize` | 分页 |
| `branchId` | 药店 ID 筛选 |
| `provCode` | 药店编码筛选 |
| `storetitle` | 药店名称筛选 |

返回：`[{branchId, storetitle, provCode, addAccount, addTime}]`。

> ⚠️ 实测（摇钱树账号）：`getBranchInfoCount` 可能返回 `0` 而 `getBranchInfo` 已有数据（计数接口缓存/延迟）；以列表为准，或稍后重试。

##### 1.3 未下单药店搜索

`POST /scm-setting/saleControl/getNoOrderStore`，body `storeGroupId` + `fullName` → `data:[{drugstoreBranchId, storetitle, provCode, fullName}]`（可空数组）。

##### 1.4 其它查询

| 接口 | 参数 | 返回 |
|---|---|---|
| `allNoWsGroups` | 同 1.1 | `data` = `storeGroupId` 整数数组（无上架活动/活动全结束的组） |
| `wsCountByRG` | `groupIds:[…]` | `data` = 数字，**引用该控销组的活动数（含已下架，不只是上架）**。实测：同一组的 3 条活动全部下架后仍返回 `3` → **删组前不能只凭它判断"是否还有活口"**，需人工确认后 `--force`。页面二次确认弹窗的「N 个活动」即此值 |

## 3. 业务操作


#### 2. 写入

> 默认只读；写操作须按 `SKILL.md §5` 授权，且只对授权范围内的组执行。

##### 2.1 新建控销组

`POST /scm-setting/saleControl/editStoreGroup`，`storeGroupId: null`

```json
{ "storeGroupId": null, "groupName": "<控销组名称>", "groupDesc": "<说明描述>",
  "token": "<token>", "platform": "scm-admin", "version": "1.0.3", "ua": "<UA>",
  "ex": "ControlDrugstoreGroup", "lastBuildTime": "2026-11-09 20:28" }
```
→ `{"code":"40001","message":"添加成功","data":null}`，随后 `storeGroup` 可查到新组。

##### 2.2 编辑组名/描述

同一接口，`storeGroupId` 传非空组 ID → `修改成功`。字段与新建相同（`groupName`、`groupDesc`）。

> 若该组正被上架活动引用，页面会先弹确认框：「您当前有 N 个活动在使用该控销组，确定对该控销组进行调整吗？」。**N = `wsCountByRG({groupIds:[storeGroupId]})` 的返回值**。

##### 2.3 删除控销组

`POST /scm-setting/saleControl/delGroups`，`{"groupIds": [167794]}` → `操作成功！`（不可逆）。

##### 2.4 批量删除控销组

同 `delGroups`，`groupIds` 传多个组 ID。

##### 2.5 添加药店到控销组

三种添加方式：

**① 单个（按药店 ID）** — `POST /scm-setting/saleControl/addStoreSingle`
```json
{ "batchType": 0, "branchId": <药店ID>, "storeGroupId": <运行时取得的组ID>, ...公共参数 }
```
→ `添加成功`；ID 非法 → `40003 请输入正确的药店ID`。

**② 批量** — `POST /scm-setting/saleControl/addStoreBatch`，`batchType` 选维度：

| 维度 | `batchType` | 值字段 | 示例 | 失败明细表头 |
|---|---|---|---|---|
| 按药店 ID | `0` | `branchIdList` | `[<药店ID>]` | `["药店ID","失败原因"]` |
| 按药店编码 | `1` | `provCodeList` | `["K0560956"]` | `["药店编码","失败原因"]` |
| 按药店全称 | `2` | `storetitleList` | `["天津宝坻天宝福苑诊所"]` | `["药店名称","失败原因"]` |

```json
{ "batchType": 0, "storeGroupId": <运行时取得的组ID>, "branchIdList": [<药店ID>], ...公共参数 }
```
→ `data:{rightCount, errorCount, data:[[值,原因]], header, filename}`。

- 全称必须是系统里的**完整名称**；错误字段名 → `40003 请输入至少一个药店编码/名称`；值传字符串而非数组 → `40004 参数异常`。
- **判据必须读 `rightCount`/`errorCount`**，不能只看 `code=40001`。

**③ 单个添加未下单药店** — 先 `getNoOrderStore` 搜名称，再 `POST /scm-setting/saleControl/addNoOrderStore`
```json
{ "storeGroupId": <运行时取得的组ID>, "fullName": <药店全称>, "drugstoreBranchId": <药店ID>, ...公共参数 }
```
> 注意键名是 `drugstoreBranchId`（不是 `branchId`）。

##### 2.6 删除组内药店

| 方式 | 接口 | 参数 |
|---|---|---|
| 单个 | `POST /scm-setting/saleControl/delStoreSingle` | `branchId`、`storeGroupId` |
| 批量 | `POST /scm-setting/saleControl/delStoreBatch` | `branchIdList:[…]`、`storeGroupId` |

→ `删除成功`。

## 4. 数据导出

### 4.0 本板块导出的形态

> **异步列表导出**（进入「导出任务列表」）。
>
> **接口**：`POST /export-file/file/exportStoreGroupList/v100`
> **必需参数**：`templateType=26` + **`storeGroupId`（运行时从列表取的控销组 ID，不可写死）**
> **返回**：`{data:{recordId, providerId}}`
>
> **缺 `storeGroupId` 会报 `40003 导出数据失败,参数异常`**（实测）。
>
> **执行**：
> ```bash
> --action export --set storeGroupId=<组ID>
> ```
>
> **轮询与下载**：SCM 统一闭环（`getExportTaskRecord` → `status=3` 取 `qiniuUrl` → 带 `Referer` 下载）。
> **本板块不写自己的轮询逻辑**，按 SCM 统一规则执行。



> **⚠️ 导出限流（实测，所有 SCM 板块通用）**
>
> **同一分钟内，同类型数据最多提交 2 次**，第 3 次起报：
> `40003 导出数据失败,您在一分钟内提交多次请求,请待会再试`
>
> - **实测最多连续提交 2 次**（第 3 次起被拒）
> - 建议间隔 **≥ 75 秒**（`scm_d3` 侧实测 75 秒可连续 9 次）
> - 触发后**不要立即重试**，等 60~75 秒再提交
> - 「同类型」按导出模板区分：不同板块/不同模板可并行，同一模板严禁连发






#### 3. 导出

控销组明细走**异步导出任务**（通用导出中心），不是直接下载。

```text
# 1) 提交导出（token 必须用 `auth/scm_0登录器.py` 提供的 token，不能用 cms_token）
POST /export-file/file/exportStoreGroupList/v100
{ "templateType": 26, "storeGroupId": <运行时取得的组ID>, ...公共参数 }  # 勿照抄具体组ID
→ {"code":"40001","message":"提交导出任务成功…","data":{"recordId":<任务ID>,"providerId":<当前providerId>}}

# 2) 轮询任务
POST /export-file/file/getExportTaskRecord/v100
{ "pageNo": 1, "pageSize": 10, ...公共参数 }
→ data.exportTaskRecordPageResult.results[] 中 status=3（已完成）取 qiniuUrl

# 3) 下载
GET <qiniuUrl>（带 Referer 头）→ GBK CSV
```

- CSV 表头：`药店ID, 药店编码, 药店名称, 添加人, 添加时间`。
- 空组建议先加至少 1 个成员再导出。
- 提交限流：`40003 导出数据失败,您在十分钟内提交多次请求` → 退避 10 分钟。
- 轮询/下载细则见**本文 §4.3 导出列表 / 轮询**与 §5 下载。

### 异步导出轮询（摘要）

**任务列表**：`--action export_task_list --set pageNo=1 --set pageSize=10`
→ `data.exportTaskRecordPageResult.results[]`，**按 `recordId` 精确匹配**（列表是店铺级共享的，不能取第一条）。

| `status` | 含义 | 处置 |
|---:|---|---|
| `0` / `1` | 进行中 | 等 |
| `3` | **已完成** | 取 `qiniuUrl` 下载 |
| `4` | **中间态（不是失败）** | **等 15~30 分钟，勿重提** |
| `2` / `5` | 已过期 | 重新提交 |

**下载**：`GET {qiniuUrl}`，必须带 `Referer: https://scm.ysbang.cn/`（七牛防盗链）；CSV/**GBK**。
**限流**：同类型 1 分钟最多 **2 次**，`40003` 后等 ≥75 秒。
**完整说明**见 `references/通用/scm系统公共.md §3`。

## 5. 字段对照


#### 4. 关键字段

| 键名 | 类型 | 说明 |
|---|---|---|
| `storeGroupId` | int / null | 控销组 ID；`null`=新建 |
| `groupIds` | int[] | 删除组、`wsCountByRG` 用 |
| `groupName` / `groupDesc` | string | 组名 / 描述（描述可含换行） |
| `branchId` | int | 组内药店 ID（单加/单删） |
| `branchIdList` / `provCodeList` / `storetitleList` | int[] / string[] | 批量加（按 `batchType` 选一个） |
| `drugstoreBranchId` | int | 仅 `addNoOrderStore` 用 |
| `fullName` | string | 药店全称（未下单搜索） |
| `provCode` / `storetitle` | string | 组内药店筛选 |
| `batchType` | `0/1/2` | ID / 编码 / 全称 |
| `storeNum` / `noNoverNum` / `overNum` | int | 组内药店数 / 未结束活动数 / 已结束活动数（上架活动总数 = `noNoverNum + overNum`） |
| `templateType` | `26` | 控销组明细导出模板 |


#### 5. 错误码与安全

| 码 | 含义 |
|---|---|
| `40001` | 成功（批量以 `rightCount/errorCount` 为准） |
| `40003` | 本板块多义：`请输入正确的药店ID`、`请输入至少一个药店编码/名称`、导出非法请求/限流 |
| `40004` | `包含重复数据，请去重后提交！` / 参数异常 |

- 写操作只能作用于**授权范围内的组**；改动既有组前保留回滚信息（组名/描述/成员）与审计。
- 组被活动引用时，编辑前有二次确认提示，不可跳过。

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