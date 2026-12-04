#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_d2促销毛利管理.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_d2促销毛利管理.md"
FOLDER="pms_d销售管理"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {'orderGoods': {'method': 'POST',
                'path': '/pms_operation/web/ysbOrder/orderGoods/pv1461',
                'content_type': 'json',
                'source': 'pms_d2促销毛利管理.md',
                'defaults': {'warehouseIds': [],
                             'staffName': '',
                             'goodsCode': '',
                             'djbh': '',
                             'businessType': [],
                             'deliverTypesV1070': [],
                             'clientType': [],
                             'provinceName': [],
                             'cityName': [],
                             'rangeDivideList': [1, 200, 500, 1000, 2000]}},
 'orderGoodsDetail': {'method': 'POST',
                      'path': '/pms_operation/web/ysbOrder/orderGoodsDetail/pv1461',
                      'content_type': 'json',
                      'source': 'pms_d2促销毛利管理.md',
                      'defaults': {'warehouseIds': [],
                                   'staffName': '',
                                   'goodsCode': '',
                                   'djbh': '',
                                   'businessType': [],
                                   'deliverTypesV1070': [],
                                   'clientType': [],
                                   'provinceName': [],
                                   'cityName': [],
                                   'rangeDivideList': [1, 200, 500, 1000, 2000]}},
 'pageOrderDetail': {'method': 'POST',
                     'path': '/pms_operation/web/ysbOrder/pageOrderDetail/pv1461',
                     'content_type': 'json',
                     'source': 'pms_d2促销毛利管理.md',
                     'defaults': {'warehouseIds': [],
                                  'staffName': '',
                                  'goodsCode': '',
                                  'djbh': '',
                                  'businessType': [],
                                  'deliverTypesV1070': [],
                                  'clientType': [],
                                  'provinceName': [],
                                  'cityName': [],
                                  'rangeDivideList': [1, 200, 500, 1000, 2000]}},
 'export': {'method': 'POST',
            'path': '/pms_operation/web/ysbOrder/orderGoodsExport/pv1461',
            'content_type': 'json',
            'source': 'pms_d2促销毛利管理.md',
            'alias': True},
 'orderGoodsDetailExport': {'method': 'POST',
                            'path': '/pms_operation/web/ysbOrder/orderGoodsDetailExport/pv1461',
                            'content_type': 'json',
                            'source': 'pms_d2促销毛利管理.md'},
 'task': {'method': 'POST',
          'path': '/datacenter_pms/web/exportinfo/listExportInfoByType/pv583',
          'content_type': 'json',
          'source': 'pms_d2促销毛利管理.md',
          'alias': True},
 'password': {'method': 'POST',
              'path': '/datacenter_pms/web/exportinfo/selectExportPassword/pv583',
              'content_type': 'json',
              'source': 'pms_d2促销毛利管理.md',
              'alias': True},
 'exportBigOrderDetail': {'method': 'POST',
                          'path': '/pms_operation/web/ysbOrder/exportBigOrderDetail/pv22110',
                          'content_type': 'json',
                          'source': 'pms_d2促销毛利管理.md'},
 'count': {'method': 'POST',
           'path': '/pms_operation/web/ysbOrder/countOrderDetail/pv22110',
           'content_type': 'json',
           'source': 'pms_d2促销毛利管理.md'},
 'password_num': {'method': 'POST',
                  'path': '/datacenter_pms/web/exportinfo/updatePasswordNum/pv4860',
                  'content_type': 'json',
                  'desc': '密码查看次数',
                  'source': 'pms_d2促销毛利管理.md'}}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
    }))