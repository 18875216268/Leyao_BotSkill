# scm_a1 商品列表 · 新上架 · 摇钱树

**本文档解决的问题**：摇钱树账号一口价(1) / 特价(4) / 赠品(10) 三种活动的新上架流程——前置辅助查询、选中品种的标识、提交字段全集与限制，以及现金牛账号（isCashcow）特有的校验。

**范围**：仅 SCM 侧新上架（`mode=add`）。摇钱树账号当前赠品活动为 0，赠品部分只列接口与字段规则。批购包邮(8)/拼团(7) 见 `scmyqs_商品列表生命周期.md`。

| 你能做什么 | 章节 |
|---|---|
| 看新上架完整流程（哪步是查询、哪步是写） | §1 |
| 区分辅助查询与必需提交 | §2 |
| 知道如何选中品种（drugId vs 编码） | §3 |
| 查三类型提交字段全集与必填/可选 | §4 |
| 查现金牛账号特有校验 | §5 |
| 查字段格式与常见报错 | §6 / §7 |

## 0. 总路由

### 0.1 活动类型与接口

| 类型 | 值 | 接口 | 页面路由（新上架） |
|---|---|---|---|
| 一口价 | `1` | `POST /scm-goods/wholesaleDrug/addWholesale` | `fixed-price-shelf?drugId=<id>&saleType=1&mode=add&rootName=ReleaseNewProducts` |
| 特价（不可用券） | `4` | `POST /scm-goods/wholesaleDrug/addWholesale` | `on-shelf-special-price?drugId=<id>&saleType=1&mode=add&rootName=ReleaseNewProducts` |
| 赠品 | `10` | `POST /scm-goods/wholesaleDrug/addGiftWholesale` | `gift-shelf?drugId=<id>&saleType=1&mode=add&rootName=ReleaseNewProducts` |

> 三类型共用 `CommonGoodOnShelf` 组件，form rules 与校验函数相同；差异包括 `wholesaleType` 值、提交接口（1/4 → addWholesale，10 → addGiftWholesale）以及字段集（赠品无 `unitPrice`/`chainPrice`/`minAmount`、档位价为 null，但 `cunitPrice` 供乐药价必填，另有 `maxAmount`），详见 §4.1/§4.2。

## 1. 新上架完整流程

### 1.1 流程总表

| 步 | 页面/操作 | 接口 | 性质 |
|---|---|---|---|
| ① | 商品列表点「上架活动」 | 页面跳转 | 导航 |
| ② | 选类型卡片 | 无 | 前端导航 |
| ③ | 搜商品（名称+厂家 或 批准文号） | `POST /scm-goods/wholesaleDrug/searchDrugAct` | **辅助查询** |
| ③b | 点选商品 | `POST /scm-goods/wholesaleDrug/beforeOnShelfCheck` | **辅助查询**（上架前检查） |
| ④ | 弹窗「请确定上架商品」点「确认，下一步」 | 无写接口；触发一批 `getXxx` 取数 | 前端确认 + 取数 |
| ⑤ | 填表页 | 各 `getXxx` 预取字典 | **辅助查询** |
| ⑥ | 点「确认提交」 | **`addWholesale` / `addGiftWholesale`**（服务端内部先跑 `checkRecTypeAct`/`checkMerpProvDrugCode`/`zyFixPriceCheck` 校验，无需单独调） | **唯一写操作** |

> 只有第⑥步写库。③~⑤ 全是查询/取数，用于帮用户选对商品、填对表单；已有准确商品信息和完整字段时可直接调⑥。

### 1.2 辅助查询触发方式

| 查询方式 | 参数 | 前置 |
|---|---|---|
| 名称 + 厂家 | `cnName` + `factory` | 名称卡片默认激活 |
| 批准文号 | `approval` | **必须先点「搜索商品的 批准文号」卡片激活**，否则搜索按钮 disabled |

两者都走 `searchDrugAct`，`ex=searchDrugShelf`。

### 1.3 选商品与确认的参数传递

- 点商品卡片：触发 `beforeOnShelfCheck`（查询类），不写库。
- 点「确认，下一步」：前端跳转填表页（URL 带 `drugId`），触发约 25 个 `getXxx` 取数，不写库。
- 提交时 `drugId` 显式覆盖表单值。

## 2. 辅助查询 vs 必需提交

| 类别 | 接口/字段 | 是否必需 |
|---|---|---|
| 辅助查询 | `searchDrugAct` / `beforeOnShelfCheck` / `getXxx` | 否 |
| 提交前校验 | `checkRecTypeAct` / `checkMerpProvDrugCode` / `zyFixPriceCheck` | 提交接口内部触发 |
| **必需提交** | `addWholesale` / `addGiftWholesale` | **是** |

## 3. 选中品种的标识

| 层 | 标识 | 说明 |
|---|---|---|
| 前端选品 | `drugId` | 从候选选中商品，提交时显式覆盖表单值 |
| 服务端品种识别 | `provDrugCode` | 服务端按编码做一致性校验（`checkMerpProvDrugCode`）、价格/控销规则判定 |

- 两字段都必填且必须配套。
- 换 drugId 不换编码 → 报「商品编码不匹配，请核查」（服务端编码一致性硬校验，本账号特有）。
- 换商品必须换整套商品字段（编码、批准文号、名称、规格、logo、价格组、商圈、供货对象等约 36 个字段）。

## 4. 提交字段全集

### 4.1 字段数量与类型差异

| 类型 | 字段数 | 接口 |
|---|---|---|
| 一口价(1) | 103（含 6 个公共参数） | addWholesale |
| 特价(4) | 101（含 6 个公共参数） | addWholesale |
| 赠品(10) | 99（含 6 个公共参数） | addGiftWholesale |

> 字段数口径：103/101/99 含 6 个公共参数（`token`/`platform`/`version`/`ua`/`lastBuildTime`/`ex`）；去掉后业务字段为 97/95/93。字段清单见参数表对应章节。两个口径不矛盾。

> 新上架 payload 为 `mode=add`、`wholesaleId`/`copyId` 为空。复制页 payload（112字段）含额外 9 个复制字段，不要混用。

| 字段 | 一口价(1) | 特价(4) | 赠品(10) |
|---|---|---|---|
| `linkFlag` / `operationFlag` | 有 | 无 | 无 |
| `chainPrice` / `unitPrice` / `minAmount` | 有 | 有 | 无 |
| `maxAmount` | 无 | 无 | 有 |
| 价格字段值 | 有值 | 有值 | 档位价 null |
| APP 名称前缀 | — | — | 【赠品】 |

### 4.2 字段清单与必填（见参数表）

**字段级信息统一在 `scmyqs_商品列表_参数表.md` 对应活动类型章节查询**：

| 类型 | 查哪里 |
|---|---|
| 一口价(1) | 参数表 §一口价（`wholesaleType=1`） |
| 特价(4) | 参数表 §特价（`wholesaleType=4`） |
| 赠品(10) | 参数表无赠品章节（本账号赠品活动 0），赠品字段集见 §4.1 类型差异表 |

各章表格的 `新上架必须传` / `新上架可改` 两列即字段级口径：
- `必须传` = 创建成功活动的最低参数集（payload 必带，含系统带出字段）
- `可改` = UI 用户能改的所有字段（含必填和选填）

> 字段名注意：`recomendPrice`（无 d）与 `recommendedPrice`（有 d）是两个不同字段，不要合并。

**字段取值来源**：
- 商品相关（`drugId` / `provDrugCode` / `approval` / `specification` / `logo` 等）：由选中商品决定，从 `getWholesale(mode=add, drugId)` 回填。
- 字典类（`areaGroupId` / `storetypeGpId` / `warehouseCode` / `deliverAlone` 等）：从 `getAreaGroupDropList` / `getStoreTypeGroup` / `getWarehouseList` / `getDeliverAlones` 预取。
- 价格与数量：用户填写，按参数表对应章节的「校验逻辑」及本册 §6 约束；现金牛账号导单系数由系统带出（禁用编辑）。
- 公共参数（`token`/`platform`/`version`/`ua`/`lastBuildTime`/`ex`）：取值来源见 `scmyqs_商品列表_参数表.md` 文首「公共参数取值」表（`token` = cookie `ysbang_adminToken`；`platform`=`scm-admin`；`version`=`1.0.3`；`ua`=浏览器 UA；`lastBuildTime`=构建时间/当前时间；`ex`=页面上下文）。档位价动态拼接见同表「动态字段说明」（`getPriceTypes` 返回 `priceType`，字段名=`unitPrice`+`priceType`；本账号档位与自营不同）。
- 其余字段多数有默认值，原样沿用模板即可。

## 5. 现金牛（isCashcow）特有校验

> 摇钱树账号为现金牛账号，以下校验会在提交时触发。

### 5.1 直接拦截/提示提交的校验

| # | 校验 | 行为 |
|---|---|---|
| 1 | 负利润确认 `Ut()` | 取 `unitPrice9`（最新批次进货价）×0.95，若高于供乐药价 → 弹「可能产生负利润，确定调整价格吗？」 |
| 2 | 导单系数条件必填+禁用 | 提交时不能为空（校验层报错文案「请填写导单系数」），但输入框 disabled——值由系统带出，用户无需也不能手填 |
| 3 | 首推品种校验 `Rt()` | `storeOperType===3` 时调接口校验编码是否绑定首推品种，弹确认框 |
| 4 | 套餐/赠品价格一致性 `ve()` | 单品采购价与连锁价不一致报「采购价应保持一致！」 |

> 同步价格提示 `Nt()` 属"跳过提示"而非拦截，列在 §5.2 第 7 项。

### 5.2 控件显示/禁用门控

| # | 门控 | 行为 |
|---|---|---|
| 1 | 编辑态价格只读 | `mode=edit` 且现金牛（非省级价页）价格输入 disabled |
| 2 | 现金牛省级价区 | 走 `CashcowProvincePriceTable` 专用组件，按账号配置的价格档位取数；本账号实际提交档位为 `unitPrice1/2/7/8/9` |
| 3 | 价格下调幅度提示 | 展示价格区间高亮与「建议调高后的…」 |
| 4 | 促销分类字段隐藏 | 现金牛账号不显示「促销分类」 |
| 5 | 配送商默认值 | 新增态插入「---」默认项 |
| 6 | 活动库存项隐藏 | 现金牛账号不显示「活动库存」 |
| 7 | 同步价格提示跳过 `Nt()` | 现金牛账号不弹「该活动已【同步价格】…」提示（非拦截，仅跳过提示） |

## 6. 字段格式与约束

| 字段组 | 约束 |
|---|---|
| 价格 | `precision=2`；`chainPrice min=0.01`；现金牛省级价走专用档位；集采品种按编码有价格上限 |
| 数量 | `minAmount`/`step` 正整数；`minAmount` 为 `step` 整数倍；单店上限为 `step` 整数倍 |
| 导单系数 | `min=0`、`precision=3`、现金牛账号禁用编辑 |
| 商品编码 | 非空、首尾空格校验、服务端一致性校验 |
| 条形码 | 纯数字 |
| 时间 | `YYYY-MM-DD HH:MM:SS` |

## 7. 常见报错

| 报错 | 原因与处置 |
|---|---|
| `商品ID不能为空` | 缺 `drugId` |
| `商品编码不能为空` | 缺 `provDrugCode` |
| `商品编码不匹配，请核查` | drugId 与 provDrugCode 不配套（换商品未换编码） |
| `请输入上架时间` | 缺 `startdate` |
| `价格不能为空` | 缺 `unitPrice` |
| `采购起订量必须大于或等于1` | 缺 `minAmount` 或 <1 |
| `开单组合不能为空` | 缺 `deliverAlone` |
| `请选择控销组` | 控销品种缺 `restrictGroupId` |
| `采购价应保持一致！` | 现金牛账号单品价与连锁价不一致 |
| `在已上架商品中…是否继续上架？` | `checkExist=1` 查重询问（非成功）；确认后改 `checkExist=0` |
| `添加采购活动成功！` | `checkExist=0` 真成功返回，此时 `data.data.wholesaleId` 为新活动 ID |
| `平台禁止上架的商品或品牌` | 备注含风控关键词 |

> `checkExist=1` 与 `=0` 的 code 都是 `40001`，**靠 message 区分**：含「是否继续上架」= 查重询问；含「添加采购活动成功」= 真成功。
> **赠品（wholesaleType=10）例外**：`addGiftWholesale` 不走上述两阶段查重——传 `checkExist=1` 即直接创建活动并返回「添加采购活动成功！」。调用赠品接口前须确认参数无误，避免产生需清理的活动。
> 赠品要点：①商品编码须与 drugId 配套且所选配送商下有该商品，否则报「商品编码不匹配，请核查」/「获取配送商对应的药品信息失败」；②供乐药价 `cunitPrice` 必填且有上限，过高报「供乐药价设置过高」；③入口卡片在发布新商品页不显示，可按赠品路由直接进入（`search-drug-shelf?wholesaleType=10` → `gift-shelf?...mode=add`）。
