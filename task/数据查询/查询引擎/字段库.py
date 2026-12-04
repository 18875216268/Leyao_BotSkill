# -*- coding: utf-8 -*-
"""字段查询（零依赖，读用户区 query/索引.db）。

用法：
  python task/数据查询/查询引擎/字段库.py --search 含税金额
  python task/数据查询/查询引擎/字段库.py --search 欠钱 --system bi --filterable
  python task/数据查询/查询引擎/字段库.py --card card_01 --doc bi_b6
  python task/数据查询/查询引擎/字段库.py --doc bi_b6 --limit 50
  python task/数据查询/查询引擎/字段库.py --field-id rc4868e9a575e4e1790f3585
  python task/数据查询/查询引擎/字段库.py --audit                    # 译名质量统计
  python task/数据查询/查询引擎/字段库.py --export-csv f.csv
  python task/数据查询/查询引擎/字段库.py --schema
"""
import argparse
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path
# ---- 路径统一（技能只放源，派生物入用户数据目录）----
import importlib.util as _iu
_p = Path(__file__).resolve().parent / "基础.py"
_s = _iu.spec_from_file_location("yb_base", _p)
P = _iu.module_from_spec(_s); _s.loader.exec_module(P)
P.ensure_dirs()
# 统一基础设施（路径 + jload/jdump/out/sha1_of）
jload, jdump, out, sha1_of, out_err = P.jload, P.jdump, P.out, P.sha1_of, P.out_err


sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DATA = P.DATA
DB = P.DB

SCHEMA_DOC = {
    "tables": {
        "docs": {"id": "文档ID", "system": "系统", "board": "板块", "name": "文档名",
                 "permission": "账号权限", "url": "接口地址", "md": "文档路径", "exe": "执行器路径",
                 "doc_hash": "文档哈希", "exe_hash": "执行器哈希", "keywords": "关键词JSON",
                 "summary": "摘要", "search_text": "检索文本"},
        "cards": {"doc": "文档ID", "action": "动作名", "name": "卡片/接口名",
                  "cd_id": "卡片ID(BI)", "nfield": "字段数", "search_text": "检索文本"},
        "fields": {"doc": "文档ID", "action": "动作名", "name_zh": "中文名", "name_en": "英文key",
                   "fd_id": "字段ID", "fd_type": "类型", "role": "维度|指标", "aggr": "聚合",
                   "src": "来源", "key_stable": "ID是否稳定", "kind": "字段类别",
                   "aliases": "别名JSON", "translate": "译名来源", "confidence": "置信度",
                   "locked": "人工锁定", "deprecated": "已废弃", "search_text": "检索文本",
                   "dyn": "动态字段标记"},
    },
    "hint": "先 --search 找字段；拿到 fd_id 后用于构造 filters[]；src=卡片计算 的不能筛选",
}


def conn():
    if not DB.exists():
        return None
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
    c.row_factory = sqlite3.Row
    return c


def rows_to_dicts(rs):
    return [dict(r) for r in rs]


def fmt_row(r):
    # dyn: 动态翻译来源
    dyn = json.loads(r["dyn"]) if ("dyn" in r.keys() and r["dyn"]) else None
    # api_field 类（字段名本身动态）：不显示静态中文名，改用占位符，避免误导
    if dyn and dyn.get("kind") == "api_field" and dyn.get("pattern"):
        disp = dyn["pattern"] + "（动态档位，勿硬编码）"
    else:
        disp = r["name_zh"] or r["name_en"]
    return {
        "doc": r["doc"], "action": r["action"],
        "field": disp, "name_en": r["name_en"],
        "field_id": r["fd_id"], "fd_type": r["fd_type"],
        "role": r["role"], "aggr": r["aggr"], "src": r["src"],
        "filterable": r["src"] in ("数据源", "数据源·未引用") and r["kind"] != "param",
        "key_stable": bool(r["key_stable"]),
        "aliases": json.loads(r["aliases"] or "[]"),
        "translate": r["translate"], "confidence": r["confidence"], "locked": bool(r["locked"]),
        "dyn": dyn,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="字段查询")
    ap.add_argument("--search", metavar="KW")
    ap.add_argument("--id", metavar="NAME", help="查某标识符在各系统/板块的含义（如 drugId）")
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
    # --id：查标识符字典
    if getattr(a, "id", None):
        con = sqlite3.connect(str(DB))
        con.row_factory = sqlite3.Row
        rows = con.execute(
            "SELECT system,doc,name,kind,meaning,example FROM id_types WHERE name=? "
            "ORDER BY system,doc,kind", (a.id,)).fetchall()
        con.close()
        payload = {"ok": True, "query_id": a.id, "count": len(rows),
                   "matches": [dict(r) for r in rows]}
        print(json.dumps(payload, ensure_ascii=False, indent=1))
        return 0


    if a.schema:
        return out({"ok": True, **SCHEMA_DOC})

    c = conn()
    if c is None:
        return out({"ok": False, "error": "DB_MISSING",
                    "hint": "先跑 python -S task/数据查询/查询引擎/初始化.py --restore"}, 2)

    if a.audit:
        tot = c.execute("SELECT count(*) FROM fields WHERE deprecated=0").fetchone()[0]
        by_tr = {k: v for k, v in c.execute(
            "SELECT translate,count(*) FROM fields WHERE deprecated=0 GROUP BY translate")}
        by_cf = {k: v for k, v in c.execute(
            "SELECT confidence,count(*) FROM fields WHERE deprecated=0 GROUP BY confidence")}
        low = rows_to_dicts(c.execute(
            "SELECT doc,name_en,name_zh,fd_id FROM fields WHERE deprecated=0 AND confidence='low' LIMIT 20"))
        c.close()
        return out({"ok": True, "total": tot, "by_translate": by_tr,
                    "by_confidence": by_cf, "low_confidence_samples": low})

    if a.export_csv:
        rs = c.execute(
            "SELECT doc,action,name_zh,name_en,fd_id,fd_type,role,aggr,src,translate,confidence "
            "FROM fields WHERE deprecated=0 ORDER BY doc,action")
        with open(a.export_csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["doc", "action", "name_zh", "name_en", "fd_id", "fd_type",
                        "role", "aggr", "src", "translate", "confidence"])
            w.writerows(rs)
        n = c.execute("SELECT count(*) FROM fields WHERE deprecated=0").fetchone()[0]
        c.close()
        return out({"ok": True, "exported": n, "path": a.export_csv})

    where, args = ["f.deprecated=0"], []
    if a.search:
        kw = f"%{a.search}%"
        # 去空格版：让「集采重点」能命中「集团集采 重点增长20厂牌」
        kw_ns = f"%{re.sub(r'[\\s\\-_/]+', '', a.search)}%"
        where.append("(f.name_zh LIKE ? OR f.name_en LIKE ? OR f.aliases LIKE ? OR f.fd_id LIKE ? "
                     "OR REPLACE(REPLACE(f.name_zh,' ',''),'　','') LIKE ?)")
        args += [kw, kw, kw, kw, kw_ns]
    if a.card:
        where.append("f.action = ?")
        args.append(a.card)
    if a.doc:
        where.append("(f.doc = ? OR f.doc LIKE ?)")
        args += [a.doc, f"%{a.doc}%"]
    if a.system:
        where.append("f.doc LIKE ?")
        args.append(f"d_{a.system}_%")
    if a.field_id:
        where.append("f.fd_id = ?")
        args.append(a.field_id)

    sql = ("SELECT f.* FROM fields f WHERE " + " AND ".join(where) +
           " ORDER BY f.doc, f.action, f.name_zh LIMIT ?")
    try:
        rs = c.execute(sql, args + [max(1, min(a.limit, 500))]).fetchall()
    except sqlite3.Error as e:
        c.close()
        return out({"ok": False, "error": "SQL_ERROR", "message": str(e)[:200]}, 2)

    docs = {r["id"]: dict(r) for r in c.execute("SELECT id,name,system,board,exe FROM docs")}
    data = []
    for r in rs:
        d = fmt_row(r)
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
                         "key_stable=false 表示英文 key 改名后需重跑 建索引.py --extract-fields"
                         if data else "无匹配：换个说法，或确认索引已初始化")})


if __name__ == "__main__":
    raise SystemExit(main())