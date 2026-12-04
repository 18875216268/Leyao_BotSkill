# scm_a1 商品列表 · 活动管理 · 摇钱树

**本文档解决的问题**：改一个已有活动的价格、库存、商圈、备注、图片等字段；整页编辑与复制。

| 你能做什么 | 章节 |
|---|---|
| 看有哪些操作、各自的修改入口 | §0.3 |
| 查某个操作支持哪些活动类型 / 活动状态 | §0.3.1 / §0.3.2 |
| 需要多步完成的（复制 / 改主图 / 改商圈 / 改供货对象） | §1 |
| 编辑/复制时可改哪些字段（整页提交） | §2 |
| 行内单字段改动 | §3 |
| 写操作前要取哪些选项/当前值/地区/上传 | §4 |
| 参数约束、复验方式、报错处置 | §5 |

**改活动状态（下架/重上架/结束）见 `scmyqs_商品列表生命周期.md`。**

## 0. 总路由

### 0.1 章节导航

| 大类 | 子项 | 章节 | 一句话 |
|---|---|---|---|
| **操作清单** | 编辑 / 复制 / 行内改字段 | §0.3 | 全部操作一览 |
| **多步调用链** | 复制 / 编辑 / 改主图 / 改商圈 / 改供货对象 | §1 | 需多步的操作步骤 |
| **整页参数明细** | 价格/库存 · 开单信息 · 商圈/控销 · 图片/其他 | §2 | 编辑/复制可改字段 |
| **独立参数明细** | app显示 · 销售价格 · 库存 · 业务商圈 · 备注说明 | §3 | 行内单字段操作 |
| **辅助取数** | 选项 / 当前值 / 级联 / 上传 | §4 | 写操作前置取数 |
| **注意事项** | 整页 / 独立 / 通用约束 / 常见问题 | §5 | 规则 |

### 0.2 列含义

**列含义**

| 列 | 说明 |
|---|---|
| 操作 | 入口 |
| 服务器 | 真实接口：`POST /path`，可手工调（curl / Postman） |
| 执行器 | 我们的 CLI：`--action <名>`，自动注入公共参数与鉴权 |
| 参数 | 请求体必填项。**参数名两种调法通用** |
| 类型列 | `1`（一口价）/ `4`（特价不可用券）/ `8`（批购包邮）/ `7`（普通拼团）。✅ 支持 · ❌ 无入口 · — 不适用 |
| 验证 | ✅ 已确认 · ⚠️ 未验证 |

### 0.3 操作清单

**只列操作；调法见 §1 / §2 / §3，类型支持见 §0.3.1，状态支持见 §0.3.2。**

| 操作 | 修改入口 | 验证 |
|---|---|---|
| **编辑** | 整页提交 `addWholesale(mode=edit)` | ✅ |
| **复制** | 整页提交 `addWholesale(mode=copy)` | ✅ |
| **改排序** | **行内 + 整页**（`order`） | ✅ |
| **改主图** | **行内 + 整页**（`logo`） | ✅ |
| **改商圈** | **行内 + 整页**（`areaGroupId`） | ✅ |
| **改供货对象** | **行内 + 整页**（`storetypeGpId`） | ✅ |
| **改活动备注** | **行内 + 整页**（`wsDesc`） | ✅ |
| **改单店上限** | **行内 + 整页**（`ifLimit` + `maxAmountPerStore`） | ✅ |

### 0.3.1 操作 × 活动类型（wholesaleType）

| 操作 | `1`（一口价） | `4`（特价不可用券） | `8`（批购包邮） | `7`（普通拼团） |
|---|---|---|---|---|
| **编辑** | ✅ | ✅ | ✅ | ✅ |
| **复制** | ✅ | ✅ | ✅ | ❌ |
| **改排序** | ✅ | ✅ | ✅ | ✅ |
| **改主图** | ✅ | ✅ | ✅ | ✅ |
| **改商圈 / 供货对象** | ✅ | ✅ | ❌ | ✅ |
| **改备注** | ✅ | ✅ | ✅ | ✅ |
| **改单店上限** | ✅ | ✅ | ✅ | ✅ |

### 0.3.2 操作 × 活动状态（status）

| 操作 | `0`（进行中） | `1`（待开始） | `2`（缺货下架） | `3`（未上架） | `4`（已下架） | `5`（资质待审核） | `6`（资质不通过） | `7`（已结束） | `8`（未动销下架） |
|---|---|---|---|---|---|---|---|---|---|
| **编辑** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | 未验证 |
| **复制** | ✅ | ❌ | ❌ | ✅ | ✅ | ✅ | ❌ | ❌ | 未验证 |
| **改排序 / 主图** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | 未验证 |
| **改商圈 / 供货对象** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | 未验证 |
| **改备注** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | 未验证 |
| **改单店上限** | ✅ | 未验证 | ✅ | ✅ | ✅ | 未验证 | 未验证 | 未验证 | 未验证 |

**四条规律**

| 规律 | 状态 |
| **编辑在 `0`~`6` 可用** | 已结束 `7` 无编辑按钮 |
| **复制在** | `0` / `3` / `4` / `5` |
| **行内改字段（排序/主图/商圈/供货对象/备注）在 `0`~`5` 都有** | `6` 资质不通过缺商圈/备注 |
| **`8` 未动销下架** | Tab 无数据，未验证 |

## 1. 多步调用链

**只列「≥2 步」的操作。单步操作直接看对应章节。**

### 1.1 复制（2 步）

> payload 必须使用浏览器真实提交模板（约 110 字段），不得用 `getWholesale` 返回字段直接拼。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 取空白模板 | `POST /scm-goods/wholesaleDrug/getWholesale` | `--action getWholesale` | `mode=copy`<br>`wholesaleId(活动id)` | 返回 `wholesaleInfo` 217 键（**59 个 `null`**）<br>**传 `copyId` 会静默返回空模板（189 null），必须传 `wholesaleId(活动id)`** | 作为第 ② 步基础<br>取数 → §4.2 |
| ② | 填字段 + 提交 | `POST /scm-goods/wholesaleDrug/addWholesale` | `--action addWholesale` | payload 里：<br>**`mode="copy"`**<br>**`checkExist=0`**<br>+ 扁平 111 字段 | **复制三要素必须同时满足**：<br>　**`copyId=1`**（复制模式开关，缺了会被当普通提交）<br>　**`id` + `wholesaleId` 都传源活动ID**（两者值相同）<br>　**`mode="copy"`**<br>**`checkExist=1`** 表示先查重，重复时返回「存在活动类型、业务商圈、供货对象完全一致活动 是否继续上架？」，需二次确认<br>**`wholesaleType(活动类型)` 决定复制成什么类型，只能是 `1`（一口价）/ `4`（特价不可用券）/ `8`（批购包邮）**，普通拼团 `7` 不可复制<br>**日期字段名是 `startdate` / `enddate`**（字符串 `YYYY-MM-DD HH:MM:SS`），<br>**`unitPrice` / `chainPrice` 由系统按 `cunitPrice` 自动算**，不必手填<br>**`minAmount` / `step` 数字**；`midPack` / `wholePack` 字符串 | 40/47 必填<br>返回 `data.data.wholesaleId` = 新活动ID<br>字段明细 → §2.1~§2.4 |

**批购包邮（`8`）用另一个接口**：`POST /scm-goods/freeShipping/addWholesale`（69 字段）。编辑无 `mode`/`checkExist`；复制带 `copyId=1`，新活动 ID 在 `data.info`。`/scm-goods/wholesaleDrug/addWholesale` 只用于一口价（`1`）与特价（`4`）。

**复制不改变源活动**

「复制」跳转到上架页（`fixedPriceShelf`/`OnShelfSpecialPrice`/`batchFsShelfDetail`），URL 带 `mode=copy&wholesaleId=<源ID>`；提交后新建一条活动，源活动不变。


> 下架由 `pause` 独立完成，与复制无关。

**⚠️ `40042 价格费率可能发生变化`**：提交时若上浮价格破坏了 `unitPrice ≈ cunitPrice × 费率(≈1.102)` 的关系会触发。**正确做法**：所有价格字段（`unitPrice`/`chainPrice`/`cunitPrice`/`unitPrice1~6`…）按**同一系数等比上浮**，保持费率不变；不是只改单一价格。

**必填字段完整性**：payload 必须以 `getWholesale(mode=copy)` 返回的**全量字段（217 项）**为基础改价，不能只用文档 §2 的表格拼——漏 `restrictGroupId`（控销组）会报 `40003 请选择控销组`，漏 `drugId`/`provDrugFactor`/`deliverAlone`/`provDrugCode` 分别报对应必填错误。

### 1.2 编辑（2 步）

> payload 必须使用浏览器真实提交模板（约 110 字段）。
> 用 `getWholesale` 返回字段直接拼 → `40002`。详见 §5.1 首条。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 取当前值 | `POST /scm-goods/wholesaleDrug/getWholesale` | `--action getWholesale` | `mode=edit`<br>`wholesaleId(活动id)` | 取回 217 字段作为第 ② 步的提交基础 | 活动类型不可改<br>取数 → §4.2 |
| ② | 改字段 + 提交 | `POST /scm-goods/wholesaleDrug/addWholesale` | `--action addWholesale` | payload 里：<br>**`mode="edit"`**<br>**`checkExist=1`**<br>`wholesaleId(活动id)`<br>+ 110 字段 | **`mode` 与 `checkExist` 都必须写在 payload 里**<br>**编辑三要素**：`mode="edit"` + `checkExist=1` + `wholesaleId(活动id)`（不需要 `copyId`）<br>**编辑模式 `checkExist` 取 `0` 或 `1` 均为编辑**（`edit:true`，不新建）；**查重语义仅在复制模式生效**<br>**商品活动说明** 用 `descExt`<br>**活动备注** 用 `wsDesc`<br>**`drugId(商品id)` 必填**，缺了报 `40003 商品ID不能为空`（§2 各表未列此字段）<br>**`beginDate`/`endDate` 与 `startdate`/`enddate` 两套名字都要传**：只传后者报 `40002`<br>**`enddate` 只能传未来时间**；传当前或过去时间 → 活动立即「已结束」终态，不可恢复<br>**`startdate` 传未来时间** → 活动变「待开始」，不上架 | 返回 `data.edit=true` 即成功<br>字段明细 → §2.1~§2.4 |

### 1.3 改主图（2 步）

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 上传图片 | `POST /scm-base/common/upload2Local` | `--action upload2Local` | `--file <本地图片>` | **multipart 上传**，用 `--file`，不能用 `--set` | 返回图片 URL<br>上传 → §4.4 |
| ② | 提交 logo | `POST /scm-goods/wholesaleDrugOnsale/updateLogo` | `--action updateLogo` | `wholesaleId(活动id)`<br>`logo(图片URL)` | 两步：先上传拿 URL，再改 logo | 字段明细 → §3.1 |

### 1.4 改商圈（2 步）

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 取商圈选项 | `POST /scm-goods/wholesaleDrug/getAreaGroupDropList` | `--action getAreaGroupDropList` | 无 | **无参**，一次返回全量 | 本账号 189 项<br>选项 → §4.1 |
| ② | 提交 | `POST /scm-goods/wholesaleDrugOnsale/updateAreaGroupId` | `--action updateAreaGroupId` | `id(商圈id)`<br>`wsInfo=[{clinicType:0, id(活动id), wholesaleType(活动类型)}]`<br>**`wsInfo` 是数组，用 `--payload-file` 传；若用 `--set` 需 `json:` 前缀且 PowerShell 下内层双引号写成 `\"`** | **顶层 `id` = 目标商圈**；**`wsInfo[].id` = 活动ID**（两者不同）<br>`clinicType` 固定 `0` | 字段明细 → §2.3 |

### 1.5 改供货对象（2 步）

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 取供货对象组 | `POST /scm-goods/wholesaleDrug/getStoreTypeGroup` | `--action getStoreTypeGroup` | 无 | **无参** | 本账号 19 项<br>选项 → §4.1 |
| ② | 提交 | `POST /scm-goods/wholesaleDrugOnsale/updateStoreTypeGroup` | `--action updateStoreTypeGroup` | `id=<目标组ID>`<br>`wsInfo=[同上]` | **顶层 `id` = 目标组**；`wsInfo` 结构同商圈 | 字段明细 → §2.3 |

## 2. 整页参数明细

**主接口 `addWholesale`，调用链见 §1.1（复制）/ §1.2（编辑）。**

**`可写操作` 三态**

| 标记 | 含义 |
| **编辑/复制** | 两种模式都能写 |
| **编辑** | 只有编辑能改（复制时不继承（副本为空）） |
| **复制** | 仅复制时提交 |

### 2.1 价格 / 库存

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **原价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `recommendedPrice` | 数字（选填） | **编辑/复制** | 全部 | 不能低于采购价；浮点 2 位小数；**可为 `null`（不设原价）** |
| **单体省内价 / 成团单价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `unitPrice` | 数字 | **编辑/复制** | 全部 | **同一字段两种含义**：一口价/特价/批购包邮=单体省内价；**普通拼团=成团单价**<br>复制模板为 `null`，必填 |
| **连锁省内价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `chainPrice` | 数字 | **编辑/复制** | 全部 | 同上；浮点 2 位小数（如 `23.28`） |
| **价格档位 1~6** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `unitPrice1`~`unitPrice6` | 数字 | **编辑/复制** | 全部 | 档位随账号变（`getPriceTypes`）；整页提交时改 payload 生效 |
| **供乐药价(单体)** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `cunitPrice` | 数字（必填） | **编辑/复制** | 全部 | 改后可能报 `40042`，需刷新编辑页重读费率；浮点 2 位小数；**改前先刷费率**，否则 `40042` |
| **供乐药价(连锁)** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `cchainPrice` | 数字（必填） | **编辑/复制** | 全部 | 同上；`provToChain=false` 时联动复制单体值；浮点 2 位小数 |
| **采购起订量 / 起拼数量** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `minAmount` | 数字 | **编辑/复制** | 全部 | **同一字段两种含义**：一口价/特价/批购包邮=采购起订量；**普通拼团=起拼数量**<br>整数；必须是 `step` 的整数倍，否则 `40003` |
| **购买倍数** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `step` | 数字 | **编辑/复制** | 全部 | **整数**（如 `1`）；`minAmount` 必须是它的整数倍 |
| **上限刷新周期** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `calculatePeriod` | 下拉（5 项） | **编辑/复制** | 全部 | 活动期内/单笔/每天/每周/每月 |
| **上限启用时间** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `calculateBeginDate` | 下拉 | **编辑/复制** | 全部 | **时间戳（秒）** 如 `1795449600`，不是日期字符串 |
| **有效期至** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `validDate` | 日期 | **编辑/复制** | 全部 | **`YYYY-MM-DD`**（无时分秒，与 `beginDate` 不同） |
| **生产日期** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `prodDate` | 日期 | **编辑/复制** | 全部 | **`YYYY-MM-DD`**（无时分秒） |
| **批号** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `batchId(批号)` | 文本 | **编辑/复制** | 全部 | **字符串** 8 位数字（如 `25100903`） |
| **是否同步库存** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `manualSyncStock` | 开关（禁用） | **❌** | 全部 | `0` = 同步（ERP 决定库存）/ `1` = 不同步（手动填数量），反直觉<br>**编辑时原样回传；复制时模板为 `null`，必须填** |
| **活动库存** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `stockAvailable` | 数字（禁用） | **❌** | 全部 | 整数；`manualSyncStock=1` 时必填<br>**编辑时原样回传；复制时模板为 `null`，必须填** |
| **单个药店采购上限** | POST /scm-goods/wholesaleDrug/addWholesale<br>POST /scm-goods/wholesaleDrug/editMaxAmountPerStore | --action addWholesale<br>--action editMaxAmountPerStore | `ifLimit` + `maxAmountPerStore` | 数字 | **编辑/复制** | 全部 | **`ifLimit=0` = 启用限购**，此时 `maxAmountPerStore` 必传（**整数**，行内传数字、整页传字符串）<br>**`ifLimit=1` = 不限**，`maxAmountPerStore` 不传<br>**必须 ≥ `minAmount`（采购起订量）**，否则 `40003 采购起订量不能大于单个药店采购上限`<br>**必须 ≤ 起拼数量 × N**（普通拼团报 `40003 起拼数量应小于单个药店参团数量上限`）<br>**必须是 `step` 的整倍数**；小数被截断（`13.5`→`13`）<br>**行内提交只需 `id(活动id)` + `ifLimit` + `maxAmountPerStore`**（不需要 `calculatePeriod`）<br>**`ifLimit` 两个读接口都不返回**，复验以 `maxAmountPerStore=0` 表示不限<br>**`list` 里字段名是 `maxAmPerStore`，`getWholesale` 里是 `maxAmountPerStore`**<br>**整页提交需额外带 `calculatePeriod`（0=活动期内）与 `calculateBeginDate`** |

### 2.2 开单信息

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **最小发货单位/整包装单位** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `unit` | 下拉 | **编辑/复制** | 全部 | 本商品仅「盒」；随商品包装而定；**枚举**：`盒` / `瓶` / `支` 等，随商品包装 |
| **app显示名称** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `appNameType` | 单选（3 模式） | **编辑/复制** | 全部 | `0/1` 当前/默认，`3` 使用默认；3 个固定前缀见下 |
| **商品编码** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `provDrugCode` | 文本 | **编辑/复制** | 全部 | 格式如 `SP0307304-50` |
| **导单系数** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `provDrugFactor` | 数字 | **复制** | 全部 | **浮点**（如 `1.0`） |
| **开单组合** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `deliverAlone` | 单选（20 项） | **编辑/复制** | 全部 | `0` = 正常开单 |

**app显示名称的 3 个固定前缀**：`近效期不退不换` / `常温运输` / `运动员慎用`

### 2.3 商圈 / 控销

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **业务商圈** | POST /scm-goods/wholesaleDrug/addWholesale → POST /scm-goods/wholesaleDrugOnsale/updateAreaGroupId | --action addWholesale → --action updateAreaGroupId | `areaGroupId(商圈id)` | 单选（带搜索，189 项） | **编辑/复制** | 全部 | **复制（`getWholesale(mode=copy)`）返回的是源值，未重置（`storetypeGpId`/`beginDate` 均为源值）；需重填时以 §1.1 提交为准**；行内也可改（§1.④）；本账号 189 项，见 §4.1 |
| **供货对象** | POST /scm-goods/wholesaleDrug/addWholesale → POST /scm-goods/wholesaleDrugOnsale/updateStoreTypeGroup | --action addWholesale → --action updateStoreTypeGroup | `storetypeGpId(供货对象组id)` | 单选（19 项） | **编辑/复制** | 全部 | **复制取数阶段**返回源值 `storetypeGpId`（未重置）；默认组 `185039` 只出现在空模板里；本账号 19 项，见 §4.1 |
| **是否控销** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `isRestrict` | 单选（3 项） | **编辑/复制** | 全部 | `0`=非控非禁 / `1`=控销 / `2`=禁销；选 1/2 必带 `restrictGroupId`，否则 `40003 请选择控销组` |
| **控销组** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `restrictGroupId(控销组id)` | 单选（50 项） | **编辑/复制** | 全部 | 仅「是否控销」为 1/2 时启用；**`0` = 不限**；仅 `isRestrict` 为 1/2 时生效 |
| **商品图文展示** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `showDetail` | 单选 | **编辑/复制** | 全部 | **不是「活动可见范围」**；**字符串**，可为空串 |
| **活动开始时间** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `startdate` | 日期 | **编辑/复制** | **除普通拼团** | **`YYYY-MM-DD HH:MM:SS`**；复制取数阶段返回源值（未重置）<br>**提交字段名是 `startdate`（全小写）；`getWholesale` 返回的是 `beginDate`**（带时分秒） |
| **活动结束时间** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `enddate` | 日期 | **编辑/复制** | **除普通拼团** | 复制时重置为 `2030-12-31 23:59:59`；**提交字段名是 `enddate`（全小写）；`getWholesale` 返回的是 `endDate`** |
| **配送商** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `deliveryProviderId(配送商id)` | 下拉（**禁用**） | **复制** | 全部 | 编辑时不可改；**整数**（如 `498`） |
| **发货仓** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `warehouseCode(发货仓编码)` | 单选（**禁用**） | **复制** | 全部 | 编辑时不可改；**整数**（如 `10301`），不是编码字符串 |

### 2.4 图片 / 其他

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **主图** | POST /scm-goods/wholesaleDrug/addWholesale → POST /scm-base/common/upload2Local → POST /scm-goods/WholesaleDrugES2/updateLogo | --action addWholesale → --action upload2Local → --action updateLogo | `logo` | 上传（仅 1 张） | **编辑/复制** | 全部 | 行内两步：先传图拿 URL，再改 logo（§1.①） **上传 → §4.4** |
| **商品详情图** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `picUrlList` | 上传（≤10 张） | **编辑/复制** | 全部 | **复制时继承**；**数组或 `null`**；元素为图片 URL |
| **商品活动说明** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `wsDesc` | 文本框 | **编辑/复制** | 全部 | **复制时继承**；**字符串**，可空串 |
| **建议零售价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `recomendPrice` | 数字 | **编辑/复制** | 全部 | **复制时继承**；字段名少一个 `m` |
| **中包装数** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `midPack` | 数字 | **编辑/复制** | 全部 | **正整数**（如 `10`） |
| **整件数量** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `wholePack` | 数字 | **编辑/复制** | 全部 | **正整数**（如 `400`） |
| **条形码** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `barcode` | 文本 | **编辑/复制** | 全部 | 「当前条形码 / 新增条形码 / 无需条码」；**字符串**，可为空；三种模式：当前条码/新增/无需 |
| **优惠标签** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `tagList` | 多选 | **编辑/复制** | 全部 | **数组**，元素为标签ID，如 `[106387]`；值须来自 `getWholesaleTags`（见 §4.1） |
| **商家店铺页排序** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `order` | 数字 | **编辑/复制** | 全部 | **整数**；默认 `1000000`（100 万），越小越靠前 |
| **推荐到橱窗** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `isTop` | 开关 | **编辑/复制** | 全部 | **`0` / `1`**（1 = 推荐） |
| **活动备注** | POST /scm-goods/wholesaleDrug/addWholesale → POST /scm-goods/wholesaleDrug/editWsDesc | --action addWholesale → --action editWsDesc | `wsDesc` | 文本 | **编辑/复制** | 全部 | 行内也可改（§1.⑤）；**字符串**，可空串 |

**提交与校验**

```bash
# 编辑
--action addWholesale --set mode=edit --payload-file <JSON> --confirm-write

# 复制（价格需重填，建议高于源价；必带 checkExist=0）
--action addWholesale --set mode=copy --set checkExist=0 --payload-file <JSON> --confirm-write
```

| 报错 | 处置 |
| `40003 批购包邮活动商圈范围不可包含新疆/西藏` | 批购包邮选了含新疆/西藏的商圈 |
| `40003 请设置单个药店采购上限` | 复制源活动单店上限为 0 时，payload 需补 `ifLimit=0` + `maxAmountPerStore≥minAmount` |
| `40003 采购起订量*活动价不得小于200元` | `minAmount × unitPrice < 200` |
| `40042 系统检测到您的价格费率可能发生变化` | 重新打开编辑页重读费率后提交；覆盖 `taxRate` 无效 |
| `40003 起订量必须等于购买倍数的倍数` | 调整 `minAmount` 为 `step` 的整数倍 |
| `40003 请选择控销组` | `isRestrict` 为 1/2 时必须带 `restrictGroupId` |
| 返回 `isExist=true` + 提示语 | 复制时 payload 带 `checkExist=0` 重提 |

**复验**：`--action list --set searchInfo=<活动ID> --set status=-1`

## 3. 独立参数明细

**一个字段一个接口，提交即生效。**

| 列 | 说明 |
|---|---|
| 页面字段 | 页面上的字段名 |
| 服务器 | 执行器 |
| 参数 | 参数 |
| 控件 | 控件 |
| 活动类型 | 活动类型 |
| 说明 | 说明 |

### 3.1 app显示

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **排序** | POST /scm-goods/wholesaleDrug/editOrder | --action editOrder | `id` + `order` | 数字 | **全部** | **整数**；默认 `1000000`，越小越靠前 |
| **主图** | POST /scm-base/common/upload2Local → POST /scm-goods/WholesaleDrugES2/updateLogo | --action upload2Local → --action updateLogo | ① `--file` ② `wholesaleId(活动id)` + `logo(图片URL)` | 图片上传（仅 1 张） | **全部** | **两步**：先传图拿 URL，再改 logo；`updateLogo` 参数名是 `wholesaleId` **上传 → §4.4** |

```bash
# 改排序
--action editOrder --set id=<活动ID> --set order=<数字> --confirm-write

# 改主图（两步）
--action upload2Local --file <本地图片>
--action updateLogo --set wholesaleId=<活动ID> --set logo=<上一步返回的URL> --confirm-write
```

### 3.2 销售价格

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **起拼数量** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `minAmount` | 数字 | **普通拼团** | **整数**；只能是 `step`（购买倍数）的整数倍，否则 `40003` |
| **成团单价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `unitPrice` | 数字 | **普通拼团** | **浮点 2 位小数** |

### 3.3 业务商圈

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **商圈** | POST /scm-goods/wholesaleDrugOnsale/updateAreaGroupId | --action updateAreaGroupId | `id`（目标商圈ID）+ `wsInfo[]`（必填） | 单选（带搜索，本账号 189 项） | **一口价 / 特价 / 普通拼团** | `wsInfo` 是**数组**，支持批量：`[{clinicType:0, id:<活动ID>, wholesaleType:<类型>}]`；**顶层 `id` 是目标商圈ID，数组里的 `id` 才是活动ID**；**「仅供JQB」等特殊商圈会报「商圈有误」** |
| **供货对象** | POST /scm-goods/wholesaleDrugOnsale/updateStoreTypeGroup | --action updateStoreTypeGroup | `id`（目标组ID）+ `wsInfo[]`（必填） | 单选（本账号 19 项） | **同上** | **数组**：`[{clinicType:0, id:<活动ID>, wholesaleType:<类型>}]`；结构与商圈一致 |

**`wsInfo` 内部结构**：`clinicType` 固定 `0`；`id` 只能是**活动ID**；`wholesaleType` 是活动类型。 |

```bash
# 改商圈（先查选项，再提交）
--action getAreaGroupDropList
--path /scm-goods/wholesaleDrugOnsale/updateAreaGroupId \
  --set id=<目标商圈ID> --set 'wsInfo=json:[{"clinicType":0,"id":<活动ID>,"wholesaleType":1}]' \
  --confirm-write
```

### 3.4 备注说明

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **活动备注** | POST /scm-goods/wholesaleDrug/editWsDesc | --action editWsDesc | `id` + `wsDesc` | 文本框 | **全部** | 可为空串清空 |

```bash
--action editWsDesc --set id=<活动ID> --set wsDesc=<备注> --confirm-write
```

**摇钱树「更多」菜单只有 3 项，无阶梯价 / 无视频**

| 菜单项 | 去向 |
| +限时特价 | 跳 `#/promotion-management/edit-limited-time?mode=add`（独立上架页） |
| +上传药检 | 弹窗上传 |
| +查看追溯码 | 弹窗展示 |

**⚠️ 阶梯价（单品阶梯价）和商品视频是自营专属能力，摇钱树无入口。**
需要这两项时，请用 `自营` 账号的文档与执行器。

## 4. 辅助取数接口

**写操作的前置取数**：取选项、取当前值、级联下钻、上传得 URL。
业务查询（查活动列表、采购明细）见 `查询` 册。

| 标记 | 含义 |
| ✅ | 执行器已封装，`--action` 可直调 |
| 暂未封装 | 服务器接口存在，执行器暂无 → 用 `--path` 手工调 |

### 4.1 选项列表（1 步，返回全量）

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 | 用途 |
|---|---|---|---|---|---|---|
| **商圈** | `POST /scm-goods/wholesaleDrug/getAreaGroupDropList` | `--action getAreaGroupDropList` | 无 | **无参**，一次返回全量 | 189 项，元素 5 键：`{id, groupName, allowModify, nationwide, isWarehouse}` | §1.4 改商圈、§2.3 编辑页 |
| **供货对象组** | `POST /scm-goods/wholesaleDrug/getStoreTypeGroup` | `--action getStoreTypeGroup` | 无 | **无参** | 19 项 | §1.5 改供货对象、§2.3 |
| **控销组** | `POST /scm-goods/wholesaleDrug/getStoreGroupList` | `--action getStoreGroupList` | 无 | **无参** | 50 项 | §2.3 编辑页控销组 |
| **发货仓** | `POST /scm-goods/provider/getWarehouseListByProviderId` | `--action getWarehouseListByProviderId` | `id(商家id)` | **整数**；本账号 `22796` | **0 项** | §2.4 编辑页发货仓 |
| **开单组合** | `POST /scm-goods/wholesaleDrug/getDeliverAlones` | `--action getDeliverAlones` | 无 | **无参** | 20 项 | §2.2 开单信息 |
| **价格档位** | `POST /scm-goods/wholesaleDrug/getPriceTypes` | `--action getPriceTypes` | 无 | **无参**；返回的 `priceType` 决定 `unitPrice{N}` 的 N | 6 档 `[{priceType, priceTypeName}]` | §2.1 价格、字段册 dyn |
| **优惠标签** | `POST /scm-promotion/admin/common/getWholesaleTags` | `--action getWholesaleTags` | 无 | **无参**；返回标签ID数组，对应 `tagList` 元素 | **0 项** | §2.4 优惠标签 |

### 4.2 当前值（1 步，取某活动的现有配置）

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 | 用途 |
|---|---|---|---|---|---|---|
| **活动详情** | `POST /scm-goods/wholesaleDrug/getWholesale` | `--action getWholesale` | `mode=edit` + `wholesaleId(活动id)`<br>或 `mode=copy` + `wholesaleId(活动id)` | **两种 `mode` 都传 `wholesaleId(活动id)`，返回内容与 `edit` 逐字段一致**（217 键 / 59 null）<br>**传 `copyId` 不报错但静默返回空模板（189 null、`wholesaleType=null`）** | 217 字段 | §1.1 复制、§1.2 编辑 |
| **商圈详情** | `POST /scm-goods/areaGroup/getAreaGroupForEdit` | 暂未封装 | `areaGroupId(商圈id)` | **整数**（如 `8161`） | **7 字段**：`areaGroupId` / `groupName` / `groupDesc` / `allowModify` / `editOriginalAreaCodes` / `isWarehouse` / `canCopy` | §1.4 改商圈前了解现状 |
| **商圈已勾区域** | `POST /scm-goods/areaGroup/getAreasWithAreaGroup` | 暂未封装 | `areaGroupId(商圈id)` | **整数** | `{all, selected}`：`all` 34 省级含 `leaf`/`disabled`，`selected` 为已选编码数组 | §1.4 同上 |

**`allowModify=0` 表示该商圈不可改**（如 `8161` 全国通用除西藏）；**`canCopy=1` 表示可复制。**

**字段位置**

| 字段 | 位置 | 说明 |
|---|---|---|
| `wholesaleType` / `beginDate` / `endDate` / `status` | **`data.wholesaleInfo`** | **必须读这个子树** |
| 同名键（`wholesaleType` 等） | `data.drugInfo` | **恒为 `null`**，读到 null 说明读错子树 |
| `wsDesc` | **只有 `list` 有** | `getWholesale` 三级结构均无此字段 |

### 4.3 地区级联（3 步）

**`level` 是「目标层级」，`parentCode` 是「上级编码」。**

| 步 | 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 |
|---|---|---|---|---|---|---|
| ① | 省级 | `POST /scm-goods/areaGroup/getAreaCode` | 暂未封装 | `level=0`<br>`maxLevel=1` | **省级（`level=0`）服务端忽略 `parentCode`**，传 `""`/`0`/任意值均返回 30 项<br>**`level≥1` 时 `parentCode` 才生效**，传 `0` 返回 0 项、传非数字报 `40004 参数异常` | **30 项** `[{areaCode, areaName, leaf}]`<br>如 `11` 北京市 |
| ② | 市级 | 同上 | 同上 | `level=1`<br>`parentCode=<省code>`<br>`maxLevel=3` | `parentCode` = 第 ① 步拿到的 `areaCode` | 该省下的市<br>如 `1101` 北京市 |
| ③ | 区县 | 同上 | 同上 | `level=2`<br>`parentCode=<省或市code>`<br>`maxLevel=3` | 传省 code 或市 code 都行 | 区县列表<br>如 `110101` 东城区 |

**约束**

| 坑 | 说明 |
| **`getAllAreaCode` 报 `40004 地区类型不在指定范围`** | 必须用 `getAreaCode` 逐级下钻 |
| **`level` 是「目标层级」不是「父层级」** | `level=1` 返回市级、`level=2` 返回区县 |

**用途**：§1.4 商圈区域勾选

### 4.4 图片上传（产出 URL）

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 | 用途 |
|---|---|---|---|---|---|---|
| **图片** | `POST /scm-base/common/upload2Local` | `--action upload2Local` | `--file <本地图片>` | **multipart** 上传，只能用 `--file`<br>仅传 `--file` 返回 `40002`；multipart 表单字段名未知 | 图片 URL | §1.3 改主图、§2.4 详情图 |

## 5. 注意事项

### 5.1 整页参数

> `addWholesale` 的提交 payload 无法按本文档从零构造。
> `getWholesale` 返回的 217 字段**不能直接拿来当 payload**（部分字段名不同：返回 `beginDate`/`endDate`，提交要 `startdate`/`enddate`；且含只读字段）。
> 用 `getWholesale` 返回的 217 字段过滤 `null` 后提交返回 `40002`。
> 必须使用浏览器真实提交的 payload（约 110 字段）作为模板。
> 字段清单见附录 `scmyqs_商品列表_参数表.md`。
> 不同商品/商圈的字段子集可能不同。

**整页提交特有（行内单字段接口不适用）**

| 项 | 要求 |
|---|---|
| **payload 完整性** | **必填项漏传会被服务端直接拒绝**，返回明确文案：`40003 商品ID不能为空`（`drugId`）/ `40004 导单系数不能为空`（`provDrugFactor`）/ `40004 开单组合不能为空`（`deliverAlone`）/ `40004 商品编码不能为空`（`provDrugCode`）/ `40004 请输入上架时间`<br>非必填项是否置空未验证 |
| **两种模式取数** | `mode=edit` 与 `mode=copy` 都传 `wholesaleId(活动id)` |
| **复制必带 `checkExist=0`** | `1` 会返回 `isExist=true` + 「存在活动类型、业务商圈、供货对象完全一致活动」，需再提交 |
| **编辑 `checkExist` 取 `1`** | 复制模式 `0` 绕过查重、`1` 触发查重；编辑模式两者均不新建 |
| **`enddate` 不可传过去时间** | 传当前或过去时间 → 活动立即「已结束」终态，且列表无「编辑」按钮，**不可恢复**；副本测试用 `2038-01-01 23:59:59` |
| **改价前刷新费率** | 改 `cunitPrice`/`cchainPrice` 后提交可能报 `40042`，需重新打开编辑页重读费率 |
| **`minAmount` 与 `step` 联动** | `minAmount` 必须是 `step` 的整数倍，否则 `40003 起订量必须等于购买倍数的倍数` |
| **`isRestrict` 与 `restrictGroupId` 联动** | 选控销/禁销必须带组 ID，否则 `40003 请选择控销组` |
| **`mode` 三个取值** | `add`=新建 / `copy`=复制（配 `copyId=1`）/ `edit`=编辑 |
| **普通拼团无复制入口** | 行内无「复制」按钮，无法在副本上安全测试编辑；测试时必须跳过拼团写操作 |
| **普通拼团编辑走独立接口** | `POST /scm-goods/drug/addToGroupWs`（**69 业务字段，无 `mode`/`checkExist`，`copyId=0`**）；**不走 `addWholesale`**。前置 `checkPriceAct` + `editWsPriceTips`；低于热销价会弹「继续提交设置的价格」|
| **特价编辑** | `POST /scm-goods/wholesaleDrug/addWholesale`，`mode=edit` + `checkExist=1` + `wholesaleType=4`，110 字段，`ex=fixedPriceShelf` |
| **编辑与复制的字段差异** | **编辑独有**：`maxAmount` / `restrictGroupId`<br>**复制独有**：`copyId` / `ifLimit` / `strictPrice`<br>**批购包邮编辑**：`freeShipping/addWholesale` **无 `mode`**，靠 `wholesaleId` 识别编辑（`ex=batchFsShelfDetail`）|
| **同名字段类型不统一** | `maxAmountPerStore` 一口价传**字符串** `"90"`、批购包邮传**数字** `32`<br>`midPack`/`wholePack` 一口价字符串、批购包邮数字<br>`calculateBeginDate` 一口价**时间戳**、批购包邮**日期字符串** |
| **§2 不是完整必填清单** | `drugId(商品id)` / `provDrugFactor` / `deliverAlone` / `provDrugCode` 都是必填但 §2 各表未列全；§2 各表不足以拼出可提交 payload，必须使用真实提交模板 |
| **字段名陷阱** | 建议零售价是 `recomendPrice`（少一个 `m`）；供乐药价小写是 `cunitPrice`/`cchainPrice` |

### 5.2 独立参数

| 项 | 说明 |
|---|---|
| **参数名** | 活动级操作传 `id(活动id)`；`updateLogo` 传 `wholesaleId(活动id)` |
| **生效** | 提交即生效，无二次确认 |
| **复验** | `--action list --set searchInfo=<活动id> --set status=-1` 读对应字段 |

### 5.3 写操作通用约束

| 项 | 要求 |
|---|---|
| **`--confirm-write`** | **执行器 `--action` 调用**必须带，否则拒绝执行<br>**`--path` 直调不校验该参数**（请求照常发出，需自行保证） |
| **参数类型** | 活动 ID 一律整数；`wsInfo` 是数组；`wholesaleType` 是整数 |
| **复验** | **`list` = `POST /scm-goods/wholesaleDrug/wsList`**（`status=-1` 不含已结束 `status=7`，查已结束须用 `status=7`；已结束活动 `getWholesale` 报 `status=3`）（参数 `searchInfo=<活动id>` + `status=-1` + `page=1` + `pagesize=10`）**写后立即复验可能读到旧值，需等待数秒重试**：排序 / 备注 / 商圈 / 主图<br>**`getWholesale`**：**单店上限、供货对象**（`list` 不返回 `storetypeGpId`/`ifLimit`/`calculatePeriod`）<br>**`wsDesc` 只能用 `list`**（`getWholesale` 不返回） |
| **报错处置** | 见 §5.4；`40042` 需重开编辑页重读费率 |
| **特殊商圈不可改** | 「仅供JQB」「【补贴自动生成】」类商圈报 `40004 商圈有误`，只能改普通商圈 |
| **库存两项只读** | `manualSyncStock` / `stockAvailable` 摇钱树不可改；`addWholesale(mode=edit)` **必须原样回传**，否则被置空 |
| **单店采购上限可改** | `ifLimit=0` + `maxAmountPerStore` 启用限购；`ifLimit=1` 设不限（详见 §2.3） |

### 5.4 常见问题

| 现象 | 原因与处置 |
|---|---|
| `40003 该活动不属于本供应商或未存在` | 活动不属于当前商家或 ID 不存在 |
| **getWholesale 不存在的 ID** | 返回 `40001 获取活动详情成功` + `data:null`，**不报错**（静默陷阱）→ 必须先判断 `data` 是否为 `null` |
| `40003 请选择控销组` | `isRestrict` 为 1/2 时未传 `restrictGroupId(控销组id)` |
| `40003 起订量必须等于购买倍数的倍数` | `minAmount` 不是 `step` 的整数倍 |
| `40003 采购起订量不能大于单个药店采购上限` | `maxAmountPerStore` < `minAmount` |
| `40003 起拼数量应小于单个药店参团数量上限` | 普通拼团：单店上限超上限（须大于起拼数量） |
| `40004 商圈有误` | 选了「仅供JQB」「【补贴自动生成】」类特殊商圈 |
| `40004 must not be null` | `updateLogo` 未传 `wholesaleId(活动id)` |
| `40002 服务器开小差，请稍后再试` | `upload2Local` 缺 `--file` 或 multipart 参数不全 → §4.4 |
| `40042 系统检测到您的价格费率可能发生变化` | **重新打开编辑页重读费率后提交**；`taxRate` 覆盖无效 |
| 价格档位无独立入口 | 用 `addWholesale(mode=edit)` 整页提交，改 `unitPrice1~6` |
| `topOrder` 提交后值不变 | 该字段提交成功但服务端不生效 |