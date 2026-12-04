#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_c3黑名单.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="scm_c3黑名单.md"
FOLDER="scm_c客户"
SYSTEM="scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "ControlDrugstoreGroup", "version": "1.0.3"}
ACTIONS = {'list': {'method': 'POST',
          'path': '/scm-setting/saleControl/blackList',
          'content_type': 'json',
          'source': 'scm_c3黑名单.md'},
 'delStore': {'method': 'POST',
              'path': '/scm-setting/saleControl/delStore',
              'content_type': 'json',
              'source': 'scm_c3黑名单.md'},
 'batchDelBackList': {'method': 'POST',
                      'path': '/scm-setting/saleControl/batchDelBackList',
                      'content_type': 'json',
                      'source': 'scm_c3黑名单.md'},
 'updateStore': {'method': 'POST',
                 'path': '/scm-setting/saleControl/updateStore',
                 'content_type': 'json',
                 'source': 'scm_c3黑名单.md'},
 'export': {'method': 'POST',
            'path': '/scm-setting/saleControl/exportBlackList',
            'content_type': 'json',
            'source': 'scm_c3黑名单.md'},
 'inBlackListProductTypeConfig': {'method': 'POST',
                                  'path': '/scm-setting/saleControl/inBlackListProductTypeConfig',
                                  'content_type': 'json',
                                  'source': 'scm_c3黑名单.md'},
 'updateBlackListProductType': {'method': 'POST',
                                'path': '/scm-setting/saleControl/updateBlackListProductType',
                                'content_type': 'json',
                                'source': 'scm_c3黑名单.md'},
 'detail': {'method': 'POST',
            'path': '/scm-goods/wholesaleDrug/getProviderInfo4List2',
            'content_type': 'json',
            'source': 'scm_c3黑名单.md'},
 'getPriceTypes': {'method': 'POST',
                   'path': '/scm-goods/wholesaleDrug/getPriceTypes',
                   'content_type': 'json',
                   'source': 'scm_c3黑名单.md'},
 'getWarehouseListByProviderId': {'method': 'POST',
                                  'path': '/scm-goods/provider/getWarehouseListByProviderId',
                                  'content_type': 'json',
                                  'source': 'scm_c3黑名单.md'},
 'getStoreGroupList': {'method': 'POST',
                       'path': '/scm-goods/wholesaleDrug/getStoreGroupList',
                       'content_type': 'json',
                       'source': 'scm_c3黑名单.md'},
 'getProviderLoginInfo': {'method': 'POST',
                          'path': '/scm-base/provider/getProviderLoginInfo',
                          'content_type': 'json',
                          'source': 'scm_c3黑名单.md'}}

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