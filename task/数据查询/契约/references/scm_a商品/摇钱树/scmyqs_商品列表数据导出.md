# scm_a1 商品列表 · 导出 · 摇钱树

**本文档解决的问题**：把商品列表的活动数据导出为本地文件（CSV / XLSX）。

| 你能做什么 | 章节 |
|---|---|
| 按状态导出活动（异步：条件 → 任务 → 下载） | §1.1 |
| 同步导出（直接返回文件） | §1.2 |
| 专项导出（准入价 / 高风险品种 / 组单中心 / 单店上限） | §1.3 |
| 中断导出任务 | §1.4 |
| 查导出参数、凭证、下载格式 | §2 / §3 |
| 查活动状态码 / 任务状态码 / 模板列表 | §4 |
| 参数约束、限流、报错处置 | §5 |

## 0. 总路由

### 0.1 章节导航

| 大类 | 子项 | 章节 | 一句话 |
|---|---|---|---|
| **导出** | 异步导出（全活动） | §1.1 | 条件 → 任务 → 下载 |
|  | 同步导出 | §1.2 | 直接返回二进制 |
|  | 专项导出 | §1.3 | 准入价 / 未同意高风险品种 / 组单中心 / 单店上限 |
|  | 中断任务 | §1.4 | `recordId` 中断导出任务 |
| **参数** | 导出参数 | §2.1 | status / tabCode / sqlParams / wholesaleType / templateType |
|  | 凭证参数 | §2.2 | token / cmsToken / provider_id |
|  | 下载参数 | §3.2 | CSV / GBK / qiniuUrl |
| **辅助取数** | 查询条件 | §4.1 | `getWsListEsQuery` |
|  | 任务列表 | §4.2 | `getExportTaskRecord` |
|  | 模板列表 | §4.5 | `getModelList`，`key=1~15` |
|  | tabCode 映射 | §4.3 | status → tabCode |
|  | 状态码 | §4.4 | 任务状态码 |
| **注意事项** | 参数约束 / 限流 / 常见问题 | §5 | 规则 |

### 0.2 列含义

| 列 | 说明 |
|---|---|
| 操作 | 导出动作 |
| 服务器 | 真实接口：`POST /path` |
| 执行器 | 我们的 CLI：`--action <名>` |
| 参数 | 请求体必填项，两种调法通用 |
| 验证 | ✅ 实测通过 · ⚠️ 未验证 |

**CLI 调用**：

```bash
python scripts/scm_a商品/摇钱树/scmyqs_商品列表数据导出执行器.py \
  --path <服务器列的 path> --method POST --set k=v \
  --no-auto-login --out <out.json> --payload-file <body.json>
```

**写操作**（`cancel_export_task`）须加 `--confirm-write "<理由>"`。

**`--payload-file` body**：`{"token":"<ysbang_adminToken>","platform":"scm-admin","version":"1.0.3",<业务字段>}`

### 0.3 操作清单

| 操作 | 服务器 | 执行器 | 参数 | 验证 |
|---|---|---|---|---|
| **异步导出** | `POST /scm-goods/excelExport/getWsListEsQuery`<br>`POST /export-file/file/exportWholesaleDrug/v100` | `--action getWsListEsQuery`<br>`--action export_wholesale` | `status` / `wholesaleType` → `sqlParams`<br>`sqlParams` / `wholesaleType` / `tabCode` / `templateType` | ✅ |
| **同步导出** | `POST /scm-order/wholesaleOrder/exportWholesaleDetail` | `--action export` | status / tabCode | ✅ |
| **准入价** | `POST /scm-goods/wholesaleDrug/exportAccessPrice` | `--action exportAccessPrice` | 无业务参数 | ✅ |
| **未同意高风险品种** | `POST /scm-goods/wholesaleDrug/exportNoAgreeHighRiskDrug` | `--action exportNoAgreeHighRiskDrug` | 无业务参数 | ✅ |
| **组单中心** | `POST /export-file/file/exportGroupOrderCenterWholesale/v100` | `--action export_group_center` | 无业务参数 | ✅ |
| **建议调整单店上限** | `POST /export-file/file/exportSuggestMaxAmPerStoreWholesale/v100` | `--action export_suggest_max_am` | 无业务参数 | ✅ |
| **任务列表** | `POST /export-file/file/getExportTaskRecord/v100` | `--action export_task_list` | pageNo / pageSize | ✅ |
| **中断任务** | `POST /export-file/file/interruptTask/v100` | `--action cancel_export_task` | recordId | ✅ |
| **模板列表** | `POST /scm-goods/excelExport/getModelList` | — | `key`（1~15） | ✅ |

### 0.3.1 操作 × 活动类型（wholesaleType）

| 操作 | `1`（一口价） | `4`（特价不可用券） | `8`（批购包邮） | `7`（普通拼团） |
|---|---|---|---|---|
| **异步导出** | ✅ | ✅ | ✅ | ✅ |
| **同步导出** | ✅ | ✅ | ✅ | ✅ |

### 0.3.2 操作 × 活动状态（status）

| 操作 | `0` 进行中 | `1` 待开始 | `2` 缺货下架 | `3` 价格审核失败 | `4` 已下架 | `5` 资质待审核 | `6` 资质不通过 | `7` 已结束 | `8` 未动销下架 | `-1` 全部 |
|---|---|---|---|---|---|---|---|---|---|---|
| **指定状态导出** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **全部状态导出** | — | — | — | — | — | — | — | — | — | ✅（**不含已结束**） |

## 1. 多步调用链

### 1.1 异步导出（3 步）

| 步 | 做什么 | 服务器 | 参数 | 说明 |
|---|---|---|---|---|
| ① | 取查询条件 | `POST /scm-goods/excelExport/getWsListEsQuery` | `token`<br>`status=0`（进行中）<br>`wholesaleType=json:[1]` | 返回 `data.sqlParams`（ES 查询 JSON 字符串）<br>**不含 `tabCode` 字段** |
| ② | 提交任务 | `POST /export-file/file/exportWholesaleDrug/v100` | `sqlParams`<br>`wholesaleType`（`JSON.stringify` 结果）<br>`tabCode`<br>`templateType=10` | **`sqlParams` 含特殊字符，必须用 `--payload-file` 传整个 body**<br>返回 `data.recordId` |
| ③ | 轮询下载 | `POST /export-file/file/getExportTaskRecord/v100` | `pageNo`<br>`pageSize` | 拉取任务列表后**客户端按 `recordId` 匹配**（该接口无 `recordId` 入参），判据见 §4.4<br>`status=3` 且 `qiniuUrl` 非空时下载 |

### 1.2 同步导出（1 步）

| 步 | 做什么 | 服务器 | 参数 | 说明 |
|---|---|---|---|---|
| ① | 导出 | `POST /scm-order/wholesaleOrder/exportWholesaleDetail` | `token`<br>`status`<br>`tabCode`<br>**`wholesaleId`** | 返回二进制 xlsx；**不传 `wholesaleId` 只得到 8 列表头、0 数据行** |

### 1.3 专项导出（1 步）

| 操作 | 服务器 | 参数 | 返回 |
|---|---|---|---|
| **准入价** | `POST /scm-goods/wholesaleDrug/exportAccessPrice` | `token` | 二进制 XLSX |
| **未同意高风险品种** | `POST /scm-goods/wholesaleDrug/exportNoAgreeHighRiskDrug` | `token` | 二进制 XLSX |
| **组单中心** | `POST /export-file/file/exportGroupOrderCenterWholesale/v100` | `token` | 异步任务 `recordId` |
| **建议调整单店上限** | `POST /export-file/file/exportSuggestMaxAmPerStoreWholesale/v100` | `token` | 异步任务 `recordId` |

**组单中心导出仅在 `isGroupCenterOrder===1` 时显示。**

### 1.4 中断任务（1 步）

| 步 | 做什么 | 服务器 | 参数 | 说明 |
|---|---|---|---|---|
| ① | 中断 | `POST /export-file/file/interruptTask/v100` | `token`<br>`recordId`（**来自 §4.2 任务列表**） | 缺 `recordId` 报 `40004 must not be null`<br>`recordId` 不存在报 `40003 中断导出任务失败,导出记录不存在` |

## 2. 整页参数明细

### 2.1 导出参数

| 页面字段 | 服务器 | 参数 | 示例值 | 必填/缺报错 | 说明 |
|---|---|---|---|---|---|
| **活动状态** | `getWsListEsQuery` | `status` | `0` | 必填 | 见 §4.3 |
| **活动类型** | 同上 | `wholesaleType` | `json:[1]` | 必填 | JSON 数组 |
| **查询条件** | `exportWholesaleDrug` | `sqlParams` | ①返回的字符串 | 必填 | **必须用 `--payload-file`** |
| **页签码** | 同上 | `tabCode` | `on_sale` | 必填 | 见 §4.3 |
| **模板类型** | 同上 | `templateType` | `10` | 必填 | 固定 `10` |
| **任务 ID** | `interruptTask` | `recordId` | `8127327` | 必填 | 缺报 `40004 must not be null` |

### 2.2 凭证参数（登录凭证字段，执行器自动注入，不手工传）

| 页面字段 | 参数 | 示例值 | 说明 |
|---|---|---|---|
| **token** | `token` | `ysbang_adminToken`（32 位） | 所有接口公共参数 |
| **cmsToken** | `cms_token` | — | 登录后凭证 |
| **providerId** | `provider_id` | `22796` | 本账号 |

## 3. 独立参数明细

### 3.1 任务列表参数

| 页面字段 | 服务器 | 参数 | 说明 |
|---|---|---|---|
| **页码** | `getExportTaskRecord` | `pageNo` | 从 `1` 开始 |
| **每页条数** | 同上 | `pageSize` | 常用 `10` / `30` |

### 3.2 下载参数

| 页面字段 | 参数 | 说明 |
|---|---|---|
| **下载链接** | `qiniuUrl` | `status=3` 时非空 |
| **文件类型** | — | **CSV**（`qiniuUrl` 后缀 `.csv`） |
| **文件编码** | — | **GBK** |
| **Referer** | Header | 可选，带与不带均返回同样字节 |

## 4. 辅助取数接口

### 4.1 查询条件（1 步）

| 取什么 | 服务器 | 参数 | 说明 | 返回 |
|---|---|---|---|---|
| ES 查询条件 | `POST /scm-goods/excelExport/getWsListEsQuery` | `token` + `status` + `wholesaleType` | `status` 决定查询范围 | `data.sqlParams` |

### 4.2 任务列表（1 步）

| 取什么 | 服务器 | 参数 | 说明 | 返回 |
|---|---|---|---|---|
| 导出任务 | `POST /export-file/file/getExportTaskRecord/v100` | `token` + `pageNo` + `pageSize` | 按 `recordId` 匹配 | `data.exportTaskRecordPageResult.results` |

### 4.3 活动状态码（`activityStatus`）→ tabCode 映射（前端页签约定，服务端不校验）

| `activityStatus` | 常量 | tabCode | 页签 |
|---:|---|---|---|
| `0` | `PENDING` | `on_sale` | 进行中 |
| `1` | `TO_BE_START` | `not_start` | 待开始 |
| `2` | `OUT_OF_STOCK` | `auto_off` | 缺货下架 |
| `3` | `PRICE_APPROVAL_FAILED` | `price_audit_fail` | 价格审核失败 |
| `4` | `LOWER_OFF_SHELF` | `off_sale` | 已下架 |
| `5` | `QUALIFICATION_TO_BE_REVIEWED` | `wait_audit` | 资质待审核 |
| `6` | `FIAILE_TO_QUALIFICATION` | `not_through` | 资质不通过 |
| `7` | `CLOSED` | `already_over` | 已结束 |
| `8` | `DONG_XIAO` | `8` | 未动销下架 |
| `-1` | — | `all` | 全部（**不含已结束**） |

### 4.4 任务状态码（`taskStatus`）

| `taskStatus` | 含义 | 处置 |
|---:|---|---|
| `1` | 进行中 | 等 |
| `2` | 等待中 | 等 |
| **`3`** | **已完成** | **`qiniuUrl` 非空时下载** |
| `4` | 异常/中间态 | 继续轮询（该状态可能为中间态） |
| `5` | 已过期 | 重新提交 |

**提交后约 30~60 秒内 `taskStatus=3`，建议每 5~10 秒轮询一次。**

### 4.5 模板列表（1 步）

| 取什么 | 服务器 | 参数 | 说明 | 返回 |
|---|---|---|---|---|
| 批量更新模板 | `POST /scm-goods/excelExport/getModelList` | `key`（整数 1~15） | `0` 或 `16` 及以上报 `40003 所传关键字错误` | `data.filename` / `data.header` |

**`key` → 模板对照：**

| `key` | 模板文件 | 表头 |
|---:|---|---|
| `1` | 批量更新活动App排序模板数据.xlsx | 活动id / 排序 |
| `2` | 批量更新佣金模板数据.xlsx | 活动ID / 佣金设置（1为绝对金额，2为点数设置） / 省级分销省级佣金 / 市级分销省级佣金 / 市级分销市级佣金 …（8 列） |
| `3` | 批量更新商品信息模板数据.xlsx | 商品编码/商品ID / 值 |
| `4` | 批量更新活动备注模板数据.xlsx | 活动ID / 活动备注 |
| `5` | 批量修改商圈模板数据.xlsx | 活动ID |
| `6` | 批量修改截止日期模板数据.xlsx | 活动ID / 活动截止日期 |
| `7` | 批量修改阶梯价模板数据.xlsx | 活动ID / 促销起始数量1 / 阶梯价1 / 促销起始数量2 / 阶梯价2 …（7 列） |
| `8` | 批量修改起拼数量模板数据.xlsx | 活动ID / 起拼数量 |
| `9` | 批量上架模板数据.xlsx | 活动ID |
| `10` | 批量修改成团价，起拼数量和设置阶梯价模板数据.xlsx | 活动ID / 起拼数量 / 成团价 / 是否设置阶梯价 / 促销起始数量1 …（10 列） |
| `11` | 批量下架模板数据.xlsx | 活动ID |
| `12` | 批量修改每次点击加购盒数模板数据.xlsx | 活动ID / 每次点击加购盒数 |
| `13` | 批量成团价模板数据.xlsx | 活动ID / 成团价 |
| `14` | 批量设置虚拟供应商模板数据.xlsx | 活动ID / 设置虚拟供应商 |
| `15` | 批量导入黑名单商圈模板数据.xlsx | 城市 / 区县 / 街道 |

## 5. 注意事项

### 5.1 参数约束

| 项 | 要求 |
|---|---|
| **`sqlParams` 传参** | **必须用 `--payload-file` 传整个 body**；用 `--set` 返回 HTTP 400 |
| **`wholesaleType` 格式** | ①用 `json:[1]`；②用 `JSON.stringify([1])` 即 `'["1"]'` |
| **`templateType`** | 固定 `10`，不可省略 |
| **`tabCode`** | 前端页签标识（见 §4.3）；**服务端不校验该值**，查询范围完全由 `sqlParams` 决定；全部状态用 `all` |
| **凭证** | `token` 取 `ysbang_adminToken`；执行器 `token_of` 自动取值 |
| **导出列** | 列集合随权限与筛选条件变化，**按表头名取值，不写死列号** |
| **价格列名** | 随账号变化，按 `priceTypeName` 匹配，不按固定中文名 |
| **全部状态导出** | 前端提示「不含已结束」；已结束须用 `status=7` 指定状态导出 |

### 5.2 限流

| 接口 | 限流 |
|---|---|
| `getWsListEsQuery` | 1 次/分钟 |
| `exportWholesaleDrug` | 1 次/分钟 |

**报错 `40003 导出数据失败,您在一分钟内提交多次请求,请待会再试` → 等 ≥80 秒重试。**

### 5.3 常见坑

**`40003` 三种语境：**

| 语境 | 报错 | 处置 |
|---|---|---|
| 限流 | `40003 导出数据失败,您在一分钟内提交多次请求,请待会再试` | 等 ≥80 秒 |
| 模板 key 非法 | `40003 所传关键字错误` | `key` 取 `1~15` |
| 中断记录不存在 | `40003 中断导出任务失败,导出记录不存在` | 核对 `recordId` |

| 现象 | 原因 |
|---|---|
| HTTP 400 无具体错误 | `sqlParams` 用 `--set` 传 → 改 `--payload-file` |
| `code=40020 该操作需要登录` | token 缺失或过期 |
| 任务 `status=5` | 已过期，重新提交 |
| 下载文件乱码 | 编码为 GBK，需转码 |
| `40003 中断导出任务失败,导出记录不存在` | `cancel_export_task` 的 `recordId` 不存在 |

