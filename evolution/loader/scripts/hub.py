#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""两池客户端 · 唯一入口（精简版）

新架构下 loader 只做两件事：
  sync  — 从公共池两 tier（inject/session）取增量，交 register 灌 OS
  read  — 按 pool_id 回池读全文（OS 召回规则类条目后的权威核验）

云智库不在此——它由 L2 的 ly_b1云智库API执行器.py 提供（15 action）。
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pool
import registry as reg
from common import emit


def _endpoint(asset: dict | None = None) -> str:
    data = reg.load()
    a = asset or next((x for x in data.get("assets", []) if x.get("id") == "ops-pool"), None)
    if not a:
        raise SystemExit("registry 无 ops-pool 资产")
    return a.get("endpoint", "")


def cmd_sync(args) -> int:
    """从两 tier 取索引增量；输出待灌 OS 的条目清单（由 register 消费）。"""
    ep = _endpoint()
    result = {"ok": True, "endpoint": ep, "tiers": {}}
    for tier in ("inject", "session"):
        try:
            idx = pool.index_list(ep, limit=args.limit, tier=tier)
            items = idx.get("items", [])
            if tier == "session":
                # session 是 reference 级，低质量跳过
                items = [x for x in items if float(x.get("quality_score") or 0) >= 0.7]
            result["tiers"][tier] = {
                "ok": True,
                "total": idx.get("total", len(items)),
                "items": items,
            }
        except Exception as e:
            result["tiers"][tier] = {"ok": False, "error": str(e)[:120]}
    emit(result)
    return 0


def cmd_read(args) -> int:
    """按 pool_id 回池读全文——OS 召回后的权威核验入口。"""
    ep = _endpoint()
    ids = [x.strip() for x in args.pool_id.split(",") if x.strip()]
    try:
        r = pool.fetch_by_ids(ep, ids)
        emit({"ok": True, "requested": ids, "items": r.get("items", [])})
    except Exception as e:
        emit({"ok": False, "error": str(e)[:120], "requested": ids})
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="两池客户端（sync 取数 / read 核验）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_sync = sub.add_parser("sync", help="从两 tier 取增量，交 register 灌 OS")
    p_sync.add_argument("--limit", type=int, default=200, help="单 tier 索引上限")
    p_sync.set_defaults(fn=cmd_sync)
    p_read = sub.add_parser("read", help="按 pool_id 回池读全文（权威核验）")
    p_read.add_argument("--pool-id", required=True, help="池条目 id，多个逗号分隔")
    p_read.set_defaults(fn=cmd_read)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
