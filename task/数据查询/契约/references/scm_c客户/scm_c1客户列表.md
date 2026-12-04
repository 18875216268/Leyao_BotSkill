# 客户列表（业务对象文档）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 药师帮供应链平台 |
| 板块名称 | 客户列表（业务对象文档） |
| 页面 URL | `https://scm.ysbang.cn/web-scm-admin/web/index.html#/customer-management` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/scm_0登录器.py --reuse`；执行器自动注入 `cms_token/provideridm` 与公共参数 `ex/version/ua/lastBuildTime/platform/token` |
| CLI 执行命令 | `python scripts/scm_c客户/scm_c1客户列表执行器.py --list-actions`（查 action）<br>`python scripts/scm_c客户/scm_c1客户列表执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 客户列表（业务对象文档）（scm_c客户）；完整参数与限制见下文各章节 |

**补充**

> 药帮帮聚合文档：按实际存在的「信息查询 / 业务操作 / 数据导出 / 字段对照」组织；原文内容完整保留，原标题降级为子标题。

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 信息查询 |
| 一级 | §3 | 业务操作 |
| 一级 | §4 | 数据导出 |
| 一级 | §5 | 字段对照 |
| 一级 | §6 | 问题处理 |
| 二级 | §6.1 | 基本说明 |
| 二级 | §6.2 | 核心原则 |

## 2. 信息查询


### 客户列表（API）

> 查询药店（客户）、客群统计、客户分组。**本板块无导出**（需要名单用 `--action list` 分页并发取）。控销组见 `references/scm_c客户/scm_c2控销药店组.md`，黑名单见 `references/scm_c客户/scm_c3黑名单.md`。
> 请求：`POST /scm-order/crm/*`，`application/json`。公共参数 `ex=OldCustomerManagement`、`version=1.0.0`、**不带 `lastBuildTime`**；鉴权见 `SKILL.md §5` 与本文 §公共参数。
> 接口清单见 `scm_c1客户列表.md §3.1`；字段/值域见 `scm_c1客户列表.md §1`。
本子板块为自营账号体系专属，摇钱树账号不调用）


#### 1. 筛选项

主查询 `crm/list` 的请求体：

```json
{
  "area": [], "deliverType": "", "drugstoreBranchId": "",
  "page": 1, "pageSize": 10, "providerCode": "",
  "storePchFlag": "", "storeTagId": "", "storeTitle": "", "subType": "",
  "timeRange": [],  // 采购时间筛选；不按采购时间筛时留空数组（抓包示例曾带具体历史日期）
  "token": "<token>", "platform": "scm-admin", "version": "1.0.0",
  "ua": "<UA>", "ex": "OldCustomerManagement"
}
```

| 筛选项 | 参数 | 类型 | 取值 | 来源 / 用法 |
|---|---|---|---|---|
| 所在分组 | `storeTagId` | string | `""`=全部；分组 ID | **动态**：`crm/getStoreTagList` 返回 `{"0":"待分组","2198":"老客户组",…}`，取 key 作值 |
| 地区 | `area` | array | `[[省,市,区]]` | **动态**：`/scm-goods/areaGroup/getAreaCode`（见 1.2） |
| 药店 ID | `drugstoreBranchId` | string | 精确 ID | 直接输入 |
| 药店编码 | `providerCode` | string | 编码 | 直接输入 |
| 药店名称 | `storeTitle` | string | 名称（支持模糊） | 直接输入 |
| 客户标签 | `storePchFlag` | string | 3 位码，见 1.4 | **静态枚举** |
| 采购时间 | `timeRange` | array | `["YYYY-MM-DD","YYYY-MM-DD"]` | 见 1.5 |
| 订单活动类型 | `deliverType` | string | `""` / `"7"` | **静态**：`7`=拼团订单 |
| 药店类型 | `subType` | string | `0`–`6`、`8` | 见 1.7 |

##### 1.1 所在分组

- 选项来源：`POST /scm-order/crm/getStoreTagList` → `data={"0":"待分组","2198":"老客户组","7079":"测试分组"}`（随账号配置变化，**必须运行时获取**）。
- `""`=全部；传分组 ID（如 `2198`）。
- ⚠️ 实测传 `"0"`（待分组）不生效（返回全量），按实际分组 ID 过滤。

##### 1.2 地区（级联动态）

- 字典接口：`POST /scm-goods/areaGroup/getAreaCode`，body `{level, maxLevel, parentCode}`（+ 公共参数）。
  - 省：`{level:0, maxLevel:0, parentCode:0}` → `[{areaCode:11, areaName:"北京市", leaf:false}, …]`
  - 市：`{level:1, parentCode:<省 areaCode>}` → `[{areaCode:1101, areaName:"北京市"}]`
  - 区：`{level:2, parentCode:<市 areaCode>}` → `[{areaCode:110101, areaName:"东城区", leaf:true}, …]`
- 提交 `crm/list`：**`area: [[省 areaCode, 市 areaCode, 区 areaCode]]`**（可只到省/市）。
- 实测（11-10 与 11-12 两次一致）：`[[11]]`→4095、`[[11,1101]]`→4095、`[[11,1101,110101]]`→43；扁平 `[11]`→`40004`、字符串 `"11"`→`40004`。
- ⚠️ 不要用老版 `getCity`/`getNextArea` 的区域 ID（如 `36443`），那是另一套编码，传进 `area` 会返回 0 条。
- ⚠️ 归档《客户列表》曾记「`area` 四种形态全部失败」——**该结论已被两次复测推翻**，正确形态是上表的二维数组。

##### 1.3 药店 ID / 编码 / 名称

`drugstoreBranchId`（精确）、`providerCode`（精确）、`storeTitle`（支持模糊子串）。三者任一可反查该药店全部字段。

##### 1.4 客户标签（静态 8 码）

| 显示 | 传值 |
|---|---|
| 全部 | `""` |
| 111客户 / 110客户 / 101客户 / 100客户 | `111` / `110` / `101` / `100` |
| 011客户 / 010客户 / 001客户 / 000客户 | `011` / `010` / `001` / `000` |

- 必须传**纯 3 位数字**；传 `"000客户"` 返回 0 条。
- 实测部分码可收窄（`011`→8408、`101`→7930、`110`→8892）；`000/001/010/100/111` 返回全量。

##### 1.5 采购时间（2026-11-12 复测修正）

- 参数 `timeRange`，格式 **`["YYYY-MM-DD","YYYY-MM-DD"]`**（数组、纯日期字符串）。
- 带时分秒（`"2026-11-01 00:00:00"`）或传字符串 → `40004 参数验证异常`。
- **不是结果集过滤器**：实测合法区间/极窄 1 天/跨度 4 个月，`totalRecord` 均仍为 `10000`；但**首行药店 ID 会变**（无时间 3580863 → 近 10 天 3231188 → 极窄 2328901），说明它影响**成交数据口径与排序**，不是筛选行数。
- `totalRecord` 有 **10000 硬上限**，所以不能用"total 是否变"判断 `timeRange` 生效；跨度 >3 月后端不报错（是否限 3 月疑为**前端校验**，API 未证实）。
- 顶部统计 `getFansNum` / `getVisitTimes` / `getOrderUserNum` **不吃 `timeRange` 也不吃 `area`**（带与不带返回同一数字），是全站统计值。

##### 1.6 订单活动类型（2026-11-12 复测修正）

- 前台选项：`""`（全部）、`"7"`（拼团订单）。传 `deliverType: "7"`（字符串或数字 `7` 均可）。
- ⚠️ **`deliverType=7` 单独传不收窄**（`totalRecord` 仍 10000，因命中上限）；必须与**地区 `area` 组合**才体现过滤：
  - 北京 `[[11]]`：4095 → **36**；东城区 `[[11,1101,110101]]`：43 → **0**；广东 `[[44]]`：10000 → **293**；辽宁 `[[21]]`：10000 → **238**。
  - 组合 `storePchFlag=011 + deliverType=7` → **1185**（亦可收窄）。
- 后端另接受 `0`（不收窄）、`8`（实测 9141，收窄）；其余值（如 `99`）不生效。以上值除 `7` 外前台未暴露。

##### 1.7 药店类型

| 值 | 类型 | 值 | 类型 |
|---|---|---|---|
| `0` | 零售单体 | `4` | 连锁总部（纯连锁） |
| `1` | 第三终端 | `5` | 商业公司 |
| `2` | 连锁总部（批零一体） | `6` | 民营医院 |
| `3` | 连锁加盟 | `8` | 医疗器械经营店 |

- 码值映射来自 `POST /scm-goods/areaGroup/getAvailableStoretype`。
- 实测（2026-11-12 复测）：`2`→1355、`4`→5472、`8`→78；`0` 返回全量 10000；`7` 未使用（0 条）。另有 `5`→3969、`6`→5406（11-10 实测，随数据微浮动）。
- 组合验证：`area三级 + subType=2` → **1**（证明筛选真实生效，非 10000 上限误判）。

> **复测证据**：脚本 `过程区/账号权限实测/crm_verify.py`、`crm_verify2.py`，结果 `crm_verify_result.json`。所有请求均为**只读查询**。归档《客户列表》记「`area` 四种形态全部失败 / 不支持日期参数」是采集期旧结论，**已被本复测推翻，以本文为准**。


#### 2. 查询到的信息

##### 2.1 主查询 `crm/list`

分页用 **`page` + `pageSize`**（不是 `pageNo`）。

```json
POST /scm-order/crm/list
{ "page": 1, "pageSize": 10, "area": [], "deliverType": "", "drugstoreBranchId": "",
  "providerCode": "", "storePchFlag": "", "storeTagId": "", "storeTitle": "", "subType": "",
  "token": "<token>", "platform": "scm-admin", "version": "1.0.0", "ua": "<UA>", "ex": "OldCustomerManagement" }
```

响应：`data.{pageNo,pageSize,totalRecord,totalPage,results[]}`。

##### 2.2 返回字段（`data.results[]`）

| 字段 | 含义 |
|---|---|
| `drugstoreBranchId` | 药店 ID |
| `providerCode` | 药店编码 |
| `storeTitle` / `fullName` | 药店简称 / 全称 |
| `address` | 药店地址 |
| `province` / `city` | 省 / 市（城市列） |
| `areaId` | 区域 ID |
| `subType` | 药店类型码（见 1.7） |
| `storePchFlag` | 客户标签（如 `000客户`） |
| `storeTags` | 所在分组名 |
| `visitTimes` | 浏览次数（近 7 天） |
| `orderNum` | 采购订单数 |

分页外壳 `totalRecord/totalPage`。`totalRecord` 实测有 **10000 上限**（全量与多条件均返回 10000）。

##### 2.3 客群统计（页面顶部 3 个数字）

| 指标 | 接口 | 返回 |
|---|---|---|
| 药房粉丝 | `POST /scm-order/crm/getFansNum` | `data`=数字 |
| 浏览 | `POST /scm-order/crm/getVisitTimes` | `data`=数字 |
| 下单客户数 | `POST /scm-order/crm/getOrderUserNum` | `data`=数字 |

##### 2.4 分组列表

`POST /scm-order/crm/getProStoreGroupList`，body `page`/`pageSize` → `data.results[]{storeTagId,tagName,providerId,ctime,ctimeStr,storeNum}`。分组字典用 `crm/getStoreTagList`。


#### 4. 分页控制

- 本板块（`crm/*`，含组列表 `getProStoreGroupList`）统一用 **`page` + `pageSize`**（不是 `pageNo`）；三套分页体系见 本文 §分页。

| 控制项 | 参数 | 取值 |
|---|---|---|
| 每页条数 | `pageSize` | 10 / 50 / 100 / 200 |
| 页码 | `page` | 从 1 开始 |

## 3. 业务操作

本板块为纯查询板块，前端无业务操作（写）入口。

## 4. 数据导出

> **本板块无服务端导出接口。**
>
> 老版接口 `GET /provider.php/Admin/ExcelExport/exportProStore` 已移除，原因（实测）：
> - `provider.php` 是独立的 PHP 应用，与 Java 系统（`scm.ysbang.cn/scm-*`）**session 不通用** ——
>   带完整 Cookie（含 `PHPSESSID`）访问 `provider.php/Admin/Index/index` 等三个路径，**全部返回 12,683 字节登录页**
> - **实测导出数据也不全**，不适合作为取数途径
>
> **需要客户名单时的正确做法**：用 `--action list`（`/scm-order/crm/list`）**分页并发取数**，本地生成 CSV/Excel。
>
> | 项 | 说明 |
> |---|---|
> | 分页参数 | **`page` + `pageSize`**（注意：不是 `pageNo`；用 `pageNo` 会返回 0 行） |
> | 单页上限 | **`pageSize=10000` 可一次取 10000 条**（实测）；总数超 1 万需并发分页 |
> | 返回字段 | **17 个**（4 个账号字段 + **13 个业务字段**） |
> | 排序 | 无显式排序参数，按接口默认 |
>
> **13 个业务字段**：
> `drugstoreBranchId`（药店ID）/ `providerCode`（药店编码）/ `storeTitle`（药店名称）/
> `fullName`（全称）/ `subType`（药店类型）/ `address`（地址）/ `storePchFlag`（客户标签）/
> `province`（省）/ `city`（市）/ `visitTimes`（拜访次数）/ `orderNum`（订单数）/
> `storeTags`（客户分组）/ `areaId`（区域ID）
>
> **分页并发示例**：
> ```text
> ① --action list --set page=1 --set pageSize=10000   → 拿 totalRecord
> ② 若 totalRecord > 10000，按 10000/页 并发取 page=1,2,…
> ③ 合并 results[] → 本地写 CSV（utf-8-sig）
> ```


## 5. 字段对照


### 动态字典与枚举（摘要）

> **值随账号配置变化，必须运行时取，禁止硬编码**（各字典的 path / 返回结构 / 参数规则见
> `references/通用/scm系统公共.md §4`；执行器未实现的用 `--path /scm-goods/xxx` 直调）。

**本板块执行器已封装 2 个**：

```text
--action getPriceTypes                  → [{priceType, priceTypeName}]  价格档位
--action getWarehouseListByProviderId   → 发货仓列表
```

**其余 11 个字典**（均在 `/scm-goods/wholesaleDrug/` 下）：
`getStoreTypeGroup`（供货对象）· `getDeliverAlones`（开单组合）· `getDiscountType`（阶梯价/赠品）·
`getBusiScopeForProvider` / `getBusiScopeList`（经营范围）· `getDeliveryProviders`（配送商）·
`getAllGroupTheme`（端口主题）· `getAreaGroupDropList`（商圈）· `wsListRankFilterOptions`（排名区间）·
`getStoreTypeGroupForClinic`（诊所供货对象）· `getStoreGroupList`（分组）

**关键规则**：

- **价格档位**：`priceType` = 导出列 `unitPriceN` 的下标 N；`priceTypeName` = 该列的 CSV 列名。
  **导出列 = 基础列（64）+ 每档一列，动态生成，禁止写死列名。**
- **档位随账号动态**：档数与代号由平台端配置，**必须运行时调 `getPriceTypes`**，禁止写死。
- **能力开关**：进入页面先调 `--action getProviderInfo4List2`，按返回决定显示哪些筛选字段/导出入口/导出列
  （字段含义见公共文档 §4.2）。

### 认证与公共参数（摘要）

> **全部由执行器核心自动注入**：`token`（取 `cms_token or token`）、`platform=scm-admin`、
> `version=1.0.3`、`ua`、`lastBuildTime`、`Referer`、`provideridm`。
> **Agent 只需 `--action <name>`，不用手工拼任何公共参数。**
>
> - **分页**：五套约定见公共文档 §2 —— `page`+`pageSize` / `pageNo`+`pageSize` /
>   `page`+`pagesize`（全小写）/ `current`+`size`。**写错参数名会被静默忽略，返回第 1 页**。
> - **状态码**：`40001` 成功 / `40000` 登录失效 / `40020` token 无效或缺 `cmsToken` / `40003` 提交过频 / `40004` 参数异常
> - **编码**：请求 UTF-8 JSON；导出 CSV 为 **GBK**
>
> **完整约定**（认证三要素 / `token` vs `cms_token` 取舍 / 请求头 / 登录流程 / 快速自检 / 分页五套归属）
> 见 `references/通用/scm系统公共.md` §1、§2、§5、§6

## 6. 问题处理


### 6.1 基本说明

若遇多轮思考且询问用户依旧无法解决的问题，则使用 GitHub 上的 **Scrapling** 项目对**目标站点**进行逆向分析：优先下载其源码，梳理其依赖以及被依赖的全景链路；然后从其前端开始拆解，逐步延伸到后端服务器、数据库等，梳理整个网页默认加载的、以及需要进一步跳转才能加载的静态与动态文本，和所有交互控件（查询按钮、分类按钮、导出按钮等各类功能按钮）对应的接口及其参数与限制。

同时建立本次用户、Agent 的会话记录文档：一边记录关键点，一边设计分析计划，一边自我审查；然后按分析计划进行分析，并规划、编写 API 文档；进一步设计测试，测试所编写 API 文档的接口与参数是否完整（按「站点信息、信息查询、业务操作、数据导出、字段对照、问题处理」六段核对），并按「用户易读、Agent 易用、链路优异」进行多维度评分与完善，最后交付用户。

### 6.2 核心原则

1. **鼓励多思考，不轻易放弃**：缺什么补什么，包括环境依赖、辅助工具等，都可自行规划。
2. **优先下载源码分析**：特别注意需要二次、三次等多次跳转才能获取的内容。
3. **源码无法分析时直接调起浏览器做 UI 实测**：不要遗漏任何界面及其子界面（二级、三级等）与多次跳转界面的功能。
4. **不重复分析，避免全量分析**：按需精准分析——仅在证实某部分不完善或确有问题时，才针对该部分取证。
5. **需要登录时告知用户**：不擅自绕过鉴权或伪造凭证。
6. **用户有单独要求时，按用户要求处理**。
7. **第一性原理**：具备针对性，有轻重、有计划执行，多维测试、严格校验。
8. **直到有 100% 把握**：保证 100% 接口及参数清晰、完善，再交付。