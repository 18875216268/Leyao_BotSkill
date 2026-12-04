#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scm_a2委托配送商品_自营.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent  # scripts/
ENGINE = HERE.parent.parent.parent.parent / '查询引擎'
if not (ENGINE / '执行器核心.py').exists():
    raise SystemExit(f"找不到查询引擎（从 {HERE} 定位）")
sys.path.insert(0, str(ENGINE))
from 执行器核心 import main

DOC="scmzy_委托配送商品查询.md"
FOLDER="scm_a商品"
SYSTEM="scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH=ROOT.parent / "auth" / "scm_0登录器.py"
_board_dir = ROOT / FOLDER
_sub = HERE.relative_to(_board_dir) if HERE != _board_dir else None
DOC_PATH = ((ROOT.parent / "references" / FOLDER / _sub / DOC) if _sub
            else (ROOT.parent / "references" / FOLDER / DOC))
DEFAULT_BASE="https://scm.ysbang.cn"
COMMON={"ex": "ConsignedGoods", "version": "1.0.3"}
ACTIONS = {'list': {'method': 'POST',
          'path': '/scm-goods/saleOthers/agentWholesaleList',
          'content_type': 'json',
          'source': 'scmzy_委托配送商品查询.md'},
 'export': {'method': 'POST',
            'path': '/scm-goods/saleOthers/agentWholesaleExport',
            'content_type': 'json',
            'source': 'scmzy_委托配送商品查询.md'},
 'setDeliveryOrder': {'method': 'POST',
                      'path': '/scm-goods/saleOthers/setDeliveryOrder',
                      'content_type': 'json',
                      'source': 'scmzy_委托配送商品查询.md'},
 'changeDeliverAlone': {'method': 'POST',
                        'path': '/scm-goods/saleOthers/changeDeliverAlone',
                        'content_type': 'json',
                        'source': 'scmzy_委托配送商品查询.md'},
 'changeDrugCode': {'method': 'POST',
                    'path': '/scm-goods/saleOthers/changeDrugCode',
                    'content_type': 'json',
                    'source': 'scmzy_委托配送商品查询.md'},
 'checkDrugCode': {'method': 'POST',
                   'path': '/scm-goods/saleOthers/checkDrugCode',
                   'content_type': 'json',
                   'source': 'scmzy_委托配送商品查询.md'},
 'changeProvDrugFactor': {'method': 'POST',
                          'path': '/scm-goods/saleOthers/changeProvDrugFactor',
                          'content_type': 'json',
                          'source': 'scmzy_委托配送商品查询.md'},
 'exportJqbWsInfo': {'method': 'POST',
                     'path': '/scm-goods/saleOthers/exportJqbWsInfo',
                     'content_type': 'json',
                     'source': 'scmzy_委托配送商品查询.md'},
 'detail': {'method': 'POST',
            'path': '/scm-goods/saleOthers/getAgentWholesalePromotion',
            'content_type': 'json',
            'source': 'scmzy_委托配送商品查询.md'},
 'getStoreOpType': {'method': 'POST',
                    'path': '/scm-goods/saleOthers/getStoreOpType',
                    'content_type': 'json',
                    'source': 'scmzy_委托配送商品查询.md'},
 'listDrugProvider': {'method': 'POST',
                      'path': '/scm-goods/saleOthers/listDrugProvider',
                      'content_type': 'json',
                      'source': 'scmzy_委托配送商品查询.md'},
 'wholesaleorder_list': {'method': 'POST',
                         'path': '/scm-order/wholesaleOrder/list',
                         'content_type': 'json',
                         'source': 'scmzy_委托配送商品查询.md'}}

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