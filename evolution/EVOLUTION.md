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
| evidence | 未命中返回 corpus_missing / query_mismatch / low_relevance / empty_query + missing_terms（四种 verdict，以 commands.md 为准）|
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

## v2.10.0 每周自动更新引导原生嵌入（2026-12-06）
- 纯文档改动：零代码、零字段、零脚本、零新 eval 断言；不写本机路径与任务 id。
- SKILL §3 调用链「每天首次」挂一行星期一判定：是→读维护层 §4.3，否→跳过；判定由 agent 自行完成，非周一零维护层开销。
- MAINTENANCE §4.1 补口径"任务在=已开启、不在=未开启，技能不存状态"；§4.3 补 agent 引导段（查任务→问→建→否下周一→主动关闭停用），复用原有平台无关〈设置引导〉表，不重写模板。
- 路由两路径直达 §4.3：agent 主动走 §3 调用链判星期一才读；用户主动问/开关走路由表直指 §4.3。删除 update-guide 薄指针（无意义中间层，底层重构不留兼容残留）。description 补"更新/定时升级"能力词提升主动问命中。

## v2.11.0 移除索引路由.py（2026-12-06）
- 全维度实测（隔离 HOME、25 题同集）：路由.py top5 命中 10/25（40%），L3 recall 23/25（92%）；"路由命中但 L3 未命中"=0 题，零独有价值；路由.py 仅快 14%（进程启动差异）、输出省 51% token，但换来低准确率，净收益为负。
- 依赖判定：路由.py 是纯叶子（全仓零 import、eval 守门不检查它）；其消费的 search_text/words 由建索引.py/初始化.py/字段库.py 共用，非专属资产。只删脚本不动索引库。
- 只删脚本 + 清 4 处文档引用（SKILL §4、问题处理开头+Q9、MAINTENANCE 目录树）；§4 与 Q9 改为 recall→evidence→§4 表→§3.1→问用户的原生链路，无新概念无钩子。
- 验证：全仓零残留（grep 三模式 + find 文件名）、eval 62/62 strict 59/59、独立 agent 隔离盲测 12/12（含定位类走新链路）。
- 实测报告：`03-结果交付区/route-removal-decision-20261206.md`；数据：`02-任务执行区/route-decision-1206/`。

## v2.11.1 无缝抹平补丁（2026-12-07）
- v2.11.0 只清显式"路由.py"引用，两轮独立瑕疵盲测发现隐藏痕迹（判定"有明显瑕疵"）：数据区 README 仍是路由.py docstring 复刻（RRF/动态截断，全包无实现）、data-boundary"查询引擎为 BM25+字段兜底"指向不存在的命令、schema 注释"文档（路由单元）"、自检.py"字段库不可用"收窄失准、公共经验"BI 侧 BI 侧索引检索"、问题处理 Q9 与开头顺序矛盾、§4 表无自然语言→板块映射支撑。
- 无缝修复：删 `__pycache__/路由.pyc`；数据区 README 改写为真实取数/字段定位/语义召分工、修 query/ 旧路径；data-boundary 删孤儿句；schema 注释去"路由"；自检提示改为准确影响面；公共经验去重复；§4 与 Q9 补"各板块 main.md §2『什么情况下使用』（信号→典型问法→用哪份/哪个 action）"作原生定位接管（16/16 板块均有此表）；commands.md 补 evidence 真实字段（verdict 三种/missing_terms/present_terms/related_terms/corpus_size，未命中自带、无需开关）；顺带修预存断链 data/README.md。
- 教训：第一轮"零残留"是假象——只搜"路由.py"漏掉语义痕迹；第二轮自己引入 `--evidence` 幻影参数（memos_client 不接受，仅 recall.py 有），被第三轮盲测抓出才修。**"无缝"必须由独立盲测判定，不能自证。**
- eval 62/62。

## 边界
- 蒸馏按 `DISTILL_RULES.md` 判据：纠错类自动蒸馏，非纠错类由 agent 判断写入
- 口语长句噪声 bigram 仍影响部分问句（如含"上个月/怎么样"的长句），不做疑问词剥离/调参（避免过拟合），这类问句保留在 semantic 档如实披露
- 同板块多执行器共用 §2 问法表（如 scm_a商品 15 个），执行器选择靠 trigger 册名/权限后缀区分，无法完全精确到单一执行器
- "出库统计"存在 BI Ultra / PMS PRO 双执行器，属真实歧义，按 §3.1 裁决不强行指定
- 扩展层正文正确性/陈旧性无守门（低代价后备层，重读即可）；捕获仍靠 agent 主动（宿主无 hook）


## v3.0.0（2026-12-07）数据层五层重构
- 结构：旧 docs/cards/fields/words/id_types + 8 处碎片语义 → 五层（物理 doc/field/identifier · 概念 concept/field_concept · 词法 alias/stopword · 检索 fts_concept · 元数据 meta）。SSOT：业务语义只在 concept，别名只在 alias，物理字段只存技术属性。
- 全量概念：2320 字段 100% 挂载 concept，按规范名归一为 949 个概念（非 2320 冗余实体，遵循 DataHub 不物化每列教训）。
- 沉睡词表接线：words 六类（doc_kw/field_alias/whole/root/expand/stop）→ alias/stopword；whole/root/expand 作为 term 词法项由 `--term` 消费，不再造 field_count=0 的孤儿概念。
- FTS5：external content + 官方三触发器；中文短词（1-2字）实测 FTS5 召回 0，故检索走 alias 精确→FTS5 长词→LIKE 兜底三级；查询串做特殊字符转义（< > 等实测会语法错误）。
- 删除：`--from-bi`（旁路写库致漂移，需外网凭证）、`--retranslate`（缺译名表时英文覆盖中文）；`--rename-field` 改为改 concept.canonical_name 并旧名转 synonym。
- dyn → field.dynamic_spec；数据校验 meta.data_checksum 接入 自检.py 验真。
- 权威源：索引源.json（49 docs）比旧 .db（46 docs）多 3 个活动提报文档，新库以它为准修复漂移。
- 索引源定点清洗：`search_text`（docs/cards/fields 共 3160 处，零消费者孤儿字段）从 索引源.json 与 schema 契约一并删除；4 个改动契约文档的 doc_hash 定点更新，`建索引.py --check` stale=false。词表 471 条业务别名原样保真——不采用全量重生成（其 `load_words_from_db` 反推会把 18 条业务词如出库金额/欠款金额/让利率换成通用词，净损失）。
- 真实切换：一次性从旧库（docs/cards/fields/words/id_types + 3 视图）切到 v2.0；劫取旧库 340 条 identifier 与 dyn；checksum sha256:df2d3ec3…；切换前库级备份在 用户区 data/index/backup/预切换-v1-20261207-123947/。
- 验证：新库 49docs/791cards/2320fields/949concepts/3006alias/23stopword/340identifier，checksum+FTS+覆盖率全绿；schema restore 324ms；eval 62/62 strict 59/59；自检三重索引层 OK；隔离全量 restore+eval 复验一致。

## v3.1.0（2026-12-07）概念层级原生化（榫卯版）
- 定位：25 条 field_alias 词表此前 23/25 键命中不了 concept_map，写成 `__unbound__`，94 条别名名义存在实际被检索过滤。根因不是代码 bug，是业务术语层从未被建模——concept 扁平无层级，表达不了"上位业务概念统辖下位字段概念"。
- 结构：concept 表零改动，新增 concept_link 边表（SKOS broader/narrower，多值 DAG，只存直接边、传递闭包查询时算）。对照 W3C SKOS 三要素：prefLabel=canonical_name、altLabel=alias、broader/narrower=concept_link，至此完备。W3C Reference 明确 broaderTransitive 供 query expansion 提升召回——本轮下钻即此用途。
- 三类术语统一走一段代码（无 if 分支）：跨字段上位（出库金额→12字段）建上位 concept + 层级边；字段级（批号）复用已有 concept；纯口径（让利率/欠款金额，0 字段）建 concept 不建边，检索层返回概念+altLabel。
- 稳定 ID：新业务概念用 `c_biz_<sha1(norm键)[:8]>`，追加在 c_0001..c_0949 之后，不打乱现有 ID；canonical_name 精确等于词表键（含"联系 人"空格原样），保证 load_words_from_db 反推闭合。
- 检索：`检索.py` 加 `_descendants()` 递归 CTE，命中上位概念时聚合下位字段；命中末端概念时 descendants 为空，行为与改造前完全一致（回归安全）。入口三级不变，无第四级补丁。
- 修复既有脏数据：94 条 `__unbound__` 别名重挂到业务概念；verify 新增 link_no_orphan / no_unbound_alias 两项守门。
- 审查补充（实施前独立复核发现并落实）：dump 的 INSERT_ORDER 加 concept_link（否则 restore 丢边）；checksum 纳入 concept_link；自检/README/字段库 --schema 同步计数。
- schema_version 2.0→2.1；SKILL/manifest/VERSION 三处 3.0.0→3.1.0（eval 版本一致性守门）。
- 报告：`03-结果交付区/concept-hierarchy-design-20261207.md`（含五条榫卯判据、五缺陷审查表、验证方案）。
- 收官验收（禁字节码隔离复验）：eval 62/62、strict 59/59；深度自检 49 执行器 OK；数据层八项校验全绿，checksum `sha256:5e1a6c6d…`；隔离 HOME restore→import×2 三次 checksum 一致，41 条层级边完整；`改造校验.py` 基线改从 SQLite 唯一源取（旧文档 10 列表解析已失效），snapshot-all/verify-all 通过。
- 残余清理：`建索引.py` 对索引型执行器合法空 ACTIONS 不再误报告警；3 个开发 `_backup_*` 目录归档到 `04-归档区/技能包开发备份_20261207/`，包内 `__pycache__`/`.pyc` 清零。

## v3.1.1（2026-12-08）业务名词解释与中英对照原生化
- 缺口实测：`concept.definition` 全库 0 条（schema 预留从未消费）；中英对照只有 1342 条物理字段 translation，业务名词层无定义、无英文入口。本轮只挖已有 16 板块，资金/售后/店铺/资质/白条/月结/电汇/AI 助手 8 类新模块继续不纳入。
- 证据链（不臆造）：SCM 主包 377 条路由↔中文名映射作 English slug；bundle 内 5 条 `tip` 为平台原生定义（访客数/采购店数/当日新店/当日复购药店/支付金额）；登录态 UI 实抓表头与页面原文补客户/开户口径；乐药云智库 slug 补控销/禁销/供货对象/批购包邮/优惠券权威口径；已有契约 §4 补 P1/P4/P8 等财务口径。
- 结构：`数据区/术语源.json` 为业务语义唯一权威源（137 条，16 板块），`重构建库.py` 原生消费——定义写 `concept.definition`（FTS5 definition 列随之可检索），英文译名与源码标识写 `alias(translation, locale='en')`，新概念用稳定 ID `c_term_<sha1>`，同名复用不重复建实体，层级沿用"规范名包含术语名"推导 broader/narrower；`checksum` 纳入 definition，`verify` 加 terms_defined 守门。全量重建幂等，无手工补库步骤。
- 回写：16 篇 `main.md` §4 末尾各加一节「中英对照与源码锚点」；main.md 是纯人读导航层不进索引，术语源 json 是机器检索层，两层职责分离，互不覆盖。已在 §4.1/§4.2 出现过的名词写「定义见上文」，不重复占上下文。
- 验收：`verify` 九项全绿（137 定义 / 230 英文译名 / 1088 concept / 251 link / 2320 field）；`自检` 环境就绪、data.sql 与 .db 同步；eval 62/62、strict 59/59；`改造校验` 对齐 1162/1162；隔离 HOME `--restore` 复现 137 定义 + 230 译名，无本机状态依赖。英文 `controlled distribution` 精确命中「控销」并下钻 9 个字段。
- 学习区产物：`02-任务执行区/业务学习-20261208/06-术语挖掘/`（证据分级、术语源生成脚本、main 回写脚本、人读对照报告、改动前备份）。

## v3.1.2（2026-12-08）以 agent 为中心的名词查询闭环
- 复核发现两处 v3.1.1 的真实问题（不臆断、实测）：① 16 篇 main.md §4「中英对照与源码锚点」188 行 / 18390 字 / 占全文 26.4%，与 术语源.json 100% 重复（188 行中文名词、133 英文标识全命中），且 main.md 不进检索索引、SKILL 路由只读 §2，agent 根本不会读——是冗余上下文，不是收益。② 137 条 `concept.definition` 写入后全库无读取代码（grep definition 仅命中写入点与 schema 说明），agent 查不到，等于死数据。
- agent 视角实测：recall（第一入口）对 137 术语仅 45.3% 命中术语名，命中里 61/62 是执行器指针/片段而非可复述定义；未命中 55 条多为源码路由类术语（拼团竞价/追溯码审核等）。结论：名词精确定义是真实盲区，数据库对照层有价值，但缺「识别信号」与「返回出口」两环。
- 改动（只做三件事，零 schema 变更、不扩新模块）：① 撤回 16 篇 main.md 对照节，用 v3.1.1 改动前备份逐字恢复（校验：删节后与备份逐字相等；§2 路由 16/16 保留；对照节 0）；main.md 作为板块引导/API 路由文档本身完全保留。② `检索.py` hits 新增 `definition`/`en`，agent 一次调用拿到「中文+定义+英文+关联字段」，不碰 字段库.py（字段出口）与 recall（口径出口）；alias 精确匹配加 `lower()` 大小写兜底，精确写法仍 100 分优先、兜底 85 分。③ SKILL 路由表加一行「业务名词/英文标识/字段含义『是什么』→ 检索.py --json；未命中再走 recall」。
- 残留处理：`write_main.py` 改为只输出停用提示（不再写 main.md，杜绝冗余回流）；schema 注释补 `term` 取值（770 条词法词项本就被 建索引.py 消费，非死数据）；版本 3.1.1→3.1.2 三处同步。
- 明确不做：不扩 recall 语料（口径层已有，避免双源）、不臆造 12 条无口径业务定义、不加 schema 表/版本、不把 evidence 塞进任何返回、不改 `--term` 词根词典语义。
- 验收：见本轮测试结论（eval / 改造校验 / 自检 / dump / 隔离 HOME restore / 名词与英文大小写实测）。
- 八原则审计收尾（同版本，2026-12-08）：全仓只读审计仅 2 项真实发现——① 2 个 pyc 字节码残留（已清零）；② `bi_a2Ultra_出库统计.md` §5.2 两个「月」同名歧义（按原始 UI `catalog.json` 的 parentFdName 证据标注出库/支付，§5.5 补口径，不动 fdId）。文档变更使索引源 `stale=true`，按 `建索引.py` → `初始化.py --import` → `--dump` 收敛：两轮结果一致、stale=false；层级边 251→432（新增 181 条均为「泛词→具体词」包含关系，如 周→上限刷新周期、价格→最后Pch价格），checksum `f431ddb5…`→`caad4de8…`，术语层 137 定义 / 230 英文译名不变。全套复验绿：eval 62/62 strict 59/59、改造校验 1162/1162、自检环境就绪、九项校验一致、verify_integrity ok、隔离 HOME restore 复现一致、名词出口「控销/controlled distribution」100 分与「PAYTIME」85 分。报告：`03-结果交付区/audit-8principles-20261208.md`。

## v3.1.2 补丁（2026-12-09）TMS 前端逆向 + 真实环境端到端实测
- 手段：线上 bundle 逆向（`pms_ysbang_biz.app.js` 微前端壳 + 14 个动态 chunk）+ 真实凭证直调（账号信息由登录器运行时解析，不入包）。不是推断，全部有 HTTP 返回码。
- 实测闭环：费用1993（归芍地黄丸 SP0023995D-9）→ `add/v100` 创建 2 个 `ai测试` 活动（12538 普通、12539 自定义标签 userType=2）→ `page/detail` 查证 → `finish/v100` 结束。终态 12538=创建失败、12539=已结束，均 canEnd=false，不产生补贴。
- 实测发现并修复：c2 执行器缺 5 个前端确证 action → 补 `label_list`（33 标签候选）/ `by_goods`（按商品明细 200）/ `import_campaigns_template` / `import_blacklist_template` / `multi_company_import_template`（3 个 xlsx 模板 200），ACTIONS 23→29。c2 文档新增 §5.5 实测补记。
- 纠正上一轮推断：`update/v100` 实测 404，端点不存在——不臆造"编辑 action"；`BASE_BY_PREFIX` 已把 `/operation-service/` 自动路由到 ley 域，ysb 域 404 属正常，执行器无 base 缺陷；4 个上传 action 改 multipart 会破坏 json 调用，维持原声明 + 文档标注 `--content-type multipart --file`。
- 新增实测教训入文档：新增活动必填 `activityScopeType`/`availableAmount`（否则 40004），且 goodsItems.erpCode 必须来自费用 `prepare-expense` 的 expenseGoodsRows（否则 40012）。
- 已知未修（记录不扩大改动面）：执行器 `--path` 显式覆盖调用稳定触发 `'ascii' codec can't encode'`（疑 headers 中文）；本次通过补内置 action 规避，留待专项修复。
- 索引连锁：新增 5 action 使 eval「ACTIONS 三层守恒」一度 61/62，按官方链路重建后 cards 790→795、stale=false、checksum→`333e265d…`。复验全绿：eval 62/62 strict 59/59、改造校验 ALIGNED、自检就绪、verify 九项一致、integrity ok。报告：`03-结果交付区/tms-frontend-reverse-and-live-test-20261209.md`。

## v3.1.2 补丁 2（2026-12-09）TMS 三板块穷尽式逆向（源码 + 真实 UI 双路）
- 手段：REA 工作流抓线上 `app.2c6982e4…js` 全部 905 个 chunk → 命中 9 个 TMS 业务包 → 提取 839 条全站路径/68 条 TMS 核心/44 条三板块相关；Playwright 持久化 profile + 用户扫码登录，逐界面点击抓 250 条真实流量。证据固化在 `02-任务执行区/业务学习-20261209/tms-pw/`。
- 纠正上一轮推断（重要）：上一轮判"`update/v100` 404 ⇒ c2 无编辑接口"，本轮源码+UI 双路证实编辑拆成 2 个专用接口——`modify-config-subsidy-per-box/v100`（改单盒补贴，必填 activityId/configRowId/activityScopeType/discountPerUnit/providerId/wholesaleId/subsidyPlanId）与 `update-remark/v100`（必填 activityId 非 id）；列表"编辑"先调 detail 加载表单不写库。已补 action `modify_subsidy`/`update_remark`。
- c3 文档纠错：汇总卡端点旧写 `query/pv1070` 错误（真实 `couponStatisticsTotal/pv1070`），`startTime/endTime` 实为 `beginTime/endTime`；补录 UI 实测 24 字段请求体（含 isInProvince/beginDiscount/canons/citys 等 14 个缺失筛选字段），并区分三 tab 参数差异（couponCompony 用 providerIds+dimension:2；couponList 用 beginDate/endDate+pageNum/pageSize）。
- 精确枚举/规则入 c2 文档 §5.6：客户圈选 userType 3/0/1/2/5、客户类型 9 码、活动类型 9 码、参与活动类型编辑态只读、商品搜索 6 种输入、客户标签两接口辨析（labelList=标签 / provider/list=公司列表）。
- 执行器动作：c1 +`label_provider_list`(23→24)、c2 +3 action(29→32)。索引 cards 795→799、checksum→`5e935605…`。全套验收绿：eval 62/62 strict 59/59、改造校验 ALIGNED、自检就绪、verify 九项一致。
- 覆盖度结论：源码 44 条三板块核心路径，执行器现覆盖 41 条；未纳入 3 条均非三板块内（promotion-rule 促销规则 8 条 / coupon/audit 券审核 / policySubsidy 政策补贴审核），待用户定是否扩板块。报告：`03-结果交付区/tms-exhaustive-reverse-20261209.md`。

## v3.1.2 补丁 3（2026-12-10）PMS 商品调价板块原生集成（pms_h商品调价，38 action）
- 新增板块 `pms_h商品调价`：契约 1 篇（38 端点/action，档位三套编码、审核锁、差异价审批、预览/落库两段式）+ 执行器 1 个（38 ACTIONS，8 个写操作显式 `--confirm-write`）。原生接入 SKILL.md frontmatter/歧义裁决/模块全景、references/commands.md 8 条示例、manifest description，无外部引用。
- 权限边界：仅自营账号可用；摇钱树/SCM 等非自营账号编辑由使用者自行处理，技能不代操作；首推调价/首推批量调价为用户红线禁区，不提供该 action。
- 核心增强（向后兼容）：执行器核心支持顶层数组 body（`--payload-file body.json`）、二进制导出直接落盘；审核族 4 个只读 action 显式覆盖为 False，避免被启发式误判为写操作。
- 索引：cards 806→871、systems=4、docs=50、stale=false。全套验收绿：eval 64/64 strict 61/61、改造校验 ALIGNED、自检就绪、verify_integrity ok、零账号明文、零 .bak/tmp。
- 交付前两轮严格审计：三路+两路多代理交叉复验，修复前后 A/B 18/18 PASS；召回补「改价格/改单体价」近义问法，核心正例 top1 零退化。

> 补记（2026-12-11）：上文历史段「verdict 三种」为当时状态；现为四种（含 empty_query），以 references/commands.md 为准。

## v3.1.3（2026-12-12）榫卯改造阶段A落地
- A1 写者路径单点化：6 类文件名（inbox/archive/feedback/distilled/session/index_cache）收敛到 `resources/paths.py` 统一函数；写者侧全改、读侧 recall 冻结锚不动。
- A2 逻辑删除工具：新增 `evolution/runtime/disable.py`，tombstone 写 archive.json（本工具的过滤真相）、不物理删、无孤儿、可复活；幂等/不存在/dry_run/歧义全过。
- A3 schema_version 加性字段：经 ingest.normalize 唯一漏斗落盘，不参与 unit_id、存量不回填。
- 打分链 recall.py(abd1e343)/core.py 逐字节未变 → 召回零差异（结构性保证）。eval 64→78（+11 删后断言 +3 版本断言），独立盲测六维通过。

## v3.2.0（2026-12-12）质量审查修复轮 + 版本号纪律
- 版本号纪律：PRINCIPLES.md §8.1 确立"每次变更必升版本"，三段语义（破坏兼容=大版本/加性兼容=小版本/不改行为=补丁）。曾误将加性治理升为补丁 3.1.4，已更正为小版本 3.2.0（3.1.4 撤销、从未发布）。
- 高危修复：`paths.inbox_file()` 增加纯 basename 校验，阻断 `../` 与绝对路径逃逸用户区（ingest --as 外部参数可触发，已实测）。
- 数据安全：`disable()` 遇 archive.json 解析失败改为停止写入（原静默按空列表重写会抹档）；空 ident 显式拒绝；非字符串 description 在子串匹配与切片两路径均安全跳过（不崩）。
- 死代码清理：session.py ARCHIVE_FILE、memos_client.py origin；死变量残留（memos:138 inbox）已清。
- 注释订正：paths 写者侧收敛表述、disable"过滤真相非唯一真相"、ingest upcast 未实现说明。
- 独立复验发现 P1 残留（非字符串 description 在精确 id 命中的切片处仍崩）已修：切片前判类型+unit_id 异常捕获。
- 全门禁 eval 78/78 strict 75/75、建索引/integrity/ALIGNED 全过，路径逃逸/抹档/P1 实测通过。

## v3.3.0（2026-12-12）合成数据超前验证 + 架构多轮审查修复
- 合成数据三维压力验证（零技能改动）：按真实结构造 1.5k/10k/50k + 混合schema数据；规模维 M2事件重放比当前冷构建快 99-350×（当前50k冷构建2.7s/热命中1.2s）；并发维当前架构40写丢33（82%）；写者维新增仅2行注册核心不动；正确性10k/7万字段零丢失。
- 架构两轮审查：无循环依赖、无真孤儿、算法内核唯一；发现并修复 archive 抹档防护不一致——session.correct / memos_client.distill 补齐「解析失败/非数组拒绝写入」，与 disable 三写者一致（原 except:[] 重写会抹档）。
- eval→L2 执行器核心 import 作为「守门器单向读取被测层」合理例外登记 §5（不改结构，标注 eval 前缀匹配守门盲区）。
- 全门禁 eval 78/78 strict 75/75，抹档防护隔离实测通过。
