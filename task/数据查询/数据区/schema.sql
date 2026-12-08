-- 任务处理层数据 schema v2.0（五层分层：物理 / 概念 / 词法 / 检索 / 元数据）
-- 用法：sqlite3 <索引.db> < schema.sql；由 初始化.py --restore 从 data.sql 灌数据
-- 设计：SSOT——业务语义只在 concept，词法映射只在 alias，物理字段只存技术属性
--       FTS5 只做召回，语义靠 alias→concept 显式映射；数据契约由 meta 校验和守护

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- ============ L0 物理层：只存技术属性，不存业务语义 ============
CREATE TABLE IF NOT EXISTS systems(
  id    TEXT PRIMARY KEY,
  name  TEXT NOT NULL,
  login TEXT,
  base  TEXT
);

CREATE TABLE IF NOT EXISTS doc(
  id         TEXT PRIMARY KEY,
  system     TEXT REFERENCES systems(id),
  board      TEXT NOT NULL,
  name       TEXT NOT NULL,
  permission TEXT,
  url        TEXT,
  md         TEXT NOT NULL,
  exe        TEXT NOT NULL,
  doc_hash   TEXT,
  exe_hash   TEXT
);

CREATE TABLE IF NOT EXISTS card(
  doc    TEXT REFERENCES doc(id) ON DELETE CASCADE,
  action TEXT NOT NULL,
  name   TEXT,
  PRIMARY KEY(doc, action)
);

-- 物理字段：name_en 是技术 key；中文规范名移到 concept；dynamic_spec 承接原 dyn
CREATE TABLE IF NOT EXISTS field(
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  doc          TEXT REFERENCES doc(id) ON DELETE CASCADE,
  action       TEXT,
  name_en      TEXT NOT NULL,
  fd_id        TEXT,
  fd_type      TEXT,
  role         TEXT,
  aggr         TEXT,
  src          TEXT,
  kind         TEXT DEFAULT 'response',
  key_stable   INTEGER DEFAULT 1,
  deprecated   INTEGER DEFAULT 0,
  confidence   TEXT,
  locked       INTEGER DEFAULT 0,
  dynamic_spec TEXT
);
-- 不设 UNIQUE(doc,action,name_en)：实测存在 4 组同名不同 fd_id 的合法重复字段
CREATE INDEX IF NOT EXISTS ix_field_doc   ON field(doc, action);
CREATE INDEX IF NOT EXISTS ix_field_fd    ON field(fd_id);
CREATE INDEX IF NOT EXISTS ix_field_en    ON field(name_en);
CREATE INDEX IF NOT EXISTS ix_field_src   ON field(src);

-- 标识符字典：meaning 不再复制中文名，改指向 concept
CREATE TABLE IF NOT EXISTS identifier(
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  system     TEXT NOT NULL,
  doc        TEXT NOT NULL,
  name       TEXT NOT NULL,
  kind       TEXT NOT NULL,      -- request_param / response_field / card_id / field_id / auth_token / enum
  concept_id TEXT REFERENCES concept(id),
  example    TEXT,
  UNIQUE(system, doc, name, kind)
);
CREATE INDEX IF NOT EXISTS ix_identifier_name ON identifier(name);
CREATE INDEX IF NOT EXISTS ix_identifier_sys  ON identifier(system, doc);

-- ============ L1 概念层：业务语义一等实体 ============
CREATE TABLE IF NOT EXISTS concept(
  id             TEXT PRIMARY KEY,   -- c_ 前缀稳定 ID
  canonical_name TEXT NOT NULL,      -- 中文规范名（name_zh!=name_en 用 name_zh；否则用 name_en 自身）
  definition     TEXT,               -- 业务定义（预留，从契约正文抽取）
  formula        TEXT,               -- 计算公式（预留）
  domain         TEXT,               -- 业务域（板块归属，预留）
  status         TEXT DEFAULT 'active'
);
CREATE INDEX IF NOT EXISTS ix_concept_name ON concept(canonical_name);

-- 字段→概念映射：全量覆盖（每个 field 至少一个 concept），可多对一（同名归一）
CREATE TABLE IF NOT EXISTS field_concept(
  field_id    INTEGER REFERENCES field(id) ON DELETE CASCADE,
  concept_id  TEXT REFERENCES concept(id),
  mapping_type TEXT DEFAULT 'auto',   -- manual(原 name_zh 人工确认) / auto(中英同名归一)
  confidence  TEXT,
  locked      INTEGER DEFAULT 0,
  PRIMARY KEY(field_id, concept_id)
);
CREATE INDEX IF NOT EXISTS ix_fc_concept ON field_concept(concept_id);

-- 概念层级边（SKOS broader/narrower）：上位业务概念 → 下位字段概念。
-- 多值有向无环；只存直接边，传递闭包查询时算（WITH RECURSIVE）。
-- 替代"把业务术语硬塞成字段别名"的错配：术语作为概念一等公民，靠层级边咬合字段。
CREATE TABLE IF NOT EXISTS concept_link(
  parent_id   TEXT NOT NULL REFERENCES concept(id) ON DELETE CASCADE,  -- broader 上位
  child_id    TEXT NOT NULL REFERENCES concept(id) ON DELETE CASCADE,  -- narrower 下位
  source      TEXT NOT NULL DEFAULT 'auto',   -- auto(规范名包含推导) / manual(人工确认)
  PRIMARY KEY(parent_id, child_id)
);
CREATE INDEX IF NOT EXISTS ix_cl_child ON concept_link(child_id);

-- ============ L2 词法层：所有别名归一，多对一 ============
CREATE TABLE IF NOT EXISTS alias(
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  text        TEXT NOT NULL,
  type        TEXT NOT NULL,    -- canonical / synonym / abbr / translation / keyword / whole / root / expand
  locale      TEXT DEFAULT 'zh',
  target_type TEXT NOT NULL,    -- concept / field / doc / term（term=纯词法词项，供 whole/root/expand 词典）
  target_id   TEXT NOT NULL,
  UNIQUE(text, type, target_type, target_id)
);
CREATE INDEX IF NOT EXISTS ix_alias_text   ON alias(text);
CREATE INDEX IF NOT EXISTS ix_alias_target ON alias(target_type, target_id);

-- 停用词单独配置（原 words.stop）：不指向实体，检索时过滤
CREATE TABLE IF NOT EXISTS stopword(
  word TEXT PRIMARY KEY
);

-- ============ L3 检索层：FTS5 external content + 官方触发器 ============
-- 中文短词（1-2字）不走 FTS5（实测 unicode61/trigram 均召回 0），走 alias 精确 + LIKE 兜底
CREATE VIRTUAL TABLE IF NOT EXISTS fts_concept USING fts5(
  canonical_name, definition, formula,
  content='concept', content_rowid='rowid'
);
CREATE TRIGGER IF NOT EXISTS concept_ai AFTER INSERT ON concept BEGIN
  INSERT INTO fts_concept(rowid, canonical_name, definition, formula)
  VALUES(new.rowid, new.canonical_name, new.definition, new.formula);
END;
CREATE TRIGGER IF NOT EXISTS concept_ad AFTER DELETE ON concept BEGIN
  INSERT INTO fts_concept(fts_concept, rowid, canonical_name, definition, formula)
  VALUES('delete', old.rowid, old.canonical_name, old.definition, old.formula);
END;
CREATE TRIGGER IF NOT EXISTS concept_au AFTER UPDATE ON concept BEGIN
  INSERT INTO fts_concept(fts_concept, rowid, canonical_name, definition, formula)
  VALUES('delete', old.rowid, old.canonical_name, old.definition, old.formula);
  INSERT INTO fts_concept(rowid, canonical_name, definition, formula)
  VALUES(new.rowid, new.canonical_name, new.definition, new.formula);
END;

-- ============ L4 元数据层：真实校验，漂移即报错 ============
CREATE TABLE IF NOT EXISTS meta(
  k TEXT PRIMARY KEY,
  v TEXT
);
-- k: schema_version / data_checksum / generated_at / counts / build_tool_version
-- data_checksum = 规范化数据行拼接后的 sha256，自检.py 重算比对，发现手工改库
