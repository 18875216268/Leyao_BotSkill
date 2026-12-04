#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_c4供货对象管理.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="scm_c4供货对象管理.md"
FOLDER="scm_c客户"
SYSTEM="scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "StoretypeGroupManagement", "version": "1.0.3"}
ACTIONS = {'addStoretypeGroupAct': {'method': 'POST',
                          'path': '/scm-setting/storetypeGroup/addStoretypeGroupAct',
                          'content_type': 'json',
                          'source': 'scm_c4供货对象管理.md'},
 'updateStoretypeGroupName': {'method': 'POST',
                              'path': '/scm-setting/storetypeGroup/updateStoretypeGroupName',
                              'content_type': 'json',
                              'source': 'scm_c4供货对象管理.md'},
 'setDefaultSg': {'method': 'POST',
                  'path': '/scm-setting/storetypeGroup/setDefaultSg',
                  'content_type': 'json',
                  'source': 'scm_c4供货对象管理.md'},
 'operation': {'method': 'POST',
               'path': '/scm-base/common/operation',
               'content_type': 'json',
               'source': 'scm_c4供货对象管理.md'},
 'count': {'method': 'POST',
           'path': '/scm-setting/storetypeGroup/getStoretypeGroupListCountAct',
           'content_type': 'json',
           'source': 'scm_c4供货对象管理.md'},
 'getNoSelectAndSelectStoreType': {'method': 'POST',
                                   'path': '/scm-setting/storetypeGroup/getNoSelectAndSelectStoreType',
                                   'content_type': 'json',
                                   'source': 'scm_c4供货对象管理.md'},
 'getSubType': {'method': 'POST',
                'path': '/scm-setting/storetypeGroup/getSubType',
                'content_type': 'json',
                'source': 'scm_c4供货对象管理.md'},
 'getProviderInfo4List2': {'method': 'POST',
                           'path': '/scm-goods/wholesaleDrug/getProviderInfo4List2',
                           'content_type': 'json',
                           'source': 'scm_c4供货对象管理.md'},
 'getPriceTypes': {'method': 'POST',
                   'path': '/scm-goods/wholesaleDrug/getPriceTypes',
                   'content_type': 'json',
                   'source': 'scm_c4供货对象管理.md'},
 'getWarehouseListByProviderId': {'method': 'POST',
                                  'path': '/scm-goods/provider/getWarehouseListByProviderId',
                                  'content_type': 'json',
                                  'source': 'scm_c4供货对象管理.md'},
 'getStoreGroupList': {'method': 'POST',
                       'path': '/scm-goods/wholesaleDrug/getStoreGroupList',
                       'content_type': 'json',
                       'source': 'scm_c4供货对象管理.md'},
 'getProviderLoginInfo': {'method': 'POST',
                          'path': '/scm-base/provider/getProviderLoginInfo',
                          'content_type': 'json',
                          'source': 'scm_c4供货对象管理.md'},
 'getStoretypeGroupListAct': {'method': 'POST',
                              'path': '/scm-setting/storetypeGroup/getStoretypeGroupListAct',
                              'content_type': 'json',
                              'source': 'scm_c4供货对象管理',
                              'alias': True}}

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