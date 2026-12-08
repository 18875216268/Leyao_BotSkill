# 批次宽表 API（仅自营）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 批次宽表 |
| 页面 URL | `https://pms.ysbang.cn/#/batch-management/batch-table` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/__module__/module/appversion/platform/timestamp` |
| CLI 执行命令 | `python scripts/pms_f批次管理/pms_f2批次宽表执行器.py --list-actions`（查 action）<br>`python scripts/pms_f批次管理/pms_f2批次宽表执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 批次宽表（pms_f批次管理）；完整参数与限制见下文各章节 |

**补充**

> **仅自营可用**。页面：`https://pms.ysbang.cn/#/batch-management/batch-table`。模块：`batch_table`。本板一次读全。
> **动态数据原则**：`providerId/userId/token/buildTime/warehouseId` 来自登录态；商品/渠道/厂家/负责人候选以远程字典接口返回为准；付款方式、子结算方式等实测值不是全局枚举。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 二级 | §2.1 | 主查询 |
| 二级 | §2.2 | 筛选控件 |
| 二级 | §2.3 | 字典与辅助接口 |
| 二级 | §2.4 | 表格列与下钻 |
| 一级 | §3 | 业务操作 |
| 一级 | §4 | 数据导出 |
| 二级 | §4.1 | 分支 |
| 二级 | §4.2 | 接口 |
| 二级 | §4.3 | 任务中心 |
| 一级 | §5 | 字段对照 |
| 二级 | §5.1 | 错误与限制 |
| 二级 | §5.2 | 响应字段分组 |
| 二级 | §5.3 | 字段口径 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |

## 2. 信息查询


### 2.1 主查询

`POST /pms_performace/web/batch-management/batch-width-table/pageQuery/pv29381`。

请求体模板：

```json
{
  "current":1,"size":10,
  "providerId":"<当前公司ID>","goodsId":"","drugIdStr":"","spuCode":"",
  "purInTimeStart":"<上月1日>","purInTimeEnd":"<今天>",
  "purInOrderTimeStart":"","purInOrderTimeEnd":"",
  "bizTypeList":[],"batchId":"","supplierId":"","businessFuzzy":0,
  "enterpriseCode":"","manufacturer":"","manufacturerFuzzy":0,
  "purOrderCode":"","combineNo":"","leyoCode":"","drugId":"",
  "purInContactorName":"","contactorName":"","opName":"",
  "payTypeList":[],"subCloseTypeList":[],"topRankType":"",
  "orderDetailType":[],"p8PerformanceTagList":[],"agreementStatus":-1,
  "archType":"<登录态架构类型>","userId":"<当前用户ID>",
  "token":"<token>","buildTime":"<buildTime>"
}
```

默认入库时间为上月 1 日到今天；时间选择器禁用未来日期。分页默认 `current=1/size=10`，可选 `5/10/50/100`。本页未发现列排序参数。

响应：`{total,size,current,pages,records[]}`。后端会对供应商名称、备注、价格等敏感字段返回 `******`。


##### 通用导出闭环（PMS 全板块共用）

本板块的导出复用 PMS 通用导出体系，三个接口固定：

| 用途 | 接口 | body |
|---|---|---|
| 导出任务列表 | `POST /datacenter_pms/web/exportinfo/listExportInfoByType/pv583` | `{current,size,type}`（`type` 必填，如 `1`） |
| 取导出文件密码 | `POST /datacenter_pms/web/exportinfo/selectExportPassword/pv583` | `{"id":<任务ID>}` |
| 密码查看次数 | `POST /datacenter_pms/web/exportinfo/updatePasswordNum/pv4860` | `{"id":<任务ID>}` |

> 实测：`task`（任务列表）不带参数可直接返回 `40001 请求成功`；`password`（取密码）缺 `id` 报 `42053 文件id不能为空`。
> 完整导出链路（提交→轮询→下载→解密）见 `pms_d销售管理/pms_d2促销毛利管理.md` §4（PMS 全板块共用导出闭环）。


### 2.2 筛选控件

| 控件 | 字段 | 默认/选项 | 来源 |
|---|---|---|---|
| 公司 | `providerId` | 登录态 | `newProviderList`，仅多公司时显示 |
| 商品信息 | `goodsId` | 远程 | `SearchGoods` |
| 一块ID | `drugIdStr` | 空 | 一块模式显示 |
| SPU编码 | `spuCode` | 远程 | `SearchSpuCode` |
| 批次号 | `batchId` | 文本 | — |
| 入库时间 | `purInTimeStart/End` | 上月1日～今天 | 禁未来 |
| 订单创建时间 | `purInOrderTimeStart/End` | 空 | 日期区间 |
| 业务类型 | `bizTypeList[]` | `[]` | `0普品/5集采/4控销/1首推` |
| 购进渠道 | `supplierId` | 远程 | `supplyOption` |
| 厂牌营销方 | `enterpriseCode` | 远程 | `SearchEnterprise` |
| 厂家 | `manufacturer/manufacturerFuzzy` | 空/0 | 自定义输入置 `fuzzy=1` |
| 采购单号/组合单号 | `purOrderCode/combineNo` | 文本 | `combineNo` maxlength=20 |
| 乐药编码/药师帮ID | `leyoCode/drugId` | 文本 | — |
| 三类负责人 | `purInContactorName/contactorName/opName` | 远程 | 公司联动 |
| 付款方式 | `payTypeList[]` | `[]` | 静态源码常量，实测含电汇/货到付款 |
| 子结算方式 | `subCloseTypeList[]` | `[]` | 静态源码常量，实测含月结/货到付款 |
| TOP排名 | `topRankType` | 空 | `0全部/1TOP2000/2非TOP2000` |
| 订单类型 | `orderDetailType[]` | `[]` | 静态枚举源码常量 |
| P8履约提醒 | `p8PerformanceTagList[]` | `[]` | `0无提醒/1返利协议不足/2保毛协议不足/3年返未达成` |
| 是否下单14天未录协议 | `agreementStatus` | -1 | `-1全部/1是/0否` |

公司变化清空负责人、渠道、厂家、商品、SPU。

### 2.3 字典与辅助接口

| 用途 | 接口 |
|---|---|
| 公司仓库 | `/datacenter_pms/web/search/providerWarehouseOption/pv9210` |
| 批次负责人 | `/datacenter_pms/web/search/userOptionCharger/pv540` |
| 运营负责人 | `/datacenter_pms/web/search/userOptionOpName/pv540` |
| 菜单访问日志（写） | `/datacenter_pms/web/system/serverLog/save/pv14301` |

### 2.4 表格列与下钻

11 列：商品信息、批次、采购订单、P8及合理P4、批次平均成本、批次返利、出库、毛利率、库存、负责人、补贴&首推费。

关键字段：`goodsCode/goodsName/goodsSpec/manufacturer/leyoCode/spuCode/drugId/batchId/supplierName/purInTime/clearTime/purOrderTime/bizTypeName/purOrderCode/payType/subCloseType/newRebateBasePrice/estP4Price/rationalP4/p1/avgP4/avgActualReceivedPrice/receivableAmount/actualAllocateAmount/notActualAllocateAmount/avgPriceOfOut/totalNumOfOut/totalTaxAmountOfOut/storeStock/purInNum/purRetNum/p8PerformanceTag/agreementStatus/combineNo/beCombine/beProtected/p1ProfitRate/p4ProfitRate/prprofitRate`。

“查看关联协议”跳转 `RebateStandingPageIndex`，携带 `providerId/goodsCode/goodsId/contractTimeStart/contractTimeEnd/supplierId/protocolStatus=[1,2,4]`。

## 3. 业务操作


| 操作 | 规则 |
|---|---|
| 搜索 | 重发 `pageQuery`，`current=1` |
| 重置 | 恢复默认入库时间（上月1日～今天） |
| 分页 | 写 `current/size`，实测 2/50 可用 |
| 查看关联协议 | 前端路由跳转，无独立接口 |
| 数据脱敏 | 后端对供应商、备注、价格返回 `******` |

本页无直接业务写接口；日志写入和异步导出任务创建属于系统写操作。

## 4. 数据导出


### 4.1 分支

```text
count = countQuery(与 pageQuery 同请求体)
threshold = window.MAX_ASYNC_EXPORT_COUNT || 5000
if count > threshold:
    exportListBigExcel/pv27270 创建异步任务
else:
    exportList/pv27270 直接下载
```

阈值源码默认 5000，生产环境是否改写未证实。

### 4.2 接口

| 场景 | 接口 |
|---|---|
| 计数 | `POST /pms_performace/web/batch-management/batch-width-table/countQuery/pv27270` |
| 同步导出 | `POST /pms_performace/web/batch-management/batch-width-table/exportList/pv27270` |
| 异步导出 | `POST /pms_performace/web/batch-management/batch-width-table/exportListBigExcel/pv27270` |

请求体与 `pageQuery` 完全相同。异步任务组件 `type=51`，添加任务实际由 `exportListBigExcel` 完成；同步下载 Blob 由 `Ay.download` 处理。

### 4.3 任务中心

公共接口：

- `POST /datacenter_pms/web/exportinfo/task/pv583`
- `POST /datacenter_pms/web/exportinfo/selectExportPassword/pv583`
- `POST /datacenter_pms/web/exportinfo/updatePasswordNum/pv4860`（写操作）

任务完成条件：`fileStatus=1 && url`。密码与下载 URL 是运行时数据，不硬编码。

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照


### 5.1 错误与限制

成功码 `40001`。`size` 上限 100；`combineNo` 最多 20 字；入库时间禁未来；默认异步阈值 5000；分页组件 `maxTotal=10000`（是否作用本表未证实）；无列排序参数。

### 5.2 响应字段分组

- 商品/批次：`providerId/providerName/goodsId/goodsCode/goodsName/goodsSpec/manufacturer/leyoCode/spuCode/drugId/drugIdStr/enterpriseName/enterpriseCode/batchId/supplierId/supplierName/purInTime/clearTime/purOrderTime/bizType/bizTypeName`。
- 订单/结算：`purOrderCode/payType/subCloseType/remark/combineNo/beCombine`；返利 `receivableAmount/actualAllocateAmount/notActualAllocateAmount`。
- P8/成本/毛利：`newRebateBasePrice/rebateBasePrice/estP4Price/rationalP4/p1/avgP4/avgActualReceivedPrice/p1ProfitRate/p4ProfitRate/prprofitRate/receiveGap/tempP8Price/cenP8Price/jcP8Price`。
- 出库/库存：`avgPriceOfOut/totalNumOfOut/totalTaxAmountOfOut/storeStock/purInNum/purRetNum`。
- 负责人/标签：`purInContactorName/contactorName/opName/p8PerformanceTag/p8PerformanceTagStr/agreementStatus/protectedProfit/beProtected`。

### 5.3 字段口径

- 供应商、备注、价格可能被后端脱敏为 `******`。
- `topRankType=""` 与 `0` 的语义差异未验证；不要等价替换。
- 付款方式/子结算方式完整枚举在 app 主包常量中，当前仅能确认运行时候选，以接口/UI 返回为准。
- 导出密码链路由公共任务中心提供，本页 `handleExport` 未直接调用密码接口。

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

