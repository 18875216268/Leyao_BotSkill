#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自我进化层断链修复桥（阶段B / B3）：feedback→credit 与 undo 回滚。

榫卯原则：
- 不修改任何既有写者；只新增本模块，走 eventstore 单一通道。
- feedback→credit：把 adopt 反馈桥接到 credit 记账（原 adopt 是死信，无消费者）。
- undo：disable 的逆操作，追加补偿事件（不是物理删历史），可真正回滚。

零依赖、纯标准库、Windows 兼容。
"""
from __future__ import annotations
import sys
import json
from pathlib import Path

# CLI 直跑时的 sys.path 引导（与 disable.py / session.py 同构）
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (HERE, str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, str(_p))

import eventstore  # noqa: E402
from resources import paths  # noqa: E402


def bridge_feedback_to_credit() -> dict:
    """把 feedback.jsonl 中带 unit_id 且 verdict=adopt 的记录桥接为 credit 事件。

    兼容性：旧反馈无 unit_id 则跳过（不臆造）；已桥接的按 q+unit_id 幂等去重。
    """
    fb_path = paths.feedback_file()
    if not fb_path.exists():
        return {"ok": True, "bridged": 0, "reason": "no_feedback"}
    lines = [l for l in fb_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    events = eventstore.read_all()
    done = {e.get("sig") for e in events if e.get("type") == "credit_apply"}
    to_apply = []
    for line in lines:
        try:
            fb = json.loads(line)
        except json.JSONDecodeError:
            continue
        uid = fb.get("unit_id")
        if fb.get("verdict") != "adopt" or not uid:
            continue  # 旧反馈无 unit_id 或 reject：reject 仍由 distill 消费
        sig = f"{uid}|{fb.get('query','')}"
        if sig in done:
            continue
        to_apply.append({"type": "credit_apply", "unit_id": uid, "sig": sig,
                         "verdict": "adopted", "note": "feedback bridge"})
    if to_apply:
        eventstore.commit(to_apply)
    return {"ok": True, "bridged": len(to_apply)}


@eventstore.when("credit_apply")
def _credit_apply(st, e):
    """投影：把 use_count 增 1 写回来源文件（按 unit_id 定位）。"""
    uid = e["unit_id"]
    for name, data in list(st.items()):
        if not name.endswith(".json") or name == "archive.json":
            continue
        if not isinstance(data, list):
            continue
        for u in data:
            if isinstance(u, dict) and u.get("id") == uid:
                others = u.setdefault("others", {})
                others["use_count"] = int(others.get("use_count") or 0) + 1
                return


def undo_disable(unit_ident: str) -> dict:
    """disable 的逆操作：追加补偿事件，从 archive.json 移除对应 tombstone。

    历史事件不删除（append-only）；通过 upsert_file 投影出去掉 tombstone 的新状态。
    """
    # 解析目标 id（精确 id 匹配；description 子串只在唯一时接受，与 disable 一致）
    archive_path = paths.archive_file()
    entries = json.loads(archive_path.read_text(encoding="utf-8")) if archive_path.exists() else []
    target = None
    for a in entries:
        if a.get("id") == unit_ident:
            target = a.get("id"); break
    if not target:
        return {"ok": False, "error": "tombstone_not_found", "ident": unit_ident}
    remaining = [a for a in entries if a.get("id") != target]
    eventstore.commit([{"type": "upsert_file", "file": "archive.json", "units": remaining}])
    return {"ok": True, "undone": target, "physical_delete": False}


# unregister 对称别名
def redo_enable(unit_ident: str) -> dict:
    return undo_disable(unit_ident)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="自我进化层断链修复桥")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("bridge-feedback")
    p_undo = sub.add_parser("undo")
    p_undo.add_argument("ident")
    a = ap.parse_args()
    r = bridge_feedback_to_credit() if a.cmd == "bridge-feedback" else undo_disable(a.ident)
    print(json.dumps(r, ensure_ascii=False, indent=1))
