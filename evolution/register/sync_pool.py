#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""两池知识 → OS 库同步（每天首次调用）

策略（按 tier 区别）：
  inject  — authority 权威池，全量灌入
  session — reference 沉淀池，quality>=0.7 才灌
  云智库  — 不灌（L2 执行器按需查）

每条带 pool_id/tier/trust/hit_count 元数据 → OS 召回后可回池核验。
"""
from __future__ import annotations
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KERNEL = HERE.parent / "kernel"
LOADER = HERE.parent / "loader" / "scripts"
sys.path.insert(0, str(LOADER))
sys.path.insert(0, str(HERE.parent / "runtime"))
import pool as pool_api  # noqa: E402 — 取全文用
from ingest import ingest as do_ingest  # noqa: E402 — 统一入口

POOL_ENDPOINT = "https://lyzsk.cfdaili.top/api/pool"
USER_HOME = Path(__import__("os").environ.get("LEYAO_SEED_HOME") or
                 (Path(__import__("os").environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "leyao-seed"))
QUEUE = USER_HOME / "os-data" / "inbox"
QUEUE.mkdir(parents=True, exist_ok=True)


def fetch_tiers(limit: int) -> dict:
    """调 loader hub sync 拿两 tier 增量。"""
    r = subprocess.run(
        [sys.executable, str(LOADER / "hub.py"), "sync", "--limit", str(limit)],
        capture_output=True, text=True, timeout=90,
    )
    # hub emit 输出多行缩进 JSON（不是单行），解析整个 stdout
    try:
        return json.loads(r.stdout)
    except Exception:
        return {"ok": False, "error": (r.stderr or r.stdout)[:200]}


def enrich_content(items: list, endpoint: str = POOL_ENDPOINT) -> int:
    """index 只有标题，按 id 分批取全文补进 content 字段（每批≤50）。

    返回成功补齐的条数。失败不阻断——保留标题，如实标注。
    """
    ids = [str(x.get("id")) for x in items if x.get("id")]
    by_id = {}
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        try:
            r = pool_api.fetch_by_ids(endpoint, batch, timeout=25)
            for it in r.get("items", []):
                by_id[str(it.get("id"))] = it.get("content") or ""
        except Exception:
            continue
    filled = 0
    for x in items:
        content = by_id.get(str(x.get("id")))
        if content:
            x["content"] = content
            filled += 1
        else:
            x.setdefault("content", "")
    return filled


def to_unit(item: dict, tier: str) -> dict:
    """转成统一可描述单元（OS 开放模型）。

    关键：把正文并入 description 和 trigger——query 检索的是这两个字段，
    payload 只是存档。正文不进检索字段 = 池知识搜不到。
    """
    title = (item.get("title") or "").strip()
    content = (item.get("content") or "").strip()
    # 检索文本 = 标题 + 正文（正文截断到 800 字，防长文档偏置）
    searchable = (title + " " + content)[:800].strip()
    return {
        "description": searchable,
        "trigger": [title, content[:200]] if content else [title],
        "tags": [tier, item.get("category", "knowledge"), "pool"],
        "others": {
            "pool_id": str(item.get("id") or ""),
            "tier": tier,
            "trust": item.get("trust", ""),
            "hit_count": item.get("hit_count", 0),
            "quality_score": item.get("quality_score", 0),
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="两池知识同步到 OS")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--dry-run", action="store_true", help="只统计不落盘")
    a = ap.parse_args()

    r = fetch_tiers(a.limit)
    if not r.get("ok"):
        print(json.dumps({"ok": False, "error": r.get("error")}, ensure_ascii=False))
        return 1

    stats = {}
    for tier, blk in r.get("tiers", {}).items():
        if not blk.get("ok"):
            stats[tier] = {"error": blk.get("error")}
            continue
        items = blk.get("items", [])
        filled = enrich_content(items) if items else 0  # 补全文（index 只有标题）
        units = [to_unit(x, tier) for x in items]
        stats[tier] = {"total": blk.get("total"), "units": len(units),
                       "content_filled": filled}
        # 统一走 ingest 入口：两池知识与内置/沉淀同机制，只是 source 不同
        ir = do_ingest(units, "pool", f"pool_{tier}.json", dry_run=a.dry_run)
        stats[tier]["ingest_written"] = ir["written"]

    print(json.dumps({"ok": True, "stats": stats, "queue": str(QUEUE)}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
