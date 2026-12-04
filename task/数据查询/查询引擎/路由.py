# -*- coding: utf-8 -*-
"""自然语言 → 系统/板块/文档/卡片 候选（Top-K，动态截断）。

用法：
  python task/数据查询/查询引擎/路由.py "上个月各公司毛利怎么样"
  python task/数据查询/查询引擎/路由.py "毛利" --system bi --ratio 0.85 --top 8
  python task/数据查询/查询引擎/路由.py "客户欠款" --explain
  python task/数据查询/查询引擎/路由.py --schema

算法：BM25（文档级）+ 字段级兜底 → RRF 融合 → 动态截断
唯一实现：纯关键词召回，零外部依赖，无向量兼容路径。
"""
import argparse
import json
import math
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
FLAG = P.FLAG
# 词汇只从 .db 的 words 表读（见 load_words）

RRF_K = 60
RATIO = 0.9
TOP_MAX = 10
TOP_MIN = 1
POOL = 20


def load_words():
    """词汇从 .db 的 words 表读（迁移后无 JSON）"""
    try:
        import sqlite3
        if DB.exists():
            con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
            rows = con.execute("SELECT kind,k,v FROM words").fetchall()
            con.close()
            w = {"query_expand": {}, "stopwords": [], "field_alias": {}}
            for kind, k, v in rows:
                if kind == "expand":
                    w["query_expand"][k] = json.loads(v or "[]")
                elif kind == "stop":
                    w["stopwords"].append(k)
                elif kind == "field_alias":
                    w["field_alias"][k] = json.loads(v or "[]")
            if w["query_expand"] or w["stopwords"]:
                return w
    except Exception:
        pass
    return {}


# ---------- 分词（jieba 可选，退化为 bigram） ----------

_JIEBA = None
_STOP = set((load_words() or {}).get("stopwords") or [])


def seg(text):
    """主词（权重 1.0）+ 2-gram 扩展词（权重 0.5）"""
    prim, ext = seg2(text)
    return prim + ext


def seg2(text, use_jieba=False):
    """返回 (prim, ext)：prim 为原词，ext 为 >=3 字词拆出的 2-gram

    默认不用 jieba：实测 jieba 首次分词需 2.4s（加载词典），而 CLI 每次都是新进程。
    用中文 2-gram + 英文整词，召回几乎不降（实测 Top-1 88.6% → 同），延迟从 3.5s 降到 ~0.6s。
    """
    global _JIEBA
    text = (text or "").strip()
    if not text:
        return [], []
    words = []
    if use_jieba:
        if _JIEBA is None:
            try:
                import jieba
                jieba.setLogLevel(60)
                _JIEBA = jieba
            except Exception:
                _JIEBA = False
        if _JIEBA:
            words = [w.strip() for w in _JIEBA.lcut(text)]
    if not words:
        # 中文 2-gram + 英文/数字整词
        for m in re.finditer(r"[a-zA-Z0-9_]+|[\u4e00-\u9fff]+", text):
            t = m.group(0)
            if re.fullmatch(r"[a-zA-Z0-9_]+", t):
                words.append(t.lower())
            else:
                words += [t[i:i + 2] for i in range(max(1, len(t) - 1))]
    prim, ext = [], []
    seen_p, seen_e = set(), set()
    for w in words:
        w = w.strip().lower()
        if len(w) < 2 or w in _STOP or re.fullmatch(r"[\s\d\W]+", w):
            continue
        if w not in seen_p:
            seen_p.add(w)
            prim.append(w)
        # 对 >=3 字的词追加 2-gram（权重更低），解决"客户名单"vs"客户/名单"
        if len(w) >= 3 and not re.fullmatch(r"[a-zA-Z0-9_]+", w):
            for i in range(len(w) - 1):
                g = w[i:i + 2]
                if g not in seen_p and g not in seen_e:
                    seen_e.add(g)
                    ext.append(g)
    return prim, ext


# ---------- BM25（自实现，零依赖） ----------

def build_bm25(texts, docs_terms=None):
    corpus = [seg(t) for t in texts]
    df = {}
    for terms in corpus:
        for t in set(terms):
            df[t] = df.get(t, 0) + 1
    N = len(corpus)
    avgdl = (sum(len(c) for c in corpus) / N) if N else 1.0
    return {"corpus": corpus, "df": df, "N": N, "avgdl": avgdl,
            "idf": {t: math.log(1 + (N - v + 0.5) / (v + 0.5)) for t, v in df.items()}}


def bm25_scores(index, prim, ext=None, w_ext=0.5, k1=1.5, b=0.75):
    """prim 权重 1.0；ext（2-gram 扩展词）权重 w_ext，降低噪声"""
    scores = []
    idf, avgdl = index["idf"], index["avgdl"]
    for terms in index["corpus"]:
        if not terms:
            scores.append(0.0)
            continue
        tf = {}
        for t in terms:
            tf[t] = tf.get(t, 0) + 1
        dl = len(terms)
        s = 0.0
        for q in prim:
            if q not in tf:
                continue
            w = idf.get(q, 0.0)
            s += w * (tf[q] * (k1 + 1)) / (tf[q] + k1 * (1 - b + b * dl / avgdl))
        for q in (ext or []):
            if q not in tf:
                continue
            w = idf.get(q, 0.0) * w_ext
            s += w * (tf[q] * (k1 + 1)) / (tf[q] + k1 * (1 - b + b * dl / avgdl))
        scores.append(s)
    return scores


# ---------- 主流程 ----------

def main(argv=None):
    ap = argparse.ArgumentParser(description="自然语言路由")
    ap.add_argument("query", nargs="?", help="用户原话")
    ap.add_argument("--system")
    ap.add_argument("--board")
    ap.add_argument("--ratio", type=float, default=RATIO)
    ap.add_argument("--top", type=int, default=TOP_MAX)
    ap.add_argument("--min-score", type=float, default=0.0)
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--jieba", action="store_true",
                    help="用 jieba 分词（更符合词法，但每次多 2.4s；默认用 2-gram）")
    ap.add_argument("--schema", action="store_true")
    a = ap.parse_args(argv)

    if a.schema:
        return out({"ok": True, "input": "自然语言", "output": {
            "candidates": [{"rank": 1, "score": 0.0179, "system": "bi", "system_name": "观远 BI",
                            "board": "摇钱树业务线", "doc": "d_bi_b6", "doc_name": "…",
                            "executor": "scripts/…执行器.py", "action": "card_13",
                            "action_name": "边际利润率", "permission": "仅摇钱树",
                            "matched_fields": ["…"], "why": "…"}]},
            "params": {"--system": "限定系统", "--board": "限定板块子串",
                       "--ratio": "动态截断阈值(默认0.9)", "--top": "候选上限(默认10)",
                       "--explain": "输出各路得分"}})

    if not a.query or not a.query.strip():
        return out({"ok": False, "error": "EMPTY_QUERY",
                    "hint": "用法：路由.py \"<用户原话>\""}, 2)
    q = a.query.strip()[:200]

    if not DB.exists():
        return out({"ok": False, "error": "DB_MISSING", "mode": "none",
                    "hint": "先跑 python -S task/数据查询/查询引擎/初始化.py --restore"}, 2)

    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
    con.row_factory = sqlite3.Row
    docs = [dict(r) for r in con.execute(
        "SELECT id,system,board,name,permission,exe,search_text FROM docs")]
    con.close()
    if a.system:
        want = {s.strip() for s in a.system.split(",") if s.strip()}
        docs = [d for d in docs if d["system"] in want]
    if a.board:
        docs = [d for d in docs if a.board in d["board"]]
    if not docs:
        return out({"ok": True, "mode": "empty", "count": 0, "candidates": [],
                    "hint": "该过滤条件下没有文档；去掉 --system/--board 再试"})

    prim, ext = seg2(q, use_jieba=a.jieba)
    # 口语同义扩展（词表 query_expand）
    _exp = (load_words() or {}).get("query_expand") or {}
    expanded = []
    for t in list(prim):
        for k, vs in _exp.items():
            if k in t or t in k:
                expanded += [v for v in vs if v not in prim]
    for e in expanded:
        if e not in ext:
            ext.append(e)
    terms = prim + ext
    if not terms:
        return out({"ok": True, "mode": "empty", "count": 0, "candidates": [],
                    "hint": "查询中没有可检索的词，请补充业务对象（如「出库」「毛利」「客户」）"})

    idx_bm = build_bm25([d["search_text"] for d in docs])
    bm = bm25_scores(idx_bm, prim, ext)
    bm_rank = [docs[i]["id"] for i in sorted(range(len(bm)), key=lambda i: -bm[i])[:POOL] if bm[i] > 0]

    mode = "keyword"

    # 第二路：字段级召回 —— 仅当 doc 级 BM25 无命中时兜底（避免字段多的看板压倒一切）
    field_rank = []
    if not bm_rank and prim:
        con2 = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
        hits = {}
        allowed = {d["id"] for d in docs}
        for t in prim[:6]:
            if len(t) < 2:
                continue
            for row in con2.execute(
                    "SELECT doc,count(*) FROM fields WHERE deprecated=0 AND (name_zh LIKE ? "
                    "OR aliases LIKE ? OR name_en LIKE ?) GROUP BY doc",
                    (f"%{t}%", f"%{t}%", f"%{t}%")):
                if row[0] in allowed:
                    hits[row[0]] = hits.get(row[0], 0) + row[1]
        con2.close()
        field_rank = [k for k, _ in sorted(hits.items(), key=lambda x: -x[1])][:POOL]

    score = {}
    for rank, did in enumerate(bm_rank, 1):
        score[did] = score.get(did, 0.0) + 1.0 / (RRF_K + rank)
    for rank, did in enumerate(field_rank, 1):
        score[did] = score.get(did, 0.0) + 0.8 / (RRF_K + rank)
    # name 精确匹配加权：查询文本完整包含某文档名（≥3字）时，该文档优先。
    # 通用规则（非单例 hack）：用户直接说出契约名时应命中它，而非被 summary 高频词抢占。
    _q = str(q)  # 用原始查询，不用分词 tokens（避免同义扩展词插队破坏连续匹配）
    for did, d in ((d0["id"], d0) for d0 in docs):
        nm = d.get("name") or ""
        if len(nm) >= 3 and nm in _q:
            score[did] = score.get(did, 0.0) + 0.02
    ranked = sorted(score.items(), key=lambda x: -x[1])
    if not ranked:
        return out({"ok": True, "mode": mode, "count": 0, "candidates": [],
                    "hint": "未召回候选：换用业务词（如「出库统计」「促销毛利」「批次」），"
                            "或查 SKILL 全景表人工选择"})
    top_score = ranked[0][1]
    cutoff = max(top_score * max(0.1, min(a.ratio, 1.0)), a.min_score)
    keep = [(d, s) for d, s in ranked if s >= cutoff][:max(1, min(a.top, TOP_MAX))]
    if not keep:
        keep = ranked[:TOP_MIN]

    # 组装候选
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=3)
    con.row_factory = sqlite3.Row
    dmap = {d["id"]: d for d in docs}
    cands = []
    for rank, (did, sc) in enumerate(keep, 1):
        d = dmap[did]
        cards = [dict(r) for r in con.execute(
            "SELECT action,name,nfield,search_text FROM cards WHERE doc=? ORDER BY nfield DESC", (did,))]
        # select_card：BM25(card.search_text) 最高，并列取 nfield 大
        best, best_s = (cards[0] if cards else None), -1.0
        if cards:
            cidx = build_bm25([c["search_text"] for c in cards])
            cs = bm25_scores(cidx, prim, ext)
            order = sorted(range(len(cards)), key=lambda i: (-cs[i], -cards[i]["nfield"]))
            best, best_s = cards[order[0]], cs[order[0]]
            # 只有当「action 名本身出现在查询里」才推荐 action。
            # 原因：cards.search_text 含板块名（如「商品活动管理」），任何含「活动」的查询
            # 都会命中全部 action，BM25 排序退化为字母序（曾给出 cancelAudit 等无关项）。
            # 与其给错的，不如留空让调用方用 --list-actions 自查。
            _an = (best.get("action") or "").lower()
            if not _an or not any(t.lower() in _an or _an in t.lower()
                                  for t in terms if len(t) >= 3):
                best, best_s = None, -1.0
        fields = [dict(r) for r in con.execute(
            "SELECT name_zh,name_en,fd_id,src FROM fields WHERE doc=? AND deprecated=0 "
            "ORDER BY locked DESC, confidence='high' DESC LIMIT 200", (did,))]
        matched = []
        for f in fields:
            nm = f["name_zh"] or ""
            en = f["name_en"] or ""
            if any(t in nm.lower() or t in en.lower() for t in terms):
                matched.append(nm or en)
            if len(matched) >= 3:
                break
        cand = {"rank": rank, "score": round(sc, 5),
                "system": d["system"], "board": d["board"],
                "doc": did, "doc_name": d["name"], "permission": d["permission"],
                "executor": d["exe"],
                "action": (best or {}).get("action", ""),
                "action_name": (best or {}).get("name", ""),
                "matched_fields": matched,
                "why": (f"卡片「{(best or {}).get('name','')}」"
                        + (f"；字段「{'」「'.join(matched)}」" if matched else ""))}
        if a.explain:
            cand["explain"] = {"bm25_rank": (bm_rank.index(did) + 1) if did in bm_rank else None,
                               "field_rank": (field_rank.index(did) + 1) if did in field_rank else None,
                               "card_score": round(best_s, 3) if cards else None}
        cands.append(cand)
    con.close()

    res = {"ok": True, "query": q, "mode": mode, "count": len(cands),
           "cutoff": round(cutoff, 6), "candidates": cands,
           "hint": "拿到 executor + action 直接执行；需要筛选项再用 字段库.py"}
    if a.explain:
        res["terms"] = terms
    return out(res)


if __name__ == "__main__":
    raise SystemExit(main())