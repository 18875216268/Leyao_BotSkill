# 新品引入·搜索选品 API 契约（PMS，仅自营）

> 页面：`https://pms.ysbang.cn/#/new-product/new-drugs-introduction`（新品引入 Tab 的搜索选品区）。
> 范围：**药师帮平台全量商品**——含本账号店铺尚未引入的药品（这是与 pms_e1 商品基础信息的核心区别）。
> 模块标识 `module=prod_pull`；账号值与 ID 均为占位，由登录态注入，禁止硬编码；商品属性/分类动态下发，禁止硬编码。

---

## 1. 基本边界

| 项 | 值 |
|---|---|
| 适用权限 | 仅自营账号；摇钱树/SCM 等非自营账号无此入口 |
| 覆盖范围 | **药师帮平台全量**（未引入商品也能查到）|
| 与 pms_e1 区别 | pms_e1 只能查本店铺已引入商品；本册能查平台全量，范围更大 |
| 模块标识 | `module=prod_pull`（所有 /api/* 端点强制）|
| 成功码 | `40001`；`40003` 缺参数；`40004` 参数非法 |

---

## 2. 搜索商品

`POST /pms-main/newDrugApply/getNewDrugSearchList/v1890`，JSON body：

| 参数 | 用户给的信息 | 说明 |
|---|---|---|
| `keyword` | 通用关键词 | 商品名称/批准文号/厂家混搜 |
| `cnName` | 商品名称 | |
| `approval` | 批准文号（国药准字等）| |
| `factory` | 厂家 | 支持部分匹配 |
| `drugId` | 药师帮ID | 精确，单独可查1条 |
| `pack` | 规格 | 宽匹配，宜叠加其它条件 |
| `page`/`pageSize` | 分页 | 默认 page=1 |

**组合规则**：多条件为 **AND 交集**（准字+厂家须同时满足，无交集返回 total=0）。
**至少给一个条件**：全空报 `40004`。无结果返回 `code=40001, total=0, results=[]`（非错误）。

返回 `data.{total, results[]}`：
- result 行字段：`factory`（厂家）、`cnName`（商品名）、`approval`（批准文号）、`packData[]`
- `packData[]` 元素：`pack`（规格）、`drugId`（**药师帮ID，下游查询的钥匙**）、`leyoDrugCode`（乐药编码）、`drugTag`/`drugTagType`（品种标签）、`barcode`、`brand`

---

## 3. 候选商品详情（基础信息）

`POST /pms-main/newDrugApply/getNewDrugDetail/v1890`，JSON body `{drugId}`。返回 46 字段，分组如下：

| 组 | 字段 | 说明 |
|---|---|---|
| 身份 | `cnName`/`commonName`/`approval`(数组)/`pack`/`factory`/`drugId`/`drugType`/`isHotDrug`/`isOpen`/`id` | 批准文号是数组；`drugType`/`isHotDrug` 随商品变化，动态 |
| 成本重量 | `dealCost`/`cost`/`weight`/`weightGross` | 进价、重量、毛重比 |
| 市场参考 | `storeCnt`/`provinceRank`/`groupRank`/`salesNum`/`marginalProfitRatio28`/`p4GrossProfitRatio28`/`rationalP4` | 店铺数/排名/销量/毛利参考 |
| 引入表单 | `introducerId`/`introducerName`/`beGift`/`picUrlList`/`note`/`contacter`/`contacterName` | 填写申请时用，常空 |
| 市场填报 | `mtPrice`/`mtApprovalNum`/`mtProvidersNum`/`mtLowestPrice` | 用户/接口回填，常空 |
| 分类属性 | `goodCat`/`drugCat`/`closeType`/`subCloseType`/`brandList`/`origin`/`cmSpuCode`/`ldArray`/`beInternalRole` | 动态下发，常空 |
| 购进信息 | `fpCloseType`/`fpProvider`/`fpPolicy`/`fpPrice` | 常空 |
| 其它 | `drugScore` | |

**能获取的基础信息总结**：身份五要素（商品名/通用名/批准文号/规格/厂家）+ 药师帮ID + 乐药编码 + 品种标签 + 品牌/条码 + 成本/重量 + 店铺数/排名/销量/毛利参考。多数业务填写字段初始为空，随申请流程填充。

---

## 4. 辅助只读接口

| action | 端点 | 参数 | 返回 |
|---|---|---|---|
| 商品分类 | `POST /pms-main/newDrugApply/getApplyCatList/v1890` | 无 | `drugCat:[RX,OTC]` / `goodsCat:[药品,中药饮片,医疗器械,...]`（动态）|
| 单位重量 | `POST /pms-main/newDrugApply/getUnitWeightGross/v1890` | `drugId` | 数值 |
| 完成计数 | `POST /pms-main/newDrugApply/getNewDrugApplyCompletedCount/v1890` | 无 | `count` |
| 引入提示 | `POST /pms-main/newDrugApply/newDrugApplyTip/v1890` | 无 | `noApplyCount/rejectApplyCount/passApplyCount/newDrugRejectCount/newDrugNoticeCount` |

---

## 5. 边界与易错

- 空搜索报 40004；多个条件是 AND 交集；规格匹配宽，宜叠加其它条件。
- `drugId` 是下游平台数据(pms_e2)/销售趋势(pms_e3)查询的唯一钥匙——本册负责"平台全量反查 drugId"。
- 平台数据/销售趋势接口族已在 pms_e2/e3，本册**不重复定义**（新品引入页虽有入口，但接口相同、仅 module 不同）。
- 写操作（提交引入申请/要素变更）不在本册，需授权后另议。
- 商品分类、品种标签、drugType 均动态下发，禁止硬编码。
