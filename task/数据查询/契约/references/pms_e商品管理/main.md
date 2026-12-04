# pms_e商品管理 · PMS 商品主数据（自营）

## 1. 基本信息

| 项 | 内容 |
|---|---|
| **适用权限** | PMS 自营账号，凭证 `auth/pms_0登录器.py` 注入 |
| **板块结构** | 1 份契约 `pms_e1商品基础信息.md`，商品主数据全链路（档案/筛选/销量统计/比价/字段模板）|
| **执行器结构** | `scripts/pms_e商品管理/pms_e1商品基础信息执行器.py`，实测 **33 个 action**（主查询 query、count、detail、销量统计、比价、字段模板等）|
| **数据规模** | 商品总量约 8.6 万（实测 count=86706，动态值勿写死）；query 返回 202 字段 |

## 2. 什么情况下使用

| 信号 | 典型问法 | 用哪个 action |
|---|---|---|
| 商品列表/关键词/SPU 查 | "查商品/按SPU找/商品详情" | `query` / `count` / `detail` |
| 缺货/效期/无动销筛选 | "找无动销商品/近效期商品/库存天数" | `query` + §2.2 筛选项 |
| 品种销量统计/趋势 | "某品种销量/趋势/市场整体" | `getVarietySaleStatistics` / `getLineChartDataByDrugId` / `getMarketOverallDataByDrugId` |
| 候选字典 | "供应商/厂家/厂牌/仓库候选" | `getMerpProvider` / `search_factory` / `warehouse_options` |
| 比价/历史采购价 | "比价/历史采购价" | `getOtherComLowerPriceList` / `listLines` / `data` |
| 个人字段模板 | "字段显示模板/自定义字段" | `getPersonDrugInfoFields` / `setPersonDrugInfoFields` / `getMerpDruginfoTem` |

## 3. 什么情况下不能使用

| ❌ 本板块不适用 | 原因 |
|---|---|
| 用 `list` 查商品 | `list` 是厂牌项目经理候选接口，单独调用报 HTTP_ERROR/404——主查询是 `query` |
| 把商品总量写死 | count 是动态值（实测从 86678 变 86706），每次现取 |
| 凭字段名猜 202 字段语义 | 字段语义以契约 §5（源码逆向）为准 |
| 把模板/字段配置硬编码 | 个人字段配置是动态账号数据 |
| 未授权执行写操作 | `setPersonDrugInfoFields` 等是写操作——须用户明确要求、改前留原值 |
| 默认分页拉全量 | 默认 page=1&pageSize=10、按 sales30 desc 排序——大结果用分页，别拉全 |

## 4. 业务名词解释

> 两层：①核心名词（必懂）②主题词典（筛选与业务族）。全量 202 字段在契约。

### 4.1 核心名词（必懂，取错就错）

| 名词 | 业务含义 / 口径边界 |
|---|---|
| **商品主数据** | 商品基础档案：名称、规格、厂家、批准文号、SPU、乐药编码、价格等 |
| **SPU / 乐药编码 / 药师帮ID** | 三种商品标识：SPU=标准化商品单元，乐药编码=内部编码，药师帮ID=平台编码——别混用 |
| **业务标签 / 考核标签 / 结算标签** | `busiFlag`/`checkFlag`/`settleFlag`，用于筛分商品；默认值见 §4.2 |
| **动销 / 无动销** | 有销售/无销售；`noSale`=无动销天数，用于找滞销商品 |
| **效期天数 / 库存天数** | `validDateNum` 近效期、`stockDay` 库存周转天数——供应链风险指标 |
| **Top标签 / 品种负责人 / 运营负责人** | 商品运营归属：Top 重点品种、负责人字段 |

### 4.2 主题词典（筛选默认值与业务族）

| 词族 | 区别要点 |
|---|---|
| **筛选默认值** | `busiFlag[0..6]` 默认全选 1..7（首推自动补 6）；`checkFlag[0]` 默认 1（1考核/2不考核/3不考核审批中）；`settleFlag` 默认空；`validDateNum`/`noSale`/`stockDay` 为数字阈值 |
| **销量与趋势** | `getVarietySaleStatistics`=品种销量统计、`getLineChartDataByDrugId`=趋势、`getMarketOverallDataByDrugId`=市场整体 |
| **比价与采购** | `getOtherComLowerPriceList`=其他公司低价、`listLines`/`data`=历史采购价 |
| **字段模板** | `getPersonDrugInfoFields`/`setPersonDrugInfoFields`=个人字段配置、`getMerpDruginfoTem`=模板——动态账号数据 |

## 5. 未解答疑问（引导出口）

**什么情况才查**：
- 202 字段精确定义/枚举 → 查 `pms_e1商品基础信息.md` §5（源码逆向）
- 需要权威业务定义（商品分类/效期规则）→ 查**乐药云智库**（`ly_b云智库/` 的 `search`）
- 字段语义仍不明 → 查数据层 `fields` 表（name_zh/translate）

**护栏**：查文档是为理解口径，不是跳过实测——count 现取、query 分页、写操作授权；查不到就如实说"未找到定义"，不凭字段名猜语义。
