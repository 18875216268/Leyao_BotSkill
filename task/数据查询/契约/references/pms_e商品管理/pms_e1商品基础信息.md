# 商品基础信息 API（仅自营）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 商品基础信息 |
| 页面 URL | `https://pms.ysbang.cn/#/goods-management/variety` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/__module__/module/appversion/platform/timestamp` |
| CLI 执行命令 | `python scripts/pms_e商品管理/pms_e1商品基础信息执行器.py --list-actions`（查 action）<br>`python scripts/pms_e商品管理/pms_e1商品基础信息执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 商品基础信息（pms_e商品管理）；完整参数与限制见下文各章节 |

**补充**

> **仅自营可用**。页面：`https://pms.ysbang.cn/#/goods-management/variety`。模块：`variety_data`。本页一次读全。
> **动态数据原则**
> - `providerId/warehouseId/userId/token/buildTime` 均来自当前登录态或登录器，不写死。
> - **模板是动态账号数据**：必须调用 `getMerpDruginfoTem/v8100` 获取当前账号模板。`temId=-1/-2/-3` 是前端内置语义；正整数 `temId` 及 `selectField` 是账号快照，换账号/权限后可能不同。
> - 动态候选（负责人、客户、商品、标签、地区、仓库）以接口返回为准；本文枚举中的实测数量只是当前账号快照。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 二级 | §2.1 | 主查询 |
| 二级 | §2.2 | 筛选控件 |
| 二级 | §2.3 | 字典接口 |
| 二级 | §2.4 | 顶部卡片与快捷区间 |
| 二级 | §2.5 | 字段配置 |
| 一级 | §3 | 业务操作 |
| 二级 | §3.1 | 表格常规操作 |
| 二级 | §3.2 | 平台数据 / 市场数据 |
| 二级 | §3.3 | 销售趋势 |
| 二级 | §3.4 | 更多报价 |
| 一级 | §4 | 数据导出 |
| 二级 | §4.1 | 分支 |
| 二级 | §4.2 | 模板（动态账号数据） |
| 二级 | §4.3 | 任务中心 |
| 一级 | §5 | 字段对照 |
| 二级 | §5.1 | 成功码与限制 |
| 二级 | §5.2 | 主查询响应原始字段 |
| 二级 | §5.3 | 字段配置分组 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |

## 2. 信息查询


### 2.1 主查询

`POST /api/Drugs/myDrugsInfoV2/v25110`，`application/x-www-form-urlencoded`。

基准参数结构：

```text
page=<页码>&pageSize=<每页条数>&sortField=<排序字段>&sortType=desc/asc&
providerId=<当前公司>&warehouseId=<仓库>&uid=<品种负责人>&operatorId=<运营负责人>&
bpManager=<厂牌项目经理>&introducerId=<引入人>&drugId=<药师帮ID>&spuCode=<SPU>&
drugKeyword=<商品关键词>&factory=<厂家>&enterprise=<厂牌营销方>&approval=<批准文号>&
busiFlag[0..6]=<业务标签>&settleFlag=<结算标签>&checkFlag[0]=<考核标签>&
isOutOfStock=<是否缺货>&validDateNum=<效期天数>&noSale=<无动销天数>&
stockDay=<库存天数>&topFlag=<Top标签>&lastPchDate=<采购日期区间>&cmSpuCode=<SPU>
```

公共参数由请求层注入：`token/__module__=variety_data/module/appVersion=14.30.1/platform/timestamp/buildTime`。分页默认 `page=1&pageSize=10`。排序默认 `sortField=sales30&sortType=desc`。计数接口：`POST /api/Drugs/myDrugsInfoCountV2/v2510`。

主查询返回本页商品后，前端**自动联动**批零价：`POST /api/drugs/myDrugsInfoWholesalePrice/v820`，form，body 为当前页 `drugCode[0..9]=<商品编码>`（编码来源为 `myDrugsInfoV2` 响应的 `drugCode`，非 `leyoDrugCode`），返回 `{drugCode, priceList:[{wholesaleType, price, num, wholesaleId}]}`。该联动不随筛选变化，只随当前页商品集合变化。

### 2.2 筛选控件

| 控件 | 字段 | 默认/选项 | 来源 |
|---|---|---|---|
| 品种负责人 | `uid` | 空 | `getChildrenValidUser/v7160`，`userType=contactor` |
| 运营负责人 | `operatorId` | 空 | 同上，`userType=operator` |
| 厂牌项目经理 | `bpManager` | 空 | `bpManagerChooseList/v15120` |
| 引入人 | `introducerId` | 空 | `SearchUser` 组件（绑定 `introducerId`，`provider-id` 随公司联动） |
| 药师帮ID | `drugId` | 文本，占位"请输入药师帮ID" | 一块版位改 `otherGoodsCode` |
| 商品 | `drugKeyword` | 文本，占位"乐药编码，商品编码，名称" | — |
| 厂家 | `factory` | 文本，占位"请输入厂家" | `searchFactory/v370` |
| SPU编码 | `spuCode` | 文本，占位"请输入SPU编码" | — |
| 厂牌营销方 | `enterprise` | 文本，占位"请输入厂牌营销方" | 源码中文标签"厂牌营销方" |
| 批准文号 | `approval` | 文本，占位"请输入批准文号" | — |
| 业务标签 | `busiFlag[0..6]` | 默认全选 `1..7` | 多选；UI 选项"全部/YQS/首推/集采/控销/普品/总代/白牌控销" |
| 结算标签 | `settleFlag` | 空，单选 | 源码中文标签"结算标签" |
| 新品标签 | `drugFlag` | 空，多选 | 源码 `defaultForm.drugFlag`；非 `settleFlag` |
| 考核标签 | `checkFlag[0..]` | `1`，多选 | `1考核/2不考核/3不考核审批中`；默认由 `j0(providerId)` 生成 |
| Top标签 | `topFlag` | 空，单选 | `getTopFlagSelect/v1000` |
| 平台上架状态 | `ysbFlag[0..]` | 空，多选 | `ysbFlagList/v1000`；UI 选项"未上架/已上架" |
| 是否缺货 | `isOutOfStock` | 空，单选 | 源码中文标签"是否缺货"（非"是否贴牌"） |
| 商品状态 | `isOut[0..]` | 空，多选 | 源码中文标签"商品状态"，`defaultForm.isOut=[]` |
| 效期小于 | `validDateNum` | 数字，占位"请输入天数" | — |
| 无动销大于 | `noSale` | 数字，占位"请输入天数" | 受统计卡快捷联动重置 |
| 库存天数大于 | `stockDay` | 数字，占位"请输入天数" | 受统计卡快捷联动重置 |
| 库存数量 | `stockNum[0..]` | 空，多选 | UI 选项"全部/无库存/除占用高于上限/除占用低于下限" |
| 新补货标签 | `needReplenish[0..]` | 空，多选 | 源码 `defaultForm.needReplenish=[]` |
| 最后创建采购订单时间 | `lastPchDate` | 日期区间（开始/结束） | el-date-editor daterange |
| 标签筛选 | `leyoTags/provTags` | 空，多选 | `el-select ly-tags-select`；乐药标签/供应商标签 |
| 中药SPU编码 | `cmSpuCode` | 文本，占位"中药SPU编码,如spz111" | 源码本有，UI 展开区可填 |

> 以上 25 字段的中文标签↔参数名映射来自 `FilterComponent` 渲染源码（`c4998.js`）与 `VarietyDataList.defaultForm`（`c6842.js`），并经 UI DOM 逐个核对；参数形态经填值搜索的真实请求体证实。数组类字段一律以 `字段[0],字段[1]...` 索引提交（form 表单）。

### 2.3 字典接口

| 控件 | 接口 |
|---|---|
| 负责人 | `/pms-main/drugInfo/getChildrenValidUser/v7160` |
| 厂牌项目经理 | `/pms-main/drugInfo/bpManagerChooseList/v15120` |
| Top标签 | `/pms-main/drugInfo/getTopFlagSelect/v1000` |
| 平台上架状态 | `/pms-main/common/ysbFlagList/v1000` |
| 仓库 | `/datacenter_pms/web/search/providerWarehouseOption/pv9210` |
| 供应商 | `/pms-main/common/getMerpProvider/v2460` |
| 子公司 | `/api/User/getSubProviderList/v370` |
| 权限类型 | `/pms-main/merpUser/getRoleTypeInfo/v486` |

### 2.4 顶部卡片与快捷区间

`POST /api/Drugs/myDrugsInfoWarning/v370`，参数 `tab/dayCond/providerId/uid`。

| `tab` | 卡片 | 默认 `dayCond` | 响应字段 |
|---:|---|---:|---|
| 1 | 滞销 | 30 | `drugCount/rank/stockCost` |
| 2 | 无动销 | 30 | `newDrugCount/noStockPercent` |
| 3 | 缺货率 | 30 | `stockCost/purchaseCost` |
| 4 | 近效期 | 180 | `newDrugCost` |

快捷项：`库存>30天/60天/90天` 实测写 `dayCond=30/60/90`；近效期 `100天内/270天内` 文案来自源码，请求以实际点击为准。

**统计卡快捷筛选的互斥重置**（源码 `searchUnsale(type)`，开发时必须复现，否则筛选串味）：

| type | 动作 | 对展开查询字段的影响 |
|---:|---|---|
| 1 | 滞销 | 写 `stockDay=e.stockDay`；清 `noSale=""`、`stockNum=[]` |
| 2 | 无动销 | 写 `noSale=e.noSale`；清 `stockDay=""`、`stockNum=[]` |
| 3 | 清仓 | 清 `stockDay/noSale/stockNum`；写 `checkFlag=[CHECK常量]` |
| 4 | 其他 | 清 `stockDay/noSale/stockNum` |

> 这解释了实测中"无动销大于"填入后变空：点击统计卡快捷项会把 `noSale` 重置。三个数字筛选（滞销天数/无动销天数/库存数量）互斥，不可叠加。

### 2.5 字段配置

读取：`POST /pms-main/drugInfo/getPersonDrugInfoFields/v2010`，`{warehouseId:"0",providerId:<当前公司>}`。  
写入：`POST /pms-main/drugInfo/setPersonDrugInfoFields/v15120`，`{columnList:[{columnName,isHide,fields:[{fieldName,isHide}]}],warehouseId}`。写入为敏感操作，需用户授权；本板只记录契约。

## 3. 业务操作


### 3.1 表格常规操作

| 操作 | 规则 |
|---|---|
| 搜索 | 重发 `myDrugsInfoV2`，沿用当前筛选 |
| 重置 | 前端恢复默认筛选 |
| 排序 | 写 `sortField/sortType`，默认 `sales30/desc` |
| 自定义列表 | 14 个字段大类；眼睛图标隐藏/拖拽排序；3 秒 trailing throttle 后写入字段配置 |
| 录入报价 | 打开 `DialogAdditionalSave`；保存接口 `saveIndividualEnquiry/v940`，写操作，未提交 |
| 备注 | 打开编辑框；保存 `editNote/v370`，payload `{providerId,provDrugCode,note}`，写操作，未提交 |

### 3.2 平台数据 / 市场数据

打开前先查次数并扣次数：

```text
POST /api/drugs/getPlatformDataTimes/v394?drugCode=<药品编码>
POST /api/drugs/getPlatformDataTimes/v394?isAdd=1&drugCode=<药品编码>
```

响应：`{roleTimes,lessTimes}`；次数和剩余次数均为账号动态数据。

初始化接口：

| 接口 | 参数 | 响应 |
|---|---|---|
| `POST /api/Purchase/getVarietyBaseInfo2/v351` | `drugId` | `approval/drugName/factory/spec` |
| `POST /api/drugs/getDrugRecommendIndex/v394` | `drugId,drugCode` | `index` |
| `POST /api/Index/getUserAreaGroup/v436` | 公共参数 | `areaId/areaName/areaCode/providerId[]` |
| `POST /api/statistics/getLineChartDataByDrugId/V436` | `areaCode/areaId/drugId/sourceType` | `pchStoreDataList/pchPriceDataList/pchCostDataList/pchAmountDataList` |
| `POST /api/statistics/getTopDataByDrugId/V436` | 同上 | `totalCost/percent/totalStoreCnt/avgPrice/dataList[]` |
| `POST /api/statistics/getMarketOverallDataByDrugId/V436` | 同上 | `sampleStoreCnt/onSaleStoreCnt/salesStoreCnt/pchStoreCnt` 及百分比 |
| `POST /api/statistics/getDrugSaleStoreNumberForChart/v394` | `id,areaId,countType,dateType,date,dateStart,dateEnd,noBusiOrder,noSecKillOrder,chatType` | `data[]:{date,value,providerValue}` |

控件：日期范围默认近 90 天；统计方式 `天/周/月` 写 `countType=1/2/3`，`dateType=5` 是固定图表维度；`chatType=1..5` 对应五条趋势曲线；市场地区来自 `getUserAreaGroup`。

**UI 实测**：调用序列确定为 `getPlatformDataTimes`（无 isAdd，查次数）→ `getVarietyBaseInfo2` → `getPlatformDataTimes?isAdd=1`（扣次数）→ `getDrugRecommendIndex` → `getUserAreaGroup` → 三个 statistics 接口（`areaCode=0,areaId=0,drugId,sourceType=0`）→ `getDrugSaleStoreNumberForChart` **连发 5 次**（`chatType=1..5` 各一次，同一 `date` 区间）。实测 POST body：`id=<drugId>&areaId=&countType=1&dateType=5&date=yyyyMMdd-yyyyMMdd&dateStart=yyyy-MM-dd&dateEnd=yyyy-MM-dd&noBusiOrder=1&noSecKillOrder=1&chatType=<1..5>`。弹窗双 tab"平台数据/市场数据"；每日次数 20，重复查看同商品也扣；可查范围近一年、默认近 90 天。

**平台数据 tab 指标 ↔ 接口字段（UI 实测 + 响应双证）**：

**平台五项核心指标全走 `getDrugSaleStoreNumberForChart`，靠 `chatType` 区分（源码 `c54288.js`/`c92496.js` + UI 实测双证）**：

| 用户要查的指标 | `chatType` | 响应取值 | 形态 |
|---|---|---|---|
| 客户数 | 1 | `data[].value` | 趋势曲线 |
| 交易均价 | 2 | `data[].value` | 趋势曲线 |
| 在售店数 | 3 | `data[].value` | 趋势曲线 |
| 销售数量 | 4 | `data[].value` | 趋势曲线 |
| 销售额 | 5 | `data[].value` | 趋势曲线 |

`data[].providerValue` 是"本公司"对比序列（源码存在，本页未渲染）。`getLineChartDataByDrugId` 另给 4 条市场侧采购曲线：`pchStoreDataList/storeCnt`（采购店数）、`pchPriceDataList/pchPrice`（采购均价）、`pchCostDataList/totalCost`（采购金额）、`pchAmountDataList/pchAmount`（采购数量）——**与平台五项构成"平台 vs 市场"同构对照**。推荐指数走 `getDrugRecommendIndex` 的 `data.index`。

统计方式 `天/周/月` → `getDrugSaleStoreNumberForChart.countType=1/2/3`（实测切换各连发 5 条曲线，日期区间不变）。日期区间写 `date=<yyyyMMdd>-<yyyyMMdd>` + `dateStart/dateEnd=yyyy-MM-dd`，默认近 90 天（今日-89天~今日，跨度≤90天，相对当天计算）。固定参数：`areaId=""`、`dateType=5`、`noBusiOrder=1`、`noSecKillOrder=1`。**响应成功码是 `code=40001` + `message=操作成功`（该系统特例，勿按 0 判断成功）**。

**组件版本差异（源码实证）**：旧版组件（`c54288.js` module 67222）一次渲染 5 张图 `CHAT_TYPE_LIST_TO_RENDER=[1,2,4,5,3]`；新版（`c99530.js`）指标下拉只列 `1/2/4/5`，**缺"在售店数"(chatType=3)**——但接口仍支持 chatType=3，agent 走 API 可取全五项，不受前端下拉限制。

**市场数据 tab 指标（UI 实测 + 响应双证）**：

| 区块 | 来源接口 | 响应字段 | UI 中文 label |
|---|---|---|---|
| 市场总体 | `getMarketOverallDataByDrugId` | `sampleStoreCnt/onSaleStoreCnt/salesStoreCnt/pchStoreCnt` + `onSaleStoreCntPercent/salesStoreCntPercent/pchStoreCntPercent` | 样本店数 / 在售店数(占比) / 动销店数(占比) / 采购店数(占比) |
| TOP10 市场供应 | `getTopDataByDrugId` | `dataList[]:{providerName,cost,percent,storeCnt,price}`（10 家 + "其它"） | 供应商名称 / 出货金额 / 占总市场 / 采购店数 / 出货均价 |
| 合计 | `getTopDataByDrugId` | `totalCost/percent/totalStoreCnt/avgPrice` | 合计出货金额 / 100% / 采购店数 / 均价 |

**平台 ↔ 市场 同构对照**（源码口径）：平台"客户数/交易均价/销售数量/销售额/在售店数"（chatType 1/2/3/4/5）对应市场侧"采购店数/采购均价/采购金额/采购数量"。市场三接口固定参数 `sourceType=0`，地区 `areaCode/areaId` 默认 `0/0`（全国），候选来自 `getUserAreaGroup`（账号动态，禁止硬编码地区）。

**市场 tab 边界**：统计范围**近 30 天**（与平台 tab 近 90 天不同）；市场全量含线上线下；**仅支持药品类**，非药可能有误差。`providerName` 前端打码（如 `广***`），原始数据带脱敏，不要当固定值。

### 3.3 销售趋势

`POST /api/Statistics/getVarietySaleStatistics/v393`：

```text
drugId=<药师帮ID>&providerId=<当前公司>&drugCode=<商品编码>&group=<统计方式>&startTime=<yyyyMMdd>&endTime=<yyyyMMdd>
```

| UI | 请求参数 |
|---|---|
| 按天统计 | `group=1` |
| 按周统计 | `group=2` |
| 按月统计 | `group=3` |

配套接口：`getVarietyBaseInfo2/v351`、`getProvDrugCodesFromDrugId/v394`。响应 `chart[]:{xKey,amount,money,amountG,moneyG}`，`hasGroupPriv` 是账号权限位。

**UI 实测**：打开弹窗调用 `getVarietyBaseInfo2(drugId)` → `getProvDrugCodesFromDrugId(drugId,providerId)` → `getVarietySaleStatistics`。默认区间 **近 7 天**（相对当天动态计算：`startTime=@days_ago_6`、`endTime=@today`，禁止写死任何日期）；`providerId` 从当前登录凭证动态注入，不是固定值；切换天/周/月只改 `group`，需点"搜索"才重新请求（实测 `group=1→2→3`）。弹窗含双图：药师帮销量趋势、销售额趋势。

### 3.4 更多报价

| 区块 | 接口 | 关键参数 |
|---|---|---|
| 渠道报价 | `POST /datacenter_pms/web/enquiry/enquiryLeyoSupplierPriceList/pv2960` | `goodsCode,providerId,sortType,excluded,uploadCtimeStart/End` |
| 历史购进 | `POST /datacenter_pms/web/HistoricalPurchase/listLines/pv3190` | `goodsCode,providerId` |
| 兄弟公司报价 | `POST /api/purchaseNew/getOtherComLowerPriceList/v940` | `drugId,page,pageSize,order,providerId,leyoDrugCode` |
| 兄弟公司总数 | `POST /api/purchaseNew/getOtherComLowerPriceCount/v940` | 同上除分页 |
| 结算方式 | `POST /api/setting/getCloseTypesArr/v437` | 公共参数 |

筛选：报价时间 `近7/14/30/90天`；排序 `按换算价排序/按时间排序`；明细 `包含/不包含剔除明细`。默认实测 `sortType=2`、`excluded=true`。

**UI 实测（2026-12-09）**：默认筛选为 **近14天 / 按换算价排序 / 不包含剔除明细 / 10条每页**。渠道报价走**独立域** `pms.leyopharm.com`（非 ysb），实测 JSON body `{"goodsCode":"<编码>","providerId":"<公司ID>","sortType":2,"excluded":true,"uploadCtimeStart":"yyyy-MM-dd 00:00:00","uploadCtimeEnd":"yyyy-MM-dd 23:59:59"}`。兄弟公司报价列表多带 `order=ctime-desc`。**条件边界**：弹窗 tab 由 `isShowMorePrice(row)` 决定——本次商品只有"渠道报价"一个 tab，历史购进/兄弟公司报价/结算方式仅符合资格的商品触发，非每次必调。

**备注**（§3.1 补充）：点击仅打开"填写备注"弹窗（`textarea`，无预填），不点"确定"不产生写请求；保存才调 `editNote/v370`。

## 4. 数据导出


### 4.1 分支

导出必须先选模板。无模板返回 `请选择导出模板`。

```text
POST /api/Drugs/myDrugsInfoCountV2/v2510 (form + temId) → count/header/filename/pageSize
if count <= window.MAX_ASYNC_EXPORT_COUNT_VARIETY_DATA || 20000:
    POST /api/Drugs/myDrugsInfoExport/v2510 (form + temId) 直接返回文件
else:
    POST /pms-main/merpUser/addDrugInfoTask/v7220 (json + temId) 创建任务
```

补货模板导出使用 `temId=-3`，走 `POST /pms-main/merpUser/addReplenishDrugInfoTask/v18110`（json）。两条异步分支均返回 `{exportInfoType, exportInfoId}`。

实测要点（form 分支与 json 分支**参数形态不同**，不可互换）：

- 计数接口带 `temId` 时，响应 `data` 除 `count` 外还含 `header[]`（模板展开的表头，按 `selectField` 顺序）、`filename`（模板名）、`pageSize=2000`。导出请求本身只带 `temId`，不带 `selectField`。
- `addDrugInfoTask` / `addReplenishDrugInfoTask` 的 body 是 json 版筛选条件：`busiFlag` / `checkFlag` / `drugFlag` / `isOut` / `needReplenish` / `ysbFlag` / `leyoTags` / `provTags` 为**数组**，日期 `lastPchDate` 为 `null`，其余标量用字符串；`temId` 与 form 分支共用同一 ID。

### 4.2 模板（动态账号数据）

固定语义：

| `temId` | 含义 |
|---:|---|
| -1 | 默认模板，前端合成，字段为 `getTemField` 全量叶子 |
| -2 | 标准询价单模板，只读；服务端可返回 |
| -3 | 补货模板，按钮硬编码，不出现在模板列表 |

动态契约：

| 接口 | 用途 |
|---|---|
| `POST /pms-main/drugInfo/getTemField/v2010` | `{subType,providerId}` → `{field,fieldName,value}`；字段叶子 ID 来源。**可见叶子随账号/公司/角色变化，必须本次接口取，禁止写死叶子 ID 集合** |
| `POST /pms-main/drugInfo/getMerpDruginfoTem/v8100` | `{subType}` → `{temId,temName,selectField}`；**当前账号模板列表，随账号权限变化** |
| `POST /pms-main/drugInfo/setMerpDruginfoTem/v8100` | 新建/保存模板 |
| `POST /pms-main/drugInfo/delMerpDruginfoTem/v7160` | `{temId}` 删除模板 |

规则：

- 字段选择是多选级联树；大类值为 `-10/-11/...`，不提交；只提交叶子 `value[]`。
- 勾大类=该类全部可见叶子；勾 chip=单个字段。
- 必选叶子 `1/2/3/4/5` 恒禁用：乐药编码、商品编码、商品名称、商品规格、商品厂家。
- 新建默认 `selectField=[1,2,3,4,5]`；名称必填、trim 后不可重名、最长 20 字；模板上限 10。
- 导出请求本身只带 `temId`，不带 `selectField`；字段由服务端按模板展开。
- `subType=0` 对应 `warehouseId="0"`，否则为 `1`。当前账号实测：`subType=0` 返回 3 模板/148 字段；`subType=1` 返回 1 模板/133 字段。**换账号后以接口返回为准，不要复用本文的 temId 快照。**

写入 payload：

```json
// 新建：temId=-10 时不传 temId
{"temName":"<名称>","selectField":[1,2,3,4,5],"subType":0}

// 编辑：带 temId
{"temId":<当前账号模板ID>,"temName":"<名称>","selectField":[1,2,3,4,5],"subType":0}

// 删除
{"temId":<当前账号模板ID>}
```

### 4.3 任务中心

`POST /pms-main/merpUser/getExportTaskListByType/v7220`，body `{current,size,total,type}`（`type=1` 商品基础数据；实测 body 还带登录态注入的 `token/buildTime`）。返回 `data:{total,size,current,pages,records[]}`。

**单条任务记录字段**（实测）：`id/fileType/fileName/ctime/overTime/estimateTime/fileStatus/url/userName/beEncrypt/fileStatusText`。

| 字段 | 含义 |
|---|---|
| `fileStatus` | `0进行中/1已完成/2已过期/3已删除/4导出失败`；源码中性判断 `fileStatus===1`，变体中 `1或4且url` 可下载 |
| `beEncrypt` | `1`=导出包加密（实测导出包均为 1）；前端据此显示密码列 |
| `overTime` | 下载链接过期时间（实测申请后约 7 天） |
| `estimateTime` | 进行中任务的预计完成时间，UI 显示"进行中（预计结束: …）" |
| `url` | 下载直链（`pms-img.ysbang.cn/…zip`），`window.open` 打开，不做前端解密 |

**列表 UI 规则**（源码 `SyncExport` 组件）：仅展示近 1 个月任务；列 `任务名称(fileType)/文件名称(fileName)/申请时间(ctime)/任务进度(fileStatus)`；操作列"下载"仅 `fileStatus=1&&url` 出现；密码列"查看"仅 `fileStatus=1` 出现。

**密码查看链路**（实测）：

1. `POST /pms-main/merpUser/getExportPassword/v7220`，body `{id:<任务id>}` → 返回 `data.password`（24 字符 base64 样式解压密码）。
2. 前端显示密码后 **30 秒自动打码**为 `********`（防偷窥，非解密）。
3. 紧接着 `POST /pms-main/merpUser/updatePasswordNum/v7220`，body `{id:<任务id>}` → 记查看次数。虽然接口名含 `update`，但业务语义属「查询+导出」链路的附属读操作（用户口径），**不要求写授权**；公共执行器核心已把本类接口列入导出读白名单，跨板块统一生效。

**导出包加密格式**（实测）：前端**无解密代码**（全 chunks 无 `decrypt/CryptoJS/AES`），下载包为标准 zip，内含 1 个 **ZipCrypto 加密的 xlsx**（`flag_bits&0x1=1`、`compress_type=8`、无 AES extra field，如 `补货模板合并_YYYYMMDD.xlsx`）。`getExportPassword` 返回的密码即该 xlsx 的解压密码。**注意：前端不做 ≠ 技术不能做**——ZipCrypto 是 PKZIP 标准算法，Python 标准库 `zipfile` 原生支持（`zipfile.ZipFile.open(info, pwd=...)`），无需第三方库。

**执行器完整解密链路**（`--export-follow` 默认开启）：导出 → 轮询任务到 `fileStatus=1` → `getExportPassword` 取密码 → 下载直链 → 探测加密类型 → ZipCrypto 解密 → openpyxl 校验行数/列数 → 落盘 `*.decrypted.xlsx`。任一步失败不丢原始下载包，且错误码区分 `PASSWORD_REQUIRED/BAD_PASSWORD/AES_ZIP_NEEDS_PYZIPPER`。实测：7.9MB zip → 8.6MB xlsx（43194 行 × 38 列），与页面计数一致。

**公共解密模块**（单一权威）：`task/数据查询/查询引擎/文件解密.py`，agent 与所有执行器共用，提供 `detect/decrypt_zipcrypto/decrypt_ooxml/decrypt_blob/verify_xlsx/process`。支持四类：未加密、ZipCrypto（标准库）、OOXML 文档级加密（msoffcrypto 可选依赖）、WinZip AES（需 pyzipper，缺失时明确报错而非静默失败）。执行器核心 `执行器核心.py` 的 `process_export_blob` 已委托该模块，不再各自实现解密。

**边界与红线**：原始 zip 始终落盘作为保全；`decrypted.xlsx` 另存；**密码不落盘、不写文档、不进日志**；`getExportPassword` / `updatePasswordNum` 属「查询+导出」读链路（用户口径），**不要求写授权**，公共执行器核心已按 path 白名单跨板块统一判读；下载链接含账号信息只在运行时内存，不入产物文件名。

> 注意：任务 `fileName`/`url` 中可能含操作者账号信息，属动态账号数据；文档只记结构，不落具体账号字符串。

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照


### 5.1 成功码与限制

成功码 `40001`。错误：`40003` 参数错误、`40005/40006/40007` 登录/权限/过期、`40050` 功能权限不足、`42054` 自定义错误、`52080` 告警、`41007` 导出告警。导出超时 `18e5` ms；列表 `size` 最大 100；边际利润率仅支持 2025 年后。

### 5.2 主查询响应原始字段

实测 `myDrugsInfoV2 → data.list[0]` 共 200 个 key。按 UI 子板块归类：

- 商品信息：`providerId/drugCode/leyoDrugCode/drugId/drugName/pack/factory/permitHolder/drugForm/drugCate/prescriptCls/barcode/approval/approvalEnd/place/otherGoodsCode/spuCode/cmSpuCode/enterprise/meterPack/midPack/productCode`
- 标签：`assFlag/ysbFlag/checkFlag/cfAuditFlag/drugFlag/cashcowFlag/merpDrugInfoPrFlag/grade/drugFlagStr/checkFlagStr/leyoFlagStr/prFlagStr/frFlagStr/tagStr/leyoDiyTag/provDiyTag/speTag`
- 库存：`qualifiedStock/inTransitStock/purOutStock/frozenStopSaleStock/storeStock/stockAvailable/stockAvailable60d/ysbStock/unqualifiedStock/offlineStock/p1StockPurchasePrice/p4StockPurchasePrice/p1StockPurchase/p4StockPurchase/p4AvgStockPurchasePrice/p4StockPurchase60d/p4StockPurchase60dRate/stockDays30/storeDays30/recycle-like fields`
- 补货：`needReplenish/canSaleDays/safeSaleDays/suggestNum/suggestPack/suggestBuy/isSuggestBy/warehouseNeedReplenish/taskType`
- 近 28/7 天销售：`sales30/sales7/onSales30/onSales7/onSalesRate30/onSalesRate7/onSales30Prov/onSales7Prov/provOnSale30/provOnSale7/validSaleDays30/validSaleDays7/avgValidSaleDaily30/avgValidSaleDaily7/userNum30/userNum7/avgOnSalePrice30/avgOnSalePrice7/avgPurchaseCost30/avgPurchaseCost7`
- 询价/购进：`internalNum30/internalNum7/externalNum30/externalNum7/storePrice30/storePrice7/provUnitPrice30/provUnitPrice7/checkedAmt/suppliers/enquiries/personEnquiry/lastPchPrice/lastPchRebatedPrice/lastPchSupp/lastPchDate/lastSalesDate`
- 市占/满足：`provMarketRate30/marketRate30/provMarketRate7/marketRate7/provStoreMarketRate30/storeMarketRate30/provStoreMarketRate7/storeMarketRate7/prov_store_cnt_30/pro_store_cnt_30/store_cnt_30/plat_store_cnt_30/fillRate30/checkDays30/outOfStock30/onSaleDays30/fillRateMonth/checkDaysMonth/outOfStockMonth/onSaleDaysMonth`
- 运输/在途：`onWayAmt60/onWayAmt30/onWayAmt15/requiredAmt60/requiredAmt30/requiredAmt15/notInStockAmt60/notInStockAmt30/notInStockAmt15/undeliverNum60/undeliverNum30/undeliverNum15/whseTransitNum30/whseTransitNum60`
- 价格/利率：`rationalP4/rationalP4IsValid/rationalP4IsValidStr/p4MarginalProfit28/p4MarginalProfit7/cnUnitPrice30/cnUnitPrice7/p4MinStockPurchasePrice/p4MaxStockPurchasePrice/gwPriceMin/gwPriceSecMin/gwPriceMax/gwPriceSecMax/gwPriceAvg`
- 其它动态字段：`note/introducer/introducerId/contactor/operator/bpManager/cooperator fields/auditId/showCancelBtn/ysbFlagArr`

**UI 中文标签 ↔ raw key 直达表**（用户问法→字段，补齐上面分组未覆盖的标签；值随账号/商品动态，勿写死）：

| UI 中文标签 | raw key / 来源 | 备注 |
|---|---|---|
| 省内排名 / 公司排名 / 商品等级 | 标签组排名类字段（以本次响应实际 key 为准） | §5.2 分组未列 rank 类 key，按响应取 |
| 库存天数 / 近28天周转天数 | `stockDays30` / `storeDays30` | 近28天与 30 天口径名不一致，以源码语义为准 |
| 库存上下限 / 合理P4 | `rationalP4` 及库存组 | — |
| 已请货/未到货/已收货未上架（15/30天） | `onWayAmt15/30`、`requiredAmt15/30`、`undeliverNum15/30` | 金额为amt，数量为num |
| 历史购进 TOP1-3 / 统筹询价 TOP1-5 | `suppliers`、`enquiries`、`personEnquiry` 明细数组 | TOP 明细在数组内，非独立 key |
| 线上销售P4毛利率(全国/省内) | `p4MarginalProfit28/7` 系列 | 注意区分"边际利润率"与"毛利率"，口径不同 |
| 客户数（近28/7天） | `userNum30` / `userNum7` | 有效采购去重客户（云智库口径） |
| 一口价 / 起配 | `activityData` 组（价格/起配字段） | 模板分组名，响应 key 以实际为准 |
| 近4周/1周省内均价、全国均价、医保和B2B价 | `cnUnitPrice30/7`、`gwPriceAvg` 等价格组 | — |
| 营销标签串 | `tagStr/flag`、`leyoFlagStr/provDiyTag` 等 | 标签串为拼接值，勿当单一枚举 |
| 近28/7天销售各维度 | `sales30/sales7`、`onSales30/7`、`avgOnSalePrice30/7`、`avgPurchaseCost30/7`、`provMarketRate30/7` 等 | "28天"对应 key 后缀 30，命名不一致需注意 |

术语口径（云智库）：**客户数**=统计周期内有效采购去重客户（同一客户多次下单计1家）；**平台均价**=平台本省近7天/近28天成交均价；**销售数量**=统计周期内实际销售/出库数量。完整业务术语见云智库《运营知识库》。


### 5.3 字段配置分组

`getPersonDrugInfoFields` 14 组：`goodsInfo/flagInfo/stockStoreDays/requiredInfo/supplierInfo/enquiryInfo/personEnquiry/lastOrderInfo/suggestedData/saleData30/saleData7/activityData/stockPrice/productSatisfaction`。模板字段与响应原始 key 是两套体系，不可混用。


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

