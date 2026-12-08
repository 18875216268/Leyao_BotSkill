# -*- coding: utf-8 -*-
"""改造前后安全校验：基线快照 + 三守恒 + 三重校验。

用法：
  python task/数据查询/查询引擎/改造校验.py --snapshot bi_b6        # 改造前：存字段指纹
  python task/数据查询/查询引擎/改造校验.py --snapshot-all          # 全部摇钱树
  python task/数据查询/查询引擎/改造校验.py --verify bi_b6          # 改造后：比对
  python task/数据查询/查询引擎/改造校验.py --verify-all            # 全库五处数量对齐
"""
import argparse
import importlib.util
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

ROOT = Path(__file__).resolve().parents[1] / "契约"
DATA = P.DATA
REFS = ROOT / "references"
BASE = P.BASELINE
DB = P.DB

SECTIONS = ["§0", "§1", "§2", "§3", "§4", "§5", "§6"]
# 改造只允许 §5 变化
FROZEN = ["§0", "§1", "§2", "§3", "§4", "§6"]


def _db_fields(doc_id):
    """从 .db 读某文档字段（迁移后唯一来源）"""
    import sqlite3
    if not DB.exists():
        return []
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
    rows = con.execute(
        "SELECT f.doc, f.fd_id, f.src, "
        "(SELECT co.canonical_name FROM field_concept fc JOIN concept co ON co.id=fc.concept_id "
        " WHERE fc.field_id=f.id ORDER BY CASE fc.mapping_type WHEN 'manual' THEN 0 ELSE 1 END LIMIT 1) AS zh "
        "FROM field f WHERE f.doc=? AND f.deprecated=0", (doc_id,)).fetchall()
    con.close()
    return [{"fd_id": r[1], "name_zh": r[3], "src": r[2]} for r in rows]


def _db_count():
    import sqlite3
    if not DB.exists():
        return 0
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
    n = con.execute("SELECT count(*) FROM field WHERE deprecated=0").fetchone()[0]
    con.close()
    return n


def load_builder():
    sp = importlib.util.spec_from_file_location("建索引", Path(__file__).resolve().parent / "建索引.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def resolve(name):
    """文档名/子串 → 真实 md 路径"""
    p = REFS / name
    if p.exists():
        return p
    for md in REFS.rglob("*.md"):
        if name in md.stem or name in md.as_posix():
            return md
    return None


def section_lines(text):
    """按 §N 统计行数"""
    lines = text.splitlines()
    idx = {}
    for i, l in enumerate(lines):
        m = re.match(r"^##\s*(\d+)\.", l)
        if m:
            idx[int(m.group(1))] = i
    counts = {}
    keys = sorted(idx)
    for k in keys:
        start = idx[k]
        end = idx[keys[keys.index(k) + 1]] if keys.index(k) + 1 < len(keys) else len(lines)
        counts[f"§{k}"] = end - start
    return counts


def code_blocks(text):
    return text.count("```") // 2


def snapshot(name, quiet=False):
    md = resolve(name)
    if md is None:
        if quiet:
            return {"ok": False, "error": "FILE_NOT_FOUND", "arg": name}
        return out({"ok": False, "error": "FILE_NOT_FOUND", "arg": name}, 2)
    b = load_builder()
    did = b.doc_id_of(md)
    text = md.read_text(encoding="utf-8", errors="ignore")
    # v2.1 起字段唯一源是 SQLite，文档不再物化 §5.0 的 10 列字段表；
    # 基线必须取自同一唯一源，否则会把「解析不到字段」误判成「字段守恒」。
    fields = _db_fields(did)
    snap = {
        "doc": did, "file": md.relative_to(ROOT).as_posix(),
        "doc_hash": b.sha1_of(md),
        "line_count": len(text.splitlines()),
        "field_count": len(fields),
        "unique_fd_ids": len({f["fd_id"] for f in fields
                              if f.get("fd_id") and f["fd_id"] != "—"}),
        "fields": [{"name": f.get("name_zh") or "", "fd_id": f.get("fd_id") or "—",
                    "card": ""} for f in fields],
        "sections": section_lines(text),
        "code_blocks": code_blocks(text),
    }
    jdump(BASE / f"{did}.json", snap)
    result = {"ok": True, "snapshot": str(BASE / f"{did}.json"),
              "doc": did, "field_count": snap["field_count"],
              "unique_fd_ids": snap["unique_fd_ids"],
              "sections": snap["sections"], "code_blocks": snap["code_blocks"]}
    if quiet:
        return result
    return out(result)


def verify(name):
    md = resolve(name)
    if md is None:
        return out({"ok": False, "error": "FILE_NOT_FOUND", "arg": name}, 2)
    b = load_builder()
    did = b.doc_id_of(md)
    snap_path = BASE / f"{did}.json"
    if not snap_path.exists():
        return out({"ok": False, "error": "BASELINE_MISSING", "doc": did,
                    "hint": "改造前必须先跑 --snapshot"}, 3)
    snap = jload(snap_path)
    text = md.read_text(encoding="utf-8", errors="ignore")
    cur_fields = _db_fields(did)

    base_fd = {f["fd_id"] for f in snap["fields"] if f["fd_id"] != "—"}
    cur_fd = {f["fd_id"] for f in cur_fields if f.get("fd_id") and f["fd_id"] != "—"}
    missing_fd = sorted(base_fd - cur_fd)
    added_fd = len(cur_fd - base_fd)

    cur_sec = section_lines(text)
    frozen_bad = []
    for s in FROZEN:
        before = (snap["sections"] or {}).get(s)
        after = cur_sec.get(s)
        if before is not None and after is not None and before != after:
            frozen_bad.append({"section": s, "before": before, "after": after})
    cur_cb = code_blocks(text)
    cb_ok = cur_cb == snap["code_blocks"]

    ok = (not missing_fd) and (not frozen_bad) and cb_ok and len(cur_fields) >= snap["field_count"]
    res = {"ok": ok, "doc": did,
           "field_count": {"before": snap["field_count"], "after": len(cur_fields),
                           "delta": len(cur_fields) - snap["field_count"]},
           "fd_ids": {"before": len(base_fd), "after": len(cur_fd),
                      "missing": missing_fd[:10], "added": added_fd},
           "sections": {s: {"before": (snap["sections"] or {}).get(s), "after": cur_sec.get(s)}
                        for s in SECTIONS if (snap["sections"] or {}).get(s) is not None or cur_sec.get(s) is not None},
           "frozen_violations": frozen_bad,
           "code_blocks": {"before": snap["code_blocks"], "after": cur_cb, "ok": cb_ok},
           "verdict": "PASS" if ok else "FAIL"}
    return out(res, 0 if ok else 4)


def verify_all():
    snaps = sorted(BASE.glob("d_*.json")) if BASE.exists() else []
    if not snaps:
        return out({"ok": False, "error": "NO_BASELINES",
                    "hint": "先跑 --snapshot-all"}, 3)
    idx = {}
    results = []
    sum_baseline = 0
    sum_after = 0
    for sp in snaps:
        snap = jload(sp)
        did = snap["doc"]
        cur = _db_fields(did)
        sum_baseline += snap["field_count"]
        sum_after += len(cur)
        base_fd = {f["fd_id"] for f in snap["fields"] if f["fd_id"] != "—"}
        cur_fd = {f["fd_id"] for f in cur if f.get("fd_id") and f["fd_id"] != "—"}
        results.append({"doc": did, "before": snap["field_count"], "after": len(cur),
                        "missing": len(base_fd - cur_fd)})
    n_fl = _db_count()
    n_idx = n_fl  # 迁移后 .db 是唯一源，与清单同源
    n_db = 0
    if DB.exists():
        try:
            con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
            n_db = con.execute("SELECT count(*) FROM field WHERE deprecated=0").fetchone()[0]
            con.close()
        except Exception:
            pass
    keep_ok = all(r["missing"] == 0 for r in results)
    chain_ok = (n_fl == n_db)
    return out({"ok": keep_ok and chain_ok,
                "per_doc": results,
                "align": {"基线覆盖文档": len(results), "基线字段合计": sum_baseline,
                          "改造后合计": sum_after, "SQLite字段": n_db},
                "field_keep_ok": keep_ok, "chain_ok": chain_ok,
                "verdict": "ALIGNED" if keep_ok and chain_ok else "MISMATCH"})


def main(argv=None):
    ap = argparse.ArgumentParser(description="改造前后安全校验")
    ap.add_argument("--snapshot", metavar="DOC")
    ap.add_argument("--snapshot-all", action="store_true")
    ap.add_argument("--verify", metavar="DOC")
    ap.add_argument("--verify-all", action="store_true")
    a = ap.parse_args(argv)

    if a.snapshot:
        return snapshot(a.snapshot)
    if a.snapshot_all:
        res = []
        for md in sorted((REFS / "bi_b摇钱树").glob("*.md")):
            r = snapshot(md.stem, quiet=True)
            res.append(r)
        ok = all(x.get("ok") for x in res) if res else False
        failed = [x.get("arg") or x.get("doc") for x in res if not x.get("ok")]
        return out({"ok": ok, "count": len(res), "failed": failed}, 0 if ok else 4)
    if a.verify:
        return verify(a.verify)
    if a.verify_all:
        return verify_all()
    return out({"ok": False, "error": "NO_ACTION",
                "hint": "--snapshot <doc> | --snapshot-all | --verify <doc> | --verify-all"}, 2)


if __name__ == "__main__":
    raise SystemExit(main())