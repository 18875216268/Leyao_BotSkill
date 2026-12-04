# SCM 智能分析（集团包引导 · 降级备用）

> **本文是引导，不是 API 契约。** SCM 智能分析的官方技能包为 `scm-business-analysis`，按官方一键安装说明现场下载/更新；接口/参数以包内 `API_REFERENCE.md` 和 `EXAMPLES.md` 为准，本文件不复制接口明细，避免与官方版本脱节。

## 1. 文档信息

### 1.1 站点信息

| 项 | 值 |
|---|---|
| 系统 | SCM 商家后台（商品/订单/客户/数据/我的摇钱树） |
| 板块名称 | SCM 智能分析（数据板块：品种分析 / 销售报表 / 店铺流量） |
| 页面 URL | `https://scm.ysbang.cn/` |
| 账号权限 | 自营账号与摇钱树账号均可；数据权限 = 用户本人 SCM 权限，不额外提权 |
| 官方技能包 | `scm-business-analysis`（按官方一键安装文档现场下载/更新） |
| 官方能力 | 客户渠道 / 商品动销 / 销售业绩 / 营销促销等（以包内 `API_REFERENCE.md` 为准） |
| 登录鉴权 | 官方包只认 `analysisToken`（36/43 位），由 SCM「Skill接入 / Token管理」生成。自有 32 位 SCM 登录 token **不能直接当 analysisToken**；但可用自有登录态访问 `analysisAuth` 接口管理分析 Token |
| 自有调用 | `scripts/scm_a商品/自营/scmzy_商品列表商品查询执行器.py`（raw path）或同板块执行器 |
| 官方调用 | `python scripts/fetch_analysis.py ...`（按包内 `EXAMPLES.md`） |
| 说明 | 本文件只做引导；官方包按官方步骤现场下载/更新。自有 SCM token 需换/建 analysisToken 后才能拉官方分析数据 |

### 1.2 文档全景图

| 层级 | 位置 | 内容 |
|---|---|---|
| 一级 | §2 | 使用流程 |
| 二级 | §2.0 | 什么时候用 / 不用 |
| 二级 | §2.1 | 前置：凭证（两条通道） |
| 二级 | §2.2 | 获取技能本体（已内置则直接读） |
| 二级 | §2.3 | 调用方式（本体调用 / 自实现） |
| 二级 | §2.4 | 能力怎么查、怎么问 |
| 二级 | §2.5 | 官方执行器不认自有凭证时的处理 |
| 一级 | §3 | 执行纪律 |
| 一级 | §4 | 数据导出 |
| 一级 | §5 | 错误与安全 |
| 一级 | §6 | 问题处理 |

## 2. 使用流程

> 顺序固定：确认该用 → 取凭证 → 读本体能力文档 → 调接口 → 按纪律交付。任一步失败按 §5 处置。

### 2.0 什么时候用 / 不用

**用**（满足任一）：

- 用户要 SCM 侧数据分析、销售报表、品种分析、店铺流量；
- 既定 SCM 板块文档没有覆盖该分析对象；
- 用户明确要求「用 SCM 智能分析 / 运小助试一下」。

**不用**：既定 SCM 板块文档能直接回答 → 直接走对应执行器。智能分析是兜底，不是首选。

### 2.1 前置：凭证（两条通道，同系统通用）

> 凭证不通用：官方经营分析包只认 `analysisToken`（36/43 位）；自有 32 位 SCM 登录 token 只能用于 SCM 普通接口和 `analysisAuth` Token 管理接口。

**通道 A（官方包必需）：经营分析 Token**

```text
SCM 后台 → Skill接入 / Token管理 → 更新token / 新增Token
→ 得到 36/43 位 analysisToken
→ python scripts/scm_ba_credentials.py set-token <analysisToken>
```

官方包的 `analysisToken` 与 ordinary SCM token 不是同一个凭证。实测：

```text
自有 SCM token 长度 32 → 官方 set-token 拒绝
自有 SCM token 直调 /scm-base/analysis/analysisBaseInfo → token无效或已删除
```

**通道 B（自有体系辅助）：SCM 登录态**

自有登录器 token 可用于：

```text
/scm-base/analysisAuth/analysisSkillInfo          ✅ 40001
/scm-base/analysisAuth/businessAnalysisTokenList  ✅ 40001
```

即：它能读取/管理经营分析 Token，但**不能直接替代 analysisToken 拉数**。

**怎么选**：拉官方经营分析数据必须走通道 A；自有登录态只用于进入 Token 管理或做自实现鉴权桥接，不等价于 analysisToken。

### 2.2 获取官方技能包

现场按官方一键安装文档获取：

```text
https://img.ysbang.cn/uploads/sysconfigFile/2026/11/24/6b056d144b82a.md
```

要点：

```text
技能包目录名：scm-business-analysis
zip：https://img.ysbang.cn/uploads/sysconfigFile/2026/11/24/6b056ce953e15.zip
覆盖更新时保留 credentials/
Python 3.10+
```

不要把官方包运行体复制进本技能；本文件只负责引导实时下载/更新。

### 2.3 调用方式（官方包）

```text
cd scm-business-analysis
python scripts/scm_ba_credentials.py check
python scripts/scm_ba_credentials.py set-token <analysisToken>
python scripts/scm_ba_credentials.py set-output-dir default
python scripts/scm_ba_credentials.py whoami --out output/whoami.json
python scripts/fetch_analysis.py ... --out output/result.json
```

参数与示例以包内：

```text
EXAMPLES.md
API_REFERENCE.md
```

为准，本文件不复述。

### 2.4 能力怎么查、怎么问

```text
1) 读本体 references/数据/sy.md 判定子板块归属；
2) 按子板块读对应 api_*.md（销售报表 / 品种分析 / 店铺流量）；
3) 从文档取 path / body / ex；
4) 用 §2.3 任一方式调用；
5) 按 §3 纪律交付。
```

Agent 不需要在本文件找接口——本文件只保证「知道去哪里拿、拿到后怎么用」。

### 2.5 官方执行器不认自有凭证时的处理

**现象**：用通道 A 的 token 去调本体运行器，报凭证不适用（401 / 无权限 / 要求另一套 token）。

**处置顺序**：

1. 先用自有执行器做一次只读查询，确认 token 本身可用；
2. 重新运行 `scm_ba_credentials.py check`，确认分析 Token 有效；
3. 仍不通则直接走 §2.3 方式 B 自实现；
4. 拆解或自实现后仍失败 → 回到 §5 错误码定位。

**红线**：只处理凭证壳，不改业务语义；不把自有 token 伪装成其它凭证；不把本体实现写回本技能。

## 2.6 桥接方案（推荐：官方规范 + 自有数据通道）

**可行**。官方技能包可作为「问数规范/能力目录/报告规范」使用；实际取数改走我们自有板块执行器与自有 SCM token。

边界：

| 层 | 走什么 | 说明 |
|---|---|---|
| 能力识别 / 口径 / 日期规则 / 报告纪律 | 官方包 `SKILL.md` / `API_REFERENCE.md` / `EXAMPLES.md` / `REPORT_TEMPLATES.md` | 按官方规范理解和输出 |
| 数据请求 | 自有板块执行器 / raw path | 使用自有 `credential.json` 的 32 位 SCM token |
| 凭证校验壳 | 不走官方 `scm_ba_credentials.py` / `fetch_analysis.py` | 因为官方分析接口只认 `analysisToken` |

**桥接流程**：

```text
1) 现场下载官方包（§2.2），只读官方规范
2) 在 API_REFERENCE.md 中确认目标能力的口径/日期/字段/限制
3) 映射到自有板块：
   - 销售业绩/品种Top/动销 → scm_d数据（销售报表 / 品种分析）
   - 店铺流量 → scm_d数据（店铺流量，仅自营）
   - 客户渠道/药店信息 → scm_c客户 / scm_b订单
   - 活动货盘/编辑记录 → scm_a商品（商品列表查询 / 活动修改）
   - 优惠券 → scm_g优惠券
   - 摇钱树销售流水 → scm_f我的摇钱树
4) 用自有执行器 raw path + 自有 token 取数
5) 按官方规范输出（时间/主体/来源/分页/复验/报告模板）
```

**映射红线**：

- 官方接口与自有接口不是逐字等价；必须先确认口径一致，再映射；
- 自有板块无对应能力时，如实说「无自有等价接口」，不改走官方 `analysisToken` 接口；
- 不把自有 token 伪装成 `analysisToken`；
- 不把官方包运行体或凭证复制进本技能；
- 官方报告模板可借鉴，但数据出处必须写「自有 SCM 板块」。

**桥接实测**：

```text
官方能力口径：销售业绩（salesPerfSummary 类）
自有数据通道：scm_d1销售报表执行器 raw path
接口：/scm-goods/drugsStat/saleReportDrugsStatList
凭证：自有 32 位 SCM token
结果：code=40001，totalRecord=3000，返回真实数据
```

结论：**官方技能规范 + 自有数据通道可行**。

## 3. 执行纪律

- 一次问一件；复杂问题拆多轮；
- 说清三要素：时间（具体日期或区间）、主体（公司/仓库/商品全称或关键词）、要什么（汇总/明细/导出）；
- 对名：口头名称与系统注册名不一致时先列候选让用户确认；
- 报来源：说明数据来自 SCM 数据板块的哪个子模块；
- 大数复核：重要数字换一种方式再查一遍，两次一致才采信；
- 写操作：新增/修改/审批必须先说明影响面并取得用户明确授权。

## 4. 数据导出

- 小数据量走同步导出；大数据量走后台异步任务，说明「任务已提交，稍后下载」；
- 导出条件必须与查询条件一致（时间、主体、口径）；
- 下载遇 `approval required` / 审批拦截 → 不重试、不绕权，告知用户走审批。

## 5. 错误与安全

### 5.1 错误码与处置

| 现象 | 含义 | 处置 |
|---|---|---|
| `AUTH_REQUIRED` / `AUTH_EXPIRED` | 凭证缺失或过期 | 用对应登录器 `--reuse` 重登，复验后再试 |
| `MODULE_TODO` | 官方 CLI 未封装 | 按官方包内 `EXAMPLES.md` / `API_REFERENCE.md` 处理 |
| `PARAM_INVALID` | 参数错误 | 按本体文档修正 body/path/ex，不猜参数 |
| `HTTP 404` | 端点不在当前环境 | 回本体确认当前版本端点；不自造 path |
| `40003` | 限流 | 等待后重试；不并发刷接口 |
| 网络超时 / 5xx | 环境或服务问题 | 重试 ≤3 次后停止，如实告知 |
| 权限类报错 | 账号无此数据权限 | 不换账号、不提权；说明边界 |

### 5.2 安全红线

- token、Cookie、手机号不写入文档/脚本/日志/回复；
- 不替用户扫码、不索取用户密码、不伪造凭证；
- 不把技能本体运行体或凭证复制进本技能；
- 导出数据只按用户要求交付，不擅自扩散。

## 6. 问题处理

### 6.1 基本说明

若遇多轮思考且询问用户仍无法解决，使用 GitHub 上的 **Scrapling** 项目对目标站点做逆向分析：下载源码、梳理依赖与链路，从前端追到后端接口、参数与限制，并记录关键点、设计分析与测试，最后按六段核对交付。

### 6.2 核心原则

1. 鼓励多思考，不轻易放弃；
2. 优先下载源码分析；
3. 源码不足时直接做 UI 实测；
4. 按需精准分析，不重复、不全量扫；
5. 需要登录时告知用户，不绕过鉴权；
6. 用户有单独要求时按用户要求处理；
7. 第一性原理：有轻重、有计划，多维测试、严格校验；
8. 直到有 100% 把握再交付。
