# -*- coding: utf-8 -*-
"""数据层初始化 / 快照 / 重建（v2.0 五层新库）。

技能目录只放源（数据区/schema.sql + data.sql），运行时数据在用户区。
v2.0：--import 委托 重构建库.py（从索引源.json 重建五层）；--restore 从 data.sql 灌库；
      --verify 校验 checksum/覆盖/FTS 同步。

用法：
  python -S 初始化.py --restore            # 首次/换机：schema + data.sql → 索引.db
  python -S 初始化.py --restore --force    # 覆盖现有 .db（先自动备份）
  python -S 初始化.py --dump               # 索引.db → data.sql（提交前必跑）
  python -S 初始化.py --import             # 索引源.json → 重建新库（委托 重构建库.py）
  python -S 初始化.py --verify             # 完整性校验
  python -S 初始化.py --status
"""
import argparse
import importlib.util
import json
import shutil
import sqlite3
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
_s = importlib.util.spec_from_file_location("yb_base", Path(__file__).resolve().parent / "基础.py")
P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
P.ensure_dirs()
jload, out = P.jload, P.out

HERE = Path(__file__).resolve().parent
NEW_TABLES = ["systems", "doc", "card", "field", "identifier",
              "concept", "field_concept", "concept_link", "alias", "stopword", "meta"]


def _load_builder():
    sp = importlib.util.spec_from_file_location("yb_rebuild", HERE / "重构建库.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def restore(force=False):
    if not P.SCHEMA.exists() or not P.DUMP.exists():
        return out({"ok": False, "error": "SOURCE_MISSING",
                    "hint": "数据区/ 需有 schema.sql 与 data.sql"}, 2)
    if P.DB.exists() and not force:
        return out({"ok": False, "error": "DB_EXISTS",
                    "hint": "加 --force 覆盖（会先备份到 backup/）"}, 3)
    if P.DB.exists():
        bak = P.BACKUP / f"索引-{time.strftime('%Y%m%d-%H%M%S')}.db"
        shutil.copy(P.DB, bak)
    t0 = time.time()
    con = sqlite3.connect(str(P.DB))
    con.executescript(P.SCHEMA.read_text(encoding="utf-8"))
    con.executescript(P.DUMP.read_text(encoding="utf-8"))
    con.commit()
    cnt = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
           for t in NEW_TABLES if t != "meta"}
    fts = con.execute("SELECT count(*) FROM fts_concept").fetchone()[0]
    con.close()
    fl = jload(P.FLAG, {})
    fl.update({"restored_at": time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
               "schema_version": "2.1", "counts": cnt})
    P.FLAG.write_text(json.dumps(fl, ensure_ascii=False, indent=1), encoding="utf-8")
    return out({"ok": True, "action": "restore", "ms": int((time.time() - t0) * 1000),
                "counts": cnt, "fts_concept": fts, "bytes": P.DB.stat().st_size})


def dump():
    if not P.DB.exists():
        return out({"ok": False, "error": "DB_MISSING"}, 2)
    return _load_builder().dump()


def import_json():
    """委托 重构建库.py：从 索引源.json 重建五层新库。"""
    if not (P.RUNTIME / "索引源.json").exists():
        return out({"ok": False, "error": "INDEX_JSON_MISSING",
                    "hint": "先跑 建索引.py 生成 索引源.json"}, 2)
    return _load_builder().build()


def verify():
    return _load_builder().verify()


def status():
    st = {"ok": True, "runtime": str(P.RUNTIME),
          "db": {"exists": P.DB.exists(), "bytes": P.DB.stat().st_size if P.DB.exists() else 0},
          "dump": {"exists": P.DUMP.exists(), "bytes": P.DUMP.stat().st_size if P.DUMP.exists() else 0},
          "index_json": (P.RUNTIME / "索引源.json").exists(), "counts": {}}
    if P.DB.exists():
        try:
            con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
            meta = dict(con.execute("SELECT k,v FROM meta"))
            st["counts"] = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
                            for t in NEW_TABLES if t != "meta"}
            st["schema_version"] = meta.get("schema_version")
            st["data_checksum"] = meta.get("data_checksum")
            con.close()
        except Exception as e:
            st["error"] = str(e)[:120]
    return st


def main(argv=None):
    ap = argparse.ArgumentParser(description="数据层初始化/快照/重建 v2.0")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--import", dest="do_import", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    if a.status:
        return out(status())
    if a.verify:
        return verify()
    if a.dump:
        return dump()
    if a.do_import:
        return import_json()
    if a.restore:
        return restore(force=a.force)
    if not P.DB.exists():
        return restore(force=False)
    return out(status())


if __name__ == "__main__":
    raise SystemExit(main())
