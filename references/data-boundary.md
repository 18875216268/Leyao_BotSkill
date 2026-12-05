# 数据边界

> 何时读：涉及数据存放、用户区、HOME 覆盖时。

| 类别 | 位置 | 更新行为 |
|---|---|---|
| 内置（代码+文档）| 技能包 `task/` `evolution/` `resources/` `references/` | 技能更新可覆盖 |
| 外置（持久化数据）| `LEYAO_SEED_HOME/data/`：`inbox/`（L3 记忆/反馈/单一 archive.json）、`index/`（L2 索引/DB） | 永不覆盖 |
| 外置（可重建缓存）| `LEYAO_SEED_HOME/cache/index.json`（资产 hash 校验、自动失效，可整体删除） | 永不覆盖 |
| 外置（一次性迁移快照）| `LEYAO_SEED_HOME/_backup/migrate_v1/`（同盘快照，只防误操作，不防硬件故障） | 永不覆盖 |
| 凭证 | `%LOCALAPPDATA%\<系统>\`（各登录器自管，不并入统一 HOME） | 永不覆盖 |

用户区默认 `%LOCALAPPDATA%\leyao-seed\`（Windows）/ `~/Library/Application Support/leyao-seed`（macOS）/ `$XDG_DATA_HOME/leyao-seed`（Linux），可用 `LEYAO_SEED_HOME`（**必须绝对路径**）覆盖。根路径与三层分区的唯一权威在 `resources/paths.py`；CLI 入口调用 `ensure_userarea()` 显式建目录，库函数不建目录。查询引擎为 BM25 + 字段兜底。更多见 `version/MAINTENANCE.md`。
