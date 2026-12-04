# 自我进化层 · 原生开放进化底座

> v4（2026-12-03）：统一引擎 + 反馈闭环修复 + 近重复抑制 + 真缓存 + evidence + 内嵌 eval。
> v4.1（2026-12-04）：CLI 统一 `python -S`；执行器结构先验 EXECUTOR_PRIOR=1.4（实测修正，1.3 在当前语料无效）；distill 描述规范化。详见 `03-结果交付区/solution-scorecard-20261203.md`。
> v4.2（2026-12-04 终审）：修复召回命中 `source/use_count` 归属错位、蒸馏归档 `superseded_by` 悬空；存量 id 回填（备份 `inbox_backup_v42_20261204`）；补强闭环强断言；版本 2.3.1。详见 `03-结果交付区/evolution-final-audit-20261204.md`。

## 定位
不是"从经验中学几条规定"，而是**开放进化底座**——一切可描述的内容（用户行为、偏好、知识、工具、链路、口径、教训……）都在这里注册、召回、蒸馏、记忆。零 Docker、零模型、零第三方库，纯 Python 标准库实现。

## 统一模型
见 `UNIT_SCHEMA.md`：`{ description · trigger · payload · tags[] · others{} }`
- tags 自由标注，类型涌现，不预设分类
- 语义进 OS，本体留 L2（执行器 py 代码 / 字段精确表 / 原文不搬）

## 目录
- `UNIT_SCHEMA.md` — 统一单元规范（从 MemOS skill_mem_prompt 提炼）
- `DISTILL_RULES.md` — 沉淀判据 + 纠错归档（从 MemOS evaluator/feedback 提炼）
- `register/` — sync_pool（两池同步，已补正文）/ register_task（L2 语义注册）/ verify_integrity（完整性守门）
- `runtime/` — core.py（共享纯函数：tokenize/jaccard/unit_id/BM25）；recall.py（**唯一检索引擎**：权重+缓存+evidence，命中元数据逐条归属）；memos_client.py（CLI 入口：recall/query/execute/feedback/distill）；session.py（会话池，credit 全池定位回写）；eval.py（内嵌回归）
- `loader/` — 两池客户端（7 文件：hub 2 命令 + pool + contribute + source_loader + registry + common）

## 检索能力（2026-12-04 v4.2 终审）
- 引擎：core.py 单一 BM25+bigram 实现，recall.py 唯一入口（query 为兼容别名）
- 数据：2598 单元（15 契约 + 46 执行器 + 1093 细节 + 两池 204 + 会话/蒸馏）
- 效果：eval 13/13（strict 10/10、semantic 2/2、延迟 1）；目标问句"上个月各公司毛利怎么样"top1 已修为 `pms_d2促销毛利管理` 执行器
- 性能：生产规模热调用 ~90ms（v3 158-375ms）；10k 热 280ms；50k 热 ~0.8-1.3s
- 零依赖：无 Docker / 无 embedding 模型 / 无向量数据库 / 无 LLM API

## 闭环状态（全部实测通过）
| 环节 | 实现 |
|---|---|
| 使用反馈 | session.credit 全池定位 + 回写来源文件（修复 v3 断链）|
| 纠错蒸馏 | feedback reject+note → distill → 新单元 + 归档（幂等）|
| 归档过滤 | recall 统一读 archive.json + distilled_archive.json（修复分叉）|
| 归档追溯 | v4.2：superseded_by = 入库单元真实 id；存量 3 单元 + 4 引用已回填，悬空归零 |
| 命中元数据 | v4.2：source/use_count 逐条取自当前命中单元（修复末条变量串味）|
| 近重复 | ingest Jaccard≥0.58 标 duplicate_of（不物理删），recall 过滤 |
| 缓存 | cache/index.json 带资产 hash，变更自动失效 |
| evidence | 未命中返回 corpus_missing / query_mismatch + missing_terms |
| 回归 | `python -S evolution/runtime/eval.py` 强断言 25 项（strict 22，含元数据/追溯/跨批次/端到端/版本一致性/单一用户区/向量零残留/ACTIONS三层守恒）|

## v2.4.0 架构收口（2026-12-04）

| 项 | 内容 |
|---|---|
| 单一用户区 | L2/L3 共用 `%LOCALAPPDATA%\leyao-seed`，L2 用 `query/` 分区；2.9M 核心索引已迁移并哈希校验；旧 yaobangbang 411M 备份留原地作回滚 |
| 删除向量分支 | 移除 fastembed / 向量文件 / `--with-vector` / 镜像源.json；BM25+字段兜底成唯一实现；保留 `-S` 启动性能（405ms） |
| ACTIONS 守门 | AST↔cards 数量守恒 + 逐执行器 doc 对齐 + 源码 sha1 与 exe_hash 锚定；实测篡改执行器即 FAIL（退出码 1） |
| 路径断裂 | 修复 建索引.py / 改造校验.py / 初始化.py 的 ROOT 指错一级、改造校验.py 的 load_builder 失效、自检.py 在 -S 下误报依赖缺失 |
| 索引重建 | 全量重建恢复 46 docs / 753 cards / 2320 fields；exe_hash 46/46 对齐；已 import + dump |

## v2.4.1 → v2.4.2 L4 维护手册（2026-12-04）
- 新增 `version/MAINTENANCE.md`：目录结构（包内 + 目标机器用户区通用形态）/ 层级架构（L1-L4 + 闭环流 + 守门）/ 依赖环境（环境要求 + 依赖清单 + 安装自检 + pip 钉镜像 + GitHub 钉 IP）/ 更新（口径、地址表、升级与回滚）
- **技能纯净原则**：手册不写任何一台机器的安装状态、实测数值或私有备份名；只描述技能本身与目标机器通用结构。资产数量以包内实际文件为准，用户区内容由初始化生成
- GitHub 钉 IP 数据源 `https://hosts.gitcdn.top/hosts.json`（`[["IP","域名"],…]`，条目动态），pip 镜像源给出清华/阿里/腾讯/官方四选一；明确只解决 DNS / 下载源，不解决限速
- `VERSION.md` 保留 eval 读取的「当前版本：x.y.z」格式并指向手册；SKILL.md / manifest.json 的 L4 描述同步；SKILL.md 与 README.md 的本机实测快照一并清除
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

## 边界
- 蒸馏按 `DISTILL_RULES.md` 判据：纠错类自动蒸馏，非纠错类由 agent 判断写入
- 口语长句噪声 bigram 仍影响部分口径问句（如"毛利怎么算"top1 为成本优势率）；不做疑问词剥离/调参（避免过拟合），这类问句保留在 semantic 档如实披露，严格模式可暴露
- 捕获仍靠 agent 主动（宿主无 hook）
