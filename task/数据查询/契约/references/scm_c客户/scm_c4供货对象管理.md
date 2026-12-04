# 供货对象管理（业务对象文档）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 药师帮供应链平台 |
| 板块名称 | 供货对象管理（业务对象文档） |
| 页面 URL | `https://scm.ysbang.cn/web-scm-admin/web/index.html#/drugstore-management/storetype-group-management` |
| 账号权限 | 通用（自营账号与摇钱树账号均可用） |
| 登录鉴权 | `python auth/scm_0登录器.py --reuse`；执行器自动注入 `cms_token/provideridm` 与公共参数 `ex/version/ua/lastBuildTime/platform/token` |
| CLI 执行命令 | `python scripts/scm_c客户/scm_c4供货对象管理执行器.py --list-actions`（查 action）<br>`python scripts/scm_c客户/scm_c4供货对象管理执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 供货对象管理（业务对象文档）（scm_c客户）；完整参数与限制见下文各章节 |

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


### 供货对象管理（API）

> **账号归属**：通用（自营账号与摇钱树账号均可用）
> 公共参数/鉴权见 `SKILL.md §5` 与本文 §公共参数；本子板块统一 `ex = StoretypeGroupManagement`。
字段/枚举台账见 本文 §字段对照。

---

#### 1. 接口总表（7 个，全部 `POST`）

| # | 端点 | 用途 | 写? |
|---|---|---|---|
| 1 | `/scm-setting/storetypeGroup/query` | 供货对象组列表 | 否 |
| 2 | `/scm-setting/storetypeGroup/getStoretypeGroupListCountAct` | 列表计数 | 否 |
| 3 | `/scm-setting/storetypeGroup/getNoSelectAndSelectStoreType` | **动态客户类型**（含勾选态） | 否 |
| 4 | `/scm-setting/storetypeGroup/getSubType` | 客户类型（另一路，前端 JS 存在，未触发） | 否 |
| 5 | `/scm-setting/storetypeGroup/addStoretypeGroupAct` | 新增供货对象组 | **是** |
| 6 | `/scm-setting/storetypeGroup/updateStoretypeGroupName` | 改组名（不可重名） | **是** |
| 7 | `/scm-setting/storetypeGroup/setDefaultSg` | 设为默认 | **是** |

> 前端路由 `StoretypeGroupManagement`；权限 key `storetypeGroupManager`（`/scm-base/common/operation` 返回 1 = 有权限）。

---


#### 2. 显示：列表与计数

##### 2.1 R1 列表 `query`

**实测请求体**（分页默认值）：

```json
{ "pageNo": 1, "pageSize": 10, "token": "...", "platform": "scm-admin",
  "version": "1.0.3", "ua": "...", "ex": "StoretypeGroupManagement",
  "lastBuildTime": "2026-11-13 17:12" }
```

**响应** `data[]` 行字段（与页面四列一一对应）：

| 页面列 | 字段 | 说明 |
|---|---|---|
| 供货对象组ID | `id` | 数字 |
| 名称 | `groupName` | 名称；默认组另有 `isDefault=1` 标签 |
| 供货对象 | `storeSubtypes` / `storeTypes[]` | 前者为**数字拼接串**（如 `01234568`），后者为对应中文数组 |
| 上架活动：未结束/已结束 | `notOverWsNum` / `overWsNum` | 页面显示 `notOver / over` |
| （标签） | `isMax` / `isDefault` | 最大供货对象 / 默认供货对象 |

##### 2.2 R2 计数 `getStoretypeGroupListCountAct`

请求同 2.1；响应 `data.{pageNo, pageSize, totalRecord, totalPage, results:null}`。
**注意**：`results` 恒为 `null`，计数只取 `totalRecord`（实测 17 → 新增后 18）。

##### 2.3 客户类型枚举（实测确证）

`getNoSelectAndSelectStoreType` 响应 `data[]`：

| `storeType` | `storeTypeDesc` |
|---|---|
| 0 | 零售单体 |
| 1 | 第三终端 |
| 2 | 连锁总部（批零一体） |
| 3 | 连锁加盟 |
| 4 | 连锁总部（纯连锁） |
| 5 | 商业公司 |
| 6 | 民营医院 |
| 8 | 医疗器械经营店 |

- 值为**数字**，集合写法 `storeSubtypes` 用去重后的拼接串，接口提交用数组 `[int]`；
- **没有 7**；
- 响应带 `selected` 字段（`1` = 前端勾选），新增弹层**默认全选 8 种**。

---


> **清单查询（实测 `40001 success`）**：
> `POST /scm-setting/storetypeGroup/getStoretypeGroupListAct`
> 返回控件类型分组清单，供本页列表使用；对应计数接口
> `getStoretypeGroupListCountAct`。


## 3. 业务操作


#### 3. 写操作（须按 `SKILL.md §5` 授权）

##### 3.1 新增 `addStoretypeGroupAct`

**实测请求体**：

```json
{ "groupName": "agent全部01", "storeSubtypes": [0,1,2,3,4,6,8],
  "token": "...", "platform": "scm-admin", "version": "1.0.3",
  "ua": "...", "ex": "StoretypeGroupManagement", "lastBuildTime": "..." }
```

| 参数 | 含义 |
|---|---|
| `groupName` | 组名，前端 `maxlength=30` |
| `storeSubtypes` | 勾选的客户类型值数组；来自 `getNoSelectAndSelectStoreType` 的 checkbox |

> ⚠️ **服务端按类型集合去重，不按名称**：全选 `[0,1,2,3,4,5,6,8]` 与 id `185039`（全部客户）重复 →
> `40003 已存在相同药店类型的供货对象组，id:185039`。新增前须先用列表查 `storeSubtypes` 占用情况，
> 选一个未用组合（实测占用 17 种，见 本文档字段对照（§5））。
>
> 实测成功：`[0,1,2,3,4,6,8]`（去掉商业公司 5）→ `40001 添加成功`，新组 id `185042`，总数 17 → 18。

##### 3.2 改名 `updateStoretypeGroupName`

**实测请求体**：

```json
{ "id": 185039, "name": "agent校验改名", "...": "公共参数", "ex": "StoretypeGroupManagement" }
```

- 字段是 **`name`**（不是 `groupName`）；
- 前端弹层标题「编辑供货对象名称」，预填当前名；点名称旁 `svg#icon-修改` 打开；
- 重名会失败（用户要求「不可和现在的重名」）；
- 回滚：查原 `groupName` 后用同一接口反向写回。

##### 3.3 设为默认 `setDefaultSg`

**实测请求体**：

```json
{ "id": 122688, "...": "公共参数", "ex": "StoretypeGroupManagement" }
```

- 前端入口**只在 hover 行时出现**：行首 `div.link-btn`「设为默认」→ 确认弹窗
  「是否将该供货对象设置成默认？」→「确 定」；
- 当前默认组（如 `185039`）无此按钮；
- 本次仅拦截抓参，**未真实设默认**（会改变全局默认，属高风险写操作）。

---

## 4. 数据导出

本板块前端无导出入口；如需落盘请用 `--out` 保存查询响应。

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照


#### 4. 输出契约与退出码

- 成功 `code=40001`；重复类型集合 `40003`（message 给出冲突组 id）；
- 所有写操作须 `--confirm` 或显式授权；Agent 不擅自设默认；
- CLI 尚未封装本子板块，用 `--path <端点> --body '<JSON>' --ex StoretypeGroupManagement` 直连。

---


#### 5. 实测证据（2026-11-16，摇钱树权限）

| 动作 | 结果 |
|---|---|
| 列表 / 计数 | `40001`，17 组，字段与页面四列一致 |
| 动态客户类型 | `40001`，8 种、默认全选 |
| 新增全选 `[0..8]` | ❌ `40003` 与 185039 类型集合重复（未落库） |
| 新增 `[0,1,2,3,4,6,8]` | ✅ `40001 添加成功`，id `185042`，总数 18 |
| 改名 185039 | ✅ 接口生效（测试后已恢复原名「全部客户」） |
| 设为默认 | 仅 route 拦截抓参，未真实提交 |
| **双账号通用性** | 浏览器（摇钱树权限）实测 7 端点全部 `40001`；CLI `python scripts/<板块>/<文档>执行器.py --action <与 .../query 对应的 action>（ex=StoretypeGroupManagement`（自营凭证）亦 由执行器公共参数注入） `40001`，返回自营侧数据（如 id `5503`）→ **两账号体系均可用，数据天然隔离** |

---


#### 6. 已知坑

1. `storeSubtypes` 在**列表响应是字符串**，在**新增请求是数组**，勿直接透传。
2. 计数接口 `results=null`，只取 `totalRecord`。
3. 新增按类型集合去重，不按名称；全选几乎必然撞默认组。
4. 改名用 `name`，新增用 `groupName`，两个接口字段名不同。
5. 设为默认需 hover 才出现按钮，且有二次确认；不确认不发请求。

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