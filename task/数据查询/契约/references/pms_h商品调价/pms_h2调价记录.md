# 调价记录 API 契约（PMS 销售管理）

> 页面：`https://pms.ysbang.cn/#/sales-management/price-adjustment-log`（PMS → 销售管理 → 调价记录）。
> 执行器：`scripts/pms_h商品调价/pms_h2调价记录执行器.py`（一文档一执行器，ACTIONS 与本文端点守恒）。
> 本册与 `pms_h1商品调价`（调价发起侧）、`pms_i1调价审核`（审批侧）同属调价域：本册处理**全公司调价日志的查询与导出**，另两册分别处理发起与审批。
> 账号值与 ID 均为占位，由登录态注入或用户指定，禁止硬编码；档位名随子公司与账号权限动态下发，禁止硬编码。

---

## 1. 文档信息

### 1.1 站点与调用约定

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 适用权限 | **仅自营账号可用（强边界）**：摇钱树、SCM 等非自营账号无本板入口，本技能不代操作 |
| 板块 | 调价记录（销售管理线） |
| 页面 URL | `https://pms.ysbang.cn/#/sales-management/price-adjustment-log` |
| API 主域名 | `https://pms.ysbang.cn`（执行器 `--base` 可覆盖） |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动注入 `token`/`buildTime` |

**响应码**：`40001` 成功；`40003` 缺参数/过频；`40004` 参数值非法；`40008` 时间戳失效。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询（列表/价格走势） |
| 一级 | §3 | 导出（返回结构与字段清单） |
| 一级 | §4 | 筛选项枚举与字段对照 |
| 一级 | §5 | 边界与易错 |

---

## 2. 信息查询

### 2.1 调价记录列表

**全公司调价日志**查询入口：本接口返回全公司所有活动的调价历史日志，可按活动ID、商品、操作人与操作时间筛选，并支持按同样条件导出。单活动的 `wholesaleId` 不参与过滤。

`POST /pms-main/channel/priceAdjustLogList/v100`，JSON body：

```json
{
  "page": 1, "pageSize": 10,
  "providerId": "<店铺ID或空>",
  "drug": "<商品信息或空>", "drugCode": "<商品编码或空>",
  "wholesaleDrugId": "<活动ID或空>", "opUser": "<操作人或空>",
  "beginTime": "<起 YYYYMMDD>", "endTime": "<止 YYYYMMDD>",
  "token": "…", "buildTime": "…"
}
```

返回 `data.{total, results[]}`。

- 分页：`page` 从 1 起、`pageSize` 为每页条数，无硬上限；`pageNum` 为服务端兼容别名。
- 单行字段：`wholesaleId`、`drugInfo[]`（批准文号/药师帮ID/商品名称/厂家/规格）、`drugCode`、`opContent.{modifiedBefore,modifiedAfter}`（更改前后，含档位名）、`opNote`（修改备注）、`opUser`、`opTime`、`maximumPrice`/`minimumPrice`/`hotSalePrice`/`reasonablePrice`/`suggestedPrice`（定价建议）、`beBreakLimit`（超限标签，见 §4.2）。

### 2.2 价格走势

`POST /pms-main/channel/priceAdjustLogChart/v471`，JSON body：`{wholesaleId, priceType, beginTime, endTime, ...}`。
- `beginTime`/`endTime` 必填且用 YYYYMMDD，缺失会返回异常；返回按日期的价格序列与每次操作记录。
- `priceType` 缺省用 `"0"`；档位来源由 `priceTypeList` 提供，档位名动态，禁止硬编码。

---

## 3. 导出

### 3.1 导出接口

`POST /pms-main/channel/priceAdjustLogExport/v100`，JSON body：**仅 6 个筛选项，不含分页参数**。

- 无字段选择步骤：调用即生成全量导出。
- 返回 `data.{fileName, excel}`：`excel` 为二维数组（首行是表头），调用方据此生成文件；非异步任务。

### 3.2 导出字段（17 列，顺序固定）

| # | 字段 | # | 字段 |
|---:|---|---:|---|
| 1 | 活动ID | 10 | 修改备注 |
| 2 | 批准文号 | 11 | 定价建议 |
| 3 | 商品ID | 12 | 超限标签 |
| 4 | 商品名称 | 13 | 操作人 |
| 5 | 厂家 | 14 | 操作时间 |
| 6 | 规格 | 15 | 审核状态 |
| 7 | 商品编码 | 16 | 审核人 |
| 8 | 更改前价格 | 17 | 审核人备注 |
| 9 | 更改后价格 | | |

> 「审核状态/审核人/审核人备注」3 列**仅在导出中出现**，列表接口不返回；超限标签枚举同 `beBreakLimit`；档位名动态。

---

## 4. 筛选项枚举与字段对照

### 4.1 筛选项（6 个）

| 界面字段 | 参数名 | 匹配方式 |
|---|---|---|
| 平台店铺 | `providerId` | 非必填；缺省查全公司 |
| 商品信息 | `drug` | 包含（药师帮ID/商品名称）|
| 商品编码 | `drugCode` | 编码匹配 |
| 活动ID | `wholesaleDrugId` | 精确 |
| 操作人 | `opUser` | 包含 |
| 操作时间 | `beginTime`/`endTime` | YYYYMMDD；默认近 7 天，留空不限 |

### 4.2 超限标签 beBreakLimit

| 值 | 含义 |
|---:|---|
| `1` | 超过上限 |
| `2` | 低于下限 |
| `0` / null | 无 |

---

## 5. 边界与易错

- **活动ID 用 `wholesaleDrugId`**：`wholesaleId` 在本接口中不过滤，传它仍返回全量；活动ID筛选必须用 `wholesaleDrugId`。
- **`providerId` 非必填**：缺省可查全公司；登录态默认带当前店铺。
- **分页别名**：列表 UI 用 `page`/`pageSize`，服务端亦接受 `pageNum`/`pageSize`；两者勿混用在同一请求。
- **非最新数据**：列表中的定价建议是提交审批时刻的快照，不代表当前定价；以商品当前价为准。
- **档位动态**：档位名随子公司与账号权限动态下发，以 `opContent` 实际内容为准，禁止硬编码。
- **导出体积**：导出为全量二维数组，数据量大，解析需长超时与足够内存。
- **与另两册分工**：发起调价/改价格走 `pms_h1商品调价`；待审调价/通过拒绝走 `pms_i1调价审核`；查全公司调价日志与导出走本册。
