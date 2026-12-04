# -*- coding: utf-8 -*-
"""观远 BI · 摇钱树货主利润表商务 执行器（薄包装，逻辑在共享核心）。"""

from pathlib import Path
import importlib.util

DOC = "bi_b4摇钱树货主利润表商务.md"
FOLDER = "bi_b摇钱树"
DOC_PATH = Path(__file__).resolve().parents[2] / "references" / FOLDER / DOC
LOGIN_PATH = Path(__file__).resolve().parents[2] / "auth" / "bi_0登录器.py"
SYSTEM = "bi"
DEFAULT_BASE = "https://bi.leyopharm.com"
COMMON = {"pageId": "d79881bb917ff48ae97ff328"}

ACTIONS = {'pages': {'method': 'GET', 'path': '/api/page-v3', 'content_type': 'json'},
 'page': {'method': 'GET', 'path': '/api/page/{pageId}', 'content_type': 'json'},
 'card': {'method': 'POST', 'path': '/api/card/{cdId}/data', 'content_type': 'json'},
 'selector': {'method': 'POST', 'path': '/api/selector/{cdId}/data', 'content_type': 'json'},
 'export': {'method': 'POST', 'path': '/api/batchExportCardExcel', 'content_type': 'json'},
 'task': {'method': 'GET', 'path': '/api/task/{taskId}', 'content_type': 'json'},
 'card_01': {'method': 'POST', 'path': '/api/card/ea6bc6c111ba24410aba0ad8/data', 'content_type': 'json'},
 'card_02': {'method': 'POST', 'path': '/api/card/hc04d154abc4641289d14647/data', 'content_type': 'json'},
 'card_03': {'method': 'POST', 'path': '/api/card/w0890cbf3b50c48b3b8c74af/data', 'content_type': 'json'},
 'card_04': {'method': 'POST', 'path': '/api/card/o8421bd92b8764023af85004/data', 'content_type': 'json'},
 'card_05': {'method': 'POST', 'path': '/api/card/dc89c6232d38148178762f40/data', 'content_type': 'json'},
 'card_06': {'method': 'POST', 'path': '/api/card/l40c8e74f45804f81812a7cc/data', 'content_type': 'json'},
 'card_07': {'method': 'POST', 'path': '/api/card/v9c23bcf1c8794fa180b1ccb/data', 'content_type': 'json'},
 'card_08': {'method': 'POST', 'path': '/api/card/l2f2d18fe72ef4b8b8851ed0/data', 'content_type': 'json'},
 'card_09': {'method': 'POST', 'path': '/api/card/hcea82ee355624105adf8fdc/data', 'content_type': 'json'},
 'card_10': {'method': 'POST', 'path': '/api/card/hc3c7c89de095498498a4f11/data', 'content_type': 'json'},
 'card_11': {'method': 'POST', 'path': '/api/card/a2dbfc383a53446bcb961132/data', 'content_type': 'json'},
 'card_12': {'method': 'POST', 'path': '/api/card/i1805095a0ba04845879e018/data', 'content_type': 'json'},
 'card_13': {'method': 'POST', 'path': '/api/card/x52169347744c401fa4eac70/data', 'content_type': 'json'},
 'card_14': {'method': 'POST', 'path': '/api/card/q76547603eb944316b17b0f1/data', 'content_type': 'json'},
 'card_15': {'method': 'POST', 'path': '/api/card/l1ffa33d3cfaa4f29a0dc4dc/data', 'content_type': 'json'},
 'card_16': {'method': 'POST', 'path': '/api/card/u49129990e4b14728ab14751/data', 'content_type': 'json'},
 'card_17': {'method': 'POST', 'path': '/api/card/qf28fe2e89f6742e6a3554fb/data', 'content_type': 'json'},
 'card_18': {'method': 'POST', 'path': '/api/card/kc476e3b6eb2e43e38313c6f/data', 'content_type': 'json'},
 'card_19': {'method': 'POST', 'path': '/api/card/wb60f1578e5f84cb0a56d2c7/data', 'content_type': 'json'},
 'card_20': {'method': 'POST', 'path': '/api/card/h15abed23f2494d158d12e12/data', 'content_type': 'json'},
 'card_21': {'method': 'POST', 'path': '/api/card/mbba7b56b27f545caa4c6acf/data', 'content_type': 'json'},
 'card_22': {'method': 'POST', 'path': '/api/card/l6a04d3e32bbc49098ae579a/data', 'content_type': 'json'},
 'favorite_add': {'method': 'POST',
                  'path': '/api/favorite/add',
                  'content_type': 'json',
                  'desc': '收藏',
                  'source': 'bi_b4摇钱树货主利润表商务.md'},
 'favorite_list': {'method': 'GET',
                   'path': '/api/favorite/list',
                   'content_type': 'json',
                   'desc': '收藏列表',
                   'source': 'bi_b4摇钱树货主利润表商务.md'}}

if __name__ == "__main__":
    import importlib.util as _u
    _p = Path(__file__).resolve().parents[3] / "查询引擎" / "执行器核心.py"
    _s = _u.spec_from_file_location("执行器核心", _p)
    _m = _u.module_from_spec(_s)
    _s.loader.exec_module(_m)
    raise SystemExit(_m.main({"doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
                             "system": SYSTEM, "default_base": DEFAULT_BASE,
                             "actions": ACTIONS, "common": COMMON}))