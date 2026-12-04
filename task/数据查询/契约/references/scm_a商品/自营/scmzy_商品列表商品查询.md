# scm_a1 商品列表 · 商品查询 · 自营

**本文档解决的问题**：三类查询（商品列表 / 采购明细 / 编辑记录）与行内查看入口。每类按「怎么查 → 返回什么」组织；返回字段多时给获取方式，不内嵌大字段清单。

| 你能做什么 | 章节 |
|---|---|
| 查商品列表（搜索 / 筛选 / 类型 / 状态 / 预警标签） | §1.1 / §2.1 |
| 查采购明细（两步） | §1.2 / §2.2 |
| 查编辑记录 | §1.3 / §2.3 |
| 看各查询的返回结果与字段对照 | §1.1 / §1.2 / §1.3 / §4.3 |
| 行内查看（采购明细 / 编辑记录 / 商圈 / 供货对象 / 追溯码） | §3 |
| 选项列表 / 状态计数 / 接口清单 / 常见坑 | §4 / §5 |

**改活动状态见 `scmzy_商品列表生命周期.md`；改字段见 `scmzy_商品列表活动修改.md`；字段含义见 `scmzy_商品列表_参数表.md`。**

## 0. 总路由

### 0.1 章节导航

| 大类 | 子项 | 章节 | 一句话 |
|---|---|---|---|
| **多步调用链** | 商品列表 / 采购明细 / 编辑记录查询 | §1 | 每类分「查询 + 返回」 |
| **整页参数明细** | 商品列表 / 采购明细 / 编辑记录参数 | §2 | 三部分各自参数表 |
| **独立参数明细** | 行内查看入口 | §3 | 行内独立查询 |
| **辅助取数** | 选项列表 / 状态计数 / 字段对照 | §4 | 查询前置与返回翻译 |
| **注意事项** | 参数约束 / 分页 / 常见坑 / 接口清单 | §5 | 规则 |

### 0.2 列含义

| 列 | 说明 |
|---|---|
| 服务器 | 真实接口 `POST /path`，可手工调 |
| 执行器 | CLI `--action <名>`；没有的写「暂未封装」 |
| 参数 | 请求体字段名 |
| 活动类型 | `1` 一口价 / `4` 特价不可用券 / `5` 限时特价 / `10` 赠品 / `8` 批购包邮 / `7` 普通拼团 / `71` 诊所拼团。✅ 支持 · ❌ 无入口 · — 不适用 |
| 活动状态 | `0` 进行中 / `1` 待开始 / `2` 缺货下架 / `3` 未上架 / `4` 已下架 / `5` 资质待审核 / `6` 资质不通过 / `7` 已结束 / `8` 未动销下架 / `-1` 全部 |
| 验证 | ✅ 可用 · ⚠️ 行为受限 · — 未确认 |

### 0.3 操作清单

| 操作 | 服务器 | 执行器 | 参数 | 验证 |
|---|---|---|---|---|
| **商品列表查询** | `POST /scm-goods/wholesaleDrug/wsList` | `--action list` | 见 §2.1 | ✅ |
| **商品列表计数** | `POST /scm-goods/wholesaleDrug/wsListCount` | `--action count` | 同列表查询 | ✅ |
| **采购明细** | `POST /scm-order/wholesaleOrder/wholesaleDetail` | `--action wholesaleDetail` | 见 §2.2 | ✅ |
| **编辑记录** | `POST /scm-goods/wsDrugLog/list`<br>`POST /scm-goods/wsDrugLog/listCount` | `--action log_list`<br>`--action log_count` | 见 §2.3 | ✅ |
| **行内·商圈查看** | `POST /scm-goods/areaGroup/getAreaGroupForEdit` → `POST /scm-goods/areaGroup/getAreaCode` | 暂未封装 | 行 `areaGroupId` | ✅ |
| **行内·供货对象查看** | `POST /scm-goods/wholesaleDrugOnsale/getStoreTypeGroupInfo` | 暂未封装 | 无 | ✅ |
| **行内·采购明细查看** | 路由 `purchase-detail` | — | `id=<wholesaleId>` | ✅ |
| **行内·编辑记录** | 路由 `shelf-modification-record` | — | `id=<ID>` | ✅ |
| **行内·追溯码** | — | 暂未封装 | — | — |

### 0.3.1 查询入口 × 活动类型（wholesaleType）

| 查询入口 | `1` 一口价 | `4` 特价不可用券 | `5` 限时特价 | `10` 赠品 | `8` 批购包邮 | `7` 普通拼团 | `71` 诊所拼团 |
|---|---|---|---|---|---|---|---|
| **商品列表查询** | ✅ | ✅ | 无数据验证 | 无数据验证 | ✅ | ✅ | 无数据验证 |
| **商品列表计数** | ✅ | ✅ | 无数据验证 | 无数据验证 | ✅ | ✅ | 无数据验证 |
| **采购明细·查看** | ✅ | ✅ | 无数据验证 | 无数据验证 | ❌ | ❌ | 无数据验证 |
| **编辑记录** | ✅ | ✅ | 无数据验证 | 无数据验证 | ✅ | ✅ | 无数据验证 |
| **商圈·查看** | ✅ | ✅ | 无数据验证 | 无数据验证 | ❌ | ❌ | 无数据验证 |
| **供货对象·查看** | ✅ | ✅ | 无数据验证 | 无数据验证 | ❌ | ❌ | 无数据验证 |
| **查看追溯码（更多）** | ✅ | ✅ | 无数据验证 | 无数据验证 | ❌ | ❌ | 无数据验证 |

**读入口位置：**

| 类型 | 业务商圈列 | 销售情况列 | 操作列中的读入口 | 更多菜单中的读入口 |
|---|---|---|---|---|
| 一口价 `1` | `商圈：查看` / `供货对象：查看` | `采购明细: 查看` | `编辑记录` | `查看追溯码` |
| 特价不可用券 `4` | 同一口价 | 同一口价 | `编辑记录` | `查看追溯码` |
| 普通拼团 `7` | — | — | `编辑记录` | ⚠️行级：部分行有「更多」（5 子项，无单品阶梯价），关联活动行仅编辑记录 |
| 批购包邮 `8`（已下架页） | — | — | `编辑记录` | **无「更多」** |

> 写操作入口见 `scmzy_商品列表活动修改.md`，本册只列查询入口。

### 0.3.2 查询入口 × 活动状态（status）

| 查询入口 | `0` 进行中 | `1` 待开始 | `2` 缺货下架 | `3` 未上架 | `4` 已下架 | `5` 资质待审核 | `6` 资质不通过 | `7` 已结束 | `8` 未动销下架 | `-1` 全部 |
|---|---|---|---|---|---|---|---|---|---|---|
| **商品列表查询** | ✅ | ✅ | ✅ | ✅ | ✅ | 无数据验证 | 无数据验证 | ✅ | 无数据验证 | 无数据验证 |
| **商品列表计数** | ✅ | ✅ | ✅ | ✅ | ✅ | 无数据验证 | 无数据验证 | ✅ | 无数据验证 | 无数据验证 |
| **编辑记录** | ✅ | ✅ | ✅ | ✅ | ✅ | 无数据验证 | 无数据验证 | ✅ | 无数据验证 | 无数据验证 |

**各状态的读入口：**

| 状态页签 | 操作列中的读入口 |
|---|---|
| 进行中 `0` | `编辑记录` |
| 待开始 `1` | `编辑记录` |
| 未上架 `3` | `编辑记录` |
| 缺货下架 `2` | `编辑记录` |
| 已下架 `4` | `编辑记录` |
| 已结束 `7` | `查看`（详情）/ `编辑记录` |

**仅商品列表查询与计数接收 `status` 参数**；行内读入口按活动 ID 进入，状态决定入口是否存在。

**独立页面查询入口**（不分活动类型/状态）：

| 查询入口 | 路由 / 接口 | 说明 |
|---|---|---|
| 采购明细查看 | 路由 `purchase-detail` | 按活动 ID 进入 |
| 编辑记录查看 | 路由 `shelf-modification-record` | 按活动 ID 进入 |

**四条规律**

| 规律 | 说明 |
|---|---|
| **`statusName` 不可靠** | 「未上架」「已下架」页签内所有行的 `statusName` 都是「价格审核未通过」；禁止用它判断状态 |
| **`originStatus` 不唯一** | 「已结束」页签的 `originStatus` 为 `0` / `3` / `6` 混合，只记录进入终态前的状态 |
| **`3` 与 `4` 是同一批数据的两个视图** | 两者返回行的 `status` 都是 `3`、`originStatus` 都是 `10`，只有查询参数不同 |
| **`-1` 不含已结束** | 查已结束用 `status=7`；`7` 的数据还混有「价格审核未通过」「资质审核不通过」，要纯净结果须再按活动状态列过滤 |

**判断活动归属页签只用查询参数，不用返回字段反推。**

## 1. 多步调用链

**三类查询各自分「怎么查」与「返回什么」。**

### 1.1 商品列表查询

#### 1.11 查询商品

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 |
|---|---|---|---|---|---|
| ① | 输入关键词 | `POST /scm-goods/wholesaleDrug/wsList` | `--action list` | `searchInfo` | 一个框搜多种：活动 ID / 商品编码 / 商品名称 / 批准文号 / 商品 ID / app 名称 / 厂家 / 活动备注；ID 传纯数字 |
| ② | 类型 / 状态 / 预警标签 / 展开筛选 | 同上 | 同上 | `wholesaleType` / `status` / `condition` + 展开筛选（§2.1） | 展开筛选项默认不使用；勾选不自动提交，须点「搜 索」 |
| ③ | 翻页 | 同上 | 同上 | `pageNo` + `pageSize`（**执行器默认 `1`/`20`；前端 UI 默认 `1`/`10`**） | 计数用 `--action count` |

```bash
--action list --set status=0 --set 'wholesaleType=json:[1,4]' --set pageNo=1 --set pageSize=10
```

#### 1.12 返回查询结果

**原始返回**：`data` 顶层 5 键 `pageNo` / `pageSize` / `totalRecord` / `totalPage` / `results[]`。`results[]` 每行 **216 字段**，字段集合恒定；差异只在取值，不在字段是否存在。

| 差异维度 | 关键字段 | 说明 |
|---|---|---|
| 活动状态 | `status` / `statusName` / `originStatus` / `offNote` / `autoOff` / `autoOffTime` | 随查询状态变；`statusName` 不可用于判断归属 |
| 行属性 | `sourceWsid` / `bindStatus` / `promotionTypeId` | 取值随活动类型与关联关系变，字段始终存在 |

**取全字段**：

```bash
--action list --set status=0 --out goods_list.json --print-data
```

**字段中文对照**：见 `参考/scm_a1商品列表_字段_自营.md`。动态字段（`unitPrice{N}` 等）的档位数量、代号与中文名见 §4.3。

### 1.2 采购明细查询

#### 1.21 查询采购明细（2 步）

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 |
|---|---|---|---|---|---|
| ① | 行内定位活动 | —（路由 `purchase-detail`） | — | `id=<wholesaleId>` | 点「采购明细：查看」跳独立页 |
| ② | 取采购明细 | `POST /scm-order/wholesaleOrder/wholesaleDetail` | `--action wholesaleDetail` | `id=<活动ID>`（也接受 `wholesaleId`）<br>`page` + `pagesize`（全小写）<br>可选 `orderId` / `orderTime` | `orderTime` 为 JSON 数组，时间须用 `T` 分隔 |

```bash
--action wholesaleDetail --set id=<活动ID> --set page=1 --set pagesize=10
```

#### 1.22 返回查询结果

**原始返回**：`data` = `{pageNo, pageSize, totalRecord, totalPage, results[]}`；`results[]` 每行 **9 字段**，其中 7 个对应 purchase-detail 页显示列，另 2 个（`wholesaleId` / `subsidyOrder`）不在页面显示：

| 页面列 | API 字段 | 说明 |
|---|---|---|
| 订单ID | `orderId` | 订单号 |
| 药店名称 | `fullName` | 店铺全称 |
| 下单时间 | `addTime` | — |
| 商品名称 | `drugName` | — |
| 购买价格 | `unitPrice` | — |
| 数量 | `amount` | — |
| 总金额 | `totalCost` | — |
| （不显示） | `wholesaleId` | 活动 ID |
| （不显示） | `subsidyOrder` | 补贴订单标记 |

**取全**：按 `page` / `pagesize` 翻页，总数取 `data.totalRecord`。

```python
total = post('/scm-order/wholesaleOrder/wholesaleDetail', body)['data']['totalRecord']
for page in range(1, (total + pagesize - 1) // pagesize + 1):
    body['page'] = page
    rows += post('/scm-order/wholesaleOrder/wholesaleDetail', body)['data']['results']
```

**字段中文对照**：采购明细 7 列字段名即中文语义，按上表直接读，无需查字段库。

### 1.3 编辑记录查询

#### 1.31 查询编辑记录

| 步 | 做什么 | 服务器 | 执行器 | 参数 | 说明 |
|---|---|---|---|---|---|
| ① | 行内进入记录页 | —（路由 `shelf-modification-record`） | — | `id=<ID>` | 点「编辑记录」跳独立页，非弹窗 |
| ② | 取修改记录 | `POST /scm-goods/wsDrugLog/list` | `--action log_list` | `wholesaleId`（记录页自动带入） | 筛选字段见 §2.3 |
| ③ | 取总数 | `POST /scm-goods/wsDrugLog/listCount` | `--action log_count` | 同筛选字段 | 返回总数数字 |

#### 1.32 返回查询结果

**原始返回**

- `log_list` → `data` = `{pageNo, pageSize, totalRecord, totalPage, results[]}`；`results[]` 每行 **16 字段**：`id` / `drugId` / `cnName` / `wsId` / `providerId` / `provDrugCode` / `values` / `userId` / `account` / `ctime` / `approval` / `factory` / `pack` / `ctimeStr` / `changed` / `fullName`。
- `log_count` → `data` = 总数数字。

**记录页 6 字段的对应关系**

| 页面字段 | API 字段 |
|---|---|
| 商品信息 | `cnName` / `drugId` |
| 商品编码 | `provDrugCode` |
| 活动ID | `wsId`（不是 `wholesaleId`） |
| 更改内容 | `values`（JSON 字符串）/ `changed`（数组） |
| 操作人 | `account` / `userId` |
| 操作时间 | `ctimeStr` / `ctime` |

> `values` 是字符串，读改动前后值须 `json.loads` 一次。

**字段中文对照**：编辑记录 16 字段按上表与原始字段名直接读，无需查字段库。

## 2. 整页参数明细

### 2.1 商品列表明细

**一张总表**。展开筛选项默认不使用，仅按需开启；标注 `—` 的可选值未确认，取值接口见 §4.1。

| 筛选项 | 参数 | 类型 | 值 | 说明 |
|---|---|---|---|---|
| 基本搜索 | `searchInfo` | 字符串 | 活动 ID / 商品编码 / 名称 / 批准文号 / 商品 ID / app 名称 / 厂家 / 活动备注 | 一个框搜多种，不拆成多个参数 |
| 活动ID/套餐子活动ID | `wholesaleId` | 字符串 | 活动 ID 数字串 | 精确命中单条 |
| 商品名称/商品ID | `drugName` | 字符串 | 名称 / ID | 模糊 |
| 商品编码 | `provDrugCode` | 字符串 | — | — |
| 批准文号 | `approval` | 字符串 | — | — |
| 生产厂家 | `factoryName` | 字符串 | — | — |
| 活动备注 | `wsDesc` | 字符串 | — | — |
| 配送商 | `deliveryProviderId` | 整数 | — | — |
| 商圈 | `areaGroupId` | 整数 | 取自 `getAreaGroupDropList` | 元素 `{id, groupName}` |
| 商圈包含地区 | `containAreaCodes` | 数组 | 区域编码 | 用 `json:` 前缀 |
| 商圈不包含地区 | `excludeAreaCodes` | 数组 | 区域编码 | 用 `json:` 前缀 |
| 供货对象 | `storeType` | 整数 | — | **必须传数字**，传数组报 `40004` |
| 开单组合 | `deliverAlone` | 整数 | — | — |
| 经营范围 | `busiScope` | 数组 | — | 用 `json:` 前缀 |
| 发货仓 | `warehouseCode` | 字符串 | — | 选项取 `getWarehouseListByProviderId` |
| 活动可见范围 | `showRange` | — | — | — |
| 活动时间 | `wsBeginDate` / `wsEndDate` | 字符串 | `YYYY-MM-DD HH:mm:ss` | **必须成对** |
| 上架时间 | `wsAddBeginDate` / `wsAddEndDate` | 字符串 | `YYYY-MM-DD HH:mm:ss` | **必须成对** |
| 阶梯价·赠品 | `discountType` | — | — | — |
| 同步库存 | `syncStock` | — | — | — |
| 同步价格 | `syncPrice` | — | — | — |
| 是否有库存 | `hasStock` | — | — | — |
| 是否控销 | `isRestrict` | — | — | — |
| 是否套餐 | `isPackage` | — | — | — |
| 橱窗推荐 | `isShowcase` | — | — | — |
| 是否有图 | `hasPic` | — | — | — |
| 是否首推 | `isTop` | — | — | — |
| 针剂活动 | `isInjection` | — | — | — |
| 是否有视频 | `hasVideo` | — | — | — |
| 特殊药品 | `specialDrug` | — | — | — |
| 活动类型 | `wholesaleType` | 数组 | `1`/`4`/`5`/`10`/`8`/`7`/`71`，见 §2.1.1 | 不传 = 全部 |
| 活动状态 | `status` | 整数 | `-1`/`0`~`8`，见 §2.1.2 | — |
| 预警标签 | `condition` | 整数 | `0`~`19`，见 §2.1.3 | 默认不使用 |
| 页码 | `pageNo` | 整数 | 默认 `1` | — |
| 商品编码 | `compCode` | — | `""` | — |
| 排序字段 | `sort` | — | `void 0` | — |
| 升序 | `asc` | — | `void 0` | — |
| 审核不通过筛选 | `notThroughStatus` | — | `0` | — |
| 销售统计口径 | `saleStatType` | — | `1` | — |
| 商圈包含地区 | `areaIds` | — | `[]` | — |
| 商圈排除地区 | `areaExcludeIds` | — | `[]` | — |
| 自动下架 | `autoOff` | — | `void 0` | — |
| 非自动下架 | `autoOffNot` | — | `void 0` | — |
| 自动化运营标签 | `autoOperationFlag` | — | `void 0` | — |
| 近7天店铺品种排名 | `near7dStoreDrugRankRangeKey` | — | `void 0` | — |
| 近7天平台品种排名 | `near7dPlatformDrugRankRangeKey` | — | `void 0` | — |
| 近7天店铺排名区间 | `near7dStoreDrugRankRangeKeys` | — | `[]` | — |
| 近7天平台排名区间 | `near7dPlatformDrugRankRangeKeys` | — | `[]` | — |
| 潜在掉价品种 | `potentialPriceDropDrug` | — | `void 0` | — |
| 大库存品种 | `largeInventoryDrug` | — | `void 0` | — |
| 库存充足品种 | `sufficientStockDrug` | — | `void 0` | — |
| 稀缺品种 | `scarceDrug` | — | `void 0` | — |
| 是否返利佣金 | `isRebateCommission` | — | `void 0` | — |
| 可开特殊票 | `canOpenSpecialTicket` | — | `void 0` | — |
| 每页条数 | `pageSize` | 整数 | 前端 `10` / 执行器 `20` | 两套默认值不同，按入口区分 |

**数组参数传法**：`--set 'wholesaleType=json:[1,4]'`（shell）；PowerShell 下单引号包裹。

#### 2.1.1 活动类型（wholesaleType）

| 值 | 类型 | 页面显示名 |
|---:|---|---|
| `1` | 一口价 | 一口价 |
| `4` | 特价 | 特价不可用券 |
| `5` | 限时特价 | 限时特价（本店暂无该类型链接） |
| `10` | 赠品 | 赠品 |
| `8` | 批购包邮 | 批购包邮 |
| `7` | 普通拼团 | 普通拼团 |
| `71` | 诊所拼团 | 诊所拼团 |

> `5` 为限时特价活动类型，本账号列表无此类型活动；限时特价作为独立入口挂在活动上（见 `scmzy_商品列表活动修改.md`），非独立 `wholesaleType=5` 活动。

```bash
--set 'wholesaleType=json:[1]'       # 单选
--set 'wholesaleType=json:[1,4]'     # 多选
# 不传 = 全部类型；数字数组与字符串数组等效
```

#### 2.1.2 活动状态（status）

| 值 | 页签 | 说明 |
|---:|---|---|
| `0` | 进行中 | 返回行 `status=0` / `originStatus=0` |
| `1` | 待开始 | 本店无数据 |
| `2` | 缺货下架 | 返回行 `status=2` / `originStatus=3` |
| `3` | 未上架 | 返回行 `status=3` / `originStatus=10`；`statusName` 为「价格审核未通过」 |
| `4` | 已下架 | 与 `3` 返回行相同，仅查询参数不同 |
| `5` | 资质待审核 | 本店无数据 |
| `6` | 资质不通过 | 本店无数据 |
| `7` | 已结束 | 返回行 `status=7`；`originStatus` 为 `0`/`3`/`6` 混合；`-1` 不含此项 |
| `8` | 未动销下架 | 本店无数据 |
| `-1` | 全部状态 | 不含已结束 |

#### 2.1.3 预警标签（condition）

| 值 | 范围 | 计数接口 |
|---:|---|---|
| `0`~`3` | 价格相关（过低 / 过高 / 需修正） | `priceTooLowCount` / `priceTooHighCount` / `fixPriceTooHighCount` |
| `4`~`7` | 库存相关（缺货 / 滞销） | `unsalableCount` |
| `8`~`13` | 资质与告知书 | — |
| `14`~`19` | 其他业务判断 | — |

> 默认不使用；逐值枚举名源码未见/未测。

```bash
--action list --set condition=0 --set status=0
```

### 2.2 采购明细明细

| 页面字段 | 服务器 | 执行器 | 参数 | 类型 | 说明 |
|---|---|---|---|---|---|
| 活动 ID | `POST /scm-order/wholesaleOrder/wholesaleDetail` | `--action wholesaleDetail` | `id` / `wholesaleId` | 整数/字符串 | 活动 ID，两者均可；取 §1.2 第 ① 步结果 |
| 页码 | 同上 | 同上 | `page` | 整数 | 从 `1` 开始，**全小写** |
| 每页条数 | 同上 | 同上 | `pagesize` | 整数 | **全小写** |
| 订单ID | 同上 | 同上 | `orderId` | 字符串 | 可选，精确筛选 |
| 下单时间 | 同上 | 同上 | `orderTime` | JSON 数组 | `["2026-11-25T00:00:00","2026-11-25T23:59:59"]`，须用 `T` 分隔 |
| 导出 | — | 暂未封装 | `wholesaleId` | 整数 | 页面「导出」按钮走 `exportWholesaleDetail`，必传 `wholesaleId` |

### 2.3 编辑记录明细

| 页面字段 | 服务器 | 执行器 | 参数 | 类型 | 说明 |
|---|---|---|---|---|---|
| 商品信息 | `POST /scm-goods/wsDrugLog/list` | `--action log_list` | 源码未见/未测 | 字符串 | 商品 ID / 商品名称 |
| 商品编码 | 同上 | 同上 | 源码未见/未测 | 字符串 | — |
| 活动 ID | 同上 | 同上 | `wholesaleId` | 字符串 | 点「编辑记录」自动带入 |
| 更改内容 | 同上 | 同上 | 源码未见/未测 | 字符串 | 下拉筛选项 |
| 操作人 | 同上 | 同上 | 源码未见/未测 | 字符串 | — |
| 操作时间 | 同上 | 同上 | 源码未见/未测 | 字符串 | — |
| 分页 | 同上 | 同上 | `pageNo` + `pageSize` | 整数 | `pageNo=1` / `pageSize=20`；传 `page`/`pagesize` 不生效 |
| 总数 | `POST /scm-goods/wsDrugLog/listCount` | `--action log_count` | 同筛选字段 | — | 返回纯数字 |

## 3. 独立参数明细（行内查询）

| 页面字段 | 去向 | 参数 | 说明 |
|---|---|---|---|
| **采购明细：查看** | 路由 `purchase-detail` | `id=<wholesaleId>` | 跳独立页按活动 ID 取数，见 §1.2 |
| **编辑记录** | 路由 `shelf-modification-record` | `id=<ID>` | 跳独立页并带入 `wholesaleId` 筛选，见 §1.3 |
| **商圈：查看** | `POST /scm-goods/areaGroup/getAreaGroupForEdit` → `POST /scm-goods/areaGroup/getAreaCode` | 行 `areaGroupId` | 弹窗展示商圈名 / 描述 / 区域，见活动修改文档 §3.3 |
| **供货对象：查看** | `POST /scm-goods/wholesaleDrugOnsale/getStoreTypeGroupInfo` | 无 | 弹窗展示供货对象名称 + 供货药店类型，见活动修改文档 §3.3 |
| **+查看追溯码** | 源码未见/未测 | — | 暂未封装 |

> 商圈 / 供货对象「查看」各触发独立接口，取数接口见 §5.3。

## 4. 辅助取数接口

### 4.1 选项列表

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 | 用途 |
|---|---|---|---|---|---|---|
| **价格档位** | `POST /scm-goods/wholesaleDrug/getPriceTypes` | `--action getPriceTypes` | 无 | 无参 | `[{priceType, priceTypeName}]`；档位数与中文名由账号决定 | §2.1 档位 / 动态字段 |
| **商圈** | `POST /scm-goods/wholesaleDrug/getAreaGroupDropList` | `--action getAreaGroupDropList` | 无 | 无参 | 4554 项 `[{id, groupName}]` | §2.1 `areaGroupId` |
| **控销组** | `POST /scm-goods/wholesaleDrug/getStoreGroupList` | `--action getStoreGroupList` | 无 | 无参 | 2758 项 `[{storeGroupId, groupName}]` | §2.1 控销 |
| **供货对象组** | `POST /scm-goods/wholesaleDrug/getStoreTypeGroup` | `--action getStoreTypeGroup` | 无 | 无参 | 70 项 `[{id, groupName}]` | §2.1 供货对象组 |
| **供货对象类型枚举** | `POST /scm-setting/storetypeGroup/getNoSelectAndSelectStoreType` | `--action getNoSelectAndSelectStoreType` | 无 | 无参 | 8 项 `[{storeType, storeTypeDesc}]` | 供货对象类型 |
| **供货对象组（另一路）** | `POST /scm-setting/storetypeGroup/getStoretypeGroupListAct` | `--action getStoretypeGroupListAct` | 源码未见/未测 | — | 源码未见/未测 | — |
| **发货仓** | `POST /scm-goods/provider/getWarehouseListByProviderId` | `--action getWarehouseListByProviderId` | `id` | 整数（providerId，本店 `3364`） | 数组 | §2.1 `warehouseCode` |
| **店铺信息** | `POST /scm-base/provider/getProviderLoginInfo` | `--action getProviderLoginInfo` | 无 | 无参 | 单对象 | 账号信息 |
| **能力开关** | `POST /scm-goods/wholesaleDrug/getProviderInfo4List2` | `--action getProviderInfo4List2` | 无 | 无参 | 单对象 | 账号开关 |

> 商圈与控销组是两套体系：`areaGroupId=571` 在商圈列表中是「全国通用」，但在控销组 2758 项中找不到。不要用错接口。

### 4.2 状态计数接口

| 取什么 | 服务器 | 执行器 | 参数 | 说明 | 返回 |
|---|---|---|---|---|---|
| **各状态计数** | `POST /scm-goods/wholesaleDrug/wsListCount` | `--action count` | `status` | 页签计数，一次返回 | 9 个状态计数字段 |
| **淘宝计数** | `POST /scm-goods/wholesaleDrug/wsListTsbCount` | `--action wsListTsbCount` | 无 | — | — |
| **统计** | `POST /scm-goods/wholesaleDrug/wsStatistic` | `--action wsStatistic` | 无 | — | — |
| **备用统计** | `POST /scm-goods/wholesaleDrug/tiWsStatistic` | `--action tiWsStatistic` | 无 | — | — |
| **价格过低数** | `POST /scm-goods/wholesaleDrug/priceTooLowCount` | `--action priceTooLowCount` | `status` | 预警标签计数 | 数值 |
| **价格过高数** | `POST /scm-goods/wholesaleDrug/priceTooHighCount` | `--action priceTooHighCount` | `status` | 同上 | 数值 |
| **价格过高修正数** | `POST /scm-goods/wholesaleDrug/fixPriceTooHighCount` | `--action fixPriceTooHighCount` | `status` | 同上 | 数值 |
| **滞销数** | `POST /scm-goods/wholesaleDrug/unsalableCount` | `--action unsalableCount` | `status` | 同上 | 数值 |
| **三方首推开关** | `POST /scm-goods/providerExt/canThirdFr` | `--action can_third_fr` | 无 | — | 数值 |

### 4.3 返回结果的字段对照

| 返回 | 字段来源 | 中文对照方式 |
|---|---|---|
| **商品列表 216 字段** | `list` | `参考/scm_a1商品列表_字段_自营.md`；`--action list --print-data --out <文件>` |
| **采购明细 7 列** | `wholesaleDetail` | 字段名即中文语义，见 §1.22 |
| **编辑记录 16 字段** | `log_list` | 见 §1.32；`values` 需按 JSON 解析 |

**动态字段**（`unitPrice1~9` 等）：档位数量、代号与中文名一律取 `getPriceTypes.priceTypeName`，禁止硬编码。

## 5. 注意事项

### 5.1 参数约束

| 项 | 要求 |
|---|---|
| `searchInfo` | 一个框搜多种；ID 类传纯数字，名称类传关键字，不拆成多个参数 |
| `wholesaleType` | 数字数组（`json:[1]` / `json:[1,4]`）；不传 = 全部；数字与字符串数组等效 |
| `status=-1` | 不含已结束；查已结束用 `status=7`，且 `7` 混有其他状态 |
| `statusName` / `originStatus` | 都不能单独用于判断活动归属，只用查询参数 |
| `condition` | 默认不使用；点击预警标签写入；`0`~`19` 分段见 §2.1.3 |
| `storeType` | 必须传数字，数组报 `40004 参数异常` |
| 时间字段 | `YYYY-MM-DD HH:mm:ss`；`wsBeginDate`/`wsEndDate`、`wsAddBeginDate`/`wsAddEndDate` 必须成对 |
| `orderTime` | JSON 数组，日期与时间之间用 `T` 分隔，空格分隔报 `40004` |
| 数组参数 | `wholesaleType` / `containAreaCodes` / `excludeAreaCodes` / `busiScope` / `orderTime` 用 `json:` 前缀 |
| `id` / `wholesaleId` | 采购明细两者均可；行内写操作（如 `editOrder`）只认 `id` |

### 5.2 分页约定

| 接口 | 分页参数 | 总数来源 |
|---|---|---|
| `wsList` | `pageNo` + `pageSize`（执行器默认 `1`/`20`；前端 `1`/`10`） | `data.totalRecord` |
| `wholesaleDetail` | `page` + `pagesize`（全小写） | `data.totalRecord` |
| `log_list` | `pageNo` + `pageSize`（`page`/`pagesize` 不生效） | `log_count` 的 `data` |

### 5.3 常见坑

| 现象 | 原因与处置 |
|---|---|
| 返回行的 `statusName` 与页签不符 | 两页签所有行都返回「价格审核未通过」；判断归属只用查询参数 |
| 「未上架」与「已下架」返回相同数据 | 同一批数据的两个视图，仅查询参数 `3` / `4` 不同 |
| `status=7` 含非已结束行 | 需要纯净结果时按活动状态列再过滤 |
| 勾选筛选项后无请求 | 须点「搜 索」按钮提交 |
| `storeType` 传数组报 `40004` | 改传数字 |
| `orderTime` 报 `40004` 或返回空 | 日期与时间之间改用 `T` 分隔 |
| 商圈 / 供货对象「查看」取数接口 | 商圈走 `getAreaGroupForEdit` + `getAreaCode`；供货对象走 `getStoreTypeGroupInfo`（活动修改文档 §3.3 / §4） |
| 编辑记录活动 ID 字段对不上 | API 字段是 `wsId`，不是 `wholesaleId` |
| `values` 读出来是字符串 | 先 `json.loads` 一次 |

### 5.4 接口清单

| action / path | 服务器 | 用途 |
|---|---|---|
| `list` | `POST /scm-goods/wholesaleDrug/wsList` | 商品活动列表 |
| `count` | `POST /scm-goods/wholesaleDrug/wsListCount` | 各状态计数 |
| `wsListTsbCount` | `POST /scm-goods/wholesaleDrug/wsListTsbCount` | 淘宝计数 |
| `wsStatistic` | `POST /scm-goods/wholesaleDrug/wsStatistic` | 统计 |
| `tiWsStatistic` | `POST /scm-goods/wholesaleDrug/tiWsStatistic` | 备用统计 |
| `priceTooLowCount` / `priceTooHighCount` / `fixPriceTooHighCount` / `unsalableCount` | `POST /scm-goods/wholesaleDrug/{...}` | 预警计数 |
| `getPriceTypes` | `POST /scm-goods/wholesaleDrug/getPriceTypes` | 价格档位 |
| `getProviderInfo4List2` | `POST /scm-goods/wholesaleDrug/getProviderInfo4List2` | 能力开关 |
| `getProviderLoginInfo` | `POST /scm-base/provider/getProviderLoginInfo` | 店铺信息 |
| `getAreaGroupDropList` | `POST /scm-goods/wholesaleDrug/getAreaGroupDropList` | 商圈列表 |
| `getStoreGroupList` | `POST /scm-goods/wholesaleDrug/getStoreGroupList` | 控销组 |
| `getStoreTypeGroup` | `POST /scm-goods/wholesaleDrug/getStoreTypeGroup` | 供货对象组 |
| `getNoSelectAndSelectStoreType` | `POST /scm-setting/storetypeGroup/getNoSelectAndSelectStoreType` | 供货对象类型枚举 |
| `getStoretypeGroupListAct` | `POST /scm-setting/storetypeGroup/getStoretypeGroupListAct` | 供货对象组（另一路） |
| `getWarehouseListByProviderId` | `POST /scm-goods/provider/getWarehouseListByProviderId` | 发货仓 |
| `wholesaleDetail` | `POST /scm-order/wholesaleOrder/wholesaleDetail` | 采购明细 |
| `log_list` | `POST /scm-goods/wsDrugLog/list` | 编辑记录 |
| `log_count` | `POST /scm-goods/wsDrugLog/listCount` | 编辑记录总数 |
| `can_third_fr` | `POST /scm-goods/providerExt/canThirdFr` | 三方首推开关 |
