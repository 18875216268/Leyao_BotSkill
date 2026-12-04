#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L2 任务层语义 → OS 注册

把契约/执行器/方法论的"语义"转成统一可描述单元写入 OS inbox。
本体（py 代码/SQL 精确表/原文）留在 L2，OS 只存描述+指针。
"""
from __future__ import annotations
import argparse
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parent.parent / "task"
USER_HOME = Path(os.environ.get("LEYAO_SEED_HOME") or
                 (Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "leyao-seed"))
QUEUE = USER_HOME / "os-data" / "inbox"
QUEUE.mkdir(parents=True, exist_ok=True)


def parse_frontmatter(text: str) -> tuple[str, str]:
    """从 main.md/契约文档抽 description（§2 适用）和 procedure（§4 名词）。"""
    m = re.search(r"## 2\.[^\n]*\n(.*?)(?=\n## 3\.)", text, re.S)
    desc = re.sub(r"[|\-`>#*]", " ", m.group(1)).strip()[:300] if m else ""
    m2 = re.search(r"## 4\.[^\n]*\n(.*?)(?=\n## 5\.)", text, re.S)
    proc = re.sub(r"[|\-`>#*]", " ", m2.group(1)).strip()[:2000] if m2 else ""
    return desc, proc


def make_unit(name: str, desc: str, proc: str, path: str, tags: list) -> dict:
    return {
        "description": desc or name,
        "trigger": [name],
        "payload": proc,
        "tags": tags,
        "others": {"source": "task-layer", "path": path},
    }


def collect_contracts() -> list:
    """15 板块 main.md → textual 单元。"""
    units = []
    for f in sorted((TASK / "数据查询" / "契约" / "references").glob("*/main.md")):
        board = f.parent.name
        desc, proc = parse_frontmatter(f.read_text(encoding="utf-8", errors="replace"))
        units.append(make_unit(f"{board}_口径", desc, proc, str(f.relative_to(TASK)), ["contract", "口径", board]))
    return units


def collect_executors() -> list:
    """46 执行器 → skill_mem 单元（scripts 存路径，不存代码）。"""
    units = []
    for f in sorted((TASK / "数据查询" / "契约" / "scripts").rglob("*执行器.py")):
        doc = re.search(r'DOC\s*=\s*["\']([^"\']+)', f.read_text(encoding="utf-8", errors="replace"))
        name = doc.group(1).replace(".md", "") if doc else f.stem
        units.append(make_unit(
            name, f"调用 {name} 执行器取数", "",
            str(f.relative_to(TASK)),
            ["executor", f.stem.split("执行器")[0]],
        ))
    return units


def collect_resources() -> list:
    """方法论根文件 → skill_mem 单元。

    关键：不能只取 text[:200]——核心概念（如"人货场""五段三层"）常在文件中部，
    取开头 200 字会让这些方法论永远搜不到（实测方法论类 hit@5=0%）。
    改为逐文件生成多个单元：一个概览 + 每个关键标题/术语行各一个单元。
    """
    units = []
    # 递归扫描：概念索引在子目录（如 经典思维模型/index.md），只扫根会漏（实测"人货场"搜不到）
    candidates = sorted((TASK / "扩展资源" / "方法论").rglob("*.md"))
    for f in candidates:
        # 103 个思维模型正文是通用知识，不注册（会稀释业务召回）；只收 index 类导航文件
        if f.parent.name == "经典思维模型" and f.stem != "index":
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        rel = str(f.relative_to(TASK))
        # 概览单元
        units.append(make_unit(f.stem, text[:200].replace("\n", " "), text[:1500],
                               rel, ["methodology"]))
        # 关键概念行：标题(#/##/###)、加粗术语(**xxx**)、编号条目
        seen = set()
        for line in text.split("\n"):
            line = line.strip()
            if len(line) < 4 or len(line) > 160:
                continue
            # 只收标题和加粗术语——编号条目太多会稀释业务召回（实测注册1456单元使术语hit@1从50%掉到25%）
            is_key = (line.startswith("#") or
                      (line.startswith("**") and line.endswith("**")))
            if not is_key:
                continue
            clean = re.sub(r"[|`>#*]", " ", line).strip()
            if len(clean) < 4 or clean in seen:
                continue
            seen.add(clean)
            units.append(make_unit(f"{f.stem}-{clean[:20]}", clean[:200], clean,
                                   rel, ["methodology", "concept"]))
    return units


def collect_contract_details() -> list:
    """契约全文细节层：自动提取高价值段落，零人工维护。

    解决"口语表述搜不到"的通用方案：不写同义词表，而是把原文里所有
    术语定义/错误码/强制规则/字段口径段落都注册进来。新增板块或功能时，
    重跑本脚本即自动覆盖——不需要手工维护任何映射。

    细节层写入 task_details.json，与主层分离，避免稀释概念级召回。
    """
    # 高价值行特征（通用规则，不针对任何具体词）
    PATTERNS = [
        r"术语[:：]", r"定义[:：]", r"口径", r"错误码|\b\d{5}\b",
        r"强制|必须|不能|禁止|注意|⚠", r"公式|\s=\s", r"`[a-zA-Z_]{4,}`",
    ]
    units, seen = [], set()
    for f in sorted((TASK / "数据查询" / "契约" / "references").rglob("*.md")):
        board = f.parent.name
        rel = str(f.relative_to(TASK))
        for line in f.read_text(encoding="utf-8", errors="replace").split("\n"):
            s = line.strip()
            if len(s) < 12 or len(s) > 300:
                continue
            if s.startswith(("#", "---", "```", "|")):
                continue
            if re.search(r"\b[0-9a-f]{20,}\b", s):  # 卡片ID行，无语义
                continue
            if not any(re.search(p, s) for p in PATTERNS):
                continue
            clean = re.sub(r"[|`*]", " ", s).strip()
            if clean in seen:
                continue
            seen.add(clean)
            units.append(make_unit(clean[:40], clean[:300], clean, rel,
                                   ["detail", board]))
    return units


def main() -> int:
    ap = argparse.ArgumentParser(description="L2 语义注册到 OS")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    groups = {
        "contracts": collect_contracts(),
        "executors": collect_executors(),
        "resources": collect_resources(),
        "details": collect_contract_details(),  # 全文细节层，自动随资产更新
    }
    # 统一走 ingest 入口：内置知识 = 预先跑过 ingest 的种子，与使用沉淀同机制
    import sys
    sys.path.insert(0, str(HERE.parent / "runtime"))
    from ingest import ingest as do_ingest
    ingest_stats = {}
    for name, units in groups.items():
        ingest_stats[name] = do_ingest(units, "builtin", f"task_{name}.json",
                                       dry_run=a.dry_run)
    print(json.dumps({"ok": True,
                      "counts": {k: len(v) for k, v in groups.items()},
                      "ingest": {k: {"written": v["written"], "source": v["source"]}
                                 for k, v in ingest_stats.items()},
                      "queue": str(QUEUE)}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
