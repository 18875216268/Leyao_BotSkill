# 销售报表（业务对象文档）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 药师帮供应链平台 |
| 板块名称 | 销售报表（业务对象文档） |
| 页面 URL | `https://scm.ysbang.cn/web-scm-admin/web/index.html#/statistic-analysis/sale-report-pro/new-sale-report` |
| 账号权限 | 通用（自营账号与摇钱树账号均可用） |
| 登录鉴权 | `python auth/scm_0登录器.py --reuse`；执行器自动注入 `cms_token/provideridm` 与公共参数 `ex/version/ua/lastBuildTime/platform/token` |
| CLI 执行命令 | `python scripts/scm_d数据/scm_d1销售报表执行器.py --list-actions`（查 action）<br>`python scripts/scm_d数据/scm_d1销售报表执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 销售报表（业务对象文档）（scm_d数据）；完整参数与限制见下文各章节 |

**补充**

> 药帮帮聚合文档：按「信息查询 / 业务操作 / 数据导出 / 字段对照」组织；原文内容完整保留，原标题降级为子标题。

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


### 销售报表（API）

> 子板块：数据 → **销售报表**（页面 `#/statistic-analysis/sale-report-pro/new-sale-report`）。
> **账号归属**：通用（自营账号与摇钱树账号均可用）
> 请求约定同 `scm_d1销售报表.md §3`；**本模块与品种分析的最大差异：时间参数是 Unix 秒时间戳**，不是日期字符串。
> 参数与字段来自真实抓包（接口抓包）+ 前端源码列定义 + 用户提供的参考文档三方核对。

#### 1. 总览

**6 种统计方式只用 2 个端点**（靠 `groupEnum` 区分）：

| 统计方式 | `groupEnum` | 端点 | 表格数据容器 |
|---|---|---|---|
| 按天统计 | `DAY` | `suppliersDateMonthWeekAreaActivity` | `data.dateMonthWeekList[]` |
| 按周统计 | `WEEK` | 同上 | `data.dateMonthWeekList[]` |
| 按月统计 | `MONTH` | 同上 | `data.dateMonthWeekList[]` |
| 按区域统计 | `AREA` | 同上 | `data.dateMonthWeekList[]` |
| 按活动类型统计 | `ACTIVITY` | 同上 | `data.activityList[]` |
| 按药店统计 | `PHARMACY` | **`suppliersDrugstoreTable`** | `data.list[]` |

**查询结果 = 两套数据**：
- **数据1（维度图）**：销售/优惠/退款三类共 **10 个 `suppliers*` 端点**，各返回一条/多条折线。按药店统计**无维度图**。
- **数据2（表格）**：上表两个端点的列表数据容器。
- 另有**访客数据**独立子页（`visitorDataChart`）。

---


#### 2. 读取

##### 2.1 读取接口总表

| # | 接口 | 用途 | 关键业务参数 |
|---|---|---|---|
| R1 | `saleReport/suppliersDateMonthWeekAreaActivity` | 数据2·主表（天/周/月/区域/活动） | `groupEnum`、`startTime`、`endTime`、`pageNo`、`pageSize` |
| R2 | `saleReport/suppliersDrugstoreTable` | 数据2·按药店表 | `groupEnum:"PHARMACY"` + 同筛选 + 分页 |
| R3 | `saleReport/suppliersTotalAmount` | 数据1·销售总额 | `groupEnum`、`startTime`、`endTime` |
| R4 | `saleReport/suppliersNetPurchase` | 数据1·净销售总额 | 同上 |
| R5 | `saleReport/suppliersSalesOrder` | 数据1·订单数 | 同上 |
| R6 | `saleReport/suppliersPStore` | 数据1·采购药店数 | 同上 |
| R7 | `saleReport/suppliersNewPStore` | 数据1·新增采购药店数 | 同上 |
| R8 | `saleReport/suppliersDrugNum` | 数据1·动销品种数 | 同上 |
| R9 | `saleReport/suppliersPlatformDiscountAmount` | 数据1·专享补贴金额 | 同上 |
| R10 | `saleReport/suppliersTotalCouponsAmount` | 数据1·商家优惠券金额 | 同上 |
| R11 | `saleReport/suppliersCouponsNum` | 数据1·商家优惠券数量 | 同上 |
| R12 | `saleReport/suppliersRefundAmount` | 数据1·客户退款金额 | 同上 |
| R13 | `saleReport/visitorDataChart` | 访客数据图表 | 无 |
| R14 | `saleReport/getSubType` | 活动类型/药店类型字典 | 无 |
| R15 | `provider/getWarehouseList` | 分仓字典（**注意前缀是 `/scm-goods/provider/`**） | 无 |
| R16 | `afterSaleBase/getChildAreas` | 区域级联（**与品种分析共用，不重复计入本子板块**） | `parentId` |

> 全部 `POST`；body 需带公共参数（`token`/`platform`/`version`/`ua`/`ex`/`lastBuildTime`），**`ex` = `NewSaleReportNested`**。
> **端点计数口径**：本子板块 **18 个**＝读取 15（R1~R15）＋ 导出 3（E1~E3）；R16 与品种分析共用（登记在品种分析侧），不重复计。

##### 2.2 主表（R1，5 种统计方式）

###### 2.2.1 请求与筛选

```json
{
  "groupEnum": "DAY",
  "startTime": 1793894400, "endTime": 1794499199,
  "subType": [], "wholesaleTypes": [], "areaCode": [], "warehouse": <主仓warehouseCode>,
  "pageNo": 1, "pageSize": 10
}
```

| 界面筛选项 | 参数 | 类型 | 说明 |
|---|---|---|---|
| 统计方式 | `groupEnum` | str | `DAY`/`WEEK`/`MONTH`/`AREA`/`ACTIVITY`/`PHARMACY` |
| 选择时间 | `startTime` / `endTime` | **int（Unix 秒）** | 如 `1793894400` ≈ 2026-11-06 00:00:00 |
| 选择区域 | `areaCode` | int[] | 省/市/区码数组，级联源 R16 |
| **活动类型** | **`subType`** | int[] | 值域 R14（`getSubType`） |
| **药店类型** | **`wholesaleTypes`** | int[] | 值域同 R14；**名字易误解，它管的是药店类型** |
| 分仓 | `warehouse` | int | R15 的 `warehouseCode`（`<主仓warehouseCode>` 主仓 / `<虚拟仓warehouseCode>` 虚拟仓） |
| 药店名称 | `storeName` | str | **仅按药店统计**，模糊 |

> 三个筛选参数**相互独立**：活动类型=`subType`、药店类型=`wholesaleTypes`、分仓=`warehouse`。源码 state 为 `{groupEnum, areaCode:[], subType:[], storeName:"", warehouse:void 0, wholesaleTypes:[]}`。

**响应 `data` 结构**：

| 键 | 含义 |
|---|---|
| `dateMonthWeekList[]` | 表格数据（`DAY`/`WEEK`/`MONTH`/`AREA`） |
| `activityList[]` | 表格数据（`ACTIVITY`） |
| `list` | 另一份列表（按药店端点用；主表通常为空） |
| `count` | 行数（如 7 天 → `7`） |
| `warehouseFlag` / `warehouseList` / `warehouseName` | 分仓开关与字典 |

###### 2.2.2 天 / 周 / 月 / 区域 表格字段（`dateMonthWeekList[]`）

| UI 列 | 字段 | 实测样例（DAY） |
|---|---|---|
| 日期 / 周 / 月 / 区域 | `key` | `"2026-11-06"` / `"2026年第45周"` / `"2026年11月"` / `"云南省"` |
| 销售总额 | `totalAmount` | 1828404.09 |
| 净销售总额 | `wsCash` | 1770377.76 |
| 订单数 | `orders` | 4931 |
| 采购药店数 | `purchasingStores` | 2998 |
| 新增采购药店数 | `newPurchasingStores` | 74 |
| 动销品种数 | `activeVarieties` | 4408 |
| 商家优惠券金额 | `discountAmount` | 4345.94 |
| 商家优惠券数量 | `couponNum` | 140 |
| 退款金额 | `refundAmount` | 44148.39 |
| 专享补贴金额 | `platformSubsidyAmount` | 9500.9 |

> 用户规格写「按区域统计、按活动类型统计**无**新增采购药店数」——实测区域行仍返回 `newPurchasingStores`，字段存在就取，是否展示以界面为准。

###### 2.2.3 按活动类型表格字段（`activityList[]`）

| UI 列 | 字段 |
|---|---|
| 活动类型 | `wholesaleType` |
| 销售总额 | `totalAmount` |
| 订单 | `orders` |
| 动销品种数 | `activeVarieties` |
| 退款金 | `refundAmount` |
| 专享补贴金 | `platformSubsidyAmount` |
| 净销售总额 | `wsCash` |
| （采购药店数） | `drugstoreBranchIdCount` |

> 本次抓包未触发 `ACTIVITY`（`activityList` 为空），上表字段取自参考文档的前端源码列定义（同一接口 `data.activityList`）。

##### 2.3 按药店统计（R2）

```json
{
  "groupEnum": "PHARMACY",
  "startTime": <按统计周期换算的Unix秒>, "endTime": <按统计周期换算的Unix秒>,
  "areaCode": [], "subType": [], "wholesaleTypes": [],
  "storeName": "", "pageNo": 1, "pageSize": 10
}
```

> ⚠️ 上方为**常规全量示例**：`areaCode`/`subType`/`wholesaleTypes` 留空。实测抓包曾带 `[13,14,15]`/`[8,0]`/`[5,1,4]`（仅统计特定区域/活动类型/药店类型），仅在用户指定对应筛选时才填。

**响应**：`data.list[]`（`count` 为总行数，需翻页）+ `data.dateMonthWeekList`/`activityList`（该模式为空）。

| UI 列 | 字段 | 实测样例 |
|---|---|---|
| 药店编码 | `providerCode` | `K0353615` |
| 药店ID | `drugstoreBranchId` | 2771024 |
| 药店名称 | `storeTitle` | 沈阳军创大药房有限公司兴华南街店 |
| 药店类型 | `subTypeStr`（码值 `subType`） | 零售单体 / 0 |
| 省 | `province`（码 `provinceAreaCode`） | 辽宁省 / 21 |
| 市 | `city`（码 `cityAreaCode`） | 沈阳市 / 2101 |
| 销售总额 | `totalAmount` | 14660.8 |
| 订单数 | `orders` | 2 |
| **购药品种** | **`drugType`** | 1 |
| 商家优惠券金额 | `discountAmount` | 0.0 |
| 商家优惠券数量 | `couponNum` | 0 |
| 净销售总额 | `wsCash` | 14225.87 |

> **「购药品种」= `drugType`**（源码列定义 `dataIndex:"drugType"` 已确认），**不是** `activeVarieties`。这是本表最容易取错的一列。

##### 2.4 维度图（数据1，10 个端点）

**统一响应骨架**：`data` 有 4 个槽位，**按指标填充其中一个/多个**（不是每个都填）：

```json
{
  "totalData":     {"name": "...", "type": "line", "data": [{"col": "2026-11-06", "value": 1828404.09}]},
  "list":          [{"name": "主仓", "type": "line", "data": [...]}, {"name": "虚拟仓", ...}],
  "newStoreData":  {"name": "...", "type": "line", "data": [...]},
  "instrumentData": null
}
```

| 维度 | 端点 | 填充槽位 | `totalData.name` 实测 |
|---|---|---|---|
| 销售数据 | `suppliersTotalAmount` | `totalData` + `list`(2 条分仓) | 本公司采购总金额 |
| 销售数据 | `suppliersNetPurchase` | `totalData` + `list` | 本公司净采购总额 |
| 销售数据 | `suppliersSalesOrder` | `totalData` + `list` | 本公司销售订单 |
| 销售数据 | `suppliersPStore` | `totalData` + `list` | 本公司采购药店 |
| 销售数据 | `suppliersNewPStore` | **`newStoreData`**（totalData/list 为 null） | 新增采购药店 |
| 销售数据 | `suppliersDrugNum` | `totalData` + `list` | 本公司动销品种数 |
| 优惠数据 | `suppliersPlatformDiscountAmount` | 仅 `totalData` | 本公司专享补贴金额 |
| 优惠数据 | `suppliersTotalCouponsAmount` | 仅 `totalData` | 本公司商家优惠券金额 |
| 优惠数据 | `suppliersCouponsNum` | 仅 `totalData` | 本公司商家优惠券数量 |
| 退款数据 | `suppliersRefundAmount` | 仅 `totalData` | 本公司商家客户退款金额 |

- 折线点结构统一为 `{col, value}`：`col` 是标签（天=日期、周=`2026年第45周`、月=`2026年11月`、区域=省名），`value` 是数值。
- `list[]` 是**分仓拆分**（主仓 / 虚拟仓两条线），只有 5 个销售指标给；优惠/退款类与 `NewPStore` 为 `null`。
- `instrumentData` 本次全部 `null`，未见填充场景。
- **按药店统计（PHARMACY）没有维度图**，不要调这 10 个端点。

##### 2.5 访客数据（R13）

```json
{}   // 仅公共参数
```
→ `data.list = [{ addDate: "2026-11-02", addDateStr: "2026/11/02", userNum: 8914 }]`（`userNum` = 当日访客数）。

> 页面点「访客数据」进入独立子页；导出见 §3 的 `exportVisitorData`。**该接口不吃筛选参数**（无时间/区域入参），返回全量。

##### 2.6 字典

| 接口 | 请求体 | 返回 |
|---|---|---|
| R14 `getSubType` | `{}` | `{"0":"零售单体","1":"第三终端","2":"连锁总部（批零一体）","3":"连锁加盟","4":"连锁总部（纯连锁）","5":"商业公司","6":"民营医院","8":"医疗器械经营店"}` |
| R15 `getWarehouseList` | `{}` | `[{id, whName:"主仓", warehouseCode:<主仓warehouseCode>, isMasterWarehouse:1}, {whName:"虚拟仓", warehouseCode:<虚拟仓warehouseCode>, ...}]` |
| R16 `getChildAreas` | `{"parentId": 0}` | `[{area_code:"11", area_name:"北京市"}, ...]`（逐级传父级 `area_code`） |

> `getSubType` 同时供「活动类型」(`subType`) 与「药店类型」(`wholesaleTypes`) 两个下拉；两个参数值域相同但**分开传**。

---

## 3. 业务操作

本板块为纯查询板块，前端无业务操作（写）入口。

## 4. 数据导出

### 4.0 本板块导出的形态

> **同步导出**：调用后**直接返回文件流**，**不进入「导出任务列表」**。
>
> **判据**（实测）：响应 `summary` 含 `binary`，无 `code` 包络，**不产生 `recordId`**。
> **执行**：`--action <导出action> --out 文件.xlsx`
> **不需要轮询任务列表，也不受导出限流约束。**



#### 3. 导出

均为 `POST`，**同步返回 xlsx 二进制流**（`application/octet-stream`，实测文件名如「按天统计明细数据导出.xlsx」），非异步任务、无 `code` 包络。

| # | 接口 | 导出对象 | 请求要点 |
|---|---|---|---|
| E1 | `saleReport/suppliersDateMonthWeekAreaActivityExport` | 当前统计方式的主表 | `groupEnum` + 全部筛选 + 时间，**无分页**（导全部） |
| E2 | `saleReport/suppliersDrugstoreTableExport` | 按药店统计表 | `groupEnum:"PHARMACY"` + 筛选 + 时间，无分页 |
| E3 | `saleReport/exportVisitorData` | 访客数据 | 仅公共参数 |

E1 常规导出请求体（时间按统计周期换算，筛选留空=全量）：

> ⚠️ 实测抓包样本带 `startTime:1793462400`（写死历史日期）、`areaCode:[13,14,15,21]`/`subType:[8,0]`/`wholesaleTypes:[1]`（特定筛选），勿当模板照抄。

```json
{ "groupEnum": "DAY", "startTime": <按统计周期换算的Unix秒>, "endTime": <按统计周期换算的Unix秒>,
  "areaCode": [], "subType": [], "wholesaleTypes": [] }
```

> 导出与列表必须传**同一组筛选**，否则导出的不是当前查询结果（用户要求"直接导出对应查询出来的数据"）。

---

### 导出任务（本板块不适用）

> **本板块导出是同步的**：调用后直接返回文件流（`summary` 含 `binary`），
> **不进「导出任务列表」，不产生 `recordId`，无需轮询，不受导出限流约束。**

## 5. 字段对照


#### 4. 枚举

| 项 | 取值 |
|---|---|
| `groupEnum` | `DAY` 按天 / `WEEK` 按周 / `MONTH` 按月 / `AREA` 按区域 / `ACTIVITY` 按活动类型 / `PHARMACY` 按药店 |
| `subType`（活动类型）/ `wholesaleTypes`（药店类型） | `0` 零售单体 / `1` 第三终端 / `2` 连锁总部（批零一体）/ `3` 连锁加盟 / `4` 连锁总部（纯连锁）/ `5` 商业公司 / `6` 民营医院 / `8` 医疗器械经营店 |
| 主表 `key` | 天 `"2026-11-06"` / 周 `"2026年第45周"` / 月 `"2026年11月"` / 区域 省名 |
| `warehouse` | `<主仓warehouseCode>` 主仓 / `<虚拟仓warehouseCode>` 虚拟仓（动态取 R15） |
| `ex` | `NewSaleReportNested` |
| 时间 | **Unix 秒时间戳**（`startTime`/`endTime`） |

---


#### 5. 已知坑与待确认

1. **时间参数是 Unix 秒**：`startTime`/`endTime` 传时间戳（与品种分析的 `dateRange` 字符串完全不同）。跨天边界用 `00:00:00` → `23:59:59` 换算。
2. **「活动类型」= `subType`、「药店类型」= `wholesaleTypes`**：名字与直觉相反，`wholesaleTypes` 不是"活动类型"。另有独立分仓参数 `warehouse`。
3. **两个端点承载 6 种统计方式**：`PHARMACY` 必须走 `suppliersDrugstoreTable`，传 `groupEnum:PHARMACY` 调主表拿不到药店数据。
4. **主表按统计方式换数据容器**：`DAY/WEEK/MONTH/AREA` 取 `dateMonthWeekList[]`，`ACTIVITY` 取 `activityList[]`；**不要固定读一个键**。
5. **维度图槽位不固定**：常规 5 个销售指标给 `totalData`+`list`（分仓 2 条），`NewPStore` 只给 `newStoreData`，优惠/退款只给 `totalData`。渲染前先判空，否则 `null.data` 报错。
6. **「购药品种」= `drugType`**（按药店表），不是 `activeVarieties`——实测该行 `drugType:1`、无 `activeVarieties` 键。
7. **按药店统计无维度图**，且必须分页（`count` 是总行数，`list` 只是当前页）。
8. **访客接口不吃筛选**：`visitorDataChart` 仅公共参数，返回全量按天访客。
9. **导出是同步文件流**：直接落盘二进制，不要按 JSON 解析；导出与列表需同参数。
10. **`getWarehouseList` 在 `/scm-goods/provider/` 前缀**，不在 `saleReport/` 下（`saleReport/getWarehouseList` 不存在）。
11. **`ACTIVITY` 模式的字段**（`activityList[]`）本次抓包未触发，字段名取自参考文档源码列定义，首次使用建议先跑一次 `groupEnum:"ACTIVITY"` 核对。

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