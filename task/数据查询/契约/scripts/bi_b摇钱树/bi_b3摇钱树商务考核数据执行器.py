# -*- coding: utf-8 -*-
"""观远 BI · 摇钱树商务考核数据 执行器（薄包装，逻辑在共享核心）。"""

from pathlib import Path
import importlib.util

DOC = "bi_b3摇钱树商务考核数据.md"
FOLDER = "bi_b摇钱树"
DOC_PATH = Path(__file__).resolve().parents[2] / "references" / FOLDER / DOC
LOGIN_PATH = Path(__file__).resolve().parents[2] / "auth" / "bi_0登录器.py"
SYSTEM = "bi"
DEFAULT_BASE = "https://bi.leyopharm.com"
COMMON = {"pageId": "u084ec3e72324428b9182ad0"}

ACTIONS = {'pages': {'method': 'GET', 'path': '/api/page-v3', 'content_type': 'json'},
 'page': {'method': 'GET', 'path': '/api/page/{pageId}', 'content_type': 'json'},
 'card': {'method': 'POST', 'path': '/api/card/{cdId}/data', 'content_type': 'json'},
 'selector': {'method': 'POST', 'path': '/api/selector/{cdId}/data', 'content_type': 'json'},
 'export': {'method': 'POST', 'path': '/api/batchExportCardExcel', 'content_type': 'json'},
 'task': {'method': 'GET', 'path': '/api/task/{taskId}', 'content_type': 'json'},
 'card_01': {'method': 'POST', 'path': '/api/card/n0b88b4ab6c894c3dab05b7a/data', 'content_type': 'json'},
 'card_02': {'method': 'POST', 'path': '/api/card/k60c6237f22c749119dfe569/data', 'content_type': 'json'},
 'card_03': {'method': 'POST', 'path': '/api/card/s6e6901975998456c8eaf136/data', 'content_type': 'json'},
 'card_04': {'method': 'POST', 'path': '/api/card/g0be68262ba914517940cee9/data', 'content_type': 'json'},
 'card_05': {'method': 'POST', 'path': '/api/card/q52d56daea9de4aa0b5bf14a/data', 'content_type': 'json'},
 'card_06': {'method': 'POST', 'path': '/api/card/k841328c83e2d47b6b6eec5f/data', 'content_type': 'json'},
 'card_07': {'method': 'POST', 'path': '/api/card/j5b899f883ec2407fb6db514/data', 'content_type': 'json'},
 'card_08': {'method': 'POST', 'path': '/api/card/mc45f44f8dd5343f995f1d73/data', 'content_type': 'json'},
 'card_09': {'method': 'POST', 'path': '/api/card/sad0d6e8534c444bfabf2755/data', 'content_type': 'json'},
 'favorite_add': {'method': 'POST',
                  'path': '/api/favorite/add',
                  'content_type': 'json',
                  'desc': '收藏',
                  'source': 'bi_b3摇钱树商务考核数据.md'},
 'favorite_list': {'method': 'GET',
                   'path': '/api/favorite/list',
                   'content_type': 'json',
                   'desc': '收藏列表',
                   'source': 'bi_b3摇钱树商务考核数据.md'}}

if __name__ == "__main__":
    import importlib.util as _u
    _p = Path(__file__).resolve().parents[3] / "查询引擎" / "执行器核心.py"
    _s = _u.spec_from_file_location("执行器核心", _p)
    _m = _u.module_from_spec(_s)
    _s.loader.exec_module(_m)
    raise SystemExit(_m.main({"doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
                             "system": SYSTEM, "default_base": DEFAULT_BASE,
                             "actions": ACTIONS, "common": COMMON}))