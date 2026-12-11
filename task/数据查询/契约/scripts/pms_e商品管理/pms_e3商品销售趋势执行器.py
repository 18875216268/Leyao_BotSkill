#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_e3商品销售趋势.md 文档级执行器（薄包装；契约见 references 文档，实现见共享核心）。
仅覆盖销量/销售额趋势；商品档案与反查见 pms_e1，平台/市场行情见 pms_e2。
"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_e3商品销售趋势.md"
FOLDER="pms_e商品管理"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
TRIGGERS=[
    "销售趋势", "销量趋势", "销售额趋势", "某商品卖得好不好",
    "近7天销量", "商品销量图", "销量统计图", "品种销售统计", "getVarietySaleStatistics",
]
ACTIONS = {
    'getVarietySaleStatistics': {'method': 'POST',
                                 'path': '/api/Statistics/getVarietySaleStatistics/v393',
                                 'content_type': 'json', 'source': 'pms_e3商品销售趋势.md'},
    'getProvDrugCodesFromDrugId': {'method': 'POST',
                                   'path': '/api/drugs/getProvDrugCodesFromDrugId/v394',
                                   'content_type': 'form', 'source': 'pms_e3商品销售趋势.md'},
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
