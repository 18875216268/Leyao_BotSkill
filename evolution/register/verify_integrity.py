#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""资产完整性校验：确认 L2 核心资产在位（注册前守门）。"""
from __future__ import annotations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parent.parent / "task"


def main() -> int:
    checks = {
        "契约文档(板块main)": list((TASK / "数据查询" / "契约" / "references").glob("*/main.md")),
        "执行器": list((TASK / "数据查询" / "契约" / "scripts").rglob("*执行器.py")),
        "登录器": list((TASK / "数据查询" / "契约" / "auth").glob("*_0登录器.py")),
        "查询引擎": list((TASK / "数据查询" / "查询引擎").glob("*.py")),
        "数据区": list((TASK / "数据查询" / "数据区").glob("*.sql")),
        "方法论": list((TASK / "扩展资源" / "方法论").glob("*.md")),
    }
    report = {k: len(v) for k, v in checks.items()}
    ok = (len(checks["契约文档(板块main)"]) >= 15 and
          len(checks["执行器"]) >= 40 and
          len(checks["登录器"]) >= 4 and
          len(checks["查询引擎"]) >= 8 and
          len(checks["数据区"]) >= 2)
    print(json.dumps({"ok": ok, "counts": report}, ensure_ascii=False, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
