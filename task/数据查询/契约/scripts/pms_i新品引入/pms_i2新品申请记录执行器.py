#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_i2新品申请记录.md 文档级执行器（薄包装；契约见 references 文档，实现见共享核心）。
覆盖已提交的新品引入申请记录查询；搜索选品见 pms_i1，行情/趋势见 pms_e2/e3。
"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_i2新品申请记录.md"
FOLDER="pms_i新品引入"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
TRIGGERS=[
    "申请记录", "引入申请列表", "我的申请", "待审核申请", "待审核申请有哪些",
    "已拒绝申请", "引入审批记录", "新品申请", "新品待审核", "新品引入申请记录",
]
ACTIONS = {
    'newDrugApplyList': {'method': 'POST',
                         'path': '/api/drugs/newDrugApplyList/v424',
                         'content_type': 'form', 'source': 'pms_i2新品申请记录.md'},
}
WRITE_ACTIONS = {k: False for k in ACTIONS}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
        "write_actions":WRITE_ACTIONS,
    }))
