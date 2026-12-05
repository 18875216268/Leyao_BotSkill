# scm_a1 商品列表 · 生命周期 · 摇钱树

**本文档解决的问题**：改活动状态（下架 / 重上架 / 结束 / 恢复一口价 / 解除关联一口价）。

**证据规则（严格遵守）**：


| 你能做什么                       | 章节          |
| --------------------------- | ----------- |
| 看全部操作 × 活动类型矩阵（含证据等级）       | §0.3 / §0.4 |
| 下架 / 重上架 / 结束 / 恢复 / 解除关联步骤 | §1.1 ~ §1.5 |
| 辅助取数 / 复验                   | §3 / §4     |
| 参数约束、报错                | §4     |

## 0. 总路由

### 0.1 章节导航

| 大类         | 子项                               | 章节 | 一句话           |
| ---------- | -------------------------------- | -- | ------------- |
| **多步调用链**  | 下架 / 重上架 / 结束 / 恢复 / 解除关联 | §1 | 每操作按活动类型分节    |
| **整页参数明细** | 选品 · 价格 · 商圈 · 时间                | §2 | 活动类型写成「名称(值)」 |
| **辅助取数**   | 状态 / 选项 / 搜索 / 前置校验              | §3 | 写操作前置取数       |
| **复验标准**   | `list` vs `getWholesale` 状态口径    | §4 | 操作后复验唯一标准     |
| **注意事项**   | 参数约束 / 报错                 | §4 | 约束与坑          |

### 0.2 列含义

| 列    | 说明                                                    |
| ---- | ----------------------------------------------------- |
| 操作   | 页面上的可点入口                                              |
| 服务器  | 真实接口 `POST /path`，可手工调                                |
| 执行器  | CLI `--action <名>`；未封装的接口用独立脚本（见 §4.3）                |
| 参数   | 请求体必填项                                                |
| 活动类型 | 统一写「名称(值)」：`一口价(1)` / `特价(4)` / `批购包邮(8)` / `普通拼团(7)` |
| 验证 | ✅ 可用 · ❌ 不可用 |

### 0.3 操作 × 活动类型矩阵（唯一权威）

> ✅ 可用 · ❌ 不可用 · — 不适用。

| 操作          | 一口价(1) | 特价(4) | 批购包邮(8) | 普通拼团(7) |
| ----------- | ------- | ----- | --------- | -------- |
| **下架**      | ✅      | ✅    | ✅        | ⚠️ 无副本可测（见 §1.1） |
| **重上架**     | ✅      | ✅    | ✅        | ❌ 无已下架入口（源码Tt） |
| **结束**      | ✅      | ✅    | ✅        | ❌ 不可逆 |
| **解除关联一口价** | ❌      | ❌    | ❌        | ✅ |
| **恢复一口价**   | ❌      | ❌    | ❌        | ✅ |

### 0.4 状态枚举

| 值 | 枚举名                          | 中文      |
| - | ---------------------------- | ------- |
| 0 | PENDING                      | 进行中     |
| 1 | TO_BE_START                  | 待开始     |
| 2 | OUT_OF_STOCK                 | 缺货下架    |
| 3 | PRICE_APPROVAL_FAILED        | 价格审批未通过 |
| 4 | LOWER_OFF_SHELF              | 已下架     |
| 5 | QUALIFICATION_TO_BE_REVIEWED | 资质待审核   |
| 6 | FAILED_TO_QUALIFICATION      | 资质不通过   |
| 7 | CLOSED                       | 已结束     |
| 8 | DONG_XIAO                    | 未动销下架   |

活动类型：`1`一口价 · `4`特价不可用券 · `8`批购包邮 · `7`普通拼团 · `11`连锁包邮 · `71`诊所拼团 · `10`赠品（后三类本账号主要无数据）。

## 1. 多步调用链

**每个操作按活动类型分节。只有一种类型支持的操作不分小节。**

### 1.1 下架

| 项 | 内容 |
|---|---|
| 服务器 | `POST /scm-goods/WholesaleDrugES2/pause` |
| 参数 | `id`（整数单值）+ `pauseNote`（`原因：补充`，**≤20 字符**，超长返回 `40004 备注不可超过20个字符`） |
| 源码条件 | `An(o)=Bn(o)?false:Gn(o)`：`Gn` status 0/1 允许（除连锁包邮11）、status 3 仅拼团7、status 2 仅拼团7/批购包邮8、status 7 看 `canApplyOffInEndTab==1`；`Bn` 禁用：无pause权限 / isCashAuto≠0 / promotionId≠0 等 |
| 复验 | 写后立即查 `list` 可能仍是旧值，**等待数秒后** `status=4` + `originStatus=3` + `offNote`/`autoOffTime` 有值（详见 §4） |

| 活动类型 | 差异点 | 状态 |
|---|---|---|
| 一口价(1)、特价(4) | 无差异，按上表通用接口执行 | ✅ |
| 批购包邮(8) | `list status=-1` 可能查不到（endDate 特性），**复验以 getWholesale 为准** | ✅ |
| 普通拼团(7) | 关联操作对象 | 条件型 |

### 1.2 重上架

| 项 | 内容 |
|---|---|
| 服务器 | `POST /scm-goods/WholesaleDrugES2/batchRestart` |
| 参数 | `id`（单值）；批量用 `handleList` + `start:1` |
| 前置 | 活动须处于 `4` 已下架 / `2` 缺货下架（先下架再重上架） |
| 源码条件 | `Tt(o)`：status `4`/`2`；权限 `restart`；isCashAuto=0、isSpecialApproval≠1；批量按钮 `ke([2,4,8,3]) && batchRestart` |
| 复验 | `list` status=0、`offNote`/`autoOffTime` 空（详见 §4） |

| 活动类型 | 差异点 | 状态 |
|---|---|---|
| 一口价(1)、特价(4) | 无差异：先下架到 status=4，再按上表接口执行 | ✅ |
| 批购包邮(8) | `list` 可能因 endDate 查不到，**复验以 getWholesale 为准** | ✅ |
| 普通拼团(7) | 源码 `Tt` 中 status=2 才含 `[7,8,71]`，但本账号拼团无"已下架(status=4)"入口 | ❌ |

### 1.3 结束

| 项 | 内容 |
|---|---|
| 服务器 | `POST /scm-goods/WholesaleDrugES2/batchEnd` |
| 参数 | `handleList:[ID]`（数组；传 `id` 单值报"提交活动为空"） |
| 前置 | 活动须处于 `2`/`4`/`6`/`8`（或 `3` 另有入口）；**进行中(0) 不可直接结束**，返回"状态不符合" |
| 源码条件 | 批量结束按钮 `ke([2,8,4,6]) && batchOp`，另有 `ke([3]) && batchOp` 入口 |
| 副作用 | `endDate` 被改成当前时刻；`list status=7`（`status=-1` 查不到） |

| 活动类型 | 差异点 | 状态 |
|---|---|---|
| 一口价(1)、特价(4) | 无差异：先下架到 status=4，再按上表接口执行 | ✅ |
| 批购包邮(8) | `list` 查不到，**复验以 getWholesale 为准** | ✅ |
| 普通拼团(7) | 前端提示"除一口价外其他结束不可恢复" | ❌ |

### 1.4 恢复一口价

**重要澄清**：前端「恢复关联一口价」是**普通拼团(7)**的操作（把已解除关联的拼团重新绑定回源一口价），不是一口价(1)的操作。

| 项 | 内容 |
|---|---|
| 服务器 | `POST /scm-goods/WholesaleDrugES2/changeBindStatus` |
| 参数 | `id`（活动ID）+ `bindStatus:0`（目标状态=已关联） |
| 源码条件 | `cashcow账号 && wholesaleType===GROUP(7) && sourceWsid>0 && promotionTypeId===3937 && bindStatus===1`（当前已解除）且无代管/黑名单/库存占用/维价管控/资信异常拦截，才显示按钮 |
| 批量恢复 | `ke([CLOSED(7)])`（仅已结束状态显示） |
| 状态 | 仅普通拼团(7) ✅；一口价(1)/特价(4)/批购包邮(8) ❌ |

> 注：前端显示条件用「当前状态」（bindStatus=1 显示恢复），接口参数用「目标状态」（传 0），**数值相反**。

### 1.5 解除关联一口价

| 项 | 内容 |
|---|---|
| 服务器 | `POST /scm-goods/WholesaleDrugES2/changeBindStatus` |
| 参数 | `id`（活动ID）+ `bindStatus:1`（目标状态=已解除） |
| 源码条件 | 同 §1.4，但 `bindStatus===0`（当前已关联）才显示按钮 |
| 活动类型 | 仅普通拼团(7) ✅；一口价(1)/特价(4)/批购包邮(8) ❌ |
| 其他接口 | 拼团编辑页 `POST /scm-goods/wholesaleDrug/unBindAct`（`wholesaleId`） |

### 关联操作完整规则

```javascript
// 源码 fn(o,A)：o=relieve/recovery，A=wholesaleId
relieve  = {id:1, tip:"确定解除关联一口价吗？解除后价格/上下架不再同步"}
recovery = {id:0, tip:"确定恢复关联一口价吗？恢复后价格/上下架将同步"}
Ll({id:A, bindStatus: relieve.id | recovery.id})  // → changeBindStatus
```

**关键**：前端显示条件用「当前状态」（`bindStatus=0` 显示解除，`=1` 显示恢复），接口参数用「目标状态」（解除传 `1`，恢复传 `0`），**数值相反**。

**接口实证**：

```text
POST /scm-goods/WholesaleDrugES2/changeBindStatus
{"id": <活动ID>, "bindStatus": 1}  → 解除关联
{"id": <活动ID>, "bindStatus": 0}  → 恢复关联
```

返回 `code=40001 success`。**实测可逆链路**：`bindStatus=0 → (解除) → 1 → (恢复) → 0`，活动最终状态不变。

## 2. 辅助取数接口

| 取什么      | 服务器                                                   | 执行器                             | 说明                                                               |
| -------- | ----------------------------------------------------- | ------------------------------- | ---------------------------------------------------------------- |
| 活动详情     | `POST /scm-goods/wholesaleDrug/getWholesale`          | `--action getWholesale`         | `mode=edit`+`wholesaleId`（精确）；`mode=copy`+`wholesaleId`（全量217字段） |
| 活动列表     | `POST /scm-goods/wholesaleDrug/wsList`                | `--action list`                 | `searchInfo` 模糊匹配；`status=-1` 全部                                 |
| 供货对象组    | `POST /scm-goods/wholesaleDrug/getStoreGroupList`     | 待补                              | 见 §4.3                                                           |
| 商圈列表     | `POST /scm-goods/wholesaleDrug/getAreaGroupDropList`  | `--action getAreaGroupDropList` | 189 项                                                            |
| 价格档位     | `POST /scm-goods/wholesaleDrug/getPriceTypes`         | `--action getPriceTypes`        | 6 档                                                              |

### 2.5 公共参数与无执行器调用（源 API 更新同步 2026-12-02）

所有接口均需公共参数（页面内 fetch / raw path 必须手写，执行器 `--action` 自动注入）：

| 参数 | 值 | 说明 |
|---|---|---|
| `token` | cookie `ysbang_adminToken`（**完整 32 位**） | 从已登录 profile 取 |
| `platform` | `scm-admin` | 固定 |
| `version` | `1.0.3` | 固定 |
| `ua` | 真实浏览器 UA | — |
| `ex` | `goodsOnShelves`（列表/生命周期）<br>`fixedPriceShelf`（一口价编辑提交） | **按板块取值** |
| `lastBuildTime` | 当前时间 `YYYY-MM-DD HH:MM:SS` | — |

**无执行器调用**：Playwright CDP 连接已登录浏览器 → 页面内 `fetch(path, {method:'POST', body: JSON.stringify({...公共参数, ...业务参数})})`。

**复制活动构造**：以采集 edit payload（110 字段）打底，用 `getWholesale(mode=copy)` 返回的 217 字段 `wholesaleInfo` 覆盖同名字段，再设 `mode=copy` + `copyId=1` + `checkExist=0` + `id/wholesaleId=<源活动ID>`。

**新 ID 位置**：一口价在 `data.data.wholesaleId`（嵌套两层）；批购包邮在 `data.info`。


## 3. 复验唯一标准

> `list` 与 `getWholesale` 的 `status` 口径不同，**操作后复验只看这张表**。



| 操作后     | `list`（`--action list`，默认标准）                               | `getWholesale`（勿用于状态复验）                  |
| ------- | ---------------------------------------------------------- | ---------------------------------------- |
| 下架      | `status=4` + `originStatus=3` + `offNote`/`autoOffTime` 有值 | `status=3`，offNote/autoOffTime 为 null    |
| 重上架     | `status=0`、`offNote`/`autoOffTime` 空                       | `status=0`                               |
| 结束      | `status=7`（`status=-1` 查不到）                                | `status=3`、`canEdit=true`、`endDate`=结束时刻 |
| 解除/恢复关联 | `bindStatus` 变化（0↔1）                                       | 同上                                       |

⚠️ 批购包邮(8) 结束后 `list status=-1` 查不到，**以 `getWholesale` detail 为准**。

## 4. 注意事项

### 4.1 参数约束

| 项                  | 要求                                                          |
| ------------------ | ----------------------------------------------------------- |
| 下架 `pause`         | `id` 单值（传 `handleList` 报 `40004 活动id不能为空`）；批量用 `batchPause` |
| 重上架 `batchRestart` | `id` 单值；批量用 `handleList`+`start:1`                          |
| 结束 `batchEnd`      | `handleList:[ID]` 数组（传 `id` 单值报"提交活动为空"）                    |
| 恢复/解除关联            | `changeBindStatus`，`id` + `bindStatus`（目标状态：解除=1、恢复=0）      |
| 价格改价               | 触发 `40042`；新建副本用已验证模板原样                                     |

### 4.2 写操作通用约束

| 项                  | 要求                                                                                            |
| ------------------ | --------------------------------------------------------------------------------------------- |
| `--confirm-write`  | 执行器 `--action` 调用必须带                                                                          |
| `--path` 直调有编码 bug | 本账号 `provider_name` 含中文（机构名随权限账号，不硬编码），`--path` 真实请求报 `'ascii' codec can't encode`；未封装接口用独立脚本（§4.3） |

### 4.3 执行器缺口与独立脚本

**已有 action**：`list` / `getWholesale` / `pause` / `batchPause` / `batchRestart` / `batchEnd` / `es2_changeBindStatus` / `addWholesale` / `freeShipping_addWholesale` / `checkPriceAct` 等。

**待补 action**：`unBindAct`（拼团编辑页解除关联）。

未封装接口用独立脚本：`sys.path.insert(0, '<契约目录>/../查询引擎')` → `import 执行器核心 as core` → `core.token_of(cred,'scm')` + `urllib.request`。示例见同板块《商品列表商品查询》§5.4。

### 4.4 常见坑

| 现象                       | 原因与处置                                       |
| ------------------------ | ------------------------------------------- |
| `40003 医疗器械经营店`          | `storetypeGpId` 含不支持类型 → 用 `122690`         |
| `40042 价格费率可能发生变化`       | 改价触发；新建副本用已验证模板（不改价）                        |
| `40003 请选择控销组`           | payload 漏 `restrictGroupId`                 |
| `40003 批购包邮商圈不可含新疆/西藏`   | 商圈用 `70501991`（渝川）；`8161`/`71571838` 含新疆    |
| `40004 单位不能为空`（批购包邮）     | 补 `unit="盒"`                                |
| `40003 请设置单店上限`（批购包邮）    | 补 `ifLimit=0`+`maxAmountPerStore=32`        |
| `40003 起订量×活动价不得小于200元`  | 批购包邮 `minAmount×unitPrice≥200`              |
| 进行中(0)直接结束"状态不符合"        | 结束只在 status 2/4/6/8；先下架到 4                  |
| `40003 提交活动为空`（batchEnd） | 传了 `id` → 改 `handleList:[ID]`               |
| `40004 活动id不能为空`（pause）  | 传了 `handleList` → 改 `id` 单值                 |
| 结束后 list 查不到             | endDate 被改成当前时刻，用 `status=7` 或 getWholesale |
| 批购包邮新 ID 找不到             | 在 `data.info`，不是 `data.wholesaleId`         |
| 解除/恢复 bindStatus 数值相反    | 显示条件用当前状态（0解除/1恢复），接口参数用目标状态（解除=1/恢复=0）     |
