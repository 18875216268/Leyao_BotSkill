#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_i1新品搜索选品.md 文档级执行器（薄包装；契约见 references 文档，实现见共享核心）。
覆盖药师帮平台全量商品的搜索选品与候选详情；申请记录见 pms_i2，行情/趋势见 pms_e2/e3。
"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_i1新品搜索选品.md"
FOLDER="pms_i新品引入"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
TRIGGERS=[
    "新品引入", "选品", "搜索商品", "平台全量商品", "未引入商品",
    "候选商品", "候选商品详情", "候选商品基础信息", "查看候选基础信息", "查平台有哪些商品", "新品搜索", "引入选品",
]
ACTIONS = {
    'getNewDrugSearchList': {'method': 'POST',
                             'path': '/pms-main/newDrugApply/getNewDrugSearchList/v1890',
                             'content_type': 'json', 'source': 'pms_i1新品搜索选品.md'},
    'getNewDrugDetail': {'method': 'POST',
                         'path': '/pms-main/newDrugApply/getNewDrugDetail/v1890',
                         'content_type': 'json', 'source': 'pms_i1新品搜索选品.md'},
    'getApplyCatList': {'method': 'POST',
                        'path': '/pms-main/newDrugApply/getApplyCatList/v1890',
                        'content_type': 'json', 'source': 'pms_i1新品搜索选品.md'},
    'getUnitWeightGross': {'method': 'POST',
                           'path': '/pms-main/newDrugApply/getUnitWeightGross/v1890',
                           'content_type': 'json', 'source': 'pms_i1新品搜索选品.md'},
    'getNewDrugApplyCompletedCount': {'method': 'POST',
                                      'path': '/pms-main/newDrugApply/getNewDrugApplyCompletedCount/v1890',
                                      'content_type': 'json', 'source': 'pms_i1新品搜索选品.md'},
    'newDrugApplyTip': {'method': 'POST',
                        'path': '/pms-main/newDrugApply/newDrugApplyTip/v1890',
                        'content_type': 'json', 'source': 'pms_i1新品搜索选品.md'},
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
