#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_c2控销药店组.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="scm_c2控销药店组.md"
FOLDER="scm_c客户"
SYSTEM="scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "ControlDrugstoreGroup", "version": "1.0.3"}
ACTIONS = {'count': {'method': 'POST',
           'path': '/scm-setting/saleControl/getBranchInfoCount',
           'content_type': 'json',
           'source': 'scm_c2控销药店组.md'},
 'editStoreGroup': {'method': 'POST',
                    'path': '/scm-setting/saleControl/editStoreGroup',
                    'content_type': 'json',
                    'source': 'scm_c2控销药店组.md'},
 'delGroups': {'method': 'POST',
               'path': '/scm-setting/saleControl/delGroups',
               'content_type': 'json',
               'source': 'scm_c2控销药店组.md'},
 'addStoreSingle': {'method': 'POST',
                    'path': '/scm-setting/saleControl/addStoreSingle',
                    'content_type': 'json',
                    'source': 'scm_c2控销药店组.md'},
 'addStoreBatch': {'method': 'POST',
                   'path': '/scm-setting/saleControl/addStoreBatch',
                   'content_type': 'json',
                   'source': 'scm_c2控销药店组.md'},
 'addNoOrderStore': {'method': 'POST',
                     'path': '/scm-setting/saleControl/addNoOrderStore',
                     'content_type': 'json',
                     'source': 'scm_c2控销药店组.md'},
 'delStoreSingle': {'method': 'POST',
                    'path': '/scm-setting/saleControl/delStoreSingle',
                    'content_type': 'json',
                    'source': 'scm_c2控销药店组.md'},
 'delStoreBatch': {'method': 'POST',
                   'path': '/scm-setting/saleControl/delStoreBatch',
                   'content_type': 'json',
                   'source': 'scm_c2控销药店组.md'},
 'storeGroup': {'method': 'POST',
                'path': '/scm-setting/saleControl/storeGroup',
                'content_type': 'json',
                'source': 'scm_c2控销药店组.md'},
 'detail': {'method': 'POST',
            'path': '/scm-setting/saleControl/getNoOrderStore',
            'content_type': 'json',
            'source': 'scm_c2控销药店组.md'},
 'query': {'method': 'POST',
           'path': '/scm-goods/wholesaleDrug/getProviderInfo4List2',
           'content_type': 'json',
           'source': 'scm_c2控销药店组',
           'alias': True},
 'getPriceTypes': {'method': 'POST',
                   'path': '/scm-goods/wholesaleDrug/getPriceTypes',
                   'content_type': 'json',
                   'source': 'scm_c2控销药店组.md'},
 'getWarehouseListByProviderId': {'method': 'POST',
                                  'path': '/scm-goods/provider/getWarehouseListByProviderId',
                                  'content_type': 'json',
                                  'source': 'scm_c2控销药店组.md'},
 'getStoreGroupList': {'method': 'POST',
                       'path': '/scm-goods/wholesaleDrug/getStoreGroupList',
                       'content_type': 'json',
                       'source': 'scm_c2控销药店组.md'},
 'getProviderLoginInfo': {'method': 'POST',
                          'path': '/scm-base/provider/getProviderLoginInfo',
                          'content_type': 'json',
                          'source': 'scm_c2控销药店组.md'},
 'export_task_list': {'path': '/export-file/file/getExportTaskRecord/v100',
                      'method': 'POST',
                      'content_type': 'json',
                      'defaults': {'pageNo': 1, 'pageSize': 10}},
 'cancel_export_task': {'path': '/export-file/file/interruptTask/v100',
                        'method': 'POST',
                        'content_type': 'json',
                        'defaults': {}},
 'export': {'path': '/export-file/file/exportStoreGroupList/v100',
            'method': 'POST',
            'content_type': 'json',
            'defaults': {'templateType': 26}}}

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