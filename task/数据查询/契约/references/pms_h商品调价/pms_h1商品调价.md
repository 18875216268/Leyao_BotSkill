# 商品调价 API 契约（PMS 销售管理）

> 页面：`https://pms.ysbang.cn/#/sales-management/price-adjustment`（PMS → 销售管理 → 商品调价）。
> 执行器：`scripts/pms_h商品调价/pms_h1商品调价执行器.py`（一文档一执行器，ACTIONS 与本文端点守恒）。
> 账号值（providerId/warehouseId/wholesaleId/活动id）均为占位，由登录态注入或用户指定，禁止硬编码。

---

## 1. 文档信息

### 1.1 站点与调用约定

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| **适用权限** | **仅自营账号可用（强边界）**：本板调价仅对自营账号开放；摇钱树、SCM 等非自营账号无本板入口，其编辑由使用者自行处理，本技能不代操作。前端入口由 Vuex `buttonModule` 的 `price_adjust_btn`/`fr_adjust_btn` 控制（见 §4.1） |
| 板块 | 商品调价（销售管理线） |
| 页面 URL | `https://pms.ysbang.cn/#/sales-management/price-adjustment` |
| API 主域名 | `https://pms.ysbang.cn`（执行器 `--base` 可覆盖）。`/operation-service/` 等前缀按核心 `BASE_BY_PREFIX` 走 `pms.leyopharm.com` |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证注入 `token/buildTime/providerId/timestamp` |
| 成功码 | `code=40001`（message 操作成功/成功）；常见错误码：`40003`缺参数、`40004`参数值非法（备注空/公司id空）、`40008`时间戳失效、`40061`必传wholesaleId、`40063`命中规则/调价失败、`52002`功能禁用；完整处置见 §8 |
| CLI | `python scripts/pms_h商品调价/pms_h1商品调价执行器.py --list-actions`<br>`... --action <name> --set k=v [--dry-run] [--confirm-write "理由"] [--out f]`<br>`... --action <name> --payload-file body.json`（顶层为数组时用，见 §5.3）|

### 1.2 公共参数（执行器自动注入，agent 不手动传）

对象 body 的请求由执行器统一注入：`token`、`buildTime`、`providerId`、`userId`、`platform=web`、`appVersion=14.30.1`、`module`、实时 `timestamp`；`token`/`timestamp` 同时写入 header。

- **`/api/*` 前缀端点强依赖 `platform/appVersion/timestamp`**：缺失报 `40003 缺少参数：platform`；走执行器自动满足，直接裸调须自带。
- `/pms-main/*` 前缀端点只需 `token`（其余可选）。
- **顶层数组 body 例外**（仅 `fastAdjustPriceUploadConfirm`，见 §5.3）：数组作为整段请求体，无法注入上述公共参数；`token`/`timestamp` 仍由 header 给出，若接口要求 `module` 等须在数组元素内自带。
- 成功码 `code=40001`；响应 `data` 形态随端点不同。

**请求契约Defaults（重构执行器用）**：除非某节另有标注，本节所有端点一律 `POST` + `application/json` 对象 body（即 ACTIONS 的 `method=POST`、`content_type=json`）。需按特例改的仅以下几种，正文均已就地标注：
- `content_type=form`：`wholesaleDrugList`（§2.1）、`auditCheckNotice`（§3，`wholesaleIds` 数组）、`noteTemplateExport`（§6）。
- `content_type=multipart`：`uploadFastAdjustPrice`（§5.3）、`editWholesaleNoteMulti`（§5.4），须 `--file`。
- 顶层数组 body：`fastAdjustPriceUploadConfirm`（§5.3，json + `--payload-file`）。
- 下载类导出（§6 标注 download 的 6 个 action）：请求用 json，响应是二进制文件流，由核心自动落盘。

### 1.3 文档全景

| 层级 | 位置 | 内容 |
|---|---|---|
| §2 | 信息查询 | 列表/统计/筛选条件/详情抽屉/平台数据 |
| §3 | 调价记录与审核 | 价格走势/记录/审批/审核中列表 |
| §4 | 档位机制 | 三套编码体系、动态档位、模板列映射（防误导必读）|
| §5 | 业务操作（写） | 直接调价/快速调价/批量上传确认/备注/日志 |
| §6 | 导出 | 列表导出/日志导出/模板下载 |
| §7 | 枚举与校验 | tabCode/ruleType/priceType/定价边界 |
| §8 | 边界与易错 | 审核锁/confirm≠落库/分页两套 |

---

## 2. 信息查询

### 2.1 tab 列表（必须处理/快速调价/已上架）

| action | 端点 | 用途 | 分页 |
|---|---|---|---|
| `productList` | `POST /pms-main/channel/getDrugProductList/v1540` | 必须处理/快速调价 tab 列表 | `pageNum/pageSize` |
| `productCount` | `POST /pms-main/channel/getDrugProductCount/v1540` | 列表计数 | — |
| `onSaleProductList` | `POST /pms-main/channel/getOnSaleProductList/v1540` | 已上架列表 | `pageNum/pageSize` |
| `wholesaleDrugList` | `POST /api/channel/wholesaleDrugList/v1630` | 已上架活动列表（form）| `page/pageSize` |
| `wholesaleDrugCount` | `POST /api/channel/wholesaleDrugCount/v1630` | 各 tab 计数（must_deal_new/on_sale/off_sale/already_over）| — |

`productList` 关键入参：`providerId`、`tabCode`（见 §7.1）、`checkFlag`/`remindType`/`ruleType`（原因筛选）、`provDrugCode`/`drugName`（关键词）；完整入参（约 44 字段，含 `isSelf`/`extendSearch`/`deliveryProviderId`/`areaGroupId`/`warehouseId`/`saleType`/`disType`/`promotionType`/`isRestrict`/`isTop`/`beginTime`/`endTime`/`marketShare`/`profitShare`/`frType`/`operator`/`bpManager`/`drugId`/`ruleType`/`leyoTagIdList[]`/`provTagIdList[]`/`busiFlag[]`/`sortField`/`sortOrder` 等）由页面筛选动态拼装，agent 只传需要的筛选项即可，其余省略。
`wholesaleDrugList`（form）分页与排序：`page`/`pageSize`/`orderBy`/`tabCode`。行字段含：`id`（wholesaleId）、`wholesaleType/wholesaleTypeName`、`drugCode/drugId/drugName`、`salePrices[]`、`hasPriceAudit`、`hasPriceAuditing`、`profitRate30/avgUnitprice30` 等。

### 2.2 统计与筛选

| action | 端点 | 返回 |
|---|---|---|
| `dayAdjustPriceCount` | `POST /pms-main/channel/getDayAdjustPriceCount/v1540` | `submitProductCount` / `submitWholesaleCount` / `waitApproveWholesaleCount` |
| `wholesaleDrugCondList` | `POST /api/channel/wholesaleDrugCondList/v350` | 筛选候选 `deliveryProviders/storeTypes/areaGroups/wholesaleTypes/saleTypes/discountTypes/promotionTypes`（body 带 `module=price_adjustment`）|
| `userAreaGroup` | `POST /api/Index/getUserAreaGroup/v436` | 用户区域组 |

### 2.3 详情抽屉（一键调价/快速调价）

| action | 端点 | 用途 |
|---|---|---|
| `queryNewDrug` | `POST /pms-main/channel/queryNewDrug/v1540` | 商品基础信息（入参 `provDrugCode/providerId/warehouseId`）|
| `fastAdjustPriceList` | `POST /pms-main/channel/getFastAdjustPriceList/v1540` | 快速调价表数据：必须处理+本仓其他活动、定价建议、参考数据；返回 `priceTypeInfoList[]`（档位源，见 §4）|

> 一键调价入口在 tab `quick_adjust` 下可见；`must_deal_new` 下为隐藏 DOM 副本，召回时提示切 tab。

### 2.4 平台数据（每日限流 20 次，重复查看也扣减）

| action | 端点 | 入参 |
|---|---|---|
| `lineChartData` | `POST /api/statistics/getLineChartDataByDrugId/V436` | `areaCode/areaId/drugId/sourceType` |
| `topData` | `POST /api/statistics/getTopDataByDrugId/V436` | 同 `lineChartData` |
| `marketOverallData` | `POST /api/statistics/getMarketOverallDataByDrugId/V436` | 同 `lineChartData` |
| `saleStoreNumberChart` | `POST /api/statistics/getDrugSaleStoreNumberForChart/v394` | `id/areaId/countType/dateType/date/chatType`（可选 `noBusiOrder`/`noSecKillOrder` 排除业务单/秒杀单）|
| `platformDataTimes` | `POST /api/drugs/getPlatformDataTimes/v394` | `isAdd=1/drugCode` |
| `drugRecommendIndex` | `POST /api/drugs/getDrugRecommendIndex/v394` | `drugId/drugCode` |

---

## 3. 调价记录与审核

| action | 端点 | 用途 | 关键入参 |
|---|---|---|---|
| `drugInfoByWholesaleId` | `POST /pms-main/channel/getDrugInfoByWholesaleId/v7150` | 调价记录弹窗商品信息 | `wholesaleId` |
| `priceAdjustLogChart` | `POST /pms-main/channel/priceAdjustLogChart/v471` | 价格走势 | `wholesaleId/priceType="0"/beginTime/endTime` |
| `priceAdjustLogList` | `POST /pms-main/channel/priceAdjustLogList/v100` | 调价记录列表（全公司日志，`wholesaleId` 不过滤；筛活动用 `wholesaleDrugId`）| `providerId`/`drug`/`drugCode`/`wholesaleDrugId`/`opUser`/`beginTime`/`endTime`/`page`/`pageSize`（`pageNum` 亦兼容）|
| `checkWholesaleAudit` | `POST /pms-main/channel/checkWholesaleAudit/v351` | 点「查看审批」前置校验，返回审批记录列表 | `page/pageSize/wholesaleId` |
| `viewAuditItem` | `POST /pms-main/channel/viewAuditItem/v100` | 单活动待审项（无则 data=null）| `wholesaleId` |
| `auditCheckNotice` | `POST /api/sale/getAuditCheckNotice/v393` | 审核计数提示 | `wholesaleIds[]`（form 数组）|
| `auditingWholesaleList` | `POST /pms-main/channel/listAuditingAdjustPriceWholesale/v18100` | 审核中活动列表 | `providerId/pageNum/pageSize` |

**「销售管理 → 调价记录」页（全公司日志查询）**：

- 筛选项 6 个：`providerId`（店铺，非必填）、`drug`（商品信息，包含匹配）、`drugCode`（商品编码）、`wholesaleDrugId`（活动ID，**不是 `wholesaleId`**）、`opUser`（操作人）、`beginTime`/`endTime`（YYYYMMDD，默认近 7 天，空=不限）。
- 分页：`page`/`pageSize`，`pageSize` 无硬上限；返回 `data.{total,results[]}`。
- 单行字段：`wholesaleId`、`drugInfo[]`、`drugCode`、`opContent.{modifiedBefore,modifiedAfter}`（更改前后含档位名）、`opNote`、`opUser`、`opTime`、`maximumPrice`/`minimumPrice`/`hotSalePrice`/`reasonablePrice`/`suggestedPrice`、`beBreakLimit`（1=超过上限 / 2=低于下限 / 0|null=无）。
- 档位名随子公司与账号权限动态下发，以 `opContent` 实际内容为准，禁止硬编码。
- 页面明示：**列表中的定价建议是提交审批时刻的快照，非最新数据**。

> `auditCheckNotice` 返回 `auditNum`/`passNoticeNum`/`refuseNoticeNum`；`auditingWholesaleList` 响应大（total 可达数千），GET/解析易超时，建议缩小 pageSize 并设长超时。

---

## 4. 档位机制（防误导必读）

**档位是后端动态下发的，不是前端硬编码；不同账号/活动/弹窗的档位编码与数量都可能不同。** 禁止把某一套编码当成通用常量套用。

### 4.1 三套编码体系并存

| action | 端点 | 档位 key / type | 用途 |
|---|---|---|---|
| `wholesaleDrugPrice` | `POST /api/channel/getWholesaleDrugPrice/v508` | `unit_price`(单体,0)/`unit_price1`(偏远,1)/`unit_price2`(省内,2)/`unit_price7`(周边,7)/`unit_price8`(KA,8)/`chain_price`(连锁,99) | 「修改价格」弹窗档位源；入参 `wholesaleId` + 公共参数 |
| `priceTypeList` | `POST /api/channel/getPriceTypeList/v350` | `{priceType,priceTypeName}` 7 档，含 type=9 含税成本价 | 调价记录价格筛选下拉；必传 `wholesaleId`，否则 `40061` |
| `fastAdjustPriceList` | `POST /pms-main/channel/getFastAdjustPriceList/v1540` | `priceTypeInfoList[]`：`-2`连锁/`-1`单体/`1`偏远/`2`省内/`7`周边/`8`KA | 快速调价抽屉档位源 |

- 前端遍历返回对象所有含 `price` 的 key 生成档位；后端多返回则多显示，不返回则不显示。
- 同一商品不同活动类型档位值不同（如批购包邮仅单体/连锁有值，其余为 0.00）。
- 账号可见入口/弹窗由 Vuex `buttonModule` 控制（`price_adjust_btn`/`fr_adjust_btn`）；无权限账号连入口都不渲染。**本板仅自营账号可用**：摇钱树、SCM 等非自营账号无此入口，其编辑由使用者自行处理，技能不代操作。

### 4.2 批量调价模板列 → 档位映射

模板 8 列：`活动ID / 连锁价格 / 单体采购价 / 偏远省份价 / 省内价 / 周边省份价 / KA价 / 备注`
→ 依次映射 `priceType -2 / -1 / 1 / 2 / 7 / 8`，每档可独立设不同价，备注键 `${priceType}_note`。

---

## 5. 业务操作（写 · 须 `--confirm-write "理由"` + 先留原值 + 写后复验）

> 全部为写操作：agent 必须取得用户显式授权；在用户指定的测试活动上先记录原值、写后复验；禁止改动非授权活动；首推调价/首推批量调价不在本契约内。

### 5.1 直接调价（单活动多档位）

`updatePrice` = `POST /api/channel/updatePrice/v397`（写）
body：`{prices: <JSON字符串>, currentWholesaleId, frAdjustPrice}`
- `prices` = 数组 JSON 字符串，每项 `{id:<wholesaleId>, showType:1, <档位key>:<新价>, <档位key>_note:<备注>, ...}`，档位 key 见 §4.1 动态来源。
- `currentWholesaleId` = 目标活动 id；`frAdjustPrice` = 首推标识（0/1）。
- 返回 `52002` = 该活动所在公司「已上架调价」功能被禁用（账号级功能开关，非契约错误）。

### 5.2 快速调价（抽屉提交）

`fastAdjustPriceBatch` = `POST /pms-main/channel/fastAdjustPriceBatch/v1540`（写）
body：
```json
{
  "provDrugCode": "<商品编码>", "providerId": "<providerId>", "warehouseId": "<仓库id>",
  "fastAdjustPriceRequestList": [{
    "wholesaleId": 0, "wholesaleType": 0, "showType": 1,
    "updatePriceList": [
      {"type": -2, "name": "连锁价", "value": 0, "note": ""},
      {"type": -1, "name": "单体价", "value": 0, "note": ""},
      {"type": 1, "name": "偏远省份价", "value": 0, "note": ""},
      {"type": 2, "name": "省内价", "value": 0, "note": ""},
      {"type": 7, "name": "周边省份价", "value": 0, "note": ""},
      {"type": 8, "name": "KA价", "value": 0, "note": ""}
    ]
  }]
}
```
- `showType`：`1`=必须处理，`3`=本仓其他。
- 超价/命中规则的档位必须填 `note`，否则 `40063`「{档位} 价格修改命中规则，需要填写备注」。
- 审核中档位（isAuditing=1）会被拒绝：「价格已经在审核中，不能修改」。

### 5.3 批量调价上传+确认（官方模板，两阶段）

入口：顶部「批量调价」→「批量更新价格」弹窗 → 上传 xlsx → 确认 → 「导入价格预览」→ 再确认落库。

| 阶段 | action | 端点 | 说明 |
|---|---|---|---|
| 预览（上传文件解析，不改价格）| `uploadFastAdjustPrice` | `POST /pms-main/channel/uploadFastAdjustPrice/v1820`（multipart，`--file`）| 解析 xlsx 返回预览：`data[].wholesaleId/providerId/warehouseId/provDrugCode` + `priceChangeLogList[{priceType,name,oldPrice,newPrice,note,isAuditing}]` + `maximumPrice/minimumPrice/hotSalePrice/reasonableNewPrice`；不写库，但执行器按写操作要求 `--confirm-write`（上传文件到服务端）|
| 落库（写）| `fastAdjustPriceUploadConfirm` | `POST /pms-main/channel/fastAdjustPriceUploadConfirm/v1820` | body 为**顶层数组**：`[{providerId,warehouseId,provDrugCode,fastAdjustPriceRequestList:[{wholesaleId,wholesaleType,updatePriceList:[{name,note,type,value}]}]}]`；返回 `40001 本次处理N条`。CLI 用 `--payload-file body.json`（文件内容即该数组），见下方示例 |

> **`40001 本次处理N条` 仅表示请求被受理，不等于价格立即生效**：活动 `hasPriceAudit=1` 时任何调价都会生成审批单（number 可用 `auditCheckNotice` 查 `auditNum`），价格要等审批放行才变。preview 的 `data=[]`（0 个活动）通常是该活动档位处于审核锁（isAuditing=1）被跳过。
>
> **顶层数组 body 的 CLI 写法**：把数组写入 JSON 文件后用 `--payload-file` 传入（顶层是 `[...]` 而非 `{...}`）；此时不支持 `--set`，也不注入对象公共参数，`token`/`timestamp` 由 header 给出。
> `--set` 传法见各写操作示例；`--dry-run` 只打印构造好的请求体不发送，写操作真实提交须 `--confirm-write "理由"`（二者不要同时用于一次调用）。

### 5.4 备注（独立端点，不受审核锁影响）

| action | 端点 | 入参 | 说明 |
|---|---|---|---|
| `editWholesaleNote` | `POST /pms-main/channel/editWholesaleNote/v1070` | `{wholesaleId, wholesaleNote, module}`（JSON，非 form）| 单条备注；空串/空格/null 报 `40004 备注不能为空`（无法经 API 清空）|
| `editWholesaleNoteMulti` | `POST /pms-main/channel/editWholesaleNoteMulti/v1070`（multipart，`--file`）| 上传模板（列：活动ID/活动备注）| 批量备注；空备注行报 `40004` |

> 以上两个端点是**活动级备注**；快速调价抽屉里逐价格行的备注是前端组件，随抽屉提交（`fastAdjustPriceBatch`）一并通过 `updatePriceList[].note` 落库，无独立端点。

### 5.5 操作日志

`saveFastDwrLog` = `POST /pms-main/channel/saveFastDwrLog/v17100`，body `{provDrugCode,providerId,warehouseId,realRuleType,type}`，随提交触发。

---

## 6. 导出与模板下载

| action | 端点 | 类型 | 说明 |
|---|---|---|---|
| `exportDrugProductList` | `POST /pms-main/channel/exportDrugProductList/v1650` | download | 导出列表（忽略分页，导全量）|
| `priceAdjustLogExport` | `POST /pms-main/channel/priceAdjustLogExport/v100` | download | 调价记录导出，参数=6筛选项（无分页/无字段选择弹窗）|
| `priceTemplateExport` | `POST /pms-main/channel/fastAdjustPriceTemplate/v1820` | download | 批量调价模板（8 列，见 §4.2），body `{providerId}` |
| `noteTemplateExport` | `POST /api/Index/downloadTemplate/v320` | download | 批量备注模板，form `{filename:"批量修改活动备注导入模板.xlsx"}` |
| `wholesaleDrugExport` | `POST /channel/wholesaleDrugExport/v1630` | download | 已上架导出 |
| `exportOnSaleProductList` | `POST /pms-main/channel/exportOnSaleProductList/v18100` | download | 已上架导出（新）|

> **`priceAdjustLogExport` 返回结构**：`data.{fileName, excel}`，`excel` 为二维数组（首行表头），前端据此生成文件；非异步任务。导出字段 17 列（顺序固定）：
> `活动ID / 批准文号 / 商品ID / 商品名称 / 厂家 / 规格 / 商品编码 / 更改前价格 / 更改后价格 / 修改备注 / 定价建议 / 超限标签 / 操作人 / 操作时间 / 审核状态 / 审核人 / 审核人备注`。
> 其中「审核状态/审核人/审核人备注」3 列仅在导出中出现，列表接口不返回；超限标签枚举同 `beBreakLimit`。档位名动态，随子公司与账号权限下发，禁止硬编码。

> 导出走浏览器下载流时，需用 `page.on('download')` 捕获；form submit 会导航、不触发 download 事件，用 fetch 验证端点可用性。

---

## 7. 枚举与校验

### 7.1 关键枚举

| 类目 | 取值 |
|---|---|
| tabCode | 必须处理(新)=`must_deal_new`、已上架快速调价=`quick_adjust`、已上架=`on_sale`、已下架=`off_sale`、已结束=`already_over` |
| showType | 必须处理=`1`、本仓其他=`3` |
| 调价 priceType | 连锁=`-2`、单体=`-1`、偏远=`1`、省内=`2`、周边=`7`、KA=`8`（模板/快速调价体系，见 §4.2）|
| 档位价 type（v508）| 单体=`0`、偏远=`1`、省内=`2`、周边=`7`、KA=`8`、连锁=`99` |
| realRuleType | 价格超限=`5`、成本变动=`3`、负毛利=`132`、不动销/市场涨跌价（以 checkFlag/remindType/ruleType 组合传参）|

### 7.2 校验规则

- 分页两套：`pageNum/pageSize`（多数 pms-main 端点）与 `page/pageSize`（api/channel）。例外：`checkWholesaleAudit/v351` 虽是 pms-main 但用 `page/pageSize`；传错分页参数可能返回空结果。
- 定价建议：上限/下限/热销价/合理定价；超上下限实时红框提示，必须填备注。
- 备注 ≤100 字；超价/命中规则调价必须填备注（`40063`）。
- 平台数据每日查看 20 次（重复也扣）。

---

## 8. 边界与易错

| 场景 | 处理 |
|---|---|
| `code=40003 缺少参数：platform` | `/api/*` 端点裸调缺公共参数；走执行器自动注入，或手动补 `platform/appVersion/timestamp` |
| `code=52002 功能已被禁用` | 账号级开关：该活动所在公司未开通「已上架调价」，非参数错误 |
| `code=40063 价格更新失败` | message 含逐活动原因（命中规则需备注/审核中不能改）|
| `code=40004 备注不能为空/公司id不能为空` | 备注不可空；`priceAdjustLogList` 必传 `providerId` |
| preview「0 个活动」| 多为活动档位审核锁（isAuditing=1）被跳过；非模板/id 错误 |
| `confirm 受理但价格未变` | `hasPriceAudit=1` 时进审批队列，等放行；用 `auditCheckNotice` 查 auditNum 确认 |
| 审核单撤销 | 源码审核操作族仅 list/export/view 三类（本契约收录 list=`auditingWholesaleList`、view=`checkWholesaleAudit`/`viewAuditItem`，计数=`auditCheckNotice`），**全库无撤销/作废/驳回 API**；本账号无审核权限，须审核账号处理 |
| `code=40061 必传 wholesaleId` | `priceTypeList/v350` 不传 `wholesaleId` 时报此码 |
| `listAuditingAdjustPriceWholesale/v18100` 超时 | 响应体大，缩小 pageSize + 长超时；或用 `auditCheckNotice` 取计数替代 |
| 一键调价按钮找不到 | 切到 `quick_adjust` tab（must_deal_new 下是隐藏 DOM）|
| 活动id参数名 | 单活动查询用 `wholesaleId=<id>`（wholesaleDrugPrice/priceAdjustLogList 等）；`auditCheckNotice` 是 form 端点，字段 `wholesaleIds` 的值为 JSON 数组字符串，CLI 传法 `--set "wholesaleIds=json:[<id>]"`（`json:` 前缀解析为数组，发送时按 form 序列化）；传错报 `40003` |
| 待审批数量 vs 审核单 | 顶部统计数用 `dayAdjustPriceCount`（waitApproveWholesaleCount）；查某活动的审核计数用 `auditCheckNotice`（auditNum）；列审核单用 `auditingWholesaleList` |
