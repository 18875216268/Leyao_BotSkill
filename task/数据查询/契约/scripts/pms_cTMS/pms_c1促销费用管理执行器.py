#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_c1促销费用管理.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_c1促销费用管理.md"
FOLDER="pms_cTMS"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {'list': {'method': 'POST',
          'path': '/operation-service/promotion-activity-export-task/list',
          'content_type': 'json',
          'source': 'pms_c1促销费用管理.md',
          'defaults': {'current': 1, 'size': 100, 'fileType': 206}},
 'page': {'method': 'POST',
          'path': '/operation-service/promotion-expense/page/v100',
          'content_type': 'json',
          'source': 'pms_c1促销费用管理.md'},
 'export': {'method': 'POST',
            'path': '/pms_operation/web/pms/promotion-expense/export/v100',
            'content_type': 'json',
            'source': 'pms_c1促销费用管理.md'},
 'detail': {'method': 'POST',
            'path': '/operation-service/promotion-expense/detail/v100',
            'content_type': 'json',
            'source': 'pms_c1促销费用管理.md'},
 'update': {'method': 'POST',
            'path': '/operation-service/promotion-expense/update/v100',
            'content_type': 'json',
            'source': 'pms_c1促销费用管理.md'},
 'promotionactivity_page': {'method': 'POST',
                            'path': '/operation-service/promotion-activity/page/v100',
                            'content_type': 'json',
                            'source': 'pms_c1促销费用管理.md'},
 'export_pv29230': {'method': 'POST',
                    'path': '/pms_operation/web/pms/promotion-activity/export/pv29230',
                    'content_type': 'json',
                    'source': 'pms_c1促销费用管理.md'},
 'couponStatisticsTable': {'method': 'POST',
                           'path': '/pms_operation/web/coupon/couponStatisticsTable/pv1070',
                           'content_type': 'json',
                           'source': 'pms_c1促销费用管理.md'},
 'couponStatisticsExport': {'method': 'POST',
                            'path': '/pms_operation/web/coupon/couponStatisticsExport/pv1070',
                            'content_type': 'json',
                            'source': 'pms_c1促销费用管理.md'},
 'options': {'method': 'POST',
             'path': '/operation-service/promotion-expense/fund-source-options/v100',
             'content_type': 'json',
             'source': 'pms_c1促销费用管理.md'},
 'companyOptions': {'method': 'POST',
                    'path': '/datacenter_pms/web/pms/user/companyOptions/v100',
                    'content_type': 'json',
                    'source': 'pms_c1促销费用管理.md'},
 'userOption': {'method': 'POST',
                'path': '/datacenter_pms/web/search/userOption/pv28280',
                'content_type': 'json',
                'source': 'pms_c1促销费用管理.md'},
 'goodsOption': {'method': 'POST',
                 'path': '/datacenter_pms/web/search/goodsOption/pv7240',
                 'content_type': 'json',
                 'source': 'pms_c1促销费用管理.md'},
 'add': {'method': 'POST',
         'path': '/operation-service/promotion-expense/add/v100',
         'content_type': 'json',
         'source': 'pms_c1促销费用管理.md'},
 'promotionexpense_goodsoptions': {'method': 'POST',
                                   'path': '/operation-service/promotion-expense/goods-options/v100',
                                   'content_type': 'json',
                                   'source': 'pms_c1促销费用管理.md'},
 'import_goods_template': {'method': 'POST',
                           'path': '/operation-service/promotion-expense/import-goods-template/v100',
                           'content_type': 'json',
                           'source': 'pms_c1促销费用管理.md'},
 'import_goods': {'method': 'POST',
                  'path': '/operation-service/promotion-expense/import-goods/v100',
                  'content_type': 'json',
                  'source': 'pms_c1促销费用管理.md'},
 'validatecustomerlist': {'method': 'POST',
                          'path': '/operation-service/promotion-expense/validate-customer-list/v100',
                          'content_type': 'json',
                          'source': 'pms_c1促销费用管理.md'},
 'selectExportPassword': {'method': 'POST',
                          'path': '/datacenter_pms/web/exportinfo/selectExportPassword/pv583',
                          'content_type': 'json',
                          'source': 'pms_c1促销费用管理.md'},
 'updatePasswordNum': {'method': 'POST',
                       'path': '/datacenter_pms/web/exportinfo/updatePasswordNum/pv4860',
                       'content_type': 'json',
                       'source': 'pms_c1促销费用管理.md'},
 'listExportInfoByType': {'method': 'POST',
                          'path': '/datacenter_pms/web/exportinfo/listExportInfoByType/pv583',
                          'content_type': 'json',
                          'source': 'pms_c1促销费用管理.md'},
 'finish': {'method': 'POST',
            'path': '/operation-service/promotion-expense/finish/v100',
            'content_type': 'json',
            'source': 'pms_c1促销费用管理.md'},
 'label_list': {'method': 'POST', 'path': '/operation-service/customerLabel/labelList/v100', 'content_type': 'json'}}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
    }))