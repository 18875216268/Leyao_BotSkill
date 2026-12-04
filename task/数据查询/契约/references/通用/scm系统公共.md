# SCM 系统公共约定

> **适用范围**：**仅 SCM 商家后台**（`https://scm.ysbang.cn`）。
>
> ⚠️ **不跨系统**：PMS / BI / ly 的认证方式、分页参数、导出任务接口**完全不同**，禁止套用本文。
> （`pms_d3` 已明确禁止套用 SCM 的三段式轮询口径）
>
> **各板块文档只需 3~5 行摘要 + 指向本文**，不再复制整章。

## 1. 认证与公共参数

### 1.1 基础信息

| 项 | 值 |
|---|---|
| 协议 | HTTPS |
| 基础地址 | `https://scm.ysbang.cn` |
| 请求格式 | `POST` + `Content-Type: application/json;charset=UTF-8` |
| 响应 | 恒为 HTTP 200，业务状态看 `code` |
| 成功码 | `code == "40001"` |

### 1.2 认证三要素

| 要素 | 来源 | 用法 |
|---|---|---|
| `token` | 登录成功后取得（32 位） | 放在**请求体**的公共参数里 |
| Cookie（含 `cmsToken`） | 登录 Cookie + `GET /provider.php/Admin/Index/indexJava` 响应 `data.cmsToken` | 随请求发送；**缺 `cmsToken` 调 Java 服务会 `40020`** |
| `provideridm` | `md5(providerId)` | 放在**请求头**，部分接口必需 |

> `providerId` 取自 `POST /scm-goods/wholesaleDrug/getProviderInfo4List2` 的 `data.providerId`。

### 1.3 ⚠️ `token` 与 `cms_token` 的取舍（实测）

凭证里含多个 32 位 token 字段：

| 字段 | 实测结果 | 说明 |
|---|---|---|
| `token` | `40020 该操作需要登录` | 会先失效（网页端重登会挤掉会话） |
| `token_sy` / `token_hp` | `40020` | 同样失效 |
| **`cms_token`** | **`40001 success`** ✅ | 与 `indexJava` 返回的 `data.cmsToken` 相同 |

**正确取值**：

```python
tok = str(cred.get("cms_token") or cred.get("token"))
```

- 收到 `40020` → **优先换 `cms_token` 重试**，不要立刻重新登录
- 严禁脚本内调登录器（弹 GUI，需人工验证码/企微扫码）

### 1.4 公共参数（请求体，几乎所有接口必带）

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `token` | string | 是 | 登录业务 token |
| `platform` | string | 是 | 固定 `scm-admin` |
| `version` | string | 是 | 固定 `1.0.3` |
| `ua` | string | 是 | 浏览器 UA |
| `ex` | string | 是 | **页面来源标识，各板块不同**（商品列表 `goodsOnShelves`），见板块文档 |
| `lastBuildTime` | string | 是 | `YYYY-MM-DD HH:MM` |

### 1.5 请求头

| 头 | 值 |
|---|---|
| `Content-Type` | `application/json;charset=UTF-8` |
| `Referer` | `https://scm.ysbang.cn/web-scm-admin/web/index.html` |
| `Origin` | `https://scm.ysbang.cn` |
| `provideridm` | `md5(providerId)` |

### 1.6 ⭐ 核心已封装 —— Agent 不用管

**以上全部由 `task/数据查询/查询引擎/执行器核心.py` 的 `send()` 自动注入**：

```python
headers = dict(cred.get("headers") or {})        # Cookie 已含 cmsToken
body_common.setdefault("token", token)           # 自动取 cms_token or token
body_common.setdefault("platform", "scm-admin")
body_common.setdefault("version", "1.0.3")
body_common.setdefault("ua", ...)
body_common.setdefault("lastBuildTime", ...)
headers.setdefault("Referer", ...)
```

**所以 Agent 只需 `--action <name>`，不需要手工拼任何公共参数。**

### 1.7 登录流程（简述，仅排障用）

```text
GET  /provider.php/admin/public/login          建立会话（PHPSESSID）
GET  /provider.php/Admin/Public/captcha?{ts}   图形验证码（人工识别）
POST /provider.php/Admin/Public/postLogin      account + md5(password) + captcha
     ├─ info="登录成功"   → Cookie 含 ysbang_adminToken
     └─ info="请扫码登录" → 企微扫码：loginWx → 轮询 → postLoginWx
GET  /provider.php/Admin/Index/indexJava       取 cmsToken（并入 Cookie）
POST /scm-base/provider/getProviderLoginInfo   取 providerId
```

### 1.8 快速自检

```text
① POST /scm-goods/wholesaleDrug/getProviderInfo4List2  → 40001 即鉴权正常
② 返回 40020 → 检查 Cookie 是否含 cmsToken
③ 返回 40000 → token 已失效，需重新登录
```

## 2. 分页约定（五套，勿混用）

| 体系 | 分页参数 | 适用接口 |
|---|---|---|
| **新版 CRM** | `page` + `pageSize` | `crm/list`、`crm/getProStoreGroupList` |
| **控销 / 黑名单 / 导出任务** | `pageNo` + `pageSize` | `saleControl/*`、`getExportTaskRecord` |
| **订单列表** | `page` + `pagesize`（**全小写 s**） | `scm-order/wholesaleOrder/*`（响应外壳仍叫 `pageNo/pageSize`） |
| **老版 PHP 弹窗** | `page` + `pagesize`（**全小写 s**） | `provider.php/Admin/*` |
| **PMS 域** | `page` + `pageSize` | `pms-main/*`（见 `pms_d3§2.3`） |

**规则**：

- 页码从 **1** 开始
- 接口默认 `pagesize=10`（订单/老版 PHP 全小写 s）；CLI `--limit` 默认 20 —— **两者不同，勿混**
- **响应分页外壳统一**：`data.{pageNo, pageSize, totalRecord, totalPage, results[]}`
  （`crm/*` 请求用 `page`，但响应里叫 `pageNo`）
- **写错参数名会被静默忽略，返回第 1 页**（不报错！）
- `crm/list` 实测 `pageSize=10000` 可一次取 10000 条（ES 上限）

## 3. 异步导出（统一进「导出任务列表」）

> **适用范围**：所有走 `/export-file/file/` 的接口。
> **同步导出**（直接返回文件流，`summary` 含 `binary`）**不产生任务记录**，见各板块文档。

### 3.1 三个接口

| # | 功能 | 方法 | 路径 | 参数 |
|---|---|---|---|---|
| 1 | 提交导出 | POST | 各板块自有（如 `exportWholesaleDrug/v100`） | 板块参数 + `templateType` |
| 2 | **任务列表/轮询** | POST | `/export-file/file/getExportTaskRecord/v100` | **`pageNo` + `pageSize`** |
| 3 | 中断任务（写，需授权） | POST | `/export-file/file/interruptTask/v100` | `id`（= recordId） |

**执行器**：`--action export_task_list` / `--action cancel_export_task`

**返回路径**：`data.exportTaskRecordPageResult.results[]`

> ⚠️ **任务列表是店铺级共享的**（`scm_a1`/`scm_a2`/`scm_b1` 看到同一批任务），
> **必须按 `recordId` 精确匹配**，不能取第一条。

### 3.2 任务状态值（6 个）

| `status` | 含义 | 处置 |
|---:|---|---|
| `0` | 进行中 | 等 |
| `1` | 进行中 | 等 |
| `2` | 已过期 | 重新提交 |
| `3` | **已完成** | 取 `qiniuUrl` 下载 |
| `4` | **中间态（不是失败）** | **等，勿重提** |
| `5` | 已过期（终态） | 重新提交 |

### 3.3 ⏱ `status=4` 的真实等待时长（实测）

| 导出范围 | 数据量 | 转 `3` 耗时 |
|---|---:|---|
| 单状态（如「进行中」） | 2.7 万行 | **~2.5 分钟** |
| 全部状态 | 7.3 万行 | **15~30 分钟** |
| 全部状态 + 类型筛选 | 2 万行 | **15~30 分钟** |

**轮询间隔 10~15 秒，宽限 900 秒；只有 `status=5` 才是失败终态。**

### 3.4 下载

```python
urllib.request.Request(url, headers={
    "Referer": "https://scm.ysbang.cn/",     # 七牛防盗链，缺失会 403
    "User-Agent": "Mozilla/5.0"})
```

- 格式：**CSV，GBK**；交付前转 `utf-8-sig`（Excel 打开不乱码）
- 超时设 **180 秒**（全量约 40 MB）

### 3.5 限流

**同一分钟内，同类型导出最多提交 2 次**（实测：第 1、2 次成功，第 3 次起报 `40003`）。

| 现象 | 处置 |
|---|---|
| `40003 导出数据失败,您在一分钟内提交多次请求,请待会再试` | 等 **≥75 秒**再提交（实测：1 分钟内 2 次成功，第 3 次被拒） |

**不同菜单项/不同模板可并行**，同一模板严禁连发。

## 4. 动态字典接口（13 个）

> **适用**：所有「选项由账号配置决定」的参数。**值随账号变化，必须运行时取，禁止硬编码。**

### 4.1 两类参数

| 类型 | 特征 | 归属 |
|---|---|---|
| **固定枚举** | 全账号一致，值域写死在代码里 | 写在**所属板块文档**（如 `status`、`wholesaleType`） |
| **动态字典** | 随账号配置变化 | 本文 |

### 4.2 能力开关 `getProviderInfo4List2`

`POST /scm-goods/wholesaleDrug/getProviderInfo4List2`

返回账号能力，决定**显示哪些筛选字段、哪些导出入口、哪些导出列**。

| 字段 | 影响 |
|---|---|
| `providerId` | 供应商 ID（`provideridm` 来源） |
| `cashcow` | `true` 显示「关联自动上架拼团」；`false` 显示「虚拟供应商」 |
| `isGroupCenterOrder` | `1` 才显示「导出组单中心活动」入口 |
| `beVideo` | 「是否有视频」筛选项 |
| `canHostedDrug` | 「是否托管」筛选项 |
| `hasGoods` | 是否开通商品模块 |
| `useTimeLimit` | 是否支持限时特价 |
| `canOpenSpecialTicket` | 「可开专票」筛选项 |
| `canAddRebateCommission` | 「是否返佣返利」 |
| `partnerType` / `storeOperType` | 账号类型，影响可见字段组合 |

> **进入页面先调本接口**，按返回决定 UI 与导出列，不要假设字段一定存在。

### 4.3 字典接口总表

| # | 接口（前缀 `/scm-goods/`） | 驱动参数 | 返回结构 | 实测条数 | 执行器有 action？ |
|---|---|---|---|---|---|
| 1 | `wholesaleDrug/getPriceTypes` | 价格档位列 `unitPriceN` | `[{priceType, priceTypeName}]` | 按账号 | ✅ **13 个板块都有** |
| 2 | `wholesaleDrug/getStoreTypeGroup` | `storeType`（供货对象） | `[{id, groupName, storeSubtypes}]` | 15 | ❌ 用 `--path` |
| 3 | `wholesaleDrug/getDeliverAlones` | `deliverAlone`（开单组合） | `[{deliverAlone, desc}]` | 20 | ❌ 用 `--path` |
| 4 | `wholesaleDrug/getDiscountType` | `disType`（阶梯价/赠品） | `[{disType, desc}]` | 6 | ❌ 用 `--path` |
| 5 | `wholesaleDrug/getBusiScopeForProvider` | `busiScope`（经营范围） | `[{id, busiScope, isAccessible}]` | 21 | ❌ 用 `--path` |
| 6 | `wholesaleDrug/getBusiScopeList` | `busiScope`（分页版） | `{results:[{id,busiScope}]}` | 20/页 | ❌ 用 `--path` |
| 7 | `wholesaleDrug/getDeliveryProviders` | `deliveryProviderId`（配送商） | `[{deliveryProviderId, name}]` | 22 | ❌ 用 `--path` |
| 8 | `wholesaleDrug/getAllGroupTheme` | `promotionTypeId`（端口主题） | `[{id, title, describe}]` | 18 | ❌ 用 `--path` |
| 9 | `wholesaleDrug/getAreaGroupDropList` | `areaGroupId`（商圈） | `[{id, groupName, nationwide}]` | 172 | ❌ 用 `--path` |
| 10 | `wholesaleDrug/wsListRankFilterOptions` | 排名区间 | `{near7dStoreDrugRankRangeList...}` | 按账号 | ❌ 用 `--path` |
| 11 | `provider/getWarehouseListByProviderId` | `warehouseCode`（发货仓） | 仓库列表 | 按账号 | ✅ **13 个板块都有** |
| 12 | `wholesaleDrug/getStoreTypeGroupForClinic` | `storeType`（诊所） | 同 `getStoreTypeGroup` | 按账号 | ❌ 用 `--path` |
| 13 | `wholesaleDrug/getStoreGroupList` | 未采集 | 未知 | — | ✅ 多数板块有 |

> 全部为 `POST` + 公共参数。
> **执行器没实现的用 `--path /scm-goods/xxx --set ...` 直调**。

### 4.4 关键字典的返回示例与规则

**① `getPriceTypes`（价格档位）**

```text
POST /scm-goods/wholesaleDrug/getPriceTypes
→ [{"priceType": 1, "priceTypeName": "单体周边价"}, ...]
```

- `priceType` = 导出列 `unitPriceN` 的下标 N
- `priceTypeName` = 该列在导出 CSV 中的**列名**
- **导出列动态生成**：基础列 + 每个档位一列（总列数随账号与筛选项变化，**按表头解析**）
- ⚠️ **档位随账号动态**：档数与代号由平台端配置 → **禁止硬编码，必须运行时取**

**② `getStoreTypeGroup`（供货对象）**

```text
→ [{"id": 122690, "groupName": "零售单体", "storeSubtypes": "0"}, ...]
```

- `storeType` 传 **id（整数）**；传数组报 `40004`
- `storeSubtypes` 为可用子类型编码串（如 `012345`）

**③ `getDeliverAlones`（开单组合）**

```text
→ [{"deliverAlone": 0, "desc": "正常开单"},
   {"deliverAlone": 1, "desc": "单品独立开单"},
   {"deliverAlone": 2, "desc": "中药"}, ...]
```

**④ `getDiscountType`（阶梯价/赠品）**

```text
→ [{"disType": 1, "desc": "单品阶梯价"}, {"disType": 3, "desc": "送赠品"},
   {"disType": 4, "desc": "新赠品_阶梯满赠"}, {"disType": 5, "desc": "新赠品_每满赠"}, ...]
```

**⑤ `getBusiScopeForProvider` / `getBusiScopeList`（经营范围）**

```text
→ [{"id": 1, "busiScope": "中成药（除冷藏）", "isAccessible": 1},
   {"id": 2, "busiScope": "化学药(除冷藏)"}, ...]
```

- `busiScope` 传 **id**，支持多选（数组）

**⑥ `getDeliveryProviders`（配送商）**

```text
→ [{"deliveryProviderId": 23919, "name": "小药桂"}, ...]
```

**⑦ `getAllGroupTheme`（端口主题）**

```text
→ [{"id": 22811, "title": "连锁优选专区链接提报"}, ...]
```

- `promotionTypeId` 支持多选（数组）

## 5. 状态码与错误

| `code` | 含义 | 处理 |
|---|---|---|
| `40001` | 成功 | — |
| `40000` | 登录失效 / 会话过期 | 重新登录 |
| `40020` | token 无效或 Cookie 缺 `cmsToken` | **优先换 `cms_token` 重试** |
| `40003` | 提交过于频繁（1 分钟 / 10 分钟窗口） | 退避后重试（导出提交尤其常见） |
| `40004` | 参数异常 | 检查参数名与类型（如 `storeType` 传数组） |

## 6. 编码与数据格式

| 项 | 说明 |
|---|---|
| 请求体 | UTF-8 JSON |
| 导出文件 | CSV，**GBK** 编码 |
| 时间格式 | 一般 `YYYY-MM-DD HH:mm:ss`；日期筛选**必须成对**且带时分秒 |
| 数组参数 | 部分接口要数组（如 `wholesaleType`），部分要 JSON 字符串（如导出提交），逐接口注明 |
| CLI 传数组 | 必须加 `json:` 前缀：`--set 'wholesaleType=json:[1,4]'` |
