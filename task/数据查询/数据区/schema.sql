-- 任务处理层数据 schema（唯一数据源）
-- 用法：sqlite3 <索引.db> < schema.sql
-- 重建后由 task/数据查询/查询引擎/初始化.py --restore 从 data.sql 灌数据

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- 元信息（schema_version / format / 生成时间）
CREATE TABLE IF NOT EXISTS meta(
  k TEXT PRIMARY KEY,
  v TEXT
);

-- 系统
CREATE TABLE IF NOT EXISTS systems(
  id        TEXT PRIMARY KEY,
  name      TEXT NOT NULL,
  login     TEXT,
  base      TEXT
);

-- 文档（路由单元）
CREATE TABLE IF NOT EXISTS docs(
  id         TEXT PRIMARY KEY,
  system     TEXT REFERENCES systems(id),
  board      TEXT NOT NULL,
  name       TEXT NOT NULL,
  permission TEXT,
  url        TEXT,
  md         TEXT NOT NULL,
  exe        TEXT NOT NULL,
  doc_hash   TEXT,
  exe_hash   TEXT,
  keywords   TEXT,
  summary    TEXT,
  search_text TEXT
);

-- 卡片 / 接口
CREATE TABLE IF NOT EXISTS cards(
  doc         TEXT REFERENCES docs(id) ON DELETE CASCADE,
  action      TEXT NOT NULL,
  name        TEXT,
  cd_id       TEXT,
  nfield      INTEGER DEFAULT 0,
  search_text TEXT,
  PRIMARY KEY(doc, action)
);

-- 字段
CREATE TABLE IF NOT EXISTS fields(
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  doc        TEXT REFERENCES docs(id) ON DELETE CASCADE,
  action     TEXT,
  name_zh    TEXT,
  name_en    TEXT,
  fd_id      TEXT,
  fd_type    TEXT,
  role       TEXT,
  aggr       TEXT,
  src        TEXT,
  key_stable INTEGER DEFAULT 1,
  kind       TEXT DEFAULT 'response',
  aliases    TEXT,
  translate  TEXT,
  confidence TEXT,
  locked     INTEGER DEFAULT 0,
  deprecated INTEGER DEFAULT 0,
  search_text TEXT,
  dyn        TEXT
);

-- 词汇（原 译名表 + 词表）
-- kind: whole | root | doc_kw | field_alias | expand | stop
CREATE TABLE IF NOT EXISTS words(
  kind TEXT NOT NULL,
  k    TEXT NOT NULL,
  v    TEXT,
  PRIMARY KEY(kind, k)
);



-- 索引
CREATE INDEX IF NOT EXISTS i_docs_sys  ON docs(system, board);
CREATE INDEX IF NOT EXISTS i_docs_name ON docs(name);
CREATE INDEX IF NOT EXISTS i_cards_doc ON cards(doc);
CREATE INDEX IF NOT EXISTS i_f_doc     ON fields(doc, action);
CREATE INDEX IF NOT EXISTS i_f_name    ON fields(name_zh);
CREATE INDEX IF NOT EXISTS i_f_en      ON fields(name_en);
CREATE INDEX IF NOT EXISTS i_f_fd      ON fields(fd_id);
CREATE INDEX IF NOT EXISTS i_f_src     ON fields(src);

-- 视图：字段全量（Agent 最常用）
CREATE VIEW IF NOT EXISTS v_field_full AS
  SELECT f.id, f.doc, d.system, d.board, d.name AS doc_name, d.exe AS executor,
         f.action, f.name_zh, f.name_en, f.fd_id, f.fd_type, f.role, f.aggr,
         f.src, f.key_stable, f.kind, f.aliases, f.translate, f.confidence,
         f.locked, f.search_text
  FROM fields f
  LEFT JOIN docs d ON d.id = f.doc
  WHERE f.deprecated = 0;

-- 视图：可筛选字段（能放进 filters[]）
CREATE VIEW IF NOT EXISTS v_filterable AS
  SELECT * FROM v_field_full
  WHERE src IN ('数据源', '数据源·未引用') AND kind != 'param';

-- 视图：文档概览（路由/巡检用）
CREATE VIEW IF NOT EXISTS v_doc_summary AS
  SELECT d.id, d.system, d.board, d.name, d.permission,
         (SELECT count(*) FROM cards c WHERE c.doc = d.id)      AS ncards,
         (SELECT count(*) FROM fields f WHERE f.doc = d.id AND f.deprecated = 0) AS nfields,
         d.md, d.exe
  FROM docs d;

-- 标识符字典：system + doc + name + kind 四列联合唯一（整行相同才去重，其余统统新增）
CREATE TABLE IF NOT EXISTS id_types (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  system    TEXT NOT NULL,
  doc       TEXT NOT NULL,
  name      TEXT NOT NULL,
  kind      TEXT NOT NULL,      -- request_param / response_field / card_id / field_id / auth_token / enum
  meaning   TEXT,
  example   TEXT,
  UNIQUE(system, doc, name, kind)
);
CREATE INDEX IF NOT EXISTS idx_idtypes_name ON id_types(name);
CREATE INDEX IF NOT EXISTS idx_idtypes_sys  ON id_types(system, doc);
