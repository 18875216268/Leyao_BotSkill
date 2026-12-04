#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_d3品种分析.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="scm_d3品种分析.md"
FOLDER="scm_d数据"
SYSTEM="scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "goodsOnShelves", "version": "1.0.3"}
ACTIONS = {'query': {'method': 'POST',
           'path': '/scm-goods/wholesaleDrug/getProviderInfo4List2',
           'content_type': 'json',
           'source': 'scm_d3品种分析',
           'alias': True},
 'getPriceTypes': {'method': 'POST',
                   'path': '/scm-goods/wholesaleDrug/getPriceTypes',
                   'content_type': 'json',
                   'source': 'scm_d3品种分析.md'},
 'getWarehouseListByProviderId': {'method': 'POST',
                                  'path': '/scm-goods/provider/getWarehouseListByProviderId',
                                  'content_type': 'json',
                                  'source': 'scm_d3品种分析.md'},
 'getStoreGroupList': {'method': 'POST',
                       'path': '/scm-goods/wholesaleDrug/getStoreGroupList',
                       'content_type': 'json',
                       'source': 'scm_d3品种分析.md'},
 'getProviderLoginInfo': {'method': 'POST',
                          'path': '/scm-base/provider/getProviderLoginInfo',
                          'content_type': 'json',
                          'source': 'scm_d3品种分析.md'},
 'getChildAreas': {'method': 'POST',
                   'path': '/scm-order/afterSaleBase/getChildAreas',
                   'content_type': 'json',
                   'source': 'scm_d3品种分析.md',
                   'desc': '省→市→区级联（R13）',
                   'defaults': {'parentId': 0},
                   'note': '文档 L73 的正确路径；原 /scm-goods/drugsStat/getChildAreas 实测 404'},
 'export_drugs_stat': {'path': '/scm-goods/drugsStat/exportSaleReportDrugsStat',
                       'method': 'POST',
                       'content_type': 'json',
                       'defaults': {'exportType': 0}},
 'export_after_sale': {'path': '/scm-goods/drugsStat/exportDrugsStatList',
                       'method': 'POST',
                       'content_type': 'json',
                       'defaults': {'exportType': 0}},
 'export_buy_car': {'path': '/scm-goods/drugsStat/exportBuyCarStat',
                    'method': 'POST',
                    'content_type': 'json',
                    'defaults': {'tab': 2}}}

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