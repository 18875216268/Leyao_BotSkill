# 出库统计 PRO API（销售管理）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 出库统计 PRO |
| 页面 URL | `https://pms.ysbang.cn/#/sales-management/sales-statistics-pro/main` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/__module__/module/appversion/platform/timestamp` |
| CLI 执行命令 | `python scripts/pms_d销售管理/pms_d1出库统计PRO执行器.py --list-actions`（查 action）<br>`python scripts/pms_d销售管理/pms_d1出库统计PRO执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 出库统计 PRO（pms_d销售管理）；完整参数与限制见下文各章节 |

**补充**

> **仅自营可用**。页面：`https://pms.ysbang.cn/#/sales-management/sales-statistics-pro/main`；模块 `sales_statistics_pro`；当前公司 `providerId`（动态取值），角色为子公司_运营。  
> 证据目录：`_raw/`、`任务区\pms出库统计\_raw\actions\`、`任务区\pms出库统计\_source\chunks\`。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 二级 | §2.1 | 接口清单 |
| 二级 | §2.2 | 基准请求体 |
| 二级 | §2.3 | 筛选控件全集（截图全部覆盖） |
| 二级 | §2.4 | 依赖关系与提交前改写 |
| 二级 | §2.5 | 首页数据汇总、列表查看与分组查看 |
| 二级 | §2.6 | 响应契约 |
| 一级 | §3 | 业务操作 |
| 二级 | §3.1 | 操作按钮 |
| 二级 | §3.2 | 校验与文案 |
| 二级 | §3.3 | 源码依赖 |
| 一级 | §4 | 数据导出 |
| 二级 | §4.1 | 分支判定 |
| 二级 | §4.2 | 同步导出（小数据） |
| 二级 | §4.3 | 异步导出（大数据） |
| 二级 | §4.4 | 下载与解密闭环 |
| 二级 | §4.5 | 按月汇总导出 |
| 一级 | §5 | 字段对照 |
| 二级 | §5.1 | 错误码 |
| 二级 | §5.2 | 限制 |
| 二级 | §5.3 | 字段别名与口径 |
| 二级 | §5.4 | 证据 |
| 二级 | §5.5 | 边界逐项闭环裁决 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |

## 2. 信息查询


### 2.1 接口清单

主域名：`https://pms.leyopharm.com`。业务接口均为 `POST` JSON。

请求头必须带：`content-type: application/json`、`module=__module__=sales_statistics_pro`、`appversion=14.30.1`、`platform=web`、`token=<登录token>`、`timestamp=<秒级时间戳>`。请求体保留 `token`、`buildTime`。成功码 `40001`。

| 页签 | tagType | 查询接口 | 总数接口 |
|---|---:|---|---|
| 首页汇总 | 4 | `/datacenter_pms/web/pms/saleoutpro/salesStatisticsMonthDataPro/pv27281` | — |
| 首页图表 | 5 | `/datacenter_pms/web/pms/saleoutpro/salesStatisticsChartPro/pv27281` | — |
| 首页列表查看 | 7 | `/datacenter_pms/web/pms/saleoutpro/salesStatisticsChartTablePro/pv27281` | — |
| 出库单汇总 | 6 | `/datacenter_pms/web/pms/saleoutpro/saleoutGroupBillCodePro/pv27281` | `saleOutProCount/pv30291` |
| 出库单明细 | 3 | `/datacenter_pms/web/pms/saleoutpro/saleoutGroupDeatailPro/pv30291`（源码拼写 `Deatail`） | `saleoutGroupDeatailProCount/pv30291` |
| 批次汇总 | 1 | `/datacenter_pms/web/pms/saleoutpro/saleoutGroupByAngleIdPro/pv27281` | — |
| 品种汇总 | 2 | `/datacenter_pms/web/pms/saleoutpro/saleoutGroupGoodsPro/pv27281` | `saleoutGroupGoodsProCount/pv27281` |

> ⚠️ **本板块不含观远 BI 的接口**。`/api/validate-token`、`/api/user/profile`、
> `/api/page-v3`、`/api/user/token` 属**观远 BI 用户体系**（PMS 页面的看板是 BI 嵌入的），
> PMS 凭证调不通（`40010 非法请求`）。需要页面树/看板能力请用 `bi_a` / `bi_b` 执行器。


##### 通用导出闭环（PMS 全板块共用）

本板块的导出复用 PMS 通用导出体系，三个接口固定：

| 用途 | 接口 | body |
|---|---|---|
| 导出任务列表 | `POST /datacenter_pms/web/exportinfo/listExportInfoByType/pv583` | `{current,size,type}`（`type` 必填，如 `1`） |
| 取导出文件密码 | `POST /datacenter_pms/web/exportinfo/selectExportPassword/pv583` | `{"id":<任务ID>}` |
| 密码查看次数 | `POST /datacenter_pms/web/exportinfo/updatePasswordNum/pv4860` | `{"id":<任务ID>}` |

> 实测：`task`（任务列表）不带参数可直接返回 `40001 请求成功`；`password`（取密码）缺 `id` 报 `42053 文件id不能为空`。
> 完整导出链路（提交→轮询→下载→解密）见 `pms_d板块知识库.md`。


> **`home_chart`（tagType=5）实测**：带 `tagType=5` 仍可能报 `42053 服务繁忙`，
> 说明图表接口还需 `childType` / `childParam` / `dateType` 等页签参数（见 §2.3 筛选控件全集）。
> 执行器只内置 `tagType=5`，其余由调用方按需补。

### 2.2 基准请求体

```json
{
  "current":1,"size":10,"quickId":"",
  "timeType":1,
  "dateTimeStart":"2026-11-18","dateTimeEnd":"2026-11-18",
  "saleBillType":[1],
  "providerId":3364,
  "businessTypes":[],
  "proStoreCnt30ranks":"",
  "isInProvince":"",
  "purchaseName":"","opName":"","customerName":"",
  "spuCode":"","drugId":"","productCode":"",
  "goods":"","goodsFuzzy":0,
  "manufacturer":"","manufacturerFuzzy":0,
  "enterpriseCode":"","supplier":"","businessFuzzy":0,
  "billTypes":[],"assFlag":"","deliverTypes":[],
  "customer":"","customerFuzzy":0,"clientTypes":[],
  "angleid":"","billCode":"","wholesaleId":"","deFee":"",
  "warehouseId":"",
  "wholesaleTypes":[],"wholesaleTypesV1070":[],
  "leyoTags":[],"provTags":[],
  "bpManagerName":"","chargeUserName":"",
  "areas":[],"batchCode":"","platforms":[],"beJqb":"",
  "descs":"taxAmount",
  "tagType":6,
  "token":"<token>","buildTime":"<buildTime>"
}
```

首页额外带 `dateType`；图表/分组带 `childType/childParam`；明细页额外带 `leyoTags/provTags/autoOpFlags/beSuiXinGou/linkFlags/wholesaleSpecialFlags/storehouse/opFlags`。

### 2.3 筛选控件全集（截图全部覆盖）

| 控件 | 字段 | 默认值/选项 | 动态来源 |
|---|---|---|---|
| 销售类型 | `saleBillType` | `[1]`；`1线上/2线下/3内部调拨/4外部调拨` | 源码常量 |
| 公司 | `providerId` | `<当前账号 providerId>`；单公司账号自动确定 | `companyOptions/pv491`、`providerWarehouseOption/pv9210` |
| 仓库 | `warehouseId` | 当前 `11501` 央拓重庆仓；空=全部 | `listStoreRoomOption/pv8100` |
| 时间类型 | `timeType` | `1出库时间`（默认）、`2支付时间`、`3开单时间`；`3` 仅明细页 | 源码常量 |
| 时间 | `dateTimeStart/dateTimeEnd` | 默认昨天；快捷：今日/昨日/本周/上周/本月/上月/今年/去年/近3/7/14/30天 | 源码 `B.RS` |
| 业务标签 | `businessTypes` | UI：全部/普品/YQS/首推/集采/控销；源码：`0/3/1/2/4/5`，`6首推plus` 自动补 | 源码常量 |
| 排名区间 | `proStoreCnt30ranks` | 全部、`1-200` 至 `5000以上` | 源码常量 |
| 省内外 | `isInProvince` | `-1全部/1省内/0省外` | 源码常量 |
| 区域 | `areaTypeList` | `1一环/2二环` | 源码常量 |
| 地区 | `areas` | 省市区三级；UI 首屏 32 省级项 | `getAreaList/v438`、`getAreaDataByCode/v880`、`getAreaList/v13120` |
| 品种负责人 | `purchaseName` | 远程单选 | `userOptionCharger/pv540` |
| 厂牌项目经理 | `bpManagerName` | 远程单选 | `bpManager/pv15120` |
| 商务负责人 | `chargeUserName` | 远程单选 | `chargeUserChooseList/pv30290` |
| 运营负责人 | `opName` | 远程单选 | `userOptionOpName/pv540` |
| 客户负责人 | `customerName` | 远程单选 | `customerOptions/pv583` |
| SPU编码 | `spuCode` | 远程；“请输入SPU编码” | SearchSpuCode |
| 药师帮ID | `drugId` | 文本 | — |
| 乐药编码 | `productCode` | 文本 | — |
| 商品 | `goods/goodsFuzzy` | 远程；“名称/编码” | FilterGoods |
| 厂家 | `manufacturer/manufacturerFuzzy` | 远程；“名称/编码” | `manufacturerOption/pv7240` |
| 厂牌营销方 | `enterpriseCode` | 远程；UI 一次返回 120 项 | SearchEnterprise |
| 渠道 | `supplier/businessFuzzy` | 远程；“名称/编码” | `supplyOption/v438` |
| 单据类型 | `billTypes` | `销售出库/销退入库/销售退补差` | 源码常量 |
| 结算标签 | `assFlag` | `全部/实销实结/非实销实结` | 源码常量 |
| 活动类型 | `wholesaleTypesV1070` | `0其他/1一口价/2特价/3拼团/5批购包邮/6连锁优选/7整件购` | 源码常量 |
| 客户 | `customer/customerFuzzy` | 远程；“药店ID/名称/编号” | `customerOption/pv9100`、`pv14170` |
| 客户类型 | `clientTypes` | `0/1/2/3/4/5/10/8`，对应零售单体/第三终端/连锁总部（批零一体）/连锁加盟/连锁总部（纯连锁）/商业公司/民营医院/其他 | 源码模块 `31414` |
| 批次 | `angleid` | 文本 | — |
| 批号 | `batchCode` | 文本，maxlength=30 | — |
| 单据编号 | `billCode` | 文本；订单ID/出库单号/原出库单号 | — |
| 药师帮活动ID | `wholesaleId` | 文本；仅明细页 | — |
| 已收运费 | `deFee` | `全部/是/否` | 源码常量 |
| 自动化运营标签 | `autoOpFlags` | 全部/无/调价/跟价/自动运营/手动运营/临时手动运营；仅明细 | 源码常量 |
| 标签筛选 | `leyoTags/provTags` | 集团/子公司自定义标签；汇总页隐藏 | `tagManage/getDiyTagListForFilter/v1630`，`tagType` 为整数 |
| 随心购 | `beSuiXinGou` | `全部/是/否`；仅明细 | 源码常量 |
| 链接类型 | `linkFlags` | `全部/无/长期链接/短期链接`；仅明细 | 源码常量 |
| 维价类型 | `wholesaleSpecialFlags` | `全部/无/集团维价/集采维价/采购维价`；仅明细 | 源码常量 |
| 库区 | `storehouse` | 多选；仅明细 | `queryStorehouseOption/pv14100` |
| 履约渠道 | `platforms` | 15 项；pms/药师帮/睿择/聚水潭/金博/阿康健康/耀共盈/康道/德正堂/掌店易Pro/邻药汇/急达兔/金博-yst/湖湘/济帆 | `list-platform/pv2360` |
| 履约订单 | `beJqb` | 复选框，`1`=选中 | — |

### 2.4 依赖关系与提交前改写

- 公司变化：清空 `warehouseId/chargeUserName`，重载仓库、负责人、商品、SPU、区域、标签候选。
- 业务标签：UI 不显示首推plus；请求中若含首推 `1` 且无 `6`，自动补 `6`。
- 省内外 ↔ 区域/地区互斥：选择省内外清空 `areaTypeList/selectAreaCodeList`；选择地区清空 `isInProvince`。
- 活动类型全选等价于 `wholesaleTypesV1070=[]`。
- 明细页专属：`wholesaleId/autoOpFlags/beSuiXinGou/linkFlags/wholesaleSpecialFlags/storehouse/timeType=3`。
- `autoOpFlags` 提交时：`自动运营/手动运营/临时手动运营 → opFlags=1/2/8`，并从 `autoOpFlags` 移除。
- 非明细页删除明细专属字段。
- 提交前删除 `province/city/district`，只传 `areas`。
- 汇总页隐藏 SPU、批号、标签筛选。

### 2.5 首页数据汇总、列表查看与分组查看

**统计方式**（已实测）：

| UI | dateType | 触发 |
|---|---:|---|
| 小时 | 6 | `tagType=4` 汇总 + `tagType=5` 图表 |
| 天 | 1 | 同上，默认 |
| 周 | 4 | 同上 |
| 月 | 2 | 同上 |

**9 个指标卡**：`salesAmtAll` 出库金额、`userCount` 客户数、`customerTaxPrice` 客单价、`p1Rate`、`p4Rate`、`prRate`、`p4MarginalProfit`、`prMarginalProfit`、`feeRate`。

**9 个图表勾选**：出库金额/客户数/客单价/P1毛利率/P4毛利率/实收毛利率/运费率/应收边际利润率/实收边际利润率。已实测点击只切换图标状态（`#icon-icon-notCheckd → #icon-icon-checkd`），**不发请求**，属于前端图表显示开关。

**列表查看**：点击后请求 `salesStatisticsChartTablePro/pv27281`，`tagType=7`，响应 `data.headers` + `saleMaps/customerMaps/customerTaxPriceMaps/p1RateMaps/p4RateMaps/prRateMaps/feeRateMaps/feeGrossDiffMaps/p4MarginalProfitMaps/prMarginalProfitMaps`。

**分组查看**：UI 15 项：无/公司/仓库/业务标签/排名区间/省内外/省份/城市/品种负责人/厂牌项目经理/运营负责人/客户负责人/客户类型/活动类型/销售类型。实测选“公司”写入 `childType=1`、`childParam=3364`。

**快捷筛选**（截图红框，四个页签均已实测）：

| UI | quickId | 适用页签与 tagType |
|---|---:|---|
| 负毛高销 | 1 | 汇总6 / 明细3 / 批次1 / 品种2 |
| 低毛高销 | 2 | 同上 |
| 高毛高销 | 3 | 同上 |

规则：P4 毛利率 <0、0~3%、≥6.5%；出库金额 TOP1000；有 `quickId` 时不传 `ascs/descs` 并禁用表头排序。

### 2.6 响应契约

| 场景 | 关键字段 |
|---|---|
| 首页汇总 | `data.salesAmtAll/userCount/customerTaxPrice/p1Rate/p4Rate/prRate/feeRate/p4MarginalProfit/prMarginalProfit` |
| 首页图表 | `data[]`：`date/salesAmtAll/userCount/p1Rate/p4Rate/prRate/childType/typeName` |
| 首页列表 | `data.headers` 与各 `*Maps` |
| 列表查询 | `data.total/pages/current/size/records[]` |
| 总数查询 | `data.count` 或 `data.total` |
| 同步导出 | `data.url` |
| 异步导出 | `data.lineUpNumber/exportInfoId/estimateTime` |

计算用 `raw`，展示用 `display`；空值、`--` 如实保留。

## 3. 业务操作


### 3.1 操作按钮

| 操作 | 结果 |
|---|---|
| 搜索 | 重发当前页签查询 |
| 重置 | 前端恢复默认：出库时间、昨天、线上销售 `[1]`、当前公司 |
| 展开/收起 | 展开更多筛选项，无请求 |
| 统计方式 | 切换 `dateType`，立即重发首页汇总/图表 |
| 首页指标勾选 | 前端显示开关，无请求 |
| 列表查看/分组查看 | 列表走 `tagType=7`；分组写 `childType/childParam` |
| 快捷筛选 | 写 `quickId=1/2/3`，立即重发查询 |
| 排序 | 默认 `descs=taxAmount`；可改 `ascs/descs`，`quickId` 有值时禁用 |
| 每页条数 | UI 可选 5/10/20/100；已实测 100 条写入 `size=100`，四个页签均生效 |
| 含税开关 | 前端展示切换；切换本身不发请求，点搜索后请求体与响应字段集合不变；服务端同时提供含税与 `OutTax` 字段，前端按开关显示 |

### 3.2 校验与文案

| 文案 | 条件 |
|---|---|
| `最多选择10个筛选值` / `至少选择一个筛选值` | 分组查看子参数选择 |
| `请在数据查询完成后操作` | loading 时改分组参数 |
| `查询失败` / `导出失败` | 请求异常兜底 |
| `本公司尚未设置选中区域` | 区域候选无 countyAreas |
| `当前账号没有该模块的权限，请检查` | 下钻目标页签无权限 |
| `仅支持查看25年后的边际利润率` | `dateTimeStart<2025-01-01` |
| `仅支持按仓库显示` | 多仓视图隐藏 `feeGrossDiff` |
| `按住shift键滚动鼠标，可对表格进行左右滑动` | 表格提示 |

### 3.3 源码依赖

| 文件 | 作用 |
|---|---|
| `chunk_037_app...js` | 路由与统一请求器 |
| `chunk_016_47864...js` | 页面入口与权限 |
| `chunk_033_90473...js` | 主页面、5 页签、导出、任务列表、列表列 |
| `chunk_012_40861...js` | 筛选面板、首页汇总/图表配置 |
| `chunk_030_86608...js` | 枚举与接口 path |
| `chunk_014_43413...js` | 远程筛选组件 |

## 4. 数据导出


### 4.1 分支判定

1. 点击导出先调用 `saleOutProCount/pv30291` 取 `count`。
2. 阈值：默认 `60000`；出库单汇总 `10000`；明细 `50000`；品种汇总 `30000`。
3. `count <= 阈值` → 同步导出；`count > 阈值` → 异步 BigExcel。
4. 阈值源码支持 `window.MAX_ASYNC_EXPORT_COUNT*` 覆盖，但 `Cu()` 在生产环境恒为 `false`（生产 `Cu()` 恒 false）；实测设置窗口变量不能改变生产分支。强制异步只能直接调用 `...BigExcel...`，服务端任务仍按队列估算完成时间。

### 4.2 同步导出（小数据）

| 页签 | 接口 |
|---|---|
| 出库单汇总 | `/datacenter_pms/web/pms/saleoutpro/saleOutBillCodeExport/pv2252` |
| 出库单明细 | `/datacenter_pms/web/pms/saleoutpro/saleOutDetailExport/pv30291` |
| 批次汇总 | `/datacenter_pms/web/pms/saleoutpro/saleOutAngleIdExport/pv27270` |
| 品种汇总 | `/datacenter_pms/web/pms/saleoutpro/saleOutGoodsExport/pv27270` |

返回 `data.url`，下载产物为 zip；外层层 flag bits `0x808`，内含 1 个未加密 xlsx。实测：

- 单据汇总 zip 1,675,701 字节；内部 xlsx 6133 行 × 49 列。
- 明细 zip 9,420,022 字节；内部 xlsx 16987 行 × 97 列。
- 批次、品种样本同样已下载并保存。

同步产物无需密码；`selectExportPassword` 不适用。

### 4.3 异步导出（大数据）

| 页签 | 接口 |
|---|---|
| 出库单汇总 | `/datacenter_pms/web/pms/saleoutpro/saleOutBillCodeBigExcel/pv2010` |
| 出库单明细 | `/datacenter_pms/web/pms/saleoutpro/saleOutDetailBigExcel/pv30291` |
| 批次汇总 | `/datacenter_pms/web/pms/saleoutpro/saleOutAngleIdBigExcel/pv27270` |
| 品种汇总 | `/datacenter_pms/web/pms/saleoutpro/saleOutGoodsBigExcel/pv27270` |

返回 `lineUpNumber/exportInfoId/estimateTime`；`lineUpNumber` 是队列号，不是任务 ID，`exportInfoId` 才是任务 ID。`estimateTime` 是服务端基于当前队列给出的**预计时间**，不是固定耗时、也不是完成承诺；任务可能提前完成，必须以导出任务列表轮询为准：

```text
POST /datacenter_pms/web/exportinfo/task/pv583
body: {current:1, size:100, type:1, token, buildTime}
```

轮询判定：`fileStatus=0` 继续轮询；`fileStatus=1 && url` 才能下载；`2已过期/3已删除/4失败` 停止。进行中任务调用密码接口返回 `42053 文件导出中！！！`。

任务列表：`POST /datacenter_pms/web/exportinfo/task/pv583`，`{current,size,type=1}`。扫描结果：`type=1` 为当前 PMS 导出任务；`type=2..14` 空；`type=15+` 报 `42053`；`type=58` 为促销毛利历史任务。

任务状态：`0进行中/1已完成/2已过期/3已删除/4失败`。下载条件：`fileStatus=1 && url`。

密码：`POST /datacenter_pms/web/exportinfo/selectExportPassword/pv583`，body `{id}`，返回 `data.password`；前端显示 30 秒后打码为 `********`，随后调用 `updatePasswordNum/pv4860`。进行中任务调用密码接口返回 `42053 文件导出中！！！`。

### 4.4 下载与解密闭环

异步 zip 内是 Office 加密 xlsx。已完成终验（共享任务中心 `type=58` 历史已完成任务）：

```python
import io, zipfile, msoffcrypto, openpyxl
outer = zipfile.ZipFile("task.zip")
inner = outer.read(outer.namelist()[0])
office = msoffcrypto.OfficeFile(io.BytesIO(inner))
office.load_key(password=password)  # 来自 selectExportPassword
plain = io.BytesIO(); office.decrypt(plain)
wb = openpyxl.load_workbook(io.BytesIO(plain.getvalue()), read_only=True)
```

证据：`pms_export_password_decrypt_final.json`、`pms_async_inner_decrypt_final.json`；解密文件 `pms_task_217954_decrypted.xlsx`、`pms_task_217949_decrypted.xlsx`。密码仅存 SHA-256，不写明文。

### 4.5 按月汇总导出

- 权限：仅品种汇总；`providerId∈{-1,-2,空}` 时禁用。
- 弹窗：月区间 `YYYY-MM`，默认上月~本月；跨度 >23 个月拒绝。
- 参数：`dateTimeStart/dateTimeEnd`（`YYYY-MM`）、`timeType=1`、`tagType=2`、`providerId`。
- 接口：`saleOutGoodsExportByMonth/pv1772`。

## 5. 字段对照

### 5.0 字段获取机制：静态 vs 动态（先看这里）

**① 静态字段（字段名固定，直接取）**

首页汇总 `home_summary` → `data`：
| 字段 | 含义 |
|---|---|
| `salesAmt` / `salesAmtAll` | 销售额 / 全口径销售额 |
| `saleCount` | 出库数量 |
| `userCount` | 客户数 |
| `customerTaxPrice` | 客户含税价 |
| `p1TaxAmount` / `p1GrossProfit` / `p1Rate` | 一级税金额 / 毛利 / 毛利率 |

列表 `query` → `data.records[]`（**90 个字段**）：
| 字段 | 含义 |
|---|---|
| `billCode` | 单据号 |
| `billTypeName` | 单据类型名 |
| `customerCode` / `customerName` | 客户编码 / 名称 |
| `businessCode` / `businessName` | 业务类型 |
| `amount` / `defeeAmount` | 金额 / 配送费 |
| `couponPayAmount` | 券支付金额 |
| `dates` | 日期 |
| `city` | 城市 |
| `chargeUserName` | 负责人 |

**② 动态字段 / 动态参数（随页签与筛选变化）**

| 动态项 | 取值 | 说明 |
|---|---|---|
| `tagType` | **4 = 首页汇总；6 = 单据列表** | 页签不同，接口与字段都不同 |
| `timeType` | `1` = 按日；其他值随快捷时间（今日/昨日/本周/本月/近30天…） | **必填，缺则 `42053 时间参数不能为空`** |
| `dateTimeStart` / `dateTimeEnd` | `YYYY-MM-DD` | 与 `timeType` 配套 |
| `current` / `size` | 分页 | 返回 `data.pages` / `data.total` / `data.totalExact` |
| `descs` | 排序字段，如 `taxAmount` | 随表头点击变化 |

**③ 必填参数（缺一即 42053）**

```text
timeType + dateTimeStart + dateTimeEnd + providerId + current + size
```

**④ 取数模板**

```python
def read_list(row):
    return {
        "单据号": row.get("billCode"),
        "客户": row.get("customerName"),
        "业务类型": row.get("businessName"),
        "金额": row.get("amount"),
        "配送费": row.get("defeeAmount"),
        "日期": row.get("dates"),
        "负责人": row.get("chargeUserName"),
    }
```

**⑤ 注意**
- 本板块**不含任何观远 BI 接口**（详见 §2.1 末尾说明）。
- 本板块只读接口不产生业务写入。


### 5.1 错误码

| 码 | 含义 |
|---|---|
| `40001` | 成功 |
| `42053` | 通用失败：token/日期/参数/权限/任务状态等，读 `message` |
| `40003` | JSON 反序列化或业务空参数错误；标签 `tagType` 传字符串会触发 |
| `100条` 限制 | `size>100` → `42053 列表每页最多支持查询100条数据,请缩小每页条数` |
| 11 个业务类型 | `42053 商品业务类型枚举值不正确` |
| 图表分组 | `childType=2/3/5` 缺对应参数 → `请选择业务类型/排名枚举值不正确/请选择省份类型` |

### 5.2 限制

- 单次列表 `size<=100`。
- 日期支持宽区间，倒序区间返回 0 行；非法日期 `42053`。
- 快捷筛选最多 10 个分组子值。
- 异步导出必须按 `exportInfoId` 查任务；`lineUpNumber` 仅队列号。
- 同步导出 zip 内 xlsx 未加密；异步 zip 内 xlsx 加密。
- 动态候选值随公司与权限变化，不承诺永久固定。

### 5.3 字段别名与口径

- `saleBillType` 是销售类型（线上/线下/内部调拨/外部调拨），`billTypes` 才是单据类型。
- `djbh` 在筛选项和响应中语义不同：筛选项同名存在歧义，响应中通常为药师帮订单号。
- 边际利润率字段仅支持 2025 年后；多仓视图隐藏 `feeGrossDiff`。
- 含税开关不改变请求体；响应同时含含税与 `OutTax` 字段，前端切换显示。

### 5.4 证据

- 初始化抓包：`_raw/deep_pms2.json`
- UI 查询/导出：`任务区\pms出库统计\_raw\actions\pms_tabs_search_export.json`
- 接口矩阵：`任务区\pms出库统计\_raw\actions\pms_api_matrix.json`
- 契约测试：`任务区\pms出库统计\_raw\actions\pms_contract_tests.json`
- 字典与上限：`任务区\pms出库统计\_raw\actions\pms_dicts_limits.json`
- 全控件枚举：`任务区\pms出库统计\_raw\actions\pms_ui_options_all.json`、`pms_form_labels.json`
- 截图控件：`pms_screenshot_actions.json`、`pms_quick_tax_fresh.json`、`pms_home_highlighted_tests.json`、`pms_group_tax_response.json`
- 远程候选：`pms_remote_candidates_final.json`、`pms_tag_api_fixed.json`、`pms_final_controls_test.json`、`pms_final_gap_sweep.json`
- 导出：`pms_export_task_finished_probe.json`、`pms_export_password_decrypt_final.json`、`pms_async_inner_decrypt_final.json`
- 源码：`任务区\pms出库统计\_source\chunks\`、`hits.json`、`js_context.txt`、`constants_paths.txt`、`exact_windows.txt`、`find_source_calls.txt`
- 边界闭环：`pms_boundaries_region_tasks.json`、`pms_force_async_small.json`、`pms_password_mask_ui2.json`、`pms_combo_equivalence.json`、`pms_combo_positive.json`

### 5.5 边界逐项闭环裁决

| 原边界 | 裁决 | 证据/处理 |
|---|---|---|
| `getSaleAreaInfoByAreaType/pv1740` 参数未确认 | **已闭环** | 源码是筛选面板“区域”控件的真实调用；UI 选“一环区域”抓到 `{providerId:3364,warehouseId:"",areaTypeList:[1]}` → `40001`。`pms_boundaries_region_tasks.json` |
| `/operateSale/getDrugInfoByDrugCode/v483` 当前 host 404 | **不适用，已移出主链路** | 该接口只是共享 API 模块导出别名 `Nx`，本页 chunk 与抓包无调用点；不纳入出库统计 PRO 契约。 |
| 当前导出任务均 `fileStatus=0` | **契约已闭环，终态按轮询确定** | 实测提交时 `estimateTime` 约 3 天后，但它只是服务端队列预估，不是固定完成时间。应持续轮询 `task/pv583`，以 `fileStatus=1 && url` 为完成条件，可能提前完成。生产 `Cu()` 恒 false，前端阈值覆盖不可用；异步提交、任务列表、进行中密码报错均实测。 |
| 终态密码/下载/解密用共享 `type=58` 样本 | **已闭环** | 共享任务中心机制与出库统计相同；已完成任务真实 API 密码、zip 下载、内层 Office 解密、xlsx 校验均通过。`pms_export_password_decrypt_final.json`、`pms_async_inner_decrypt_final.json` |
| 30 秒打码仅源码 | **已闭环** | 真实 UI 点击“查看”后显示 32 位密码，31 秒后变为 `********`；密码 API 与 `updatePasswordNum` 真实调用，任务列表响应用于显示已完成任务。`pms_password_mask_ui2.json` |
| 未穷举筛选笛卡尔积 | **不需要穷举，已按等价类闭环** | 覆盖：多值 IN、BT 日期、单选、分页、排序、快捷筛选、明细专属字段、同步导出；代表组合查询返回 2529 条/100 条每页第 2 页，导出返回下载 URL。组合请求 7 组均 `40001`。`pms_combo_equivalence.json`、`pms_combo_positive.json` |

结论：本页 API/契约范围内的必要边界均已闭环或判定不适用。异步大数据的实际完成时间必须按任务列表轮询确定，`estimateTime` 仅作队列预估，可能提前完成；该时间属于后端运行状态，不影响接口契约。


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

