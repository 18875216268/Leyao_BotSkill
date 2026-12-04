#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bi_a1每月销售目标.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="bi_a1每月销售目标.md"
FOLDER="bi_a运营线"
SYSTEM="bi"
LOGIN_PATH=ROOT.parent / "auth" / "bi_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://bi.leyopharm.com"
ACTIONS = {'page_detail': {'method': 'GET', 'path': '/api/page/{pgId}', 'content_type': 'json', 'source': 'bi_a1每月销售目标.md'},
 'query': {'method': 'POST',
           'path': '/api/selector/{cdId}/data',
           'content_type': 'json',
           'source': 'bi_a1每月销售目标',
           'alias': True,
           'desc': '筛选下拉候选值（月份/店铺/项目/维度/子公司）',
           'note': 'cdId 是「选择器 ID」(selectorCdId)，不是卡片 ID；需先从页面定义 page_detail 取 selectorCdId。当前 BI '
                   '账号对摇钱树看板无权访问时该接口不可用。'},
 'firstpick': {'method': 'POST', 'path': '/api/page/first-pick', 'content_type': 'json', 'source': 'bi_a1每月销售目标.md'},
 'report': {'method': 'POST',
            'path': '/api/complex-report-pro/v17ef9291c70d4a30afdfcc7/data',
            'content_type': 'json',
            'source': 'bi_a1每月销售目标',
            'alias': True},
 'data': {'method': 'POST', 'path': '/api/card/{cdId}/data', 'content_type': 'json', 'source': 'bi_a1每月销售目标.md'},
 'pages': {'method': 'GET', 'path': '/api/page-v3', 'content_type': 'json', 'source': 'bi_a1每月销售目标.md'},
 'export_submit': {'method': 'POST',
                   'path': '/api/write/file/{cardId}',
                   'content_type': 'json',
                   'source': 'bi_a1每月销售目标.md'},
 'task': {'method': 'GET',
          'path': '/api/task/{taskId}',
          'content_type': 'json',
          'source': 'bi_a1每月销售目标',
          'alias': True},
 'export_download': {'method': 'POST',
                     'path': '/api/export/file/common/{taskId}',
                     'content_type': 'json',
                     'source': 'bi_a1每月销售目标.md'},
 'page_by_id': {'method': 'GET',
                'path': '/api/page/id937d8832c7848fcb70a339',
                'content_type': 'json',
                'source': 'bi_a1每月销售目标.md'},
 'bookmarks': {'method': 'POST',
               'path': '/api/bookmarks/{pgId}/list',
               'content_type': 'json',
               'source': 'bi_a1每月销售目标.md'},
 'export': {'method': 'GET',
            'path': '/api/export/file/excel/isFullData/{fileName}',
            'content_type': 'json',
            'source': 'bi_a1每月销售目标.md'},
 'operations': {'method': 'GET',
                'path': '/api/domain/setting/operations',
                'content_type': 'json',
                'source': 'bi_a1每月销售目标.md'},
 'batch_get_resource_permission': {'method': 'GET',
                                   'path': '/api/resource-authenticate/batch-get-resource-permission',
                                   'content_type': 'json',
                                   'source': 'bi_a1每月销售目标.md'}}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
    }))