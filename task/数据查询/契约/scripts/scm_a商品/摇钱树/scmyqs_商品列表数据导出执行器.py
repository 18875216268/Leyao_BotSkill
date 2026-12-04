#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scmyqs_商品列表数据导出.md 文档级执行器（从摇钱树聚合器拆分；action 9 个）"""
from __future__ import annotations
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent  # scripts/
ENGINE = HERE.parent.parent.parent.parent / '查询引擎'
if not (ENGINE / '执行器核心.py').exists():
    raise SystemExit(f'找不到 查询引擎（从 {HERE} 定位）')
sys.path.insert(0, str(ENGINE))
from 执行器核心 import main
DOC = 'scmyqs_商品列表数据导出.md'
FOLDER = 'scm_a商品'
SYSTEM = 'scm'
ACCOUNT_TYPE = "摇钱树"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH = ROOT.parent / 'auth' / 'scm_0登录器.py'
_board_dir = ROOT / FOLDER
_sub = HERE.relative_to(_board_dir) if HERE != _board_dir else None
DOC_PATH = ROOT.parent / 'references' / FOLDER / _sub / DOC if _sub else ROOT.parent / 'references' / FOLDER / DOC
DEFAULT_BASE = 'https://scm.ysbang.cn'
COMMON = {'ex': 'goodsOnShelves', 'version': '1.0.3'}
LOG_DEFAULTS = {'ex': 'shelfModificationRecord', 'account': '', 'drugInfo': '', 'startTime': '@days_ago_30', 'endTime': '@today', 'field': '', 'instrumentGroupId': None, 'provDrugCode': '', 'source': '', 'wholesaleId': ''}
ACTIONS = {'getWsListEsQuery': {'method': 'POST', 'path': '/scm-goods/excelExport/getWsListEsQuery', 'content_type': 'json', 'source': 'scmyqs_商品列表数据导出.md', 'defaults': {'ex': 'goodsOnShelves', 'version': '1.0.3', 'pageNo': 1, 'pageSize': 10}, 'scope': '通用', 'note': '传 wholesaleType 用数字数组（--set \'wholesaleType=json:[1,4]\'）；返回 data.sqlParams 与 data.wholesaleType（映射后的混合数组，如 ["1","4","time_limit","normal_group","clinic_group"]）'}, 'exportAccessPrice': {'method': 'POST', 'path': '/scm-goods/wholesaleDrug/exportAccessPrice', 'content_type': 'json', 'source': 'scmyqs_商品列表数据导出.md', 'scope': '通用'}, 'exportNoAgreeHighRiskDrug': {'method': 'POST', 'path': '/scm-goods/wholesaleDrug/exportNoAgreeHighRiskDrug', 'content_type': 'json', 'source': 'scmyqs_商品列表数据导出.md', 'scope': '通用'}, 'export_wholesale': {'method': 'POST', 'path': '/export-file/file/exportWholesaleDrug/v100', 'content_type': 'json', 'defaults': {'templateType': 10, 'tabCode': 'all', 'sqlParams': '', 'wholesaleType': '[]', 'ex': 'goodsOnShelves'}, 'scope': '通用', 'note': 'wholesaleType 必须回传 getWsListEsQuery 返回的映射数组（无空格 JSON）；tabCode 必须与 status 匹配（0→on_sale / -1→all）。返回 recordId 后用 export_task_list 轮询：status=4 是中间态，全部状态导出需 15~30 分钟，勿重提', 'source': 'scmyqs_商品列表数据导出.md'}, 'export_group_center': {'method': 'POST', 'path': '/export-file/file/exportGroupOrderCenterWholesale/v100', 'content_type': 'json', 'source': 'scmyqs_商品列表数据导出.md', 'desc': '提交组单中心导出（仅公共参数；需账号能力 isGroupCenterOrder=1）'}, 'export_task_list': {'path': '/export-file/file/getExportTaskRecord/v100', 'method': 'POST', 'content_type': 'json', 'defaults': {'pageNo': 1, 'pageSize': 10, 'ex': 'goodsOnShelves'}, 'source': 'scmyqs_商品列表数据导出.md'}, 'cancel_export_task': {'path': '/export-file/file/interruptTask/v100', 'method': 'POST', 'content_type': 'json', 'defaults': {}, 'source': 'scmyqs_商品列表数据导出.md'}, 'export_suggest_max_am': {'path': '/export-file/file/exportSuggestMaxAmPerStoreWholesale/v100', 'method': 'POST', 'content_type': 'json', 'defaults': {}, 'note': '导出「建议调整单店上限的包邮类活动」。仅公共参数，异步任务（返回 recordId）。轮询用 export_task_list，status=4 为中间态，勿重提。', 'source': 'scmyqs_商品列表数据导出.md'}, 'export': {'path': '/scm-order/wholesaleOrder/exportWholesaleDetail', 'method': 'POST', 'content_type': 'json', 'defaults': {}, 'note': '【采购明细导出】商品列表行「采购明细」按钮的导出。必传 wholesaleId；返回 xlsx 文件流（8 列）。不传 wholesaleId 只会返回 1 列空表。', 'source': 'scmyqs_商品列表数据导出.md'}}
if __name__ == '__main__':
    raise SystemExit(main({'doc': DOC, 'doc_path': DOC_PATH, 'login_path': LOGIN_PATH, 'system': SYSTEM, "account_type": ACCOUNT_TYPE, 'default_base': DEFAULT_BASE, 'actions': ACTIONS, 'common': COMMON}))
