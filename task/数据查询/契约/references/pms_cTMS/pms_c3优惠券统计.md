# 优惠券统计 API（仅自营）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 优惠券统计 |
| 页面 URL | `https://pms.ysbang.cn/` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/__module__/module/appversion/platform/timestamp` |
| CLI 执行命令 | `python scripts/pms_cTMS/pms_c3优惠券统计执行器.py --list-actions`（查 action）<br>`python scripts/pms_cTMS/pms_c3优惠券统计执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 优惠券统计（pms_cTMS）；完整参数与限制见下文各章节 |

**补充**

> **仅自营可用**。药帮帮聚合文档：按实际存在的「信息查询 / 业务操作 / 数据导出 / 字段对照」组织；原文完整保留。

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


### 优惠券统计 API 文档（完全独立版 · 可照此开发）

> 页面：`https://pms.ysbang.cn/#/tms/coupon-statistics`
> 依据：前端源码与真实 HTTP 请求双向核对。
> **自包含**：鉴权/公共参数/错误码/全部枚举/字段名（前端界面名=源码字段名=API参数名三者一致）/参数模板/真实响应/调用顺序/公式说明全在此文。
> 三个 Tab：优惠券使用统计(usage) / 子公司地区汇总(summary) / 优惠券查看(view)。

---


> **框架内自包含副本** ｜ token 由调用方通过 `--token`/`PMS_TOKEN`/`--state-file` 传入；本包不登录、不读父凭证仓库。
> `buildTime` 通过 `--build-time` 可选传入（默认 `2026-11-17 18:42:50`）；凭证/构建异常只报错，不自行登录。
> 原始归档已剥离（实测身份与过程路径不随包，以本副本为准）。

### PMS TMS 三板块 API 总览与调用指南（面向 Agent）

> 依据：前端源码与真实 HTTP 请求双向核对。
> 适用：让不懂代码的人通过 Agent 完成数据查询与导出；写操作须用户授权 + 留回滚信息 + 写后复验（框架红线）

#### 一、通用约定（三板块一致）

##### 1. 真实服务域名与路径
- 页面入口：`https://pms.ysbang.cn/#/tms/...`（前端 SPA，hash 路由）
- **API 实际域名**：`https://pms.leyopharm.com`（部分老接口仍在 `https://pms.ysbang.cn`，如 `/pms-main/coupon/...`）
- 接口前缀两类：
  - `/operation-service/...`（业务服务，v100 版本）
  - `/pms_operation/web/...`（PMS 操作服务，导出/统计，pv1070 / pv29230 版本）

##### 2. 鉴权与公共参数（所有接口必带）
实测每个请求 body 都自动注入：
```json
{"token": "<登录态 token>", "buildTime": "<BT>"}
```
- `token`：由调用方通过 `--token`/`PMS_TOKEN`/`--state-file` 传入（子包不登录、不读父凭证仓库）
- `buildTime`：前端构建时刻字符串（源码 `79851.D()` 注入）；由 `--build-time` 可选传入，默认 `2026-11-17 18:42:50`；若 token 有效却 40006/40007，请调用方提供其页面当前 buildTime
- **源码已确认的注入逻辑**（app.js module 79851，此前 ⚠️ 现已攻克）：
  - `token` 来源 `T()` = `vuex getters.token || sessionStorage.getItem("token")`
  - `D()` 同时把 token 写入 **body 和 header**；body 每个 string 参数做 `.trim()`
  - `/operation-service/` 前缀额外注入 header `Authorization: Bearer <token>`（三板块促销接口均属此类）
  - 层公共头 `N()`：`__module__`/`module`（路由 meta.module）、`appVersion:"14.30.1"`、`platform:"web"`、`timestamp`（秒级）——前端增强，服务端非强制
  - **Agent 直连最小必需**：body 带 `token`+`buildTime`，header 带 `token`（实测即成功）
- **调用方式**：用本包 `scripts/pms_cTMS/pms_c3优惠券统计执行器.py`（urllib 标准库）发送 POST 到 API 域名，body 带 `token`+`buildTime`、header 带token；token 由调用方传入（--token/PMS_TOKEN/--state-file）

##### 3. 统一响应格式
```json
{"code": "40001", "message": "操作成功/请求成功", "data": {...}}
```
- `code=40001`：PMS 的成功码（**不是错误**，与 SCM 一致）
- 列表分页字段：促销两板块用 `data.list` + `data.count`；优惠券统计用 `data.records` + `data.total`；导出任务列表用 `data.list` + `data.count`，返回前前端改写为 records/total

##### 4. 导出机制（重要）
促销费用/促销活动的导出是**异步任务**，不是直接返回文件：
1. 调导出接口 → 返回 `exportInfoId` / `lineUpNumber`（排队号）/ `estimateTime`
2. 到「批量任务列表」查任务：`/operation-service/promotion-activity-export-task/list`，带 `fileType`（206=促销费用，207=促销活动）
3. 任务 `fileStatus=0` 导出中，完成后 `url` 出现下载链接
优惠券统计的导出是**同步下载**（`Ay.download`，直接返回文件流）

##### 5. 时间/格式约定
- 促销两板块：时间 `YYYY-MM-DD HH:mm:ss`；默认最近 30 天（活动）/ 最近 30 天（费用）
- 优惠券统计：日期 `YYYY-MM-DD`；`timeType` 时间类型（支付时间/出库时间，实测默认 2）

#### 二、三板块速查

| 板块 | 页面 | 核心查询接口 | 核心导出接口 | 详细文档 |
|---|---|---|---|---|
| 促销费用管理 | `#/tms/promotion-cost-management` | `POST /operation-service/promotion-expense/page/v100` | `POST /pms_operation/web/pms/promotion-expense/export/v100`（异步） | [references/pms_cTMS/pms_c1促销费用管理.md](references/pms_cTMS/pms_c1促销费用管理.md) |
| 促销活动管理 | `#/tms/promotion-activity-management` | `POST /operation-service/promotion-activity/page/v100` | `POST /pms_operation/web/pms/promotion-activity/export/pv29230`（异步） | [references/pms_cTMS/pms_c2促销活动管理.md](references/pms_cTMS/pms_c2促销活动管理.md) |
| 优惠券统计 | `#/tms/coupon-statistics` | `POST /pms_operation/web/coupon/couponStatisticsTable/pv1070`（Tab1）+ 2 个 Tab 接口 | `POST /pms_operation/web/coupon/couponStatisticsExport/pv1070`（同步） | [references/pms_cTMS/pms_c3优惠券统计.md](references/pms_cTMS/pms_c3优惠券统计.md) |

#### 三、典型场景（Agent 操作指南）

##### 场景 1：查促销费用列表
1. 确认调用方 token 已传入
2. POST `/operation-service/promotion-expense/page/v100`，body = 默认模板（见 01 文档 §3.1）+ token/buildTime
3. 读 `data.list[]`，字段如 `expenseCode`（费用ID）、`expenseName`、`amount`、`availableAmount`

##### 场景 2：导出促销活动数据
1. POST `/pms_operation/web/pms/promotion-activity/export/pv29230`，body = 查询参数去掉 page/pageSize + `fileName`
2. 记下 `exportInfoId`
3. POST `/operation-service/promotion-activity-export-task/list`，body 带 `fileType:207`，找到该任务，`fileStatus` 完成后取 `url` 下载

##### 场景 3：查优惠券使用统计
1. POST `/pms_operation/web/coupon/couponStatisticsTable/pv1070`（明细表）和 `couponStatisticsTotal/pv1070`（汇总卡），body = 统计模板（见 03 文档）
2. 表字段 `couponName`/`taxAmount`/`orderNum`/`discount` 等

##### 6. 统一错误码表（源码 module 79851 `S`，已确认）
| code | 含义 | Agent 处理 |
|---|---|---|
| 40001 | 成功 | 正常读 data（不是错误） |
| 40005 | 未登录 | 凭证失效，报错并请调用方提供新凭证 |
| 40006 / 40007 | 无权限 / token过期 | 凭证失效，报错并请调用方提供新凭证 |
| 40050 | 功能鉴权拒绝 | 账号无该接口权限，停止 |
| 40000 | 版本升级 | 前端 reload，稍后重试 |
| 40003 / 42054 / 45600 | 参数错 / 自定义错误 / 业务停止推进 | 读 message |
| 52080 | 告警（含禁采名单弹窗） | 读 message/data |
| HTTP≠200 | 网关/网络层错误 | 重试或检查网络 |

#### 四、红线与注意事项
- **写操作（新增/编辑/结束/导入）只描述接口，不实际执行**；本文档写操作章节供了解，Agent 执行前必须取得用户授权并说明影响
- 费用/活动的"新增"是复杂表单（含商品明细、客户圈选、金额校验），见各板块文档写操作章节
- 导出假成功：`lineUpNumber` 只是排队成功，需到批量任务列表确认 `fileStatus`
- 空筛选导出：促销两板块默认带了公司/时间范围，要全量导出须显式清空这些字段
- token 注入逻辑已从 app.js module 79851 完整提取（见 §2），首轮此项 ⚠️ 已消除

#### 五、证据与局限性
- 所有接口路径来自 webpack chunk 源码（module ID 见各文档），请求/响应模板来自真实 HTTP 请求实测（2026-11-17）
- 未实测：写操作（红线）、token 刷新逻辑（源码见 79851 `FedLogOut` 分支，未实际触发）
- 仍存不确定性（已尽力，非臆测）：`dimension` 子公司值源码=1 但未抓到该维度实测响应；部分深层字典接口完整响应未逐一实测

#### 0. 快速开始（Agent 照抄）

1. token：由调用方通过 `--token`/`PMS_TOKEN`/`--state-file` 传入
2. **两个域名**（凭证 token 均已实测可用）：
   - 统计类（Tab1/Tab2/导出）：`https://pms.leyopharm.com`
   - 券台账类（Tab3/couponInfo）：`https://pms.ysbang.cn`
3. 默认时间窗只有**1天**（T-1），查历史须改 `beginTime/endTime`。
4. Tab1 一次搜索并发调 2 个接口（汇总卡+明细），明细拿到 couponId 后调券详情补 tooltip。

---


#### 0.5 推荐默认值（本板块说明）

本板块为**只读查询/导出**，无新增表单，因此**无新增默认值配置**。
- 查询时间窗默认 T-1（昨天）单日，查历史须显式改 `beginTime/endTime`。
- 促销费用/活动的新增默认值见《促销费用管理》《促销活动管理》文档对应章节（用户 2026-11-18 确认）。

---


#### 3. Tab1 优惠券使用统计

##### 3.1 筛选控件（界面=源码=API 字段）
| 界面标签 | 控件类型 | API 字段 | 默认 | 数据源/接口 |
|---|---|---|---|---|
| 子公司 | 静态下拉单选 | `providerId` | 第一个公司id | vuex providerList |
| 时间 | 下拉(支付2/出库1)+日期区间 | `timeType`+`beginTime`/`endTime` | 2 / T-1~T-1 | — |
| 业务类型 | 静态下拉多选 | `bizTypes[]` | `[]` | 枚举§2 |
| 活动类型 | 静态下拉多选 | `deliverTypesV1070[]` | `[]` | 枚举§2 |
| 省内外 | 静态下拉单选 | `isInProvince` | 0 | 枚举§2 |
| 折扣力度 | 两个数字输入(0~100,2位) | `beginDiscount`/`endDiscount` | 空 | 校验：单个空报错；左>右报错 |
| 客户负责人 | 远程搜索下拉(filterable,remote) | `customerName` | `""` | `/datacenter_pms/web/search/customerOptions/pv583` body `{providerId,customerName}` → `[{userId,userName}]`，option value=**userName** |
| 客户区域 | 省市级联(el-cascader lazy) | `canons[]`/`citys[]` | `[]` | `/datacenter_pms/web/search/sysAreasOptions/v438` body `{areaCodes:[code]}`→`[{areaCode,areaName,areaType}]` |
| 客户类型 | 静态下拉多选 | `clientTypes[]` | `[]` | 枚举§2 |
| 优惠券名称 | 输入框 | `couponName` | `""` | — |
| 优惠券ID | 输入框(仅数字) | `couponId` | `""` | `replace(/[^\d]/g,"")` |
| 按钮 | 重置/搜索/导出 | — | — | 导出下拉：多公司账号有"当前公司数据"/"所有公司数据" |

##### 3.2 汇总卡接口
`POST https://pms.leyopharm.com/pms_operation/web/coupon/couponStatisticsTotal/pv1070`
（2026-12-09 UI 实测修正：旧文档写 `query/pv1070` 错误，真实端点为 `couponStatisticsTotal/pv1070`。）
body = 筛选 + `{ascs:"discount",descs:"",current:1,size:10,token,buildTime}`。
响应 `data[]` 三行（`typeName`=优惠订单汇总/无优惠订单汇总/所有订单汇总），每行 9 字段：
| 界面列 | 字段 | 实测示例 |
|---|---|---|
| (汇总类型) | `typeName` | 优惠订单汇总 |
| 优惠总额 | `couponTaxAmount` | 31178.89 |
| 销售额 | `taxAmount` | 1746466.16 |
| 折扣力度 | `discount` | 98.25折 |
| 订单数量 | `orderNum` | 2404 |
| 订单客户数 | `customerNum` | 919 |
| P1毛利率 | `p1Rate` | 3.44% |
| P4毛利率 | `p4Rate` | 4.66% |
| 营销费用率 | `marketRate` | - / 0.65% |
> 源码 tooltip：折扣力度=优惠订单销售额/(优惠订单销售额+优惠总额)；营销费用率=优惠总额/所有订单销售额。字段均为**字符串**，比率带%。

##### 3.3 明细表接口
`POST https://pms.leyopharm.com/pms_operation/web/coupon/couponStatisticsTable/pv1070`
body 同汇总卡。响应 `data:{total,records:[]}`，records 字段 14 个（界面10列+4扩展）：
`providerId`、`providerName`、`couponName`(优惠券名称)、`couponId`(优惠券ID)、`couponPayTaxAmount`(优惠总额)、`taxAmount`(销售额)、`discount`(折扣力度)、`orderNum`(订单数量)、`customerNum`(订单客户数)、`p1Rate`(P1毛利率)、`p4Rate`(P4毛利率)、`p1CostTaxAmount`(P1成本额)、`p4CostTaxAmount`(P4成本额)、`marketRate`(营销费用率)。
- 排序：`ascs`/`descs` 二选一（默认 `ascs:"discount"`）；可排序字段：couponPayTaxAmount/taxAmount/discount/p1Rate/p4Rate/marketRate。
- 券详情 tooltip：明细拿到 couponId 列表后调 `POST https://pms.ysbang.cn/pms-main/coupon/couponInfo/v740` body `{ids:["2073210",...]}` → `[{id,couponName,couponType,couponAmt,useCond,expired,getNum,status}]`（悬浮"优惠券名称"列显示）。

##### 3.4 导出
`POST https://pms.leyopharm.com/pms_operation/web/coupon/couponStatisticsExport/pv1070`
- body = 筛选 + `{isExportAll:0}`（0=当前筛选，1=全量；源码 `"all"===e?1:0`），**去掉** beginDiscount/endDiscount/ascs/descs/current/size。
- 同步返回文件流：`application/octet-stream` xlsx（PK头），filename"优惠券使用统计导出.xlsx"。

---


#### 4. Tab2 子公司地区汇总

##### 4.1 筛选控件
| 界面标签 | 控件类型 | API 字段 | 默认 |
|---|---|---|---|
| 时间 | 下拉(timeType)+日期区间(clearable=false) | `timeType`+`beginTime`/`endTime` | 2 / T-1~T-1 |
| 子公司 | 静态下拉多选 | `providerIds[]` | `[]` |
| 业务类型 | 静态下拉多选 | `bizTypes[]` | `[]` |
| 活动类型 | 静态下拉多选 | `deliverTypesV1070[]` | `[]` |
| 客户区域 | 省市级联 | `canons[]`/`citys[]` | `[]` |
| 客户类型 | 静态下拉多选 | `clientTypes[]` | `[]` |
| 省内外 | 静态下拉单选（子公司汇总视图显示） | `isInProvince` | 0 |

##### 4.2 查询接口（三种维度）
`POST https://pms.leyopharm.com/pms_operation/web/coupon/couponCompony/pv1070`
| 维度 | body 关键差异 | 实测 |
|---|---|---|
| 子公司汇总 | `dimension:1`, `{current,size,ascs,descs}` | total=1（重庆央拓） |
| 地区汇总 | `dimension:2`, `isInProvince:null` | total=31（省） |
| 城市下钻 | `dimension:3`, `canons:["<省名>"]`, `isInProvince:null` | 新疆→15城市 |
响应 `data:{total,records:[]}`，每行 21 字段，`dimensionName`=地区/子公司名。每行界面显示**两行**（优惠订单汇总 / 所有订单汇总），字段成对：
- 优惠订单汇总行：`couponTaxAmount`(优惠总额) / `taxAmount`(销售额) / `discount`(折扣力度) / `p1Rate` / `p4Rate` / `couponOrder`(优惠订单销售额占比)
- 所有订单汇总行：`allCouponTaxAmount` / `allTaxAmount` / `allDiscount` / `allP1Rate` / `allP4Rate` / `allMarketRate`(营销费用率) / `allCouponOrder`
- 其它：`providerIds[]`、`providerId`、`providerName`、`cancon`、`city`、`dimension`(字符串"1"/"2"/"3")
> 源码 tooltip：折扣力度=优惠订单销售额/(优惠订单销售额+优惠总额)；营销费用率=优惠总额/所有订单销售额；优惠订单销售额占比=优惠订单销售额/所有订单销售额。
- 交互：点击"子公司/地区"名 → 切换到该公司地区视图（`handleSwitchTab`：tabName=ListTableByArea, providerIds=[providerId]）。

##### 4.3 导出（三种维度）
`POST https://pms.leyopharm.com/pms_operation/web/coupon/couponComponyExport/pv1070`
body = 筛选 + `{dimension:1|2|3}`（1子公司/2省份/3城市）→ 同步 xlsx：
- dimension=1 → filename"子公司地区汇总导出-子公司维度.xlsx"
- dimension=2 → "...-省份维度.xlsx"
- dimension=3 → "...-城市维度.xlsx"
实测均返回 PK 头 xlsx。

---


#### 5. Tab3 优惠券查看

##### 5.1 筛选控件
| 界面标签 | 控件类型 | API 字段 | 默认 | 说明 |
|---|---|---|---|---|
| 子公司 | 静态下拉单选 | `providerId` | 第一个公司id | — |
| 状态 | 静态下拉单选 | `status` | `""` | 有效1/已失效0 |
| 优惠券类型 | 静态下拉单选 | `couponType` | `""` | 满减1/打折2/免邮3 |
| 有效期类型 | 静态下拉单选 | `expiredType` | `""` | 时间段1/天数2/小时3 |
| 有效时间 | 日期区间 | `payTime:["start","end"]`→`beginDate`/`endDate` | `["",""]` | 仅"时间段"类型生效 |
| 优惠券名称 | 输入框 | `couponName` | `""` | — |
| 优惠券ID | 输入框(仅数字) | `id` | `""` | oninput 过滤非数字 |
| 按钮 | 重置/搜索/导出 | — | — | 导出走 ExportExcelButton |

##### 5.2 券列表接口
`POST https://pms.ysbang.cn/pms-main/coupon/couponList/v740`
- body（源码 handleSearch 构造）：`{...formData, beginDate:payTime[0], endDate:payTime[1], pageNum, pageSize, payTime:undefined, token, buildTime}`。
- 响应 `data:{total:28591, couponList:[]}`，每行 14 字段（界面13列+providerId）：
  `provider`(子公司)、`providerId`、`id`(优惠券ID)、`couponName`(优惠券名称)、`couponType`(类型)、`frReg`(首推反哺)、`couponAmt`(面额)、`useCond`(使用条件满N元)、`instr`(使用说明)、`expired`(有效期)、`getNum`(被领取数量)、`usedNum`(已使用数量)、`status`(状态)、`ctime`(创建时间)。
- 筛选实测：状态有效391/已失效28200；类型商家打折券12081；有效期类型时间段28056；ID精确匹配；名称"500"→6086。

##### 5.3 导出
`POST https://pms.ysbang.cn/pms-main/coupon/exportCouponList/v740`
- body = 筛选 + `{beginDate,endDate}`（payTime 去掉）→ 同步 xlsx（实测 2MB），filename"优惠券查看.xlsx"。

##### 5.4 其它券接口（非本页调用，标注）
| 接口 | 用途 | 说明 |
|---|---|---|
| `POST /pms-main/coupon/couponInfo/v740` | 券详情（批量ids） | Tab1 tooltip 用，见 §3.3 |
| `POST /pms-main/coupon/availableGoodsCount/v31130` | 券可用商品数 | 模块1846定义但本页未调用；参数需"领券活动ID"（非 `id`），本页不传，**待其它业务确认，不臆测** |
| `POST /pms-main/coupon/availableWholesaleIds/v31130` | 券可用活动ID | 同上 |

---


##### 通用导出闭环（PMS 全板块共用）

本板块的导出复用 PMS 通用导出体系，三个接口固定：

| 用途 | 接口 | body |
|---|---|---|
| 导出任务列表 | `POST /datacenter_pms/web/exportinfo/listExportInfoByType/pv583` | `{current,size,type}`（`type` 必填，如 `1`） |
| 取导出文件密码 | `POST /datacenter_pms/web/exportinfo/selectExportPassword/pv583` | `{"id":<任务ID>}` |
| 密码查看次数 | `POST /datacenter_pms/web/exportinfo/updatePasswordNum/pv4860` | `{"id":<任务ID>}` |

> 实测：`task`（任务列表）不带参数可直接返回 `40001 请求成功`；`password`（取密码）缺 `id` 报 `42053 文件id不能为空`。
> 完整导出链路（提交→轮询→下载→解密）见 `pms_d销售管理/pms_d2促销毛利管理.md` §4（PMS 全板块共用导出闭环）。


> **汇总卡接口**：`POST /pms_operation/web/coupon/couponStatisticsTotal/pv1070`
> body 与明细表同模板（需 `beginTime`/`endTime`；旧文档误写 `startTime`/`endTime`，2026-12-09 UI 实测修正），返回汇总指标。
> 实测缺时间报 `42053 起始时间不能为空`（端点有效）。


> **必填参数（实测）**：`query` / `page` 不带时间会报 `42053 起始时间不能为空`。
> 日期格式 `YYYY-MM-DD`，另需 `timeType`（1=支付时间 / 2=出库时间，实测默认 2）。
> 具体参数名以本页「基准请求体」示例为准（执行器未内置默认，需调用方显式给）。

##### UI 实测完整请求体（2026-12-09，优惠券使用统计 Tab1）
> 真实登录态点击"搜索"抓包所得，24 字段，可直接作为 Agent 默认模板：
```json
{"providerId":"3364","timeType":2,"beginTime":"2026-12-08","endTime":"2026-12-08",
 "bizTypes":[],"deliverTypesV1070":[],"isInProvince":0,
 "beginDiscount":"","endDiscount":"","customerName":"","canons":[],"citys":[],"clientTypes":[],
 "couponName":"","couponId":"","ascs":"discount","descs":"",
 "current":1,"size":10,"token":"<TOKEN>","buildTime":"<BT>"}
```
- 字段映射：`customerName`=客户负责人、`canons/citys`=客户区域(省/市)、`clientTypes`=客户类型、`beginDiscount/endDiscount`=折扣力度区间、`isInProvince`=省内外(0不限)、`deliverTypesV1070`=活动类型。
- Tab2 地区汇总用 `couponCompony/pv1070`：`providerIds`(数组,非 providerId)+`dimension:2`+同时间/筛选字段。
- Tab3 券查看用 `couponList/v740`：`status/id/couponName/couponType/expiredType/beginDate/endDate/pageNum/pageSize`（注意用 `beginDate/endDate`、`pageNum/pageSize`，与其它 tab 不同）。

## 3. 业务操作

本板块为纯查询板块，前端无业务操作（写）入口。

## 4. 数据导出


#### 6. 调用顺序（Agent 标准流程）

- **Tab1**：确认调用方 token 已传入
- **Tab2**：确认调用方 token 已传入
- **Tab3**：确认调用方 token 已传入

---

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照


#### 1. 鉴权与公共参数

- **token**：调用方通过 `--token`/`PMS_TOKEN`/`--state-file` 传入；凭证失效只报错、不自行登录
- **请求头**：`Content-Type: application/json`、`token:<TOKEN>`、`Authorization: Bearer <TOKEN>`、`origin/referer: https://pms.ysbang.cn`。
- **成功码** `code="40001"`（券详情 message 为"成功"）。Tab1 汇总 `data[]`（无分页）；Tab1 明细/Tab2/Tab3 `data:{total,records/couponList}`。
- 错误码见字段对照（§5）。

---


#### 2. 枚举字典（源码常量，全部实测确认）

| 枚举 | 前端标签→值 | 用途 |
|---|---|---|
| `timeType` | 支付时间 `2` / 出库时间 `1`（默认2） | 三Tab时间口径 |
| `bizTypes` | 首推1 / 集采5 / 控销4 / YQS3 / 普品0 | 业务类型多选 |
| `deliverTypesV1070` | 一口价1 / 特价2 / 拼团3 / 限量秒杀4 / 批购包邮5 / 连锁优选6 / 其他0 | 活动类型多选 |
| `clientTypes` | 零售单体0 / 第三终端1 / 批零一体2 / 连锁加盟3 / 连锁总部4 / 商业公司5 / 其他8 | 客户类型多选 |
| `isInProvince` | 全部0 / 省内1 / 省外2 | 省内外单选 |
| `dimension`（Tab2） | 子公司1 / 地区(省)2 / 城市3 | 汇总/导出维度 |
| `status`（Tab3） | 有效1 / 已失效0 | 优惠券状态单选 |
| `couponType`（Tab3） | 商家满减券1 / 商家打折券2 / 商家免邮券3 | 优惠券类型单选 |
| `expiredType`（Tab3） | 时间段1 / 天数2 / 小时3 | 有效期类型单选（选"时间段"才用有效时间筛选） |

---


#### 7. 错误码

| code | 含义/处理 |
|---|---|
| 40001 | 成功 |
| 40005/40006/40007 | 未登录/无权限/token过期 → 报错并请调用方提供新凭证 |
| 40050 | 功能鉴权拒绝 |
| 40003/42054/45600 | 参数错/自定义错误/业务停止 |
| 52080 | 告警 |

---


#### 8. 证据与注意事项

- ⚠️ 字段名一致性：本文档字段名严格取前端源码变量名（如 `couponTaxAmount`/`couponPayTaxAmount`/`deliverTypesV1070`/`dimensionName`/`allCouponTaxAmount`），与界面标签一一映射。
- ⚠️ 所有金额/比率字段是**字符串**（金额"1069.96"、比率"8.67%"、"-"表示无），Agent 解析时按字符串处理。
- ⚠️ buildTime 随会话变化不写死；token 经登录器取，两个域名同一 token 可用。
- ⚠️ 默认时间窗1天；Tab2 城市下钻需先用地区维度的 dimensionName 作 canons。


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

