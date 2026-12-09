# scm_a1 商品列表 · 活动管理 · 自营

**本文档解决的问题**：改一个已有活动的价格、库存、商圈、备注、图片等字段；整页编辑与复制；以及行内「更多」下 4 个独立入口（单品阶梯价 / 单品送赠品 / 限时特价 / 视频）的配置。

| 你能做什么 | 章节 |
|---|---|
| 看有哪些修改操作、各自的入口 | §0.3 |
| 查某个操作支持哪些活动类型 / 活动状态 | §0.3.1 / §0.3.2 |
| 需要多步完成的（复制 / 编辑 / 改主图 / 改商圈 / 改供货对象 / 单品阶梯价 / 单品送赠品） | §1 |
| 4 个独立入口（单品阶梯价 / 单品送赠品 / 限时特价 / 视频）的路由与字段 | §1.6~§1.9 / §2.2~§2.4 |
| 编辑/复制时可改哪些字段（整页提交） | §2.1 |
| 行内单字段改动 | §3 |
| 写操作前要取哪些选项/当前值/地区/上传 | §4 |
| 动态字段来源、参数约束、复验方式、报错处置 | §5 |

**改活动状态（下架/重上架/结束）的完整调用链见 `scmzy_商品列表生命周期.md`。**

## 0. 总路由

### 0.1 章节导航

| 大类 | 子项 | 章节 | 一句话 |
|---|---|---|---|
| **操作清单** | 编辑 / 复制 / 行内改字段 / 4 独立入口 | §0.3 | 全部修改类操作一览 |
| **多步调用链** | 复制 / 编辑 / 改主图 / 改商圈 / 改供货对象 / 单品阶梯价 / 单品送赠品 / 限时特价 / 视频 | §1 | 各操作独立成节 |
| **整页参数明细** | 编辑/复制整页参数 · 阶梯价 · 送赠品 · 限时特价 | §2 | 提交字段明细 |
| **独立参数明细** | app显示 · 销售价格 · 业务商圈 · 备注说明 | §3 | 行内单字段操作 |
| **辅助取数** | 选项 / 当前值 / 级联 / 上传 | §4 | 写操作前置取数 |
| **注意事项** | 动态字段 / 整页 / 独立 / 通用约束 / 对照 / 常见问题 | §5 | 规则 |

### 0.2 列含义

| 列 | 说明 |
|---|---|
| 操作 | 入口 |
| 服务器 | 真实接口：`POST /path`，可手工调（curl / Postman） |
| 执行器 | 我们的 CLI：`--action <名>`，自动注入公共参数与鉴权；未封装的写"暂未封装" |
| 参数 | 请求体必填项。**参数名两种调法通用** |
| 类型列 | `1`（一口价）/ `4`（特价不可用券，简称「特价」，复制弹窗显示「不可用券」）/ `10`（赠品）/ `8`（批购包邮）/ `7`（普通拼团）/ `71`（诊所拼团）。✅ 支持 · ❌ 无入口 · ⚠️行级 · — 不适用 |
| 验证 | ✅ 有入口 |

### 0.3 操作清单

**只列修改类操作；调法见 §1 / §2 / §3，类型支持见 §0.3.1，状态支持见 §0.3.2。改活动状态见 `scmzy_商品列表生命周期.md`。**

| 操作 | 修改入口 | 验证 |
|---|---|---|
| **编辑** | 整页提交 `addWholesale(mode=edit)` | ✅ |
| **复制** | 整页提交 `addWholesale(mode=copy)` | ✅ |
| **改排序** | 行内独立接口（`order`） | ✅ |
| **改主图** | 行内两步（`upload2Local` + `updateLogo`） | ✅ |
| **改库存** | 行内独立接口（`editStock2`） | ✅ |
| **改商圈 / 供货对象** | 行内「查看」只读弹窗；编辑页 `disabled`；仅在复制新活动时可选；服务端有 `updateAreaGroupId` / `updateStoreTypeGroup` 接口但页面无直接按钮 | ✅ |
| **改活动备注** | 行内独立接口（`wsDesc`） | ✅ |
| **改单店上限** | SCM 改不落库，转 PMS `update_limit` 可改 | ✅ |
| **单品阶梯价** | 行内「更多 → +单品阶梯价」跳独立页（§1.6） | ✅ |
| **单品送赠品** | 行内「更多 → +单品送赠品」跳列表/新增页（§1.7） | ✅ |
| **限时特价** | 行内「更多 → +限时特价」跳独立页（§1.8） | ✅ |
| **视频** | 行内「更多 → +视频」跳列表/详情表单（§1.9） | ✅ |

### 0.3.1 操作 × 活动类型（wholesaleType）

> 表中 `⚠️行级` = 同类型同状态下因行属性不同而有/无该按钮；行属性由 `sourceWsid`(关联活动)、`tpPriceControlLocked`(维价管控)、`isCashAuto`/`zyAutoOperationFlag`(自动运营)、`promotionId`、`bindType` 决定。
>
> 本节「复制」列指该类型活动**能否作为复制源**；§1.1 复制弹窗 4 种目标类型指**可复制成何种类型**（含批购包邮），两者口径不同。

| 操作 | `1`（一口价） | `4`（特价不可用券） | `10`（赠品） | `8`（批购包邮） | `7`（普通拼团） | `71`（诊所拼团） |
|---|---|---|---|---|---|---|
| **编辑** | ✅ | ✅ | ✅ | ❌ | ⚠️行级 | ✅ |
| **复制** | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| **编辑记录** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **单品阶梯价** | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| **单品送赠品** | ✅ | ✅ | ❌ | ❌ | ⚠️行级 | ✅ |
| **限时特价** | ✅ | ✅ | ✅ | ❌ | ⚠️行级 | ✅ |
| **视频** | ✅ | ✅ | ✅ | ❌ | ⚠️行级 | ✅ |

**类型级规律**

| 规律 | 类型 |
|---|---|
| **编辑 / 更多类入口** | 一口价 / 特价 / 赠品 / 诊所拼团有；批购包邮仅「编辑记录」；普通拼团受行级锁 |
| **单品阶梯价** | 只有一口价 / 特价；赠品 / 批购包邮 / 普通拼团 / 诊所拼团无 |
| **单品送赠品** | 一口价 / 特价 / 普通拼团 / 诊所拼团；赠品 / 批购包邮无 |
| **限时特价 / 视频** | 一口价 / 特价 / 赠品 / 普通拼团 / 诊所拼团；批购包邮无 |
| **复制** | 只有一口价 / 特价 / 赠品有；批购包邮 / 普通拼团 / 诊所拼团无复制 |
| **同一状态内按钮差异** | 普通拼团：带「关联活动id」（`sourceWsid>0 && bindType!==1`）的行只有「编辑记录」，其余行有「编辑 / 更多」；一口价/特价受行级锁控制 |

### 0.3.2 操作 × 活动状态（status）

| 操作 | `0`（进行中） | `1`（待开始） | `2`（缺货下架） | `3`（未上架） | `4`（已下架） | `5`（资质待审核） | `6`（资质不通过） | `7`（已结束） | `8`（未动销下架） |
|---|---|---|---|---|---|---|---|---|---|
| **编辑** | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ✅（赠品） |
| **复制** | ✅ | ✅（特价） | ✅ | ❌ | ✅ | ❌ | ❌ | ✅ | ✅（赠品） |
| **编辑记录** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅（赠品） |
| **单品阶梯价** | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | — |
| **单品送赠品** | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | — |
| **限时特价** | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | — |
| **视频** | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | — |

> 4 个独立入口的**类型支持**见 §0.3.1（阶梯价仅一口价/特价；阶梯价赠品/拼团无，限时特价/视频赠品有）；上表仅列状态可用性，类型细节不在此重复。

**状态级规律**

| 规律 | 状态 |
|---|---|
| **编辑** | `0`~`4` 有（因类型而异），`8` 只有赠品有数据；`7` 无编辑；`5` / `6` 只有编辑记录 |
| **复制** | `0` / `2` / `4` / `7`（一口价 / 特价 / 赠品）；`1` 仅特价；`8` 仅赠品；`3` / `5` / `6` 无 |
| **4 独立入口** | `0`~`4` 有（因类型而异）；`5` / `6` / `7` 无；具体类型支持见 §0.3.1 |
| **赠品类型 `10`** | 单品阶梯价 / 单品送赠品无；限时特价 / 视频有 |

## 1. 多步调用链

**按操作名独立成节。限时特价 / 送赠品 / 视频等独立入口均给出分步表。**

### 1.1 复制

> payload 必须用 `getWholesale(mode=copy)` 返回的全量字段回填后再改，不能只用 §2 表格拼。

操作列「复制」→ 弹窗选择目标活动类型 → 跳上架页，URL 带 `mode=copy&wholesaleId=<源ID>`。

**复制弹窗 4 种目标类型**：`一口价` / `不可用券` / `批购包邮` / `赠品`。中文名是「**不可用券**」，不是「特价」；无「拼团 / 诊所拼团」选项。

| 目标类型 | 上架页路由 |
|---|---|
| 一口价 | `fixedPriceShelf` |
| 不可用券 | `OnShelfSpecialPrice` |
| 批购包邮 | `batchFsShelfDetail` |
| 赠品 | `GiftShelf` |

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 点「复制」选目标类型 | `POST /scm-goods/Api/checkDrug` | 暂未封装（UI 点击触发） | 复制弹窗参数 | 弹窗列出 4 种目标类型；选中后跳对应上架页 | 源活动 ID 通过 URL `wholesaleId` 传递 |
| ② | 取全量字段 | `POST /scm-goods/wholesaleDrug/getWholesale` | `--action getWholesale` | `mode=copy`<br>`wholesaleId(活动id)` | 全量字段作为提交基础 | 取数 → §4.2 |
| ③ | 填字段 + 提交 | `POST /scm-goods/wholesaleDrug/addWholesale` | `--action addWholesale` | payload 里：<br>**`mode="copy"`**<br>**`copyId=1`**<br>**`checkExist=0`**<br>`startdate` / `enddate`<br>`wholesaleType(活动类型)`<br>+ 全量字段 | **日期 `YYYY-MM-DD HH:mm:ss`**，纯日期报 `40004`；价格字段传数字不传字符串；`enddate` 默认 `2038-01-01 23:59:59`，必须改到开始时间 + ≤31 天 | 40+ 必填；返回新活动 ID<br>字段明细 → §2.1 |

**三重拦截**（提交时按序出现，必须逐条处理）

| # | 拦截 | 文案 | 处理 |
|---|---|---|---|
| 1 | 同步价格提示 | 「该活动已【同步价格】，当前手动设置的价格仅在下次同步前生效。请注意调整 ERP 价格，或将活动改为【不同步价格】」 | 点「知道了」 |
| 2 | 查重确认 | 「在已上架商品中，存在活动类型、业务商圈、供货对象 完全一致活动 是否继续上架？」 | 点「确定」（等价 `checkExist=0`） |
| 3 | 时间跨度 | 「活动时间跨度不能超过31天，请修改后重新提交」 | 结束时间改到开始时间 + ≤31 天 |

**复制不改变源活动**：提交后新建一条活动，源活动字段不变。

**备注**：`wsDesc` 不在 `getWholesale` 返回中，复制 payload 也不含该字段。新活动的备注需在复制完成后对**新活动 ID** 单独执行 `--action editWsDesc --set id=<新活动ID> --set wsDesc=<备注> --confirm-write`（§3.4）。

> 完整生命周期见 `scmzy_商品列表生命周期.md`。

### 1.2 编辑

> payload 必须用 `getWholesale(mode=edit)` 返回的全量字段回填后再改；只用 §2 表格拼字段不足以提交。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 取当前值 | `POST /scm-goods/wholesaleDrug/getWholesale` | `--action getWholesale` | `mode=edit`<br>`wholesaleId(活动id)` | 全量字段作为提交基础；同时读 `getSettingInfo` / `getSubsidyWholesale` | 活动类型不可改；取数 → §4.2 |
| ② | 改字段 + 提交 | `POST /scm-goods/wholesaleDrug/addWholesale` | `--action addWholesale` | payload 里：<br>**`mode="edit"`**<br>+ 全量字段（`copyId` 去掉） | `status=0` 返回 `40001 编辑采购活动成功！`；`status=7` 返回 `40002 操作失败，请稍后再试` | 提交顺序 → 下文；字段明细 → §2.1 |

**提交顺序**：点「确认提交」→ 依次调 `checkRecTypeAct` / `checkStoreGroupAct` / `checkMerpProvDrugCode` → 调 `addWholesale` → 弹窗「商品编码【规格】…不一致」点「继续提交」→ 弹窗「编辑采购活动成功！」点「知道了」→ 调 `getStockOccupation` 刷新库存占用。

**价格锁死**：编辑页价格字段——单体采购价 `unitPrice`、连锁采购价 `chainPrice`，以及 `getPriceTypes` 返回的各档位价 `unitPrice{priceType}`——全部 `disabled`；档位价字段名/中文名/档位由 `getPriceTypes` 动态返回（非固定清单，见 §5.1）；价格必填为固定校验；`addWholesale(mode=edit)` 改不了价格；独立接口 `editPrices` 报 `40003 请至网页端进行调价操作`。转 PMS 可改（见 §5.4）；或在 `mode=copy` 复制新活动时重填价格。

### 1.3 改主图（2 步）

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 上传图片 | `POST /scm-base/common/upload2Local` | `--action upload2Local` | `--file <本地图片>` | **multipart 上传**，用 `--file`；缺 `--file` 报 `PARAM_ERROR multipart 请求必须提供 --file` | 返回图片 URL；上传 → §4.4 |
| ② | 提交 logo | `POST /scm-goods/wholesaleDrugOnsale/updateLogo` | `--action updateLogo` | `wholesaleId(活动id)`<br>`logo(图片URL)` | 返回 `40001 修改成功`；**用 `wholesaleId`，不是 `id`** | 字段明细 → §3.1 |

### 1.4 改商圈（2 步）

**编辑页**：业务商圈为 `disabled`，整页提交不能改；行内「查看」弹窗只读展示。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 取选项 / 看现状 | `POST /scm-goods/wholesaleDrug/getAreaGroupDropList` | `--action getAreaGroupDropList` | 无 | 商圈选项；行内「查看」另触发 `getAreaGroupForEdit` + `getAreaCode`，还触发 `getDeliveryProviderIds` | 选项 → §4.1 / §4.2 |
| ② | 提交 | `POST /scm-goods/wholesaleDrugOnsale/updateAreaGroupId` | 暂未封装，用 `--path "https://scm.ysbang.cn/scm-goods/..."` 直调 | `id(目标商圈ID)`<br>`wsInfo=[{clinicType:0, id(活动id), wholesaleType(活动类型)}]` | **顶层 `id` = 目标商圈 ID；`wsInfo[].id` = 活动 ID**（两者不同）；`wsInfo` 是数组，`clinicType` 固定 `0` | 字段明细 → §2.1 / §3.3 |

### 1.5 改供货对象（2 步）

**编辑页**：供货对象为 `disabled`，整页提交不能改；行内「查看」弹窗只读展示。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 取选项 / 看现状 | `POST /scm-goods/wholesaleDrug/getStoreTypeGroup` | `--action getStoreTypeGroup` | 无 | 供货对象组选项；行内「查看」另触发 `getStoreTypeGroupInfo` | 选项 → §4.1 / §4.2 |
| ② | 提交 | `POST /scm-goods/wholesaleDrugOnsale/updateStoreTypeGroup` | 暂未封装，用 `--path "https://scm.ysbang.cn/scm-goods/..."` 直调 | `id(目标组ID)`<br>`wsInfo=[{clinicType:0, id(活动id), wholesaleType(活动类型)}]` | **顶层 `id` = 目标组 ID；`wsInfo[].id` = 活动 ID**（两者不同）；`wsInfo` 是数组，`clinicType` 固定 `0` | 字段明细 → §2.1 / §3.3 |

### 1.6 单品阶梯价

> 行「更多 → +单品阶梯价」。跳转 `goods-on-shelves/edit-single-tiered-pricing`，URL 带 `wholesaleId` / `mode=add` / `provDrugCode`。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 打开表单取数 | `POST /scm-promotion/admin/singleCoupon/getLadderPriceInfo`<br>`POST /scm-goods/areaGroup/getAllAreaCode` | `--action getLadderPriceInfo`<br>暂未封装（`getAllAreaCode`） | `getLadderPriceInfo`: `id(活动ID)`<br>`getAllAreaCode`: 无 | 打开阶梯价页触发；`getLadderPriceInfo` **用 `id`，不是 `wholesaleId`** | 字段明细 → §2.2；接口族 `/scm-promotion/admin/singleCoupon/`：`getLadderPriceInfo` / `addLadderPrice`（与送赠品 `getAddSingleFreeGiftInfo` / `addSingleFreeGift` 同族） |
| ② | 填字段 + 提交 | `POST /scm-promotion/admin/singleCoupon/addLadderPrice` | `--action addLadderPrice` | 开关「是否添加单品阶梯价」+ 递增阶梯行（起始数量 / 优惠价 / 区域 / 时间 / 图片） | 开关选「否」= 删除；按钮「添加阶梯」「确认添加/修改」 | 适用类型 → §0.3.1 |

**2 步**：① 开关「是否添加」+ 填阶梯数量/优惠价/区域/时间，可点「添加阶梯」加多行 → ② 点「确认添加/修改」提交。

**接口族**：`/scm-promotion/admin/singleCoupon/getLadderPriceInfo`（取数，传 `id`）与 `/scm-promotion/admin/singleCoupon/addLadderPrice`（提交）；同族另有 `getAddSingleFreeGiftInfo` / `addSingleFreeGift` / `wsDisTagList` / `wsDisTagListCount` / `batchExportWsDisTag` / `getWholesaleForGiftAct` / `checkCanAddGiftPackage`。

### 1.7 单品送赠品

> 行「更多 → +单品送赠品」跳 `commodity-management/single-free-gift?id=<活动ID>`；点「新增」→ `single-free-gift-edit-single-gift?wholesaleId=<活动ID>&mode=add&id=`。列表 → 新增为 2 页，新增页 2 步。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 列表取数 | `POST /scm-promotion/admin/singleCoupon/singleFreeGiftList`<br>`POST /scm-promotion/admin/singleCoupon/singleFreeGiftListPageInfo` | 暂未封装 | 筛选：`活动ID` / `视频标题` / `状态` | 列表列：序号/促销标题/原品/赠品/赠品数量/促销区域/起止时间/添加时间/操作 | 点「新增」进新增页 |
| ② | 新增页取数 | `POST /scm-promotion/admin/singleCoupon/checkCanAddGiftPackage`<br>`POST /scm-goods/areaGroup/getAllAreaCode` | 暂未封装 | `checkCanAddGiftPackage`、`getAllAreaCode`: 无 | 赠品相关校验 | 字段明细 → §2.3 |
| ③ | 选赠品 + 配阶梯 + 提交 | `POST /provider.php/WsPromotion/addSingleFreeGift?wholesale_id=<活动ID>&type=<类型>&id=<赠品ID，新增为空>`（multipart/form-data） | 暂未封装，--path 直调 | URL：`wholesale_id` / `type` / `id`；multipart：`tag_title` / `send_ws` / `gift_wholesale_id` / `send_ws_type` / `min_cnt_arr[]` / `gift_cnt_arr[]` / `min_cnt1` / `gift_cnt1` / `is_area_3` / `selectedAreaIds3` / `begin_date` / `end_date` / `wholesale_id` / `id` / `dis_type` | 按钮「选择赠品」「添加阶梯」「确认添加/修改」；表单提交到 iframe 当前 URL 本身；赠品与主商品商圈、供货对象相同 | 老 PHP 表单；接口族 `singleFreeGiftList` / `singleFreeGiftListPageInfo` / `delSingleFreeGift` / `copyGiftToInsGroup`；适用类型 → §0.3.1 |

### 1.8 限时特价

> 行「更多 → +限时特价」。跳转 `promotion-management/edit-limited-time`，URL 带 `mode=add` / `wsId=<活动ID>` / `appName` / `order` / `countDownType=1` / `from=goods-list-shelf`。**1 步**。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 打开表单取数 + 提交 | `POST /scm-goods/wholesaleDrug/getPriceTypes`（打开表单取数）<br>三步提交链：`POST /scm-goods/leyoControlRule/editTimeLimitLeyoRuleCheck` → `POST /scm-goods/thirdPartyPriceControl/editTimeLimitCheck` → `POST /scm-promotion/admin/wsPromotion/editTimeLimit` | `--action getPriceTypes`<br>提交暂未封装，--path 直调 | `wholesaleId`（活动ID，URL 用 `wsId`）；两个前置校验 payload：`{beginDate, endDate, chPrice, price, price1/2/7/8/9, wholesaleId, isCoupon(0/1)}` + 公共参数 `ex=EditLimitedTime`；`editTimeLimit` payload：`{beginDate(秒级时间戳), endDate(秒级时间戳), id:-1, isCoupon(true/false), limit(true/false), manualSyncPrice:1, newMaxAmountPerStore:0, order(整数), price(字符串), price1/2/7/8/9(字符串), chPrice(字符串), stockType:0, surplusStock:0, wholesaleId, wsType:1}` + 公共参数 `ex=EditLimitedTime` | 商品 / 起止时间（仅整点）/ 单体活动价 / 连锁活动价 / 档位价 / 是否限购 / 每店限购 / 活动总量 / 是否可用券 / 倒计时样式 / 排序 / 效果图；`beginDate` / `endDate` 为秒级时间戳；`id=-1` 表示新增；价格字段（`price` / `chPrice` / `price1/2/7/8/9`）传字符串，与整页 `addWholesale` 价格传数字不同；执行器须用 `--set 'price=json:"5.72"'` 传字符串，直接 `--set price=5.72` 会变 float；`isCoupon` 在提交 payload 为布尔、前置校验为 `0`/`1`；档位字段名 `price{priceType}` 由 `getPriceTypes` 动态拼接（本账号 price1/2/7/8/9，对应 1偏远省份价 / 2省内价 / 7周边省份价 / 8KA价 / 9含税成本价），表单含 price1~price9 全集、档位价取 `getPriceTypes` 返回项；与整页 `unitPrice{priceType}` 同理但前缀是 price（见 §5.1）；URL `countDownType=1` 控制倒计时样式初始选中 | 三步链顺序：`editTimeLimitLeyoRuleCheck` → `editTimeLimitCheck` → `editTimeLimit`；接口族 `timeLimitsList` / `getTimeLimitsInfo` / `delTimeLimits` / `stopTimeLimits` / `editTimeLimitOrder`；字段明细 → §2.4；适用类型 → §0.3.1 |

### 1.9 视频

> 行「更多 → +视频」跳 `commodity-management/video-list?wholesaleId=<活动ID>` → 点「添加视频」→ `video-detail?mode=add&wholesaleId=<活动ID>`。完整链路见下表（4 步）。

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 | 关键约束 / 下一步 |
|---|---|---|---|---|---|---|
| ① | 列表取数 | `POST /scm-goods/LogInfo/getWholesaleVideoNewList`<br>`POST /scm-goods/LogInfo/getWholesaleVideoNewCount` | 暂未封装 | `wholesaleId` | 列表列：活动ID/封面/标题/标签/视频/尺寸/商详页排序/上传时间/状态/操作；按钮「添加视频」 | 点「添加视频」进详情表单 |
| ② | 详情取数 / 计数 | `POST /scm-goods/LogInfo/getWholesaleVideoNew`<br>`POST /scm-goods/LogInfo/getWsVideoCount` | 暂未封装 | `wholesaleId` | 详情表单打开触发；`getWsVideoCount` 取详情视频计数 | 5 字段 → §1.9 下文 |
| ③ | 上传视频/封面 | `POST /scm-goods/LogInfo/upLoadVideo` | 暂未封装，--path 直调 | multipart 文件；表单有 3 个 file 控件：`image/*`（封面）/ `.mp4`（视频）/ 综合附件 | 封面 16:9 ≤1M；视频 MP4 ≤10M | 封面产出 `picUrl`、视频产出 `videoUrl`（带 sign），回填第 ④ 步 |
| ④ | 提交审核 | `POST /scm-goods/LogInfo/addWholesaleVideoNew`（`mode=add`）<br>`POST /scm-goods/LogInfo/editWholesaleVideoNew`（`mode=edit`） | 暂未封装，--path 直调 | `wholesaleId`<br>`videoWidth` / `videoLongth` / `videoTime`（视频元数据）<br>`picUrl`（封面 URL）<br>`videoUrl`（视频 URL，带 sign）<br>`mode=edit` 另传 `copyVideoId` | `mode=add` + 按钮「提交审核」→ 走 `addWholesaleVideoNew`；`mode=edit` 走 `editWholesaleVideoNew`；封面/视频 URL 由第 ③ 步上传产出 | 类型支持见 §0.3.1（批购包邮无，普通拼团受行级锁）；提交后视频进入审核，审核通过后才在列表显示 |

**视频详情表单 5 字段**：`视频标题`（仅后台可见）/ `视频封面`（添加图片，16:9 ≤1M）/ `视频上传`（MP4 ≤10M）/ `视频标签`（0 或 4）/ `商详页排序`。

## 2. 整页参数明细

### 2.1 编辑/复制（整页参数）

**主接口 `addWholesale`，调用链见 §1.1（复制）/ §1.2（编辑）。字段清单取一口价编辑页/复制页；拼团与批购包邮的表单字段集另见参数表。** 价格档位字段为动态字段，写法见 §5.1。

**`可写操作` 三态**

| 标记 | 含义 |
|---|---|
| **编辑/复制** | 两种模式都能写 |
| **编辑** | 只有编辑能写 |
| **复制** | 仅复制能写（编辑页 `disabled`） |
| **❌** | 编辑页与复制页均 `disabled` |

**价格 / 库存**

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **单体采购价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `unitPrice` | 数字 | **复制** | `1`（一口价） | 编辑页 `disabled`，复制页放开；转 PMS 可改（见 §5.4） |
| **连锁采购价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `chainPrice` | 数字 | **复制** | `1`（一口价） | 同上；浮点 2 位小数 |
| **各档位价（动态）** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `unitPrice{priceType}` | 数字 | **复制** | `1`（一口价） | 档位价动态生成，见 §5.1；编辑页 `disabled` |
| **采购起订量** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `minAmount` | 数字 | **复制** | `1`（一口价） | 整数；必须是 `step`（购买倍数）的整数倍，否则 `40003` |
| **购买倍数** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `step` | 数字 | **复制** | `1`（一口价） | 整数 |
| **活动库存** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `stockAvailable` | 数字（禁用） | **❌** | `1`（一口价） | 两页均 `disabled`；改动走 `editStock2`（§3.2） |
| **有效期至** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `validDate` | 日期 | **编辑/复制** | `1`（一口价） | `YYYY-MM-DD`（无时分秒） |
| **生产日期** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `prodDate` | 日期 | **编辑/复制** | `1`（一口价） | `YYYY-MM-DD` |
| **批号** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `batchId` | 文本 | **编辑/复制** | `1`（一口价） | 字符串 |
| **单个药店采购上限** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `ifLimit` + `maxAmountPerStore` | 数字（禁用） | **❌** | `1`（一口价） | 两页均 `disabled`；SCM 不落库，转 PMS 可改（见 §5.4）；服务端下限 5；查看走 `getWholesale` 的 `maxAmountPerStore`（`ifLimit` 不返回） |
| **上限刷新周期** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `calculatePeriod` | 下拉 | **复制** | `1`（一口价） | 编辑页 `disabled`，复制页放开 |
| **上限启用时间** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `calculateBeginDate` | 时间戳 | **编辑/复制** | `1`（一口价） | 秒级时间戳，不是日期字符串 |

**开单信息**

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **最小发货单位/整包装单位** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `unit` | 下拉 | **编辑/复制** | `1`（一口价） | 随商品包装而定 |
| **app显示名称** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `appNameType` | 单选（3 模式） | **编辑/复制** | `1`（一口价） | `0/1` 当前/默认，`3` 使用默认；固定前缀候选由商品详情返回字段 `drugNamePrefixConfig` 提供（非独立接口，见 §5.1） |
| **商品编码** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `provDrugCode` | 文本 | **编辑/复制** | `1`（一口价） | 格式如 `SP0253193` |
| **导单系数** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `provDrugFactor` | 数字 | **编辑/复制** | `1`（一口价） | 浮点；现金牛商家必填 |
| **开单组合** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `deliverAlone` | 单选（20 项） | **编辑/复制** | `1`（一口价） | 选项由 `getDeliverAlones` 返回；本账号 20 项：`0`=正常开单 / 单品独立开单 / 中药 / 计生用品 / 医疗器械 / 食品 / 非药品 / 计生药品 / 冷藏药品 / 处方药需凭处方 / 处方药不凭处方 / 特药 / 赠品 / 生物制品 / 抗癌药 / 自定义类别 / 易碎品 / 自定义类别2~4 |

**商圈 / 控销**

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **业务商圈** | POST /scm-goods/wholesaleDrug/addWholesale → POST /scm-goods/wholesaleDrugOnsale/updateAreaGroupId | --action addWholesale → --path(完整URL)直调 | `areaGroupId(商圈id)` | 单选（带搜索） | **复制** | `1`（一口价） | 编辑页 `disabled`；选项 `getAreaGroupDropList`（见 §5.1）；写入接口见 §1.4 |
| **供货对象** | POST /scm-goods/wholesaleDrug/addWholesale → POST /scm-goods/wholesaleDrugOnsale/updateStoreTypeGroup | --action addWholesale → --path(完整URL)直调 | `storetypeGpId(供货对象组id)` | 单选 | **复制** | `1`（一口价） | 编辑页 `disabled`；选项 `getStoreTypeGroup`（拼团供货对象同用此接口；`getStoreGroupList` 是控销组选项，对应 `restrictGroupId`，见 §5.1）；写入接口见 §1.5 |
| **活动可见范围** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `customerType` | 单选（5 项） | **编辑/复制** | `1`（一口价） | 5 项：全部 / 仅组单中心 / 仅店铺新客 / 仅直播间 / 仅自营专区 |
| **是否控销** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `isRestrict` | 单选（3 项） | **复制** | `1`（一口价） | 编辑页 `disabled`；`0`=否 / `1`=控销 / `2`=禁销 |
| **活动开始时间** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `startdate` | 日期 | **复制** | `1`（一口价） | `YYYY-MM-DD HH:mm:ss`；编辑页 `disabled`，复制页自动填当前时间 |
| **活动结束时间** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `enddate` | 日期 | **复制** | `1`（一口价） | 编辑页 `disabled`；复制页默认 `2038-01-01 23:59:59`，提交前改到开始 + ≤31 天 |
| **配送商** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `deliveryProviderId(配送商id)` | 下拉 | **编辑/复制** | `1`（一口价） | 整数；选项由 `getDeliveryProviders` / `getProviderInfo4List2` 返回（见 §5.1） |
| **发货仓** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `warehouseCode(发货仓编码)` | 单选（**禁用**） | **复制** | `1`（一口价） | 编辑页 `disabled`；整数（当前账号仓库 code，动态取 R3） |

**图片 / 其他**

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **上传图片** | POST /scm-goods/wholesaleDrug/addWholesale → POST /scm-base/common/upload2Local → POST /scm-goods/wholesaleDrugOnsale/updateLogo | --action addWholesale → --action upload2Local → --action updateLogo | `logo` + `picUrlList` | 上传（主图 1 张，详情图 ≤10 张） | **编辑/复制** | `1`（一口价） | 行内改主图两步见 §1.3；上传 → §4.4 |
| **商品活动说明** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `descExt` | 文本框 | **编辑/复制** | `1`（一口价） | 提交后可复验生效 |
| **建议零售价** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `recommendedPrice` | 数字 | **编辑/复制** | `1`（一口价） | 请填写正整数 |
| **中包装数** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `midPack` | 数字 | **编辑/复制** | `1`（一口价） | 正整数 |
| **整件数量** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `wholePack` | 数字 | **编辑/复制** | `1`（一口价） | 正整数 |
| **条形码** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `barcode` + `hasBarcode` | 文本 | **编辑/复制** | `1`（一口价） | 3 模式：当前 / 新增 / 无需 |
| **优惠标签** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `tagList` | 多选 | **编辑/复制** | `1`（一口价） | 选项由 `allPpl` / `getWholesaleTags` 返回（见 §5.1）；本账号 9 项：无标签 / 新品 / 特惠 / 套餐 / 近效期特惠 / 运动员慎用 / 一口价 / 特价批购 / 追溯码专区；数组元素为标签 ID |
| **促销分类** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `promotionType` | 搜索选择（placeholder「搜索促销分类名称」） | **编辑/复制** | `1`（一口价） | 选项同标签族（见 §5.1），输入触发 `getWholesaleTags` |
| **商家店铺页排序** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `order` | 数字 | **编辑/复制** | `1`（一口价） | 整数，默认 `1000000`，越小越靠前；行内改排序口径不同，见 §5.4 |
| **推荐到橱窗** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `isTop` | 开关 | **编辑/复制** | `1`（一口价） | `0` / `1`，`1` = 推荐 |
| **橱窗排序** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `topOrder` | 数字 | **编辑/复制** | `1`（一口价） | 提交成功但服务端不生效 |
| **追溯码** | POST /scm-goods/wholesaleDrug/addWholesale | --action addWholesale | `isTraceCode` | 单选 | **编辑/复制** | `1`（一口价） | `isTraceCode` 整页可写；追溯码变更走弹窗申诉（`getChangeTraceCodeInfo`，§4.2），不在整页改 |

**提交与校验**

```bash
# 编辑
--action addWholesale --set mode=edit --payload-file <JSON> --confirm-write

# 复制（价格重填，必带 copyId=1；查重确认对应 checkExist=0）
--action addWholesale --set mode=copy --set copyId=1 --set checkExist=0 --payload-file <JSON> --confirm-write
```

**报错与处置见 §5.6。**

**复验**：`--action list --set searchInfo=<活动ID> --set status=-1 --set pageNo=1 --set pageSize=10`（接口 `/scm-goods/wholesaleDrug/wsList` 的执行器名为 `list`）

### 2.2 单品阶梯价明细

> 页面 9 个表单项，字段为起始数量 / 优惠价 / 区域 / 时间 / 图片等。8 列表 = 页面字段 / 服务器 / 执行器 / 参数 / 控件 / 可写操作 / 活动类型 / 说明。取数接口 `POST /scm-promotion/admin/singleCoupon/getLadderPriceInfo`（传 `id`），提交接口 `POST /scm-promotion/admin/singleCoupon/addLadderPrice`，同属 `/scm-promotion/admin/singleCoupon/` 接口族。参数列字段名与参数表「特价不可用券」章节的阶梯价 8 字段同源。

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **是否添加单品阶梯价** | POST /scm-promotion/admin/singleCoupon/addLadderPrice | --action addLadderPrice | `ifDisWs`（0/1） | 单选（是/否） | 新增/编辑 | `1`（一口价）/ `4`（特价） | 是否添加开关；选「否」表示删除阶梯价配置 |
| **促销起始数量（动态行）** | 同上 | --action addLadderPrice | `minCnt` / `minCnt2`（第1/第2阶梯，动态行） | 数字（可递增） | 新增/编辑 | `1` / `4` | 每阶梯起始数量；行标签带序号；点「添加阶梯」增加行；达到起始数量后购买单价立减为优惠价 |
| **优惠价** | 同上 | --action addLadderPrice | `disPrice` / `disPrice2` | 数字 | 新增/编辑 | `1` / `4` | 每阶梯优惠价；与起始数量一一对应 |
| **促销标题** | 同上 | --action addLadderPrice | `tagTitle` | 文本 | 新增/编辑 | `1` / `4` | 标题；提交时不随 payload 传递，仅用于展示 |
| **区域** | 同上 | --action addLadderPrice | `limitArea`（0不限/1限制）+ `areaCodes`（数组） | 单选（不限 / 限制区域） | 新增/编辑 | `1` / `4` | 区域编码；限制区域时取 `getAllAreaCode` 选项（§4.1） |
| **促销开始时间** | 同上 | --action addLadderPrice | `beginDate`（秒级时间戳） | 日期 | 新增/编辑 | `1` / `4` | 开始时间，提交传秒级时间戳 |
| **促销结束时间** | 同上 | --action addLadderPrice | `endDate`（秒级时间戳） | 日期 | 新增/编辑 | `1` / `4` | 结束时间，提交传秒级时间戳 |
| **促销期间列表图片** | 同上 | --action upload2Local → --action addLadderPrice | `tagPic` / `tagPicAudit`（先 upload2Local 得 URL） | 上传 | 新增/编辑 | `1` / `4` | 图片 URL；先上传得 URL（§4.4） |
| **确认添加/修改** | 同上 | --action addLadderPrice | `wholesaleId` + `disType=1`；编辑时另传 `id` | 按钮 | 新增/编辑 | `1` / `4` | 固定提交参数；提交 |

**提交 payload**：`{add:1, limitArea, areaCodes, tagDesc, beginDate, endDate, tagPic, minCnt, disPrice, wholesaleId, disType:1}`，公共参数 `ex=OnShelvesEditSingleTieredPricing`；第二阶梯追加 `minCnt2` / `disPrice2`；图片 `tagPic` 由 `upload2Local` 产出。`tagTitle` 仅展示不进 payload，时间传秒级时间戳。

```bash
--action addLadderPrice --set wholesaleId=<活动ID> --set add=1 --set disType=1 --set limitArea=0 --set minCnt=100 --set disPrice=10 --set beginDate=<秒级时间戳> --set endDate=<秒级时间戳> --confirm-write
```

### 2.3 单品送赠品明细

> 列表页 → 新增页 2 页；新增页 11 个表单项。提交走老 PHP multipart：`POST /provider.php/WsPromotion/addSingleFreeGift`，执行器暂未封装，需 `--path` 完整 URL 直调。

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **促销标题** | `POST /provider.php/WsPromotion/addSingleFreeGift` | 暂未封装，--path 直调 | `tag_title` | 文本（自动生成） | 新增/编辑 | `1` / `4` / `7`（⚠️行级）/ `71` | 按赠送配置自动生成 |
| **赠品商品选择** | 同上 | 暂未封装，--path 直调 | `send_ws`（1 赠送平台实际商品 / 0 仅文字说明）/ `gift_wholesale_id`（赠品ID，hidden） | 单选 + 按钮「选择赠品」 | 新增/编辑 | 同上 | — |
| **赠送活动配置** | 同上 | 暂未封装，--path 直调 | `send_ws_type`（0 累计买满一定数量赠送 / 1 每买满一定数量进行赠送） | 单选 | 新增/编辑 | 同上 | — |
| **买满（动态行）** | 同上 | 暂未封装，--path 直调 | `min_cnt_arr[]`（累计买满，最多 3 行）/ `min_cnt1`（每买满） | 数字 | 新增/编辑 | 同上 | 与「赠送」配对 |
| **赠送** | 同上 | 暂未封装，--path 直调 | `gift_cnt_arr[]` / `gift_cnt1` | 数字 | 新增/编辑 | 同上 | — |
| **赠品数量限制** | 同上 | 暂未封装，--path 直调 | 无独立字段；`dis_type`（hidden，初始 3，随 `send_ws` / `send_ws_type` 联动为 3 / 4 / 5） | 单选（按赠品可用库存 / 赠送数量上限） | 新增/编辑 | 同上 | — |
| **区域** | 同上 | 暂未封装，--path 直调 | `is_area_3`（0 不限 / 1 限制区域）/ `selectedAreaIds3`（hidden） | 单选 + 区域树 | 新增/编辑 | 同上 | 限制区域时取 `getAllAreaCode` 选项（§4.1） |
| **促销开始时间** | 同上 | 暂未封装，--path 直调 | `begin_date` | 日期 | 新增/编辑 | 同上 | 活动期间不可编辑 |
| **促销结束时间** | 同上 | 暂未封装，--path 直调 | `end_date` | 日期 | 新增/编辑 | 同上 | — |
| **活动图片** | 同上 | 暂未封装，--path 直调 | 图片 URL（multipart 表单字段） | 上传 | 新增/编辑 | 同上 | 需审核；APP 商品名前自动添加前缀 |
| **确认添加/修改** | 同上 | 暂未封装，--path 直调 | URL：`wholesale_id` / `type` / `id`；multipart 全量表单字段（含 `dis_type`） | 按钮 | 新增/编辑 | 同上 | 提交到 iframe 当前 URL 本身 |

### 2.4 限时特价明细

> 页面 15 个表单项。档位字段名 `price{priceType}` 由 `getPriceTypes` 动态拼接（本账号 price1/2/7/8/9），表单含 price1~price9 全集、档位价取 `getPriceTypes` 返回项；与整页 `unitPrice{priceType}` 同理但前缀是 price（见 §5.1）。提交走三步链 `editTimeLimitLeyoRuleCheck` → `editTimeLimitCheck` → `editTimeLimit`（`POST /scm-promotion/admin/wsPromotion/editTimeLimit`），公共参数 `ex=EditLimitedTime`，执行器暂未封装，需 `--path` 直调。`beginDate` / `endDate` 为秒级时间戳，`id=-1` 表示新增，价格字段传字符串（与整页 `addWholesale` 传数字不同）；执行器须用 `--set 'price=json:"5.72"'` 传字符串，直接 `--set price=5.72` 会变 float。

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 可写操作 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|---|
| **商品** | `POST /scm-promotion/admin/wsPromotion/editTimeLimit` | 暂未封装，--path 直调 | `wholesaleId`（URL 用 `wsId`） | 文本 | 新增 | `1` / `4` / `10` / `7`（⚠️行级）/ `71` | 显示「活动ID;商品名」 |
| **开始时间 / 结束时间** | 同上 | 暂未封装，--path 直调 | `beginDate` / `endDate`（秒级时间戳） | 日期（仅整点） | 新增 | 同上 | 提交与前置校验均传秒级时间戳；仅支持整点设置 |
| **单体活动价** | 同上 | 暂未封装，--path 直调 | `price` | 数字 | 新增 | 同上 | 基础价；提交传字符串 |
| **连锁活动价** | 同上 | 暂未封装，--path 直调 | `chPrice` | 数字 | 新增 | 同上 | 基础价；提交传字符串 |
| **各档位价（动态字段）** | `POST /scm-promotion/admin/wsPromotion/editTimeLimit`（提交）<br>`POST /scm-goods/wholesaleDrug/getPriceTypes`（档位取数） | 提交暂未封装，--path 直调；档位 `--action getPriceTypes` | `price{priceType}`（含 price1~price9 全集） | 数字 | 新增 | 同上 | 字段名 `price{priceType}` 由 `getPriceTypes` 动态拼接（本账号 price1/2/7/8/9，对应 1偏远省份价 / 2省内价 / 7周边省份价 / 8KA价 / 9含税成本价）；表单含 price1~price9 全集、档位价取 `getPriceTypes` 返回项；提交传字符串；与整页 `unitPrice{priceType}` 同理但前缀是 price（见 §5.1） |
| **是否限购** | 同上 | 暂未封装，--path 直调 | `limit`（布尔；关闭时 `newMaxAmountPerStore=0`） | 单选（是/否） | 新增 | 同上 | — |
| **每店限购** | 同上 | 暂未封装，--path 直调 | `newMaxAmountPerStore` | 数字（默认 disabled） | 新增 | 同上 | 「是否限购」选「是」后启用 |
| **活动总量** | 同上 | 暂未封装，--path 直调 | `stockType`（0 按实际库存 / 1 固定库存）/ `surplusStock`（固定库存时填，空置 0） | 单选（按实际库存 / 固定库存） | 新增 | 同上 | — |
| **是否可用券** | 同上 | 暂未封装，--path 直调 | `isCoupon`（提交布尔 `true`/`false`；前置校验 `0`/`1`） | 单选（是/否） | 新增 | 同上 | — |
| **排序** | 同上 | 暂未封装，--path 直调 | `order` | 数字 | 新增 | 同上 | 默认 `1000000` |
| **效果图** | 同上 | 暂未封装，--path 直调 | 图片 URL | 上传（3 处） | 新增 | 同上 | 商品详情页 / 药采购列表页 / 供应商店铺列表页 |
| **倒计时样式** | 同上 | 暂未封装，--path 直调 | `wsType`（1 有倒计时 / -1 无倒计时；提交前 >0 置 1）；URL `countDownType=1` 控制初始选中 | 单选（有倒计时 / 无倒计时） | 新增 | 同上 | — |
| **确认提交** | 同上 | 暂未封装，--path 直调 | 三步链：① `editTimeLimitLeyoRuleCheck` ② `editTimeLimitCheck` ③ `editTimeLimit`；前两步 payload：`{beginDate, endDate, chPrice, price, price1/2/7/8/9, wholesaleId, isCoupon(0/1)}` + `ex=EditLimitedTime`；`editTimeLimit` payload：`{beginDate(秒级时间戳), endDate(秒级时间戳), id:-1, isCoupon(true/false), limit(true/false), manualSyncPrice:1, newMaxAmountPerStore:0, order(整数), price(字符串), price1/2/7/8/9(字符串), chPrice(字符串), stockType:0, surplusStock:0, wholesaleId, wsType:1}` + `ex=EditLimitedTime` | 按钮 | 新增 | 同上 | `beginDate` / `endDate` 为秒级时间戳；`id=-1` 新增；价格字段传字符串（与整页 `addWholesale` 传数字不同） |

## 3. 独立参数明细

**一个字段一个接口，提交即生效，无二次确认。**

| 列 | 说明 |
|---|---|
| 页面字段 | 页面上的字段名 |
| 服务器 | 真实接口 |
| 执行器 | CLI 执行器 |
| 参数 | 请求体必填项 |
| 控件 | 页面控件 |
| 活动类型 | 适用活动类型 |
| 说明 | 返回值与规则 |

### 3.1 app显示

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **排序数字** | POST /scm-goods/wholesaleDrug/editOrder | --action editOrder | `id` + `order`（字符串） | 数字（蓝色可点） | 全部 | 返回 `40001 修改成功`；`id` 是活动ID，`order` 是字符串；默认 `1000000`，越小越靠前 |
| **图片预览** | — | — | 无 | 缩略图 | 全部 | 前端渲染，无接口 |
| **主图** | POST /scm-base/common/upload2Local → POST /scm-goods/wholesaleDrugOnsale/updateLogo | --action upload2Local → --action updateLogo | ① `--file` ② `wholesaleId(活动id)` + `logo(图片URL)` | 上传（1 张） | 全部 | 两步；`updateLogo` 用 `wholesaleId`；见 §1.3；上传 → §4.4 |
| **编辑** | — | — | `wholesaleId`（URL） | 链接 | 一口价 / 特价 / 赠品 / 拼团 / 诊所 | 跳 `fixed-price-shelf`；同时触发 `getSettingInfo` / `getWholesale` / `getSubsidyWholesale` |
| **更多** | — | — | — | 下拉 | 一口价 / 特价 / 赠品 / 拼团 / 诊所 | 6 子项：单品阶梯价（§1.6）/ 单品送赠品（§1.7）/ 限时特价（§1.8）/ 视频（§1.9）/ 上传药检 / 查看追溯码；批购包邮无。其中单品阶梯价 / 单品送赠品 / 限时特价 / 视频为 4 个独立入口（§1.6~§1.9）；上传药检 / 查看追溯码为附属操作 |

```bash
# 改排序
--action editOrder --set id=<活动ID> --set 'order=json:"<字符串数字>"' --confirm-write

# 改主图（两步）
--action upload2Local --file <本地图片> --confirm-write
--action updateLogo --set wholesaleId=<活动ID> --set logo=<①返回的URL> --confirm-write
```

### 3.2 销售价格

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **库存图标** | POST /scm-goods/wholesaleDrug/editStock2 | --action editStock2 | `id` + `drugId` + `manualSyncStock` + `wholesaleType` + `drugStock` | 图标 → 弹窗 | 一口价 / 特价 / 批购包邮 / 普通拼团 / 诊所（赠品无） | `drugId` 取 `getWholesale` 的 `data.wholesaleInfo.drugId`；`manualSyncStock=1` 时 `drugStock` 生效为库存值；返回 `40001 提交成功` |
| **单店上限** | — | — | — | 行内只读文本 | 全部 6 类均有该列 | SCM 无独立入口，转 PMS 可改（见 §5.4）；查看走 `getWholesale`（§5.5） |
| **改价** | POST /scm-goods/wholesaleDrug/editPrices | --action editPrices | `id` + 价格字段 | 价格列 | 一口价 / 特价 | `40003 请至网页端进行调价操作`，接口改价不可用 |

```bash
# 改库存
--action editStock2 --set id=<活动ID> --set drugId=<商品ID> --set manualSyncStock=1 --set wholesaleType=<类型> --set drugStock=<数量> --confirm-write
```

> 改价、改单店上限转 PMS，本文档不列其写命令；查看方法见 §5.5。

### 3.3 业务商圈

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **商圈查看** | POST /scm-goods/areaGroup/getAreaGroupForEdit → POST /scm-goods/areaGroup/getAreaCode | 暂未封装 | `areaGroupId(商圈id)`；`level` + `parentCode` + `maxLevel` | 链接 → 弹窗 | 一口价 / 特价 / 拼团 / 诊所 | 弹窗展示商圈名 / 描述 / 区域；同时触发 `getDeliveryProviderIds` |
| **供货对象查看** | POST /scm-goods/wholesaleDrugOnsale/getStoreTypeGroupInfo | 暂未封装 | 无 | 链接 → 弹窗 | 一口价 / 特价 / 拼团 / 诊所 | 展示供货对象名称 + 供货药店类型 |

**`wsInfo` 内部结构**：`clinicType` 固定 `0`；`id` 只能是活动ID；`wholesaleType` 是活动类型。写入时用 `updateAreaGroupId` / `updateStoreTypeGroup`，见 §1.4 / §1.5。

```bash
# 改商圈（先查选项，再提交）
--action getAreaGroupDropList
--path "https://scm.ysbang.cn/scm-goods/wholesaleDrugOnsale/updateAreaGroupId" \
  --set id=<目标商圈ID> --set 'wsInfo=json:[{"clinicType":0,"id":<活动ID>,"wholesaleType":1}]' \
  --confirm-write
```

> `--path` 必须传**完整 URL**（`https://...`），不能只传 `/scm-goods/...` 配 `--base`，否则会拼错。

### 3.4 备注说明

> **备注** = `wsDesc`（行内 `editWsDesc` 改，铅笔图标）；**商品活动说明** = `descExt`（整页 `addWholesale` 改，见 §2.1）。两者是不同字段，不可混用。

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 活动类型 | 说明 |
|---|---|---|---|---|---|---|
| **备注编辑图标** | POST /scm-goods/wholesaleDrug/editWsDesc | --action editWsDesc | `id` + `wsDesc` | 铅笔图标 → 文本框 | 全部 | 返回 `40001 修改成功`；字段名是 `wsDesc`，可空串清空；复验只能用 `wsList` |

```bash
--action editWsDesc --set id=<活动ID> --set wsDesc=<备注> --confirm-write
```

## 4. 辅助取数接口

**写操作的前置取数**：取选项、取当前值、级联下钻、上传得 URL。业务查询（查活动列表、采购明细）见 `scmzy_商品列表商品查询.md`。

### 4.1 选项列表（1 步，返回全量）

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 | 用途 |
|---|---|---|---|---|---|---|
| **商圈** | `POST /scm-goods/wholesaleDrug/getAreaGroupDropList` | `--action getAreaGroupDropList` | 无 | 无参，一次返回全量 | 商圈选项，元素含 `id` / `groupName` | §1.4、§2.1 |
| **供货对象组** | `POST /scm-goods/wholesaleDrug/getStoreTypeGroup` | `--action getStoreTypeGroup` | 无 | 无参 | 供货对象组选项 | §1.5、§2.1 |
| **价格档位** | `POST /scm-goods/wholesaleDrug/getPriceTypes` | `--action getPriceTypes` | 无 | 无参；`priceType` / `priceTypeName` / 档位动态返回；按 `getPriceTypes` 返回逐档生成，字段名动态拼接非固定清单（见 §5.1） | `[{priceType, priceTypeName, haveInvoice}]` | §2.1 价格、§2.4 限时特价 |
| **开单组合** | `POST /scm-goods/wholesaleDrug/getDeliverAlones` | `--action getDeliverAlones` | 无 | 无参 | 开单组合选项 | §2.1 开单信息 |
| **优惠标签 / 促销分类** | `POST /scm-promotion/admin/common/getWholesaleTags` | `--action getWholesaleTags` | 无 | 无参；与标签族 `allPpl` 共用数据源；优惠类型字典 `getDiscountType` | 标签选项（数组） | §2.1 优惠标签 |
| **供货对象类型** | `POST /scm-goods/wholesaleDrugOnsale/getStoreTypeGroupInfo` | 暂未封装 | 无 | 行内「供货对象：查看」触发 | 供货对象名称 + 供货药店类型 | §3.3 |
| **配送商** | `POST /scm-goods/wholesaleDrug/getDeliveryProviders`<br>`POST /scm-goods/wholesaleDrug/getProviderInfo4List2` | 暂未封装<br>`--action getProviderInfo4List2` | 无 | 上架页「配送商」下拉选项；`getProviderInfo4List2` 已封装 | 配送商选项 | §2.1 |
| **全部地区** | `POST /scm-goods/areaGroup/getAllAreaCode` | 暂未封装 | 无 | 阶梯价 / 送赠品页触发 | 全量地区编码 | §1.6 / §1.7 |

### 4.2 当前值（1 步，取某活动的现有配置）

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 | 用途 |
|---|---|---|---|---|---|---|
| **活动详情（编辑页）** | `POST /scm-goods/wholesaleDrug/getWholesale` | `--action getWholesale` | `mode=edit` + `wholesaleId(活动id)` | 全量字段作为整页编辑提交基础 | 全量字段 | §1.2 编辑 |
| **活动详情（复制页）** | 同上 | `--action getWholesale` | `mode=copy` + `wholesaleId(活动id)` | 全量字段作为复制提交基础 | 全量字段 | §1.1 复制 |
| **编辑页设置** | `POST /scm-goods/wholesaleDrug/getSettingInfo` | 暂未封装 | `wholesaleId(活动id)` | 编辑页初始化 | 设置信息 | §1.2 编辑 |
| **补贴活动信息** | `POST /scm-goods/leyoControlRule/getSubsidyWholesale` | 暂未封装 | `wholesaleId(活动id)` | 编辑页补贴信息 | 补贴信息 | §1.2 编辑 |
| **商圈详情** | `POST /scm-goods/areaGroup/getAreaGroupForEdit` | 暂未封装 | `areaGroupId(商圈id)` | 整数 | 商圈名 / 描述 / 区域 | §1.4 改商圈 |
| **阶梯价信息** | `POST /scm-promotion/admin/singleCoupon/getLadderPriceInfo` | `--action getLadderPriceInfo` | `id(活动ID)` | **用 `id`，不是 `wholesaleId`** | 阶梯价配置 | §1.6 阶梯价 |
| **追溯码信息** | `POST /scm-goods/drug/getChangeTraceCodeInfo` | 暂未封装 | `id(活动ID)` | 「查看追溯码」弹窗触发 | 追溯码信息 | §2.1 追溯码 |
| **视频详情** | `POST /scm-goods/LogInfo/getWholesaleVideoNew` | 暂未封装 | `wholesaleId` | 视频详情表单打开触发 | 视频配置 | §1.9 视频 |

**字段位置**

| 字段 | 位置 | 说明 |
|---|---|---|
| `wholesaleType` / `beginDate` / `endDate` / `status` | `data.wholesaleInfo` | 读这个子树 |
| 同名键（如 `wholesaleType`） | `data.drugInfo` | 恒为 `null`，读到 null 说明读错子树 |
| `wsDesc` | 只有 `wsList` 有 | `getWholesale` 三级结构均无此字段 |

### 4.3 地区级联（3 步）

**`level` 是「目标层级」，`parentCode` 是「上级编码」。**

| 步 | 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 |
|---|---|---|---|---|---|---|
| ① | 省级 | `POST /scm-goods/areaGroup/getAreaCode` | 暂未封装 | `level=0`<br>`maxLevel=3`<br>`parentCode=0` | 商圈弹窗打开即触发此步；`parentCode=0` 返回省级 | 省级列表 `[{areaCode, areaName, leaf}]` |
| ② | 市级 | 同上 | 暂未封装 | `level=1`<br>`parentCode=<省code>`<br>`maxLevel=3` | `parentCode` 取第 ① 步的 `areaCode` | 该省下的市 |
| ③ | 区县 | 同上 | 暂未封装 | `level=2`<br>`parentCode=<省或市code>`<br>`maxLevel=3` | `parentCode` 取省 code 或市 code | 区县列表 |

**约束**：`getAreaCode` 逐级下钻；`level=1` 返回市级，`level=2` 返回区县。

**用途**：§1.4 商圈区域勾选、§4.1 阶梯价/送赠品区域。

### 4.4 图片上传（产出 URL）

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 | 用途 |
|---|---|---|---|---|---|---|
| **图片** | `POST /scm-base/common/upload2Local` | `--action upload2Local` | `--file <本地图片>` | multipart 上传，只能用 `--file`；缺 `--file` 报 `PARAM_ERROR multipart 请求必须提供 --file` | 图片 URL | §1.3 改主图、§2.1 上传图片 |

## 5. 注意事项

### 5.1 动态字段说明

**字段名不写死；随接口返回动态拼接的字段，写文档与提交时都按接口口径处理。**

| 动态项 | 字段名 / 中文名 | 来源接口 / 数据来源 | 规则 |
|---|---|---|---|
| **各档位价（整页）** | `unitPrice{priceType}`：档位价；字段名/中文名/档位由 `getPriceTypes` 动态返回（本账号返回 1偏远省份价 / 2省内价 / 7周边省份价 / 8KA价 / 9含税成本价）；字段名动态拼接，非固定清单 | `POST /scm-goods/wholesaleDrug/getPriceTypes`（返回 `priceType` / `priceTypeName` / `haveInvoice`） | 前端按返回逐档生成 label=`priceTypeName`、name=`"unitPrice".concat(priceType)`；价格必填为固定校验（请填写价格）；前端按档位号 `5/6/8/9` 判断是否追加区间校验字段 `unitPrice{N}HaveCheck`（来自另一接口；本账号返回档位中仅 8/9 命中）；按 priceTypes 逐档回填；**禁止写死「KA价=unitPrice8」「含税成本价=unitPrice9」** |
| **各档位价（限时特价）** | `price{priceType}`：档位价；字段名由 `getPriceTypes` 动态拼接（本账号 price1/2/7/8/9，对应 1偏远省份价 / 2省内价 / 7周边省份价 / 8KA价 / 9含税成本价），提交 payload 含 price1~price9 全集 | `POST /scm-goods/wholesaleDrug/getPriceTypes`（档位取数） | 前端按返回逐档生成 label=`priceTypeName`、name=`"price".concat(priceType)`；与整页 `unitPrice{priceType}` 同理但前缀是 price（§2.4）；**禁止写死档位清单** |
| **配送商** | `deliveryProviderId` / UI「配送商」 | `getDeliveryProviders` / `getProviderInfo4List2`（§4.1） | 选项由接口返回，整数 ID |
| **业务商圈** | `areaGroupId` / UI「业务商圈」 | `getAreaGroupDropList`（§4.1） | 选项由接口返回，整数 ID |
| **供货对象** | `storetypeGpId` / UI「供货对象」 | `getStoreTypeGroup`（拼团供货对象同用此接口；`getStoreGroupList` 是控销组选项，对应 `restrictGroupId`）（§4.1） | 选项由接口返回，整数 ID |
| **优惠标签** | `tagList` / UI「优惠标签」 | `allPpl` / `getWholesaleTags`（§4.1） | 数组元素为标签 ID |
| **促销分类** | `promotionType` / UI「促销分类」 | 标签族 `allPpl` / `getWholesaleTags`；优惠类型字典 `getDiscountType`（§4.1） | 搜索选择，占位「搜索促销分类名称」 |
| **开单组合** | `deliverAlone` / UI「开单组合」 | `getDeliverAlones`（§4.1） | 选项列表由接口返回（本账号 20 项） |
| **app显示名称固定前缀** | `appNameType` + `drugNamePrefixConfig` / UI「app显示名称」「申请添加固定前缀」 | 商品详情返回字段 `drugNamePrefixConfig`（非独立接口） | 选「申请添加固定前缀」时须选前缀；前缀候选由该字段提供 |

> 字段名字面量（如 `unitPrice` / `chainPrice` / `areaGroupId`）在表单默认对象中固定；档位价字段的**字段名、中文名、档位**由 `getPriceTypes` 驱动，不写死档位清单；价格必填为固定校验（请填写价格），部分档位追加区间校验。

### 5.2 整页参数

> `addWholesale` 的提交 payload 无法按 §2 表格从零构造。
> `getWholesale` 返回的全量字段必须回填后再改；直接用返回字段过滤 `null` 提交会被拒绝。
> 不同商品/商圈的字段子集可能不同。

**payload-file 组装规则**：取 `--action getWholesale --print-data` 返回的 `data.wholesaleInfo` 子树（不是 `data.drugInfo`，后者同名键恒为 `null`），写成一个 JSON 对象；再覆盖要改的字段（`mode` / `copyId` / `checkExist` / 价格 / `startdate` / `enddate` 等）；作为 `--payload-file <路径>` 提交。字段值按 §2 口径（价格数字、日期字符串、时间戳整数）；`data.wholesaleInfo` 中的 `null` 字段不要手工删除，原样保留由服务端处理。

**整页提交特有（行内单字段接口不适用）**

| 项 | 要求 |
|---|---|
| **payload 完整性** | 必填项漏传会被服务端拒绝：`商品编码不能为空`（`provDrugCode`）/ `导单系数不能为空`（`provDrugFactor`）/ `开单组合不能为空`（`deliverAlone`）/ `请输入上架时间`（`startdate`） |
| **两种模式取数** | `mode=edit` 与 `mode=copy` 都传 `wholesaleId(活动id)` |
| **复制必带 `copyId=1`** | 缺了会被当普通提交；查重确认对应 `checkExist=0` |
| **时间跨度 ≤31 天** | 复制页 `enddate` 默认 `2038-01-01 23:59:59`，提交前必须改到开始 + ≤31 天 |
| **改价** | 转 PMS 可改（见 §5.4） |
| **`40042` 费率锁** | 提交触发 `40042 系统检测到您的价格费率可能发生变化` 时，重新打开编辑页重读费率后提交 |
| **`minAmount` 与 `step` 联动** | `minAmount` 必须是 `step` 的整数倍，否则 `40003` |
| **单店上限** | 编辑页 / 复制页均禁用；SCM `editMaxAmountPerStore` 不落库，转 PMS 可改（见 §5.4）；服务端下限 5；PMS `maxAmountPerStore=0` 不限 |
| **日期格式** | `startdate` / `enddate` 用 `YYYY-MM-DD HH:mm:ss`；`validDate` / `prodDate` 用 `YYYY-MM-DD`；`calculateBeginDate` 用时间戳 |
| **价格字段类型** | 传数字，不传字符串 |
| **档位字段名** | `unitPrice{priceType}` 的字段名 / 中文名 / 档位由 `getPriceTypes` 决定，不硬编码档位清单（见 §5.1）；价格必填为固定校验（请填写价格），部分档位追加区间校验 |
| **提交顺序** | `checkRecTypeAct` → `checkStoreGroupAct` → `checkMerpProvDrugCode` → `addWholesale` → `getStockOccupation` |
| **生效性** | 商品活动说明 `descExt`、推荐到橱窗 `isTop` 提交后生效；橱窗排序 `topOrder` 提交成功但值不变 |

### 5.3 独立参数

| 项 | 说明 |
|---|---|
| **参数名** | 行内活动级操作传 `id(活动id)`；`updateLogo` 传 `wholesaleId(活动id)`；`getLadderPriceInfo` 传 `id` |
| **生效** | 提交即生效，无二次确认 |
| **复验** | `--action list --set searchInfo=<活动ID> --set status=-1` 读对应字段 |
| **`wsDesc` 来源** | 只有 `wsList` 返回，`getWholesale` 三级结构均无此字段；复验备注必须用 `wsList` |
| **写后延迟** | 排序 / 备注 / 商圈 / 主图写后立即复验可能读到旧值，需等待后重试 |

### 5.4 写操作通用约束

| 项 | 要求 |
|---|---|
| **`--confirm-write`** | 执行器 `--action` 调用必须带，否则拒绝执行 |
| **参数类型** | 活动 ID 一律整数；`wsInfo` 是数组；`wholesaleType` 是整数。**`order` 两处口径不同**：整页 `addWholesale` payload 里是整数（§2.1）；行内 `editOrder` 接口是字符串，须用 `--set 'order=json:"999999"'` 传，直接 `--set order=999999` 会被转成整数 |
| **复验接口** | `POST /scm-goods/wholesaleDrug/wsList`（执行器 `--action list`）；`status=-1` 不含已结束 `status=7`；参数 `searchInfo=<活动ID>` + `status=-1` + `pageNo=1` + `pageSize=10` |
| **`getWholesale`** | 单店上限、供货对象用活动详情复验（`wsList` 不返回 `storetypeGpId` / `ifLimit` / `calculatePeriod`） |
| **库存改动** | 走 `editStock2`，整页编辑 `stockAvailable` 两页均禁用 |
| **单店上限改动** | SCM `editMaxAmountPerStore` 不落库，转 PMS `update_limit` 可改；下限 5，PMS `maxAmountPerStore=0` 不限 |
| **主图改动** | `updateLogo` 用 `wholesaleId`；传 `id` 报 `40004 must not be null` |
| **改价** | SCM `editPrices` 不可用，转 PMS `fastAdjustPriceBatch` 可改 |
| **PMS 类型口径** | PMS `wholeSaleType`：`1`=一口价、`2`=特价，批购包邮 / 整件购 / 随心购按默认 `1`。与 SCM `wholesaleType`（`1`/`4`/`7`/`8`/`10`/`71`）**不是同一套编码，不可互推** |
| **活动状态变更** | 下架 / 重上架 / 结束走 `scmzy_商品列表生命周期.md`，本文档不列状态变更命令 |

### 5.5 字段 → 写命令 → 复验对照

| 改什么 | 写接口 | 复验命令 | 复验字段来源 |
|---|---|---|---|
| 排序 | `editOrder` | `--action list --set searchInfo=<ID> --set status=-1` 或 `getWholesale` | `list.order` / `wholesaleInfo.order` |
| 备注 | `editWsDesc` | `--action list --set searchInfo=<ID> --set status=-1` | **只有 `wsList` 返回 `wsDesc`** |
| 库存 | `editStock2` | `--action getWholesale --set wholesaleId=<ID> --set mode=edit` | `wholesaleInfo.stockAvailable` |
| 单店上限 | 转 PMS `update_limit`（SCM 不落库） | `--action getWholesale --set wholesaleId=<ID> --set mode=edit` | `wholesaleInfo.maxAmountPerStore`；`ifLimit` 两读接口均不返回 |
| 价格 | 转 PMS `fastAdjustPriceBatch`（SCM 不可用） | `--action getWholesale --set wholesaleId=<ID> --set mode=edit` | `wholesaleInfo.unitPrice` / `chainPrice` / `unitPrice{priceType}` |
| 主图 | `upload2Local` → `updateLogo` | `getWholesale` 或列表缩略图 | `wholesaleInfo.logo` |
| 商圈 / 供货对象 | `--path` 直调 `updateAreaGroupId` / `updateStoreTypeGroup` | `getWholesale` | `wholesaleInfo.areaGroupId` / `storetypeGpId` |
| 单品阶梯价 | `--action addLadderPrice` | `getLadderPriceInfo --set id=<ID>` | 阶梯价配置 |
| 整页字段（有效期 / 批号 / 商品编码 / 活动说明等） | `addWholesale`（mode=edit 或 copy） | `getWholesale` | `wholesaleInfo.<字段>` |

> `list` 的 `status=-1` 不含已结束 `status=7`；已结束活动用 `getWholesale` 复验。

### 5.6 常见问题

| 现象 | 原因与处置 |
|---|---|
| `40003 请至网页端进行调价操作` | `editPrices` 改价被拒，转 PMS 可改（见 §5.4） |
| `40003 单个药店采购上限不能小于5` | 转 PMS 可改（见 §5.4），`maxAmountPerStore` 满足下限 ≥5 |
| `40004 是否不限只能0或1` | `ifLimit` 传 `0` 或 `1` |
| `40003 活动时间跨度不能超过31天，请修改后重新提交` | 复制页结束时间改到开始 + ≤31 天 |
| `40042 系统检测到您的价格费率可能发生变化` | 重新打开编辑页重读费率后提交 |
| `40004 请填写数字` / `请填写正整数` | 数字类字段传数字格式；`midPack` / `wholePack` 传正整数 |
| `40001 编辑采购活动成功！` | 编辑成功（`status=0`） |
| `40002 操作失败，请稍后再试` | 已结束 `status=7` 活动不能编辑 |
| `40001 修改成功` / `40001 提交成功` | 行内单字段接口写成功 |
| `40004 must not be null` | `updateLogo` 传了 `id`，改传 `wholesaleId` |
| `PARAM_ERROR multipart 请求必须提供 --file` | `upload2Local` 缺 `--file`，补上本地图片路径 |
| `40004 商圈有误` | 特殊商圈不可改，只能改普通商圈 |
| 排序 / 备注 / 商圈 / 主图复验读到旧值 | 写后延迟，等待后重试 |
| `topOrder` 提交后值不变 | 该字段提交成功但服务端不生效 |
