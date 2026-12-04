# scm_a1 商品列表 · 新上架 · 自营

**本文档解决的问题**：自营账号一口价(1) / 特价(4) / 赠品(10) 三种活动的新上架流程——前置辅助查询、选中品种的标识、提交字段全集与限制。

**范围**：仅 SCM 侧新上架（`mode=add`）。批购包邮(8) / 拼团(7) / 诊所拼团(71) / 限时特价属于单独提报活动，见 `scmzy_商品列表活动修改.md`；生命周期（下架/重上架/结束）见 `scmzy_商品列表生命周期.md`。

| 你能做什么 | 章节 |
|---|---|
| 看新上架完整流程（哪步是查询、哪步是写） | §1 |
| 区分辅助查询与必需提交 | §2 |
| 知道如何选中品种（drugId vs 编码） | §3 |
| 查三类型提交字段全集与必填/可选 | §4 |
| 查字段类型、格式、约束 | §5 |
| 常见报错 | §6 |

## 0. 总路由

### 0.1 活动类型与接口

| 类型 | 值 | 接口 | 页面路由（新上架） |
|---|---|---|---|
| 一口价 | `1` | `POST /scm-goods/wholesaleDrug/addWholesale` | `fixed-price-shelf?drugId=<id>&saleType=1&mode=add&rootName=ReleaseNewProducts` |
| 特价（不可用券） | `4` | `POST /scm-goods/wholesaleDrug/addWholesale` | `on-shelf-special-price?drugId=<id>&saleType=1&mode=add&rootName=ReleaseNewProducts` |
| 赠品 | `10` | `POST /scm-goods/wholesaleDrug/addGiftWholesale` | `gift-shelf?drugId=<id>&saleType=1&mode=add&rootName=ReleaseNewProducts` |

> 一口价和特价共用 `addWholesale`，靠 `wholesaleType` 区分；赠品走独立接口 `addGiftWholesale`。三类型共用同一提交组件，但除 `wholesaleType` 和接口外，字段集也有差异（赠品无 `unitPrice`/`chainPrice`/`minAmount`、档位价为 null，但 `cunitPrice` 供乐药价必填，另有 `maxAmount`），详见 §4.3 与参数表对应章节。

### 0.2 列含义

| 列 | 说明 |
|---|---|
| 必填 | 必填 = 服务端缺则拒；条件必填 = 满足账号/字段条件时必填；可选 = 可省略 |
| 类型 | int / float / str / bool / array |
| 约束 | 数值范围、精度、格式、枚举 |

## 1. 新上架完整流程

### 1.1 流程总表

| 步 | 页面/操作 | 接口 | 性质 |
|---|---|---|---|
| ① | 商品列表点「上架活动」 | 页面跳转 | 导航 |
| ② | 选类型卡片（一口价单个/特价/赠品等） | 无 | 前端导航 |
| ③ | 搜商品（名称+厂家 或 批准文号） | `POST /scm-goods/wholesaleDrug/searchDrugAct` | **辅助查询** |
| ③b | 搜到后展示候选，点选商品 | `POST /scm-goods/wholesaleDrug/beforeOnShelfCheck` | **辅助查询**（上架前检查） |
| ④ | 弹窗「请确定上架商品」点「确认，下一步」 | 无写接口；触发一批 `getXxx` 取数 | 前端确认 + 取数 |
| ⑤ | 填表页填价格/数量/时间/商圈等 | 各 `getXxx` 预取字典 | **辅助查询**（预填表单） |
| ⑥ | 点「确认提交」→ 处理提示弹窗 | **`addWholesale` / `addGiftWholesale`**（服务端内部先跑 `checkRecTypeAct`/`checkMerpProvDrugCode`/`zyFixPriceCheck` 校验，无需单独调） | **唯一写操作** |

> **只有第⑥步是写**。第③~⑤步全是查询/取数，用于帮用户选对商品、填对表单。若已有准确商品信息与完整字段，可跳过③~⑤直接调⑥；完整字段集与取值来源见 §4.2。

### 1.2 辅助查询的触发方式

| 查询方式 | 请求参数 | 前置操作 |
|---|---|---|
| 名称 + 厂家 | `cnName` + `factory` | 名称卡片默认激活，直接填即可搜 |
| 批准文号 | `approval` | **必须先点「搜索商品的 批准文号」卡片激活**，否则搜索按钮 disabled |

两种查法都走 `searchDrugAct`，`ex=searchDrugShelf`。

### 1.3 选商品与确认的参数传递

- **点商品卡片**：前端不发提交请求，但触发 `beforeOnShelfCheck`（上架前检查，查询类）。
- **点「确认，下一步」**：前端确认弹窗后跳填表页（URL 带 `drugId=<id>&saleType=1&mode=add`），同时触发约 25 个 `getXxx` 取数接口预填表单；**此步不写库**。
- 填表页的商品信息由 `drugId` 决定，提交时 `drugId` 显式覆盖表单值。

## 2. 辅助查询 vs 必需提交

| 类别 | 接口/字段 | 作用 | 是否必需 |
|---|---|---|---|
| 辅助查询 | `searchDrugAct` | 按名称+厂家/批准文号搜候选商品 | 否（有 drugId 可跳过） |
| 辅助查询 | `beforeOnShelfCheck` | 点商品卡片时的上架前检查 | 否 |
| 辅助查询 | `getXxx`（约25个） | 填表页预取字典、默认值 | 否（可直接构造 payload） |
| 提交前校验 | `checkRecTypeAct` / `checkMerpProvDrugCode` / `zyFixPriceCheck` | 服务端品种/编码/价格校验 | 由提交接口内部触发 |
| **必需提交** | `addWholesale` / `addGiftWholesale` | 真正写库 | **是** |

## 3. 选中品种的标识

| 层 | 标识 | 说明 |
|---|---|---|
| 前端选品 | `drugId` | 从搜索候选中选中商品，弹窗确认后 URL 带 `drugId`；提交时 `drugId` 显式覆盖表单值 |
| 服务端品种识别 | `provDrugCode` | 价格规则、集采限制、控销属性按商品编码判定；换编码即换品种规则 |

- 两个字段都必填，且必须配套。
- 只改 `drugId` 不改编码 → 服务端按旧编码的品种规则校验，可能出现控销组/价格报错。
- 只改编码不改 `drugId` → 同样触发新编码的品种规则校验。
- 换商品时整套商品相关字段会随新商品变更（编码、批准文号、名称、规格、logo、价格组、商圈、供货对象等约 36~43 个字段）；这里指 UI 实际带出的值，与参数表「新上架必须传」最低参数集口径不同——如 `approval` 随商品变更但删去后服务端仍可创建。

## 4. 提交字段全集

### 4.1 字段数量

| 类型 | 字段数 | 接口 |
|---|---|---|
| 一口价(1) | 103（含 6 个公共参数） | addWholesale |
| 特价(4) | 101（含 6 个公共参数） | addWholesale |
| 赠品(10) | 99（含 6 个公共参数） | addGiftWholesale |

> 字段数口径：103/101/99 含 6 个公共参数（`token`/`platform`/`version`/`ua`/`lastBuildTime`/`ex`）；去掉后业务字段为 97/95/93（字段清单见参数表对应章节）。两个口径不矛盾。
> 新上架 payload 中的 `mode=add`、`saleType=1` 是页面实际带出的值，但不属于最低参数集（省略后服务端仍能创建，见参数表对应章节）；`wholesaleId`/`copyId` 为空。复制页 payload（112字段）含额外 9 个复制字段，不要混用。

### 4.2 字段清单与必填（见参数表）

**字段级信息统一在 `scmzy_商品列表_参数表.md` 对应活动类型章节查询**：

| 类型 | 查哪里 |
|---|---|
| 一口价(1) | 参数表 §一口价（`wholesaleType=1`） |
| 特价(4) | 参数表 §特价不可用券（`wholesaleType=4`） |
| 赠品(10) | 参数表 §赠品（`wholesaleType=10`） |

各章表格的 `新上架必须传` / `新上架可改` 两列即本节要查的字段级口径：
- `必须传` = 创建成功活动的最低参数集（payload 必带，含系统带出字段）
- `可改` = UI 用户能改的所有字段（含必填和选填）

> 字段名注意：`recomendPrice`（无 d）与 `recommendedPrice`（有 d）是两个不同字段，不要合并。

**字段取值来源**：
- 商品相关（`drugId` / `provDrugCode` / `approval` / `specification` / `logo` / `unit` 等）：由选中的商品决定，从 `getWholesale(mode=add, drugId)` 回填。
- 字典类（`areaGroupId` / `storetypeGpId` / `warehouseCode` / `deliverAlone` / `tagList` 等）：从填表页 `getAreaGroupDropList` / `getStoreTypeGroup` / `getWarehouseList` / `getDeliverAlones` 等预取。
- 价格与数量：用户填写，按参数表对应章节的「校验逻辑」及本册 §5 约束。
- 公共参数（`token`/`platform`/`version`/`ua`/`lastBuildTime`/`ex`）：取值来源见 `scmzy_商品列表_参数表.md` 文首「公共参数取值」表（`token` = cookie `ysbang_adminToken`；`platform`=`scm-admin`；`version`=`1.0.3`；`ua`=浏览器 UA；`lastBuildTime`=构建时间/当前时间；`ex`=页面上下文）。档位价动态拼接见同表「动态字段说明」（`getPriceTypes` 返回 `priceType`，字段名=`unitPrice`+`priceType`）。
- 其余字段多数有默认值，原样沿用模板即可。

### 4.3 三类型差异

| 字段 | 一口价(1) | 特价(4) | 赠品(10) |
|---|---|---|---|
| `linkFlag` / `operationFlag` | 有 | 无 | 无 |
| `chainPrice` / `unitPrice` / `minAmount` | 有 | 有 | 无（赠品不独立定价） |
| `maxAmount` | 无 | 无 | 有 |
| 价格字段值 | 有值 | 有值 | 档位价 null |
| APP 名称前缀 | — | — | 【赠品】 |

## 5. 字段格式与约束

| 字段组 | 约束 |
|---|---|
| 价格 | `precision=2`；档位价 `min=0`；`chainPrice` `min=0.01`；集采品种按编码有价格上限（部分品种上限 999，超出报「集采品种…单体采购价不得高于…」） |
| 数量 | `minAmount`/`step` 正整数；`minAmount` 为 `step` 整数倍；单店上限为 `step` 整数倍 |
| 导单系数 | `min=0`、`precision=3` |
| 商品编码 | 字符串、非空、首尾空格会校验 |
| 条形码 | 纯数字 |
| 时间 | `YYYY-MM-DD HH:MM:SS` |
| 有效期/生产日期 | 按商品属性配置，格式由日期组件约束 |

> 报错码：`40003` 业务校验（必填/价格/编码）· `40004` 参数约束（时间/价格为空/开单组合）· `40001` 成功或查重询问。

> **字段校验差异**：`warehouseCode` 在前端 form rules 中标必填，但服务端提交时不强制（缺失仍能通过校验进入查重阶段），故参数表「新上架必须传」列为 `❌`；UI 会带出该字段，payload 中通常有值。

## 6. 常见报错

| 报错 | 原因与处置 |
|---|---|
| `商品ID不能为空` | 缺 `drugId` |
| `商品编码不能为空` | 缺 `provDrugCode` |
| `请输入上架时间` | 缺 `startdate` |
| `价格不能为空` | 缺 `unitPrice` |
| `采购起订量必须大于或等于1` | 缺 `minAmount` 或 <1 |
| `开单组合不能为空` | 缺 `deliverAlone` |
| `请选择控销组` | 控销品种缺 `restrictGroupId` |
| `集采品种…单体采购价不得高于999.00` | **集采品种**按编码有价格上限（部分品种 999），价格 9999 在集采品种上必被拒；非集采品种按品种规则另行判定。该限制来自品种规则非账号 |
| `在已上架商品中，存在活动类型、业务商圈、供货对象 完全一致活动 是否继续上架？` | `checkExist=1` 的查重询问（非成功）；确认后改 `checkExist=0` 再提交 |
| `添加采购活动成功！` | `checkExist=0` 真成功的返回文案，此时 `data.data.wholesaleId` 为新活动 ID |
| `平台禁止上架的商品或品牌` | 备注/编码含平台风控关键词，改用合规备注 |
| `价格过高，活动仅在店铺页内可见` | 价格确认提示，点「确认提交」继续 |

> `checkExist=1` 与 `=0` 的返回 code 都是 `40001`，**必须靠 message 区分**：含「是否继续上架」= 查重询问；含「添加采购活动成功」= 真成功。
> **赠品（wholesaleType=10）例外**：`addGiftWholesale` 不走上述两阶段查重——传 `checkExist=1` 即直接创建活动并返回「添加采购活动成功！」。调用赠品接口前须确认参数无误，避免产生需清理的活动。
