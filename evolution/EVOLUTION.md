# 自我进化层 · 原生开放进化底座

> v4（2026-12-03）：统一引擎 + 反馈闭环修复 + 近重复抑制 + 真缓存 + evidence + 内嵌 eval。
> v4.1（2026-12-04）：CLI 统一 `python -S`；执行器结构先验 EXECUTOR_PRIOR=1.4；distill 描述规范化。
> v4.2（2026-12-04 终审）：修复召回命中 `source/use_count` 归属错位、蒸馏归档 `superseded_by` 悬空；存量 id 回填；补强闭环强断言。

## 定位
不是"从经验中学几条规定"，而是**开放进化底座**——一切可描述的内容（用户行为、偏好、知识、工具、链路、口径、教训……）都在这里注册、召回、蒸馏、记忆。零 Docker、零模型、零第三方库，纯 Python 标准库实现。

## 统一模型
见 `UNIT_SCHEMA.md`：`{ description · trigger · payload · tags[] · others{} }`
- tags 自由标注，类型涌现，不预设分类
- 语义进 OS，本体留 L2（执行器 py 代码 / 字段精确表 / 原文不搬）

## 目录
- `UNIT_SCHEMA.md` — 统一单元规范
- `DISTILL_RULES.md` — 沉淀判据 + 纠错归档
- `register/` — sync_pool（两池同步，已补正文）/ register_task（L2 语义注册）/ verify_integrity（完整性守门）
- `runtime/` — core.py（共享纯函数：tokenize/jaccard/unit_id/BM25）；recall.py（**唯一检索引擎**：权重+缓存+evidence，命中元数据逐条归属）；memos_client.py（CLI 入口：recall/execute/feedback/distill）；session.py（会话池，credit 全池定位回写）；eval.py（内嵌回归）
- `loader/` — 两池客户端（4 个脚本：hub 2 命令 sync/read + pool + registry + common）

## 检索能力
- 引擎：core.py 单一 BM25+bigram 实现，recall.py 唯一入口（兼容别名已移除）
- 数据：统一语义单元（L2 契约/执行器/细节 + 两池 + 会话/蒸馏），数量随使用增长
- 效果：eval 全项通过（断言条数以实际 eval 输出为准）
- 零依赖：纯 Python 标准库，无 Docker / 模型 / 向量库 / LLM API

## 闭环状态（全部实测通过）
| 环节 | 实现 |
|---|---|
| 使用反馈 | session.credit 全池定位 + 回写来源文件（修复 v3 断链）|
| 纠错蒸馏 | feedback reject+note → distill → 新单元 + 归档（幂等）|
| 归档过滤 | recall 统一读单一 archive.json；correct 与 distill 两个写者合并到同一文件 |
| 归档追溯 | superseded_by = 入库单元真实 id，归档按 id 去重合并 |
| 命中元数据 | v4.2：source/use_count 逐条取自当前命中单元（修复末条变量串味）|
| 近重复 | ingest Jaccard≥0.58 标 duplicate_of（不物理删），recall 过滤 |
| 缓存 | cache/index.json 带资产 hash，变更自动失效 |
| evidence | 未命中返回 corpus_missing / query_mismatch + missing_terms |
| 回归 | `python -S evolution/runtime/eval.py` 强断言（含元数据/追溯/跨批次/端到端/版本一致性/架构行为探针/迁移隔离测试/ACTIONS三层守恒），退出码非 0 即阻断 |

## v2.4.0 架构收口（2026-12-04）

| 项 | 内容 |
|---|---|
| 单一用户区 | L2/L3 共用 `LEYAO_SEED_HOME`，L2 用 `data/index/`、L3 用 `data/inbox/`，路径权威在 `resources/paths.py` |
| BM25 唯一实现 | BM25 + 字段兜底为唯一检索实现；保留 `-S` 启动 |
| ACTIONS 守门 | AST↔cards 数量守恒 + 逐执行器 doc 对齐 + 源码 sha1 与 exe_hash 锚定 |
| 路径统一 | 建索引.py / 改造校验.py / 初始化.py 的 ROOT 统一；自检.py 在 -S 下正确探测依赖 |
| 索引重建 | 全量重建后 docs/cards/fields 与执行器守恒，exe_hash 对齐；已 import + dump |

## v2.4.1 → v2.4.2 L4 维护手册（2026-12-04）
- 新增 `version/MAINTENANCE.md`：目录结构（包内 + 目标机器用户区通用形态）/ 层级架构（L1-L4 + 闭环流 + 守门）/ 依赖环境（环境要求 + 依赖清单 + 安装自检 + pip 钉镜像 + GitHub 钉 IP）/ 更新（口径、地址表、升级与回滚）
- **技能纯净原则**：手册不写任何一台机器的安装状态、实测数值或私有备份名；只描述技能本身与目标机器通用结构。资产数量以包内实际文件为准，用户区内容由初始化生成
- GitHub 钉 IP 数据源 `https://hosts.gitcdn.top/hosts.json`（`[["IP","域名"],…]`，条目动态），pip 镜像源给出清华/阿里/腾讯/官方四选一；明确只解决 DNS / 下载源，不解决限速
- `VERSION.md` 保留 eval 读取的「当前版本：x.y.z」格式并指向手册；SKILL.md / manifest.json 的 L4 描述同步；SKILL.md 与 README.md 的快照段一并清除
- 回归 | `python -S evolution/runtime/eval.py` 全部断言通过，版本一致性断言通过

## v2.4.3 文档去过程化（2026-12-04）
- 原则：发布后的 agent 是纯使用方，技能文档只陈述「当前是什么、怎么用」，不写开发取舍与对比解释（如「明确不做 Docker/向量」「不再各起用户区」「无兼容路径」「待登记」「防止绕过」）。
- 清除：L4 手册的「明确不做」行、历史备份目录行、待登记行、理由解释；SKILL.md 的两处对比式表述；Python 要求里的「无需 Docker」。
- 保留：能力边界与使用规则本身（如「L3 零第三方依赖」「运行时不得自动拉取/更新/部署」）——这些是使用方需要知道的事实，不是过程记录。

## v2.4.4 更新触发机制与引导（2026-12-04）
- L4 手册 §4 登记发布源为公开仓库 `https://github.com/18875216268/Leyao_BotSkill`（唯一发布源，运行时不自动拉取）。
- §4.3 新增更新触发机制：默认按需升级；可选平台调度器每周定时检查并升级（fetch→比对→查工作区干净→ff-only pull→eval→版本同步，eval 不过回退，不碰用户区）。
- 设置引导平台无关：Agent 平台定时任务（WorkBuddy 或其他 agent 软件，只要支持「定时触发 + 自然语言 prompt」）/ Windows 任务计划程序 / Linux-macOS cron 三种写法，`<技能包>` 路径由使用者填写，不写本机路径。
- SKILL.md 加「更新引导」节，指向手册 §4.3；三处版本 2.4.3→2.4.4→2.4.5 同步（2.4.5 把定时任务引导从 WorkBuddy 单一产品泛化为任意 agent 平台）。

## v2.4.6 四层全量审查与整改（2026-12-04）
- L1：SKILL.md 删除不存在的 `--evidence` 参数、修正 `hub.py` 完整路径、数据边界去掉旧 `kb/`/`auth/`；recall hit 暴露 `pool_id`，打通「命中→回池核验」链路。
- L2：修复 `反查字段中文名.py` 写回旧路径与假成功、`改造校验.py --snapshot-all` 恒真；`索引源.schema.json` 的 login pattern 对齐真实 `auth/` 路径；查询引擎 `data/` 旧称、未用 import、字段库契约残缺一并清理；契约/扩展资源失效旧路径清零。
- L3：删除断链死模块 `contribute.py`/`source_loader.py`（import 指向不存在的 memory/sources/query_norm，且无调用者），loader 收敛为 `hub sync/read` 只读两命令；清理 common.py 死相似度函数与 embedding 过程描述；UNIT_SCHEMA 引擎归属、EVOLUTION eval 数字、DISTILL_RULES 实测快照统一为当前形态。
- L4：MAINTENANCE 回滚路径、Python 版本口径、openpyxl 必需性、`-S` 作用范围、模块列表与代码对齐；自检 Python 判定统一为 3.10+。
- 复测：eval 25/25（strict 22/22）、全 py 语法通过、全 JSON 合法、版本三处一致、完整性守门与自检通过。

## v2.5.0 资源协调层与用户区重构（2026-12-04）
- 新增中立 `resources/`：paths.py 为 L2/L3 唯一路径权威（三平台默认 + 绝对路径 override + 调用时求值，无 import 副作用）；migrate_userarea.py 为一次性迁移，默认只读计划，冲突不覆盖。
- L2/L3 全部消费模块删除本地路径常量，改为动态委托 paths；删除包内 fallback 与第二套用户区（common.py 死路径代码清理），凭证目录独立解析不并入统一用户区。
- 用户区统一为 `data/inbox`（L3 单元）、`data/index`（L2 索引）、`cache/index.json`（可重建缓存）、`_backup/migrate_v1`（一次性快照）；归档合并为单一 archive.json，correct 与 distill 两个写者共用。
- 池地址收归 `evolution/loader/registry.json` 单一源：`registry.endpoint()` 供 hub 与 sync_pool 委托，代码内硬编码地址清零。
- eval 扩为 40 条（strict 37）：新增三平台行为探针、override 语义、作用域白名单、空集合失败、非根 cwd 导入探针、迁移隔离目录行为测试、recall/hub 输出契约；实测全绿。

## v2.6.0 新增活动提报板块（2026-12-05）
- 新增 `scm_h活动提报`：3 份契约（总纲/拼团/批购包邮）+ `main.md` + 3 执行器（38 action）+ `拼团_主题漂移检测.py`（自进化入口），全部按技能规范移植，无源库私有路径与兼容层。
- 执行器核心补 `write_actions` 显式写覆盖：真实写操作（`pause`/`confirm`/`import` 等未命中关键字）必须 `--confirm-write`；写操作不自动重登重试，避免幂等风险。未声明的 action 仍走关键字规则。
- 漂移脚本基线/能力档案入统一用户区 `data/index/baseline/活动提报/{account}_{provider_id}/`，报告入 `cache/活动提报/`；凭证门面与执行器 `ACCOUNT_TYPE="自营"` 同源，token 解析复用核心。
- 索引重建：docs 46→49、cards 753→791；语义注册 16 板块 / 49 执行器；eval 全绿，新增写覆盖核心支持与无幽灵 action 两条守门。

## v2.6.1 文档纯净与原则固化（2026-12-05）
- 清除包内全部指向包外工作区的路径引用与证据出处（工作区目录、证据目录、采集目录、前端带哈希源码文件名等），契约文档只保留参数/字段/边界/口径等当前结论；含本机绝对路径与实测快照的整机测试报告移出技能包。
- 清除旧结论对照、逆向过程叙述、生成过程记录等开发解释；修正删节后的章节目录与示例脚本导入路径。
- 新增 `version/PRINCIPLES.md`：技能纯净、无外部引用、原生集成、单一权威、分层解耦、agent 友好、证据可复现、变更纪律、守门对应，登记入 L4 手册。
- eval 43 条（strict 40）全绿：新增「文档无外部工作区引用」断言（守门自身显式白名单、空扫描失败）。

## v2.7.0 层级体系五层化（2026-12-05）
- 资源协调层正式列为 L4（`resources/`），原 L4 版本维护升为 L5（`version/`）；SKILL.md / manifest.json / MAINTENANCE.md / PRINCIPLES.md / README.md 的层级表、目录树、闭环流与注释同步为五层。
- L4 中立承担路径权威与一次性迁移，不参与数据流、不依赖其他层；池地址仍归 L3 `registry.json` 单一源。
- 撤销 scm_h活动提报 main.md 的「自营账号」误判：适用账号改为药师帮店铺通用（自营/摇钱树均可），账号差异按运行时能力档案适配；区分写操作授权（权限边界）与账号类型（非限制）。

## v2.7.1 多 agent 实测整改（2026-12-05）
- 写操作判定由「只看 action 名」改为「action 名 + 接口 path 双判定」，覆盖 pause / batchRestart / updatePasswordNum / serverLog/save 等 57 个历史漏判；保留只读前缀短路与显式 write_actions 覆盖；新增 path 行为探针守门。
- 两个商品生命周期执行器补写动作显式声明；BI 1004 分支与初始登录分支禁止写操作自动重登重试。
- SKILL.md 修正 dry-run 示例参数与标准调用链（补建索引/初始化步骤）；memos_client execute 改为透传执行器输出，去掉 4000 字截断。
- 蒸馏纠错目标增加最低相关阈值，避免无关单元被归档；文档纯净词表扩展并清除公共技能.md 的本机快照与幽灵引用。
- 多 agent 实测覆盖入口链路、架构一致性、安全边界、业务召回四个维度；eval 全绿。

## v2.8.0 入口层标准化（2026-12-05）
- SKILL.md 按标准 skill 规范重构：收敛为路由表 + 五层导航 + 稳定锚点，细节命令/数据边界/更新/凭证/OS 模型迁入 references/ 按需载入。
- 恢复契约文档引用的 §3/§3.1/§4/§5/§5.5/§标识符类型对照 六个稳定锚点，修复历史失效交叉引用；description 强化触发词前置。
- 新增入口路由守门：锚点可解析、路由指针有效、无孤儿参考文档、命令路径可达；manifest 登记 references/ 为入口层资产。

## v2.9.0 能力分级与召回回链（2026-12-05）
- PRINCIPLES 固化能力分级：取数层失败代价高走重基建，扩展层失败代价低只保留入口触发；分级依据是失败代价不是更新频率。
- 入口 description 覆盖两类能力词，路由表指向扩展层导航表；命中导航单元返回 `read_path`，两级跳转到正文全文。
- 执行器单元继承板块 main.md §2 业务问法作 trigger（零人工词表）；扩展层注册从 concept 碎片收敛为导航单元；细节层过滤 TOC 锚点行。
- eval 新增扩展层入口守门、read_path 探针、取数业务词/TOC/可执行路由断言；不新增 BM25 参数调参。
- 设计稿逐项复核补齐：manifest description 与 SKILL.md 对齐覆盖两类能力词，eval 增对应守门断言；补做 ID 快照比对（0 归档命中）、跨文件 id 冲突扫描（0）、导航表可证伪演练（移走 `方法论/公共技能.md` 后断言失败）、两级跳转探针（命中导航单元返回 `read_path` 且路径可达）。

## 边界
- 蒸馏按 `DISTILL_RULES.md` 判据：纠错类自动蒸馏，非纠错类由 agent 判断写入
- 口语长句噪声 bigram 仍影响部分问句（如含"上个月/怎么样"的长句），不做疑问词剥离/调参（避免过拟合），这类问句保留在 semantic 档如实披露
- 同板块多执行器共用 §2 问法表（如 scm_a商品 15 个），执行器选择靠 trigger 册名/权限后缀区分，无法完全精确到单一执行器
- "出库统计"存在 BI Ultra / PMS PRO 双执行器，属真实歧义，按 §3.1 裁决不强行指定
- 扩展层正文正确性/陈旧性无守门（低代价后备层，重读即可）；捕获仍靠 agent 主动（宿主无 hook）
