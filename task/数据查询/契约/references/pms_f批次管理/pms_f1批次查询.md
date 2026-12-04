# 批次查询 API（仅自营）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 批次查询 |
| 页面 URL | `https://pms.ysbang.cn/#/batch-management/inventory-details` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/__module__/module/appversion/platform/timestamp` |
| CLI 执行命令 | `python scripts/pms_f批次管理/pms_f1批次查询执行器.py --list-actions`（查 action）<br>`python scripts/pms_f批次管理/pms_f1批次查询执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 批次查询（pms_f批次管理）；完整参数与限制见下文各章节 |

**补充**

> **仅自营可用**。页面：`https://pms.ysbang.cn/#/batch-management/inventory-details`。模块：`inventory-details`，含「品种 / 批次 / 停售查询」三个页签。本板一次读全。
> **动态数据原则**：`providerId/userId/warehouseId/token/buildTime` 来自登录态；负责人、仓库、库房、客户、标签候选以字典接口返回为准；导出任务 ID、密码、文件 URL 均为运行时数据。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 二级 | §2.1 | 品种页 |
| 二级 | §2.2 | 批次页 |
| 二级 | §2.3 | 停售查询页 |
| 二级 | §2.4 | 联动与字典 |
| 一级 | §3 | 业务操作 |
| 一级 | §4 | 数据导出 |
| 二级 | §4.1 | 分支 |
| 二级 | §4.2 | 接口 |
| 一级 | §5 | 字段对照 |
| 二级 | §5.1 | 汇总卡 |
| 二级 | §5.2 | 结果列与子字段 |
| 二级 | §5.3 | 原始响应 key |
| 二级 | §5.4 | 状态与限制 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |

## 2. 信息查询


### 2.1 品种页

主查询：`POST /datacenter_pms/web/stock/stockDetailList/pv27270`。  
汇总：`POST /datacenter_pms/web/stock/sumStockDetailList/pv27270`。

请求体模板：

```json
{
  "current":1,"size":10,"orderBy":"",
  "storehouse":[],"giftHadStock":"","staffName":"","bpManagerName":"",
  "chargeUserName":"","spuCode":"","drug":"","otherGoodsCode":"",
  "leyoDrugCode":"","manufacturer":"","enterprise":"","warehouseId":"",
  "isShowGoodsType":0,"hadStock":1,"drugId":"","batchCode":"",
  "providerId":"<当前公司ID>","token":"<token>","buildTime":"<buildTime>"
}
```

筛选控件：

| 控件 | 字段 | 默认 | 选项/来源 |
|---|---|---|---|
| 公司 | `providerId` | 登录态当前公司 | `getSubProviderList` |
| 仓库 | `warehouseId` | 空 | >1 仓库才显示；`warehouseOption/pv870` |
| 按品种汇总 | `isShowGoodsType` | 0 | 与仓库互斥 |
| SPU编码 | `spuCode` | 空 | `SearchSpuCode` |
| 商品 | `drug` | 空 | 助记码/名称/编码 |
| 一块ID | `otherGoodsCode` | 空 | 一块模式显示 |
| 库房名称 | `storehouse[]` | `[]` | `queryStorehouse/pv4970` + “全部”`""` |
| 赠品 | `giftHadStock` | 空 | `1有/0无` |
| 负责人 | `staffName/bpManagerName/chargeUserName` | 空 | 远程候选，公司联动 |
| 药师帮ID/乐药编码/厂家/批准文号/批号 | `drugId/leyoDrugCode/manufacturer/approvalNo/batchCode` | 空 | 文本；`approvalNo` 输入后才进入请求 |
| 库存 | `hadStock` | 1 | `1有/0无` |

### 2.2 批次页

主查询：`POST /datacenter_pms/web/stock/batchNoList/pv27270`。  
汇总：`POST /datacenter_pms/web/stock/sumBatchNoList/pv27270`。

公共项同品种页，`isShowGoodsType` 对应 `isShowBatchType`。额外筛选：

| 控件 | 字段 | 默认 | 选项/来源 |
|---|---|---|---|
| 停售/冻结状态 | `isSaleStatusList[]` | `[]` | `1无药检冻结/2批次停售/3批号停售` |
| 业务标签 | `busiFlag[]` | `[]` | `0普品/1首推/3YQS/4控销/5集采` |
| 结算标签 | `assFlag` | 空 | `1实销实结` |
| 渠道 | `companyName` | 空 | 文本/路由 query |
| 结算方式 | `settleMethodPreIdList[]/settleMethodSonIdList[]` | `[]/[]` | 两级联动，父变清空子 |
| 有效期 | `validDate` | 空 | `180天内/270天内` |
| 入库/清仓时间 | `inTime[]/clearTime[]` | `[]` | `yyyyMMdd`，禁未来 |
| 批次/批号 | `angleId/batchCode` | 空 | 文本 |
| 订单类型 | `orderDetailType[]` | `[]` | 静态枚举源码常量，具体数组需运行时组件确认 |
| 库龄 | `stockDayType+stockDay` | `1+空` | `1大于/2等于/3小于` |
| 库存天数 | `stockDayCompareType+stockDays28` | `"1"+空` | `"1大于"/"0等于"/"-1小于"` |
| 标签筛选 | `leyoTags[]/provTags[]` | `[]/[]` | 集团/公司自定义标签 |

### 2.3 停售查询页

主查询：`POST /datacenter_pms/web/batchSale/batchSaleList/pv27270`。  
汇总：`POST /datacenter_pms/web/batchSale/batchSaleListData/pv27270`。

| 控件 | 字段 | 默认 | 规则 |
|---|---|---|---|
| 公司 | `providerId` | 当前公司 | 变更即搜索，清空商品/操作人 |
| 商品 | `drug` | 空 | `goodsOptionPurchaseWarehousing` |
| 状态 | `status` | `2停售中` | 提交时 `2→[2,3,6]`，`4→[4]` |
| 停售类型 | `saleType[]` | `[1,2]` | `1批次停售/2批号停售` |
| 批次/批号 | `angleId/batchCode` | 空 | 文本 |
| 停售操作人 | `creator` | 空 | 远程，value=`userId` |
| 停售单号 | `saleNo` | 空 | 文本 |
| 停售操作时间 | `saleStartTime/saleEndTime` | 近 30 天 | 跨度≤365 天 |

### 2.4 联动与字典

- 公司变化：清空负责人、库房、仓库；重新加载候选。
- 仓库变化：重置 `isShowGoodsType/isShowBatchType=0` 并搜索；按汇总勾选时清空仓库。
- `storehouse` 含 `""` 时查询前转回 `[]`。
- 结算父项变化清空子项。
- 字典接口：`warehouseOption/pv870`、`providerWarehouseOption/pv9210`、`queryStorehouse/pv4970`、`userOption/pv4801`、`getSubProviderList/v370`、`getMerpPorvider/v393`。

## 3. 业务操作


| 操作 | 接口 | 说明 |
|---|---|---|
| 查询药检 | `POST /datacenter_pms/web/stock/batchUpdateMtime/pv27120` | 已按授权实测；`{batchList:[{providerId,batchId}]}` |
| 发起停售 | `POST /datacenter_pms/web/batchSale/saveSale/pv10120` | **写操作，未执行**；`providerId/angleId/batchCode/goodsCode/goodsName/goodsSpec/manufacturer/productCode/saleType/remark/saleReason/warehouseIdList[]` |
| 恢复停售 | `POST /datacenter_pms/web/batchSale/backSale/pv10120` | **写操作，未执行**；`{saleId}` |
| 停售仓库查询 | `POST /datacenter_pms/web/batchSale/saleWarehouseList/pv10120` | `{batchAngleId,goodsCode,providerId,saleType}` |
| 重复停售 | 错误码 `CUSTOM_HANDLE_ERROR` | 先刷新仓库列表，再提示重试 |

权限 key（源码常量）：`batch_stop/batch_stop_restore/batch_num_stop/batch_n_stop_restore`。  
查询药检显示条件：`staffName===userName && isSale==="无药检冻结" && +stockDay>60`。

## 4. 数据导出


### 4.1 分支

```text
count = getVarietyCount 或 getBatchCount
threshold = window.MAX_ASYNC_EXPORT_COUNT || 10000
if count > threshold:
    调 AsyncExport 创建任务；type=49 品种，type=48 批次
else:
    Ay.download 调同步导出
```

停售页只有同步导出 `exportBatchSaleList/pv27270`。

### 4.2 接口

| 场景 | 接口 |
|---|---|
| 品种同步 | `POST /datacenter_pms/web/stock/varietySyncExport/pv27270` |
| 品种异步 | `POST /datacenter_pms/web/stock/varietyAsyncExport/pv27270` |
| 批次同步 | `POST /datacenter_pms/web/stock/batchSyncExport/pv27270` |
| 批次异步 | `POST /datacenter_pms/web/stock/batchAsyncExport/pv27270` |
| 停售导出 | `POST /datacenter_pms/web/batchSale/exportBatchSaleList/pv27270` |

请求体沿用当前筛选表单；无独立模板字段。同步响应为 blob/下载 URL，异步返回 `lineUpNumber/exportInfoId/estimateTime`。

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照


### 5.1 汇总卡

| 页签 | 卡片 | 字段 |
|---|---|---|
| 品种 | 总库存/原品库存/赠品库存/P1/P4/实收成本金额 | `sumTotalPlaceNum/sumPlaceNum/sumGiftPlaceNum/p1TaxAmount/p4TaxAmount/prTaxAmount` |
| 批次 | 入库数量 + 上述 6 项 | `sumPurInNum` + 上述 6 项 |
| 停售 | 品种数/批次数/库存数/P4金额 | `saleDrugNums/saleAngleNums/totalPlaceNum/p4TotalAmount` |

### 5.2 结果列与子字段

品种表 `stockDetailList/records[]`：

- 商品信息 15 子字段：`goodsCode/goodsName/generalName/drugId/spuCode/productCode/goodsSpec/manufacturer/enterprise/convRatio/barCode/approvalNo/formula/gcategory/recipeType`；
- 库存：`totalPlaceNum/totalBeSaleNum/placeNum/beSaleNum/giftPlaceNum/giftQualifiedBeSaleNum`；
- 成本：`p1/p1TaxAmount`、`p4/p4TaxAmount`、`pr/prTaxAmount`；
- 负责人：`staffName/bpManagerName/chargeUserName`。

批次表增加：`businessName/batchCode/angleId/busiFlag/assFlag/beCombine/beProtected/protectedProfit/leyoTags/provTags/poBillCode/combineNo/purOrderTime/closeTypeDic/purPayType/settlePayTypeName/purInNum/purInTime/stockDay/stockDays28/valDate/produceDate/inEffectDay/isSale/isPcSale/isPhSale/clearTime/canStopSale`。

停售表：`saleNo`、商品信息、`saleType`、`angleId/batchCode`、`providerName`、`wareHouseNameList[]`、`totalPlaceNum`、`p4TaxAmount`、`status`、`reason`、`remark`、`creator/saleTime`、`recover/recoverTime`。

### 5.3 原始响应 key

- 品种页 `records[0]` 实测 39 个 key，核心：`providerId/providerName/goodsCode/goodsName/generalName/manufacturer/goodsSpec/warehouseId/warehouseName/whName/totalPlaceNum/totalBeSaleNum/placeNum/beSaleNum/giftPlaceNum/giftQualifiedBeSaleNum/p1/p1TaxAmount/p4/p4TaxAmount/pr/prTaxAmount/staffName/bpManagerName/chargeUserName/spuCode/enterprise/otherGoodsCode/beactive`。
- 批次页 `records[0]` 实测 78 个 key，在品种页基础上增加：`businessName/businessCode/batchCode/angleId/assFlag/purPayType/closeTypeDic/poBillCode/purOrderTime/purInTime/purInNum/stockDay/busiFlag/valDate/produceDate/inEffectDay/isSale/isPcSale/isPhSale/stockDays28/clearTime/angleType/leyoFlag/isPurin/angleSaleType/batchSaleType/canStopSale/leyoTags/provTags/leyoTagsStr/provTagsStr/combineNo/beCombine/protectedProfit/beProtected/settlePayType/settlePayTypeName/purchaseTaxAmount/settleTaxAmount`。
- 停售页本次无行记录；响应汇总 key 见 4.1。

### 5.4 状态与限制

- 库存：`1有/0无`；停售状态 `1无药检冻结/2批次停售/3批号停售`。
- 停售单：`2停售中/4已恢复`；停售类型 `1批次停售/2批号停售`。
- 停售原因：批次 `1赠品批次先出/2近效批次先出/3滞销批次先出/4超均价批次先出/5其他`；批号 `6质量问题/7厂家召回/5其他`。
- 排序：`orderBy=<prop>-desc/asc`；分页 `current/size`。
- 接口超时 30 分钟；恢复接口 60 秒。
- `10000` 是源码默认阈值，生产值可运行时覆盖，以实际导出分支为准。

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

