# 数据区 · 只放源

> 判据：**换一台机器就变的东西，不进这里。**
> 本目录是 L2 任务处理层的字段/索引快照源；派生物（`.db`、缓存、备份）落唯一用户区。

## 1. 本目录有什么

| 文件 | 作用 | 可删吗 |
|---|---|---|
| `schema.sql` | 建表 + 索引 + 视图（7 表 / 3 视图） | ❌ 删了无法建库 |
| `data.sql` | 字段/文档全量快照（可 diff，改完必须 dump） | ❌ 删了丢数据 |
| `索引源.schema.json` | 索引源 JSON Schema（契约） | ❌ 契约 |

**唯一用户区**（代码实际行为，不属于本目录）：

```text
<LEYAO_SEED_HOME 或平台默认>\          ← 唯一用户区根；路径权威在 resources/paths.py
├── data\
│   ├── inbox\                L3 记忆层：语义单元 + feedback + 单一 archive.json
│   └── index\                L2 查询层：本层运行时
│       ├── 索引.db           唯一数据源（meta/systems/docs/cards/fields/words/id_types）
│       ├── 索引源.json       建索引中间产物
│       └── baseline\  backup\  派生物与备份
├── cache\                    可重建缓存（index.json），可整体删除
└── _backup\                  一次性迁移快照，不参与召回扫描
```

> **用户区已统一**：L2 与 L3 共用同一根，按 `data/index/` 与 `data/inbox/` 分区，互不覆盖。
> 根路径与分区的唯一权威在 `resources/paths.py`：`LEYAO_SEED_HOME`（**必须绝对路径**）覆盖，否则按平台默认；本层 `基础.py::runtime_dir()` 只委托 `paths.index_dir()`，不自行解析。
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
# 运行时 .db → 数据区/data.sql（排序稳定，git diff 只显示真变化）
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
# 数据区快照是权威：删掉用户区 .db 后 --restore 即可重建到 data/index/
python -S task/数据查询/查询引擎/初始化.py --restore --force
# 迁移回退：_backup/migrate_v1/ 保存了迁移前完整快照（含 SQLite -wal/-shm 三元组）
```

字段译名优先级：`manual`（locked） > `llm` > `auto`（词根）。改名用 `--rename-field`（自动 locked），不要用 `--retranslate` 覆盖人工译名。
