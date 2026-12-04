# -*- coding: utf-8 -*-
"""观远 BI · 摇钱树补货建议表 执行器（薄包装，逻辑在共享核心）。"""

from pathlib import Path
import importlib.util

DOC = "bi_b5摇钱树补货建议表.md"
FOLDER = "bi_b摇钱树"
DOC_PATH = Path(__file__).resolve().parents[2] / "references" / FOLDER / DOC
LOGIN_PATH = Path(__file__).resolve().parents[2] / "auth" / "bi_0登录器.py"
SYSTEM = "bi"
DEFAULT_BASE = "https://bi.leyopharm.com"
COMMON = {"pageId": "c9d87bf403006451585d7647"}

ACTIONS = {'pages': {'method': 'GET', 'path': '/api/page-v3', 'content_type': 'json'},
 'page': {'method': 'GET', 'path': '/api/page/{pageId}', 'content_type': 'json'},
 'card': {'method': 'POST', 'path': '/api/card/{cdId}/data', 'content_type': 'json'},
 'selector': {'method': 'POST', 'path': '/api/selector/{cdId}/data', 'content_type': 'json'},
 'export': {'method': 'POST', 'path': '/api/batchExportCardExcel', 'content_type': 'json'},
 'task': {'method': 'GET', 'path': '/api/task/{taskId}', 'content_type': 'json'},
 'card_01': {'method': 'POST', 'path': '/api/card/jc819ea09878643d9b3e78e9/data', 'content_type': 'json'},
 'card_02': {'method': 'POST', 'path': '/api/card/l4d4a113578de482d9964ed5/data', 'content_type': 'json'},
 'card_03': {'method': 'POST', 'path': '/api/card/h47241d5724cc4d22b754da7/data', 'content_type': 'json'},
 'card_04': {'method': 'POST', 'path': '/api/card/j8852564dd07a4f4f80680b9/data', 'content_type': 'json'},
 'card_05': {'method': 'POST', 'path': '/api/card/i5c69e378c88b4f45aa1886a/data', 'content_type': 'json'},
 'card_06': {'method': 'POST', 'path': '/api/card/nfb156dddf184427480e4d80/data', 'content_type': 'json'},
 'card_07': {'method': 'POST', 'path': '/api/card/s36621e67996f46c0a2af345/data', 'content_type': 'json'},
 'card_08': {'method': 'POST', 'path': '/api/card/ued8edab976d54e668e189ac/data', 'content_type': 'json'},
 'card_09': {'method': 'POST', 'path': '/api/card/t82607ca4dece45cc9faf351/data', 'content_type': 'json'},
 'card_10': {'method': 'POST', 'path': '/api/card/pfc7de8db55cb493cbe147d1/data', 'content_type': 'json'},
 'card_11': {'method': 'POST', 'path': '/api/card/h91b7228bbc0c4c56951679f/data', 'content_type': 'json'},
 'card_12': {'method': 'POST', 'path': '/api/card/te0793c412d264d62be8642d/data', 'content_type': 'json'},
 'card_13': {'method': 'POST', 'path': '/api/card/p4f280b7a83c14a389e293ea/data', 'content_type': 'json'},
 'card_14': {'method': 'POST', 'path': '/api/card/b04f8697f3d084b0ea18b56a/data', 'content_type': 'json'},
 'card_15': {'method': 'POST', 'path': '/api/card/vcdb074236ac142e4bc8a49d/data', 'content_type': 'json'},
 'card_16': {'method': 'POST', 'path': '/api/card/g45ecd397550f4c87a7043b3/data', 'content_type': 'json'},
 'card_17': {'method': 'POST', 'path': '/api/card/h28e3ed9b8c644b0fbf0ed7f/data', 'content_type': 'json'},
 'card_18': {'method': 'POST', 'path': '/api/card/o40ed3581d49d4547bd17c46/data', 'content_type': 'json'},
 'card_19': {'method': 'POST', 'path': '/api/card/debb04b5f2d0a497499271fa/data', 'content_type': 'json'},
 'card_20': {'method': 'POST', 'path': '/api/card/s649611eb371742d8a8f5e6a/data', 'content_type': 'json'},
 'card_21': {'method': 'POST', 'path': '/api/card/xca32167c03a7471ea810f54/data', 'content_type': 'json'},
 'card_22': {'method': 'POST', 'path': '/api/card/mb3333549b9694e46bc762f8/data', 'content_type': 'json'},
 'card_23': {'method': 'POST', 'path': '/api/card/j0623ba7447184ea0a901183/data', 'content_type': 'json'},
 'favorite_add': {'method': 'POST',
                  'path': '/api/favorite/add',
                  'content_type': 'json',
                  'desc': '收藏',
                  'source': 'bi_b5摇钱树补货建议表.md'},
 'favorite_list': {'method': 'GET',
                   'path': '/api/favorite/list',
                   'content_type': 'json',
                   'desc': '收藏列表',
                   'source': 'bi_b5摇钱树补货建议表.md'}}

if __name__ == "__main__":
    import importlib.util as _u
    _p = Path(__file__).resolve().parents[3] / "查询引擎" / "执行器核心.py"
    _s = _u.spec_from_file_location("执行器核心", _p)
    _m = _u.module_from_spec(_s)
    _s.loader.exec_module(_m)
    raise SystemExit(_m.main({"doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
                             "system": SYSTEM, "default_base": DEFAULT_BASE,
                             "actions": ACTIONS, "common": COMMON}))