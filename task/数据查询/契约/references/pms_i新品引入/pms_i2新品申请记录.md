# 新品引入·申请记录 API 契约（PMS，仅自营）

> 页面：`https://pms.ysbang.cn/#/new-product/new-drugs-introduction/apply-record`（申请记录独立子路由）。
> 模块标识 `module=prod_pull`（强制）；账号值与 ID 均为占位，由登录态注入，禁止硬编码。

---

## 1. 基本边界

| 项 | 值 |
|---|---|
| 适用权限 | 仅自营账号 |
| 内容 | 本账号提交过的新品引入申请记录（已引入/审批过的品种）|
| 模块标识 | `module=prod_pull` |
| 与搜索选品区别 | i1 搜平台全量商品；本册查**已提交的申请记录** |
| 成功码 | `40001` |

---

## 2. 申请记录列表

`POST /api/drugs/newDrugApplyList/v424`，**form-urlencoded**（不是 JSON），必须带 `module=prod_pull` 与 `__module__=prod_pull`。

### 2.1 筛选参数（10项 + 分页排序）

| 用户筛选项 | 参数 | 说明 |
|---|---|---|
| 申请人 | `uid` | 候选来自字典 |
| 商品 | `drugInfo` | 商品名称/商品ID，商品名称/ID，部分匹配|
| 批准文号 | `approval` | |
| 厂家 | `factory` | 部分匹配 |
| 引入人 | `introducerId` | 候选来自字典 |
| 审核结果 | `auditStatus` | **0=待审核 / 1=审核通过 / 2=已拒绝**|
| 申请方式 | `applyType` | **0=选自系统 / 1=自主填写**|
| 首营审核 | `firstDcStatus` | 首营审核状态筛选 |
| 查看审批 | `beRead` | 已读筛选 |
| 申请时间 | 日期区间参数 | 起止 |
| 提示类 | `noApplyCount`/`passApplyCount`/`rejectApplyCount`/`newDrugRejectCount`/`newDrugNoticeCount` | 来自 `newDrugApplyTip` 的计数，点统计卡跳转时带入 |
| 排序 | `orderBy` | 默认 `ctime-desc`；`ctime-asc` 升序 |
| 分页 | `page`/`pageSize` | 默认 page=1/pageSize=10 |

**全空参数**返回全部记录（count 为全量，动态值）。

### 2.2 返回字段

`data.{count, list[]}`。list 行字段（28个）：

| 组 | 字段 |
|---|---|
| 商品身份 | `applyId`/`cnName`/`drugId`/`approval`/`factory`/`commonName`/`pack`/`leyoDrugCode` |
| 申请信息 | `note`（引进理由）/`applyType`/`cmSpuCode`/`origin`/`cmQtId`/`picUrls`/`firstDcStatus`/`tcmFlag` |
| 人员公司 | `erpName`（申请人）/`applyUser`/`introducerId`/`introducerName`/`providerId`/`providerName`（申请公司）|
| 时间状态 | `ctime`/`status_mtime`/`auditStatus`/`audit_status`/`beRead`/`leyoDcUrl` |

UI 表格展示列：序号/商品名称/药师帮ID/乐药编码/批准文号/引入人/引进理由/申请方式/申请时间/申请人/申请公司。

### 2.3 操作按钮
- 搜索：按筛选重查
- 查看审批：跳转审批流程（外链/独立审批系统，非本册查询接口）
- 重新申请：写操作，不在本册

---

## 3. 关联只读接口

统计卡 5 类计数由 `pms_i1新品搜索选品` 的引入提示能力提供（单一权威在 i1）：
`noApplyCount`/`rejectApplyCount`/`passApplyCount`/`newDrugRejectCount`/`newDrugNoticeCount`——对应列表统计卡，可作为筛选快捷入口的计数来源（账号动态）。

---

## 4. 边界与易错

- 本接口是 **form-urlencoded**，与本板块其它 JSON 接口不同；module 必须是 `prod_pull`，否则 40003。
- `auditStatus`/`applyType` 的枚举值**不能按常识猜**（applyType=0 是"选自系统"）；以本文枚举为准。
- 提示类计数参数从 `newDrugApplyTip` 带入，不要硬编码。
- 查看审批跳转外部审批系统，不是本册查询接口；写操作（重新申请）不在本册。
- 筛选为 AND 组合；无结果返回 count=0（非错误）。
