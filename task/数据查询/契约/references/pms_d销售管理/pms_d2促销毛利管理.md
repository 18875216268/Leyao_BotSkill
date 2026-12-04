# 促销毛利管理 API（销售管理）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 板块名称 | 促销毛利管理 |
| 页面 URL | `https://pms.ysbang.cn/#/sales-management/promotion-profit-monitor/list` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动读凭证并注入 `token/__module__/module/appversion/platform/timestamp` |
| CLI 执行命令 | `python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --list-actions`（查 action）<br>`python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 促销毛利管理（pms_d销售管理）；完整参数与限制见下文各章节 |

**补充**

> **仅自营可用**。数据来源：PMS 促销毛利页面。  
> 时间口径：`payTime`；单次跨度默认 ≤48h。业务口径、场景流程、排错原文见同目录 `pms_d板块知识库.md`（按需读，不首读）。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 二级 | §2.1 | 接口清单 |
| 二级 | §2.2 | 请求参数 |
| 二级 | §2.3 | 响应字段 |
| 一级 | §3 | 业务操作 |
| 二级 | §3.1 | 凭证与调用约定 |
| 二级 | §3.2 | 查询命令 |
| 一级 | §4 | 数据导出 |
| 二级 | §4.1 | 接口 |
| 二级 | §4.2 | 命令 |
| 二级 | §4.3 | 导出约束 |
| 二级 | §4.4 | 导出列 |
| 一级 | §5 | 字段对照 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |
| 二级 | §6.3 | 快速路由 |

## 2. 信息查询


### 2.1 接口清单

HTTP 方法：`POST`（由脚本封装）。

| 子命令 | path | 响应 / 产物 |
|---|---|---|
| `summary` | `/pms_operation/web/ysbOrder/orderGoods/pv1461` | `data: [...]` |
| `goods` | `/pms_operation/web/ysbOrder/orderGoodsDetail/pv1461` | `data.records` 分页 |
| `pageOrderDetail` | `/pms_operation/web/ysbOrder/pageOrderDetail/pv1461` | `data.records` 分页 |

粒度边界：汇总不能回答具体品种/客户/订单；品种只给客户数量不给客户身份；订单是最细粒度，同一 `djbh` 多品种不能压成一行。


##### 通用导出闭环（PMS 全板块共用）

本板块的导出复用 PMS 通用导出体系，三个接口固定：

| 用途 | 接口 | body |
|---|---|---|
| 导出任务列表 | `POST /datacenter_pms/web/exportinfo/listExportInfoByType/pv583` | `{current,size,type}`（`type` 必填，如 `1`） |
| 取导出文件密码 | `POST /datacenter_pms/web/exportinfo/selectExportPassword/pv583` | `{"id":<任务ID>}` |
| 密码查看次数 | `POST /datacenter_pms/web/exportinfo/updatePasswordNum/pv4860` | `{"id":<任务ID>}` |

> 实测：`task`（任务列表）不带参数可直接返回 `40001 请求成功`；`password`（取密码）缺 `id` 报 `42053 文件id不能为空`。
> 完整导出链路（提交→轮询→下载→解密）见 `pms_d板块知识库.md`。



> **导出（本页专用）**：`POST /pms_operation/web/ysbOrder/orderGoodsExport/pv1461`
> 导出订单商品明细；body 与列表查询同参（需支付时间区间，缺则 `42053 支付时间不能为空`）。
> 导出后走 PMS 通用导出闭环（任务列表 / 取密码，见上一节）。


### 2.2 请求参数

| API 参数 | 类型 / 取值 | 语义 | 必填 | 脚本参数 |
|---|---|---|---|---|
| `providerId` | int/string | 公司 | 必填 | `--provider-id` |
| `warehouseIds` | int[] | 发货仓；空=全部 | 可选 | `--warehouse-id`、`--all-warehouses` |
| `rangeDivideList` | int[]，升序 | 排名区间边界；默认 `[1,200,500,1000,2000]` | 可选 | `--range-divide` |
| `staffName` | string | 品种负责人完整名称 | 可选 | `--staff-name` |
| `djbh` | string | 筛选项同名，语义有歧义；响应中为药师帮订单号 | 可选 | `--djbh` |
| `goodsCode` | string | 商品编码或完整商品名，单值 | 可选 | `--goods-code` |
| `businessType` | int[] | 业务类型；空=全部 | 可选 | `--business-type` |
| `deliverTypesV1070` | int[] | 活动类型；空=全部 | 可选 | `--activity-type` |
| `clientType` | int[] | 客户类型；空=全部 | 可选 | `--client-type` |
| `payTimeStart` / `payTimeEnd` | `yyyy-MM-dd HH:mm:ss` | 支付时间；跨度≤48h | 成对必填 | `--start` / `--end` |
| `provinceName` / `cityName` | string[] | 省/市全称；空=全部 | 可选 | `--province` / `--city` |
| `operatorId` | int/string | 运营负责人；仅品种/订单 | 可选 | `--operator-id` / `--operator-name` |
| `autoOpFlags` | int[] | 自动化运营标签；仅订单 | 可选 | `--auto-op` |
| `beSuiXinGou` | `""`/`"1"`/`"0"` | 随心购；仅订单 | 可选 | `--sui-xin-gou` |
| `linkFlags` | int[] | 链接类型；仅订单 | 可选 | `--link-flag` |
| `wholesaleSpecialFlags` | int[] | 维价类型；仅订单 | 可选 | `--wholesale-special` |
| `current` / `size` | int | 明细分页；导出 size 固定 60000 | 查询可选 | `--page` / `--page-size` / `--all-pages` |

请求枚举：

- `businessType`：`0`普品、`1`首推、`3`摇钱树、`4`控销、`5`集采。
- `deliverTypesV1070`：`0`其他、`1`一口价、`2`特价、`3`拼团、`5`批购包邮、`6`连锁优选、`7`整件购。
- `clientType`：`0`零售单体、`1`第三终端、`2`连锁总部（批零一体）、`3`连锁加盟、`4`连锁总部（纯连锁）、`5`商业公司、`6`其他；本模块无“民营医院”独立项。
- `autoOpFlags`：`1`自动跟价、`2`自动调价、`3`自动运营、`4`手动运营、`5`临时手动运营。
- `linkFlags`：`0`无、`1`长期链接、`2`短期链接。
- `wholesaleSpecialFlags`：`0`无、`1`集团维价、`2`集采维价、`4`采购维价。
- 请求 `deliverTypesV1070` 与响应 `wholesaleType` 编码体系不同，不能互换；响应 `wholesaleSpecialFlag` 不能直接作为请求值。

### 2.3 响应字段

| 粒度 | 关键字段组 |
|---|---|
| 汇总 | `providerName/providerId/proStoreCnt30rankRange/rank/num/taxAmount/goodsNum/saleProportion/customerCount`；`p1*`、`p4*`、`p8*`、`rebateAmount`、`detailSubsidyPay`、`goodsDetailSubsidyPay`、`orderDetailSubsidyPay`、`feeTaxAmount` |
| 品种明细 | `goodsName/goodsSpec/manufacturer/drugId/goodsCode/productCode/proStoreCnt30rank/contactorErpName/opErpName/opName/num/taxAmount/price/realPrice/realTaxAmount/customerCount`；`p1*`/`p4*`/`p8*`/返利/补贴/费用字段 |
| 订单明细 | `djbh/payTime/wholesaleId/deliverType/warehouseName/customerCode/ysbCustomerId/drugstoreName/clientType/provinces/drugId/goodsName/goodsCode/productCode/num/taxAmount/taxPrice/realPrice/realTaxAmount`；`p1*`/`p4*`/`p8*`/返利/补贴/运营标签 |

空值、页面 `--` 必须如实保留；查询失败、空值、零值不得混淆。

## 3. 业务操作


### 3.1 凭证与调用约定

| 项 | 契约 |
|---|---|
| 凭证 | `--token` / `PMS_TOKEN` / `--state-file` 三选一 |
| 登录 | 本包不登录；先 `python auth/pms_0登录器.py --status` 获取 token |
| 默认状态文件 | 脚本默认 `~/.promo_profit_monitor/credential.json`，与登录器落点不同，必须显式传凭证 |
| 成功码 | JSON `code=="40001"` 为成功 |
| HTTP | HTTP >=400 直接报错 |
| `401` | Token 失效，重新提供凭证 |
| `42053` | 时间超限/日期格式/服务繁忙；缩到 48h 后有限重试（脚本内置 2 次退避，共 3 次尝试） |
| 网络 | SSL 用 `--insecure` 仅限受控环境；`ProxyError` 用 `--no-proxy` |

### 3.2 查询命令

```bash
python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --action orderGoods --set payTimeStart="2026-08-08 00:00:00" --set payTimeEnd="2026-08-08 23:59:59"
python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --action orderGoodsDetail --set payTimeStart="2026-08-08 00:00:00" --set payTimeEnd="2026-08-08 23:59:59"
python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --action pageOrderDetail --set payTimeStart="2026-08-08 00:00:00" --set payTimeEnd="2026-08-08 23:59:59"
```

关键参数：`--format json|csv`、`--all-pages`、`--page`、`--page-size`、`--split-days`、`--concurrency`、`--no-dedupe`。

## 4. 数据导出


### 4.1 接口

| 导出 | path | 机制 |
|---|---|---|
| 汇总导出 | `/pms_operation/web/ysbOrder/export/pv1461` | 同步 xlsx，无密码 |
| 品种导出 | `/pms_operation/web/ysbOrder/orderGoodsDetailExport/pv1461` | 同步 xlsx；`type=59` |
| 订单导出提交 | `/pms_operation/web/ysbOrder/exportBigOrderDetail/pv22110` | 异步加密 zip + Office；`type=58` |
| 品种行数估算 | `/pms_operation/web/ysbOrder/countOrderDetail/pv22110` | `type=59` |
| 任务列表 | `/datacenter_pms/web/exportinfo/task/pv583` | `type=58` 轮询 |
| 导出密码 | `/datacenter_pms/web/exportinfo/password/pv583` | 按任务 `id` 获取密码 |

### 4.2 命令

```bash
python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --action export --set payTimeStart="2026-08-08 00:00:00" --set payTimeEnd="2026-08-08 23:59:59" --out summary.xlsx
python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --action orderGoodsDetailExport --set payTimeStart="2026-08-08 00:00:00" --set payTimeEnd="2026-08-08 23:59:59" --out goods.xlsx
python scripts/pms_d销售管理/pms_d2促销毛利管理执行器.py --action exportBigOrderDetail --set payTimeStart="2026-08-08 00:00:00" --set payTimeEnd="2026-08-08 23:59:59" --out pageOrderDetail.xlsx
```

导出参数：`--output`、`--overwrite`、`--allow-long`、`--count-first`、`--poll-interval`、`--wait-timeout`、`--raw-zip PATH`。

### 4.3 导出约束

- 单次跨度默认 ≤48h；`--allow-long` 仅在确认服务端支持时使用。
- 同步导出 `size` 固定 `60000`；不是完整性证明。
- `--count-first` 先估算行数，超过 60000 停止并要求缩小/拆分。
- `lineUpNumber` 是共享队列排号，不是任务 ID；只按新增且唯一的 `id` 锁定任务。
- `fileStatus=1` 且有 URL 后才能取密码。
- 同一凭证订单导出任务必须串行；多个新增任务归属不唯一时报错。
- 同步 xlsx 必须以 `PK` 开头并通过 `openpyxl.load_workbook(..., read_only=True)`。
- 异步下载后 Zip 中恰有一个 `.xlsx`，用 `msoffcrypto-tool` 解密并验证后原子发布。
- 不输出 Token、凭证文件内容或导出密码；原始加密 Zip 仅在显式 `--raw-zip` 时保留。

### 4.4 导出列

| 导出 | 列数 | 关键字段组 |
|---|---:|---|
| 汇总 | 21 | 公司/排名、销售规模、P1/P4/P8、返利、补贴、首推费 |
| 品种 | 34 | 公司/负责人、商品身份、销售/实付、客户数、P1/P4/P8、返利、补贴费用 |
| 订单 | 48 | 公司/订单/活动/仓库、客户、商品与负责人、销售/实付、P1/P4/P8、返利、补贴、运营标签 |

导出不包含全部 JSON 字段；`wholesaleType`、`subsidyBillType`、`opFlag`、`linkFlag`、`districtName` 可能只在查询响应中出现。

#### 5.0 字段获取机制速查

**静态字段**（字段名固定，直接按名取）：
见 「5. 字段对照」。

**动态字段**（随账号/配置/页签变化）：
本文标注「**动态**」的字段项，需先调该行注明的字典/枚举接口取值后再用；
**不要硬编码**取值集合。

> 本速查只做索引，字段的完整含义与示例以正文各表为准。


## 5. 字段对照


| 约束 | 结论 |
|---|---|
| 订单去重 | 分页合并键实测 `(djbh, goodsCode, drugId)`，不是永久主键；同键但其它字段不同要保留并复核 |
| 平台订单数 | 按 `djbh` 去重，不要与订单行去重混用 |
| `djbh` | 请求筛选项与响应订单号同名，语义有歧义 |
| 编码不可混用 | 请求活动类型 ≠ 响应 `wholesaleType`；响应 `wholesaleSpecialFlag` 不可直接回传 |
| 能力边界 | 汇总不能下钻到品种/客户/订单；品种不能回答客户身份；订单不压行 |
| 不支持 | **应收边际利润不支持**，不得用 P1/P4/P8、实收或其它字段替代或推算 |
| 不支持 | 完整边际利润、严格RFM、购物篮、漏斗、库存周转、价格弹性、财务/履约对账 |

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


### 6.3 快速路由


| 用户意图 | 接口 / 脚本 | 粒度 |
|---|---|---|
| 整体/排名区间 | `orderGoods/pv1461`；`pms_d2促销毛利管理执行器.py --action orderGoods` | 一行=一个排名区间 |
| 品种明细/客户数 | `orderGoodsDetail/pv1461`；`pms_d2促销毛利管理执行器.py --action orderGoodsDetail` | 一行=一个品种聚合 |
| 客户/订单/品种行 | `pageOrderDetail/pv1461`；`pms_d2促销毛利管理执行器.py --action pageOrderDetail` | 一行=一个订单中的一个品种行 |
| 原始 Excel / 大批量 | `pms_d2促销毛利管理执行器.py --action export|orderGoodsDetailExport|exportBigOrderDetail` | 同步/异步导出 |
| 完整边际利润、应收边际利润、严格RFM、财务对账 | 不支持 | 转其它数据源 |
