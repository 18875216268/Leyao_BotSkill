# -*- coding: utf-8 -*-
"""数据层初始化 / 快照 / 重建。

技能目录只放源（数据区/schema.sql + data.sql + README.md），
所有运行时数据在唯一用户区 query/ 子目录（见 基础.py::runtime_dir）。

用法：
  python -S task/数据查询/查询引擎/初始化.py --restore   # 首次/换机：schema + data.sql → 运行时 .db
  python task/数据查询/查询引擎/初始化.py --restore --force   # 覆盖现有 .db（先自动备份）
  python -S task/数据查询/查询引擎/初始化.py --dump      # 运行时 .db → data/data.sql（提交前必跑）
  python task/数据查询/查询引擎/初始化.py --import           # 临时 JSON（索引源/字段清单）→ 运行时 .db
  python -S task/数据查询/查询引擎/初始化.py --status           # 看状态
"""
import argparse
import importlib.util
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_s = importlib.util.spec_from_file_location("yb_base", Path(__file__).resolve().parent / "基础.py")
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
P.ensure_dirs()
# 统一基础设施（路径 + jload/jdump/out/sha1_of）
jload, jdump, out, sha1_of, out_err = P.jload, P.jdump, P.out, P.sha1_of, P.out_err


TABLES = ["meta", "systems", "docs", "cards", "fields", "words", "id_types"]



def _fill_id_types(con):
    """从 fields + docs + 文档正文提取标识符，写入 id_types（扁平表，四列联合唯一）。

    kind: response_field（fields 表）/ request_param（文档出现）/ auth_token（认证类）
    """
    import re as _re
    idp = _re.compile(r"^[a-zA-Z][\w]*(Id|ID|Key|Token|slug|Flag)$")
    # 排除「英语单词恰以 ID 结尾」的误判（GRID/VALID/PAID…），保留 SPUID/PHPSESSID 等真缩写
    _false_id = {"GRID", "VALID", "PAID", "AVOID", "RAPID", "SOLID", "VOID"}
    auth = {"cmsToken", "uIdToken", "uIdToken.sig", "ysbang_adminToken",
            "ysbang_adminremember", "PHPSESSID", "rcfp", "token", "token_sy", "token_hp"}
    docmap = {r[0]: r[1] for r in con.execute("SELECT id, system FROM docs")}
    docs = {r[0]: r[1] for r in con.execute("SELECT id, md FROM docs")}
    rows = set()
    # ① fields → response_field
    for doc, en, zh in con.execute("SELECT doc, name_en, name_zh FROM fields"):
        en = str(en or "")
        if en and idp.match(en) and doc in docmap:
            rows.add((docmap[doc], doc, en, "response_field", str(zh or "")))
    # ② 文档正文 → request_param / auth_token
    base = Path(__file__).resolve().parents[1] / "契约"
    for docid, md in docs.items():
        if not md:
            continue
        f = base / (md if md.endswith(".md") else md + ".md")
        if not f.exists():
            continue
        try:
            txt = f.read_text(encoding="utf-8")
        except Exception:
            continue
        # 主文档若为索引页，参数名分布在拆分子文档里（<前缀>_查询与导出_<后缀>.md / <前缀>_业务操作_<后缀>.md）
        _last = f.stem.split("_")[-1]
        _pre = f.stem[: -(len(_last) + 1)]
        for _sub in sorted(f.parent.glob(f"{_pre}_*{_last}.md")):
            try:
                txt += "\n" + _sub.read_text(encoding="utf-8")
            except Exception:
                pass
        for m in _re.finditer(r'["`]([a-zA-Z][\w]*(?:Id|ID|Key|Token|slug))["`]', txt):
            nm = m.group(1)
            if nm.upper() in _false_id:
                continue
            k = "auth_token" if nm in auth else "request_param"
            rows.add((docmap[docid], docid, nm, k, ""))
    con.executemany(
        "INSERT OR IGNORE INTO id_types(system,doc,name,kind,meaning,example) VALUES(?,?,?,?,?,?)",
        [(a, b, c, d, e, "") for a, b, c, d, e in rows])
    con.commit()
    return len(rows)



def _sql_lit(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


# ---------- restore / dump / import ----------

def restore(force=False):
    if not P.SCHEMA.exists():
        return out({"ok": False, "error": "SCHEMA_MISSING", "path": str(P.SCHEMA)}, 2)
    if not P.DUMP.exists():
        return out({"ok": False, "error": "DATA_SQL_MISSING", "path": str(P.DUMP),
                    "hint": "从别处拷贝 data/data.sql，或先跑 --import"}, 2)
    if P.DB.exists():
        if not force:
            return out({"ok": False, "error": "DB_EXISTS",
                        "hint": "加 --force 覆盖（会先备份到 backup/）"}, 3)
        bak = P.BACKUP / f"索引-{time.strftime('%Y%m%d-%H%M%S')}.db"
        shutil.copy(P.DB, bak)
        P.DB.unlink()
    t0 = time.time()
    con = sqlite3.connect(str(P.DB))
    con.executescript(P.SCHEMA.read_text(encoding="utf-8"))
    con.executescript(P.DUMP.read_text(encoding="utf-8"))
    con.commit()
    cnt = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
           for t in ("systems", "docs", "cards", "fields", "words")}
    con.close()
    fl = jload(P.FLAG, {})
    fl.update({"restored_at": time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
               "schema_version": "1.0", "counts": cnt})
    P.FLAG.write_text(json.dumps(fl, ensure_ascii=False, indent=1), encoding="utf-8")
    return out({"ok": True, "action": "restore", "ms": int((time.time() - t0) * 1000),
                "db": str(P.DB), "bytes": P.DB.stat().st_size, "counts": cnt})


def dump():
    if not P.DB.exists():
        return out({"ok": False, "error": "DB_MISSING", "hint": "先 --restore 或 --import"}, 2)
    con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
    lines = ["-- 数据快照（由 初始化.py --dump 生成）",
             f"-- generated_at: {time.strftime('%Y-%m-%dT%H:%M:%S+08:00')}",
             "-- 提交前请重跑本命令；排序稳定，git diff 只显示变化行", "BEGIN;"]
    stats = {}
    for t in TABLES:
        try:
            cur = con.execute(f"SELECT * FROM {t}")
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
        except Exception:
            continue
        stats[t] = len(rows)
        lines.append(f"DELETE FROM {t};")
        for r in rows:
            vals = ",".join(_sql_lit(v) for v in r)
            lines.append(f"INSERT INTO {t}({','.join(cols)}) VALUES({vals});")
    con.close()
    lines += ["COMMIT;", ""]
    P.DUMP.write_text("\n".join(lines), encoding="utf-8")
    # 记录 dump 时间（自检据此判断"未 dump"）
    fl = jload(P.FLAG, {})
    fl["dumped_at"] = time.strftime("%Y-%m-%dT%H:%M:%S+08:00")
    P.FLAG.write_text(json.dumps(fl, ensure_ascii=False, indent=1), encoding="utf-8")
    return out({"ok": True, "action": "dump", "file": str(P.DUMP),
                "bytes": P.DUMP.stat().st_size, "rows": stats})


def import_json():
    """临时 JSON（索引源 + 字段清单）→ .db；用于 --extract-fields 后的回流"""
    idx_p = P.RUNTIME / "索引源.json"
    if not idx_p.exists():
        return out({"ok": False, "error": "INDEX_JSON_MISSING", "path": str(idx_p),
                    "hint": "先跑 建索引.py"}, 2)
    idx = jload(idx_p, {})
    # 先抢救旧 .db 的 words（JSON 可能已删，词汇是长期资产）
    old_words = []
    if P.DB.exists():
        try:
            _c = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
            old_words = _c.execute("SELECT kind,k,v FROM words").fetchall()
            _c.close()
        except Exception:
            old_words = []
        shutil.copy(P.DB, P.BACKUP / f"索引-{time.strftime('%Y%m%d-%H%M%S')}.db")
        P.DB.unlink()
    con = sqlite3.connect(str(P.DB))
    con.executescript(P.SCHEMA.read_text(encoding="utf-8"))
    con.executemany("INSERT OR REPLACE INTO meta VALUES(?,?)",
                    [("schema_version", idx.get("schema", "1.0")),
                     ("format", str(idx.get("format", 1))),
                     ("generated_at", idx.get("generated_at", ""))])
    con.executemany("INSERT OR REPLACE INTO systems VALUES(?,?,?,?)",
                    [(s["id"], s["name"], s.get("login", ""), s.get("base", ""))
                     for s in idx.get("systems", [])])
    con.executemany("INSERT OR REPLACE INTO docs VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    [(d["id"], d["system"], d["board"], d["name"],
                      d.get("permission", ""), d.get("url", ""), d["md"], d["exe"],
                      d.get("doc_hash", ""), d.get("exe_hash", ""),
                      json.dumps(d.get("keywords", []), ensure_ascii=False),
                      d.get("summary", ""), d.get("search_text", "")) for d in idx.get("docs", [])])
    con.executemany("INSERT OR REPLACE INTO cards VALUES(?,?,?,?,?,?)",
                    [(c["doc"], c["action"], c.get("name", ""),
                      c.get("cd_id", ""), c.get("nfield", 0), c.get("search_text", ""))
                     for c in idx.get("cards", [])])
    con.executemany("""INSERT INTO fields(doc,action,name_zh,name_en,fd_id,fd_type,role,aggr,src,
      key_stable,kind,aliases,translate,confidence,locked,deprecated,search_text,dyn)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    [(f["doc"], f["action"], f.get("name_zh", ""), f.get("name_en", ""),
                      f.get("fd_id", ""), f.get("fd_type", ""), f.get("role", ""), f.get("aggr", ""),
                      f.get("src", ""), int(bool(f.get("key_stable", True))), f.get("kind", "response"),
                      json.dumps(f.get("aliases", []), ensure_ascii=False), f.get("translate", ""),
                      f.get("confidence", ""), int(bool(f.get("locked"))), int(bool(f.get("deprecated"))),
                      f.get("search_text", ""), f.get("dyn")) for f in idx.get("fields", [])])
    # 词汇是长期资产：JSON 已废弃，统一沿用旧 .db 的 words 表
    # words 优先级：索引源.json（新）→ 旧 .db（兼容）
    w = [tuple(x) for x in (idx.get("words") or [])]
    if not w:
        w = old_words
    if w:
        con.executemany("INSERT OR REPLACE INTO words VALUES(?,?,?)", w)
    con.commit()
    try:
        _fill_id_types(con)
    except Exception:
        pass
    # cards.nfield：从 fields 聚合（派生数据，每次重建都算）
    try:
        con.execute("UPDATE cards SET nfield = COALESCE("
                    "(SELECT COUNT(*) FROM fields f WHERE f.doc=cards.doc AND f.action=cards.action),0)")
        con.commit()
    except Exception:
        pass
    cnt = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
           for t in ("systems", "docs", "cards", "fields", "words")}
    con.close()
    return out({"ok": True, "action": "import", "db": str(P.DB),
                "bytes": P.DB.stat().st_size, "counts": cnt})


def status():
    idx_ok = (P.RUNTIME / "索引源.json").exists()
    st = {"ok": True,
          "skill_data": sorted(p.name for p in P.DATA.iterdir()) if P.DATA.exists() else [],
          "runtime": str(P.RUNTIME),
          "db": {"exists": P.DB.exists(), "bytes": P.DB.stat().st_size if P.DB.exists() else 0},
          "dump": {"exists": P.DUMP.exists(), "bytes": P.DUMP.stat().st_size if P.DUMP.exists() else 0},
          "tmp_index_json": idx_ok,
          "counts": {}}
    if P.DB.exists():
        try:
            con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
            st["counts"] = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
                            for t in ("systems", "docs", "cards", "fields", "words")}
            con.close()
        except Exception:
            pass
    return st


def main(argv=None):
    ap = argparse.ArgumentParser(description="数据层初始化/快照/重建")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--import", dest="do_import", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)

    if a.status:
        return out(status())
    if a.dump:
        return dump()
    if a.do_import:
        return import_json()
    if a.restore:
        return restore(force=a.force)
    # 无参数：智能判断
    if not P.DB.exists():
        return restore(force=False)
    if (P.RUNTIME / "索引源.json").exists():
        return import_json()
    return out(status())


if __name__ == "__main__":
    raise SystemExit(main())
