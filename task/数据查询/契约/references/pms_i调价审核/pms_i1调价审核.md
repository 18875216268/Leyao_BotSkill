# 调价审核 API 契约（PMS 销售管理）

> 页面：`https://pms.ysbang.cn/#/sales-management/price-adjustment-audit`（PMS → 销售管理 → 商品调价审核）。
> 执行器：`scripts/pms_i调价审核/pms_i1调价审核执行器.py`（一文档一执行器，ACTIONS 与本文端点守恒）。
> 与 `pms_h商品调价`（调价发起侧）是不同页面、不同接口族：本板处理**别人提交的调价申请**的通过/拒绝。
> 账号值与 ID 均为占位，由登录态注入或用户指定，禁止硬编码。

---

## 1. 文档信息

### 1.1 站点与调用约定

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 适用权限 | **仅自营账号可用（强边界）**：摇钱树、SCM 等非自营账号无本板入口，本技能不代操作；本板档位集合随子公司与账号权限动态变化，禁止硬编码。登录凭证由 `auth/pms_0登录器.py` 注入 |
| 板块 | 商品调价审核（销售管理线） |
| 页面 URL | `https://pms.ysbang.cn/#/sales-management/price-adjustment-audit` |
| API 主域名 | `https://pms.ysbang.cn`（执行器 `--base` 可覆盖） |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动注入 token/buildTime/providerId/timestamp |

**公共参数**：`/api/*` 前缀端点须在 body 带 `platform=web`、`appVersion=14.30.1`、`module`、`timestamp`（实时）、`buildTime`、`providerId`、`userId`、`token`；缺失报 `40003 缺少参数：platform` 或 `40008 时间戳无效`。`/pms-main/*` 端点仅需业务参数 + `token`/`buildTime`（执行器统一注入）。**走执行器无需手拼。**

**响应码**：`40001` 成功；`40003` 缺参数/提交过频；`40004` 参数值非法；`40008` 时间戳失效。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询（待审列表/计数/选项/调价记录） |
| 一级 | §3 | 业务操作（批量审核/单项审核/撤销，写） |
| 一级 | §4 | 字段对照与枚举 |
| 一级 | §5 | 边界与易错 |

---

## 2. 信息查询

### 2.1 待审列表与计数

| 接口 | path | 参数位置 | 返回 |
|---|---|---|---|
| `auditWaitList` | `POST /pms-main/sale/auditWaitList/v100` | **JSON body** | `data[]`：活动列表（含 `wholesaleId`/`priceList[]`）|
| `auditWaitListCount` | `POST /pms-main/sale/auditWaitListCount/v100` | JSON body | `data.{count}` |

请求体（列表）：

```json
{
  "page": 1, "pageSize": 10,
  "providerId": "<店铺ID或空>", "warehouseIdArr": [],
  "drug": "<商品信息或空>", "drugCode": "<商品编码或空>",
  "wholesaleDrugId": "<活动ID或空>", "opUser": "<操作人或空>",
  "beginTime": "<起 YYYYMMDD>", "endTime": "<止 YYYYMMDD>",
  "status": 0, "frFlag": 0, "provinceRank": 0, "negativeProfit": -1,
  "token": "…", "buildTime": "…"
}
```

- `beginTime`/`endTime` 格式为 **YYYYMMDD**（不是带横线日期）。
- 分页：`page` 从 1 起，`pageSize` 为每页条数；设 ≥ 总数可一次取全量。
- 多条件同时提交为 AND 语义；文本类条件为包含匹配。

### 2.2 审核备注候选项与上传凭证

| action | path | 返回 |
|---|---|---|
| `agreeNoteOptions` | `POST /api/Purchase/getAuditAgreeNote/v330` | `data[]`（通过备注候选，通常为空）|
| `refuseNoteOptions` | `POST /api/Purchase/getAuditRefuseNote/v330` | `data[{codeValue,codeName}]`（拒绝原因候选项）|
| `qiniuConfig` | `POST /api/general/getQiNiuConfig/v371` | `data.{token,url,path}`（图片上传凭证）|

图片上传：先取 `qiniuConfig`，再把文件直传 `https://upload.qiniup.com/`，上传后用 `path + 文件名` 作为审核请求的 `notePic`。图片格式限 jpg/png/jpeg/gif/tif/bmp，单张。

### 2.3 调价记录

| action | path | 参数位置 | 必填 |
|---|---|---|---|
| `priceTypeList` | `POST /api/channel/getPriceTypeList/v350` | **form** | `wholesaleId` |
| `priceAdjustLogChart` | `POST /pms-main/channel/priceAdjustLogChart/v471` | **JSON body** | `wholesaleId`,`priceType`,`beginTime`,`endTime` |
| `priceAdjustLogList` | `POST /pms-main/channel/priceAdjustLogList/v100` | JSON body | `providerId` |
| `adjustPriceAuditLog` | `POST /pms-main/sale/adjustPriceAuditLog/v100` | JSON body | 按账号要求 |
| `viewAuditItem` | `POST /pms-main/channel/viewAuditItem/v100` | JSON body | `{wsdlId}`；详情页单档位待审项，无则 `data=null` |

> `priceAdjustLogChart` 的 `beginTime`/`endTime` 缺失会返回 `40003 NullPointerException`；日期用 YYYYMMDD。
> `priceAdjustLogList` 返回全公司日志（单活动 `wholesaleId` 不过滤），须用 `providerId` 限定范围。

---

## 3. 业务操作（写，须 --confirm-write）

### 3.1 批量审核

`POST /pms-main/sale/batchHandleAudit/v393`，JSON body：

| 参数 | 说明 |
|---|---|
| `pass` | `1`=通过 / `0`=拒绝 |
| `note` | 备注内容（必填，上限 100 字）|
| `notePic` | 图片路径（来自 qiniuConfig.path + 文件名）；无图传 `""` |
| `wsdlIds` | 调价申请 ID 数组（来自待审列表 `priceList[].wsdlId`）|

提交后对应 `wsdlIds` 从待审列表移除（通过）/进入拒绝态（拒绝）。

### 3.2 单项审核与撤销

| action | path | 说明 |
|---|---|---|
| `handleAuditItem` | `POST /pms-main/sale/handleAuditItem/v351` | 详情页「拒绝/同意」单项提交 |
| `cancelAudit` | `POST /sale/cancelAudit/v351` | 撤销审核 |

`handleAuditItem` 请求体：`{wsdlId:<当前申请ID>, pass, note, notePic, ...formData}`。
**pass 取值与批量审核不同**：`1`=通过 / `2`=拒绝（详情页审批流的枚举）；批量审核 `batchHandleAudit` 的拒绝是 `0`。
提交后由响应 `data.next` 决定后续：`1`=跳 `nextId` 下一条；`0`/`-1`=无更多可审，隐藏按钮。
审批日志用 `adjustPriceAuditLog`（`{wsdlId}`），进度含各审批节点与操作人、备注、图片。

---

## 4. 字段对照与枚举

### 4.1 审核结果 status

| 值 | 含义 |
|---:|---|
| `-1` | 全部 |
| `0` | 待审核（默认）|
| `-2` | 审核中 |
| `1` | 审核通过 |
| `2` | 审核拒绝 |

### 4.2 其它筛选

| 字段 | 取值 |
|---|---|
| `frFlag` | 0=全部；1=非首推；2=首推 |
| `provinceRank` | 0=全部；1=1-500；2=501-1000；3=1001-2000；4=2001-5000；5=5001-10000；6=10000+ |
| `negativeProfit` | -1=全部；1=是；0=否 |

### 4.3 待审行结构

- 顶层：`wholesaleId`（活动ID）、`wholesaleTypeName`、`warehouseName`、`drugInfo[]`（商品信息行）、`drugCode`、`group[]`（业务商圈）、`storetype`（供货对象）、`stock[]`（库存参考）、`estOutboundCost`、`minAmount`、`maxAmountPerStore`、`priceList[]`。
- `priceList[]` 档位（**动态**：档位集合由后端按活动、子公司与账号权限下发，数量与名称不固定，禁止硬编码；取数以列表响应 `priceList[].name` 与档位下拉 `priceTypeList` 为准）：`wsdlId`（申请ID）、`name`（档位名，动态）、`modifiedBefore`（挂网价）、`modifiedAfter`（调后价）、`discount`（折后价）、`rate`（参考毛利率）、`ruleDesc`（命中规则）、`opNote`（修改备注）、`opUser`、`opTime`、`needAudit`（1=需审核/0=仅查看）、`statusName`、`maximumPrice`/`minimumPrice`/`reasonablePrice`/`hotSalePrice`（定价建议）、`beBreakLimit`（价格边界状态）。

---

## 5. 边界与易错

- **与 pms_h 的分工**：本板只做「审核通过/拒绝」，不做「改价格」；调价发起走 `pms_h商品调价`。
- **needAudit**：只有 `needAudit=1` 的档位可勾选审核；`=0` 的只能查看，勾选无效。
- **pass 枚举两套**：批量 `batchHandleAudit` 用 1通过/0拒绝；单项 `handleAuditItem` 用 1通过/2拒绝，勿混用。
- **批量审核粒度**：`wsdlIds` 是档位申请 ID，不是活动 `wholesaleId`；活动的勾选会展开为其下所有需审档位。
- **选择层级**：列表顶层勾选=全选所有活动的需审档位（弹窗提示总活动数与总申请数）；勾选单个活动=选该活动下全部需审档位；展开后逐档勾选=只选该档位；三级选择最终都收敛为 `wsdlIds` 数组。
- **文本搜索**：商品信息/商品编码/活动ID/操作人为包含匹配；活动ID用 `wholesaleDrugId` 传，非详情里的 `wholesaleId`。
- **写操作安全**：批量通过/拒绝会真实改变审批状态；执行器要求 `--confirm-write`，拒绝前须确认对象与备注。
- **拒绝备注**：拒绝时界面提供 4 个候选项（`refuseNoteOptions`），也可自由输入；通过后备注可为空（界面默认「同意」）。
- **图片**：先取上传凭证再直传七牛，`notePic` 用返回的相对 path，不是完整 URL。
