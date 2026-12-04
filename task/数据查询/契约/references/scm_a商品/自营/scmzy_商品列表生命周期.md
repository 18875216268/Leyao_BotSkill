# scm_a1 商品列表 · 生命周期 · 自营

**本文档解决的问题**：自营活动的下架 / 重上架 / 结束 / 关联一口价，及前端按钮出现条件。

## 0. 总路由

### 0.1 章节导航

大类 | 子项 | 章节 | 一句话
---|---|---|---
操作清单 | 下架 / 重上架 / 结束 / 关联 | §0.3 | 全部生命周期操作
多步调用链 | 各操作 | §1 | 独立成节
参数 | 提交参数 / 前端限制 | §2 | 参数与拦截条件
复验 | 字段与判据 | §3 | 唯一复验口径
边界 | SCM / PMS / 不可处理 | §4 | 能力边界

### 0.2 列含义

列 | 说明
---|---
操作 | 生命周期动作
服务器 | 真实接口 `POST /path`
参数 | 请求体字段，两种调法通用
条件型 | 需满足 §2 条件
PMS | SCM 不可做，转 PMS

### 0.3 操作清单

**只列生命周期操作；调法见 §1，类型/状态支持见 §0.3.1/§0.3.2。**

操作 | 服务器 | 参数 | 验证
---|---|---|---
下架（普通） | `POST /scm-goods/WholesaleDrugES2/pause` | `id` + `pauseNote` | ✅
下架（批量） | `POST /scm-goods/WholesaleDrugES2/batchPause` | `handleList` + `pauseNote` | ✅
下架（拼团） | `POST /scm-goods/GroupWs/applyOff` | 见 §1.1 | 条件型
重上架 | `POST /scm-goods/WholesaleDrugES2/batchRestart` | `id` | ✅
结束 | `POST /scm-goods/WholesaleDrugES2/batchEnd` | `handleList` | ✅
关联状态变更 | `POST /scm-goods/WholesaleDrugES2/changeBindStatus` | `id` + `bindStatus` | ✅

### 0.3.1 操作 × 活动类型（wholesaleType）

操作 | `1` 一口价 | `4` 特价 | `10` 赠品 | `8` 批购包邮 | `7` 普通拼团 | `71` 诊所拼团
---|---|---|---|---|---|---
下架 | 条件型 | 条件型 | 条件型 | 条件型 | 条件型 | 条件型
重上架 | 条件型 | 条件型 | 条件型 | 条件型 | 条件型 | 条件型
结束 | ✅ | 条件型 | 条件型 | 条件型 | 条件型 | 条件型
关联状态变更（写） | ❌ | ❌ | ❌ | ❌ | ✅ | ❌

### 0.3.2 操作 × 活动状态（status）

操作 | `0` 进行中 | `1` 待开始 | `2` 缺货下架 | `3` 价格审核失败 | `4` 已下架 | `5` 资质待审核 | `6` 资质不通过 | `7` 已结束 | `8` 未动销下架
---|---|---|---|---|---|---|---|---|---
下架 | ✅ | ✅ | 条件型 | 条件型 | ❌ | ❌ | ❌ | 条件型 | ❌
重上架 | ❌ | ❌ | 条件型 | ❌ | ✅ | ❌ | ❌ | ❌ | ❌
结束 | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌
关联状态变更 | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌

## 1. 多步调用链

### 1.1 下架

**下架完整处置流程**（一表定位，无需跨节）：

场景 | 操作 | 判据
---|---|---
非自动运营活动 | SCM `pause` 或 `batchPause` | `wsList status=4`；`batchPause` 须 `data.rightCount>0`
自动运营，SCM 报 `40003` / `rightCount=0` | 转 PMS `update_status`（`status=1`） | `data.result=1` 且 `wsList status=4`
自动运营 + 非长期链接 | SCM 与 PMS 均无法处理 | 无
集团定价品 + 自动运营 | SCM 与 PMS 均无法处理 | 无


**普通下架（单条）**

```text
POST /scm-goods/WholesaleDrugES2/pause
{"id": <活动ID>, "pauseNote": "<原因>"}
```

**批量下架**

```text
POST /scm-goods/WholesaleDrugES2/batchPause
{"handleList": [<活动ID>], "pauseNote": "<原因>", "stop": 1}
```

**拼团独立下架**

```text
POST /scm-goods/GroupWs/applyOff
参数：与 `pause` 同源的拼团下架请求体（见前端提交）
```

前端按钮显示条件：`status` 0/1 → 非连锁包邮；`3` → 仅拼团；`2` → 仅拼团/批购包邮；`7` → `canApplyOffInEndTab=1`；其他无入口。

**拦截**：自动运营报 `40003 自动运营活动，不可手动编辑`；批量 `batchPause` 返回 `code=40001` 但 `data.rightCount=0` 表示未生效（失败原因见 `data.data[]`）。

**转 PMS**：`POST /pms-main/ykjWholesaleOperation/updateYkjWholeSaleStatus/v27280`（`wholeSaleId` + `wholeSaleType` + `status=1`），判据 `data.result=1`。

**API 与 UI 差异**：UI 无按钮时 API 仍可能生效；软成功必须看 `rightCount`。

### 1.2 重上架

```text
POST /scm-goods/WholesaleDrugES2/batchRestart
{"id": <活动ID>}
```

前端按钮显示条件：有 restart 权限、`isCashAuto=0`、非特殊审批、`status∈{4,2}`。

**转 PMS**：同上接口，`status=2`，判据 `data.result=1`。

### 1.3 结束

```text
POST /scm-goods/WholesaleDrugES2/batchEnd
{"handleList": [<活动ID>]}
```

**仅 `status=4` 可结束**；其他状态返回「成功0个 + 状态不符合」。结束后 `status=7`（已结束），`status=-1` 不含已结束故查不到。

### 1.4 关联状态变更

```text
POST /scm-goods/WholesaleDrugES2/changeBindStatus
{"id": <活动ID>, "bindStatus": 1 | 0}
```

`bindStatus=1` 解除 / `0` 恢复。**写操作仅普通拼团 `7` 生效。**

**UI 差异**：列表层拼团 `7` 与批购包邮 `8` 均带 `bindStatus` / `bindType`，但写接口仅 `7` 接受。

## 2. 参数与前端限制

参数 | 接口 | 说明
---|---|---
`id` | `pause` / `batchRestart` / `changeBindStatus` | 活动 ID（单值）
`handleList` | `batchPause` / `batchEnd` | 活动 ID 数组
`pauseNote` | `pause` / `batchPause` | 下架原因
`stop` | `batchPause` | `1`=商品信息错误
`bindStatus` | `changeBindStatus` | `1` 解除 / `0` 恢复
`wholesaleId` | `POST /scm-goods/wholesaleDrug/getWholesale` | 活动 ID；`id` 无效

拦截条件 | 影响
---|---
`isCashAuto≠0`（自动运营） | `pause` / `batchRestart` 报 `40003`
`promotionId≠0`（促销关联） | 同上
代管 / 黑名单 / 库存占用 / 维价管控 / 资信异常 | 同上
`status∉{4,2}` | `batchRestart` 报「没有处于下架状态的活动」
`status≠4` | `batchEnd` 返回成功0个
非拼团 `7` | `changeBindStatus` 报 `40003 修改失败`

## 3. 复验唯一标准

操作 | 复验接口 | 判据
---|---|---
下架 | `POST /scm-goods/wholesaleDrug/wsList` | `status=4`
重上架 | 同上 | `status=0`
结束 | 同上（`status=7` 筛选） | `status=7`；`status=-1` 查不到
关联 | 同上 | `bindStatus`；`getWholesale` 该字段为空

## 4. SCM / PMS / 不可处理边界

场景 | 结论
---|---
非自动运营活动下架 / 重上架 | SCM 可做
自动运营活动（多数自营活动） | SCM `pause` 报 `40003 自动运营活动，不可手动编辑`；`batchPause` 返回成功但 `rightCount=0`
自动运营活动下架 / 重上架 | 转 PMS `update_status`（status=1/2），判据 `data.result=1`
PMS 接口 | `POST /pms-main/ykjWholesaleOperation/updateYkjWholeSaleStatus/v27280`（`wholeSaleId`+`wholeSaleType`+`status`）
自动运营 + 非长期链接 | SCM 与 PMS 均无法处理
集团定价品 + 自动运营 | SCM 与 PMS 均无法处理
结束 | SCM 可做（`status=4`）
关联状态变更 | 仅拼团 `7`，SCM 可做
