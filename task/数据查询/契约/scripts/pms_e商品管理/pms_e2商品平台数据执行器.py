#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_e2商品平台数据.md 文档级执行器（薄包装；契约见 references 文档，实现见共享核心）。
仅覆盖平台/市场行情查询；商品档案与反查见 pms_e1，销量趋势见 pms_e3。
"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_e2商品平台数据.md"
FOLDER="pms_e商品管理"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
TRIGGERS=[
    "平台数据", "市场数据", "推荐指数", "客户数", "交易均价", "在售店数",
    "销售数量", "销售额", "市场总体", "TOP10供应", "TOP10供应商", "省内市占率", "全国市占率",
    "涨降价没有", "品种热度", "市场行情", "采购店数", "采购均价", "采购金额",
]
ACTIONS = {
    'getPlatformDataTimes': {'method': 'POST',
                             'path': '/api/drugs/getPlatformDataTimes/v394',
                             'content_type': 'form', 'source': 'pms_e2商品平台数据.md'},
    'getDrugRecommendIndex': {'method': 'POST',
                              'path': '/api/drugs/getDrugRecommendIndex/v394',
                              'content_type': 'form', 'source': 'pms_e2商品平台数据.md'},
    'getUserAreaGroup': {'method': 'POST',
                         'path': '/api/Index/getUserAreaGroup/v436',
                         'content_type': 'json', 'source': 'pms_e2商品平台数据.md'},
    'getLineChartDataByDrugId': {'method': 'POST',
                                 'path': '/api/statistics/getLineChartDataByDrugId/V436',
                                 'content_type': 'json', 'source': 'pms_e2商品平台数据.md'},
    'getTopDataByDrugId': {'method': 'POST',
                           'path': '/api/statistics/getTopDataByDrugId/V436',
                           'content_type': 'json', 'source': 'pms_e2商品平台数据.md'},
    'getMarketOverallDataByDrugId': {'method': 'POST',
                                     'path': '/api/statistics/getMarketOverallDataByDrugId/V436',
                                     'content_type': 'json', 'source': 'pms_e2商品平台数据.md'},
    'getDrugSaleStoreNumberForChart': {'method': 'POST',
                                       'path': '/api/statistics/getDrugSaleStoreNumberForChart/v394',
                                       'content_type': 'json', 'source': 'pms_e2商品平台数据.md'},
}
WRITE_ACTIONS = {k: False for k in ACTIONS}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
        "write_actions":WRITE_ACTIONS,
    }))
