# scm_a1 商品列表 · 数据导出 · 自营

**本文档解决的问题**：把商品列表数据导出为本地文件（CSV / XLSX）。

**边界**：本册只覆盖导出（读操作）。活动编辑 / 复制 / 上下架见 `scmyqs_商品列表活动修改.md`（摇钱树）/ `scmzy_商品列表活动修改.md`（自营）；登录会话建立见凭证文档。

| 你能做什么 | 章节 |
|---|---|
| 异步导出（指定状态 / 全部状态 / 组单中心 / 单店上限） | §1.1 |
| 同步导出（准入价 / 未告知高风险 / 采购明细） | §1.2 |
| 中断导出任务 | §1.3 |
| 查导出参数、凭证、会话判据 | §2 |
| 查任务列表与下载参数 | §3 |
| 查 tabCode 映射 / 任务状态码 / 工具接口 | §4 |
| 参数约束、限流、常见坑、接口清单 | §5 |

## 0. 总路由

### 0.1 章节导航

| 大类 | 子项 | 章节 | 一句话 |
|---|---|---|---|
| **导出** | 异步导出（3 步） | §1.1 | 查询条件 → 提交 → 轮询下载 |
|  | 同步导出（1 步） | §1.2 | 直接返回文件流 |
|  | 中断任务（1 步） | §1.3 | `recordId` 中断 |
| **参数** | 导出参数 | §2.1 | sqlParams / wholesaleType / tabCode / templateType |
|  | 凭证与会话 | §2.2 | 扫码会话 + `templateId=468` |
| **辅助** | 任务列表 / 下载 | §3 | 按 `recordId` 核对 |
|  | tabCode / 任务状态 / 工具接口 | §4 | 页签映射与状态码 |
| **注意** | 约束 / 限流 / 坑 / 接口清单 | §5 | 1 分钟 2 次 |

### 0.2 列含义

| 列 | 说明 |
|---|---|
| 操作 | 导出动作 |
| 服务器 | 真实接口：`POST /path` |
| 执行器 | 我们的 CLI：`--action <名>` |
| 参数 | 请求体必填项，两种调法通用 |
| 验证 | ✅ 可用 · ⚠️ 未验证 |

### 0.3 操作清单

| 操作 | 服务器 | 执行器 | 参数 | 验证 |
|---|---|---|---|---|
| **异步导出** | `POST /scm-goods/excelExport/getWsListEsQuery`<br>`POST /export-file/file/exportWholesaleDrug/v100` | `--action export_wholesale` | `sqlParams` / `wholesaleType` / `tabCode` / `templateType=10` | ✅ |
| **组单中心** | `POST /export-file/file/exportGroupOrderCenterWholesale/v100` | `--action export_group_center` | 无业务参数 | ✅ |
| **单店上限** | `POST /export-file/file/exportSuggestMaxAmPerStoreWholesale/v100` | `--action export_suggest_max_am` | 无业务参数 | ✅ |
| **准入价** | `POST /scm-goods/wholesaleDrug/exportAccessPrice` | `--action exportAccessPrice` | 无业务参数 | ✅ |
| **未告知高风险** | `POST /scm-goods/wholesaleDrug/exportNoAgreeHighRiskDrug` | `--action exportNoAgreeHighRiskDrug` | 无业务参数 | ✅ |
| **采购明细导出** | `POST /scm-order/wholesaleOrder/exportWholesaleDetail` | `--action export` | `wholesaleId` | ✅ |
| **任务列表** | `POST /export-file/file/getExportTaskRecord/v100` | `--action export_task_list` | `pageNo` / `pageSize` | ✅ |
| **中断任务** | `POST /export-file/file/interruptTask/v100` | `--action cancel_export_task` | `recordId` | ✅ |

### 0.3.1 操作 × 活动类型（wholesaleType）

| 操作 | `1` 一口价 | `4` 特价 | `5` 限时特价 | `10` 赠品 | `8` 批购包邮 | `7` 普通拼团 | `71` 诊所拼团 |
|---|---|---|---|---|---|---|---|
| **异步导出（指定状态）** | ✅ | ✅ | 无数据验证 | 无数据验证 | 无数据验证 | ✅ | 无数据验证 |
| **异步导出（全部状态）** | ✅ | ✅ | 无数据验证 | 无数据验证 | 无数据验证 | ✅ | 无数据验证 |
| **同步导出** | ✅ | ✅ | 无数据验证 | 无数据验证 | 无数据验证 | ✅ | 无数据验证 |

> 导出范围由 `wholesaleType` 决定；指定状态用 `tabCode` 映射（§4.3），全部状态用 `tabCode=all` 且不含已结束。

### 0.3.2 操作 × 活动状态（status）

| 操作 | `0` 进行中 | `1` 待开始 | `2` 缺货下架 | `3` 未上架 | `4` 已下架 | `5` 资质待审核 | `6` 资质不通过 | `7` 已结束 | `8` 未动销下架 | `-1` 全部 |
|---|---|---|---|---|---|---|---|---|---|---|
| **异步导出（指定状态）** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| **异步导出（全部状态）** | — | — | — | — | — | — | — | — | — | ✅（**不含已结束**） |

## 1. 多步调用链

### 1.1 异步导出（3 步）

| 步 | 做什么 | 服务器 | 参数 | 说明 |
|---|---|---|---|---|
| ① | 取查询条件 | `POST /scm-goods/excelExport/getWsListEsQuery` | `status`<br>`wholesaleType`（`json:[1]`） | 返回 `data.sqlParams`（长字符串）+ `data.wholesaleType` |
| ② | 提交任务 | `POST /export-file/file/exportWholesaleDrug/v100` | `sqlParams`<br>`wholesaleType`（①返回数组，无空格 JSON）<br>`tabCode`<br>`templateType=10` | **`sqlParams` 必须用 `--payload-file` 传整个 body**<br>**与①间隔 ≥75 秒**<br>返回 `data.recordId` |
| ③ | 核对并下载 | `POST /export-file/file/getExportTaskRecord/v100` | `pageNo` / `pageSize` | 按 `recordId` 匹配，**核对 `templateId=468`**；`status=3` 且 `qiniuUrl` 非空时下载 |

**导出菜单**（自动化一律直接调 API，不点 UI 菜单）：

```text
导出指定状态数据 / 导出所有状态数据 / 导出组单中心活动
导出未上架的普通拼团准入价 / 导出建议调整单店上限的包邮类活动 / 导出未勾选告知书的活动
```

**全部状态**：`tabCode=all` 表示全部状态（不含已结束）；指定状态用 `tabCode` 映射（§4.3）。

### 1.2 同步导出（1 步）

| 菜单 | 服务器 | 执行器 | 参数 | 返回 |
|---|---|---|---|---|
| 准入价 | `POST /scm-goods/wholesaleDrug/exportAccessPrice` | `--action exportAccessPrice` | 无 | 二进制 XLSX |
| 未告知高风险 | `POST /scm-goods/wholesaleDrug/exportNoAgreeHighRiskDrug` | `--action exportNoAgreeHighRiskDrug` | 无 | 二进制 XLSX |
| 采购明细 | `POST /scm-order/wholesaleOrder/exportWholesaleDetail` | `--action export` | `wholesaleId`（标量用 `--set wholesaleId=<值>`） | 二进制 XLSX；**不传只回空表** |

### 1.3 中断任务（1 步）

| 步 | 服务器 | 参数 | 说明 |
|---|---|---|---|
| ① | `POST /export-file/file/interruptTask/v100` | `recordId` | 写操作，须 `--confirm-write` |

## 2. 整页参数明细

### 2.1 导出参数

| 页面字段 | 参数 | 示例值 | 必填/约束 |
|---|---|---|---|
| 查询条件 | `sqlParams` | ①返回的长字符串 | 必填，**必须 `--payload-file`** |
| 活动类型 | `wholesaleType` | ① `json:[1]`；② ①返回的数组（如 `["1"]` / `["normal_group"]`） | ②必须回传①的返回值，不臆造类型名 |
| 页签码 | `tabCode` | `on_sale` / `all` | 指定状态按 §4.3；全部状态 `all` |
| 模板类型 | `templateType` | `10` | 固定，执行器已默认 |
| 活动状态 | `status` | `0` / `-1` | ①必填 |

### 2.2 凭证与会话

| 项 | 说明 |
|---|---|
| `token` | `ysbang_adminToken`（32 位），执行器自动注入 |
| **会话判据** | 导出任务 `templateId=468`；非 468 说明会话不正确 |
| **会话来源** | 需扫码账号必须经 `loginWx` 建立「扫码专用会话」；免扫码账号走 `passwdLow` |
| 登录流程 | 见凭证 / 登录文档，本册不重复 |

## 3. 独立参数明细

### 3.1 任务列表参数

| 参数 | 说明 |
|---|---|
| `pageNo` / `pageSize` | 分页，执行器默认 `1` / `10` |

### 3.2 下载参数

| 项 | 说明 |
|---|---|
| `qiniuUrl` | `status=3` 时非空 |
| Referer | `https://scm.ysbang.cn/`（否则 403） |
| 文件编码 | **GBK** |
| 文件解析 | 按表头名取值，不写死列号或列数 |

> **下载无现成 action**：用 `qiniuUrl` + `Referer` 头自行请求（如 Python `requests` / `urllib`）。 |

## 4. 辅助取数接口

### 4.1 查询条件（1 步）

| 服务器 | 参数 | 返回 |
|---|---|---|
| `POST /scm-goods/excelExport/getWsListEsQuery` | `status` + `wholesaleType` | `data.sqlParams` + `data.wholesaleType` |

> 该接口未封装为 action，用 `--path` 直调。

### 4.2 任务列表（1 步）

| 服务器 | 参数 | 返回 |
|---|---|---|
| `POST /export-file/file/getExportTaskRecord/v100` | `pageNo` / `pageSize` | `data.exportTaskRecordPageResult.results[]` |

### 4.3 活动状态码 → tabCode 映射

| status | 常量 | tabCode | 页签 |
|---:|---|---|---|
| `0` | PENDING | `on_sale` | 进行中 |
| `1` | TO_BE_START | `not_start` | 待开始 |
| `2` | OUT_OF_STOCK | `auto_off` | 缺货下架 |
| `3` | PRICE_APPROVAL_FAILED | `price_audit_fail` | 价格审核不通过 |
| `4` | LOWER_OFF_SHELF | `off_sale` | 已下架 |
| `5` | QUALIFICATION_TO_BE_REVIEWED | `wait_audit` | 资质待审核 |
| `6` | FIAILE_TO_QUALIFICATION | `not_through` | 资质不通过 |
| `7` | CLOSED | `already_over` | 已结束 |
| `8` | DONG_XIAO | `8` | 未动销下架 |
| `-1` | — | `all` | 全部（**不含已结束**） |

### 4.4 任务状态码

| status | 含义 | 处置 |
|---:|---|---|
| `1` | 进行中 | 等 |
| `2` | 等待中 | 等 |
| `3` | 已完成 | `qiniuUrl` 非空时下载 |
| `4` | 异常 / 中间态 | 继续轮询，**不要重新提交**；全部状态导出需 15~30 分钟 |
| `5` | 已过期 | 重新提交导出任务 |

## 5. 注意事项

### 5.1 参数约束

| 项 | 要求 |
|---|---|
| **`sqlParams` 传参** | 必须用 `--payload-file`；用 `--set` 返回 HTTP 400 |
| **`wholesaleType`** | ①用 `json:[1]`，②用 JSON 字符串 |
| **`templateType`** | 固定 `10` |
| **会话** | `templateId=468` 是唯一判据；非 468 重新建立会话 |
| **导出列** | 随账号权限变化，按表头名取值，禁止写死列号 |
| **动态列** | `getPriceTypes` 每档生成一列，列名 = `priceTypeName` |

### 5.2 限流

| 接口 | 计数 |
|---|---|
| `getWsListEsQuery` | 1 次 |
| `exportWholesaleDrug` | 1 次 |

**1 分钟上限 2 次** → 完整一轮导出占满配额，1 分钟只能导 1 张表。

**①与②之间必须间隔 ≥75 秒**；账号已有近期请求时会提前触限。组单中心 / 单店上限导出不计入该限流。

| 报错 | 处置 |
|---|---|
| `40003 导出数据失败,您在一分钟内提交多次请求,请待会再试` | 等 ≥75 秒重试 |

### 5.3 常见坑

| 现象 | 原因与处置 |
|---|---|
| 提交返回 `code=40001` 但任务异常 | 必须核对 `templateId=468`；非 468 会话不正确 |
| `status` 非 3 时 `fileName` 为空 | 用 `export_task_list` 按 `recordId` 核对 |
| 下载 403 | 缺 `Referer: https://scm.ysbang.cn/` |
| 文件乱码 | 编码 GBK |
| 导出列数不符预期 | 列集合随权限变化，按表头名取 |
| 导出无响应 | 自动化直接调 API，不点 UI 菜单 |

### 5.4 接口清单

| 用途 | action | path |
|---|---|---|
| 查询条件 | — | `POST /scm-goods/excelExport/getWsListEsQuery` |
| 异步：列表导出 | `export_wholesale` | `POST /export-file/file/exportWholesaleDrug/v100` |
| 异步：组单中心 | `export_group_center` | `POST /export-file/file/exportGroupOrderCenterWholesale/v100` |
| 异步：单店上限 | `export_suggest_max_am` | `POST /export-file/file/exportSuggestMaxAmPerStoreWholesale/v100` |
| 同步：准入价 | `exportAccessPrice` | `POST /scm-goods/wholesaleDrug/exportAccessPrice` |
| 同步：未告知高风险 | `exportNoAgreeHighRiskDrug` | `POST /scm-goods/wholesaleDrug/exportNoAgreeHighRiskDrug` |
| 同步：采购明细 | `export` | `POST /scm-order/wholesaleOrder/exportWholesaleDetail` |
| 任务列表 | `export_task_list` | `POST /export-file/file/getExportTaskRecord/v100` |
| 中断任务 | `cancel_export_task` | `POST /export-file/file/interruptTask/v100` |
