# -*- coding: utf-8 -*-
"""字段查询 v2.0（零依赖，读用户区 索引.db 五层新库）。

检索统一走 检索.py 的三级链路（alias 精确 → FTS5 → LIKE），语义靠 alias→concept。
保留所有既有参数，输出结构向后兼容（doc/action/field/name_en/field_id/src/filterable…）。

用法：
  python task/数据查询/查询引擎/字段库.py --search 含税金额
  python task/数据查询/查询引擎/字段库.py --search 欠钱 --system bi --filterable
  python task/数据查询/查询引擎/字段库.py --card card_01 --doc bi_b6
  python task/数据查询/查询引擎/字段库.py --doc bi_b6 --limit 50
  python task/数据查询/查询引擎/字段库.py --field-id rc4868e9a575e4e1790f3585
  python task/数据查询/查询引擎/字段库.py --id drugId               # 标识符字典
  python task/数据查询/查询引擎/字段库.py --term account             # 词根词典
  python task/数据查询/查询引擎/字段库.py --audit                    # 概念覆盖统计
  python task/数据查询/查询引擎/字段库.py --export-csv f.csv
  python task/数据查询/查询引擎/字段库.py --schema
"""
import argparse
import csv
import importlib.util as _iu
import json
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
_s = _iu.spec_from_file_location("yb_base", Path(__file__).resolve().parent / "基础.py")
P = _iu.module_from_spec(_s); _s.loader.exec_module(P)
P.ensure_dirs()
out = P.out
DB = P.DB

# 统一检索模块
_r = _iu.spec_from_file_location("yb_search", Path(__file__).resolve().parent / "检索.py")
S = _iu.module_from_spec(_r); _r.loader.exec_module(S)

SCHEMA_DOC = {
    "version": "2.1",
    "layers": {
        "L0物理": ["systems", "doc", "card", "field", "identifier"],
        "L1概念": ["concept", "field_concept", "concept_link (SKOS broader/narrower 层级)"],
        "L2词法": ["alias", "stopword"],
        "L3检索": ["fts_concept (FTS5 external content)"],
        "L4元信息": ["meta (schema_version/data_checksum/counts)"],
    },
    "tables": {
        "field": {"doc": "文档ID", "action": "动作名", "name_en": "英文key/技术名",
                  "fd_id": "字段ID", "fd_type": "类型", "role": "维度|指标", "aggr": "聚合",
                  "src": "来源", "kind": "字段类别", "key_stable": "ID是否稳定",
                  "confidence": "置信度", "locked": "人工锁定", "deprecated": "已废弃",
                  "dynamic_spec": "动态字段标记（承接原 dyn）"},
        "concept": {"id": "概念ID(c_)", "canonical_name": "中文规范名",
                    "definition": "业务定义", "formula": "计算公式", "domain": "业务域", "status": "状态"},
        "field_concept": {"field_id": "字段ID", "concept_id": "概念ID",
                          "mapping_type": "manual/auto", "confidence": "置信度", "locked": "人工锁定"},
        "concept_link": {"parent_id": "上位概念(broader)", "child_id": "下位概念(narrower)",
                         "source": "auto/manual", "_note": "多值DAG；只存直接边，传递闭包查询时算"},
        "alias": {"text": "别名文本", "type": "canonical/synonym/abbr/translation/keyword/whole/root/expand",
                  "locale": "语言", "target_type": "concept/field/doc/term", "target_id": "目标ID"},
    },
    "search_chain": "alias精确 → FTS5长词召回 → LIKE短词兜底；语义靠 alias→concept 显式映射，不由 BM25 猜测",
    "hint": "先 --search 找概念→字段；拿到 fd_id 构造 filters[]；src=卡片计算 的不能筛选",
}


def conn():
    if not DB.exists():
        return None
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
    c.row_factory = sqlite3.Row
    return c


def _concept_for_field(c, field_id):
    """字段的中文规范名：经 field_concept → concept（manual 优先）。"""
    if not field_id:
        return ""
    r = c.execute(
        "SELECT co.canonical_name FROM field_concept fc JOIN concept co ON co.id=fc.concept_id "
        "WHERE fc.field_id=? ORDER BY CASE fc.mapping_type WHEN 'manual' THEN 0 ELSE 1 END LIMIT 1",
        (field_id,)).fetchone()
    return r[0] if r else ""


def fmt_row(c, r):
    dyn = None
    if "dynamic_spec" in r.keys() and r["dynamic_spec"]:
        try:
            dyn = json.loads(r["dynamic_spec"])
        except Exception:
            dyn = None
    zh = _concept_for_field(c, r["id"])
    if dyn and dyn.get("kind") == "api_field" and dyn.get("pattern"):
        disp = dyn["pattern"] + "（动态档位，勿硬编码）"
    else:
        disp = zh or r["name_en"]
    return {
        "doc": r["doc"], "action": r["action"],
        "field": disp, "name_en": r["name_en"],
        "name_zh": zh,
        "field_id": r["fd_id"], "fd_type": r["fd_type"],
        "role": r["role"], "aggr": r["aggr"], "src": r["src"],
        "filterable": r["src"] in ("数据源", "数据源·未引用") and r["kind"] != "param",
        "key_stable": bool(r["key_stable"]),
        "dynamic_spec": dyn,
        "deprecated": bool(r["deprecated"]),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="字段查询 v2.0")
    ap.add_argument("--search", metavar="KW")
    ap.add_argument("--id", metavar="NAME", help="查标识符在各系统/板块的含义")
    ap.add_argument("--term", metavar="TERM", help="词根词典：英文↔中文译名")
    ap.add_argument("--card", metavar="ACTION")
    ap.add_argument("--doc", metavar="DOCID")
    ap.add_argument("--system", metavar="SYS")
    ap.add_argument("--field-id", metavar="FDID")
    ap.add_argument("--filterable", action="store_true")
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--schema", action="store_true")
    ap.add_argument("--export-csv", metavar="PATH")
    a = ap.parse_args(argv)

    if a.schema:
        return out({"ok": True, **SCHEMA_DOC})

    c = conn()
    if c is None:
        return out({"ok": False, "error": "DB_MISSING",
                    "hint": "先跑 python -S task/数据查询/查询引擎/初始化.py --restore"}, 2)

    # --id：标识符字典（新表 identifier，concept_id 关联）
    if a.id:
        rows = c.execute(
            "SELECT i.system, i.doc, i.name, i.kind, co.canonical_name AS meaning, i.example "
            "FROM identifier i LEFT JOIN concept co ON co.id=i.concept_id "
            "WHERE i.name=? ORDER BY i.system,i.doc,i.kind", (a.id,)).fetchall()
        c.close()
        return out({"ok": True, "query_id": a.id, "count": len(rows),
                    "matches": [dict(r) for r in rows]})

    # --term：词根词典（whole/root/expand 的专用消费者）
    if a.term:
        r = S.term_lookup(c, a.term, a.limit)
        c.close()
        return out(r)

    if a.audit:
        tot = c.execute("SELECT count(*) FROM field WHERE deprecated=0").fetchone()[0]
        n_concept = c.execute("SELECT count(*) FROM concept").fetchone()[0]
        covered = c.execute(
            "SELECT count(*) FROM field f WHERE f.deprecated=0 AND EXISTS "
            "(SELECT 1 FROM field_concept fc WHERE fc.field_id=f.id)").fetchone()[0]
        by_type = {k: v for k, v in c.execute(
            "SELECT mapping_type,count(*) FROM field_concept GROUP BY mapping_type")}
        meta = dict(c.execute("SELECT k,v FROM meta"))
        c.close()
        return out({"ok": True, "fields": tot, "concepts": n_concept,
                    "covered_fields": covered, "mapping_types": by_type,
                    "schema_version": meta.get("schema_version"),
                    "data_checksum": meta.get("data_checksum")})

    if a.export_csv:
        rs = c.execute(
            "SELECT f.id, f.doc, f.action, f.name_en, f.fd_id, f.fd_type, f.role, f.aggr, f.src "
            "FROM field f WHERE f.deprecated=0 ORDER BY f.doc,f.action").fetchall()
        with open(a.export_csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["doc", "action", "name_zh", "name_en", "fd_id", "fd_type",
                        "role", "aggr", "src"])
            for r in rs:
                w.writerow([r["doc"], r["action"], _concept_for_field(c, r["id"]),
                            r["name_en"], r["fd_id"], r["fd_type"],
                            r["role"], r["aggr"], r["src"]])
        c.close()
        return out({"ok": True, "exported": len(rs), "path": a.export_csv})

    # 确定性过滤（--doc/--card/--system/--field-id）：直接 SQL；--search 走三级检索
    field_ids = None
    if a.search:
        sr = S.search(c, a.search, a.limit * 3)
        ids = []
        for h in sr.get("hits", []):
            if h.get("field_count", 0) <= 0:
                continue
            rows = c.execute("SELECT field_id FROM field_concept WHERE concept_id=?",
                             (h["concept_id"],)).fetchall()
            ids += [x[0] for x in rows]
        field_ids = list(dict.fromkeys(ids))[:500]
        if not field_ids:
            c.close()
            return out({"ok": True, "query": a.search, "count": 0, "rows": [],
                        "via_counts": sr.get("via_counts", {}),
                        "hint": "SQLite 概念库无匹配；业务口径问题请用 recall 问 OS（L3 inbox）"})

    where, args = ["f.deprecated=0"], []
    if field_ids is not None:
        if not field_ids:
            where.append("0")
        else:
            where.append("f.id IN (%s)" % ",".join("?" * len(field_ids)))
            args += field_ids
    if a.card:
        where.append("f.action = ?"); args.append(a.card)
    if a.doc:
        where.append("(f.doc = ? OR f.doc LIKE ?)"); args += [a.doc, f"%{a.doc}%"]
    if a.system:
        where.append("f.doc LIKE ?"); args.append(f"d_{a.system}_%")
    if a.field_id:
        where.append("f.fd_id = ?"); args.append(a.field_id)

    sql = "SELECT f.* FROM field f WHERE " + " AND ".join(where) + \
          " ORDER BY f.doc, f.action LIMIT ?"
    try:
        rs = c.execute(sql, args + [max(1, min(a.limit, 500))]).fetchall()
    except sqlite3.Error as e:
        c.close()
        return out({"ok": False, "error": "SQL_ERROR", "message": str(e)[:200]}, 2)

    docs = {r["id"]: dict(r) for r in c.execute("SELECT id,name,system,board,exe FROM doc")}
    data = []
    for r in rs:
        d = fmt_row(c, r)
        info = docs.get(r["doc"]) or {}
        d.update({"doc_name": info.get("name", ""), "system": info.get("system", ""),
                  "board": info.get("board", ""), "executor": info.get("exe", "")})
        if a.filterable and not d["filterable"]:
            continue
        data.append(d)
    c.close()
    return out({"ok": True, "query": a.search or a.card or a.doc or a.field_id,
                "count": len(data), "rows": data,
                "hint": ("filterable=false 的字段不能放进 filters[]（会报 1012）；"
                         "字段中文名经 field_concept→concept 解析，别名经 检索.py 三级链路"
                         if data else "无匹配：换个说法，或用 recall 问 OS")})


if __name__ == "__main__":
    raise SystemExit(main())
