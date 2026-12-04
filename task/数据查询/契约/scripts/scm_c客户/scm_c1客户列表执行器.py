#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_c1客户列表.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="scm_c1客户列表.md"
FOLDER="scm_c客户"
SYSTEM="scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "OldCustomerManagement", "version": "1.0.3"}
ACTIONS = {'detail': {'method': 'POST',
            'path': '/scm-goods/areaGroup/getAreaCode',
            'content_type': 'json',
            'source': 'scm_c1客户列表.md'},
 'getAvailableStoretype': {'method': 'POST',
                           'path': '/scm-goods/areaGroup/getAvailableStoretype',
                           'content_type': 'json',
                           'source': 'scm_c1客户列表.md'},
 'list': {'method': 'POST', 'path': '/scm-order/crm/list', 'content_type': 'json', 'source': 'scm_c1客户列表.md'},
 'getFansNum': {'method': 'POST',
                'path': '/scm-order/crm/getFansNum',
                'content_type': 'json',
                'source': 'scm_c1客户列表.md'},
 'getVisitTimes': {'method': 'POST',
                   'path': '/scm-order/crm/getVisitTimes',
                   'content_type': 'json',
                   'source': 'scm_c1客户列表.md'},
 'getOrderUserNum': {'method': 'POST',
                     'path': '/scm-order/crm/getOrderUserNum',
                     'content_type': 'json',
                     'source': 'scm_c1客户列表.md'},
 'getProStoreGroupList': {'method': 'POST',
                          'path': '/scm-order/crm/getProStoreGroupList',
                          'content_type': 'json',
                          'source': 'scm_c1客户列表.md'},
 'getProviderInfo4List2': {'method': 'POST',
                           'path': '/scm-goods/wholesaleDrug/getProviderInfo4List2',
                           'content_type': 'json',
                           'source': 'scm_c1客户列表.md'},
 'getPriceTypes': {'method': 'POST',
                   'path': '/scm-goods/wholesaleDrug/getPriceTypes',
                   'content_type': 'json',
                   'source': 'scm_c1客户列表.md'},
 'getWarehouseListByProviderId': {'method': 'POST',
                                  'path': '/scm-goods/provider/getWarehouseListByProviderId',
                                  'content_type': 'json',
                                  'source': 'scm_c1客户列表.md'},
 'getStoreGroupList': {'method': 'POST',
                       'path': '/scm-goods/wholesaleDrug/getStoreGroupList',
                       'content_type': 'json',
                       'source': 'scm_c1客户列表.md'},
 'getProviderLoginInfo': {'method': 'POST',
                          'path': '/scm-base/provider/getProviderLoginInfo',
                          'content_type': 'json',
                          'source': 'scm_c1客户列表.md'},
 'store_tags': {'method': 'POST',
                'path': '/scm-order/crm/getStoreTagList',
                'content_type': 'json',
                'source': 'scm_c1客户列表',
                'alias': True,
                'note': '客户分组字典（data={分组ID:分组名}），供 storeTagId 取值'}}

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