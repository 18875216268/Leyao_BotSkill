# -*- coding: utf-8 -*-
"""观远 BI · 摇钱树销售进度 执行器（薄包装，逻辑在共享核心）。"""

from pathlib import Path
import importlib.util

DOC = "bi_b1摇钱树销售进度.md"
FOLDER = "bi_b摇钱树"
DOC_PATH = Path(__file__).resolve().parents[2] / "references" / FOLDER / DOC
LOGIN_PATH = Path(__file__).resolve().parents[2] / "auth" / "bi_0登录器.py"
SYSTEM = "bi"
DEFAULT_BASE = "https://bi.leyopharm.com"
COMMON = {"pageId": "s3d33753607c3430a8b2e146"}

ACTIONS = {'pages': {'method': 'GET', 'path': '/api/page-v3', 'content_type': 'json'},
 'page': {'method': 'GET', 'path': '/api/page/{pageId}', 'content_type': 'json'},
 'card': {'method': 'POST', 'path': '/api/card/{cdId}/data', 'content_type': 'json'},
 'selector': {'method': 'POST', 'path': '/api/selector/{cdId}/data', 'content_type': 'json'},
 'export': {'method': 'POST', 'path': '/api/batchExportCardExcel', 'content_type': 'json'},
 'task': {'method': 'GET', 'path': '/api/task/{taskId}', 'content_type': 'json'},
 'card_01': {'method': 'POST', 'path': '/api/card/g5c849398cf6f490ba0e9a5c/data', 'content_type': 'json'},
 'card_02': {'method': 'POST', 'path': '/api/card/m8f1d3148ff71417680a00c6/data', 'content_type': 'json'},
 'card_03': {'method': 'POST', 'path': '/api/card/e8d318ee9de154560afa811a/data', 'content_type': 'json'},
 'card_04': {'method': 'POST', 'path': '/api/card/qc1fa1ce1a8214786b139673/data', 'content_type': 'json'},
 'card_05': {'method': 'POST', 'path': '/api/card/ce2dabe25516641cd91dda0b/data', 'content_type': 'json'},
 'card_06': {'method': 'POST', 'path': '/api/card/e0b71fce0686f4548a9a412b/data', 'content_type': 'json'},
 'card_07': {'method': 'POST', 'path': '/api/card/hcc045542a1bc4fe3b25bfd6/data', 'content_type': 'json'},
 'card_08': {'method': 'POST', 'path': '/api/card/ia7c0520b9e3549399c96651/data', 'content_type': 'json'},
 'card_09': {'method': 'POST', 'path': '/api/card/dcc02551cd4a24e788e6b0cd/data', 'content_type': 'json'},
 'card_10': {'method': 'POST', 'path': '/api/card/b7213a4badb81418286a4640/data', 'content_type': 'json'},
 'card_11': {'method': 'POST', 'path': '/api/card/jbca3fb2d32c34854b524aba/data', 'content_type': 'json'},
 'card_12': {'method': 'POST', 'path': '/api/card/r1e015a0c1889460694cc932/data', 'content_type': 'json'},
 'card_13': {'method': 'POST', 'path': '/api/card/l36e423cbb49847a6b9cb07b/data', 'content_type': 'json'},
 'card_14': {'method': 'POST', 'path': '/api/card/q07f80a11e7f44dd38dbf27c/data', 'content_type': 'json'},
 'card_15': {'method': 'POST', 'path': '/api/card/i0a8a9503185046978ce560a/data', 'content_type': 'json'},
 'card_16': {'method': 'POST', 'path': '/api/card/nf01a97271a544e08a8f59f4/data', 'content_type': 'json'},
 'card_17': {'method': 'POST', 'path': '/api/card/bdb3381cf6ad94260be55922/data', 'content_type': 'json'},
 'card_18': {'method': 'POST', 'path': '/api/card/m59363ca95b734fc0b3f6b1a/data', 'content_type': 'json'},
 'favorite_add': {'method': 'POST',
                  'path': '/api/favorite/add',
                  'content_type': 'json',
                  'desc': '收藏',
                  'source': 'bi_b1摇钱树销售进度.md'},
 'favorite_list': {'method': 'GET',
                   'path': '/api/favorite/list',
                   'content_type': 'json',
                   'desc': '收藏列表',
                   'source': 'bi_b1摇钱树销售进度.md'}}

if __name__ == "__main__":
    import importlib.util as _u
    _p = Path(__file__).resolve().parents[3] / "查询引擎" / "执行器核心.py"
    _s = _u.spec_from_file_location("执行器核心", _p)
    _m = _u.module_from_spec(_s)
    _s.loader.exec_module(_m)
    raise SystemExit(_m.main({"doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
                             "system": SYSTEM, "default_base": DEFAULT_BASE,
                             "actions": ACTIONS, "common": COMMON}))