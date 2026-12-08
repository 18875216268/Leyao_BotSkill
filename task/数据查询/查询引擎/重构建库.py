# -*- coding: utf-8 -*-
"""v2.0 数据层重构：从 索引源.json（权威源）重建五层新库 + data.sql。

一次性迁移工具。旧库结构（docs/cards/fields/words/id_types + 8 处碎片语义）
→ 新结构（doc/field/identifier + concept/field_concept + alias/stopword + fts + meta）。

原则：
- 不迁旧库的坏结构，从权威源 索引源.json 重建（它比 .db 多 3 个活动提报文档）。
- 全量概念覆盖：每个 field 都绑定 concept；同名按规范名归一（多对一），不建 2320 个重复实体。
- 沉睡词表接线：words 六类 → alias/stopword，whole/root/expand 终于有消费者。
- dyn → field.dynamic_spec 列保留能力（值当前全空，列结构在）。
- meta.data_checksum：规范化数据行 sha256，供 自检.py 重算验真。

用法：
  python -S 重构建库.py --build       # 索引源.json → 用户区 索引.db（v2.0）
  python -S 重构建库.py --dump        # 新 .db → 数据区/data.sql
  python -S 重构建库.py --verify      # 校验新库完整性 + 行数守恒 + checksum
"""
import argparse
import hashlib
import importlib.util as _iu
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
_s = _iu.spec_from_file_location("yb_base", Path(__file__).resolve().parent / "基础.py")
P = _iu.module_from_spec(_s); _s.loader.exec_module(P)
out = P.out
P.ensure_dirs()

SCHEMA_VERSION = "2.1"
ROOT = Path(__file__).resolve().parents[1] / "契约"
TERMS = P.DATA / "术语源.json"   # 业务名词解释与中英对照的唯一权威源（只含已有板块）


def load_terms():
    """业务术语源：定义写 concept.definition，英文/标识写 alias(translation)。

    缺失时返回空列表，保持旧库可重建——术语是增量语义，不是建库前置条件。
    """
    if not TERMS.exists():
        return []
    try:
        d = json.loads(TERMS.read_text(encoding="utf-8"))
        return [t for t in d.get("terms", []) if t.get("zh")]
    except Exception:
        return []


def _sql_lit(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def _norm_concept(name):
    """概念归一键：去空白/全角空格/大小写，保留中文与业务符号。"""
    return re.sub(r"[\s\u3000]+", "", str(name or "")).lower()


def build():
    idx_path = P.RUNTIME / "索引源.json"
    if not idx_path.exists():
        return out({"ok": False, "error": "INDEX_JSON_MISSING", "path": str(idx_path)}, 2)
    idx = json.loads(idx_path.read_text(encoding="utf-8"))

    # 从现有库（只读）抢救标识符含义与 dyn。兼容两种源：
    #   - 旧 v1 库：id_types.meaning / fields.dyn
    #   - 已迁移的 v2 库（重复 --import）：identifier + concept / field.dynamic_spec
    old_id_types, old_dyn = [], {}
    if P.DB.exists():
        try:
            oc = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
            oc.row_factory = sqlite3.Row
            tables = {r[0] for r in oc.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "id_types" in tables:
                old_id_types = [dict(system=r["system"], doc=r["doc"], name=r["name"],
                                     kind=r["kind"], meaning=r["meaning"], example=r["example"])
                                for r in oc.execute(
                                    "SELECT system,doc,name,kind,meaning,example FROM id_types")]
            elif "identifier" in tables:
                # 幂等：从已迁移库自举标识符（meaning 反查 concept）
                old_id_types = [dict(system=r["system"], doc=r["doc"], name=r["name"],
                                     kind=r["kind"], meaning=(r["meaning"] or ""), example=r["example"])
                                for r in oc.execute(
                                    "SELECT i.system,i.doc,i.name,i.kind,i.example,"
                                    "co.canonical_name AS meaning FROM identifier i "
                                    "LEFT JOIN concept co ON co.id=i.concept_id")]
            if "fields" in tables:
                old_dyn = {(r["doc"], r["name_en"]): r["dyn"] for r in oc.execute(
                    "SELECT doc,name_en,dyn FROM fields WHERE dyn IS NOT NULL AND dyn!=''")}
            elif "field" in tables:
                old_dyn = {(r["doc"], r["name_en"]): r["dynamic_spec"] for r in oc.execute(
                    "SELECT doc,name_en,dynamic_spec FROM field "
                    "WHERE dynamic_spec IS NOT NULL AND dynamic_spec!=''")}
            oc.close()
        except Exception:
            pass

    systems = idx.get("systems", [])
    docs = idx.get("docs", [])
    cards = idx.get("cards", [])
    fields = idx.get("fields", [])
    words = idx.get("words", [])

    # ---- 目标库：全新 schema ----
    db_new = P.RUNTIME / "索引.db.new"
    if db_new.exists():
        db_new.unlink()
    con = sqlite3.connect(str(db_new))
    con.executescript(P.SCHEMA.read_text(encoding="utf-8"))

    # L0 systems / doc / card
    con.executemany("INSERT OR REPLACE INTO systems(id,name,login,base) VALUES(?,?,?,?)",
                    [(s["id"], s["name"], s.get("login", ""), s.get("base", "")) for s in systems])
    con.executemany("INSERT OR REPLACE INTO doc(id,system,board,name,permission,url,md,exe,doc_hash,exe_hash) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?)",
                    [(d["id"], d["system"], d["board"], d["name"], d.get("permission", ""),
                      d.get("url", ""), d["md"], d["exe"], d.get("doc_hash", ""), d.get("exe_hash", ""))
                     for d in docs])
    con.executemany("INSERT OR REPLACE INTO card(doc,action,name) VALUES(?,?,?)",
                    [(c["doc"], c["action"], c.get("name", "")) for c in cards])

    # L0 field + 收集概念候选（全量覆盖）
    field_rows = []
    for i, f in enumerate(fields, 1):
        dyn = f.get("dyn") or old_dyn.get((f["doc"], f.get("name_en", "")), None)
        field_rows.append((
            f["doc"], f.get("action", ""), f.get("name_en", ""), f.get("fd_id", ""),
            f.get("fd_type", ""), f.get("role", ""), f.get("aggr", ""), f.get("src", ""),
            f.get("kind", "response"), int(bool(f.get("key_stable", True))),
            int(bool(f.get("deprecated", False))), f.get("confidence", ""),
            int(bool(f.get("locked", False))), dyn))
    con.executemany("INSERT INTO field(doc,action,name_en,fd_id,fd_type,role,aggr,src,kind,"
                    "key_stable,deprecated,confidence,locked,dynamic_spec) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", field_rows)
    # 取回 field id（按插入顺序）
    fid_list = [r[0] for r in con.execute("SELECT id FROM field ORDER BY id")]

    # L1 concept：按规范名归一（全量字段都绑定，同名多对一）
    # canonical 取 name_zh（若 != name_en），否则取 name_en 自身（覆盖中英同名字段）
    concept_map = {}   # norm_name -> concept_id
    concept_rows = []  # (id, canonical_name, definition, formula, domain, status)
    field_concept_rows = []  # (field_id, concept_id, mapping_type, confidence, locked)
    for fid, f in zip(fid_list, fields):
        zh, en = str(f.get("name_zh") or ""), str(f.get("name_en") or "")
        manual = bool(zh and zh != en)   # 有真实中文名 = 人工确认
        canonical = zh if manual else (en or zh)
        key = _norm_concept(canonical)
        if not key:
            key = "__empty__"  # 兜底，避免空规范名
        if key not in concept_map:
            cid = "c_%04d" % (len(concept_map) + 1)
            concept_map[key] = cid
            concept_rows.append((cid, canonical, "", "", f.get("board", ""), "active"))
        cid = concept_map[key]
        field_concept_rows.append((fid, cid, "manual" if manual else "auto",
                                   f.get("confidence", ""), int(bool(f.get("locked", False)))))
    # L1b 业务术语概念（方案A 榫卯层级）：words.field_alias 的键本就是业务概念，
    # 不是字段别名。此前硬塞进 concept_map 导致 23/25 键 __unbound__。
    # 现在让术语成为 concept 一等公民，靠 concept_link 层级边咬合下位字段概念。
    biz_rows = []          # (id, canonical_name, definition, formula, domain, status)
    biz_id_by_key = {}     # norm(词表键) -> 业务概念 id
    link_rows = []         # (parent_id, child_id, source)
    for kind, k, v in words:
        if kind != "field_alias":
            continue
        key = _norm_concept(k)
        if not key:
            continue
        # 复用已有字段概念（键恰好等于字段规范名，11 条），否则新建稳定 ID 业务概念（14 条）。
        # canonical_name 必须精确等于词表键 k（含空格原样，如"联系 人"），
        # 否则 load_words_from_db 反推漂移，词表无法闭合。
        if key in concept_map:
            bid = concept_map[key]
        elif key in biz_id_by_key:
            bid = biz_id_by_key[key]
        else:
            bid = "c_biz_" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]
            biz_id_by_key[key] = bid
            biz_rows.append((bid, str(k), "", "", "", "active"))
        # 层级边：字段概念的规范名包含该业务术语 → 该字段概念 narrower 于术语概念。
        # 只连真实字段概念（concept_rows 里 c_ 开头的），不连业务概念自身，避免自环。
        for cid, cname, *_ in concept_rows:
            if cid == bid:
                continue
            if k and k in str(cname):
                link_rows.append((bid, cid, "auto"))
    # L1c 业务术语概念（术语源.json 唯一权威）
    # 定义写 concept.definition（FTS5 definition 列随之可检索）；
    # 同名概念复用、不重复建实体；稳定 ID c_term_<sha1>，重跑幂等。
    terms = load_terms()
    term_by_key = {_norm_concept(t["zh"]): t for t in terms}
    term_rows = []
    term_id_by_key = {}
    for key, t in term_by_key.items():
        cid = concept_map.get(key) or biz_id_by_key.get(key) or term_id_by_key.get(key)
        if cid is None:
            cid = "c_term_" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]
            term_id_by_key[key] = cid
            term_rows.append((cid, str(t["zh"]), str(t.get("definition") or ""), "",
                              "、".join(t.get("board") or []), "active"))
    # 已有 concept（字段概念 / 词表业务概念）命中术语时只补 definition/domain，
    # 不改 canonical_name、不覆盖已有定义；三组统一回填，避免 c_biz 同名术语漏写。
    all_rows = concept_rows + biz_rows + term_rows
    for i, row in enumerate(all_rows):
        tm = term_by_key.get(_norm_concept(row[1]))
        if tm and not row[2]:
            all_rows[i] = (row[0], row[1], str(tm.get("definition") or ""), row[3],
                           row[4] or "、".join(tm.get("board") or []), row[5])
    con.executemany("INSERT INTO concept(id,canonical_name,definition,formula,domain,status) "
                    "VALUES(?,?,?,?,?,?)", all_rows)

    # 术语层级：术语概念为上位，规范名包含该术语名的字段概念为下位（沿用 L1b 判据）
    for key, t in term_by_key.items():
        pid = concept_map.get(key) or term_id_by_key.get(key) or biz_id_by_key.get(key)
        if not pid or not t.get("zh"):
            continue
        for cid, cname, *_ in concept_rows:
            if cid != pid and t["zh"] in str(cname):
                link_rows.append((pid, cid, "auto"))
    con.executemany("INSERT OR IGNORE INTO concept_link(parent_id,child_id,source) VALUES(?,?,?)", link_rows)
    con.executemany("INSERT INTO field_concept(field_id,concept_id,mapping_type,confidence,locked) "
                    "VALUES(?,?,?,?,?)", field_concept_rows)

    # L2 alias：词法层，多对一归一
    alias_rows = []
    seen = set()
    def add_alias(text, typ, ttype, tid, locale="zh"):
        text = str(text or "").strip()
        if not text:
            return
        k = (text, typ, ttype, tid, locale)
        if k in seen:
            return
        seen.add(k)
        alias_rows.append((text, typ, locale, ttype, str(tid)))

    # ① 每个概念：canonical_name 作为 canonical 别名；field name_en 作为 translation（若不同于规范名）
    for key, cid in concept_map.items():
        cname = next((r[1] for r in concept_rows if r[0] == cid), "")
        add_alias(cname, "canonical", "concept", cid)
    for fid, f in zip(fid_list, fields):
        cid = next((r[1] for r in field_concept_rows if r[0] == fid), None)
        if cid:
            en = str(f.get("name_en") or "")
            if en:
                add_alias(en, "translation", "concept", cid)
            for a in (f.get("aliases") or []):
                add_alias(a, "synonym", "concept", cid)

    # ② words 六类接线
    doc_by_name = {d["name"]: d["id"] for d in docs}
    # doc_kw 的 k 是文档 stem（如 bi_a2Ultra_出库统计），从 md 路径解析 stem 建索引
    doc_by_stem = {Path(d.get("md", "")).stem: d["id"] for d in docs}
    for kind, k, v in words:
        if kind == "stop":
            continue
        if kind == "doc_kw":
            # k = 文档 stem / 文档名 / doc_id，v = JSON 关键词数组 → 指向 doc
            # 匹配不上任何真实 doc 的陈旧键：跳过，绝不写空 target（避免反推时空键桶循环放大）
            doc_ids = {d["id"] for d in docs}
            did = (doc_by_stem.get(k) or doc_by_name.get(k) or
                   (k if k.startswith("d_") and k in doc_ids else ""))
            if not did:
                continue
            vals = _parse_list(v)
            for kw in vals:
                add_alias(kw, "keyword", "doc", did)
        elif kind == "field_alias":
            # k = 业务术语规范名，v = 别名数组 → 指向概念（字段概念复用 or 新建业务概念）。
            # 修复原缺陷：键命中不了 concept_map 时写 __unbound__，导致 94 条别名名义存在实际失效。
            key = _norm_concept(k)
            cid = concept_map.get(key) or biz_id_by_key.get(key)
            for a in _parse_list(v):
                if cid:
                    add_alias(a, "synonym", "concept", cid)
                else:
                    add_alias(a, "synonym", "concept", "__unbound__")
        elif kind in ("whole", "root", "expand"):
            # 词表是纯词法资产：target_type='term'，不指向 concept，避免造出 field_count=0 的
            # 孤儿概念命中。它服务「英文词根→中文译名」的词典查询，由 --term 入口使用。
            if kind == "expand":
                for a in _parse_list(v):
                    add_alias(a, "synonym", "term", k)
            else:
                cn = str(v or "")
                if cn:
                    add_alias(k, kind, "term", cn)          # 词根 → 中文译名
                    add_alias(cn, "translation", "term", k)  # 中文 → 词根
            # 若能匹配到真实 concept，则额外挂一条 synonym 供概念检索使用
            cid = concept_map.get(_norm_concept(k)) or concept_map.get(_norm_concept(v))
            if cid:
                add_alias(k, "synonym", "concept", cid)
    # ③ 业务术语的中英对照：英文译名 + 源码标识/契约字段都作为 translation 别名，
    #    检索层 alias 精确匹配不区分 type，因此英文输入能直接命中中文概念。
    for t in terms:
        key = _norm_concept(t["zh"])
        cid = concept_map.get(key) or biz_id_by_key.get(key) or term_id_by_key.get(key)
        if not cid:
            continue
        add_alias(t["zh"], "canonical", "concept", cid)
        for en in (t.get("en"), t.get("ident")):
            en = str(en or "").strip()
            if not en or en.lower() == str(t["zh"]).lower():
                continue
            add_alias(en, "translation", "concept", cid, locale="en")
    con.executemany("INSERT OR IGNORE INTO alias(text,type,locale,target_type,target_id) "
                    "VALUES(?,?,?,?,?)", alias_rows)
    # 停用词
    stops = [(str(k),) for kind, k, v in words if kind == "stop"]
    con.executemany("INSERT OR IGNORE INTO stopword(word) VALUES(?)", stops)

    # L0 identifier：meaning 改指向 concept
    ident_rows = []
    for it in old_id_types:
        meaning = str(it.get("meaning") or "")
        cid = concept_map.get(_norm_concept(meaning)) if meaning else None
        ident_rows.append((it.get("system", ""), it.get("doc", ""), it["name"], it["kind"],
                           cid, str(it.get("example") or "")))
    con.executemany("INSERT OR IGNORE INTO identifier(system,doc,name,kind,concept_id,example) "
                    "VALUES(?,?,?,?,?,?)", ident_rows)

    # L4 meta：版本号 + 校验和 + 计数
    cnt = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
           for t in ("systems", "doc", "card", "field", "concept", "field_concept",
                     "concept_link", "alias", "stopword", "identifier", "fts_concept")}
    checksum = _compute_checksum(con)
    meta = [("schema_version", SCHEMA_VERSION),
            ("data_checksum", checksum),
            ("generated_at", time.strftime("%Y-%m-%dT%H:%M:%S+08:00")),
            ("counts", json.dumps(cnt, ensure_ascii=False)),
            ("build_tool_version", "重构建库.py/2.0")]
    con.executemany("INSERT OR REPLACE INTO meta(k,v) VALUES(?,?)", meta)
    con.commit()

    # 校验 FTS 一致性（触发器是否生效）
    fts_ok = con.execute("SELECT count(*) FROM fts_concept").fetchone()[0] == cnt["concept"]
    con.close()

    # 原子替换：旧库先备份到 backup/，再 .new → 索引.db
    # Windows 上直接 unlink 会因残留句柄失败；用 os.replace 原子覆盖（同盘）
    import shutil, os
    if P.DB.exists():
        bak = P.BACKUP / f"索引-v1-{time.strftime('%Y%m%d-%H%M%S')}.db"
        shutil.copy(P.DB, bak)
    os.replace(db_new, P.DB)   # 原子覆盖，不 unlink，规避 Windows 句柄占用
    # 清理旧 WAL/SHM（若存在），避免与新库模式冲突
    for suf in ("-wal", "-shm"):
        side = Path(str(P.DB) + suf)
        if side.exists():
            try:
                side.unlink()
            except Exception:
                pass
    return out({"ok": True, "action": "build", "schema_version": SCHEMA_VERSION,
                "counts": cnt, "checksum": checksum, "fts_trigger_ok": fts_ok,
                "db": str(P.DB), "bytes": P.DB.stat().st_size})


def _parse_list(v):
    if isinstance(v, list):
        return [str(x) for x in v if x]
    try:
        d = json.loads(str(v))
        return [str(x) for x in d] if isinstance(d, list) else [str(v)]
    except Exception:
        return [str(v)] if v else []


def _compute_checksum(con):
    """规范化数据行拼接 sha256：只取语义表，排序稳定，检测手工改库。"""
    h = hashlib.sha256()
    for tbl, cols in [
        ("doc", "id,system,board,name,doc_hash,exe_hash"),
        ("field", "doc,action,name_en,fd_id,fd_type,role,src,kind"),
        ("concept", "id,canonical_name,definition,domain"),
        ("field_concept", "field_id,concept_id,mapping_type"),
        ("concept_link", "parent_id,child_id,source"),
        ("alias", "text,type,target_type,target_id"),
    ]:
        for row in con.execute(f"SELECT {cols} FROM {tbl} ORDER BY {cols}"):
            h.update(("|".join("" if x is None else str(x) for x in row) + "\n").encode("utf-8"))
    return "sha256:" + h.hexdigest()


def dump():
    """新 .db → 数据区/data.sql（不含 fts 虚拟表，它由触发器自动重建）。"""
    if not P.DB.exists():
        return out({"ok": False, "error": "DB_MISSING"}, 2)
    con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
    # 插入顺序：被引用表在前（concept 先于 identifier/field_concept，doc 先于 field/card）
    INSERT_ORDER = ["systems", "doc", "card", "concept", "field",
                    "field_concept", "concept_link", "identifier", "alias", "stopword", "meta"]
    lines = ["-- 数据快照 v2.0（由 重构建库.py --dump 生成；fts_concept 由触发器自动重建）",
             f"-- generated_at: {time.strftime('%Y-%m-%dT%H:%M:%S+08:00')}", "BEGIN;"]
    stats = {}
    for t in INSERT_ORDER:
        cur = con.execute(f"SELECT * FROM {t}")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        stats[t] = len(rows)
        lines.append(f"DELETE FROM {t};")
        for r in rows:
            lines.append(f"INSERT INTO {t}({','.join(cols)}) VALUES({','.join(_sql_lit(v) for v in r)});")
    con.close()
    lines += ["COMMIT;", ""]
    P.DUMP.write_text("\n".join(lines), encoding="utf-8")
    return out({"ok": True, "action": "dump", "file": str(P.DUMP),
                "bytes": P.DUMP.stat().st_size, "rows": stats})


def verify():
    if not P.DB.exists():
        return out({"ok": False, "error": "DB_MISSING"}, 2)
    con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
    meta = dict(con.execute("SELECT k,v FROM meta"))
    cnt = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
           for t in ("systems", "doc", "card", "field", "concept", "field_concept",
                     "concept_link", "alias", "stopword", "identifier", "fts_concept")}
    real_checksum = _compute_checksum(con)
    fts_ok = cnt["fts_concept"] == cnt["concept"]
    cov = con.execute("SELECT count(*) FROM field f WHERE NOT EXISTS "
                      "(SELECT 1 FROM field_concept fc WHERE fc.field_id=f.id)").fetchone()[0]
    orphan_link = con.execute(
        "SELECT count(*) FROM concept_link l WHERE "
        "NOT EXISTS(SELECT 1 FROM concept p WHERE p.id=l.parent_id) OR "
        "NOT EXISTS(SELECT 1 FROM concept c WHERE c.id=l.child_id)").fetchone()[0]
    unbound = con.execute(
        "SELECT count(*) FROM alias WHERE target_type='concept' AND target_id='__unbound__'"
    ).fetchone()[0]
    defined = con.execute("SELECT count(*) FROM concept WHERE definition!=''").fetchone()[0]
    term_total = len(load_terms())
    con.close()
    checks = {
        "schema_version": meta.get("schema_version") == SCHEMA_VERSION,
        "checksum": meta.get("data_checksum") == real_checksum,
        "fts_sync": fts_ok,
        "full_concept_coverage": cov == 0,
        "link_no_orphan": orphan_link == 0,
        "no_unbound_alias": unbound == 0,
        "docs_ge_46": cnt["doc"] >= 46,
        "fields_2320": cnt["field"] == 2320,
        "terms_defined": defined >= term_total if term_total else True,
    }
    return out({"ok": all(checks.values()), "checks": checks, "counts": cnt,
                "uncovered_fields": cov, "meta_checksum": meta.get("data_checksum"),
                "real_checksum": real_checksum})


def main(argv=None):
    ap = argparse.ArgumentParser(description="v2.0 数据层重构建库")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args(argv)
    if a.build:
        return build()
    if a.dump:
        return dump()
    if a.verify:
        return verify()
    return out({"ok": False, "error": "NO_ACTION", "hint": "--build | --dump | --verify"}, 2)


if __name__ == "__main__":
    raise SystemExit(main())
