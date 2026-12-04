# scm_a2 委托配送商品 · 商品查询 · 自营

| 账号权限 | 仅自营 |

**本文档解决的问题**：委托配送商品板块的查询（14 项筛选、分页、排序）、两种导出、行内可点元素、6 个按钮操作（含写操作）。按「怎么查 → 返回什么 → 能点什么 → 怎么操作」组织；返回字段多时给获取方式，不内嵌大字段清单。

| 你能做什么 | 章节 |
|---|---|
| 查委托配送商品列表（14 项筛选 / 分页 / 排序） | §1.1 / §2.1 / §1.22 |
| 两种导出（主导出 / 导出业务商品） | §1.3 |
| 看懂返回结果的 15 列各由哪些字段拼成 | §1.2 |
| 表格行内所有可点元素（编辑 / 查看 / 不可点） | §3 |
| 6 个按钮操作（搜索 / 写操作 / 批量 / 导出） | §4 |
| 选项字典 / 返回字段 / 接口清单 / 坑 | §5 / §6 |

**改商品活动见 `scmzy_商品列表活动修改.md`；字段含义见 `scmzy_商品列表_参数表.md`。**

## 0. 总路由

### 0.1 章节导航

| 大类 | 子项 | 章节 | 一句话 |
|---|---|---|---|
| **查询与返回** | 列表查询 / 返回结果逐列 / 导出 | §1 | 查 + 返回 + 导出闭环 |
| **筛选参数明细** | 14 项筛选 / 数组写法 | §2 | 参数表 |
| **行内可点元素** | 编辑类 / 查看类 / 不可点 | §3 | 表格里每个能点的元素 |
| **按钮操作** | 6 个顶部按钮 | §4 | 逐个操作与写闭环 |
| **辅助取数** | 字典 / 字段对照 / 接口清单 | §5 | 前置与翻译 |
| **注意事项** | 参数约束 / 常见坑 / 写操作红线 | §6 | 规则 |

### 0.2 列含义

| 列 | 说明 |
|---|---|
| 服务器 | 真实接口 `POST /path`，可手工调 |
| 执行器 | CLI `--action <名>`；没有的写「暂未封装」 |
| 参数 | 请求体字段名 |
| 验证 | ✅ 可用 · ⚠️ 行为受限 · — 未确认 |

### 0.3 操作清单

| 操作 | 服务器 | 执行器 | 参数 | 验证 |
|---|---|---|---|---|
| **列表查询** | `POST /scm-goods/saleOthers/agentWholesaleList` | `--action list` | 见 §2.1 | ✅ |
| **主导出** | `POST /scm-goods/saleOthers/agentWholesaleExport` | `--action export` | 同筛选 + `handleList[]` | ✅ |
| **导出业务商品** | `POST /scm-goods/saleOthers/exportJqbWsInfo` | `--action exportJqbWsInfo` | 无业务参数 | ✅ |
| **推荐到列表** | `POST /scm-goods/saleOthers/setDeliveryOrder` | `--action setDeliveryOrder` | 见 §3.2.5 / §4.3 | ✅ |
| **改药品编码** | `checkDrugCode` → `changeDrugCode` | `--action checkDrugCode` / `changeDrugCode` | `provDrugCode` + `wholesaleId` | ✅ |
| **改导单系数** | `POST /scm-goods/saleOthers/changeProvDrugFactor` | `--action changeProvDrugFactor` | `provDrugFactor` + `wholesaleId` | ✅ |
| **改开单组合** | `POST /scm-goods/saleOthers/changeDeliverAlone` | `--action changeDeliverAlone` | `deliverAlone` + `wholesaleId` | ✅ |
| **改列表图片** | `POST /scm-goods/saleOthers/changeLogo` | 暂未封装 | `wholesaleId` + `file` | ⚠️ |
| **批量添加活动标签** | `getWholesaleTags` / `batchAddTag` | 暂未封装 | 见 §4.4 | ⚠️ |
| **导入更新排序** | `POST /scm-goods/saleOthers/batchUpdateSort` | 暂未封装 | 见 §4.6 | ⚠️ |
| **行内查看** | 路由 `batch-fs-shelf-detail` | — | `wholesaleId` + `mode=show` | ✅ |

> 公共参数 `ex=ConsignedGoods`（行内查看跳详情后 `ex=batchFsShelfDetail`）；执行器自动注入 `token` / `platform` / `version` / `ua` / `lastBuildTime`。

### 0.3.1 本板块与商品活动管理的边界

| 对象 | 本板块（委托配送商品） | 商品活动管理 |
|---|---|---|
| 页面 | `goods-consignment` | `goods-on-shelves` |
| 列表接口 | `/saleOthers/agentWholesaleList` | `/wholesaleDrug/wsList` |
| 范围 | 委托配送商品 | 自营商品活动 |
| 行内查看 | 跳 `batch-fs-shelf-detail` | 行内展开 |

> 委托配送商品在 PMS 活动管理查不到；两边是不同列表口径。

### 0.3.2 操作 × 可写性

| 操作 | 类型 | 执行器 | 可写性 |
|---|---|---|---|
| 列表查询 / 分页 / 排序 / 导出 | 读 | ✅ | 只读 |
| 推荐到列表（顶部按钮 / 行内排序铅笔） | 写 | ✅ | ✅ 可写，可逆 |
| 改药品编码（含前置校验） | 写 | ✅ | ✅ 可写，可逆 |
| 改导单系数 | 写 | ✅ | ✅ 可写，可逆 |
| 改开单组合 | 写 | ✅ | ✅ 可写，可逆 |
| 改列表图片 | 写 | 暂未封装 | ⚠️ 可写，`--path` 直调 |
| 批量添加活动标签 | 写 | 暂未封装 | ⚠️ 无移除能力，谨慎 |
| 导入更新排序 | 写 | 暂未封装 | ⚠️ 按商品编码批量匹配，谨慎 |
| 商圈 / 供货对象「查看」iframe | 读为主 | — | ⚠️ iframe 内有编辑能力，不在本板块接口 |
| 详情「查看」 | 读 | — | 只读 `mode=show` |

## 1. 查询与返回

### 1.1 列表查询

#### 1.11 怎么查

```bash
# 初始查询（无筛选）
--action list --set pageNo=1 --set pageSize=10

# 带筛选 + 排序
--action list --set status=json:[99] --set sort=1 --set pageNo=1 --set pageSize=10
```

入口：页面 `#/commodity-management/goods-consignment`，点「搜 索」直接发 `agentWholesaleList`（无弹窗）。初始态请求体各筛选键为 `void 0`（不提交），仅设置对应筛选后才出现。

**参数要点**：分页 `pageNo` + `pageSize`；`status` / `promotionTypeId` / `providerType` 为**数组**（用 `--set k=json:[...]`）；排序 `sort` 为标量 1~6（见 §1.22）；其余筛选为标量。完整 14 项见 §2.1。

#### 1.12 初始请求体

无筛选、公共参数省略：

```json
{"drugId":"","factory":"","drugCode":"","promotionType":"","providerId":"",
 "cashcowProviderName":"","cashcowProviderId":"","providerType":[],"status":[],
 "promotionTypeId":[],"pageNo":1,"pageSize":10}
```

> `wholesaleId` / `wholesaleRecommend` / `wholesaleType` / `saleType` / `provObject` 初始不提交，仅设置后出现。

### 1.2 返回结果逐列说明

`data` = `{pageNo, pageSize, totalRecord, totalPage, results[]}`；`results[]` 每行 **150 字段**（后端全量），页面渲染 15 列。150 是返回字段总数、15 是表头列数（一列由多字段拼成），前端从 150 中取约 25 个渲染到这 15 列。取全按 `pageNo` / `pageSize` 翻页，总数取 `data.totalRecord`。

#### 1.21 15 列 → 字段来源与可点元素

| 列 | 字段来源 | 行内可点元素 |
|---|---|---|
| `(复选框)` | — | 勾选（不发请求，激活批量按钮，见 §3.6） |
| **ID** | `id`（红色）、`cashcowProviderId`（红字，无则显示 `fullName`）、`virtualType===1` 显示「虚拟供应商」蓝 tag | 均不可点（纯文本） |
| **类型** | `wholesaleTypeStr` / `wholesaleTypeNum` | 不可点 |
| **商品信息** | `approval`（批准文号）、`drugId`、`pack`、`factory`、`specification` | 不可点（纯文本） |
| **商品管理** | `drugCode`（商品编码）、`provDrugFactor`（导单系数）、`deliverAlone`（开单组合）、`logo`（列表图片） | 4 个铅笔编辑图标（见 §3.2）+ 缩略图预览（见 §3.3） |
| **app 显示名称** | `drugName`、`promotionTitle`（红字，如「补贴自动生成拼团」） | 不可点（纯展示） |
| **销售价格** | `unitPrice`（单体价格）、`chainPrice`（连锁价格） | 不可点 |
| **业务商圈** | `areaGroupId`→商圈文本、`sgpId`+`providerId`→供货对象文本 | 2 个「查看」蓝链（iframe，见 §3.4） |
| **采购** | `orderNum`（人数）、`totalamount`（总量）、`totalCost`（金额） | 不可点（纯文本） |
| **排序** | `recommendToDp` / `dpOrder`：「未推荐」或「已推荐到列表N」 | 铅笔编辑图标（见 §3.2.5） |
| **活动状态** | `statusName` | 不可点 |
| **库存** | `stockAvailable` | 表头可排序（见 §1.22） |
| **近30天总销量** | `monthWs` | 表头可排序（见 §1.22） |
| **剩余库存天数** | `daysStockTogo` | 表头可排序（见 §1.22） |
| **详情** | — | 「查看」蓝链，跳详情（见 §3.4.3） |

#### 1.22 表格排序

仅「库存」「近30天总销量」「剩余库存天数」3 列可排序，请求体增加标量参数 `sort`，点击后 `pageNo` 重置为 1，取消排序不提交该 key。下表按 `sort` 编码顺序列出，与 §1.21 的列显示顺序不同，按列名对应取值。

| 列 | 升序 `sort` | 降序 `sort` |
|---|---|---|
| 库存（`stockAvailable`） | `1` | `2` |
| 剩余库存天数（`daysStockTogo`） | `3` | `4` |
| 近30天总销量（`monthWs`） | `5` | `6` |

### 1.3 导出

#### 1.31 主导出（agentWholesaleExport）

1. 点「导 出」→ 弹确认框「确定要导出吗？」（`取 消` / `确 定`），只点导出不发请求。
2. 点「确 定」→ 发 `POST /scm-goods/saleOthers/agentWholesaleExport`，请求体 = 当前全部筛选参数 + `handleList[]`（选中行 ID 列表，空=按筛选全量）。
3. 返回 `responseType=blob`，直接 `<a download>` 存文件——**同步文件流**，不进导出任务列表、无 `recordId`。带筛选或不带筛选均返回 binary，用 `--out` 保存：

```bash
--action export --set status=json:[99] --out <文件.xlsx>
```

> 大文件生成慢时 UI 可能表现得像异步；以返回形态为准：响应是 binary 即同步存文件。

#### 1.32 导出业务商品（exportJqbWsInfo）

点「导出业务商品」→ **无确认框**，直接发 `POST /scm-goods/saleOthers/exportJqbWsInfo`，body **仅公共参数**（无筛选、无 handleList）。返回 `application/vnd.ms-excel`，文件名「符合JQB条件的活动.xlsx.xlsx」，**同步下载**。

```bash
--action exportJqbWsInfo --out <文件.xlsx>
```

#### 1.33 导出 43 列

主导出 xlsx 表头 43 列（列名即系统中文名）：活动ID / 活动类型 / 活动状态 / 商品ID / 商品编码 / 商品名称 / 批准文号 / 规格 / 厂家 / 单位 / app显示名称 / 通用名 / 拼团主题 / 单体省内价(拼团单体价) / 单体周边价 / 单体偏远价 / 连锁省内价(拼团连锁价) / 连锁周边价 / 连锁偏远价 / 导单系数 / 购买倍数 / 起订量/起拼数量 / 限购周期 / 周期内单店限购数 / 库存 / 剩余库存天数 / 有效期至 / 生产日期 / 业务商圈 / 供货对象 / 委托方 / 开单组合 / 是否控销 / 控销组 / 经营范围 / 采购大类 / 采购亚类 / 采购子类 / 排序 / 采购上限 / 近30天总销量 / 联络人id / 虚拟供应商。

> 价格档位数量随账号配置变化，不假定档数；不同体系/账号档位编号不同，一律运行时按 `getPriceTypes` 口径处理。

## 2. 筛选参数明细

### 2.1 委托配送商品列表明细（14 项筛选）

| 页面字段 | 服务器 | 执行器 | 参数 | 控件 | 说明 |
|---|---|---|---|---|---|
| **商品** | POST /scm-goods/saleOthers/agentWholesaleList | --action list | `drugId` | 文本框（placeholder `商品名称/商品ID`） | — |
| **活动ID** | 同上 | 同上 | `wholesaleId` | 文本框 | 初始态无此 key，设置后出现 |
| **厂家** | 同上 | 同上 | `factory` | 文本框 | — |
| **商品编码** | 同上 | 同上 | `drugCode` | 文本框（placeholder `供应商商品编码`） | — |
| **摇钱树联络人ID** | 同上 | 同上 | `cashcowProviderId` | 文本框 | `cashcowProviderName` 初始即空且不联动 |
| **已推荐到列表** | 同上 | 同上 | `wholesaleRecommend` | 单选下拉 | 已推荐=`1`、未推荐=`0`（静态） |
| **活动类型** | 同上 | 同上 | `wholesaleType` | 单选下拉（可搜索） | 标量；见 §2.1.1 |
| **销售类型** | 同上 | 同上 | `saleType` | 单选下拉 | 单品销售=`1`、套餐销售=`2`（静态） |
| **供货对象** | 同上 | 同上 | `provObject` | 单选下拉 | 全部供应=`1`、连锁=`2`、非连锁=`3`（静态） |
| **促销类型** | 同上 | 同上 | `promotionType` | 单选下拉 | 全部=`""`、新品=`1`、特价=`2`、套餐=`3`（静态） |
| **委托方** | 同上 | 同上 | `providerId` | 单选下拉 | 标量；动态字典 `listDrugProvider`（§5.1） |
| **活动状态** | 同上 | 同上 | `status` | 多选下拉 | 数组；见 §2.1.2 |
| **主题** | 同上 | 同上 | `promotionTypeId` | 多选下拉 | 数组；动态字典 `getAgentWholesalePromotion`（§5.1） |
| **乐药特推 / 摇钱树** | 同上 | 同上 | `providerType` | 两个复选框 | 数组；乐药特推=`1`、摇钱树=`2`，同选=`[1,2]` |

#### 2.1.1 活动类型（wholesaleType）

当前页面下拉 10 项：

一口价`1` / 秒杀`2` / 折扣活动`3` / 不可用券`4` / 限时特价(可用商家券)`5` / 限时特价(不可用商家券)`6` / 拼团`7` / 批购包邮`8` / 乐药分销`9` / 赠品`10`。

> 前端源码另有 `{label:"连锁包邮", value:11}`，当前页面下拉未出现；按运行时下拉实际选项取值，不硬编码源码常量。

#### 2.1.2 活动状态（status）

多选数组，全量值：缺货下架`103` / 进行中`99` / 未启动`100` / 已结束`101` / 审核不通过（不可再次申请）`7` / 审核不通过（可再次申请）`8` / 资质待审核`9` / 未上架`10`。

```bash
--set status=json:[99]          # 进行中
--set status=json:[99,100]      # 多状态
# 不传 = 全部状态
```

### 2.2 数组参数写法

| 参数 | 类型 | 写法 |
|---|---|---|
| `status` | 数组 | `--set status=json:[99]` |
| `promotionTypeId` | 数组 | `--set promotionTypeId=json:[3783]` |
| `providerType` | 数组 | `--set providerType=json:[1,2]` |
| 其余筛选 | 标量 | `--set k=v` |

> 数组参数不传=全部；标量参数初始不提交，设置后出现。

## 3. 行内可点元素

> 表格里每个能点的元素。按「编辑类 / 查看类 / 复选框 / 不可点」分组。

### 3.1 行内元素总表

| 元素 | 位置 | 类型 | 接口 / 去向 | 可写 |
|---|---|---|---|---|
| 编辑内码铅笔 | 商品管理 | 编辑 | `checkDrugCode` → `changeDrugCode` | ✅ |
| 导单系数铅笔 | 商品管理 | 编辑 | `changeProvDrugFactor` | ✅ |
| 开单组合铅笔 | 商品管理 | 编辑 | `changeDeliverAlone` | ✅ |
| 列表图片铅笔 | 商品管理 | 编辑 | `changeLogo`（multipart） | ⚠️ 未封装 |
| 列表图片缩略图 | 商品管理 | 预览 | 前端 base64 浮层，无接口 | 否 |
| 商圈「查看」 | 业务商圈 | iframe | `/provider.php/Info/editAreaGroup` | iframe 内可编辑 |
| 供货对象「查看」 | 业务商圈 | iframe | `/provider.php/Distributor/editStoreTypeGroup` | iframe 内可编辑 |
| 排序铅笔 | 排序 | 编辑 | `setDeliveryOrder` | ✅ |
| 详情「查看」 | 详情 | 跳转 | 路由 `batch-fs-shelf-detail` | 只读 |
| 行首复选框 | 左侧 | 前置 | 不发请求，激活批量按钮 | 前置 |
| 表头排序图标 | 库存/销量/天数 | 查询 | `agentWholesaleList` + `sort` | 只读 |
| 商品编码文字 / app显示名称 / 采购列 / ID | — | 不可点 | — | 否 |

### 3.2 编辑类（铅笔图标）

#### 3.2.1 编辑内码（商品编码）

点击「商品编码」旁铅笔（`title=编辑内码`）→ 弹窗「修改供应商商品编码」（文本框预填当前编码，按钮 `取 消` / `提 交`）。提交链：

1. `POST /scm-goods/saleOthers/checkDrugCode` `{provDrugCode, wholesaleId}`：`checkDrugCode` 是 `changeDrugCode` 的**前置校验**；值未变提示「内码一样，无须修改！」并终止；值已存在弹「商品编码已存在，是否继续？」确认后继续。
2. 确认后 `POST /scm-goods/saleOthers/changeDrugCode` `{provDrugCode, wholesaleId}`。

> 商品编码文字本身不可点，只有铅笔可点。

#### 3.2.2 改导单系数

铅笔 `title=编辑导单系数` → 弹窗「修改导单系数」，单个数字输入（预填当前值，约束 `min=0`、`precision=3`、`step=0.001`）。提交 `POST /scm-goods/saleOthers/changeProvDrugFactor` `{provDrugFactor, wholesaleId}`。

#### 3.2.3 改开单组合

铅笔 `title=编辑开单组合` → 弹窗「修改开单组合」，可搜索单选下拉（当前值「正常开单」）。选项来自 `POST /scm-goods/wholesaleDrug/getDeliverAlones`（`desc`→显示、`deliverAlone`→提交值），页面加载预取、打开弹窗不再请求。提交 `POST /scm-goods/saleOthers/changeDeliverAlone` `{deliverAlone, wholesaleId}`。

> UI 列名/弹窗标题均为「开单组合」，接口名 `changeDeliverAlone`（改独立配送）为同一操作的接口口径。

#### 3.2.4 改列表图片

铅笔 `title=编辑列表图片` → 弹窗「修改列表图片」（点击上传 + `input type=file`）。提交 `POST /scm-goods/saleOthers/changeLogo`（multipart）`{wholesaleId, file}`。执行器未封装，用 `--path` + `--content-type multipart` + `--file` 直调：

```bash
--path "https://scm.ysbang.cn/scm-goods/saleOthers/changeLogo" --method POST --content-type multipart --file <图片路径> --set wholesaleId=<活动ID> --confirm-write "说明"
```

> **注意**：`--content-type form` 是 urlencoded、不传文件，会返回 `40002`；必须用 `multipart`。
> **还原**：每次上传生成新图片 URL（原 URL 不会恢复），改前先从列表 `logo` 字段下载原图、按活动 ID 命名保存；还原时重传该原图，图片内容即回到原样（可下载比对 md5 确认）。

#### 3.2.5 排序铅笔（推荐到列表）

排序列显示「未推荐」或「已推荐到列表N」，旁铅笔 `title=编辑列表排序` → 弹窗「推荐到商品列表」（预填当前 `recommendToDp` / `dpOrder`）。提交 `POST /scm-goods/saleOthers/setDeliveryOrder` `{dpOrder, recommendToDp, wholesaleIdList:[当前行id]}`。顶部「推荐到列表」按钮是同接口、传勾选 ID 数组（见 §4.3）。

### 3.3 图片缩略图预览

点列表图片缩略图 → ant-design 图片预览浮层（只读），图片来自 `img.ysbang.cn`，**前端实现，无接口、无写操作**。

### 3.4 查看类（iframe 与跳转）

#### 3.4.1 商圈「查看」

蓝链「查看」→ 全屏 iframe（`showCloseIcon=false`，操作成功后刷新列表）：

```
/provider.php/Info/editAreaGroup?area_group_id=<areaGroupId>&scan=1&usedForWeb=1
```

非 `/scm-goods/` API，是页面导航；`area_group_id` 取行 `areaGroupId`。

#### 3.4.2 供货对象「查看」

蓝链「查看」→ 660×400 iframe：

```
/provider.php/Distributor/editStoreTypeGroup?storeTypeId=<sgpId>&provider_id=<providerId>&scan=1&usedForWeb=1
```

`storeTypeId` 取行 `sgpId`，`provider_id` 取行 `providerId`。两个 iframe 内具备编辑能力，但不在本板块 `/scm-goods/` 接口范围。

#### 3.4.3 详情「查看」

点「查看」→ 不弹窗，直接跳路由：

```
#/commodity-management/batch-fs-shelf-detail?wholesaleId=<ID>&mode=show&deliverFlag=1&rootName=ConsignedGoods
```

跳转后触发 `POST /scm-goods/freeShipping/getWholesale`（`wholesaleId` + `wholesaleType` + `ctype=1` + `mode=show` + `deliverFlag=1` + `ex=batchFsShelfDetail`）、`POST /scm-goods/leyoControlRule/getSubsidyWholesale`（`id=<活动ID>`），并预取约 20 个只读取数接口；`mode=show` 只读。

### 3.5 不可点元素

以下均为纯文本，点击无反应：商品编码文字、app 显示名称及其红字（`promotionTitle`，如「补贴自动生成拼团」）、采购列（人数/总量/金额）、ID 列（活动 ID、红字 `cashcowProviderId`、虚拟供应商 tag）、类型列、活动状态列、销售价格列。

### 3.6 行首复选框（批量前置）

勾选本身不发请求，激活顶部按钮行为：

- 「推荐到列表」→ 弹窗，是否推荐默认否、排序输入框空。
- 「批量添加促销分类」→ 弹窗「批量添加活动标签」，打开时发 `getWholesaleTags`。
- 「导 出」→ 确认框 → `agentWholesaleExport`，`handleList` = 已勾选 ID 数组。
- 未勾选点前两个按钮分别提示「至少选择一个活动进行操作！」「亲，请先勾选需要添加促销分类的活动哦！」。

## 4. 按钮操作

> 页面 6 个顶部按钮，逐个说明。

### 4.1 按钮总表

| 按钮 | 接口 | 读写 | 交互 |
|---|---|---|---|
| 搜 索 | `agentWholesaleList` | 读 | 无弹窗 |
| 推荐到列表 | `setDeliveryOrder` | 写 | 弹窗，需勾选 |
| 批量添加促销分类 | `getWholesaleTags` / `batchAddTag` | 读+写 | 弹窗，需勾选 |
| 导 出 | `agentWholesaleExport` | 读 | 确认框 |
| 导入更新排序 | `batchUpdateSort` | 写 | 弹窗 + 文件上传 |
| 导出业务商品 | `exportJqbWsInfo` | 读 | 无确认框，直接下载 |

### 4.2 搜索

点「搜 索」刷新表格，无弹窗，发一条 `POST /scm-goods/saleOthers/agentWholesaleList`（请求体 = 全部筛选 + 分页 + 公共参数）。

### 4.3 推荐到列表（setDeliveryOrder）

弹窗「推荐到商品列表」：是否推荐（radio 是=`1`/否=`0`）、排序（`dpOrder` 数字）。

```json
{"dpOrder":2000, "recommendToDp":1, "wholesaleIdList":[1454073284]}
```

| 参数 | 说明 |
|---|---|
| `recommendToDp` | `1`=推荐至配送平台，`0`=否 |
| `dpOrder` | 配送端展示排序值 |
| `wholesaleIdList` | 活动 ID 列表（数组）；顶部入口传勾选 ID，行内铅笔传当前行 ID |

> 可逆操作：记录原值 → 改测试值 → 验证 → 改回原值 → 复验。见 §6.3。

### 4.4 批量添加促销分类

点按钮 → 弹窗「批量添加活动标签」，打开时发 `POST /scm-goods/saleOthers/getWholesaleTags`（body 仅公共参数）取标签选项。表单：活动标签（单选可搜索，必填）、排序（数字，必填）。提交 `POST /scm-goods/saleOthers/batchAddTag`：

```json
{"listOrder":10, "tagId":248505, "wholesaleIdList":[25219487]}
```

| 参数 | 说明 |
|---|---|
| `tagId` | 标签 ID（`data[].id`，来自 `getWholesaleTags`；`tagName` 为显示名） |
| `listOrder` | 排序值 |
| `wholesaleIdList` | 勾选活动 ID 数组 |

```bash
--path "https://scm.ysbang.cn/scm-goods/saleOthers/batchAddTag" --method POST --set tagId=248505 --set listOrder=10 --set wholesaleIdList=json:[25219487] --confirm-write "批量添加成功！"
```

> **不可逆**：本板块无移除/取消标签能力，加标签后无法在本页撤销，提交前确认标签与勾选。执行器未封装 `batchAddTag` / `getWholesaleTags`，需 `--path` 直调。
> **复验**：详情页 `getWholesale` 的 `wholesaleInfo.tagList` 含所加标签 ID 即生效（列表接口不返回标签）。

### 4.5 导 出

见 §1.31（确认框 + `handleList` + 同步文件流）。此处不重复。

### 4.6 导入更新排序

点按钮 → 弹窗「批量导入修改排序」：文件上传 + 模板下载（静态路径 `/uploads/excelTemplate/importUpdateSort.xlsx`，sheet「绪论」，两列「商品编码」「排序」）+ 更新方式单选（`updateType=0` 本公司商品编码 / `1` 用活动ID更新）。单次不超过 5000 条，Excel 2007 格式。提交 `POST /scm-goods/saleOthers/batchUpdateSort`（multipart：`file` + `updateType` + 公共参数）。

```bash
# multipart 字段：file=<xlsx>, updateType, token/platform/version/ua/ex...
# updateType=0：模板两列「商品编码/排序」，第一列填商品编码 → 按编码批量匹配（一个编码多条会同时改多条）
# updateType=1：同一模板第一列填活动ID → 按活动ID单条精准（结果弹窗「成功更新导入的1条记录」）
```

执行器未封装此接口，用 `--path` + `--content-type multipart` + `--file` 直调（返回 `countSuccess`）：

```bash
--path "https://scm.ysbang.cn/scm-goods/saleOthers/batchUpdateSort" --method POST --content-type multipart --file <xlsx> --set updateType=1 --confirm-write "说明"
```

> **注意**：`--content-type form` 是 urlencoded、不传文件，会返回 `40002`；必须用 `multipart`。
> **还原**：改前记 `dpOrder` 原值，上传一份还原 Excel（同 ID / 原排序值）再导一次即还原，复验 `dpOrder` 回到原值。见 §6.3。

### 4.7 导出业务商品

见 §1.32（无确认框、无业务参数、同步下载）。此处不重复。

## 5. 辅助取数接口

### 5.1 选项字典

| 字典 | 接口 | 执行器 | 参数 | 用途 |
|---|---|---|---|---|
| 委托方 | `POST /scm-goods/saleOthers/listDrugProvider` | `--action listDrugProvider` | `pageNo=1` + `pageSize=1000` | 委托方下拉（动态，`data.results[]`，13030 条） |
| 主题 | `POST /scm-goods/saleOthers/getAgentWholesalePromotion` | `--action detail` | 见接口返回 | 主题下拉（动态，66 项，`promotionTypeId`/`promotionTitle`） |
| 门店运营类型 | `POST /scm-goods/saleOthers/getStoreOpType` | `--action getStoreOpType` | 无 | 页面加载预取 |
| 开单组合选项 | `POST /scm-goods/wholesaleDrug/getDeliverAlones` | 暂未封装 | — | 开单组合下拉（10 项） |
| 活动标签 | `POST /scm-goods/saleOthers/getWholesaleTags` | 暂未封装 | 无 | 批量添加促销分类弹窗 |

> 委托方、主题为**动态字典**（页面加载预取，打开下拉不再发请求），选项值随账号/数据变化，不硬编码。其余下拉为前端静态。

### 5.2 返回结果的字段对照

列表 `results[]` 每行 150 字段，前端取约 25 个渲染到 15 列。完整键名按分组：

| 分组 | 字段 |
|---|---|
| 商品标识 | `id` `wholesaleName` `fullName` `drugId` `cnName` `commonName` `drugName` `drugNamePrefix` `factory` `brand` `pack` `specification` `drugCode` `unit` `midPack` `wholePack` `approval` `imageUrl` `logo` `descExt` 等 |
| 委托配送标识 | `recommendToDp` `dpOrder` `deliverAlone`/`deliverAloneStr` `provDrugFactor` `deliverType`/`deliverTypeStr` `deliveryProviderId` `warehouseCode` `parentId` `deliverTime` |
| 价格 | `recommendPrice` `unitPrice` `currentPrice` `oldPrice` `chainPrice` `disPrice` `unitPrice1`~`unitPrice9` |
| 状态 | `status` `statusName` `stockAvailable` `stockFlag` `isRestrict`/`isRestrictStr` `timeLimitsOn` 等 |
| 统计 | `orderNum` `orderAmount` `monthWs` `daysStockTogo` `order` `topOrder` 等 |
| 活动/促销 | `wholesaleType`/`wholesaleTypeNum`/`wholesaleTypeStr` `promotionType` `promotionTitle` `minAmount` `maxAmount` `step` `beginDate` `endDate` 等 |
| 分组/商圈 | `areaGroupId` `groupName` `storetypeGpId` `sgpId` `restrictGroupId`/`restrictGroupIdStr` 等 |
| 供应商/合作 | `providerId` `providerName` `cashcowProviderId` `cashcowProviderName` `saleType` `provObject` `wsDesc` 等 |

> `wholesaleId` 不是响应 key（活动 ID 即 `id`）。字段中文含义按数据库字段对照（`scmzy_商品列表_参数表.md`），此处只列键名分组。

### 5.3 接口清单

| 接口 | 执行器 |
|---|---|
| `agentWholesaleList` / `agentWholesaleExport` / `exportJqbWsInfo` | `--action list` / `export` / `exportJqbWsInfo` |
| `setDeliveryOrder` / `changeDeliverAlone` / `changeDrugCode` / `checkDrugCode` / `changeProvDrugFactor` | 各有 `--action` |
| `listDrugProvider` / `getStoreOpType` / `getAgentWholesalePromotion` | `--action listDrugProvider` / `getStoreOpType` / `detail` |
| `batchAddTag` / `getWholesaleTags` / `changeLogo` / `batchUpdateSort` | 暂未封装，`--path` 直调 |
| `getDeliverAlones` | 暂未封装，路径 `/scm-goods/wholesaleDrug/getDeliverAlones` |
| 行内查看 `getWholesale` / `getSubsidyWholesale` | 跳详情后由页面触发 |

**未封装接口调用规则**：`--path` 必须传**完整 URL**（`https://scm.ysbang.cn/...`），不能只传 `/scm-goods/...` 相对路径配 `--base`，否则 URL 会拼错。

- **json 类**（`getWholesaleTags` / `batchAddTag`）：可 `--path` 直调，`--set` 传业务参数。

```bash
--path "https://scm.ysbang.cn/scm-goods/saleOthers/getWholesaleTags" --method POST
--path "https://scm.ysbang.cn/scm-goods/saleOthers/batchAddTag" --method POST --set tagId=<ID> --set listOrder=<值> --set wholesaleIdList=json:[<活动ID>] --confirm-write "说明"
```

- **multipart 类**（`changeLogo` / `batchUpdateSort`）：`--path` + `--content-type multipart` + `--file` 直调。

```bash
--path "https://scm.ysbang.cn/scm-goods/saleOthers/changeLogo" --method POST --content-type multipart --file <图片> --set wholesaleId=<ID> --confirm-write "说明"
--path "https://scm.ysbang.cn/scm-goods/saleOthers/batchUpdateSort" --method POST --content-type multipart --file <xlsx> --set updateType=1 --confirm-write "说明"
```

> `--content-type form` 是 urlencoded、不传文件，会返回 `40002`；上传必须用 `multipart`。

> `batchAddTag` / `changeLogo` / `batchUpdateSort` 为写操作，改前记录原值、改后按 §6.3 还原或复验。

## 6. 注意事项

### 6.1 参数约束

| 项 | 要求 |
|---|---|
| 分页 | `pageNo` + `pageSize`，与订单页 `page`/`pagesize` 不同 |
| 排序 | `sort` 标量 1~6（§1.22），点击重置 `pageNo=1` |
| 数组参数 | `status` / `promotionTypeId` / `providerType` 用 `--set k=json:[...]`；不传=全部 |
| 标量参数 | `wholesaleRecommend` / `wholesaleType` / `saleType` / `provObject` / `promotionType` / `providerId` |
| 初始缺省 | `wholesaleId` 等 5 项初始不提交，设置后出现 |
| 动态字典 | 委托方、主题选项运行时取，不硬编码 |
| 公共参数 | `ex=ConsignedGoods`，执行器自动注入 |

### 6.2 常见坑

| 现象 | 原因与处置 |
|---|---|
| 导出点一次没反应 | 主导出需再点确认框「确 定」 |
| 导出像异步卡住 | 返回是 binary 文件流，用 `--out` 保存；大文件生成慢 |
| `status=json:[99]` 才生效 | 数组参数必须 `json:` 前缀，直接传字符串无效 |
| 活动类型下拉 10 项但源码有 11 项 | 按运行时下拉实际选项取值，不硬编码源码常量 |
| 委托方/主题选项变化 | 动态字典，运行时取 `listDrugProvider` / `getAgentWholesalePromotion` |
| 行内查看跳到别的板块 | 详情走 `batch-fs-shelf-detail`，`ex=batchFsShelfDetail`，非本板块 |
| 复选框漏选 | 乐药特推=`1`、摇钱树=`2`，同选须 `[1,2]` |
| 改编码提示「内码一样」 | `checkDrugCode` 前置校验发现值未变，属正常 |
| 导出列固定 43 列 | 价格档位数量随账号配置变化 |
| 批量标签加错无法撤销 | `batchAddTag` 无移除能力，提交前确认标签与勾选 |

### 6.3 写操作红线

| 步骤 | 要求 |
|---|---|
| 改前 | 先记目标行 `id`（响应 key 是 `id`，写操作按接口要求放 `wholesaleIdList` 数组或 `wholesaleId` 标量），再记业务字段原值（`recommendToDp` / `dpOrder` / `provDrugFactor` / `provDrugCode` 等），**按接口原类型与精度记录**（如 `provDrugFactor` 返回 `'1.000'` 字符串，回传须保持该精度） |
| 测试 | `--dry-run` 核对 payload → `--confirm-write` 真写 → 复验生效 |
| 还原 | 立即用相反操作改回原值（同精度、同类型） |
| 复验 | 用 `--action list --set wholesaleId=<id> --print-data` 精确查单行比对；批量操作核对全部受影响行逐条还原 |

> **批量影响范围**：`batchUpdateSort` 按商品编码批量匹配，一个编码对应多条活动时会同时更新多条（返回 `countSuccess`）；还原必须覆盖全部受影响行并逐条复验。`setDeliveryOrder` / `changeDrugCode` / `changeProvDrugFactor` / `changeDeliverAlone` 为单条写，记录原值即可逆。不可逆操作（批量添加标签）在提交前确认，避免需要撤销。

执行器：`scripts/scm_a商品/自营/scmzy_委托配送商品查询执行器.py`
