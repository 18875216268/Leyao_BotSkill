# 店铺流量（业务对象文档）

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 药师帮供应链平台 |
| 板块名称 | 店铺流量（业务对象文档） |
| 页面 URL | `https://scm.ysbang.cn/web-scm-admin/web/index.html#/statistic-analysis/store-traffic` |
| 账号权限 | 仅自营 |
| 登录鉴权 | `python auth/scm_0登录器.py --reuse`；执行器自动注入 `cms_token/provideridm` 与公共参数 `ex/version/ua/lastBuildTime/platform/token` |
| CLI 执行命令 | `python scripts/scm_d数据/scm_d2店铺流量执行器.py --list-actions`（查 action）<br>`python scripts/scm_d数据/scm_d2店铺流量执行器.py --action <name> --set k=v [--dry-run] [--out f]` |
| 说明 | 店铺流量（业务对象文档）（scm_d数据）；完整参数与限制见下文各章节 |

**补充**

> 药帮帮聚合文档：按「信息查询 / 业务操作 / 数据导出 / 字段对照」组织；原文内容完整保留，原标题降级为子标题。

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


### 店铺流量（API）

> 子板块：数据 → **店铺流量**（页面 `#/statistic-analysis/store-traffic`）。
> **账号归属**：仅自营
> 请求约定同 `scm_d2店铺流量.md §3`。**本子板块只有 2 个接口，且「下载数据」没有服务端接口**（前端本地生成 xlsx）。
> 参数与字段来自真实抓包 + 参考文档实测示例双核对。

#### 1. 总览

| 界面 | 后端 | 说明 |
|---|---|---|
| 统计方式：按天 / 按周 / 按月 | `getFlowInfo.granularity` = `1/2/3` | 同一接口切粒度 |
| 时间周期：近8天 / 近30天 / 近3个月 / 自定义 | `getFlowInfo.rangeFlag` = `1/2/3/4` | `4` 需另传 `startTime`/`endTime` |
| 查询结果三指标（趋势） | `getFlowInfo` 的三条列表 | 曝光/点击/访客 |
| 查询结果三指标（汇总卡 + 同比） | `topExposureStat` | 9 字段 |
| 下载数据（xlsx） | **无接口**，前端 SheetJS 生成 | 见 §3 |

> **两个接口分属两套前缀**：趋势在 `/scm-setting/flow/`，汇总卡在 `/scm-base/saleReport/`。都不在 `scm-goods` 下。

---


#### 2. 读取

##### 2.1 读取接口总表

| # | 接口 | 用途 | 业务参数 |
|---|---|---|---|
| R1 | `POST /scm-setting/flow/getFlowInfo` | 三指标趋势（按天/周/月） | `granularity`、`rangeFlag`（自定义加 `startTime`/`endTime`） |
| R2 | `POST /scm-base/saleReport/topExposureStat` | 三指标汇总卡 + 同比 | 无 |

> body 需带公共参数（`token`/`platform`/`version`/`ua`/`ex`/`lastBuildTime`），**`ex` = `StoreTraffic`**。

##### 2.2 三指标趋势 R1 `getFlowInfo`

```json
{ "granularity": 1, "rangeFlag": 2 }
```

| 界面项 | 参数 | 取值 |
|---|---|---|
| 统计方式 | `granularity` | `1` 按天 / `2` 按周 / `3` 按月 |
| 时间周期 | `rangeFlag` | `1` 近 8 天 / `2` 近 30 天 / `3` 近 3 个月 / `4` 自定义 |
| 自定义起止 | `startTime` / `endTime` | **仅 `rangeFlag=4` 时传**，纯日期 `"YYYY-MM-DD"`（**不带时分**） |

**响应** `data` 含三条趋势列表，每条为 `[{ key, num, numAvrg }]`：

| 字段 | 含义 | 对应 UI 指标 |
|---|---|---|
| `storeVisitList` | 店铺访客数趋势 | 店铺访客数 |
| `wsDetailVisitList` | 店铺详情点击数趋势 | 详情点击数 |
| `exposureList` | 活动曝光数趋势 | 活动曝光数 |

- `num`：当期数值
- `numAvrg`：对比基准值（图上灰线），非当期
- `key`：时间标签，**格式随粒度变化**：

| `granularity` | `key` 格式 | 实测样例 |
|---|---|---|
| `1` 按天 | **`YYYYMMDD`（8 位，无分隔）** | `"20261014"` |
| `2` 按周 | `YYYYWW`（年 + 周序号） | `"202642"` |
| `3` 按月 | `YYYYMM`（预期格式，**未实采**） | `"202611"`（参考文档示例） |

> ⚠️ 历史参考文档的按天示例曾写成 `"2026-11-06"`（带横线），**与实测不符**——实测返回 `"20261014"`。**以本文 `YYYYMMDD` 为准**（不要照抄带横线格式）。

**实测行数**：`rangeFlag=2`（近 30 天）+ `granularity=1` → 每条 **30 行**；`granularity=2` → 5 行（约 5 周）。

##### 2.3 三指标汇总卡 R2 `topExposureStat`

```json
{}   // 仅公共参数
```

| 字段 | 含义 |
|---|---|
| `exposureNum` | 活动曝光数（当期） |
| `exposureNumSame` | 对比期曝光数 |
| `exposureUpRatio` | 曝光变化率（`-0.07` = -7%） |
| `detailClickNum` | 详情点击数（当期） |
| `detailClickNumSame` | 对比期点击数 |
| `detailClickNumUpRatio` | 点击变化率（`14.24` = +1424%） |
| `visitNums` | 店铺访客数（当期） |
| `visitNumsSame` | 对比期访客数 |
| `visitNumsUpRatio` | 访客变化率（`0.33` = +33%） |

> `*Ratio` 是**小数比率**（`0.33` = 33%），不是百分数；展示时 ×100 加 `%`。
> 与 R1 的关系：R2 给**汇总 + 同比**（不吃粒度/时间参数，返回固定口径），R1 给**时间趋势**。要"完整视图"两个都要调。

---

## 3. 业务操作

本板块为纯查询板块，前端无业务操作（写）入口。

## 4. 数据导出

### 4.0 本板块导出的形态

> **无服务端导出接口**。
>
> 界面按钮文字是「**下载数据**」（不是「导出」），**由前端在浏览器本地生成文件**，
> 不发导出请求、不产生任务记录、CLI 无法调用。
>
> **替代**：需要数据时直接查列表接口分页取，或让用户在 UI 点「下载数据」。

#### 3. 导出（**无服务端接口**）

- 界面按钮文本是「**下载数据**」，不是「导出」。
- 点击后前端用**已加载的 `getFlowInfo` 数据**通过 SheetJS 等本地生成 xlsx（blob 下载，文件名「店铺流量.xlsx」），**不触发任何网络导出请求**。
- 因此：**不要去找 `exportXxx` 端点**（本子板块没有）。

**自动化落盘的正确做法**（三选一）：

1. 调 `getFlowInfo` 拿三列表 → 自行写 xlsx（推荐，与界面数据同源）；
2. 浏览器会话内调完再点「下载数据」，走前端 blob（需接管下载）；
3. 若只清"是否有服务端导出"，答案是**没有**。

```python
# 结构示例：三列表按 key 对齐后落盘
# rows[i] = {"时间": key, "店铺访客数": storeVisitList[i].num,
#            "详情点击数": wsDetailVisitList[i].num, "活动曝光数": exposureList[i].num}
```

---

### 导出任务（本板块不适用）

> **本板块导出是同步的**：调用后直接返回文件流（`summary` 含 `binary`），
> **不进「导出任务列表」，不产生 `recordId`，无需轮询，不受导出限流约束。**

## 5. 字段对照


#### 4. 枚举

| 项 | 取值 |
|---|---|
| `granularity` | `1` 按天 / `2` 按周 / `3` 按月 |
| `rangeFlag` | `1` 近 8 天 / `2` 近 30 天 / `3` 近 3 个月 / `4` 自定义 |
| 自定义时间 | `startTime`/`endTime` = `"YYYY-MM-DD"`（**纯日期，不带时分**） |
| `key` | 天 `YYYYMMDD` / 周 `YYYYWW` / 月 `YYYYMM` |
| `ex` | `StoreTraffic` |

---


#### 5. 已知坑与待确认

1. **两个接口两套前缀**：`/scm-setting/flow/getFlowInfo` 与 `/scm-base/saleReport/topExposureStat`——搜不到 `scm-goods` 版本。
2. **自定义时间必须是纯日期**：`startTime`/`endTime` 传 `"2026-11-06 00:00:00"`（带时分）→ `40002 店铺流量获取失败`；且必须配 `rangeFlag=4`。
3. **`key` 按天是 8 位无分隔**（`20261014`），不是 `2026-10-14`。
4. **`numAvrg` 是对比基准**，不是当期值；做求和/画柱状图时别把它算进去。
5. **`*Ratio` 是小数不是百分数**（`0.33` = 33%）。
6. **导出无接口**：不要找 `export*`；自动化请用 `getFlowInfo` 自行生成 xlsx。
7. **`topExposureStat` 不吃参数**：改统计方式/时间周期不会影响汇总卡（它返回固定口径的当期+对比），只有趋势会变。
8. **同前缀的 `topOnsaleStat`/`topOrderStat` 不属于本子板块**（分别对应在售/订单看板），已在 `modules/data/__init__.py` 登记但无参数文档；如需使用另行抓包。
9. **未实测组合**：本次只验证了 `rangeFlag=2` × `granularity=1/2`（30 天 / 5 周）。`rangeFlag=1/3`（近 8 天 / 近 3 月）与 `granularity=3`（按月）的**行数与 `key` 形态未实采**，首次调用先打印首行确认格式（按预期：8 天→8 行、3 月→约 90 行或 3 行，视粒度）。
10. **`key` 不支持直接当日期解析**：按天是 `YYYYMMDD`（无 `-`），按周是 `YYYYWW`（不是 ISO 周，需按"年 + 第几周"理解），跨年周需注意（如 `202652` 与 `202601` 的边界）。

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