# 订单列表（业务对象文档）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 药师帮供应链平台 |
| 板块名称 | 订单列表（业务对象文档） |
| 页面 URL | `https://scm.ysbang.cn/web-scm-admin/web/index.html#/all-orders/list` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/scm_0登录器.py --reuse`；执行器自动注入 `cms_token/provideridm` 与公共参数 `ex/version/ua/lastBuildTime/platform/token` |
| CLI 执行命令 | `python scripts/scm_b订单/scm_b1订单列表执行器.py --list-actions`（查 action）<br>`python scripts/scm_b订单/scm_b1订单列表执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 订单列表（业务对象文档）（scm_b订单）；完整参数与限制见下文各章节 |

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


### 订单查询（API）

> 只读。公共参数/鉴权见 `SKILL.md §5` 与本文 §公共参数；分页见 本文 §分页（列表用 `page`+`pagesize`）。
> 字段/值域见 `scm_b1订单列表.md`；导出见 §4 数据导出；详情（证件/业务员/开票）见 §5 字段对照。
本子板块为自营账号体系专属，摇钱树账号不调用）


#### 1. 接口总表

| # | 接口 | 用途 | 返回 |
|---|---|---|---|
| 1 | `POST /scm-order/wholesaleOrder/list` | 订单列表 | `data.{pageNo,pageSize,totalRecord,totalPage,results[]}` |
| 2 | `POST /scm-order/wholesaleOrder/tabCount` | 状态页签计数 | `data.{tab1..tab9}` |
| 3 | `POST /scm-order/wholesaleOrder/listCommon` | 共用列表变体 | 同 `list` |
| 4 | `POST /scm-base/index/realTimeOrderInfo` | 实时订单概览 | `{newOrder,newCli,waitAuditRefund,unprocessedOrder,unShippedOrder,urgeShipOrder}` |
| 5 | `POST /scm-order/wholesaleOrder/fusedStatusInfo` | 融合状态信息 | `{maxDayDeliveryQty,toCollectOrderNumber,fusedStatus,...}` |

#### 2. 列表筛选参数（实测）

公共参数 `ex:"AllOrdersList"`、`lastBuildTime`。业务参数（采集请求体实测）：

| 参数 | 说明 | 对应界面字段 |
|---|---|---|
| `orderId` | 订单号 | 订单id |
| `drugStore` | 客户（药店）编码（模糊） | 药店 |
| `phone` | 收货电话 | 手机号 |
| `order_time` | **数组** `[起ISO, 止ISO]` | 下单时间 |
| `logisticsNo` | 快递单号 | 快递单号 |
| `drugname` | 商品名（模糊） | 商品名称 |
| `orderTypeList` | 多选数组 | 订单类型 |
| `deliver_alone` | 开单组合（标志位） | 开单组合 |
| `wholesale_type` | 订单活动类型 | 订单活动类型 |
| `delivery_lack` | 开单后需退款（标志位） | 开单后需退款 |
| `pay_on_cash` | 收款方式（标志位） | 收款方式 |
| `is_close` | 结算状态（标志位） | 结算状态 |
| `subTypeList` | 多选数组 | 药店类型 |
| `drugstore_id` | 药店 ID | 药店ID |
| `latestCollectTime` | 揽收情况（标志位） | 揽收情况 |
| `insBundleDeputyFlag` | 医械城拼团换购（标志位） | 医械城拼团换购 |
| `order_source` | 医械城订单（标志位） | 医械城订单 |
| `tbBundled` | 随心购订单（标志位） | 随心购订单 |
| `wholesale_id` | 活动 ID | 活动ID |
| `area` | 地区（多选数组） | 地区 |
| `acc_end_time` | **数组** `[起ISO, 止ISO]` | 处理时间 |
| `clear_time` | **数组** `[起ISO, 止ISO]` | 申请结算时间 |
| `deliverFeeFlag` | 运费（标志位） | 运费 |
| `containHempFlag` | 特殊药品（标志位） | 特殊药品 |
| `autograpFlag` | 签收回执（标志位） | 签收回执 |
| `autograpFlag2` | 购销合同（标志位） | 购销合同 |
| `storeInvoiceType` | 发票类型 | 发票类型 |
| `warehouseCode` | 分仓筛选（裸名） | 分仓筛选 |
| `orderShipping` | 随货同行单（标志位） | 随货同行单 |
| `operationFlag` | 运营标签（标志位） | 运营标签 |
| `bindType` | 区域标签 | 区域标签 |
| `isTraceCode` | 是否有追溯码（标志位） | 是否有追溯码 |
| `isHostedDrug` | 托管（标志位） | 托管 |
| `maintainPriceType` | 维价类型 | 维价类型 |
| `tcmStoreGroupOrderFlag` | 多品凑单订单（标志位） | 多品凑单订单 |
| `cert_status` | 资质状态（见 `scm_b1订单列表.md §2` 状态） | 公共 |
| `tabProcessStatus` | 状态页签 `1`~`9`（`8`=配送完成已验证） | 公共 |
| `order_str` | 综合关键词 | 公共 |
| `is_logist` | 是否物流 | 公共 |
| `invoiceCount` | 发票张数 | 公共 |
| `page` / `pagesize` | `page` 从 1；`pagesize` 默认 10（**小写 s**） | 公共 |

> **重要更正（浏览器实测，2026-11-11）**：此前「`<响应字段名>List` 约定」**不成立**。实测（Playwright 驱动系统 Edge，对 35 个筛选字段逐字段隔离设值+抓包，见 本文档 §2 筛选项）表明：除 `orderTypeList`/`subTypeList`/`area` 为真正数组外，绝大多数开关/枚举类筛选以**独立标志位参数**提交（如 `pay_on_cash`、`is_close`、`deliver_alone`、`latestCollectTime`、`deliverFeeFlag`、`containHempFlag`、`autograpFlag`、`autograpFlag2`、`storeInvoiceType`、`operationFlag`、`bindType`、`isTraceCode`、`isHostedDrug`、`maintainPriceType`、`tcmStoreGroupOrderFlag`、`insBundleDeputyFlag`、`order_source`、`tbBundled`、`orderShipping`、`wholesale_type`、`delivery_lack`），**请勿再套用 List 约定**。`receive_status` 非筛选参数（请求中恒为 `''`）。
> 上表 35 个筛选参数名**全部经浏览器实测锁定**，覆盖度见 本文档 §2 筛选项（均 ✅）。公共参数 `token/platform/version/ex/ua` 等鉴权参另见 `本文 §公共参数`。

#### 3. 调用样本

> 订单模块 `build_body` 会用 `--param start=` / `--param end=`（日期，自动组装成 `order_time` 数组），**优先用这两个**；直接传 `--param order_time='[...]'` 在 PowerShell 下引号易丢失，不建议。
> CLI `--param` 支持 JSON 数组/对象（`value` 以 `[`/`{` 开头即按 JSON 解析），但订单时间区间用 start/end 更稳。

```bash
# 默认（最近 30 天、页签=配送完成 tab=8）
python scm.py query --module order --limit 20

# 时间范围 + 客户 + 页签 + 快递单号
python scm.py query --module order \
  --param start=<起> --param end=<止> \
  --param drugStore=<客户编码> --param tabProcessStatus=<页签码> --param logisticsNo=<快递单号>

# 页签计数
python scm.py query --module order --count
```

> 若返回 `total:0`：先放宽 `--param start=`/`end=` 与 `tabProcessStatus`；实时账号无对应数据时列表为空属正常（字段映射以采集真实响应为准，见 §4）。

最小请求体：

```json
{
  "page": 1, "pagesize": 10,
  "order_time": ["<起 YYYY-MM-DDTHH:mm:ss+08:00>", "<止 YYYY-MM-DDTHH:mm:ss+08:00>"],
  "orderId": "", "drugStore": "", "phone": "", "logisticsNo": "",
  "drugname": "", "drugstore_id": "", "wholesale_id": "",
  "cert_status": "", "tabProcessStatus": 8, "order_str": "",  // 8=配送完成(CLI默认)；抓包样本为1，按页签需求改
  "is_logist": "", "invoiceCount": "", "receive_status": "",
  "ex": "AllOrdersList", "lastBuildTime": "2026-11-09 20:28"
}
```

#### 4. 返回字段（行级，节选）

> **2026-11-12 实测全量**：抓真实响应得 `data={pageNo,pageSize,totalRecord,totalPage,results[]}`，返回行 **177 个顶层字段 + `orderDetails[]` 内 53 字段**（本次 `totalRecord=12`）。全量键名清单见本文档字段对照（§5），分组映射见 `scm_b1订单列表.md §2`，原始响应 `过程区/账号权限实测/response_dump.json`。下表为核心分组：

- **订单标识**：`orderId` `orderSn` `orderTypeName` `className` `orderTime` `status` `processStatus`/`processStatusName`
- **物流**：`logisticsId` `logisticsNo` `logisticsName` `isCar` `thirdDelivery` `isLogistReject`
- **药店/收货**：`storeTitle` `storeFullName` `drugstoreBranchId` `providerId` `providerCode` `receiverName`/`receiverPhone`/`receiverAddress`
- **金额**：`orderPay` `totalCost` `actualCost` `deliverFee` `couponPay` `subsidyPay`
- **发票**：`invoiceSign` `invoiceTypeName` `storeInvoiceType`
- **售后**：`hasAfterSale` `latestRefundType` `latestRefundStatus` `refundAmount`
- **资质/异常**：`certStatus` `isAbnormal` `smApplyStatus` `specialFlag` `isTraceCode` `isHostedDrug`
- **商品明细**：`orderDetails[]`（见 `scm_b1订单列表.md §2` 末行）

#### 5. 实时概览 / 融合状态

- `realTimeOrderInfo`：`newOrder`/`newCli`/`waitAuditRefund`/`unprocessedOrder`/`unShippedOrder`/`urgeShipOrder`（计数）。
- `fusedStatusInfo`：`maxDayDeliveryQty`/`toCollectOrderNumber`/`fusedTimes`/`providerStatus`/`fusedStatus`（供货融合状态，非列表筛选）。

#### 6. 限制

- 只读；不提供写操作。
- `tabProcessStatus` 各页签名称以页面为准（`8`=配送完成已验证）。
- 展开搜索：35 个筛选参数名 **全部浏览器实测锁定**（本文档 §2 筛选项），对应**下拉选项与提交值**见 本文档字段对照（§5）（仅「订单类型」动态，其余静态）；旧的 `<响应字段名>List` 推断约定已作废，禁止套用。
- 异常标签计数端点见 本文档字段对照（§5） 与 本文档字段对照（§5）。

### 订单详情（API）

> 订单行内「查看证件 / 药师帮业务员 / 查看开票信息」按钮，以及质检报告，对应的只读接口。
> 公共参数/鉴权见 `SKILL.md §5` 与本文 §公共参数；字段映射见 `scm_b1订单列表.md §3~§5`。
本子板块为自营账号体系专属，摇钱树账号不调用）


#### 1. 接口总表

| # | 接口 | 用途 | 请求 | 返回 |
|---|---|---|---|---|
| 1 | `POST /scm-order/drugstore/getCertificateData` | 查看药店证件 | `orderId`+`storeId`+`receiverinfo` | `data.{storeInfo,storeInfoExt,storePapersInfo,allPapers,errorReason,base}` |
| 2 | `POST /scm-base/index/getSalesmenUserInfo` | 查看业务员 | 仅公共参数 | `data.{name,phone,qrcodeUrl,techContact}` |
| 3 | `POST /scm-order/wholesaleOrder/getDrugstoreInvoiceInfo` | 查看开票信息 | `drugstoreBranchId`+`storeInvoiceType` | `data.{taxNo,bankName,bankcardNo,picName,picAddress,invoicePhone,invoicePic}` ✅实测 |
| 4 | `POST /scm-base/index/getInvoiceAgreementInfo` | 发票协议/可选类型 | 仅公共参数 | 该药店可选发票类型列表 |
| 5 | `POST /scm-order/DrugCheckReport/getApplyDrugCheckData` | 申请质检报告数据 | 订单相关 | 报告数据（"申请报告未处理数"标签源） |
| 6 | `POST /scm-order/wholesaleOrder/getOrderInvApplyNotDoneCount` | 申请开票未开票数 | 仅公共参数 | `data.{count,per,isNonDrug}` |
| 7 | `POST /scm-order/wholesaleOrder/getOrderInvApplyPer` | 开票率 | 仅公共参数 | `data.{per,perLast,isNonDrug}` |
| 8 | `POST /scm-order/wholesaleOrder/providerAbnormalOrderCount` | 异常标签总计数 | 仅公共参数 | `data`（int 0 或 各标签 dict） |

---

#### 2. 查看药店证件（`getCertificateData`）

请求体：

```json
{ "orderId": 715214322, "storeId": 3322351,
  "receiverinfo": "重庆市重庆市重庆市九龙坡区杨家坪街道西郊路19号4幢附6号",
  "token": "…", "platform": "scm-admin", "version": "1.0.3" }
```

响应 `data`：

| 子结构 | 关键字段 | 界面字段 |
|---|---|---|
| `storeInfo` | `storetitle`、`fullName`(**营业执照名称**)、`invoiceType`、`taxFlag`、`subType`/`realSubType`/`childSubType`、`certStatus` | 药店名称/营业执照名称/药店类型 |
| `storeInfoExt` | `bePapersSyn`、`systemCheckId`、`manCheck` | ERP客户信息待确认判定 |
| `storePapersInfo[]` | `picTitleId`/`picName`/`no`/`name`/`beginDate`/`endDate`/`isLongEnd`/`longEndDate`/`proxyOpername`/`principal`/`qualityManager`/`picAddress`/`phone`/`certifiUnit`/`areaPrefix`/`picUrl` | 证件明细 |
| `allPapers` | 字典（键=证件类型 ID：4/6/7/16/2/3/31/32…50+） | 门店照片/其它证件 |
| `errorReason[]` | `codeValue`/`codeName` | 证件异常原因 |
| `base` | `providerId`/`providerName`/`tabNum`/`orderInfo` | 供应商/订单基础 |

`storePapersInfo` 实测 4 类（picTitleId → 名称 → 界面映射）：

| picTitleId | 名称 | 采集字段 → 界面 |
|---|---|---|
| 4 | 营业执照 | `no`=社统编号；`fullName`=营业执照名称 |
| 6 | 采购人员身份证扫描件 | `name`=姓名、`no`=身份证号、`beginDate`=发证日期、`endDate`/`isLongEnd`=有效期至(长期)、`longEndDate` |
| 7 | 采购委托书扫描件 | `name`=姓名、`no`=身份证号、`phone`=电话、`beginDate`=起始日期、`endDate`/`isLongEnd`=有效期至(长期) |
| 16 | 医疗机构执业许可证/诊所备案证 | `name`=许可证店名、`no`=证书编号、`principal`=法定代表人、`qualityManager`=主要负责人、`beginDate`=发证日期、`endDate`=有效期至、`certifiUnit`=发证机关、`areaPrefix`=省市区、`picAddress`=证件地址 |

> 「长期」以 `isLongEnd=1` + `longEndDate` 表示。

---

#### 3. 查看开票信息（按钮）✅ 已实机验证

**接口**：`POST /scm-order/wholesaleOrder/getDrugstoreInvoiceInfo`（已实机调用，返回真实开票资料）

请求体：

```json
{ "drugstoreBranchId": 2534281, "storeInvoiceType": 1,
  "token": "…", "platform": "scm-admin", "version": "1.0.3" }
```

| 参数 | 说明 |
|---|---|
| `drugstoreBranchId` | 药店分支 ID（取列表行 `drugstoreBranchId`） |
| `storeInvoiceType` | 发票类型（1=采集样本；可选类型来自 `getInvoiceAgreementInfo`） |

响应 `data`（与界面 7 字段逐项对应，实机样本）：

| 界面字段 | 响应 key | 实机样本值 |
|---|---|---|
| 税号 | `taxNo` | 91520329MAAJW1P25H |
| 开户银行 | `bankName` | （部分药店空） |
| 开户账号 | `bankcardNo` | （部分药店空） |
| 公司名称 | `picName` | 余庆县吕生举药房 |
| 公司地址 | `picAddress` | 余庆县松烟镇江北路70号 |
| 联系电话 | `invoicePhone` | `<联系电话，已脱敏>` |
| 发票图片 | `invoicePic` | 图片 URL（样本 None） |

> 发票类型候选值由 `getInvoiceAgreementInfo` 提供；列表行另有 `invoiceSign`/`invoiceTypeName` 标记是否开票/类型。

---

#### 4. 查看业务员（`getSalesmenUserInfo`）

请求：仅公共参数。响应 `data`：

| 字段 | 界面 |
|---|---|
| `name` | 业务员名称 |
| `phone` | 业务员手机号 |
| `qrcodeUrl` | 二维码 |
| `techContact` | 技术联系人 |

> 点击列表行「药师帮业务员」按钮即调用；返回当前订单对应业务员信息。

---

#### 5. 质检报告（`getApplyDrugCheckData`）

`POST /scm-order/DrugCheckReport/getApplyDrugCheckData`（采集 11 次）。用于「申请报告未处理数」标签与查看报告。请求/响应结构采集未展开，调用前以真机实测为准；本接口登记为"详情-报告"已可用，参数待补。

---

#### 6. 异常标签计数端点

顶部「标签筛选0/1」共 9 个标签的数据源：

| 标签 | 端点 | 状态 |
|---|---|---|
| 申请开票未开票数 | `getOrderInvApplyNotDoneCount` → `data.{count,per,isNonDrug}` | ✅实测响应 |
| 申请报告未处理数 | `getApplyDrugCheckData`（见 §5） | ✅端点定位 |
| 其余 7 个（超72h/超24h未揽收、ERP待确认、发货超5天未签收、部分未开单、电汇待审核、物流异常） | `providerAbnormalOrderCount` | ⚠️端点定位，`data` 变体（int 0 / 各标签 dict）待带数据账号复验 |

> 详细字段映射见 本文档字段对照（§5）。

---

#### 7. 限制

- 全部只读；写操作（改备注/改单/退款）不在本板块。
- `getCertificateData` 必须带 `orderId`+`storeId`+`receiverinfo`（从列表行取）。
- 开票信息（`getDrugstoreInvoiceInfo`）、申请开票未开票数（`getOrderInvApplyNotDoneCount`）已实机验证；质检报告/异常标签聚合的细项待带数据账号复验。

## 3. 业务操作


> 当前订单板块文档未收录独立写操作接口；订单查询/详情中的证件、开票信息、业务员、质检报告、异常标签均属信息查询动作。

## 4. 数据导出

### 4.0 本板块导出的形态

**订单列表页有多个导出入口，形态不同**：

| 界面按钮 | 接口 | 形态 | 实测 |
|---|---|---|---|
| **导出订单明细** | `POST /scm-order/wholesaleOrder/exportProviderOrder` | **同步**（直接返回文件） | ✅ 8,539 字节 xlsx |
| （工序/处理单导出） | `POST /scm-order/wholesaleOrder/exportProviderOrderProcess` | **同步** | ✅ 3,526 字节 xlsx |
| **自定义导出订单** | **待抓包确认** | **异步**（进导出任务列表） | ⏳ 静态逆向未定位 |
| 导出订单（旧） | `POST /scm-order/wholesaleOrder/exportOrder` | 返回非文件内容 | ⚠ 不可用（72 字节 JSON） |

**同步导出**：`summary` 含 `binary`，无 `code` 包络，不产生任务记录。
**异步导出**：返回 `recordId`，进「导出任务列表」，用 `export_task_list` 轮询（`pageNo`/`pageSize`），
`status=4` 为中间态（大导出需 15~30 分钟），`status=3` 取 `qiniuUrl` 下载（带 `Referer: https://scm.ysbang.cn/`）。

> ⚠️ **`exportCustomerServiceData` 不是订单导出**：它 `templateType=10` 产出的任务名是「最近7日消息记录」，
> 属客服消息模块。**不要拿它当订单导出。**

### 订单导出（API）

> 两种导出：① 直接 CSV（`batchExportOrder` / `exportProviderOrder`）；② 自定义导出（`exportOrderData` 走通用导出中心）。
> 公共参数/鉴权见 `SKILL.md §5` 与本文 §公共参数；导出任务轮询/下载见**本文 §4.3**。
> 字段组/模板见 `scm_b1订单列表.md §6`；筛选参数见 `scm_b1订单列表.md §1`。
本子板块为自营账号体系专属，摇钱树账号不调用）


#### 1. 接口总表

| # | 接口 | 方式 | 用途 |
|---|---|---|---|
| 1 | `GET /provider.php/Admin/ApiRouter/batchExportOrder` | GET | 直接导出 CSV（浏览器下载） |
| 2 | `POST /scm-order/wholesaleOrder/exportProviderOrder` | POST/GET | SCM 直接导出（含 `area[]`） |
| 3 | `POST /export-file/file/exportOrderData/v100` | POST | 自定义导出（异步，通用导出中心） |
| 4 | `POST /export-file/file/getSelectFields/v100` | POST | 取可选导出字段组 |
| 5 | `POST /export-file/file/getAllCustomizeTemplate/v100` | POST | 取已有自定义模板 |
| 6 | `POST /export-file/file/getExportTaskRecord/v100` | POST | 轮询/下载导出任务 |

---

#### 2. 直接导出 CSV

##### 2.1 `batchExportOrder`（GET，采集实测 query 全量）

```
GET /provider.php/Admin/ApiRouter/batchExportOrder
  ?page=1&pagesize=100
  &cert_status=&orderId=&drugStore=&phone=
  &order_time[0]=<起时刻>&order_time[1]=<止时刻>
  &logisticsNo=&drugname=&drugstore_id=&wholesale_id=
  &tabProcessStatus=<页签码>&order_str=&is_logist=&invoiceCount=&receive_status=
  &warehouseCode=<分仓码或留空>    # 分仓筛选；全量留空
  &endday=<起YMD>-<止YMD>         # 日期(YYYYMMDD-YYYYMMDD)，与 order_time 一致
  &starttime=00:00:00&endtime=23:59:59
  &usedForWeb=1
```

> ⚠️ 上方为**参数形态示例**（时间/页签/分仓均为占位符）：`order_time`/`endday` 按当前查询区间换算，`tabProcessStatus` 与列表页签一致，**全量导出去掉 `warehouseCode` 筛选**；照抄抓包里的历史日期+特定仓会导出空或错范围。

- 与列表共用全部筛选参数，额外：`warehouseCode`、`endday`、`starttime`/`endtime`、`usedForWeb=1`。
- 响应即 CSV（浏览器直接下载），非异步任务。

##### 2.2 `exportProviderOrder`（SCM 端点）

请求体同样含 `page`/`pagesize`/`order_time[]`/`orderId`/`drugStore`/`phone`/`logisticsNo`/`drugname`/`drugstore_id`/`wholesale_id`/`tabProcessStatus`/`area[]`/`order_str`/`is_logist`/`invoiceCount`/`receive_status` 等。属 SCM 侧直接导出实现。

---

#### 3. 自定义导出

##### 3.1 流程

1. `getSelectFields/v100` → 取可选字段组（`orderList`/`drugList`/`receiptList`/`storeList`/`logisticsList`，见 `scm_b1订单列表.md §6`）。
2. `getAllCustomizeTemplate/v100` → 取已有模板（如 `455168` KA连锁总部订单明细、`455169` KA商业公司订单明细、`86088` 订单ID+客户信息、`204496` 药店金额、`204534` 分拣）。
3. `exportOrderData/v100` → 提交导出（异步）。
4. `getExportTaskRecord/v100` → 轮询 → `qiniuUrl` 下载（见**本文 §4.3 导出列表 / 轮询**）。

##### 3.2 `exportOrderData/v100` 请求体（采集实测）

```json
{
  "timeType": 0,                 // 0=下单时间 / 1=支付时间
  "templateType": 2,             // 模板类型（订单明细/处理流水/快递信息/自定义）
  "templateId": <从 getAllCustomizeTemplate 运行时取得>,          // 模板ID（来自 getAllCustomizeTemplate）
  "startTime": "2026-04-30T16:00:00.000Z",
  "endTime": "2026-05-14T16:00:00.000Z",
  "isDH": 0,
  "orderId": "", "drugStore": "", "phone": "",
  "logisticsNo": "", "drugname": "", "drugstore_id": "",
  "processStatus": ["1","2","3","4","5","6","8","9"],  // 订单处理状态（数组）
  "sqlParams": "{...ES查询串...}"   // 后端自动生成，无需手填
}
```

| 参数 | 界面 | 取值 |
|---|---|---|
| `timeType` | 时间类型 | `0`=下单时间 / `1`=支付时间 |
| `templateType` | 导出模板 | `2`（订单明细类；其余类型待实测） |
| `templateId` | 模板 | `getAllCustomizeTemplate` 返回的 ID；自定义模板选其一 |
| `processStatus` | 订单处理状态 | 数组：`1`待处理 `2`资质审核 `3`正在开单 `4`分拣中 `5`待配送 `6`配送中 `8`配送完成 `9`整单退款（"所有状态"传全数组） |
| `startTime`/`endTime` | 时间区间 | ISO |
| `isDH` | 电汇支付？ | `0`；支付方式筛选参数名采集未明确，待实测 |

> **支付方式（全部/电汇支付）**：采集请求体未显式出现该参数名（`isDH` 疑似相关但语义不明），**待真机实测**确认参数名后再写入调用代码。

##### 3.3 字段组（自定义模板选字段时）

`getSelectFields/v100` 返回 `orderList`(17)/`drugList`(13)/`receiptList`(6)/`storeList`(2)/`logisticsList`(0) 五组可选字段，用户勾选后并入模板。详见 `scm_b1订单列表.md §6`。

#### 4. 限制

- 直接 CSV 与自定义导出**筛选参数同源**（见 `scm_b1订单列表.md §1`），但自定义导出用 `processStatus[]` 表达"订单处理状态"，列表用 `tabProcessStatus` 表达"页签状态"，二者不同。
- 导出任务机制同控销组：异步 → 轮询 `getExportTaskRecord` → 下载，避免重复提交触发 `40003` 限流。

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