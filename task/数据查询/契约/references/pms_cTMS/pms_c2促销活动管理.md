# 促销活动管理 API（仅自营）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 促销活动管理 |
| 页面 URL | `https://pms.ysbang.cn/` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/__module__/module/appversion/platform/timestamp` |
| CLI 执行命令 | `python scripts/pms_cTMS/pms_c2促销活动管理执行器.py --list-actions`（查 action）<br>`python scripts/pms_cTMS/pms_c2促销活动管理执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 促销活动管理（pms_cTMS）；完整参数与限制见下文各章节 |

**补充**

> **仅自营可用**。药帮帮聚合文档：按实际存在的「信息查询 / 业务操作 / 数据导出 / 字段对照」组织；导入数据归业务操作，错误明细/模板下载归数据导出，错误码与枚举归字段对照；原文完整保留。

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


### 促销活动管理 API 文档（完全独立版 · 可照此开发）

> 页面：`https://pms.ysbang.cn/#/tms/promotion-activity-management`
> 依据：前端源码与真实 HTTP 请求双向核对。
> **自包含**：鉴权/公共参数/错误码/全部枚举/字段名（前端界面名=源码字段名=API参数名，三者一致）/参数模板/真实响应/调用顺序/导入模板全在此文。

---


#### 6. 查看 / 明细 / 提前结束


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
- **调用方式**：用本包 `scripts/pms_cTMS/pms_c2促销活动管理执行器.py`（urllib 标准库）发送 POST 到 API 域名，body 带 `token`+`buildTime`、header 带token；token 由调用方传入（--token/PMS_TOKEN/--state-file）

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

#### 2. 字段命名约定（前端=源码=API，三者一致）

本文档所有字段名直接采用**前端源码变量名 = API 参数名**，与界面中文标签一一映射。例：界面"促销活动名称" → 源码 `formData.activityName` → API `activityName`；界面"单盒补贴金额" → 源码 `subsidyPerBox` → API `subsidyPerBox`。这样 Agent 从界面看到什么，就能在 API 里找到对应字段。

关键映射表（新增/编辑表单提交体）：
| 界面标签 | 前端源码字段 | API 参数 | 类型/说明 |
|---|---|---|---|
| 促销活动名称 | `formData.activityName` | `activityName` | string，≤20字，trim |
| 关联促销费用 | `formData.expenseId` | `expenseId` | number |
| 公司 | `formData.providerId` | `providerId` | number |
| 业务类型 | `formData.businessType` | `businessType` | number：1普品/2集采/3普品+集采 |
| 促销活动类型 | `formData.activityScopeType` | `activityScopeType` | number：1按商品/2按活动ID |
| 客户圈选 | `formData.userType` | `userType` | number：3全部/0店铺新客/1品种新客/2自定义标签/5自定义名单 |
| 自定义标签 | `formData.customerLabelIds` | `customerLabelIds[]` | number[]（userType=2） |
| 自定义名单-文件 | `formData.customerFileUrl` | `customerFileUrl` | string（userType=5） |
| 自定义名单-粘贴 | `formData.customerIds` | `customerIds` | string，逗号分隔 |
| 名单输入方式 | `formData.customerListInputMode` | `inputMode` | 1文件/2粘贴/null |
| 客户类型 | `formData.customerTypes` | `customerTypes[]` | number[]，默认[-1]不限 |
| 可使用区域 | `formData.areaCodes` | `areaCodes[]` | number[] 市区编码 |
| 活动时间-开始 | `formData.startTime` | `startTime` | string `YYYY-MM-DD HH:mm:ss`，秒=0 |
| 活动时间-结束 | `formData.endTime` | `endTime` | string `YYYY-MM-DD HH:mm:ss`，秒=59 |
| 备注 | `formData.remark` | `remark` | string，≤200字，trim |
| 商品文件 | `formData.goodsImportFileUrl` | `goodUrl` | string，上传返回的 fileUrl（按商品） |
| 活动文件 | `formData.goodsImportFileUrl` | `wholesaleUrl` | string，上传返回的 fileUrl（按活动） |
| 黑名单文件 | `formData.blacklistFileUrl` | `blackWholesaleUrl` | string |
| 商品明细 | `formData.goodsItems` | `goodsItems[]` | 见字段对照 |
| 活动明细 | `campaignRows`→`campaignItems` | `campaignItems[]` | 见字段对照 |
| 参与活动类型 | `formData.joinActivityTypes` | `joinActivityTypes[]` | number[] |
| 总促销金额 | `totalAmount` | `totalPromotionAmount` | number，须=Σ(单盒补贴×数量上限) |

> 注意：`goodUrl`（按商品）与 `wholesaleUrl`（按活动）在源码里同源于 `formData.goodsImportFileUrl`，但提交时按 `activityScopeType` 分别落到不同字段。大文件(>50条)以文件为准时，`goodsItems`/`campaignItems` 可为空数组，但 `goodUrl`/`wholesaleUrl` 必须=上传 fileUrl。

---


#### 3. 筛选项详解（控件类型 100% 源码确认 + 实测）

| 筛选项（界面） | 控件类型 | API 字段 | 默认值 | 数据源/接口 |
|---|---|---|---|---|
| 促销活动ID | 输入框（仅字母数字，回车即搜） | `id` | `""` | 手输 |
| 促销活动名称 | 输入框（maxlength50，回车即搜） | `activityName` | `""` | 手输 |
| 公司 | 静态下拉多选 | `providerIds[]` | `[]` | vuex newProviderList |
| 关联促销费用 | **远程搜索下拉·单选**（输入关键字弹候选） | `expenseId` | `""` | `list-selectable-expenses/v100` body `{queryContent}` → `[{expenseId,expenseName,providerIds,businessType}]`，候选显示"id - name" |
| 商品 | **两级**：左侧静态下拉选"按商品/按活动ID" + 右侧远程搜索输入框 | `goodsKeywordScope` + `goodsKeyword` | 1 / `""` | 下拉未选时右侧禁用；右侧 placeholder"商品编码、名称" |
| 活动ID | 输入框（maxlength64） | `campaignId` | `""` | 手输，平台活动ID |
| 创建人 | 远程搜索下拉多选 | `creatorIds[]` | `[]` | `BudgetUserSelector`→`userOption/pv28280`，取 userId |
| 活动状态 | 静态下拉单选 | `status` | `""` | 待开始/进行中/已结束 |
| 活动时间 | 日期区间 | `activityTimeStart` / `activityTimeEnd` | 近30天 | datetimerange |

---


#### 4. 查询接口

##### 4.1 列表分页
`POST /operation-service/promotion-activity/page/v100`
实测 body：
```json
{"id":"","activityName":"","expenseId":"","goodsKeywordScope":1,"goodsKeyword":"","campaignId":"",
 "providerIds":[],"creatorIds":[],"status":"","activityTimeStart":"2026-10-18 00:00:00",
 "activityTimeEnd":"2026-11-17 23:59:59","page":1,"pageSize":10,"token":"<TOKEN>","buildTime": "<BT>"}
```
响应 `data.list[] + data.count`，行字段（界面列=字段）：
| 界面列 | 字段 | 实测示例 |
|---|---|---|
| 促销活动ID | `activityCode` | SUB20261117036 |
| 促销活动名称 | `activityName` | 泰尔丝加投 |
| 已补贴金额 | `subsidizedAmount` | 16.8（点击→补贴明细） |
| 关联促销费用 | `expenseName`/`expenseCode` | 泰尔丝加投/FY… |
| 公司 | `providers[].name` | 重庆央拓 |
| 业务类型 | `businessTypeText` | 普品+集采 |
| 促销活动类型 | `activityScopeTypeText` | 按商品/按活动ID |
| 活动时间 | `startTime`/`endTime` | … |
| 平台校验状态 | `checkStatus`（码→文本见字段对照） | 4=平台创建成功 |
| 错误明细 | `failUrl`（有值时显示"下载"） | "" |
| 状态 | `status` | 进行中/已结束 |
| 创建时间 | `cdatetime` | … |
| 操作 | — | 查看/复制/结束 |

##### 4.2 详情（查看活动）
`POST /operation-service/promotion-activity/detail/v100`，body `{"id":<主键>}`。
响应字段（与提交体同源）：`id,activityCode,activityName,expenseId,expenseName,providers[],businessType(Text),activityScopeType(Text),startTime,endTime,subsidizedAmount,status,canEnd,editable,creatorName,cdatetime,subsidyPlanId,expenseCode,checkStatus,failUrl,remark,userType,customerFileUrl,customerIds,customerLabels[],customerTypes[],areaCodes[],areaItems[],goodsRows[],campaignRows[],blacklistCampaignIds[],joinActivityTypes[]`。

##### 4.3 字典/远程搜索
| 用途 | 接口 | body | 响应 |
|---|---|---|---|
| 关联促销费用下拉 | `POST /operation-service/promotion-activity/list-selectable-expenses/v100` | `{queryContent}` | `[{expenseId,expenseName,providerIds,businessType}]` |
| 按费用预填 | `POST /operation-service/promotion-activity/prepare-expense/v100` | `{expenseId,providerId}` | `{businessType,expenseHasGoodsRows,expenseGoodsRows[],promotionRequestWholesaleDtos[],availableAmount,expenseActivityTypes[],userType,customerTypes[],areaCodes[],...}` |
| 活动搜索 | `POST /operation-service/promotion-activity/search-campaigns/v100` | `{queryContent}` | 活动候选 |
| 公司下拉 | `POST /datacenter_pms/web/pms/user/companyOptions/v100` | `{}` | `[{providerId,providerName,shortName}]` |
| 用户搜索（创建人/预算使用人） | `POST /datacenter_pms/web/search/userOption/pv28280` | `{size:200,name,providerId:"",userIsvalId:"1"}` | `[{userId,userName,account}]` |

---

##### 6.1 查看促销活动（详情弹窗，只读）
- 接口：detail/v100（§4.2）。弹窗含：基础信息 / 商品配置（按钮"添加活动ID""下载报错结果" + 表格列 公司/活动ID/促销状态/单盒补贴金额/促销数量上限(实际促销数量)/单客补贴数量上限）/ 客户配置 / 活动时间 / 备注。

##### 6.2 活动ID明细（提前结束弹窗）
- 按活动查明细：`POST /operation-service/promotion-activity/campaign-detail-page-by-activity/v100`，body `{activityId,page,pageSize}` → `data.list[]`，字段：
  `campaignId`(活动ID)、`wholesaleType`(活动类型码)、`wholesaleTypeDesc`(活动类型文本)、`activityStatus`(活动状态码，5=进行中)、`activityStatusDesc`、`promotionStatus`(促销状态码，1=进行中/3=已结束)、`promotionStatusDesc`、`providerId`、`subsidyPerBox`(单盒补贴金额)、`qtyLimit`(促销数量上限)、`perCustomerQtyLimit`(单客补贴数量上限)、`selectable`（是否可提前结束=活动状态且促销状态均进行中）。
- 按商品查明细：`POST .../campaign-detail-page-by-goods/v100`，需 `{providerId,erpCode,activityId}`（缺则 `40004 公司ID不能为空,ERP编码不能为空`）。
- 弹窗列=活动ID/活动类型/活动状态/促销状态/单盒补贴金额/促销数量上限/单客补贴数量上限；带分页。

#### 7. 补贴明细（双击"已补贴金额"进入）

- 触发：列表"已补贴金额"点击 → 路由 `PromotionActivitySubsidyDetail?activityId=<ID>`（面包屑"促销活动管理 > 补贴明细"）。
- 列表接口：`POST /operation-service/promotion-activity/subsidy-order-page/v100`，body `{activityId,page,pageSize}` → `data.list[]+count`。字段（界面列=字段）：
  `orderId`(订单ID)、`wholesaleId`(活动ID)、`promotionActivityCode`(促销活动ID=SUB编码)、`activityName`(促销活动名称)、`orderTime`(下单时间)、`pharmacyId`(药店ID)、`pharmacyName`(药店名称)、`activityTypeText`(活动类型)、`subsidyAmount`(补贴金额)、`orderStatusText`(订单状态)、`activityId`(促销活动主键)、`ysbCustomerId`、`pharmacyInfo`。
- **已补贴金额导出**：`POST /operation-service/promotion-activity/subsidy-order-export/v100`，body `{"activityId":<主键>}`（必须 activityId，用 id 报 40004）→ 返回 xlsx 文件流（`application/vnd.ms-excel`，filename"促销活动已补贴金额导出"，PK 头）。必须 POST（GET 报 40012）。

---

> **`list`（导出任务列表）已内置** `{current:1, size:100, fileType:207}`（207=促销活动），
> 实测直接返回 `40001 操作成功`。

## 3. 业务操作


#### 0. 快速开始（Agent 照抄即可创建一条活动）

1. 前置：需一条**可用的关联促销费用**（先选费用才启用公司/业务类型/商品配置）；费用名称≤20字符。
2. 所有请求 POST 到 `https://pms.leyopharm.com`，body 必带 `token`+`buildTime`（见 §1）。
3. 按商品建活动：上传商品 Excel → `add/v100`，body 的 `goodUrl`=上传返回的 `fileUrl`、`totalPromotionAmount`=上传返回的合计。

按商品建活动实测成功 body（活动10372）：
```json
{
  "businessType":3,"campaignItems":[],"userType":3,"customerLabelIds":[],
  "customerFileUrl":"","customerIds":"","inputMode":null,
  "startTime":"2026-11-17 00:00:00","endTime":"2026-11-30 23:59:59",
  "expenseId":1640,"goodUrl":"<上传fileUrl>","goodsItems":[],"joinActivityTypes":[],
  "providerId":3364,"remark":"按商品测试","wholesaleUrl":"",
  "totalPromotionAmount":100,"availableAmount":10000,"customerTypes":[-1],"areaCodes":[],
  "token":"<TOKEN>","buildTime": "<BT>"
}
```

---


#### 0.5 推荐默认值（用户 2026-11-18 确认，Agent 创建时自动填充）

> **优先级**：用户本次明确要求 > 本默认值 > 前端系统默认 > 留空。

| 前端显示名称 | 推荐默认值 | 说明 |
|---|---|---|
| 促销活动名称 | `Agent自动补贴` | 固定值，无后缀，≤20字 |
| 关联促销费用 | 自动规则 | 用户无额外要求 → 选本次会话最新创建的费用；无则自动新建费用并选；用户有要求 → 严格按用户 |
| 公司 / 业务类型 | 跟随关联费用 | 前端联动带出 |
| 促销活动类型 | 未填 → **询问用户** | 必填且无系统默认（按商品 / 按活动ID） |
| 商品输入框 / 活动输入框 | 留空 | 动态项，由用户提供 |
| 单盒补贴金额 | 未填 → **询问用户** | 用户未设默认（历史实测常用 0.01，但不作默认） |
| 促销数量上限 | 200 | 导入默认（用户指定） |
| 单客补贴数量上限 | 20 | 导入默认（用户指定） |
| 导入（Excel） | 按用户要求自动生成模板并上传 | 按活动ID表头：活动ID/公司ID/单盒补贴金额/单客补贴数量上限/促销数量上限 |
| 客户圈选 | 未填 → 系统默认 | 全部客户 |
| 自定义标签 / 自定义名单 / 可使用区域 | 留空 | 按客户圈选联动 |
| 客户类型 | 未填 → 系统默认 | 不限 |
| 活动时间（开始） | 处理日期当天 `00:01:00` | 相对规则，按当天动态计算 |
| 活动时间（结束） | 处理日期当天 `23:59:59` | 秒补59（前端提交规则） |
| 备注 | `agent自动投流！` | ≤200字 |

**同批创建费用时**：费用有效时间与活动时间一致（见《促销费用管理》文档对应章节）。

---


#### 5. 新增 / 复制活动（写操作）

##### 5.1 提交体完整模板
见《促销费用管理》文档开头（按商品）与下例（按活动ID）：
```json
 "businessType":3,"campaignItems":[],"userType":3,"customerLabelIds":[],
 "customerFileUrl":"","customerIds":"","inputMode":null,
 "startTime":"2026-11-17 00:00:00","endTime":"2026-11-30 23:59:59",
 "expenseId":1639,"goodUrl":"","goodsItems":[],"joinActivityTypes":[],
 "providerId":3364,"remark":"...","wholesaleUrl":"<上传fileUrl>",
 "totalPromotionAmount":7960,"availableAmount":999999,"customerTypes":[-1],"areaCodes":[]}
```
- 新增：`POST /operation-service/promotion-activity/add/v100` → `data=<新活动ID>`

##### 5.2 校验规则（源码 `formError` + 实测报错）
| 字段 | 校验 | 报错 |
|---|---|---|
| activityName | 必填、≤20字 | "请填写" / `40004 size must be between 0 and 20` |
| expenseId | 必填 | "请选择" |
| providerId / businessType / activityScopeType | 必填 | "请选择" |
| goodsItems/campaignItems | 按模式不可空（大文件除外靠 fileUrl） | `41007 按活动配置时活动行不能为空` / `按商品配置时商品行不能为空` |
| totalPromotionAmount | 须=Σ补贴×数量 | `41007 总促销金额与实际活动行/商品行总促销金额不一致！` |
| startTime/endTime | 必填、在费用有效期内、跨度≤366天 | "请选择"/"结束时间与开始时间间隔不能超过366天" |
| customerTypes | 必填 | "请选择" |
| customerLabelIds | userType=2 时必选 | "请选择客户标签" |
| 名单 | userType=5 时须校验过 | "请先校验自定义名单" |
| areaCodes | 选了区域须在费用可用区域内 | "选择的区域不在可使用区域范围内" |

##### 5.3 商品/活动明细字段（界面=源码=API）
**商品行 `goodsItems[]`**（界面"商品配置"表格）：`erpCode`（商品编码）、`providerId`（公司ID）、`subsidyPerBox`（单盒补贴金额）、`qtyLimit`（品种数量上限，费用侧）、`actualQtyLimit`（促销数量上限，界面可填）、`perCustomerQtyLimit`（单客补贴数量上限）、`goodsName/goodsSpec/providerName/goodsBusinessType`（展示）。
**活动行 `campaignItems[]`**（界面"活动ID明细"）：`campaignId`（活动ID）、`wholesaleType`（活动类型码）、`subsidyPerBox`（单盒补贴金额）、`qtyLimit`（促销数量上限）、`perCustomerQtyLimit`（单客补贴数量上限）、`providerId`。

##### 5.4 上传导入接口（4 类模板）
| 类型 | 上传接口 | type | 模板表头（实测） |
|---|---|---|---|
| 按商品 | `POST /operation-service/promotion-activity/validate-import-file/v100` | `1` | `ERP编码｜公司ID｜单盒补贴金额｜单客补贴数量上限｜促销数量上限` |
| 按活动ID | 同上 | `2` | `活动ID｜公司ID｜单盒补贴金额｜单客补贴数量上限｜促销数量上限` |
| 活动黑名单 | 同上 | `3` | `活动id` |
| 多公司 | `POST /operation-service/promotion-activity/multi-company-import/v100` | — | 15列（公司ID/促销活动名称/关联促销费用ID/业务类型/促销活动类型/参与活动类型/客户圈选/客户类型/可使用区域/活动时间/备注/商品编码或活动ID/单盒补贴金额/促销数量上限/单客补贴数量上限）；**仅集团账号** |
- 上传 multipart 字段：`excelFile`（文件）+ `type` + `businessType` + `providerId` + token/buildTime。
- 响应：`{success,message,fileUrl,totalPromotionAmount,campaignRows[],goodsRows[],platformExcelResult:{rightCount,errorCount,data:[[ID,金额,单客上限,促销上限,失败原因]],header,filename}}`。
- 实测补贴参数（用户指定）：**单盒补贴金额 0.01、单客补贴数量上限 1、促销数量上限 1000**；BI 选品条件：业务类型"普通"(BI)=普品、广东省有销售、ERP编码不含"-"。

##### 5.5 前端实测补记（2026-12-09，真实凭证 + 真实创建/结束）
> 手段：前端 bundle 逆向 + 真实 HTTP 直调（刘蕊成/LY110419，公司3364，费用1993）。所有结论有返回码，非推断。

**① 客户圈选-自定义标签候选接口**（新增界面"自定义标签"下拉）：
`POST /operation-service/customerLabel/labelList/v100`，body 只需 token/buildTime → `data.list[]`（实测 33 个标签，如 id=1983"12月爆破城市标签"）。与 c1 同源；创建时 `userType=2` + `customerLabelIds:[id]` 实测 `40001` 成功。**执行器 action：`label_list`**。

**② 按商品活动明细接口**：
`POST /operation-service/promotion-activity/campaign-detail-page-by-goods/v100`，body `{activityId, providerId, erpCode}` → 商品行明细。**执行器 action：`by_goods`**。
（注：`campaign-detail-page-by-activity` 仅"按活动配置"活动可用，按商品活动报 `41007 当前活动非按活动配置`。）

**③ 模板下载（4 类，均返回 xlsx 文件流）**：
`import-goods-template` / `import-campaigns-template` / `import-blacklist-template` / `multi-company-import-template`（均 `/operation-service/promotion-activity/<name>/v100`）实测 200 + `application/vnd.ms-excel`。**执行器 action：`import_goods_template` / `import_campaigns_template` / `import_blacklist_template` / `multi_company_import_template`**。

**④ 新增活动必填项实测教训**：
只给 `businessType/providerId/expenseId/goodsItems` 会报 `40004 促销活动类型不能为空,可用金额不能为空` → 必须显式给 `activityScopeType`（1按商品/2按活动ID）和 `availableAmount`（费用可用额，可用 `prepare-expense` 预填取）。补齐后若商品不在费用绑定范围报 `40012` → **goodsItems.erpCode 必须是该费用 `prepare-expense` 返回的 `expenseGoodsRows[].erpCode`**（如费用1993只绑定 `SP0023995D-9` 归芍地黄丸，不能用其它商品）。
- 时间跨度：费用1993有效期 12-07~12-31，活动 `startTime/endTime` 须落在其内。

**⑤ 端到端闭环实测**：创建（`add` `40001`）→ 查列表（`page` 过滤 `activityName=ai测试`）→ 详情（`detail` 得 `editable/canEnd`）→ 结束（`finish` `40001`）→ 复查 `canEnd=false/editable=false`。**注意**：`update/v100` 实测 404（该端点不存在），活动"编辑"不走独立 update 接口，勿臆造。

##### 5.6 穷尽逆向补记（2026-12-09 二轮，真实 UI 抓包 + 前端 chunk 源码）
> 证据：`pms-static.ysbang.cn/static/js/app.2c6982e4…js` 共 905 个 chunk；TMS 业务包 c34825/c48822/c94326 等；Playwright 真实登录态逐界面点击抓 250 条流量。

**⑥ 编辑活动的真实接口（纠正⑤的"不臆造"结论——不是没有，是拆成了 2 个专用接口）**：
- 列表点"编辑" → 前端调 `detail/v100`（body 加 `pageNo/pageSize/includeBaseInfo:true`）加载表单，不写库。
- 表单内改**单盒补贴金额** → `POST /operation-service/promotion-activity/modify-config-subsidy-per-box/v100`
  - 必填（源码 c48822 + 实测 40004 确证）：`activityId`、`configRowId`(商品/活动行 id)、`activityScopeType`(1按商品/2按活动)、`discountPerUnit`(新单盒补贴)、`providerId`、`wholesaleId`、`subsidyPlanId`；按商品时附 `erpCode`。
  - 校验：`wholesaleId` 须 parseInt 成功，否则前端报"活动ID格式不正确"；响应 `noDefaultErrorMsg`。
- 表单内改**备注** → `POST /operation-service/promotion-activity/update-remark/v100`，必填 `activityId`（**不是 `id`**，实测缺 activityId 报 40004）+ `remark`。
- 执行器 action：`modify_subsidy` / `update_remark`。

**⑦ 客户圈选精确枚举（编辑表单实测）**：radio `userType`：`3`=全部客户 / `0`=店铺新客户 / `1`=品种新客户 / `2`=自定义标签 / `5`=自定义名单。选 `5` 时显示"自定义名单（Excel）"上传 + "下载名单"。
**⑧ 客户类型精确码**：`-1`不限 / `0`零售单体 / `1`第三终端 / `2`连锁总部(批零一体) / `3`连锁加盟 / `4`连锁总部(纯连锁) / `5`商业公司 / `6`民营医院 / `8`医疗器械经营店。
**⑨ 活动类型精确码**：`-1`全部 / `1`一口价 / `4`特价(不可用券) / `5`限时特价(不可用商家券) / `6`限时特价(可用商家券) / `8`批购包邮 / `7`普通拼团 / `71`诊所拼团 / `11`连锁包邮。
**⑩ 表单只读规则**：编辑态"参与活动类型"是 `readonly-text`（来自关联费用，不可改）；商品行显示"促销数量上限 / 实际促销数量"双值，行内"提前结束"走 `partial-finish`。
**⑪ 商品搜索框**支持 6 种输入：drugid / SPU编码 / 乐药编码 / 商品编码 / 商品名称 / 厂牌营销方。
**⑫ 公司候选**：`POST /operation-service/customerLabel/provider/list/v100`（名字迷惑，实测返回公司列表 `[{providerId,name}]`，非标签）→ 执行器 `label_provider_list`。

---


#### 9. 写操作实测清单（全部基于自建/复制活动，测完清理）

| 操作 | 接口 | 实测 |
|---|---|---|
| 新增（按活动ID） | add/v100 | add/v100 |
| 新增（按商品） | add/v100 | 10372（BI选10商品，0.01/1/1000，校验成功） |
| 部分结束 | partial-finish/v100 | 10371 双进行中行提前结束成功 |

---


#### 12. 调用顺序（Agent 标准流程）

**按商品新增**：token → selectable-expenses 选费用 → prepare-expense 取业务类型 → 上传商品Excel(type=1) → add/v100(goodUrl=fileUrl,totalPromotionAmount=合计) → 得新ID。
**按活动新增**：同上但上传 type=2 → add/v100(wholesaleUrl=fileUrl)。
**查看/明细**：detail → campaign-detail-page-by-activity（活动ID明细）或 by-goods（商品明细，需providerId+erpCode）。
**补贴明细**：列表已补贴金额点击 → subsidy-order-page → 导出 subsidy-order-export。
**提前结束**：明细选 selectable=true 行 → partial-finish(activityId,activityScopeType,campaignIds)。
**复制**：detail 源 → add/v100 去id沿用字段。
**导出**：export/pv29230 → 轮询批量任务(fileType=207) → 下载。

---

##### 6.3 提前结束部分活动
`POST /operation-service/promotion-activity/partial-finish/v100`
- body（按活动）：`{activityId, activityScopeType:2, campaignIds:[<活动ID>...]}`；按商品附 `erpCode`。
- 参数错误提示："促销活动ID不能为空/活动类型不能为空/请选择要结束的平台活动"。
- 业务校验：`41007 仅活动状态与促销状态均为进行中的平台活动可提前结束：<campaignId>`（只能结束 `selectable=true` 的行）。
- 实测：活动10371（99条双进行中可选行）勾选2条 → `40001 操作成功`。

##### 6.4 结束整单（行内"结束"）
`POST /operation-service/promotion-activity/finish/v100`，body `{"id":<主键>}`，confirm"确认结束该促销活动吗？"→ 状态变"已结束"、canEnd=false、editable=false。

---

## 4. 数据导出


- **报错接口**：失败时从 `platformExcelResult.data` 取逐行失败原因（如"活动id重复""活动起购门槛大于单客户减免上限""阶梯价活动不能参与单品立减"），按原因处理后重新上传。实测：`data.fileUrl` 是可下载的错误数据 xlsx。
- **模板下载**（返回 xlsx 文件流）：`/operation-service/promotion-activity/import-goods-template/v100`（按商品）、`import-campaigns-template/v100`（按活动）、`import-blacklist-template/v100`（黑名单）、`multi-company-import-template/v100`（多公司）。


#### 8. 导出 / 批量任务列表（与费用板块共用组件）

- 导出：`POST /pms_operation/web/pms/promotion-activity/export/pv29230`，body=列表筛选参数去page/pageSize + `fileName`（前端生成"促销活动管理<YYYYMMDDHHmmss>"）→ `{lineUpNumber,estimateTime,exportInfoId,exportInfoType}`。
- 批量任务列表：`POST /operation-service/promotion-activity-export-task/list`，body `{current:1,size:10,total:0,type:9999,fileType:207}`（207=促销活动，206=促销费用）→ `data.list[]`：`id`(=exportInfoId)、`fileType`("促销活动管理-导出")、`fileTypeCode:207`、`fileName`、`ctime`、`fileStatus`/`fileStatusText`、`estimateTime`、`url`、`beEncrypt`。
- 进度枚举：0进行中/1已完成/2已过期/3已删除/4导出失败。
- 下载：`window.open(url)`；实测 URL 为 zip（内含 xlsx），`beEncrypt=1` 但 password 空、未加密；查密码 `POST /datacenter_pms/web/exportinfo/selectExportPassword/pv583` body `{id}`；记录查看 `POST /datacenter_pms/web/exportinfo/updatePasswordNum/pv4860` body `{id}`。

---

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照


#### 1. 鉴权与公共参数（所有接口必带）

- **token 来源：调用方传入（--token/PMS_TOKEN/--state-file）
  
  - **实测**：凭证 token 可直接调用本文档所有接口（page/detail/add/finish/partial-finish/上传/导出等全部已用 `requests` 直调验证），**无需浏览器/CDP（直连）**。
  - ⚠️ 凭证缺失或 40006/40007 → 报错并请调用方提供新凭证
- **buildTime**：前端构建时刻字符串，源码 `79851.D()` 写入 `params.buildTime`；由 `--build-time` 可选传入，默认 `2026-11-17 18:42:50`；异常时请调用方提供其页面当前值。
- **请求头**：`Content-Type: application/json`、`token:<TOKEN>`、`Authorization: Bearer <TOKEN>`、`origin/referer: https://pms.ysbang.cn`。
- **成功码** `code="40001"`；分页 `data.list[] + data.count`；导出任务列表前端改写为 records/total。
- 完整错误码见字段对照（§5）。

---


#### 10. 枚举字典（源码+实测）

##### 10.1 活动状态（`68155.c`）
创建中 `0` / 待开始 `1` / 进行中 `2` / 已结束 `3` / 创建失败 `4`（列表筛选 1/2/3）。

##### 10.2 平台校验状态（`68155.o`）
校验中 `0` / 商品校验失败 `1` / 活动校验失败 `2` / 平台创建失败 `3` / 平台创建成功 `4`。

##### 10.3 业务类型 / 活动类型 / 客户
- 业务类型：普品 `1`/集采 `2`/普品+集采 `3`。
- 促销活动类型 `activityScopeType`：按商品 `1`/按活动ID `2`。
- 活动子类型 `wholesaleType`：一口价1/特价4/限时特价(不可用券)5/限时特价(可用券)6/普通拼团7/批购包邮8/诊所拼团71/连锁包邮11。
- 客户圈选 `userType`：全部3/店铺新客0/品种新客1/自定义标签2/自定义名单5。
- 客户类型 `customerTypes`：不限-1/零售单体0/第三终端1/连锁总部(批零一体)2/连锁加盟3/连锁总部(纯连锁)4/商业公司5/民营医院6/医疗器械经营店8。
- 活动状态（明细 `activityStatus`）：5=进行中；促销状态 `promotionStatus`：1=进行中/3=已结束。

---


#### 11. 错误码

| code | 含义/示例 |
|---|---|
| 40001 | 成功 |
| 40004 | 参数校验：`size must be between 0 and 20`（名称超长）/ `公司ID不能为空,ERP编码不能为空`（按商品明细缺参）/ `促销活动ID不能为空` |
| 40005/40006/40007 | 未登录/无权限/token过期 |
| 40012 | 一般错误（如导出用GET） |
| 40050 | 功能鉴权拒绝 |
| **41007** | 业务校验：活动行不能为空 / 总促销金额不一致 / 活动id重复 / 仅双进行中可提前结束 / 仅集团账号可多公司导入 |
| 42053 | 文件导出中（查密码时未完成） |
| 52080 | 告警 |

> 上传校验失败的业务错误在 `data.message` 里以 `ErrCode:[41007], ErrMsg:[...]` 形式返回，逐行原因在 `platformExcelResult.data`。

---


#### 13. 证据与注意事项

- 证据已并入本文。
- ⚠️ 字段名一致性：本文档字段名严格取前端源码变量名（如 `subsidyPerBox`/`qtyLimit`/`perCustomerQtyLimit`/`campaignId`/`wholesaleUrl`），与界面标签一一映射（§2），Agent 可直接按此构造请求。
- ⚠️ 测试产生的活动/费用均已结束清理；所有写操作测试必须在自建对象上进行。
- ⚠️ buildTime 默认 `2026-11-17 18:42:50`，可由 `--build-time` 覆盖；token 由调用方传入，本包不抓包/不自行获取凭证。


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

