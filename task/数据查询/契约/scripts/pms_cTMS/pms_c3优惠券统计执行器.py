#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_c3优惠券统计.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_c3优惠券统计.md"
FOLDER="pms_cTMS"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {'query': {'method': 'POST',
           'path': '/pms_operation/web/coupon/couponStatisticsTotal/pv1070',
           'content_type': 'json',
           'source': 'pms_c3优惠券统计.md',
           'defaults': {'beginTime': '@days_ago_30', 'endTime': '@today', 'timeType': 2}},
 'page': {'method': 'POST',
          'path': '/pms_operation/web/coupon/couponStatisticsTable/pv1070',
          'content_type': 'json',
          'source': 'pms_c3优惠券统计.md',
          'defaults': {'startTime': '@days_ago_30',
                       'endTime': '@today',
                       'page': 1,
                       'pageSize': 20,
                       'beginTime': '@days_ago_30',
                       'timeType': 2}},
 'export': {'method': 'POST',
            'path': '/pms_operation/web/coupon/couponStatisticsExport/pv1070',
            'content_type': 'json',
            'source': 'pms_c3优惠券统计.md'},
 'list': {'method': 'POST',
          'path': '/pms-main/coupon/couponList/v740',
          'content_type': 'json',
          'source': 'pms_c3优惠券统计.md'},
 'task': {'method': 'POST',
          'path': '/operation-service/promotion-activity-export-task/list',
          'content_type': 'json',
          'source': 'pms_c3优惠券统计.md'},
 'couponInfo': {'method': 'POST',
                'path': '/pms-main/coupon/couponInfo/v740',
                'content_type': 'json',
                'source': 'pms_c3优惠券统计.md'},
 'couponCompony': {'method': 'POST',
                   'path': '/pms_operation/web/coupon/couponCompony/pv1070',
                   'content_type': 'json',
                   'source': 'pms_c3优惠券统计.md'},
 'couponComponyExport': {'method': 'POST',
                         'path': '/pms_operation/web/coupon/couponComponyExport/pv1070',
                         'content_type': 'json',
                         'source': 'pms_c3优惠券统计.md'},
 'exportCouponList': {'method': 'POST',
                      'path': '/pms-main/coupon/exportCouponList/v740',
                      'content_type': 'json',
                      'source': 'pms_c3优惠券统计.md'},
 'promotionexpense_export': {'method': 'POST',
                             'path': '/pms_operation/web/pms/promotion-expense/export/v100',
                             'content_type': 'json',
                             'source': 'pms_c3优惠券统计.md'},
 'promotionactivity_page': {'method': 'POST',
                            'path': '/operation-service/promotion-activity/page/v100',
                            'content_type': 'json',
                            'source': 'pms_c3优惠券统计.md'},
 'export_pv29230': {'method': 'POST',
                    'path': '/pms_operation/web/pms/promotion-activity/export/pv29230',
                    'content_type': 'json',
                    'source': 'pms_c3优惠券统计.md'},
 'options': {'method': 'POST',
             'path': '/datacenter_pms/web/search/customerOptions/pv583',
             'content_type': 'json',
             'source': 'pms_c3优惠券统计.md'},
 'sysAreasOptions': {'method': 'POST',
                     'path': '/datacenter_pms/web/search/sysAreasOptions/v438',
                     'content_type': 'json',
                     'source': 'pms_c3优惠券统计.md'},
 'count': {'method': 'POST',
           'path': '/pms-main/coupon/availableGoodsCount/v31130',
           'content_type': 'json',
           'source': 'pms_c3优惠券统计.md'},
 'availableWholesaleIds': {'method': 'POST',
                           'path': '/pms-main/coupon/availableWholesaleIds/v31130',
                           'content_type': 'json',
                           'source': 'pms_c3优惠券统计.md'},
 'expense_page': {'method': 'POST', 'path': '/operation-service/promotion-expense/page/v100', 'content_type': 'json'},
 'password': {'method': 'POST',
              'path': '/datacenter_pms/web/exportinfo/selectExportPassword/pv583',
              'content_type': 'json',
              'desc': '取导出文件密码',
              'source': 'pms_c3优惠券统计.md'},
 'password_num': {'method': 'POST',
                  'path': '/datacenter_pms/web/exportinfo/updatePasswordNum/pv4860',
                  'content_type': 'json',
                  'desc': '密码查看次数',
                  'source': 'pms_c3优惠券统计.md'}}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
    }))