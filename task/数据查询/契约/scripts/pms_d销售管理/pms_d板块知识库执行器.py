#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_d板块知识库.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_d板块知识库.md"
FOLDER="pms_d销售管理"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS={
 "search": {
  "method": "GET",
  "path": "",
  "content_type": "json",
  "source": "pms_d板块知识库.md",
  "local": True
 }
}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
    }))
