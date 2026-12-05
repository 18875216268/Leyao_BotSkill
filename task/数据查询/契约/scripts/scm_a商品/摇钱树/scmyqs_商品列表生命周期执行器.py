#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scmyqs_商品列表生命周期.md 文档级执行器（从摇钱树聚合器拆分；action 5 个）"""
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

DOC="scmyqs_商品列表生命周期.md"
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
 'batchPause': {'method': 'POST', 'path': '/scm-goods/WholesaleDrugES2/batchPause', 'content_type': 'json', 'source': 'scmyqs_商品列表生命周期.md', 'scope': '仅摇钱树（自营不生效，请按 PMS 活动管理及其执行器处理）', 'delegate_hint': '自营为软成功（rc=0 但不生效）。请用 pms_d3 --action cancelAudit / 其文档 §3.2（W1）'},
 'pause': {'method': 'POST', 'path': '/scm-goods/WholesaleDrugES2/pause', 'content_type': 'json', 'source': 'scmyqs_商品列表生命周期.md', 'scope': '仅摇钱树（自营不生效，请按 PMS 活动管理及其执行器处理）', 'delegate_hint': '自营账号被自动运营接管（40003 或软成功）。请用 pms_d3商品活动管理执行器 --action cancelAudit 或见其文档 §3.2（W1 update_status）'},
 'batchRestart': {'method': 'POST', 'path': '/scm-goods/WholesaleDrugES2/batchRestart', 'content_type': 'json', 'source': 'scmyqs_商品列表生命周期.md', 'scope': '仅摇钱树（自营不生效，请按 PMS 活动管理及其执行器处理）', 'delegate_hint': '自营无效。请用 pms_d3 其文档 §3.2（W1 update_status，status=2）'},
 'batchEnd': {'method': 'POST', 'path': '/scm-goods/WholesaleDrugES2/batchEnd', 'content_type': 'json', 'source': 'scmyqs_商品列表生命周期.md', 'scope': '仅摇钱树（自营不生效，请按 PMS 活动管理及其执行器处理）', 'delegate_hint': '自营无效。请用 pms_d3 其文档 §3.2（W1 update_status）'},
 'es2_changeBindStatus': {'method': 'POST', 'path': '/scm-goods/WholesaleDrugES2/changeBindStatus', 'content_type': 'json', 'source': 'scmyqs_商品列表生命周期.md', 'desc': '变更绑定状态', 'note': '由 SCM 前端 JS 逆向补全（main-ebcb9486.js）', 'scope': '通用'},
}

# 显式写操作覆盖：生命周期动作全部会改服务端状态，必须 --confirm-write
WRITE_ACTIONS = {
    "batchPause": True, "pause": True,
    "batchRestart": True, "batchEnd": True,
    "es2_changeBindStatus": True,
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
        "write_actions":WRITE_ACTIONS,
    }))
