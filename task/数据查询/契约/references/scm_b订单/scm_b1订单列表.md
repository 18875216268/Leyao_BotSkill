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

#### 2. 列表筛选参数

公共参数 `ex:"AllOrdersList"`、`lastBuildTime`。业务参数：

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

> **参数形态说明**：除 `orderTypeList`/`subTypeList`/`area` 为数组外，绝大多数开关/枚举类筛选以**独立标志位参数**提交（如 `pay_on_cash`、`is_close`、`deliver_alone`、`latestCollectTime`、`deliverFeeFlag`、`containHempFlag`、`autograpFlag`、`autograpFlag2`、`storeInvoiceType`、`operationFlag`、`bindType`、`isTraceCode`、`isHostedDrug`、`maintainPriceType`、`tcmStoreGroupOrderFlag`、`insBundleDeputyFlag`、`order_source`、`tbBundled`、`orderShipping`、`wholesale_type`、`delivery_lack`），**请勿再套用 List 约定**。`receive_status` 非筛选参数（请求中恒为 `''`）。
上表 35 个筛选参数名覆盖 本文档 §2 筛选项。公共参数 `token/platform/version/ex/ua` 等鉴权参另见 `本文 §公共参数`。
> **补充**：另有 `trafficSupportOrderFlag`（流量扶持订单）、`fast_status`（客户接受状态 1~9）、`fromLyh`（邻药汇）三个参数有效（传 1 后结果集变化）。**未设值的筛选字段不出现在请求体中**（默认请求体仅含 page/pagesize/orderId/drugStore/phone/order_time/logisticsNo/drugname/drugstore_id/wholesale_id/tabProcessStatus/order_str/is_logist/invoiceCount/receive_status/cert_status）。鉴权 `token` 由执行器注入 body（值取登录 cookie 的 ysbang_adminToken）。

#### 3. 调用样本

> 订单模块 `build_body` 会用 `--param start=` / `--param end=`（日期，自动组装成 `order_time` 数组），**优先用这两个**；直接传 `--param order_time='[...]'` 在 PowerShell 下引号易丢失，不建议。
> CLI `--param` 支持 JSON 数组/对象（`value` 以 `[`/`{` 开头即按 JSON 解析），但订单时间区间用 start/end 更稳。

```bash
# 先查本执行器支持的 action
python scripts/scm_b订单/scm_b1订单列表执行器.py --list-actions

# 按 action 调用（示例：导出订单列表；具体参数以 --list-actions 为准）
python scripts/scm_b订单/scm_b1订单列表执行器.py --action export \
  --set start=<起> --set end=<止> --set drugStore=<客户编码> --dry-run
```

> 若返回 `total:0`：先放宽 `--param start=`/`end=` 与 `tabProcessStatus`；实时账号无对应数据时列表为空属正常（字段映射以采集真实响应为准，见 §4）。

最小请求体：

```json
{
  "page": 1, "pagesize": 10,
  "order_time": ["<起 YYYY-MM-DDTHH:mm:ss+08:00>", "<止 YYYY-MM-DDTHH:mm:ss+08:00>"],
  "orderId": "", "drugStore": "", "phone": "", "logisticsNo": "",
  "drugname": "", "drugstore_id": "", "wholesale_id": "",
  "cert_status": "", "tabProcessStatus": 8, "order_str": "",  // 8=配送完成(CLI默认)；按页签需求改
  "is_logist": "", "invoiceCount": "", "receive_status": "",
  "ex": "AllOrdersList", "lastBuildTime": "<构建时刻>"
}
```

#### 4. 返回字段（行级，节选）

> **全量字段**：接口响应得 `data={pageNo,pageSize,totalRecord,totalPage,results[]}`，返回行 **178 个顶层字段 + `orderDetails[]` 内 54 字段**。完整键名清单见本文档 §5「全量字段清单」，分组映射见 `scm_b1订单列表.md §2`。下表为核心分组：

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
- 展开搜索：35 个筛选参数名（本文档 §2 筛选项），对应**下拉选项与提交值**见 本文档 §5（仅「订单类型」动态，其余静态）；筛选参数以独立标志位提交，不套用 `<响应字段名>List` 约定。
- 异常标签计数端点见 本文档字段对照（§5） 与 本文档字段对照（§5）。

### 订单详情（API）

> 订单行内「查看证件 / 药师帮业务员 / 查看开票信息」按钮，以及质检报告，对应的只读接口。
> 公共参数/鉴权见 `SKILL.md §5` 与本文 §公共参数；字段映射见 `scm_b1订单列表.md §3~§5`。
本子板块为自营账号体系专属，摇钱树账号不调用）


#### 1. 接口总表

| # | 接口 | 用途 | 请求 | 返回 |
|---|---|---|---|---|
| 1 | `POST /scm-order/drugstore/getCertificateData` | 查看药店证件（执行器 action `detail`）| `orderId`+`storeId`+`receiverinfo` | `data.{storeInfo,storeInfoExt,storePapersInfo,allPapers,errorReason,base}`；⚠️ 正确前缀是 `/scm-order/drugstore/`，不是 `/wholesaleOrder/`（后者不可用）|
| 2 | `POST /scm-base/index/getSalesmenUserInfo` | 查看业务员 | 仅公共参数 | `data.{name,phone,qrcodeUrl,techContact}` |
| 3 | `POST /scm-order/wholesaleOrder/getDrugstoreInvoiceInfo` | 查看开票信息 | `drugstoreBranchId`+`storeInvoiceType` | `data.{taxNo,bankName,bankcardNo,picName,picAddress,invoicePhone,invoicePic}` |
| 4 | `POST /scm-base/index/getInvoiceAgreementInfo` | 发票协议/可选类型 | 仅公共参数 | 该药店可选发票类型列表 |
| 5 | `POST /scm-order/DrugCheckReport/getApplyDrugCheckData` | 申请质检报告数据 | 订单相关 | 报告数据（"申请报告未处理数"标签源） |
| 6 | `POST /scm-order/wholesaleOrder/getOrderInvApplyNotDoneCount` | 申请开票未开票数 | 仅公共参数 | `data.{count,per,isNonDrug}` |
| 7 | `POST /scm-order/wholesaleOrder/getOrderInvApplyPer` | 开票率 | 仅公共参数 | `data.{per,perLast,isNonDrug}` |
| 8 | `POST /scm-order/wholesaleOrder/providerAbnormalOrderCount` | 异常标签计数（物流异常） | 仅公共参数 | `data`（int） |
| 9 | `POST /scm-order/wholesaleOrder/orderTopNums` | **异常标签计数主端点** | 仅公共参数 | `data.{collectOver72h,collectOver48h,collectOver24h,storeNameNum,deliveryBackNum,unsignOver120h,deliverOver5Days,aback}` |
| 10 | `POST /scm-order/helpAdmin/getHandlingUrgeOrderCount` | 电汇待审核计数 | 仅公共参数 | `data`（int） |

---

#### 2. 查看药店证件（`getCertificateData`）

请求体：

```json
{ "orderId": <订单ID>, "storeId": <药店ID>,
  "receiverinfo": <从列表行取收货地址>,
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

`storePapersInfo` 共 4 类（picTitleId → 名称 → 界面映射）：

| picTitleId | 名称 | 采集字段 → 界面 |
|---|---|---|
| 4 | 营业执照 | `no`=社统编号；`fullName`=营业执照名称 |
| 6 | 采购人员身份证扫描件 | `name`=姓名、`no`=身份证号、`beginDate`=发证日期、`endDate`/`isLongEnd`=有效期至(长期)、`longEndDate` |
| 7 | 采购委托书扫描件 | `name`=姓名、`no`=身份证号、`phone`=电话、`beginDate`=起始日期、`endDate`/`isLongEnd`=有效期至(长期) |
| 16 | 医疗机构执业许可证/诊所备案证 | `name`=许可证店名、`no`=证书编号、`principal`=法定代表人、`qualityManager`=主要负责人、`beginDate`=发证日期、`endDate`=有效期至、`certifiUnit`=发证机关、`areaPrefix`=省市区、`picAddress`=证件地址 |

> 「长期」以 `isLongEnd=1` + `longEndDate` 表示。

**证件错误端点**：`POST /scm-order/drugstore/getStorePicError`，入参 `{storeId, picTitleId:[1,4,6,7,16]}`（UI 点「查看证件」时同时请求），返回 `data:{}`（无错误）。

---

#### 3. 查看开票信息（按钮）✅ 已实机验证

**接口**：`POST /scm-order/wholesaleOrder/getDrugstoreInvoiceInfo`（已实机调用，返回真实开票资料）

请求体：

```json
{ "drugstoreBranchId": <药店ID>, "storeInvoiceType": 1,
  "token": "…", "platform": "scm-admin", "version": "1.0.3" }
```

| 参数 | 说明 |
|---|---|
| `drugstoreBranchId` | 药店分支 ID（取列表行 `drugstoreBranchId`） |
| `storeInvoiceType` | 发票类型（1=采集样本；可选类型来自 `getInvoiceAgreementInfo`） |

响应 `data` 字段（与界面字段逐项对应，实际值随药店不同；部分字段可能为空）：

| 界面字段 | 响应 key |
|---|---|
| 税号 | `taxNo` |
| 开户银行 | `bankName` |
| 开户账号 | `bankcardNo` |
| 公司名称 | `picName` |
| 公司地址 | `picAddress` |
| 联系电话 | `invoicePhone` |
| 发票图片 | `invoicePic` |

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

> **接口语义澄清**：此接口**无参数**，返回的是**当前登录商家自己的客服/技术对接人**（座机号形式），**不是客户/订单的业务员**。
> **查某客户的业务员**（药师帮业务员/乐药特推业务员，含 BD/KA）走订单列表：行内字段 `salesName`/`salesPhone`（药师帮）、`leyoPartnerName`/`leyoPartnerPhone`（乐药特推）。点行内「药师帮业务员」按钮**零 API 请求**、纯弹窗展示行数据（字段有值，含 KA 业务员）。无"按客户ID直取业务员"的独立接口。

---

#### 5. 质检报告（`getApplyDrugCheckData`）

`POST /scm-order/DrugCheckReport/getApplyDrugCheckData`。用于「申请报告未处理数」标签与查看报告。无参（仅公共参数）调用返回 `data.{applyNum, lastWeekApplyNum, applyNotUploadNum, applyUploadRate48hStr, lastWeekApplyUploadRate48hStr}`，其中 `applyNotUploadNum`=未上传报告数、`applyUploadRate48hStr`=48h 上传率。详情列表另见 `queryDrugCheckReportList`（分页）、`queryDrugCheckReportListCount`。

---

#### 6. 异常标签计数端点

顶部「标签筛选0/1」共 9 个标签的数据源：

| 标签 | 端点 | 返回 |
|---|---|---|
| 超72h/超24h未揽收、ERP客户信息待确认、发货后超5天未签收、部分未开单 | **`POST /scm-order/wholesaleOrder/orderTopNums`** | `data.{collectOver72h, collectOver48h, collectOver24h, storeNameNum, deliveryBackNum, unsignOver120h, deliverOver5Days, aback}` |
| 申请开票未开票数 | `getOrderInvApplyNotDoneCount` | `data.{count,per,isNonDrug}` |
| 申请报告未处理数 | `getApplyDrugCheckData`（见 §5） | `data.{applyNotUploadNum, applyUploadRate48hStr,...}` |
| 电汇待审核 | `getHandlingUrgeOrderCount` | `data`（int 计数）|
| 物流异常 | `providerAbnormalOrderCount` | `data`（int，本账号返回 0）|

> `orderTopNums` 是标签计数**主端点**（`countKey` 与之对应：`collectOver72h`/`collectOver24h`/`storeNameNum`/`deliveryBackNum`/`unsignOver120h`）。筛选时统一用 `fast_status`（1~9），与计数端点无关。
> 详细字段映射见 本文档字段对照（§5）。

---

#### 7. 限制

- 查询类全部只读；写操作（改备注/删发票）见 §3.8，须显式授权（--confirm-write）。
- `getCertificateData` 必须带 `orderId`+`storeId`+`receiverinfo`（从列表行取）。
- 开票信息、申请开票未开票数、质检报告、异常标签计数（`orderTopNums`/`providerAbnormalOrderCount`/`getHandlingUrgeOrderCount`）均已实机验证。

## 3. 业务操作


> 订单查询/详情中的证件、开票信息、业务员、质检报告、异常标签属信息查询；写操作（改备注/删发票）见 §3.8。


### 3.8 行操作独立接口（证件/发票/备注/快递）

订单列表行内按钮与二级弹窗调用的独立接口。界面由 `providerInfo` 能力开关决定新旧入口：新入口为 SPA 弹窗（可直接调下列接口），老入口为老 PHP iframe（需老系统登录态）。**Agent 取数直接调下列 SPA 接口，无需 UI 分支。**

| 界面操作 | 端点（执行器 action）| 请求 | 返回 |
|---|---|---|---|
| 查看药店证件 | `getCertificateData`（别名 `detail`）| `orderId`+`storeId`+`receiverinfo` | `data.{storeInfo,storePapersInfo,allPapers,...}` |
| 证件错误 | `getStorePicError` | `storeId`+`picTitleId[]` | `data`（字典）|
| 查看开票信息（**新版**）| `showInvoice` | `{orderId}`（Number）| `data[]`：发票对象 `{id,invoiceName,cdatetime,isOfd,invoiceUrlLocal(PDF),invoiceUrlJpg, ...}` |
| 查看开票信息（**旧版**）| `getDrugstoreInvoiceInfo` | `drugstoreBranchId`+`storeInvoiceType` | `data.{taxNo,bankName,bankcardNo,picName,picAddress,invoicePhone,invoicePic}` |
| 发票协议/类型 | `getInvoiceAgreementInfo` | 仅公共参数 | `data.{status,serviceAgreementTempUrl}` |
| 检查发票 | `getInvoiceUrl` | `{orderId}` | `data` |
| **删除电子发票**（写）| `delInvById` | `{id}`（发票 id，来自 showInvoice）| 成功消息；**须 --confirm-write** |
| 历史备注 | `noteLog` | `{orderId}` | `data[]`：备注日志 |
| 备注附件的文档 | `orderNote` | `{orderId}` | `data.{providerDoc,drugDoc,drugReport}` |
| **写备注**（写）| `orderNote` | `{orderIds:[...], process_note:"内容"}`（批量）| 成功消息；**须 --confirm-write** |
| 快捷备注语列表 | `returnNoteList` | 仅公共参数 | `data[]` |
| 发票承诺缺失提示 | `invoicePromiseMissing` | 仅公共参数 | `data.{missing,focus}` |
| 冷链温度报告 | `getColdStatus` | 仅公共参数 | `data`（冷链状态）|
| 查询快递（**新版**）| SPA 组件 `LogisticsTrace`（`useNewLogisticsTrace=1`）| UI 内传 orderId | 物流轨迹（组件自取数）|
| 查询快递（**旧版**）| 老 PHP `/WholesaleOrder/logisticsTrace?id=<orderId>` | GET iframe | 物流轨迹页面 |
| 编辑快递/发物流 | 路由 `LogisticsExpressDelivery`（query orderId/storeName）| UI 跳转 | 编辑页（非 API）|
| 商品详情 | 纯前端展开行内 `orderDetails[]`（**无独立接口**）| — | 行内明细 54 字段 |
| 上传电子发票/冷链报告/重传 | 老 PHP 或 multipart 上传，属业务写 | — | 本板块仅登记端点，不做写 |

**能力开关**（`providerInfo` 来自 list 响应 / `getProviderInfo4List2`）：
- `useNewShowInvoice=1`：开票信息走新版 `showInvoice` 弹窗；否则老 PHP `/Sale/showInvoice?order_id=`。
- `useNewLogisticsTrace=1`：查询快递走 SPA 组件；否则老 PHP `/WholesaleOrder/logisticsTrace?id=`。
- `useNewRefundHistory=1`：退款历史走 SPA 弹窗；否则老 PHP `/Refund/refundHistory?id=`。
- `useNewBatchExportOrder=1`：自定义导出走 SPA 弹窗；否则老 PHP `/ApiRouter/batchExportOrder`。

> 电子发票 PDF/JPG URL 带签名参数（`?sign=...`），直接 GET 即可下载，无需 Referer。

---

## 4. 数据导出

### 4.0 本板块导出的形态

**订单列表页有多个导出入口，形态不同**：

| 界面按钮 | 接口 | 形态 | 文件格式 |
|---|---|---|---|
| **导出订单明细** | `POST /scm-order/wholesaleOrder/exportProviderOrder` | **同步**（直接返回文件） | **xlsx**（文件名后缀是 `.csv` 但内容为 xlsx/PK 头）|
| （工序/处理单导出） | `POST /scm-order/wholesaleOrder/exportProviderOrderProcess` | **同步** | xlsx |
| **自定义导出订单** | `POST /export-file/file/exportOrderData/v100` | **异步**（进导出任务列表） | **GBK CSV**（经任务完成后取 `qiniuUrl` 下载）|
| 导出订单（旧） | `POST /scm-order/wholesaleOrder/exportOrder` | 返回非文件内容 | ⚠ 不可用（返回 JSON 非文件）|

**同步导出**：`summary` 含 `binary`，无 `code` 包络，不产生任务记录。
**异步导出**：`exportOrderData` 返回 `recordId` → 用 `export_task_list` 轮询（`pageNo`/`pageSize`）→ `status=3` 且 `fileName`/`qiniuUrl` 有值时下载。**下载 GET `qiniuUrl` 无需 Referer**；大导出需等待，任务列表仅保留 24 小时，过期后 `qiniuUrl` 清空。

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
| 4 | `POST /export-file/file/getSelectFields/v100` | POST | 取模板已选字段组（须 `templateType`；选模板时加 `templateId`）|
| 5 | `POST /export-file/file/getAllCustomizeTemplate/v100` | POST | 取已有自定义模板（`type:0`）|
| 6 | `POST /export-file/file/getExportTaskRecord/v100` | POST | 轮询/下载导出任务 |
| 7 | `POST /export-file/file/getOptionalFields/v100` | POST | 取可选字段全集（`type:0`）|
| 8 | `POST /export-file/file/createTemplate/v100` | POST | 新增导出模板 |
| 9 | `POST /export-file/file/deleteTemplateById/v100` | POST | 删除导出模板（`templateId`）|
| 10 | `POST /scm-order/orderExport/getDefaultParamsDesc` | POST | 导出筛选项描述（18 条）|
| 11 | `POST /scm-order/orderExport/getEsQuery` | POST | 按查询条件生成 `sqlParams` |
| 12 | `POST /scm-order/drugstore/getStorePicError` | POST | 证件错误（`storeId`+`picTitleId[]`，见 §3）|

> **Agent 重构执行器所需三元组**：§2 接口总表 + §3 详情接口总表 + §3.8 行操作独立接口 + 本文 §4 导出接口总表 + 公共文档 §4 字典端点，共 40 个 action 的完整 method/path（运行时以 `--list-actions` 为准）。**除 multipart 上传外全部 `content_type=json`**；公共参数/token 由执行器统一注入。

---

#### 2. 直接导出 CSV

##### 2.1 `batchExportOrder`（GET，query 全量）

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

> ⚠️ 上方为**参数形态示例**（时间/页签/分仓均为占位符）：`order_time`/`endday` 按当前查询区间换算，`tabProcessStatus` 与列表页签一致，**全量导出去掉 `warehouseCode` 筛选**。

- 与列表共用全部筛选参数，额外：`warehouseCode`、`endday`、`starttime`/`endtime`、`usedForWeb=1`。
- 响应即 CSV（直接下载），非异步任务。

##### 2.2 `exportProviderOrder`（SCM 端点）

请求体同样含 `page`/`pagesize`/`order_time[]`/`orderId`/`drugStore`/`phone`/`logisticsNo`/`drugname`/`drugstore_id`/`wholesale_id`/`tabProcessStatus`/`area[]`/`order_str`/`is_logist`/`invoiceCount`/`receive_status` 等。属 SCM 侧直接导出实现。

---

#### 3. 自定义导出

##### 3.1 入口机制（新版弹窗 vs 老 PHP iframe）

自定义导出按钮走哪个分支由 `providerInfo.useNewBatchExportOrder` 决定：
- `=1`：打开 **SPA 新版导出弹窗**，所有操作在 SPA 内完成，无需老系统登录——推荐/实际可用路径。
- `=0`：走老 PHP `GET /provider.php/ApiRouter/batchExportOrder` iframe，需老系统独立登录态（与 SPA token 分离），SPA 登录态下 iframe 显示登录页。

**Agent 调用导出接口无需 UI 分支**——直接按 §3.2 调 SPA 侧 API 即可；UI 分支只影响人手动操作时的入口形态。

##### 3.2 流程

1. `getOptionalFields/v100`（`{type:0}`）→ 取**可选字段全集**（`orderList`(17)/`drugList`(13)/`receiptList`(6)/`storeList`(2)/`logisticsList`(null)）。
2. `getSelectFields/v100`（`{templateType,templateId?}`）→ 取**当前模板已选字段**；`templateType` 必传，缺失报 `40004 模板类型不能为空`；`templateType=2` 时须带 `templateId`，否则返回空组。此接口即**界面下方字段区动态加载的唯一来源**：切换导出模板 radio（0/1/13/2）或选择具体自定义模板时，弹窗都会实时请求它并刷新字段区——不是本地缓存数据。
3. `getAllCustomizeTemplate/v100`（`{type:0}`）→ 取已有模板列表（`{templateId,name}`，运行时获取，数量与 ID 随账号变化）。典型模板名如「订单ID+客户信息」「药店金额」「分拣」「KA连锁总部订单明细」「销售数据」等。
4. `getEsQuery`（请求体同 `exportOrderData` 但无 `sqlParams`）→ 生成 `sqlParams`（ES 查询串，含 `testFlag`/`status`/`providerId`/`processStatus`/`orderTime` range/`order_relation`）。
5. `exportOrderData/v100` → 提交导出（异步，返回 `recordId`）。
6. `getExportTaskRecord/v100` → 轮询 → `status=3` 且 `qiniuUrl` 非空时下载（`fileName` GBK CSV）。

**模板增删改**：
- 新增：`POST /export-file/file/createTemplate/v100`，body `{name, type:0, containBeans:[field...], templateHeader:[fieldName...]}`。返回 `{code:40001,message:"创建模板成功",data:{templateId}}`。
- 编辑：**复用 `createTemplate` 带 `templateId`**（同一端点，非独立 updateTemplate），body `{name,templateId,type:0,containBeans,templateHeader}`；返回同一 `templateId` 即更新成功。
- 删除：`POST /export-file/file/deleteTemplateById/v100`，body `{templateId}`，返回 `{code:40001,message:"删除自定义模板成功"}`。
- `containBeans` 传 `getOptionalFields` 的 `field`（如 `orderId`/`orderSn`/`storeFullName`/`provinceName`），`templateHeader` 传对应中文名；**字段按组归属自动分类**（如 `provinceName` 归 `receiptList`），传入顺序不影响分组。
- **无效字段静默丢弃**：不属可选字段集的 `field`（如 `salesName` 业务员）不会落库——导出模板字段选项**不含业务员字段**。
- 约束：`templateType=2` 时必须带 `templateId`，否则 `exportOrderData` 报 `40003 模板不能为空`。

**ES 查询串辅助**：`getDefaultParamsDesc`（带查询条件，返回 18 个筛选描述）、`getEsQuery`（生成 `sqlParams`）。

##### 3.3 `exportOrderData/v100` 请求体

```json
{
  "timeType": 0,                 // 0=下单时间 / 1=支付时间
  "templateType": 0,             // 0=订单明细 / 1=订单处理流水 / 13=快递信息 / 2=自定义模板
  "templateId": <模板ID>,        // 仅 templateType=2 时必填，来自 getAllCustomizeTemplate
  "startTime": "<起 YYYY-MM-DDTHH:mm:ss.000Z>",
  "endTime": "<止 YYYY-MM-DDTHH:mm:ss.000Z>",
  "isDH": 0,                     // 0=全部 / 1=电汇支付 / 155=支付宝先采后付
  "orderId": "", "drugStore": "", "phone": "",
  "logisticsNo": "", "drugname": "", "drugstore_id": "",
  "processStatus": ["1","2","3","4","5","6","8","9"],
  "sqlParams": "{...由 getEsQuery 生成的 ES 查询串...}"
}
```

| 参数 | 界面 | 取值 |
|---|---|---|
| `timeType` | 时间类型 | `0`=下单时间 / `1`=支付时间 |
| `templateType` | 导出模板 | `0`=订单明细 / `1`=订单处理流水 / `13`=快递信息 / `2`=自定义模板 |
| `templateId` | 导出模板 | 仅 `templateType=2` 必填，`getAllCustomizeTemplate` 返回的 ID |
| `processStatus` | 订单处理状态 | 数组：`1`待处理 `3`审核资质 `2`正在开单 `4`分拣中 `5`待配送 `6`配送中 `8`配送完成 `9`整单退款（注意 `2`/`3` 顺序与 `tabProcessStatus` 不同；"所有状态"传全数组）|
| `startTime`/`endTime` | 时间区间 | ISO |
| `isDH` | 支付方式 | `0`=全部 / `1`=电汇支付 / `155`=支付宝先采后付 |
| `sqlParams` | ES 查询串 | 由 `getEsQuery` 生成，勿手填 |

> `getEsQuery` 请求体 = 上表去掉 `templateId`/`sqlParams`；返回 `data` 即 ES 查询 JSON，原样字符串化后作为 `sqlParams` 传入 `exportOrderData`。**`sqlParams` 必须用 `getEsQuery` 的真实返回**，传占位符虽被接口接受但导出任务会变 `status=5 已过期`。新弹窗默认时间快捷项为最近一周/一个月/三个月。

##### 3.4 字段组（自定义模板选字段时）

`getOptionalFields/v100` 返回字段全集：`orderList`(17)/`drugList`(13)/`receiptList`(6)/`storeList`(2)/`logisticsList`(null)，字段名与界面中文选项逐项对应。界面分组名为：订单信息/商品信息/配送信息/客户信息/快递信息（对应 key `orderList`/`drugList`/`receiptList`/`storeList`/`logisticsList`）。详见 `scm_b1订单列表.md §6`。

#### 4. 限制

- 直接 CSV 与自定义导出**筛选参数同源**（见 `scm_b1订单列表.md §1`），但自定义导出用 `processStatus[]` 表达"订单处理状态"，列表用 `tabProcessStatus` 表达"页签状态"，二者不同。
- 导出任务机制同控销组：异步 → 轮询 `getExportTaskRecord` → 下载，避免重复提交触发 `40003` 限流。

### 异步导出轮询（摘要）

**任务列表**：`--action export_task_list --set pageNo=1 --set pageSize=10`
→ `data.exportTaskRecordPageResult.results[]`，**按 `recordId` 精确匹配**（列表是店铺级共享的，不能取第一条）。

| `status` | 含义 | 处置 |
|---:|---|---|
| `0` / `1` | 进行中（`statusStr`="进行中"）| 等，此时 `fileName`/`qiniuUrl` 为空 |
| `3` | **已完成**（`statusStr`="已完成"）| `fileName`/`qiniuUrl` 有值时下载 |
| `4` | **中间态（不是失败）** | **等 15~30 分钟，勿重提** |
| `2` / `5` | 已过期 | 重新提交 |

**完成任务字段**：`{recordId, templateId, name, status:3, statusStr:"已完成", fileName, qiniuUrl, stime}`；过期任务 `fileName=null`/`qiniuUrl=""`（正常，列表保留 24 小时）。
**下载**：`GET {qiniuUrl}`（七牛域名 `/exportOrderData/YYYY/MM/<file>.csv`），**无需 Referer**；文件为 **GBK CSV**，表头即所选模板字段的中文名。
**限流**：新弹窗提示两次导出间隔 ≥10 分钟、尽量导出一个月内数据；同类型 1 分钟最多 2 次，`40003` 后等 ≥75 秒。
**完整说明**见 `references/通用/scm系统公共.md §3`。

## 5. 字段对照


### 全量字段清单（list 响应，178 顶层 + 54 明细）

> `data.results[]` 每行为订单对象。下列为实际返回的完整键名（含空值字段，字段随账号/版本可能增减，以运行时为准）。

**顶层字段（178）**：

| 字段 | 字段 | 字段 | 字段 | 字段 | 字段 |
|---|---|---|---|---|---|
| `wsTypeStr` | `orderId` | `orderSn` | `logisticsId` | `logisticsNo` | `logisticsName` |
| `logisticsNoedit` | `logisticsStr` | `isCar` | `orderDetails` | `orderType` | `orderTypeNamePrefix` |
| `orderTypeName` | `orderTypeNameSuffix` | `thirdDelivery` | `orderTypeNameExport` | `thirdPayId` | `orderTime` |
| `orderTimeStr` | `providerMtime` | `providerId` | `deliverProviderName` | `providerMtimeStr` | `subType` |
| `subTypeDesc` | `providerCode` | `secProviderCode` | `certStatus` | `storeInfoIsChange` | `leyaoFrozen` |
| `leyaoFrozenRemark` | `leyaoFrozenSyncTime` | `hasTmpScope` | `realCouponPayP` | `realCouponPayProv` | `refundCoupPayP` |
| `realSubPay` | `subPay` | `subsidyPay` | `refundSubsidyPay` | `realSubsidyPay` | `realSubsidyPayO` |
| `realIntelPurchaseSubsidyPay` | `realIntelPurchaseProvSubsidyPay` | `refundSubPay` | `realCashBackPay` | `cashBackPay` | `refundCashBack` |
| `processStatus` | `processStatusName` | `preSaleStr` | `deliverTime` | `orderProcesses` | `realSubType` |
| `invoiceSign` | `reportSign` | `isClose` | `isCloseDesc` | `storeIsEInvoice` | `invoiceTypeName` |
| `storeInvoiceType` | `storeTel` | `storeAddress` | `monthPay` | `deliverFee` | `orginDeliverFee` |
| `hasAllAfterSale` | `phone` | `isVip1` | `exportTimes` | `receiverinfo` | `receiverName` |
| `receiverPhone` | `receiverProvince` | `receiverAddress` | `hasAfterSale` | `salesPhoneM` | `salesPhone` |
| `userName` | `provinceName` | `cityName` | `address` | `receiverinfo2` | `expressLog` |
| `latestRefundId` | `latestRefundType` | `latestRefundStatus` | `refundType` | `drugstoreBranchId` | `delayCntSignal` |
| `delayCnt` | `drugProviderId` | `priceTypeName` | `contactDesc` | `leyoPartnerPhone` | `leyoPartnerName` |
| `couponPayProv` | `couponPayProvName` | `originOrderSn` | `provCouponInfo` | `leyoBeans` | `leyoBeansPay` |
| `processNote` | `ysbNote` | `userIdentityM` | `userIdentity` | `requirement` | `channel` |
| `drugMsg` | `storeTitle` | `storeFullName` | `salesName` | `latestCollectTime` | `checkMsg` |
| `message` | `className` | `display` | `payTime` | `firstOrder` | `gift` |
| `allDeliveryAmount` | `inputTotalPriceT` | `refundCost` | `totalPurchaseCost` | `status0TotalCost` | `status2TotalCost` |
| `status3TotalCost` | `status4TotalCost` | `noSendTotalCost` | `compensationAmt` | `phoneM` | `areaCode` |
| `orderPayDetail` | `status` | `localPay` | `couponPay` | `refundCouponPay` | `couponPaySpe` |
| `thirdPartyPay` | `actualCost` | `totalCost` | `orderPay` | `isAbnormal` | `isLogistReject` |
| `couponPayPay` | `refundCouponPayPay` | `autographUrl` | `autograph2Url` | `orderShippingList` | `platformDiscount` |
| `platformSubsidy` | `subsidyFlag` | `groupOrderSpecialFlag` | `userId` | `proxyFlag` | `identityFlag` |
| `trafficSupportTag` | `warehouseCode` | `warehouseName` | `orderPhone` | `compensationNote` | `callbackStr` |
| `urged` | `userExtraPaidAmt` | `refundUserExtraPaidAmt` | `isShowRefundTip` | `drugBookAgreement` | `specialFlag6` |
| `coldChainFlag` | `specialFlag` | `smApplyStatus` | `smApplyStatusStr` | `orderTaxData` | `actualCostFlag` |
| `bulkPurchaseFlag` | `orderName` | `pmtimeStr` | `orderPhoneMask` |

**`orderDetails[]` 明细字段（54）**：

| 字段 | 字段 | 字段 | 字段 | 字段 | 字段 |
|---|---|---|---|---|---|
| `realAmount` | `amount` | `orderDetailId` | `refundAmount` | `unitPrice` | `inputTotalPrice` |
| `purchasePrice` | `calcPriceOri` | `subPay` | `couponPaySpe` | `deliveryAmount` | `refundCost` |
| `wsParentId` | `factory` | `busiScope` | `drugId` | `orderId` | `wholesaleId` |
| `disType` | `priceType` | `wsParentidTag` | `drugname` | `provDrugCode` | `provDrugCodeScript` |
| `drugName` | `drugNameScript` | `wholesaleType` | `hasGift` | `dis_type` | `tagTitle` |
| `tagDesc` | `gift` | `allDeliveryAmount` | `inputTotalPriceT` | `totalPurchaseCost` | `specification` |
| `containSubscribeFlag` | `recType` | `payPrice` | `providerSubsidy` | `taxRate` | `taxClsCode` |
| `warnType` | `bulkPurchaseFlag` | `operationFlag` | `bindType` | `isDrugTraceCode` | `isProviderSetTraceCode` |
| `isTraceCode` | `specialFlagEs` | `isHostedDrug` | `isTrafficSupportOrder` | `maintainPriceType` | `agreeRiskyFlag` |

**响应元数据**：`data.{pageNo,pageSize,totalRecord,totalPage,results[]}`；`totalPage` 随 `pagesize` 变化（`pagesize=1` 时 `totalPage=totalRecord`）。

**分页与全量取数**：`page` 从 1 起、`pagesize` 为每页条数；`pagesize` 设 ≥ `totalRecord` 可**一次取全量**，无需逐页请求。前端 UI 默认 `pagesize=10` 逐页翻。

**条件叠加**：多筛选条件同时提交为 **AND 语义**；数组类参数（orderTypeList/subTypeList）传多值为 OR（如 [1,2]）。

**响应内动态字典**：`data` 还可能含 `cert`（证件类型）、`deliverAloneList`（特殊药品）、`expCertTypes`/`expCertReasons`（开票类型/原因）、`providerInfo`（能力开关，如 useNewBatchExportOrder）、`curMoreThan72Rate` 等——这些是前端下拉与入口判定数据源，随账号配置变化，随 list 响应一并返回（非每次必有）。

---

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