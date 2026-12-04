# 摇钱树活动管理 · 各活动类型全量参数表

**本文档解决的问题**：查某个活动类型的字段——上架/编辑/复制时哪些字段必须传、哪些可以改、哪些不能碰，以及每类活动的校验规则和控件禁用条件。

| 你能做什么 | 章节 |
|---|---|
| 查一口价（`wholesaleType=1`）字段 | §一口价 |
| 查批购包邮（`wholesaleType=8`）字段 | §批购包邮 |
| 查特价（`wholesaleType=4`）字段 | §特价 |
| 查普通拼团（`wholesaleType=7`）字段 | §普通拼团 |
| 提交被拒（40003/40004/40042）时查校验规则 | 各章「校验逻辑」 |

**列的口径**：
- `编辑必须传/编辑可改` = 编辑当前类型活动时；`复制必须传/复制可改` = 从源活动复制为当前类型时；`新上架必须传/新上架可改` = 新品上架为当前类型时。
- **必须传** = 能创建成功活动的**最低参数集**——最终 payload 里必须携带的字段，不论来源是系统带出还是用户手填；缺失则无法创建活动（可能需要用户补填，也可能由系统自动带出，均算必须传）。
- **可改** = UI 前端用户能自己修改的**所有字段**——即所有可编辑控件，不论是否必填；系统带出且控件禁用/只读的字段为 `❌`。
- 两者是**不同维度**：`必须传✅可改❌` 表示 payload 必须携带但 UI 不允许手改（由系统带出）；`必须传❌可改✅` 表示可选但 UI 可改。
- `✅` 是 · `❌` 否 · `—` 不适用。拼团不能作为复制目标，复制列全 `❌`。

**动态字段说明**：价格档位字段名为 `unitPrice{priceType}`，档位编号（`priceType`）、中文名（`priceTypeName`）、发票标记（`haveInvoice`）由 `POST /scm-goods/wholesaleDrug/getPriceTypes` 返回——入参为公共参数即可（无业务入参）；前端按返回逐档拼接 `"unitPrice".concat(priceType)` 生成字段名与 label，档位值由用户按业务填写。本账号返回示例：`1`单体周边价 / `2`连锁周边价 / `3`单体偏远价 / `4`连锁偏远价 / `5`单体超偏远价等（与自营账号档位编号、中文名不同）。**禁止把档位编号与中文名当固定映射**，按接口返回逐档生成。服务端对不存在的档位键不报错（当作额外字段忽略），但价格不会落在正确档位上，须按接口返回拼接以保证业务正确。

**公共参数取值**（所有 SCM 接口 payload 都携带，由执行器 `执行器核心.py::send(system='scm')` 统一注入；协议层直接调用也按此取值）：

| 参数 | 取值来源 | 说明 |
|---|---|---|
| `token` | cookie `ysbang_adminToken`（登录态凭证） | 与登录 cookie 值完全一致 |
| `platform` | 固定 `scm-admin` | — |
| `version` | 固定 `1.0.3` | 前端版本号 |
| `ua` | 浏览器 User-Agent | 执行器取 credential 的 `headers.user-agent` |
| `lastBuildTime` | 前端构建时间，格式 `YYYY-MM-DD HH:MM` | UI 带构建时间；协议层重放用当前时间即可，服务端不校验精确值 |
| `ex` | 页面上下文标识 | 一口价 `fixedPriceShelf` / 特价 `OnShelfSpecialPrice` / 搜索 `searchDrugShelf` 等；随接口上下文变化 |

## 一口价（`wholesaleType=1`）

接口 `POST /scm-goods/wholesaleDrug/addWholesale` · 复制 payload **105 字段** · 新建 payload **97 字段**

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `specification` | 规格 | str | `0.3g*8粒*2板` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unit` | 单位 | str | `盒` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugCode` | 商品编码 | str | `SP0311088-50` | `40004 商品编码不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `minAmount` | 采购起订量 / 起拼数量 | int | `20` | `40004 采购起订量必须大于或等于1` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `step` | 购买倍数 | int | `2` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugFactor` | 导单系数 | int | `1` | `40004 导单系数不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `appNameType` | app名称展示方式 | int | `3` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice` | 单体省内价 / 成团单价 | float | `5.51` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cunitPrice` | 供乐药价(单体) | int | `5` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cchainPrice` | 供乐药价(连锁) | int | `5` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `autoSyncPrice` | 自动同步价格 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `chainPrice` | 连锁省内价 | float | `5.51` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `stockAvailable` | 活动库存 | int | `200` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `deliveryProviderId` | 配送商id | int | `3364` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `areaGroupId` | 业务商圈 | int | `8161` | `40004 商圈id不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `storetypeGpId` | 供货对象 | int | `122688` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `startdate` | 活动开始时间(提交) | str | `2026-11-27 10:08:52` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `enddate` | 活动结束时间(提交) | str | `2028-01-01 23:59:59` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `descExt` | 商品活动说明 | str | `整页编辑测试` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `recommendedPrice` | 建议零售价 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `midPack` | 中包装数 | str | `10` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `wholePack` | 整包装数 | str | `200` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `validDate` | 有效期至 | str | `2028-01-31` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `prodDate` | 生产日期 | str | `2026-02-26` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `batchId` | 批号 | str | `20260206` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `order` | 排序 | int | `1000000` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `isTop` | 推荐到橱窗 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `topOrder` | 橱窗排序 | int | `127` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `canOpenSpecialTicket` | 可开特殊发票 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `deliverAlone` | 开单组合 | int | `0` | `40004 开单组合不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `promotionType` | — | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tagList` | 优惠标签 | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `joinScan` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `customerType` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `isRestrict` | 是否控销 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `maxAmountPerStore` | 单店上限数量 | str | `90` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `ifLimit` | 单店限购开关 | int | `0` | — | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `1` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `calculateBeginDate` | 上限启用时间 | int | `1795622400` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logo` | 主图 | str | `https://img.ysbang.cn/data/i` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logoAudit` | — | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertReplacePic1` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `picUrlList` | 详情图 | list | `[]` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `picsAudit` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `showDetail` | 商品图文展示 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `checkExist` | 查重开关 | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `docs` | 资质文档 | list | `[]` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `commissonType` | — | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tcmCommonName` | — | str | `布洛芬缓释胶囊` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCnName` | — | str | `小铂生物 布洛芬缓释胶囊` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmFactoryName` | — | str | `湖北荆江源制药股份有限公司` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmFactoryId(厂家id)` | — | int | `2672` | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `tcmProdPlace` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmSpecification` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmGrade` | — | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmKind` | — | str | `布洛芬` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unitAmt` | 单位数量 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `munit` | 最小单位 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `tcmPack` | — | str | `0.3g*8粒*2板` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliverType` | 配送方式 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `warehouseCode` | 发货仓编码 | int | `11501` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `strictPrice` | 严格价格 | null | `null` | — | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmAreaType` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmType` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `agreeRiskyFlag` | 风险确认 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isTraceCode` | — | int | `-1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `manualSyncTraceCode` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `changeTraceCode` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `traceCodePicInfos` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `syncSameWs` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `hasBarcode` | — | int | `-1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `barcode` | 条形码 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `auditPicUrl` | 审核图 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `imgUrlBarcode` | — | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmExeStandardId(执行标准id)` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `tcmSpecificationId(规格id)` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `tcmMassNum` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmMassUnit` | — | str | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `approval` | 批准文号 | str | `国药准字H20249479` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unitPrice1` | 价格档位1 | float | `5.54` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice2` | 价格档位2 | float | `5.54` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice3` | 价格档位3 | float | `5.59` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice4` | 价格档位4 | float | `5.59` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice5` | 价格档位5 | float | `5.65` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice6` | 价格档位6 | float | `5.65` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `autoSyncStock` | 自动同步库存 | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson1Amt1` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson2Amt1` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson2Amt2` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson3Amt1` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson3Amt2` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson3Amt3` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `wholesaleId` | 活动id | int | `1476319466` | `40004 活动id不能为空`（部分接口） | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `copyId` | 复制开关 | int | `1` | — | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `isTcm` | 是否中药 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `mode` | 提交模式 | str | `copy` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `wholesaleType` | 活动类型 | int | `1` | `40004 活动类型不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `id` | 活动id(源) | int | `1476319466` | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `drugId` | 商品id | int | `4867818` | `40003 商品ID不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `saleType` | — | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `oldData` | — | str | `{"specification":"0.3g*8粒*2板` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `recType` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `recomendPrice` | 建议零售价(拼写) | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `timeLimitsOn` | 限时开关 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |


### 校验逻辑（一口价）

> 来源：`results/source/deep_rules.md`（`CommonGoodOnShelf-de6fd71e.js` 逐字提取，带字节偏移）。
> 特价(4) 共用本组件（`SpecialPriceOnShelf` 仅设 `wholesaleType=SPECIAL_PRICE` 后渲染本组件）。

**前端必填规则**（`name` + `rules`，未列=未列出必填）：

| 字段 | 必填 | 提示 / 校验 |
|---|---|---|
| `specification` | ✅ | 请填写规格/包装 |
| `unit` | ✅ | 请选择最小发货单位/整包装单位 |
| `appNameType` | ✅ | 请选择 APP 显示名称（validator） |
| `provDrugCode` | ✅ | 商品编码不能为空 |
| `provDrugFactor` | 条件（现金牛商家） | 请填写导单系数 |
| `cunitPrice`/`cchainPrice` | ✅ | 请填写供乐药价；validator：>0 |
| `unitPrice` | ✅ | 请填写单体采购价 + 价格区间校验 |
| `minAmount` | ✅ | validator：非空 + 必须是 `step` 整数倍，否则报"采购起订量必须是购买倍数的整数倍" |
| `step` | ✅ | 请填写每次点击加购盒数 |
| `maxAmount` | ✅ | 请填写（"不限"勾选时自动置 999999） |
| `maxAmountPerStore` | 条件（`!不限`） | 请填写 + 数字 + ≥`minAmount` + 是 `step` 整数倍，否则报对应文案 |
| `restrictGroupId` | 条件（控销时） | 请选择 |
| `startdate`/`enddate` | ✅ | 请输入上架/下架时间 |
| `validDate` | 条件 | 请填写正确格式的日期 |
| `warehouseCode` | 数字格式 | 请填写数字 |

**控件可改条件（`disabled`）**：

| 字段 | 不可改条件 |
|---|---|
| `stockAvailable` 活动库存 | 同步库存开启（`autoSyncStock=1`）→ 禁用输入 |
| `unitPrice`/`chainPrice`/档位价 | 补贴中 / 编辑态价格只读 / 中药，任一命中禁用 |
| `provDrugFactor` 导单系数 | 现金牛商家禁用 |
| `deliveryProviderId` 配送商 | 编辑态禁用 |
| `warehouseCode` 发货仓 | **编辑态禁用** |
| `maxAmountPerStore` | "不限"勾选 / 补贴中 / 编辑态，任一命中禁用 |
| `startdate`/`enddate` | 补贴中禁用 |
| `appNameType` 前缀输入 | `appNameType !== ADD_FIXED_PREFIX` 时禁用 |

**三种模式差异**：`add` 时 `autoSyncPrice=1`（中药=0）；`edit` 才回填价格、显示"价格调整"区、显示只读 APP 名称；`add/copy` 才显示 `maxAmount`「不限」开关；`copy` 时 `customerType=ALL`。

**服务端费率锁（`40042`）**：改价提交触发"价格费率可能发生变化"，前端处理是 `location.reload()` 重读费率后由用户重试。这是服务端会话级费率快照，自动化无法绕过；任意改价（含 9999/500/200/100/50）均触发，原样提交成功。

## 批购包邮（`wholesaleType=8`）

接口 **`POST /scm-goods/freeShipping/addWholesale`**（与一口价不同）· 复制 payload **69 字段** · **无 `mode` / `checkExist` / `copyId`**

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `copyId` | 复制开关 | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `drugId` | 商品id | int | `4867818` | `40003 商品ID不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `wholesaleId` | 活动id | int | `1476782642` | `40004 活动id不能为空`（部分接口） | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `saleType` | — | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `showDetail` | 商品图文展示 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `approvalCheckNote` | 批文校验备注 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unit` | 单位 | str | `盒` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `appNameType` | app名称展示方式 | int | `1` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `dnPrefix` | 配送单前缀 | str | `【常温运输】` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `dnSuffix` | 配送单后缀 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `foodProdType` | 食品类型 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `provDrugCode` | 商品编码 | str | `SP0311088-50` | `40004 商品编码不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugFactor` | 导单系数 | int | `1` | `40004 导单系数不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliverAlone` | 开单组合 | int | `1` | `40004 开单组合不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `appNameAttrs` | app名称属性 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `oldPrice` | 原价 | str | `10` | — | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cunitPrice` | 供乐药价(单体) | float | `8.07` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice` | 单体省内价 / 成团单价 | float | `8.82` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `minAmount` | 采购起订量 / 起拼数量 | int | `20` | `40004 采购起订量必须大于或等于1` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `step` | 购买倍数 | int | `2` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `stockAvailable` | 活动库存 | int | `200` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `manualSyncStock` | 是否同步库存 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `validDate` | 有效期至 | str | `2028-01-31` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `maxAmountPerStore` | 单店上限数量 | int | `32` | — | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `ifLimit` | 单店限购开关 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `4` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `calculateBeginDate` | 上限启用时间 | str | `2026-11-27` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `commissonType` | — | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `startdate` | 活动开始时间(提交) | str | `2026-11-27 10:11:03` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `enddate` | 活动结束时间(提交) | str | `2036-11-27 23:59:59` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `preSaleType` | 预售类型 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliverTime` | 送达时间 | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `deliveryProviderId` | 配送商id | int | `3364` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `warehouseCode` | 发货仓编码 | int | `11501` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `customerType` | — | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `virtualType` | 虚拟类型 | int | `1` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isRestrict` | 是否控销 | int | `2` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `restrictGroupId` | 控销组id | int | `136239` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `areaGroupId` | 业务商圈 | int | `71571838` | `40004 商圈id不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `storetypeGpId` | 供货对象 | int | `122688` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tagList` | 优惠标签 | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `joinScan` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `recType` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `prodDate` | 生产日期 | str | `2026-02-26` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isTraceCode` | — | int | `-1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `manualSyncTraceCode` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `changeTraceCode` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `traceCodePicInfos` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `syncSameWs` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `isCopyRestrictGroup` | 复制控销组 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `descExt` | 商品活动说明 | str | `整页编辑测试` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `recommendedPrice` | 建议零售价 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `midPack` | 中包装数 | int | `10` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `wholePack` | 整包装数 | int | `200` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `batchId` | 批号 | str | `20260206` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logo` | 主图 | str | `https://img.ysbang.cn/data/i` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logoAudit` | — | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertReplacePic1` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `picsAudit` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `picUrlList` | 详情图 | list | `[]` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `promotionType` | — | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `order` | 排序 | int | `1000000` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isTop` | 推荐到橱窗 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `topOrder` | 橱窗排序 | int | `127` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `hasBarcode` | — | int | `2` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `barcode` | 条形码 | str | `6926167600324` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `imgUrlBarcode` | — | str | `` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `oldData` | — | str | `{"appNameType":3,"areaGroupI` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |


### 校验逻辑（批购包邮）

> 来源：`results/source/deep_rules.md`（`EditFS-bd8b9156.js` 逐字提取）。

**前端必填规则**：

| 字段 | 必填 | 提示 |
|---|---|---|
| `unit` | ✅ | 请选择 |
| `provDrugCode` | ✅ | 商品编码不能为空 |
| `deliverAlone` | ✅ | 开单组合 |
| `provDrugFactor` | 校验器（3位小数） | 正整数校验 |
| `maxAmountPerStore` | 条件（非"不限"） | 请填写正整数 |
| `minAmount` | ✅ | 请填写正整数（补贴中仅可改低） |
| `unitPrice` | ✅ | 数字校验：>0、最多两位小数（上限由服务端定） |

**控件可改条件**：配送商/发货仓在 `batchFsShelfDetail` 页强制只读、编辑态禁用；"不限"勾选 → `maxAmountPerStore` 禁用且改传 `required:false`；补贴中 → 起订量只能改低、阶梯价禁改。

**三种模式差异**：`mode=edit/add/copy` 由 URL query 决定；`batchFsShelfDetail` 页配送商/发货仓只读；批量报价单来源（`openArea===1` 例外）几乎全表禁用。

**服务端校验**：商圈不可含新疆/西藏（用 `70501991` 渝川）；`unitPrice` 非空；起限量必填；`minAmount × unitPrice ≥ 200`；`descExt` 含敏感词触发风控；改价同样触发 `40042` 费率锁。

## 特价不可用券（`wholesaleType=4`）

**字段名与示例值来自本类型活动详情的真实采集响应**；「传/可改」已用真实编辑提交（`addToGroupWs` 75 字段）佐证。

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `specification` | 规格 | str | `0.3g*8粒*2板` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `unit` | 单位 | str | `盒` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugCode` | 商品编码 | str | `SP0311088-50` | `40004 商品编码不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `minAmount` | 采购起订量 / 起拼数量 | int | `20` | `40004 采购起订量必须大于或等于1` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `step` | 购买倍数 | int | `4` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `provDrugFactor` | 导单系数 | float | `1.0` | `40004 导单系数不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `appNameType` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| `unitPrice` | 单体省内价 / 成团单价 | float | `8.82` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cunitPrice` | 供乐药价(单体) | float | `8.0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `cchainPrice` | 供乐药价(连锁) | float | `8.0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `autoSyncPrice` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `chainPrice` | 连锁省内价 | float | `8.82` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `stockAvailable` | 活动库存 | int | `200` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `deliveryProviderId` | 配送商id | int | `3364` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `areaGroupId` | 业务商圈 | int | `71684897` | `40004 商圈id不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `storetypeGpId` | 供货对象 | int | `122688` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `startdate` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| `enddate` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| `descExt` | 商品活动说明 | str | `整页编辑测试` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `recommendedPrice` | 建议零售价 | null | `null` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `midPack` | 中包装数 | int | `10` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `wholePack` | 整包装数 | int | `200` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `validDate` | 有效期至 | str | `2028-01-31` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `prodDate` | 生产日期 | str | `2026-02-26` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `batchId` | 批号 | str | `20260206` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `order` | 排序 | int | `1000000` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `isTop` | 推荐到橱窗 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `topOrder` | 橱窗排序 | int | `127` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `canOpenSpecialTicket` | 可开特殊发票 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `deliverAlone` | 开单组合 | int | `0` | `40004 开单组合不能为空` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `promotionType` | — | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tagList` | 优惠标签 | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `joinScan` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `customerType` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `isRestrict` | 是否控销 | int | `1` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `maxAmountPerStore` | 单店上限数量 | int | `80` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `ifLimit` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `calculatePeriod` | 上限刷新周期 | int | `4` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `calculateBeginDate` | 上限启用时间 | int | `1793462400` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logo` | 主图 | str | `https://img.ysbang.cn/data` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `logoAudit` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertReplacePic1` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `picUrlList` | 详情图 | null | `null` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `picsAudit` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `showDetail` | 商品图文展示 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `checkExist` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| `docs` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ |
| `commissonType` | — | null | `null` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `tcmCommonName` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmCnName` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmFactoryName` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmFactoryId(厂家id)` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmProdPlace` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmSpecification` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmGrade` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmKind` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `unitAmt` | 单位数量 | float | `0.0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `munit` | 最小单位 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `tcmPack` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `deliverType` | 配送方式 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| `warehouseCode` | 发货仓编码 | int | `11501` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `strictPrice` | 严格价格 | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `tcmAreaType` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmType` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `agreeRiskyFlag` | 风险确认 | int | `0` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `isTraceCode` | — | int | `-1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `manualSyncTraceCode` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `changeTraceCode` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `traceCodePicInfos` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `syncSameWs` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `hasBarcode` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `barcode` | 条形码 | str | `` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `auditPicUrl` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `imgUrlBarcode` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmExeStandardId(执行标准id)` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmSpecificationId(规格id)` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `tcmMassNum` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `tcmMassUnit` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `approval` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `unitPrice1` | 价格档位1 | float | `8.87` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice2` | 价格档位2 | float | `8.87` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice3` | 价格档位3 | float | `8.94` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice4` | 价格档位4 | float | `8.94` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice5` | 价格档位5 | float | `9.04` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `unitPrice6` | 价格档位6 | float | `9.04` | — | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `autoSyncStock` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `commisson1Amt1` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson2Amt1` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson2Amt2` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson3Amt1` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson3Amt2` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `commisson3Amt3` | — | null | `null` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `wholesaleId` | 活动id | int | `1476782642` | `40004 活动id不能为空`（部分接口） | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `copyId` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| `isTcm` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `mode` | 提交模式 | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `wholesaleType` | 活动类型 | int | `4` | `40004 活动类型不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `id` | 活动id(源) | int | `1476782642` | — | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| `drugId` | 商品id | int | `4867818` | `40003 商品ID不能为空` | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
| `saleType` | — | int | `1` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `oldData` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `recType` | — | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |
| `recomendPrice` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| `timeLimitsOn` | 限时开关 | int | `0` | — | ✅ | ❌ | ✅ | ❌ | ✅ | ❌ |


### 校验逻辑（特价）

> 特价(4) 完全继承一口价的 `CommonGoodOnShelf` 规则（`SpecialPriceOnShelf-5402c9f6.js` 仅设 `wholesaleType=SPECIAL_PRICE` 后渲染该组件）。
> 详见「一口价」章节的校验逻辑，**字段必填、控件可改条件、三种模式差异、费率锁全部相同**。
> 差异仅：提交时 `wholesaleType=4`（一口价为 1），接口同为 `POST /scm-goods/wholesaleDrug/addWholesale`。

## 普通拼团（`wholesaleType=7`）

**字段名与示例值来自本类型活动详情的真实采集响应**；「传/可改」已用真实编辑提交（`addToGroupWs` 75 字段）佐证。

| 字段参数 | 中文名称 | 类型 | 示例值 | 必填/缺报错 | 编辑必须传 | 编辑可改 | 复制必须传 | 复制可改 | 新上架必须传 | 新上架可改 |
|---|---|---|---|---|---|---|---|---|---|---|
| `specification` | 规格 | str | `0.3g*8粒*2板` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unit` | 单位 | str | `盒` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `provDrugCode` | 商品编码 | str | `SP0311088-50` | `40004 商品编码不能为空` | ✅ | ✅ | ❌ | ✅ | 暂不处理 | 暂不处理 |
| `minAmount` | 采购起订量 / 起拼数量 | int | `40` | `40004 采购起订量必须大于或等于1` | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `step` | 购买倍数 | int | `1` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `provDrugFactor` | 导单系数 | float | `1.0` | `40004 导单系数不能为空` | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `appNameType` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitPrice` | 单体省内价 / 成团单价 | float | `5.03` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `cunitPrice` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `cchainPrice` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `autoSyncPrice` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `chainPrice` | 连锁省内价 | float | `5.03` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `stockAvailable` | 活动库存 | int | `200` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `deliveryProviderId` | 配送商id | int | `3364` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `areaGroupId` | 业务商圈 | int | `70501991` | `40004 商圈id不能为空` | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `storetypeGpId` | 供货对象 | int | `137573` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `startdate` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `enddate` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `descExt` | 商品活动说明 | str | `` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `recommendedPrice` | 建议零售价 | float | `0.0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `midPack` | 中包装数 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `wholePack` | 整包装数 | int | `0` | — | ✅ | ✅ | ❌ | ✅ | 暂不处理 | 暂不处理 |
| `validDate` | 有效期至 | str | `2028-01-31` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `prodDate` | 生产日期 | str | `2026-02-26` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `batchId` | 批号 | str | `20260206` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `order` | 排序 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `isTop` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `topOrder` | 橱窗排序 | int | `0` | — | ✅ | ✅ | ❌ | ✅ | 暂不处理 | 暂不处理 |
| `canOpenSpecialTicket` | 可开特殊发票 | int | `0` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `deliverAlone` | 开单组合 | int | `0` | `40004 开单组合不能为空` | ✅ | ✅ | ❌ | ✅ | 暂不处理 | 暂不处理 |
| `promotionType` | — | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tagList` | 优惠标签 | null | `null` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `joinScan` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `customerType` | — | int | `0` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `isRestrict` | 是否控销 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `maxAmountPerStore` | 单店上限数量 | int | `99999` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `ifLimit` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `calculatePeriod` | 上限刷新周期 | int | `2` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `calculateBeginDate` | 上限启用时间 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `logo` | 主图 | str | `https://img.ysbang.cn/data` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `logoAudit` | — | null | `null` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmCertReplacePic1` | — | list | `[]` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmCertCurrentPicList` | — | list | `[]` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `picUrlList` | 详情图 | null | `null` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `picsAudit` | — | null | `null` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `showDetail` | 商品图文展示 | null | `null` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `checkExist` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `docs` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ✅ | 暂不处理 | 暂不处理 |
| `commissonType` | 非本类型字段 | — | — | — | ❌ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmCommonName` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmCnName` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmFactoryName` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmFactoryId(厂家id)` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmProdPlace` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmSpecification` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmGrade` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmKind` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitAmt` | 单位数量 | float | `0.0` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `munit` | 最小单位 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmPack` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `deliverType` | 配送方式 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `warehouseCode` | 发货仓编码 | int | `11501` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `strictPrice` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmAreaType` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmType` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `agreeRiskyFlag` | 风险确认 | int | `0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `isTraceCode` | — | int | `-1` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `manualSyncTraceCode` | — | int | `0` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `changeTraceCode` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `traceCodePicInfos` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `syncSameWs` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `hasBarcode` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `barcode` | 条形码 | str | `` | — | ✅ | ✅ | ❌ | ✅ | 暂不处理 | 暂不处理 |
| `auditPicUrl` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `imgUrlBarcode` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmExeStandardId(执行标准id)` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmSpecificationId(规格id)` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmMassNum` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `tcmMassUnit` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `approval` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitPrice1` | 价格档位1 | float | `0.0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitPrice2` | 价格档位2 | float | `0.0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitPrice3` | 价格档位3 | float | `0.0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitPrice4` | 价格档位4 | float | `0.0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitPrice5` | 价格档位5 | float | `0.0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `unitPrice6` | 价格档位6 | float | `0.0` | — | ✅ | ✅ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `autoSyncStock` | 自动同步库存 | null | `null` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `commisson1Amt1` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `commisson2Amt1` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `commisson2Amt2` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `commisson3Amt1` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `commisson3Amt2` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `commisson3Amt3` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `wholesaleId` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `copyId` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `isTcm` | 是否中药 | int | `0` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `mode` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `wholesaleType` | 活动类型 | int | `7` | `40004 活动类型不能为空` | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `id` | 活动id(源) | int | `1476966212` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `drugId` | 商品id | int | `4867818` | `40003 商品ID不能为空` | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `saleType` | — | int | `1` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `oldData` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `recType` | — | int | `0` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |
| `recomendPrice` | 非本类型字段 | — | — | — | ❌ | ❌ | ❌ | ❌ | 暂不处理 | ❌ |
| `timeLimitsOn` | 限时开关 | int | `0` | — | ✅ | ❌ | ❌ | ❌ | 暂不处理 | 暂不处理 |


### 校验逻辑（普通拼团）

> **复制相关全 ❌**：复制对话框 DialogCopy 只有 1/4/8/10 四个选项，没有拼团(7)；用一口价 payload 改 wholesaleType=7 提交报 40042，无法创建。

> 来源：`results/source/deep_rules.md`（`GroupEdit-32d266a0.js` 逐字提取）。

**前端必填规则**：

| 字段 | 必填 | 提示 |
|---|---|---|
| `unit` | ✅ | 请选择 |
| `appNameType` | ✅ | 选择 |
| `provDrugCode` | ✅ | 商品编码不能为空 |
| `beginDate`/`endDate` | ✅ | 拼团上架/下架时间（validator + 时间戳） |
| `deliverAlone` | ✅ | 请选择 |
| `deliverType` | ✅ | 请选择（进口物流，全局商家） |
| `areaGroupId`/`storetypeGpId` | ✅ | 请选择 |
| `virtualType` | ✅ | 请选择 |
| `restrictGroupId` | 条件（控销时） | 请选择 |
| `isShowLimit`/`calculateOrgDate` | ✅ | 请选择 |
| `unitPrice` | ✅ | 价格校验器 |
| `step`/`manualSyncStock`/`maxAmount` | ✅ | 请选择 / 请填写 |

**控件可改条件**：编辑态发货仓禁用；`minCnt{N}` 需 `canEditMinCnt` 才可改；编辑态+采集审核 → 价格/日期禁用；批量报价单来源几乎全表禁用（`openArea===1` 例外放开两个上限字段）。

**三种模式差异**：模式白名单 `["edit","add","copy","show"]`，默认 `edit`；copy 态未列出专门 disabled 分支。

