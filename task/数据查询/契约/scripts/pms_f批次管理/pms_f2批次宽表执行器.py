#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_f2批次宽表.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_f2批次宽表.md"
FOLDER="pms_f批次管理"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {'query': {'method': 'POST',
           'path': '/pms_performace/web/batch-management/batch-width-table/pageQuery/pv29381',
           'content_type': 'json',
           'source': 'pms_f2批次宽表',
           'alias': True,
           'defaults': {'goodsId': '',
                        'drugIdStr': '',
                        'spuCode': '',
                        'purInTimeEnd': '2026-11-19',
                        'purInTimeStart': '2026-10-01',
                        'purInOrderTimeStart': '',
                        'purInOrderTimeEnd': '',
                        'bizTypeList': [],
                        'batchId': '',
                        'supplierId': '',
                        'businessFuzzy': 0,
                        'enterpriseCode': '',
                        'manufacturer': '',
                        'manufacturerFuzzy': 0,
                        'purOrderCode': '',
                        'combineNo': '',
                        'leyoCode': '',
                        'drugId': '',
                        'purInContactorName': '',
                        'contactorName': '',
                        'opName': '',
                        'payTypeList': [],
                        'subCloseTypeList': [],
                        'topRankType': '',
                        'orderDetailType': [],
                        'p8PerformanceTagList': [],
                        'agreementStatus': -1,
                        'archType': '1',
                        'userId': '44886'}},
 'count': {'method': 'POST',
           'path': '/pms_performace/web/batch-management/batch-width-table/countQuery/pv27270',
           'content_type': 'json',
           'source': 'pms_f2批次宽表',
           'alias': True},
 'export': {'method': 'POST',
            'path': '/pms_performace/web/batch-management/batch-width-table/exportList/pv27270',
            'content_type': 'json',
            'source': 'pms_f2批次宽表',
            'alias': True},
 'export_big': {'method': 'POST',
                'path': '/pms_performace/web/batch-management/batch-width-table/exportListBigExcel/pv27270',
                'content_type': 'json',
                'source': 'pms_f2批次宽表.md'},
 'task': {'method': 'POST',
          'path': '/datacenter_pms/web/exportinfo/listExportInfoByType/pv583',
          'content_type': 'json',
          'source': 'pms_f2批次宽表.md'},
 'password': {'method': 'POST',
              'path': '/datacenter_pms/web/exportinfo/selectExportPassword/pv583',
              'content_type': 'json',
              'source': 'pms_f2批次宽表.md'},
 'options': {'method': 'POST',
             'path': '/datacenter_pms/web/search/providerWarehouseOption/pv9210',
             'content_type': 'json',
             'source': 'pms_f2批次宽表.md'},
 'userOptionCharger': {'method': 'POST',
                       'path': '/datacenter_pms/web/search/userOptionCharger/pv540',
                       'content_type': 'json',
                       'source': 'pms_f2批次宽表.md'},
 'userOptionOpName': {'method': 'POST',
                      'path': '/datacenter_pms/web/search/userOptionOpName/pv540',
                      'content_type': 'json',
                      'source': 'pms_f2批次宽表.md'},
 'data': {'method': 'POST',
          'path': '/datacenter_pms/web/system/serverLog/save/pv14301',
          'content_type': 'json',
          'source': 'pms_f2批次宽表.md'},
 'updatePasswordNum': {'method': 'POST',
                       'path': '/datacenter_pms/web/exportinfo/updatePasswordNum/pv4860',
                       'content_type': 'json',
                       'source': 'pms_f2批次宽表.md'}}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
    }))