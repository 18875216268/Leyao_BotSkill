# 商品销售趋势 API 契约（仅自营）

> 页面：PMS 商品基础信息弹窗「销售趋势」（销量趋势 / 销售额趋势双图）。
> 执行器：`scripts/pms_e商品管理/pms_e3商品销售趋势执行器.py`（一文档一执行器，ACTIONS 与本文端点守恒）。
> 模块标识 `module=variety_data`。账号值与 ID 均为占位，由登录态注入或用户指定，禁止硬编码。

---

## 1. 文档信息

| 项 | 值 |
|---|---|
| 系统 | PMS 药师帮统一商品采购平台 |
| 适用权限 | **仅自营账号可用（强权限边界）** |
| 板块 | 商品销售趋势（商品管理线） |
| API 主域名 | `https://pms.ysbang.cn`（执行器 `--base` 可覆盖） |
| 登录鉴权 | `python auth/pms_0登录器.py --reuse`；执行器自动注入 token/公共参数 |

**响应码**：`40001` 成功（`message=操作成功`）；`40003` 缺参数；`40004` 参数值非法。

---

## 2. 前置：drugId 换商品编码

趋势接口需 `drugId` 与 `drugCode` 同时存在。若只有 `drugId`，先调用：

`POST /api/drugs/getProvDrugCodesFromDrugId/v394`，form，参数 `{drugId, providerId}`，返回 `data.drugCodes[]`（该品种在本公司的一个或多个商品编码），取其一作为 `drugCode`。

- 仅传 `drugId` 而不传 `drugCode` 调趋势接口会报 `40003 缺少参数：商品Id或商品编码`。
- `providerId` 从当前登录凭证动态注入，禁止硬编码。
- 若用户给的是商品名称/批准文号/编码而非 drugId，先用同目录 `pms_e1商品基础信息.md` 主查询反查 drugId——本册不重复定义反查端点。

---

## 3. 趋势接口

`POST /api/Statistics/getVarietySaleStatistics/v393`，JSON body，参数：

| 参数 | 说明 |
|---|---|
| `drugId` | 药师帮ID |
| `drugCode` | 商品编码（见 §2 前置）|
| `providerId` | 当前公司，动态注入 |
| `group` | 统计方式：1=天 / 2=周 / 3=月 |
| `startTime`/`endTime` | `<yyyyMMdd>` |

默认区间近 7 天（相对当天动态计算，禁止写死日期）；切换天/周/月只改 `group`。响应 `data.{chart[], hasGroupPriv}`：
- `chart[]:{xKey, amount, money, amountG, moneyG}`——日期 / 销量 / 销售额 / 集团对比销量 / 集团对比销售额。
- `hasGroupPriv` 是账号的集团数据权限位。

---

## 4. 边界与易错

- `drugCode` 必填，仅 `drugId` 报 40003；先走 §2 换编码。
- 默认近 7 天，`startTime`/`endTime` 相对当天计算，禁止硬编码日期。
- 与「近28天销售/市占」口径不同：后者走 `pms_e1` 主查询字段，本册是近7天趋势，勿混用。
- 商品基础字段（批准文号/商品名/厂家/规格）由 `pms_e1商品基础信息.md` 提供，本册不重复定义。
- 成功码是 `40001` + `message=操作成功`，勿按 0 判断。
