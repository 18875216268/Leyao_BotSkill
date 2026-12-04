---
name: leyao-botskill
description: 乐药业务智能技能：数据分析、销售复盘、系统自动化操作与业务知识问答。以原生 BM25 检索引擎 + 统一可描述单元为开放进化底座，零依赖、零 Docker、零模型，按需召回后执行真实业务系统取数。适用于"查数据/做复盘/看口径/走操作链/问制度"等场景。
version: 2.4.6
---

# 最高准则（每次任务必读 · 不得绕过）

1. **问 OS，不翻目录**：需要口径/工具/链路/知识时，先 `python -S evolution/runtime/memos_client.py recall "<任务>"`（v4 统一引擎：权重排序 + 可执行指令 + 未命中给 evidence），不直接读 `task/` 找答案。`query` 是兼容别名，两者输出同构。

> **性能约定（v4.1）**：所有 python 命令统一用 `python -S`（跳过 site 初始化，降低启动开销）。L3 引擎零外部 pip 依赖，`-S` 安全；若某环境因 `.pth`/`sitecustomize` 注入导致模块找不到，去掉 `-S` 重试即可（等价回退，不改代码）。Windows 下 shebang 不生效，必须在调用处写 `-S`。L2 执行器所需第三方依赖及安装见 `version/MAINTENANCE.md` §3。
2. **OS 给语义，L2 做执行**：OS 返回 procedure + 执行器路径；真正取数走 `task/数据查询/契约/scripts/` 的执行器。
3. **数据不进包**：用户数据、凭证、OS 库全在用户区 `LEYAO_SEED_HOME/`，技能更新只换代码。
4. **口径要核验**：命中规则/红线/权威口径，用命中单元里的 `pool_id` 回池读全文（`evolution/loader/scripts/hub.py read --pool-id <id>`）；pool 来源单元才带 pool_id，无则跳过。

---

## 层级总览（四层）

| 层 | 路径 | 职责 |
|---|---|---|
| L1 入口 | `SKILL.md` | 最高准则 + 调度（问 OS → 执行 → 回写）|
| L2 任务处理 | `task/` | 干活资产的物理本体：数据查询（契约/查询引擎/数据区）+ 扩展资源 |
| L3 自我进化 | `evolution/` | 原生内核（纯 Python 标准库）：统一单元注册 + BM25 召回 + 沉淀判据 |
| L4 版本维护 | `version/` | 版本声明 + 维护手册（结构/层级/依赖/更新+GitHub 钉 IP）+ 禁止绕过 |

六层认知已收敛为四层：原"任务处理"并入 OS procedure，原"数据查询+扩展资源"合并为 L2。

---

## 标准调用链

```
接到任务
  → 每天首次：python -S evolution/register/sync_pool.py（两池知识同步）
  → runtime recall：问 OS 要语义（统一可描述单元，唯一引擎）
  → OS 返回 procedure + 执行器路径（未命中返回 evidence，据此换问法或如实说没找到）
  → 调 L2 执行器取数（执行器内部走查询引擎 → 数据区精确查表）
  → 规则类口径：loader read --pool-id 回池核验
  → 采纳时：session credit <unit_id> adopted（use_count 累积，越用越准）
  → 纠错时：feedback reject + note → distill（新单元 + 旧口径归档）
  → 交付后：runtime feedback 回写（feedback.jsonl，按 DISTILL_RULES.md 判据沉淀）
  → 改动后：runtime eval 一条命令回归（强断言，退出码非 0 即阻断）
```

---

## OS 开放进化底座

不预设分类——任何能被语言描述的东西都是一个统一单元：

```
{ description · trigger · payload · tags[] · others{} }
```

用户行为、偏好、知识、工具、链路、口径、教训……都进同一个容器；类型是 tags 涌现的，不硬编码。OS 对一切单元走同一套生命周期：注册 → 召回 → 使用 → 反馈 → 进化 → 退役。

**唯一边界**：语义进 OS，本体留原地（执行器 py 代码、字段精确表、原文文档不搬进 OS）。

---

## 关键命令

```bash
# 资产完整性
python -S evolution/register/verify_integrity.py

# 注册 L2 语义到 OS（首次/资产变更后）
python -S evolution/register/register_task.py

# 两池知识同步（每天首次）
python -S evolution/register/sync_pool.py --dry-run   # 先预览
python -S evolution/register/sync_pool.py             # 落 inbox

# 问 OS（v4 统一引擎：权重排序 + 可执行指令 + 未命中 evidence）
python -S evolution/runtime/memos_client.py recall "本月出库金额口径"
python -S evolution/runtime/memos_client.py recall "某生僻词"   # 未命中自动带 evidence

# 一条命令回归（改动后必跑，退出码非 0 即失败）
python -S evolution/runtime/eval.py

# 会话池：捕获一切可描述内容（知识/经验/习惯/思维，不限形式）
python -S evolution/runtime/memos_client.py session note "描述" --kind 自由标签
python -S evolution/runtime/memos_client.py session chain "任务类型" <执行器路径> <action>
python -S evolution/runtime/memos_client.py session prefer "用户偏好"
python -S evolution/runtime/memos_client.py session credit <unit_id> adopted
python -S evolution/runtime/memos_client.py session stats

# 调执行器
python -S evolution/runtime/memos_client.py execute "数据查询/契约/scripts/bi_a运营线/bi_a2Ultra_出库统计执行器.py" --list-actions

# 回池核验
python -S evolution/loader/scripts/hub.py read --pool-id <id>

# 回写反馈（adopt 记采纳 / reject+note 触发纠错蒸馏）
python -S evolution/runtime/memos_client.py feedback "成本优势率怎么算" --verdict reject --note "应按不含税口径"

# 蒸馏纠错 → 新单元 + 归档旧口径（每天首次或纠错后）
python -S evolution/runtime/memos_client.py distill --dry-run   # 预览
python -S evolution/runtime/memos_client.py distill             # 落盘
```

基于 Python 标准库运行。

---

## 数据边界

| 类别 | 位置 | 更新行为 |
|---|---|---|
| 内置（代码+文档）| 技能包 `task/` `evolution/` | 技能更新可覆盖 |
| 外置（数据）| `LEYAO_SEED_HOME/os-data/`（L3 记忆/反馈）、`query/`（L2 索引/DB） | 永不覆盖 |
| 凭证 | `%LOCALAPPDATA%\<系统>\`（各登录器自管，不并入统一 HOME） | 永不覆盖 |
| 生成（记忆单元）| `LEYAO_SEED_HOME/os-data/inbox/*.json` | 持续进化，技能更新不覆盖 |

用户区默认 `%LOCALAPPDATA%\leyao-seed\`，可用 `LEYAO_SEED_HOME` 覆盖。唯一根下按层分区：`os-data/` 存 L3 记忆单元与反馈，`query/` 存 L2 字段索引与查询 DB。查询引擎为 BM25 + 字段兜底。更多见 `version/MAINTENANCE.md`。

---

## 更新引导

版本维护层的更新触发与设置引导见 `version/MAINTENANCE.md` §4.3：默认按需更新（用户需要时才升级），可选由平台调度器每周定时检查并升级。运行时不自动拉取 / 更新 / 部署；用户区数据不随更新覆盖。

---

## 凭证

取数系统的凭证由各登录器自管（`task/数据查询/契约/auth/`），落 `%LOCALAPPDATA%\<系统>\`。Agent 不索要 token、不代扫码。云智库凭证与 L2 执行器共用。
