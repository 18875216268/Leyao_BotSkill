# pms_h 调价域（商品调价 · 调价记录 · 调价审核）

> 本文件是 `pms_h商品调价/` **文件夹级总说明与路由指引**，统辖同目录平铺的三份契约（h1 发起 / h2 记录 / i1 审核），不是某一册的专属板块。

## 1. 基本信息

| 项 | 内容 |
|---|---|
| **适用权限** | **仅自营账号可用（强权限边界）**：pms 商品调价只对**自营账号**开放；摇钱树、SCM 等非自营账号**不适用本板**，其编辑由使用者自行处理，本技能不代操作。凭证 `auth/pms_0登录器.py` 注入；入口/弹窗由 Vuex `buttonModule` 控制（`price_adjust_btn`/`fr_adjust_btn`），非自营/无权限账号连入口都不渲染 |
| **板块结构** | 3 份契约平铺：`pms_h1商品调价.md`（发起侧）、`pms_h2调价记录.md`（记录侧：全公司日志/导出17列）、`pms_h3调价审核.md`（审批侧：待审/通过拒绝/备注/图片）。本 main.md 是调价域文件夹级总说明与指引，非某一份契约的专属板块 |
| **执行器结构** | `scripts/pms_h商品调价/` 下平铺三份：`pms_h1商品调价执行器.py`（38 action）+ `pms_h2调价记录执行器.py`（3 只读 action）+ `pms_h3调价审核执行器.py`（13 action，3 写须授权）；按 §2 问法分工区分 |
| **响应码** | `code=40001` = 成功，不是错误；`40003` 缺参数、`40004` 参数值非法、`40063` 命中规则、`52002` 功能禁用 |

## 2. 什么情况下使用

**三册分工（调价域）**：`pms_h1商品调价`（发起侧：改价格/批量调价/商品调价页弹窗）、`pms_h2调价记录`（本目录第二册：全公司调价日志查询与导出）、`pms_h3调价审核`（审批侧：待审调价/通过拒绝）。三册档位均动态下发、仅自营账号可用。

**业务本质**：在 PMS「销售管理→商品调价」页，对已上架/必须处理的活动商品做价格调整、批量调价、备注、审批查看与导出。核心是**多档位价格**，档位由后端动态下发，不同账号/活动档位不同，禁止硬编码档位名。

| 信号 | 典型问法 | 用哪个 action |
|---|---|---|
| 商品列表/待处理 | "查调价商品/必须处理列表" | `productList` / `onSaleProductList` / `wholesaleDrugList` |
| 批量调价（写） | "批量调价模板/上传活动价格" | `uploadFastAdjustPrice`（预览）→ `fastAdjustPriceUploadConfirm`（落库），须授权 |
| 备注（写） | "改活动备注/活动备注模板" | `editWholesaleNote` / `editWholesaleNoteMulti`（须授权） |
| 调价（写） | "商品调价/改价格/直接调价" | `updatePrice`（须授权，按红线） |
| 快速调价（写） | "快速调价/一键调价" | `fastAdjustPriceBatch`（须授权） |
| 档位价格 | "各档位价格/改单体价/六档价格" | `wholesaleDrugPrice` / `priceTypeList` |
| 调价记录页（全公司日志） | "全公司调价日志/调价记录列表/导出调价记录/调价记录导出字段/按活动ID查调价记录/查某操作人的调价记录" | **走 `pms_h2调价记录` 执行器**：`priceAdjustLogList` / `priceAdjustLogExport`；活动ID用 `wholesaleDrugId` |
| 价格走势（商品调价页弹窗） | "价格走势/某商品价格轨迹" | 走 `pms_h1商品调价` 执行器：`priceAdjustLogChart` / `drugInfoByWholesaleId`（单商品上下文）|
| 调价记录（泛问） | "调价记录/看看调价历史" | 默认走 `pms_h2调价记录` 执行器（全公司日志页）|
| 审批/审核 | "查看审批/审批记录/待审批数量" | 顶部统计数 `dayAdjustPriceCount`；某活动审核计数 `auditCheckNotice`；审核单列表 `auditingWholesaleList`；审批详情 `checkWholesaleAudit`/`viewAuditItem` |
| 计数统计 | "待审批几个/顶部统计" | `dayAdjustPriceCount` / `productCount` / `wholesaleDrugCount` |
| 筛选选项 | "调价筛选选项" | `wholesaleDrugCondList` / `userAreaGroup` |
| 商品详情 | "商品调价详情/定价建议" | `queryNewDrug` / `fastAdjustPriceList` |
| 平台数据 | "平台数据/TOP数据" | `lineChartData` / `topData` / `marketOverallData` / `saleStoreNumberChart`（销售店铺数图表）/ `platformDataTimes`（每日剩余次数）/ `drugRecommendIndex` |
| 操作日志（写） | "记录调价日志" | `saveFastDwrLog` |
| 导出/模板 | "下载调价模板/导出已上架" | 走 `pms_h1商品调价` 执行器：`exportDrugProductList` / `wholesaleDrugExport` / `exportOnSaleProductList` / `priceTemplateExport` / `noteTemplateExport`；「导出调价记录」走 `pms_h2调价记录` 执行器的 `priceAdjustLogExport` |

## 3. 什么情况下不能使用

| ❌ 本板块不适用 | 原因 |
|---|---|
| 商品主数据/基础信息（上架资料、商品档案） | 那是 `pms_e商品管理`；本板只管价格调整流程 |
| 促销活动投流/费用池/优惠券统计 | 那是 `pms_cTMS`（TMS 流量线），不同页面 |
| 促销活动本身（一口价/特价活动查询上下架） | 那是 `pms_d销售管理` 的 `pms_d3商品活动管理`；本板是对已上架活动**调价** |
| SCM 商家后台商品/订单/客户 | 那是 `scm_*` 系列，系统不同 |
| 非自营账号（摇钱树/SCM 等）调用本板调价 | **仅自营账号可用**：摇钱树、SCM 等非自营账号无本板入口，其编辑由使用者自行处理，本技能不代操作 |
| 首推调价/首推批量调价 | 用户红线禁区，本契约不提供该 action，禁止代操作 |
| 把 `40001` 当错误、把档位编码写死 | 40001 是成功码；档位编码三套体系并存，必须按接口动态取（见契约 §4） |
| 写操作不授权 / 改非指定活动 | 全部写 action 须显式 `--confirm-write`、先留原值、写后复验；只动用户指定活动 |
| 把 `confirm 受理` 当 `已落库` | hasPriceAudit=1 时调价进审批队列，价格要放行后才生效（见契约 §8） |
| 硬编码账号/providerId/活动id | 登录器动态注入；测试活动由用户指定 |

## 4. 业务名词解释

> 分两层：①核心名词（必懂）②主题词典。全量字段与参数在契约 `pms_h1商品调价.md`。

### 4.1 核心名词（必懂，取错就错）

| 名词 | 业务含义 / 口径边界 |
|---|---|
| **活动（wholesaleId）** | 调价对象是一个"活动"（一口价/批购包邮等），不是商品本身；同一商品可有多个活动，各有独立价格 |
| **档位（priceType）** | 价格按客户类型分档：连锁/单体/偏远省份/省内/周边省份/KA 等；档位由后端动态下发，编码三套体系并存（见契约 §4.1）|
| **hasPriceAudit / isAuditing** | `hasPriceAudit=1` 表示活动调价需审批；`isAuditing=1` 表示某档位处于审核锁，前端锁定不可改 |
| **定价建议** | 上限/下限/热销价/合理定价；超上下限必须填备注，前端红框提示 |
| **tabCode** | 必须处理(新)=must_deal_new、快速调价=quick_adjust、已上架=on_sale、已下架=off_sale、已结束=already_over |
| **确认与落库** | `uploadFastAdjustPrice` 上传文件解析、只生成预览（不改价格，但执行器按写操作要求 `--confirm-write`）；`fastAdjustPriceUploadConfirm` 才落库；`40001 本次处理N条` = 受理，非立即生效 |
| **40001 / buildTime** | 40001=成功码（非错误）；buildTime 是 PMS 公共时间参数，对象 body 由执行器注入（顶层数组 body 例外，见契约 §1.2）|

### 4.2 主题词典（查询与写操作族）

| 词族 | 区别要点 |
|---|---|
| **列表族** | pms-main 三端点用 `pageNum/pageSize`；api/channel 的 wholesaleDrugList 用 `page/pageSize`，两套不可混 |
| **档位族** | v508（修改价格弹窗，key=unit_price*/chain_price）、v350（调价记录下拉，type 含 9）、v1540（快速调价抽屉，type -2/-1/1/2/7/8）——三套并存，勿套用 |
| **审核族** | 查询侧有 list(`auditingWholesaleList`)/view(`checkWholesaleAudit`/`viewAuditItem`)/计数(`auditCheckNotice`)；源码审核操作族仅 list/export/view 三类，**无撤销/作废/驳回 API**；审核单只能由有权限账号放行 |
| **导出族** | download 类走浏览器下载流，用 `page.on('download')` 捕获；form submit 会导航不触发 |
| **写族** | 直接调价/快速调价/批量上传确认/备注/日志，全部需授权 + 留回滚 + 写后复验 |

## 5. 未解答疑问（引导出口）

**什么情况才查**：
- 某 action 的精确字段/枚举/请求体、档位三套编码对照、批量上传两阶段 body → 查 `pms_h1商品调价.md`
- 平台数据限流规则、审核锁判定 → 契约 §7/§8
- 需要权威业务定义（调价制度/SOP）→ 查**乐药云智库**（`ly_b云智库/` 的 `search`）

**护栏**：查文档是为理解口径，不是跳过核验——写操作须授权+留原值+复验；`40001` 是成功码；档位按接口动态取不写死；确认受理不等于落库；查不到就如实说"未找到定义"，不凭字段名猜语义。
