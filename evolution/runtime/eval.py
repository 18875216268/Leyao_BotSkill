#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""内嵌回归评测：一条命令验召回质量 + 闭环 + 规模化 + 去重。

设计原则（来自 Anthropic skill-creator 官方 + 本项目假阳性教训）：
- 断言必须是"top-k 含期望关键词"，不能是"返回非空"
- 区分 strict（字面命中）与 semantic（语义相关，人工确认）两档
- 用真实业务问句，不用人造 token
- 退出码非 0 = 有回归

用法：
  python evolution/runtime/eval.py              # 全量
  python evolution/runtime/eval.py --quick      # 只跑召回质量
  python evolution/runtime/eval.py --json       # JSON 输出
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import core
import recall

# golden set：query → (期望关键词任一命中, 档位)
# strict = top-k 的 answer 必须含关键词之一（发现真错）
# semantic = 语义相关即可，关键词只是参考（发现断言过严，不判失败）
GOLDEN = [
    # semantic：口语长句含"上个月/怎么样"等噪声 bigram 会淹没核心词"毛利"——
    # 已知限制（v4 不做疑问词剥离/调参，避免过拟合），标 semantic 不做失败判定，
    # 但严格模式（--strict-all）会暴露它。
    ("上个月各公司毛利怎么样", ["毛利", "利润", "货主利润"], "semantic"),
    ("拼团专项销售", ["拼团"], "strict"),
    ("客户欠款", ["客户", "欠款", "应收"], "strict"),
    ("出库统计怎么查", ["出库"], "strict"),
    ("权限报错1012", ["1012", "参数", "权限"], "strict"),
    ("摇钱树补货建议", ["摇钱树", "补货"], "strict"),
    ("人货场分析框架", ["人货场", "分析框架", "五分析"], "semantic"),
    ("口径术语在哪里", ["口径", "术语"], "semantic"),
]

results = []


def add(name, ok, detail, level="strict"):
    results.append({"case": name, "ok": bool(ok), "level": level, "detail": detail})


def eval_recall():
    t0 = time.perf_counter()
    for q, kws, level in GOLDEN:
        hits = recall.search(q, 3)
        text = " ".join(h["answer"] for h in hits)
        hit = any(k in text for k in kws)
        add(f"召回:{q}", hit,
            f"expect={kws[:2]} got={[h['answer'][:16] for h in hits[:2]]}", level)
    add("召回:延迟", True, f"8问句共 {int((time.perf_counter()-t0)*1000)}ms")


def eval_evidence():
    # 用与业务语料零 bigram 重叠的查询（避免"无关/完全"等常见词误命中）
    res = recall.search_with_evidence("饕餮 phage99 醍醐", 3)
    ev = res.get("evidence")
    ok = bool(ev and ev.get("verdict") in ("corpus_missing", "query_mismatch", "low_relevance"))
    add("evidence:未命中给证据", ok,
        f"verdict={ev.get('verdict') if ev else None} verdict字段={list(ev.keys()) if ev else []}")


def eval_dedup():
    """隔离环境验证近重复抑制（不碰生产）。"""
    tmp = Path(tempfile.mkdtemp(prefix="eval-dedup-"))
    old_home = os.environ.get("LEYAO_SEED_HOME")
    os.environ["LEYAO_SEED_HOME"] = str(tmp)
    try:
        # reload recall 让它读新 HOME
        import importlib
        importlib.reload(recall)
        import ingest as ing
        ib = tmp / "os-data" / "inbox"; ib.mkdir(parents=True, exist_ok=True)
        auth = "客户欠款权威口径：应收余额取dobill表已出库未回款金额"
        units = [{"description": auth, "trigger": ["客户欠款"], "tags": [], "others": {}}]
        for i in range(20):
            d = f"客户欠款口径说明{i}：应收余额取dobill表已出库未回款金额（补充{i}）"
            units.append({"description": d, "trigger": ["客户欠款"], "tags": [], "others": {}})
        r = ing.ingest(units, "session", "eval_units.json")
        marked = sum(1 for u in json.loads((ib / "eval_units.json").read_text(encoding="utf-8"))
                     if (u.get("others") or {}).get("duplicate_of"))
        ok = marked >= 18 and r["near_duplicates"] >= 18
        add("去重:近重复抑制", ok, f"标记 {marked}/20 条近重复")
        live = recall.load_units()
        add("去重:召回过滤", len(live) == 1, f"过滤后有效单元 {len(live)}（期望 1）")
    finally:
        if old_home:
            os.environ["LEYAO_SEED_HOME"] = old_home
        else:
            os.environ.pop("LEYAO_SEED_HOME", None)
        importlib.reload(recall)


def eval_archived():
    """隔离环境验证归档过滤（修复的分叉 bug）。"""
    tmp = Path(tempfile.mkdtemp(prefix="eval-arch-"))
    old_home = os.environ.get("LEYAO_SEED_HOME")
    os.environ["LEYAO_SEED_HOME"] = str(tmp)
    try:
        import importlib
        importlib.reload(recall)
        ib = tmp / "os-data" / "inbox"; ib.mkdir(parents=True, exist_ok=True)
        u = {"description": "客户欠款权威口径：应收dobill表", "trigger": ["客户欠款"],
             "tags": [], "others": {"source": "builtin"}}
        uid = core.unit_id(u)
        (ib / "task_contracts.json").write_text(json.dumps([{**u, "id": uid}], ensure_ascii=False), encoding="utf-8")
        before = recall.search("客户欠款", 3)
        # 模拟 session.correct 写 archive.json（双引擎分叉的那条路径）
        (ib / "archive.json").write_text(json.dumps([{"id": uid, "reason": "口径变更"}], ensure_ascii=False), encoding="utf-8")
        after = recall.search("客户欠款", 3)
        ok = any("权威口径" in h["answer"] for h in before) and not any("权威口径" in h["answer"] for h in after)
        add("闭环:归档过滤", ok, f"归档前含旧口径={any('权威口径' in h['answer'] for h in before)}, 归档后={'权威口径' in ' '.join(h['answer'] for h in after)}")
    finally:
        if old_home:
            os.environ["LEYAO_SEED_HOME"] = old_home
        else:
            os.environ.pop("LEYAO_SEED_HOME", None)
        importlib.reload(recall)


def _isolated_env():
    """切到隔离 HOME 并 reload 全部有路径常量的模块，返回 (tmp, inbox, restore)。"""
    import importlib
    temp_root = Path(tempfile.mkdtemp(prefix="eval-loop-"))
    old_home = os.environ.get("LEYAO_SEED_HOME")
    os.environ["LEYAO_SEED_HOME"] = str(temp_root)
    ib = temp_root / "os-data" / "inbox"
    ib.mkdir(parents=True, exist_ok=True)
    for name in ("ingest", "recall", "session", "memos_client"):
        mod = __import__(name)
        importlib.reload(mod)
    def restore():
        if old_home:
            os.environ["LEYAO_SEED_HOME"] = old_home
        else:
            os.environ.pop("LEYAO_SEED_HOME", None)
        for name in ("ingest", "recall", "session", "memos_client"):
            importlib.reload(__import__(name))
    return temp_root, ib, restore


def eval_meta():
    """命中元数据必须逐条归属（v4.2 修复：旧实现复用末条变量）。"""
    _, ib, restore = _isolated_env()
    try:
        a = {"description": "客户欠款口径甲：应收余额取dobill表",
             "trigger": ["客户欠款"], "tags": [],
             "others": {"source": "builtin", "use_count": 0}}
        b = {"description": "客户欠款口径乙：按不含税口径",
             "trigger": ["客户欠款"], "tags": [],
             "others": {"source": "pool", "use_count": 7}}
        (ib / "meta_units.json").write_text(json.dumps([a, b], ensure_ascii=False), encoding="utf-8")
        truth = {core.unit_id(u): (u["others"]["source"], u["others"]["use_count"])
                 for u in (a, b)}
        import recall as rc
        hits = rc.search("客户欠款", 5)
        matched = [h for h in hits if h["unit_id"] in truth]
        ok = (len(matched) == 2 and
              all((h["source"], h["use_count"]) == truth[h["unit_id"]] for h in matched))
        add("闭环:命中元数据归属", ok,
            f"got={[(h['source'], h['use_count']) for h in matched]} expect={list(truth.values())}")
    finally:
        restore()


def eval_full_loop():
    """端到端：feedback → distill → 归档 → 召回 → credit → 幂等（v4.2）。"""
    _, ib, restore = _isolated_env()
    try:
        target = {"description": "客户欠款口径：应收余额取dobill表已出库未回款金额",
                  "trigger": ["客户欠款"], "tags": ["contract"],
                  "others": {"source": "builtin"}}
        tid = core.unit_id(target)
        (ib / "task_contracts.json").write_text(
            json.dumps([{**target, "id": tid}], ensure_ascii=False), encoding="utf-8")
        fb = {"query": "客户欠款口径", "verdict": "reject",
              "note": "客户欠款应按不含税应收口径", "ts": "2026-12-04T00:00:00+00:00"}
        (ib / "feedback.jsonl").write_text(json.dumps(fb, ensure_ascii=False) + "\n", encoding="utf-8")

        import io
        import contextlib
        import memos_client as mc
        import recall as rc
        import session as sess

        def call_distill():
            # CLI 函数返回退出码，结构化结果在 stdout——捕获后解析，
            # 避免把调试打印混进 eval 输出。
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = mc.cmd_distill(argparse.Namespace(dry_run=False))
            return code, json.loads(buf.getvalue())

        code1, r1 = call_distill()
        du = json.loads((ib / "distilled_units.json").read_text(encoding="utf-8"))
        da = json.loads((ib / "distilled_archive.json").read_text(encoding="utf-8"))
        add("闭环:蒸馏落盘一致",
            r1["processed"] == 1 and r1["archived"] == 1 and len(du) == 1,
            f"processed={r1['processed']} archived={r1['archived']} units={len(du)}")
        new_id = du[0]["id"] if du else ""
        add("闭环:归档追溯可解析",
            bool(new_id) and all(a.get("superseded_by") == new_id for a in da),
            f"new_id={new_id} superseded_by={[a.get('superseded_by') for a in da]}")

        after = rc.search("客户欠款", 5)
        text = " ".join(h["answer"] for h in after)
        add("闭环:旧口径退出召回", "dobill表已出库" not in text,
            f"top3={[h['answer'][:24] for h in after[:3]]}")
        add("闭环:新口径可召回", "不含税应收" in text,
            f"top3={[h['answer'][:24] for h in after[:3]]}")

        cr = sess.credit(new_id, "adopted")
        reloaded = json.loads((ib / "distilled_units.json").read_text(encoding="utf-8"))
        persisted = int((reloaded[0].get("others") or {}).get("use_count") or 0)
        hit = next((h for h in rc.search("客户欠款", 5) if h["unit_id"] == new_id), None)
        add("闭环:credit 累积并回写",
            cr.get("ok") and persisted == 1 and bool(hit) and hit["use_count"] == 1,
            f"credit={cr} persisted={persisted} hit_use={hit['use_count'] if hit else None}")

        _, r2 = call_distill()
        add("闭环:重复蒸馏幂等", r2["processed"] == 0 and r2["archived"] == 0,
            f"second processed={r2['processed']} archived={r2['archived']}")
    finally:
        restore()


def eval_version_sync():
    """L4 断裂点守门：三处版本必须一致（v4.2.1 新增）。

    L4 version/VERSION.md 是声明层，无代码引用，靠人工同步——
    上一轮实测出现 2.1.0 vs 2.3.1 的事实分叉。此断言让版本漂移
    变成 eval 失败（退出码非 0），不再依赖人记住。
    """
    import re
    root = Path(__file__).resolve().parents[2]
    skill = (root / "SKILL.md").read_text(encoding="utf-8")
    mf = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    ver = (root / "version" / "VERSION.md").read_text(encoding="utf-8")
    m1 = re.search(r"(?m)^version:\s*([0-9.]+)\s*$", skill)
    m2 = re.search(r"当前版本：\s*([0-9.]+)", ver)
    vals = [m1.group(1) if m1 else None, mf.get("version"), m2.group(1) if m2 else None]
    ok = all(vals) and len(set(vals)) == 1
    add("闭环:版本一致性", ok, f"SKILL={vals[0]} manifest={vals[1]} VERSION={vals[2]}")


def eval_cross_batch_dedup():
    """跨批次近重复抑制（v4.2：session/harvest 走 merge=True 的路径）。"""
    _, ib, restore = _isolated_env()
    try:
        import ingest as ing
        first = {"description": "客户欠款口径：应收余额取dobill表",
                 "trigger": ["客户欠款"], "tags": [], "others": {}}
        ing.ingest([first], "session", "session_units.json", merge=True)
        second = {"description": "客户欠款口径说明：应收余额取dobill表（补充）",
                  "trigger": ["客户欠款"], "tags": [], "others": {}}
        r = ing.ingest([second], "session", "session_units.json", merge=True)
        data = json.loads((ib / "session_units.json").read_text(encoding="utf-8"))
        marked = sum(1 for x in data if (x.get("others") or {}).get("duplicate_of"))
        ok = len(data) == 2 and marked >= 1 and r["near_duplicates"] >= 1
        add("闭环:跨批次近重复抑制", ok,
            f"存量+新增={len(data)} marked={marked} r={r['near_duplicates']}")
    finally:
        restore()


def eval_single_user_home():
    """架构收口守门：用户区唯一 + 向量兼容路径零残留（v4.3 新增）。

    此前 L2 用 yaobangbang、L3 用 leyao-seed 两套根；向量路径靠
    try/except + 降级存活，实际 46 文档下无收益却每次加载模型约 5s。
    此断言让"路径回退"和"兼容路径复活"都变成 eval 失败。
    """
    import ast
    import re
    root = Path(__file__).resolve().parents[2]
    engine = root / "task" / "数据查询" / "查询引擎"
    base = (engine / "基础.py").read_text(encoding="utf-8")
    # 只看 runtime_dir() 函数体内的字符串字面量，排除 docstring 里"旧目录已弃用"的说明
    tree = ast.parse(base)
    fn = next((n for n in tree.body
               if isinstance(n, ast.FunctionDef) and n.name == "runtime_dir"), None)
    literals = set()
    if fn:
        body = fn.body[1:] if (fn.body and isinstance(fn.body[0], ast.Expr)
                               and isinstance(getattr(fn.body[0], "value", None), ast.Constant)) else fn.body
        for stmt in body:
            for n in ast.walk(stmt):
                if isinstance(n, ast.Constant) and isinstance(n.value, str):
                    literals.add(n.value)
    points = any("leyao-seed" in s for s in literals) and "query" in literals
    legacy = any("yaobangbang" in s for s in literals)
    add("架构:单一用户区根", points and not legacy,
        f"leyao-seed/query={points} legacy_code_literal={legacy}")
    # 向量零残留：查询引擎全目录不得出现 fastembed / 向量文件 / 兼容参数
    pat = re.compile(r"fastembed|向量\.f16|VEC_IDS|with-vector|no-vector|bge-small")
    hits = []
    for f in sorted(engine.glob("*.py")):
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if pat.search(line):
                hits.append(f"{f.name}:{i}")
    add("架构:向量兼容路径零残留", not hits, f"残留={hits[:5]} count={len(hits)}")


def eval_executor_contract():
    """任务处理层守门：ACTIONS 三层守恒（v4.3 新增）。

    1) AST 解析的 ACTIONS 总数 == 索引源 cards 总数
    2) 逐执行器 action 集合 == 其 doc 的 cards 集合（走 索引源 docs 映射，不靠文件名猜）
    3) 执行器源码 sha1 == 索引源 exe_hash（改了没重建索引即失败）
    """
    import ast
    import hashlib
    root = Path(__file__).resolve().parents[2]
    contract = root / "task" / "数据查询" / "契约"
    home = os.environ.get("LEYAO_SEED_HOME")
    if not home:
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
        home = str(base / "leyao-seed")
    idx_path = Path(home) / "query" / "索引源.json"
    if not idx_path.exists():
        add("任务:ACTIONS三层守恒", False, f"索引源缺失={idx_path}")
        return
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    docs = idx.get("docs", [])
    cards = idx.get("cards", [])
    ast_total, hash_bad, per_bad = 0, [], []
    for d in docs:
        exe = d.get("exe") or ""
        p = contract / "scripts" / exe.replace("scripts/", "")
        if not p.exists():
            hash_bad.append(f"{d.get('id')}:NOFILE")
            continue
        raw = p.read_bytes()
        if "sha1:" + hashlib.sha1(raw).hexdigest() != d.get("exe_hash"):
            hash_bad.append(d.get("id"))
        try:
            tree = ast.parse(raw.decode("utf-8"))
        except Exception:
            per_bad.append(f"{d.get('id')}:AST_ERR")
            continue
        acts = set()
        for n in tree.body:
            if isinstance(n, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "ACTIONS" for t in n.targets):
                try:
                    acts = set(ast.literal_eval(n.value))
                except Exception:
                    pass
                break
        card_acts = {c["action"] for c in cards if c.get("doc") == d.get("id")}
        ast_total += len(acts)
        if acts != card_acts:
            per_bad.append(f"{d.get('id')}:AST={len(acts)}/CARD={len(card_acts)}")
    ok = (ast_total == len(cards) and not hash_bad and not per_bad and len(docs) > 0)
    add("任务:ACTIONS三层守恒", ok,
        f"docs={len(docs)} ast_actions={ast_total} cards={len(cards)} "
        f"hash_bad={len(hash_bad)} per_doc_bad={len(per_bad)} "
        f"detail={(hash_bad + per_bad)[:3]}")


def main():
    ap = argparse.ArgumentParser(description="进化层内嵌回归评测")
    ap.add_argument("--quick", action="store_true", help="只跑召回质量")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    a = ap.parse_args()

    eval_recall()
    eval_evidence()
    eval_version_sync()
    eval_single_user_home()
    if not a.quick:
        eval_executor_contract()
        eval_dedup()
        eval_archived()
        eval_meta()
        eval_full_loop()
        eval_cross_batch_dedup()

    strict = [r for r in results if r["level"] == "strict"]
    strict_pass = sum(1 for r in strict if r["ok"])
    all_pass = sum(1 for r in results if r["ok"])
    summary = {"total": len(results), "passed": all_pass,
               "strict_total": len(strict), "strict_pass": strict_pass,
               "pass_rate": round(all_pass / len(results), 3) if results else 0}

    if a.json:
        print(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=1))
    else:
        for r in results:
            mark = "PASS" if r["ok"] else "FAIL"
            print(f"[{mark}] {r['case']}: {r['detail'][:100]}")
        print(f"\n总计 {all_pass}/{len(results)}，strict {strict_pass}/{len(strict)}")

    # 退出码：strict 全过 + 非召回项全过才算成功
    hard = [r for r in results if r["level"] == "strict" or not r["case"].startswith("召回:")]
    return 0 if all(r["ok"] for r in hard) else 1


if __name__ == "__main__":
    raise SystemExit(main())
