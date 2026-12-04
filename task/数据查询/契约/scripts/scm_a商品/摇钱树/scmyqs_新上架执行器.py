#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scmyqs_新上架.md 文档级执行器（从摇钱树聚合器拆分；action 3 个）"""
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

DOC="scmyqs_新上架.md"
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
 'addWholesale': {'method': 'POST', 'path': '/scm-goods/wholesaleDrug/addWholesale', 'content_type': 'json', 'source': 'scmyqs_新上架.md', 'scope': '通用'},
 'freeShipping_addWholesale': {'method': 'POST', 'path': '/scm-goods/freeShipping/addWholesale', 'content_type': 'json', 'source': 'scmyqs_新上架.md', 'scope': '通用'},
 'add': {'method': 'POST', 'path': '/scm-goods/wholesaleDrugVideo/add', 'content_type': 'json', 'source': 'scmyqs_新上架.md', 'scope': '仅自营（摇钱树行内「更多」只有 限时特价/上传药检/查看追溯码，无视频入口）', 'delegate_hint': '商品视频为自营专属能力，摇钱树无 UI 入口。请用自营账号执行器。'},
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
