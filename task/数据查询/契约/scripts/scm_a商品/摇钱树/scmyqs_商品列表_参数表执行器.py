#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scmyqs_商品列表_参数表.md 文档级执行器（从摇钱树聚合器拆分；action 1 个）"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent  # scripts/
ENGINE = HERE.parent.parent.parent.parent / '查询引擎'
if not (ENGINE / '执行器核心.py').exists():
    raise SystemExit(f"找不到查询引擎（从 {HERE} 定位）")
sys.path.insert(0, str(ENGINE))
from 执行器核心 import main

DOC="scmyqs_商品列表_参数表.md"
FOLDER="scm_a商品"
SYSTEM="scm"
ACCOUNT_TYPE = "摇钱树"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
_board_dir = ROOT / FOLDER
_sub = HERE.relative_to(_board_dir) if HERE != _board_dir else None
DOC_PATH = ((ROOT.parent / "references" / FOLDER / _sub / DOC) if _sub
            else (ROOT.parent / "references" / FOLDER / DOC))
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "goodsOnShelves", "version": "1.0.3"}
# 编辑记录（上架修改记录）的公共入参：ex 必须 shelfModificationRecord，日期默认近一月
LOG_DEFAULTS = {
 "ex": "shelfModificationRecord", "account": "", "drugInfo": "",
 "startTime": "@days_ago_30", "endTime": "@today", "field": "",
 "instrumentGroupId": None, "provDrugCode": "", "source": "", "wholesaleId": "",
}

ACTIONS = {
 'getPriceTypes': {'method': 'POST', 'path': '/scm-goods/wholesaleDrug/getPriceTypes', 'content_type': 'json', 'source': 'scmyqs_商品列表_参数表.md', 'scope': '通用'},
}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM, "account_type": ACCOUNT_TYPE,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
        "common":COMMON,
    }))
