# -*- coding: utf-8 -*-
"""统一检索入口（v2.0）：alias 精确 → FTS5 长词召回 → LIKE 短词兜底。

设计（对应数据层设计稿 §6）：
- FTS5 只做长词召回；中文短词（1-2字）实测 FTS5 召回 0，走 alias 精确 + LIKE。
- 业务语义靠 alias→concept 显式映射，不由 BM25 猜测。
- FTS5 查询串转义：含 < > ( ) " * : 等特殊字符时用双引号包裹（实测裸 MATCH 会语法错误）。
- 停用词过滤：命中 stopword 的词不参与召回。

供 字段库.py 与 agent 共用：
  from 检索 import search
  r = search(con, "出库金额")   # con = 只读 sqlite3 连接
输出：{hits:[{concept_id, canonical_name, definition, en, via, field_ids, docs, executors}], via_counts, ...}
definition/en 让 agent 一次拿到名词定义与英文标识，无需翻文档或二次查询。

CLI：
  python -S 检索.py "出库金额" --limit 10
  python -S 检索.py "成本" --json
"""
import argparse
import importlib.util as _iu
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
_s = _iu.spec_from_file_location("yb_base", Path(__file__).resolve().parent / "基础.py")
P = _iu.module_from_spec(_s); _s.loader.exec_module(P)
out = P.out


def _fts_escape(q):
    """FTS5 查询串转义：去特殊字符，整词用双引号包裹，避免 < > ( ) 等语法错误。"""
    cleaned = re.sub(r'["*():<>\-\[\]{}^]', ' ', str(q or "")).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned:
        return None
    # 多词用 AND 连接，每词双引号包裹（短语匹配）
    return " AND ".join('"%s"' % w for w in cleaned.split())


def _stopwords(con):
    try:
        return {r[0] for r in con.execute("SELECT word FROM stopword")}
    except Exception:
        return set()


def _descendants(con, cid, max_depth=6):
    """沿 concept_link 求下位传递闭包（SKOS narrowerTransitive，查询时算不物化）。

    W3C SKOS Reference：broader/narrower 只断言直接关系，transitive closure 供
    query expansion 提升召回——正是此函数用途。
    防环双层：CTE 内 UNION 按 (id,depth) 去重截断展开路径，外层 SELECT DISTINCT id
    保证按概念 ID 严格唯一（即使环导致同一 id 出现在不同 depth）；max_depth 兜底。
    命中末端字段概念时返回空，行为与无层级时完全一致。
    """
    try:
        rows = con.execute(
            "WITH RECURSIVE sub(id, depth) AS ("
            "  SELECT child_id, 1 FROM concept_link WHERE parent_id=?"
            "  UNION"
            "  SELECT l.child_id, s.depth+1 FROM concept_link l JOIN sub s ON l.parent_id=s.id"
            "  WHERE s.depth < ?"
            ") SELECT DISTINCT id FROM sub", (cid, max_depth)).fetchall()
        return [r[0] for r in rows]
    except Exception:
        return []


def search(con, query, limit=10):
    """三级检索：alias 精确 → FTS5 → LIKE；返回合并去重的 concept 命中。"""
    q = str(query or "").strip()
    if not q:
        return {"ok": False, "error": "EMPTY_QUERY", "hits": []}
    stops = _stopwords(con)
    hits = {}   # concept_id -> {concept_id, canonical_name, via:set, score}

    def put(cid, name, via, score):
        if not cid:
            return
        h = hits.setdefault(cid, {"concept_id": cid, "canonical_name": name,
                                  "via": set(), "score": 0})
        h["via"].add(via)
        h["score"] += score

    # ① alias 精确匹配（最快最准，覆盖中文短词与业务别名）
    # 大小写兜底：英文标识需精确写法才命中（实测 paytime/PAYTIME 全 0），
    # 用 lower() 归一化补召回；精确匹配仍由下列查询优先命中，不降原收益。
    try:
        for r in con.execute(
                "SELECT a.text, a.target_type, a.target_id, c.canonical_name, "
                "CASE WHEN lower(a.text)=lower(?) AND a.text<>? THEN 1 ELSE 0 END AS ci "
                "FROM alias a LEFT JOIN concept c ON c.id=a.target_id "
                "WHERE a.text=? OR lower(a.text)=lower(?)", (q, q, q, q)):
            text, ttype, tid, cname, ci = r
            score = 85 if ci else 100   # 大小写兜底命中降权，精确写法仍为 100
            if ttype == "concept" and tid and tid != "__unbound__":
                put(tid, cname or text, "alias", score)
            elif ttype == "field":
                # field 目标：反查其 concept
                for cr in con.execute(
                        "SELECT fc.concept_id, c.canonical_name FROM field_concept fc "
                        "JOIN concept c ON c.id=fc.concept_id WHERE fc.field_id=?", (tid,)):
                    put(cr[0], cr[1], "alias_field", score - 10)
    except Exception:
        pass

    # ② FTS5 长词召回（含转义）
    ftsq = _fts_escape(q)
    if ftsq and q not in stops and len(q) >= 3:
        try:
            for r in con.execute(
                    "SELECT c.id, c.canonical_name, bm25(fts_concept) AS score "
                    "FROM fts_concept JOIN concept c ON c.rowid=fts_concept.rowid "
                    "WHERE fts_concept MATCH ? ORDER BY score LIMIT ?", (ftsq, limit * 2)):
                put(r[0], r[1], "fts", max(1, 60 - int(r[2] * 10)))
        except Exception:
            pass

    # ③ LIKE 兜底（短中文/1-2字，FTS5 无效场景）
    if q not in stops:
        kw = "%" + re.sub(r"\s+", "", q) + "%"
        try:
            for r in con.execute(
                    "SELECT id, canonical_name FROM concept WHERE "
                    "REPLACE(REPLACE(canonical_name,' ',''),'　','') LIKE ? LIMIT ?",
                    (kw, limit * 2)):
                put(r[0], r[1], "like", 30)
        except Exception:
            pass

    # 组装结果：补 field_ids / docs / executors
    result = []
    for h in sorted(hits.values(), key=lambda x: -x["score"])[:limit]:
        cid = h["concept_id"]
        # 层级下钻：命中上位业务概念时，沿 concept_link 聚合所有下位字段概念。
        # 命中末端字段概念时 descendants 为空，查询退化为原行为（回归不变）。
        descendants = _descendants(con, cid)
        cids = [cid] + descendants
        ph = ",".join("?" * len(cids))
        frows = con.execute(
            "SELECT DISTINCT f.id, f.doc, d.exe, d.name AS doc_name, f.name_en, f.fd_id "
            "FROM field_concept fc JOIN field f ON f.id=fc.field_id "
            "LEFT JOIN doc d ON d.id=f.doc WHERE fc.concept_id IN (%s) "
            "ORDER BY f.doc, f.action" % ph, cids).fetchall()
        # 名词定义与英文标识：agent 查一次即可复述，不必翻文档或二次查询。
        crow = con.execute("SELECT definition FROM concept WHERE id=?", (cid,)).fetchone()
        definition = crow[0] if crow and crow[0] else ""
        en = [r[0] for r in con.execute(
            "SELECT text FROM alias WHERE target_type='concept' AND target_id=? "
            "AND locale='en' ORDER BY text", (cid,))]
        result.append({
            "concept_id": cid, "canonical_name": h["canonical_name"],
            "definition": definition, "en": en,
            "via": sorted(h["via"]), "score": h["score"],
            "descendant_count": len(descendants),
            "field_count": len(frows),
            "fields": [{"field_id": r[0], "doc": r[1], "doc_name": r[3],
                        "executor": r[2], "name_en": r[4], "fd_id": r[5]} for r in frows[:20]],
            "executors": sorted({r[2] for r in frows if r[2]}),
        })
    via_counts = {}
    for h in result:
        for v in h["via"]:
            via_counts[v] = via_counts.get(v, 0) + 1
    return {"ok": True, "query": q, "count": len(result), "hits": result,
            "via_counts": via_counts}


def term_lookup(con, term, limit=20):
    """词典查询：英文词根/全词 ↔ 中文译名（whole/root/expand 沉睡词表的专用消费者）。"""
    t = str(term or "").strip()
    rows = con.execute(
        "SELECT text, type, target_id FROM alias "
        "WHERE (text=? OR target_id=?) AND target_type='term' LIMIT ?",
        (t, t, limit)).fetchall()
    return {"ok": True, "term": t, "count": len(rows),
            "entries": [{"term": r[0], "type": r[1], "translation": r[2]} for r in rows]}


def main(argv=None):
    ap = argparse.ArgumentParser(description="统一检索（alias→FTS5→LIKE）")
    ap.add_argument("query")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--term", action="store_true", help="词典模式：词根↔中文译名")
    a = ap.parse_args(argv)
    if not P.DB.exists():
        return out({"ok": False, "error": "DB_MISSING"}, 2)
    con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
    con.row_factory = sqlite3.Row
    r = term_lookup(con, a.query, a.limit) if a.term else search(con, a.query, a.limit)
    con.close()
    print(json.dumps(r, ensure_ascii=False, indent=1 if a.json else None))
    return 0 if r.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
