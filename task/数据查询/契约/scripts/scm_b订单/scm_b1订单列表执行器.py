#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_b1订单列表.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="scm_b1订单列表.md"
FOLDER="scm_b订单"
SYSTEM="scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "AllOrdersList", "version": "1.0.3"}
ACTIONS = {'export': {'method': 'POST',
            'path': '/scm-order/wholesaleOrder/exportProviderOrder',
            'content_type': 'json',
            'source': 'scm_b1订单列表.md'},
 'list': {'method': 'POST',
          'path': '/scm-order/wholesaleOrder/list',
          'content_type': 'json',
          'source': 'scm_b1订单列表.md'},
 'count': {'method': 'POST',
           'path': '/scm-order/wholesaleOrder/tabCount',
           'content_type': 'json',
           'source': 'scm_b1订单列表.md'},
 'listCommon': {'method': 'POST',
                'path': '/scm-order/wholesaleOrder/listCommon',
                'content_type': 'json',
                'source': 'scm_b1订单列表.md'},
 'realTimeOrderInfo': {'method': 'POST',
                       'path': '/scm-base/index/realTimeOrderInfo',
                       'content_type': 'json',
                       'source': 'scm_b1订单列表.md'},
 'fusedStatusInfo': {'method': 'POST',
                     'path': '/scm-order/wholesaleOrder/fusedStatusInfo',
                     'content_type': 'json',
                     'source': 'scm_b1订单列表.md'},
 'detail': {'method': 'POST',
            'path': '/scm-order/drugstore/getCertificateData',
            'content_type': 'json',
            'source': 'scm_b1订单列表.md'},
 'getSalesmenUserInfo': {'method': 'POST',
                         'path': '/scm-base/index/getSalesmenUserInfo',
                         'content_type': 'json',
                         'source': 'scm_b1订单列表.md'},
 'getDrugstoreInvoiceInfo': {'method': 'POST',
                             'path': '/scm-order/wholesaleOrder/getDrugstoreInvoiceInfo',
                             'content_type': 'json',
                             'source': 'scm_b1订单列表.md'},
 'getInvoiceAgreementInfo': {'method': 'POST',
                             'path': '/scm-base/index/getInvoiceAgreementInfo',
                             'content_type': 'json',
                             'source': 'scm_b1订单列表.md'},
 'getApplyDrugCheckData': {'method': 'POST',
                           'path': '/scm-order/DrugCheckReport/getApplyDrugCheckData',
                           'content_type': 'json',
                           'source': 'scm_b1订单列表.md'},
 'getOrderInvApplyNotDoneCount': {'method': 'POST',
                                  'path': '/scm-order/wholesaleOrder/getOrderInvApplyNotDoneCount',
                                  'content_type': 'json',
                                  'source': 'scm_b1订单列表.md'},
 'getOrderInvApplyPer': {'method': 'POST',
                         'path': '/scm-order/wholesaleOrder/getOrderInvApplyPer',
                         'content_type': 'json',
                         'source': 'scm_b1订单列表.md'},
 'providerAbnormalOrderCount': {'method': 'POST',
                                'path': '/scm-order/wholesaleOrder/providerAbnormalOrderCount',
                                'content_type': 'json',
                                'source': 'scm_b1订单列表.md'},
 'getProviderInfo4List2': {'method': 'POST',
                           'path': '/scm-goods/wholesaleDrug/getProviderInfo4List2',
                           'content_type': 'json',
                           'source': 'scm_b1订单列表.md'},
 'getPriceTypes': {'method': 'POST',
                   'path': '/scm-goods/wholesaleDrug/getPriceTypes',
                   'content_type': 'json',
                   'source': 'scm_b1订单列表.md'},
 'getWarehouseListByProviderId': {'method': 'POST',
                                  'path': '/scm-goods/provider/getWarehouseListByProviderId',
                                  'content_type': 'json',
                                  'source': 'scm_b1订单列表.md'},
 'getStoreGroupList': {'method': 'POST',
                       'path': '/scm-goods/wholesaleDrug/getStoreGroupList',
                       'content_type': 'json',
                       'source': 'scm_b1订单列表.md'},
 'getProviderLoginInfo': {'method': 'POST',
                          'path': '/scm-base/provider/getProviderLoginInfo',
                          'content_type': 'json',
                          'source': 'scm_b1订单列表.md'},
 'export_task_list': {'path': '/export-file/file/getExportTaskRecord/v100',
                      'method': 'POST',
                      'content_type': 'json',
                      'defaults': {'pageNo': 1, 'pageSize': 10}},
 'cancel_export_task': {'path': '/export-file/file/interruptTask/v100',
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