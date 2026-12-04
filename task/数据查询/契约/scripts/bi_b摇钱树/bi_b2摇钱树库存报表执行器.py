# -*- coding: utf-8 -*-
"""观远 BI · 摇钱树库存报表 执行器（薄包装，逻辑在共享核心）。"""

from pathlib import Path
import importlib.util

DOC = "bi_b2摇钱树库存报表.md"
FOLDER = "bi_b摇钱树"
DOC_PATH = Path(__file__).resolve().parents[2] / "references" / FOLDER / DOC
LOGIN_PATH = Path(__file__).resolve().parents[2] / "auth" / "bi_0登录器.py"
SYSTEM = "bi"
DEFAULT_BASE = "https://bi.leyopharm.com"
COMMON = {"pageId": "oc0649dcfa4654d72ac1307d"}

ACTIONS = {'pages': {'method': 'GET', 'path': '/api/page-v3', 'content_type': 'json'},
 'page': {'method': 'GET', 'path': '/api/page/{pageId}', 'content_type': 'json'},
 'card': {'method': 'POST', 'path': '/api/card/{cdId}/data', 'content_type': 'json'},
 'selector': {'method': 'POST', 'path': '/api/selector/{cdId}/data', 'content_type': 'json'},
 'export': {'method': 'POST', 'path': '/api/batchExportCardExcel', 'content_type': 'json'},
 'task': {'method': 'GET', 'path': '/api/task/{taskId}', 'content_type': 'json'},
 'card_01': {'method': 'POST', 'path': '/api/card/v7ecfbc9779dd4f93a088e7b/data', 'content_type': 'json'},
 'card_02': {'method': 'POST', 'path': '/api/card/f8537637f1d3346ce9e7a518/data', 'content_type': 'json'},
 'card_03': {'method': 'POST', 'path': '/api/card/o887f5d9d8a7d458e9ea2e54/data', 'content_type': 'json'},
 'card_04': {'method': 'POST', 'path': '/api/card/oe8525ab33e5348adab3558d/data', 'content_type': 'json'},
 'card_05': {'method': 'POST', 'path': '/api/card/c66a81dc9d2294083908e26e/data', 'content_type': 'json'},
 'card_06': {'method': 'POST', 'path': '/api/card/kde4bae6d34184ca7a361e5c/data', 'content_type': 'json'},
 'card_07': {'method': 'POST', 'path': '/api/card/ge8cdf459786e413ea1e7c7a/data', 'content_type': 'json'},
 'card_08': {'method': 'POST', 'path': '/api/card/f5e528b3bbdfb477eb1fbf17/data', 'content_type': 'json'},
 'card_09': {'method': 'POST', 'path': '/api/card/g0afe070225ee4c6d857d474/data', 'content_type': 'json'},
 'card_10': {'method': 'POST', 'path': '/api/card/c86ab2970ac9747faa0681c7/data', 'content_type': 'json'},
 'card_11': {'method': 'POST', 'path': '/api/card/r713e3852371d4bae8d4c6d8/data', 'content_type': 'json'},
 'card_12': {'method': 'POST', 'path': '/api/card/t292b8767a3794b358d06726/data', 'content_type': 'json'},
 'card_13': {'method': 'POST', 'path': '/api/card/h2a66e75d9e4b4c10b565595/data', 'content_type': 'json'},
 'card_14': {'method': 'POST', 'path': '/api/card/t81acd235302545419bd78f9/data', 'content_type': 'json'},
 'card_15': {'method': 'POST', 'path': '/api/card/l361af44d61f149cd9eaf5be/data', 'content_type': 'json'},
 'card_16': {'method': 'POST', 'path': '/api/card/e1d7e298f4f1d49ecb1949f7/data', 'content_type': 'json'},
 'card_17': {'method': 'POST', 'path': '/api/card/ea06d203bb0a34d8e9e4a9b1/data', 'content_type': 'json'},
 'card_18': {'method': 'POST', 'path': '/api/card/hbbcbeab9704b4c448dd214a/data', 'content_type': 'json'},
 'card_19': {'method': 'POST', 'path': '/api/card/l202ce74bde1e4bef919d78d/data', 'content_type': 'json'},
 'favorite_add': {'method': 'POST',
                  'path': '/api/favorite/add',
                  'content_type': 'json',
                  'desc': '收藏',
                  'source': 'bi_b2摇钱树库存报表.md'},
 'favorite_list': {'method': 'GET',
                   'path': '/api/favorite/list',
                   'content_type': 'json',
                   'desc': '收藏列表',
                   'source': 'bi_b2摇钱树库存报表.md'}}

if __name__ == "__main__":
    import importlib.util as _u
    _p = Path(__file__).resolve().parents[3] / "查询引擎" / "执行器核心.py"
    _s = _u.spec_from_file_location("执行器核心", _p)
    _m = _u.module_from_spec(_s)
    _s.loader.exec_module(_m)
    raise SystemExit(_m.main({"doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
                             "system": SYSTEM, "default_base": DEFAULT_BASE,
                             "actions": ACTIONS, "common": COMMON}))