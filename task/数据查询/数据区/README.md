# 数据区 · 只放源

> 判据：**换一台机器就变的东西，不进这里。**
> 本目录是 L2 任务处理层的字段/索引快照源；派生物（`.db`、缓存、备份）落唯一用户区。

## 1. 本目录有什么

| 文件 | 作用 | 可删吗 |
|---|---|---|
| `schema.sql` | 建表 + 索引 + 视图（9 表 / 3 视图） | ❌ 删了无法建库 |
| `data.sql` | 字段/文档全量快照（可 diff，改完必须 dump） | ❌ 删了丢数据 |
| `索引源.schema.json` | 索引源 JSON Schema（契约） | ❌ 契约 |

**唯一用户区**（代码实际行为，不属于本目录）：

```text
%LOCALAPPDATA%\leyao-seed\              （可用 LEYAO_SEED_HOME 整体覆盖）
├── os-data\                  L3 记忆层：inbox/ 语义单元、feedback、cache/
└── query\                    L2 查询层：本层运行时
    ├── 索引.db               唯一数据源（meta/systems/docs/cards/fields/words/id_types）
    ├── .init.json            初始化/导出时间戳
    ├── 索引源.json           建索引中间产物
    └── baseline\  backup\    派生物与备份
```

> **用户区已统一**：L2 与 L3 共用 `leyao-seed` 根，只按 `query/` 与 `os-data/` 分区，互不覆盖。
> 旧 `%LOCALAPPDATA%\yaobangbang\` 已弃用（保留作回滚，含 411M 历史备份，不在本包内）。
> 4 个凭证目录（`bi-operations-query` 等）按业务系统安全隔离，不并入此根，属设计边界。

**检索唯一实现**：BM25（文档级）+ 字段级兜底 → RRF 融合 → 动态截断。
零外部依赖，无向量兼容路径，全部命令用 `python -S`（禁用 site-packages，启动更快）。

## 2. 首次使用

```bash
python -S task/数据查询/查询引擎/初始化.py --restore
# 从 schema.sql + data.sql 建 %LOCALAPPDATA%\leyao-seed\query\索引.db（<2s，无需网络）
```

## 3. 改完提交（关键）

```bash
python -S task/数据查询/查询引擎/初始化.py --dump
# 运行时 .db → data/data.sql（排序稳定，git diff 只显示真变化）
```

忘记 dump 的后果：换机器拿到旧数据。`自检.py` 会检查 `.db` 与 `data.sql` 时间戳，落后则告警。

## 4. 字段查询（轻量入口）

```bash
python -S task/数据查询/查询引擎/字段库.py --doc d_bi_a2Ultra_出库统计 --limit 60
python -S task/数据查询/查询引擎/字段库.py --search <关键词> --doc d_scm_a1商品列表_摇钱树
python -S task/数据查询/查询引擎/反查字段中文名.py <英文key>
```

## 5. 一致性检查（改完必跑）

```bash
python -S task/数据查询/查询引擎/初始化.py --dump
python -S task/数据查询/查询引擎/改造校验.py --verify-all
python -S task/数据查询/查询引擎/自检.py
python -S evolution/runtime/eval.py
# eval 含 ACTIONS 三层守门：AST↔cards 数量守恒、逐执行器 doc 对齐、exe_hash 哈希锚定
```

## 6. 板块增删改

| 场景 | 步骤 |
|---|---|
| 加板块 | ① 写 `契约/references/<系统>_<板块>/<文档>.md`（六段模板）② 写 `契约/scripts/<系统>_<板块>/<文档>执行器.py` ③ `建索引.py` → `初始化.py --import --dump` ④ `register_task.py` 让 L3 索引同步 |
| 删板块 | ① 删 md + 执行器 ② `建索引.py --prune --yes` ③ `初始化.py --import --dump` |
| 改板块 | `建索引.py --doc <文档名>` → `初始化.py --import --dump` → `register_task.py` |

> **哈希锚定**：`索引源.json` 的 `exe_hash` / `doc_hash` 由执行器与契约源码计算。
> 改了源码未重建索引，eval 会失败——这是"改了没同步"的自动报警。
> 与 L3 的衔接：契约文档和执行器说明由 `python -S evolution/register/register_task.py` 转成统一单元写入 OS inbox。

## 7. 回滚

```bash
# 数据区快照是权威：删掉用户区 .db 后 --restore 即可重建
python -S task/数据查询/查询引擎/初始化.py --restore --force
# 若要回退到旧用户区布局：把 %LOCALAPPDATA%\yaobangbang\索引.db 复制回 query/ 即可
```

字段译名优先级：`manual`（locked） > `llm` > `auto`（词根）。改名用 `--rename-field`（自动 locked），不要用 `--retranslate` 覆盖人工译名。
