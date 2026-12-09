---
name: leyao-botskill
description: 乐药业务智能技能——数据分析、销售复盘、口径查询、SCM/PMS/BI/云智库系统操作与业务知识问答，以及复盘汇报、目标拆解、HTML 汇报、思维模型、公共技能清单等非取数能力，并含技能更新与每周定时升级引导（升级地址与设置引导见维护层）。凡涉及出库金额、成本优势率、客户欠款、促销毛利、拼团提报、批购包邮、商品上下架、摇钱树等乐药业务问题，一律先用本技能 recall 问 OS 拿语义与执行器指针，再调真实业务系统取数，不要直接翻目录猜口径；要做汇报、复盘、拆目标、找思维模型或找技能，按入口路由读扩展资源导航表按需取用。原生 BM25 语义召回 + 统一可描述单元进化底座，零依赖、零 Docker、零模型。
version: 3.1.2
---

# 乐药业务智能技能

> 入口文档，只讲"任务来了怎么走"。具体命令、数据边界、更新、凭证按文末路由按需读取。
> 所有命令均在技能包根目录执行。

## 工作方式（为什么这样走）

语义与执行分离：OS 只给"是什么、去哪做"，不给完整口径全文；本体（代码、字段表、原文）留在任务层。这样召回库可持续进化，执行器与业务系统的变更不污染语义。

1. **先问 OS，不翻目录**：口径/工具/链路先 `recall`；未命中按 `evidence` 换问法或如实说明没找到，不编造。
2. **问口径与取数分开**：`recall` 给语义摘要 + 执行器路径 + `pool_id`；真取数走 `execute`；规则全文用 `hub read --pool-id` 回池核验。命中导航类单元时没有 `execute`，改按 `read_path` 读全文：先读导航表 / 目录级说明，再按表内文件名定位正文（复盘、目标拆解正文是 `.txt`，不进召回）。
3. **数据不进包**：用户数据在用户区三层分区，技能更新只换代码；路径权威在 `resources/paths.py`。
4. **写入需确认**：提报、下架、改配置等写操作必须取得明确授权，见 §5。

## 路由表（任务类型 → 去哪读）

| 任务 | 直接读 |
|---|---|
| 问口径 / 找工具 / 走链路 | 本文 §3 调用链 + `references/commands.md` |
| 业务名词 / 英文标识 / 字段含义「是什么」 | `python -S task/数据查询/查询引擎/检索.py "<词>" --json`（命中即带定义 + 英文 + 关联字段；未命中再走 recall） |
| 导出包解密 / 加密 Excel / 解压密码 | `python task/数据查询/查询引擎/文件解密.py <文件> <密码> [输出目录]`（**不要加 `-S`**：跳过 site-packages 会让 WinZip AES/OOXML 的可选依赖失效）；agent 直接 import 时 `detect/decrypt_blob/process`，支持 ZipCrypto（标准库）/WinZip AES（pyzipper）/OOXML（msoffcrypto） |
| 真实取数 / 执行操作 | 本文 §4 模块全景 + `references/commands.md` |
| 具体命令怎么敲 | `references/commands.md` |
| 数据放哪、用户区怎么覆盖 | `references/data-boundary.md` |
| 升级与定时配置 / 主动开关自动更新 | `version/MAINTENANCE.md` §4.3 |
| 凭证从哪来、怎么复用 | 本文 §5.5 + `references/credentials.md` |
| 召回机制怎么理解 | `references/os-model.md` |
| 写汇报 / 做复盘 / 拆目标 / 找思维模型 / 找技能 | `task/扩展资源/README.md`（导航表 → 命中目录的 `app.md` → 读正文全文）|

## 五层导航

| 层 | 路径 | 职责 |
|---|---|---|
| L1 入口 | `SKILL.md` + `references/` + `manifest.json` | 路由与调度，按需披露 |
| L2 任务处理 | `task/` | 干活资产的物理本体：契约 / 执行器 / 查询引擎 / 方法论 |
| L3 自我进化 | `evolution/` | 注册 → 召回 → 使用 → 反馈 → 蒸馏 → 归档 → 退役 |
| L4 资源协调 | `resources/` | 用户区路径权威 + 一次性迁移；中立，不参与数据流 |
| L5 版本维护 | `version/` | 版本事实 + 维护手册 + 构建原则 |

## §3 标准调用链

```
接到任务（首次/资产变更后）
  → verify_integrity → register_task
  → 首次/资产变更后：建索引.py 全量重建 + 初始化.py --import（重建库）+ 初始化.py --dump（更新快照，分开执行）
  → 每天首次（人机会话）：是否星期一 → 是则读 version/MAINTENANCE.md §4.3 按规则处理自动更新引导；否跳过（判定由 agent 自行完成，技能不存状态）
  → 每天首次：sync_pool（两池同步，需外网，失败不阻断）
  → recall：问 OS 要语义（未命中返回 evidence，据此换问法或如实说没找到）
  → execute：--list-actions 看 action → --action data --dry-run 预览 → 真实取数
  → 规则类口径：hub read --pool-id 回池核验（必须检查 items 非空）
  → 采纳时：session credit <unit_id> adopted；纠错时：feedback reject + note → distill
  → 改动后：eval 一条命令回归（退出码非 0 即阻断）
```

完整命令行见 `references/commands.md`。

### §3.1 高频歧义裁决

命中下列词时先按板块裁决，不唯一就问用户一句，不要猜：

| 歧义词 | 候选 | 裁决依据 |
|---|---|---|
| 出库统计 | BI Ultra / PMS PRO | 用户说的系统；没说则看口径关键词 |
| 促销 | PMS 促销费用 / 促销活动 / 商品活动 | 问的是费用、活动本身还是商品维度 |
| 商品 | SCM 自营 / 摇钱树 / PMS 商品管理 | 账号类型 + 要查询的字段面 |
| 客户 | SCM 客户列表 / 供货对象 / 黑名单 / 控销组 | 动作对象与业务场景 |

## §4 模块全景

按 §3 先 `recall` 问 OS 拿执行器指针；未命中按结果自带的 `evidence` 换问法再问（字段见 `references/commands.md`）。多轮无果才手工定位：按业务对象在下表选组 → 读该板块 `main.md` §2「什么情况下使用」（信号→典型问法→用哪份/哪个 action）锁定板块与文档，**不要凭板块名猜**。

| 组 | 板块 |
|---|---|
| 集团与运营 | `as_集团包`、`bi_a运营线`、`bi_b摇钱树`、`ly_b云智库` |
| PMS 业务 | `pms_cTMS`、`pms_d销售管理`、`pms_e商品管理`、`pms_f批次管理` |
| SCM 业务 | `scm_a商品`、`scm_b订单`、`scm_c客户`、`scm_d数据`、`scm_f我的摇钱树`、`scm_g优惠券`、`scm_h活动提报` |
| 通用 | `通用`（问题处理 / 公共参数） |
| 扩展能力 | `task/扩展资源/`（复盘汇报 / 目标拆解 / HTML 汇报 / 思维模型 / 公共技能清单，非取数，按 README 导航表取用）|

板块原文在 `task/数据查询/契约/references/<板块>/`（`main.md` §2 是问法→板块的权威映射），执行器在 `task/数据查询/契约/scripts/<板块>/`。

## §5 写操作授权

提报、下架、改配置等写操作必须显式 `--confirm-write "<理由>"`，否则拒绝执行；先展示参数与影响、取得用户同意再动手。dry-run 放行但不实际写入。写操作不做自动重登重试，避免半途重登造成重复提交。写动作由执行器的 `WRITE_ACTIONS` 声明，eval 守门校验。

### §5.5 凭证复用

凭证由各登录器自管，落平台凭证目录，不进技能包、不进统一 HOME；Agent 不索要 token、不代扫码。执行器经登录器取用，不自建登录。云智库凭证与执行器共用。

## §标识符类型对照

字段名以契约文档原文为准，不从命名推断；字段元数据与中文规范名查字段库（`字段库.py --search`，三级检索 alias→FTS5→LIKE，语义经 concept 归一），中文名反查还可用 `反查字段中文名.py`，索引由 `初始化.py` 从权威源重建。

| 对象 | 权威来源 |
|---|---|
| 接口字段名 / 参数名 | `task/数据查询/契约/references/<板块>/` 原文 |
| 字段索引与 ID 映射 | 用户区 `data/index/`（由 `初始化.py` 生成） |
| 字段中文名 | `task/数据查询/查询引擎/反查字段中文名.py` |
| 导出包解密逻辑（单一权威） | `task/数据查询/查询引擎/文件解密.py`（CLI + import 两用；写授权判定在 `执行器核心.py::is_write_action`） |

## 按需参考（何时读哪份）

| 文档 | 何时读 |
|---|---|
| `references/commands.md` | 要敲具体命令、看参数格式时 |
| `references/data-boundary.md` | 涉及数据存放、用户区、HOME 覆盖时 |
| `references/credentials.md` | 涉及登录、取数权限、凭证问题时 |
| `references/os-model.md` | 要理解召回原理、统一单元、生命周期时 |

运行时基于 Python 标准库；L2 执行器的第三方依赖与安装见 `version/MAINTENANCE.md` §3。
