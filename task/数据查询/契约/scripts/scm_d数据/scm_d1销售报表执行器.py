#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_d1销售报表.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="scm_d1销售报表.md"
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
           'source': 'scm_d1销售报表',
           'alias': True},
 'getPriceTypes': {'method': 'POST',
                   'path': '/scm-goods/wholesaleDrug/getPriceTypes',
                   'content_type': 'json',
                   'source': 'scm_d1销售报表.md'},
 'getWarehouseListByProviderId': {'method': 'POST',
                                  'path': '/scm-goods/provider/getWarehouseListByProviderId',
                                  'content_type': 'json',
                                  'source': 'scm_d1销售报表.md'},
 'getStoreGroupList': {'method': 'POST',
                       'path': '/scm-goods/wholesaleDrug/getStoreGroupList',
                       'content_type': 'json',
                       'source': 'scm_d1销售报表.md'},
 'getProviderLoginInfo': {'method': 'POST',
                          'path': '/scm-base/provider/getProviderLoginInfo',
                          'content_type': 'json',
                          'source': 'scm_d1销售报表.md'},
 'export_activity': {'path': '/scm-goods/saleReport/suppliersDateMonthWeekAreaActivityExport',
                     'method': 'POST',
                     'content_type': 'json',
                     'defaults': {'groupEnum': 'DAY'}},
 'export_drugstore': {'path': '/scm-goods/saleReport/suppliersDrugstoreTableExport',
                      'method': 'POST',
                      'content_type': 'json',
                      'defaults': {'groupEnum': 'PHARMACY'}},
 'export_visitor': {'path': '/scm-goods/saleReport/exportVisitorData',
                    'method': 'POST',
                    'content_type': 'json',
                    'defaults': {}}}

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