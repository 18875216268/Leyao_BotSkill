# 商品平台数据 API 契约（仅自营）

> 页面：PMS 商品基础信息弹窗「平台数据 / 市场数据」；同源能力亦见于新品引入页。
> 执行器：`scripts/pms_e商品管理/pms_e2商品平台数据执行器.py`（一文档一执行器，ACTIONS 与本文端点守恒）。
> 模块标识 `module=variety_data`（新品引入入口为 `prod_pull`，同一接口族，数据口径一致）。
> 账号值与 ID 均为占位，由登录态注入或用户指定，禁止硬编码；地区、商品分类等由后端动态下发，禁止硬编码。

---

## 1. 文档信息

### 1.1 站点与调用约定

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 适用权限 | **仅自营账号可用（强权限边界）**：摇钱树、SCM 等非自营账号不适用本板 |
| 板块 | 商品平台数据（商品管理线） |
| API 主域名 | `https://pms.ysbang.cn`（执行器 `--base` 可覆盖） |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动注入 `token`/公共参数 |

**响应码**：`40001` 成功（`message=操作成功`，该系统特例，勿按 0 判断）；`40003` 缺参数/过频；`40004` 参数值非法。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 前置与配额 |
| 一级 | §3 | 平台数据接口 |
| 一级 | §4 | 市场数据接口 |
| 一级 | §5 | 控件参数 |
| 一级 | §6 | 边界与易错 |

---

## 2. 前置与配额

### 2.1 前置：drugId

本板全部接口以 `drugId`（药师帮ID）定位商品。若用户未给出 `drugId`，用任一已知标识（商品名称/批准文号/商品编码/乐药编码）先到同目录 `pms_e1商品基础信息.md` 主查询反查——具体字段与反查方法见该册。**本册不重复定义反查端点。**

### 2.2 查询配额

`POST /api/drugs/getPlatformDataTimes/v394`，form，参数 `drugCode=<药品编码>`。

- 不带 `isAdd`：查剩余次数，无副作用，返回 `{roleTimes, lessTimes}`。
- 带 `isAdd=1`：扣减次数（每日 20 次，重复查看同一商品也扣）。
- 默认只查不扣；扣减须显式传 `isAdd=1`，勿无谓调用。次数为账号动态数据。

---

## 3. 平台数据接口

### 3.1 五项核心指标

`POST /api/statistics/getDrugSaleStoreNumberForChart/v394`，JSON body：

| 参数 | 说明 |
|---|---|
| `id` | drugId |
| `areaId` | 地区ID，默认空 |
| `countType` | 统计方式：1=天 / 2=周 / 3=月 |
| `dateType` | 固定 `5` |
| `date` | `<yyyyMMdd>-<yyyyMMdd>` |
| `dateStart`/`dateEnd` | `<yyyy-MM-dd>` |
| `noBusiOrder`/`noSecKillOrder` | 固定 `1` |
| `chatType` | 曲线类型 1..5 |

`chatType` ↔ 指标：`1`=客户数、`2`=交易均价、`3`=在售店数、`4`=销售数量、`5`=销售额。响应 `data[]:{date,value,providerValue}`，取 `value`；`providerValue` 是本公司对比序列。`chatType=3`（在售店数）在部分前端指标下拉中缺失，但接口支持，走 API 可取全五项。

### 3.2 推荐指数

`POST /api/drugs/getDrugRecommendIndex/v394`，form，参数 `drugId`、`drugCode`，响应 `data.index`。

### 3.3 地区候选

`POST /api/Index/getUserAreaGroup/v436`，JSON，公共参数，返回 `areaId`/`areaName`/`areaCode`/`providerId[]`。地区为账号动态，禁止硬编码；统计接口默认 `areaCode=0`、`areaId=0`（全国）。

---

## 4. 市场数据接口

三个接口固定参数 `areaCode=0`、`areaId=0`、`drugId`、`sourceType=0`（JSON body）：

| 接口 | 端点 | 响应 |
|---|---|---|
| 市场采购曲线 | `POST /api/statistics/getLineChartDataByDrugId/V436` | `pchStoreDataList`/`pchPriceDataList`/`pchCostDataList`/`pchAmountDataList`（采购店数/均价/金额/数量）|
| TOP10 供应 | `POST /api/statistics/getTopDataByDrugId/V436` | `dataList[]:{providerName,cost,percent,storeCnt,price}` + `totalCost`/`percent`/`totalStoreCnt`/`avgPrice` |
| 市场总体 | `POST /api/statistics/getMarketOverallDataByDrugId/V436` | `sampleStoreCnt`/`onSaleStoreCnt`/`salesStoreCnt`/`pchStoreCnt` 及百分比 |

平台五项（客户数/交易均价/销售数量/销售额/在售店数）与市场采购四项（采购店数/均价/金额/数量）构成同构对照。

---

## 5. 控件参数

- 日期范围默认近 90 天（今日-89天~今日，跨度≤90天，相对当天计算，禁止写死日期）。
- 统计方式 `天/周/月` → `getDrugSaleStoreNumberForChart.countType=1/2/3`。
- 市场 tab 统计范围近 30 天；平台 tab 近 90 天。
- 市场三接口 `sourceType=0`，地区默认全国。

---

## 6. 边界与易错

- 成功码是 `40001` + `message=操作成功`，勿按 0 判断。
- `getPlatformDataTimes` 带 `isAdd=1` 会扣每日配额，重复查看也扣；默认查询不带 `isAdd`。
- 商品基础字段（批准文号/商品名/厂家/规格）由 `pms_e1商品基础信息.md` 提供，本册不重复定义。
- 市场 tab 仅支持药品类，非药可能有误差；`providerName` 原始数据带脱敏，勿当固定值。
- 日期、地区、商品分类均由后端动态下发或相对当天计算，禁止硬编码。
