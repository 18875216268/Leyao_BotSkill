#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scmzy_main.md 索引执行器（导航型，无直接API）；实际取数用同目录 *_商品列表*执行器.py"""
DOC="scmzy_main.md"
ACCOUNT_TYPE="自营"  # 权限类型（导航型执行器不取数，标注仅供一致性）
import json
if __name__ == "__main__":
    import sys
    if "--list-actions" in sys.argv:
        print(json.dumps({"ok": True, "doc": "scmzy_main.md", "actions": {}, "note": "索引执行器，无直接action；按场景用同目录其他执行器"}, ensure_ascii=False))
    else:
        print(json.dumps({"ok": True, "doc": "scmzy_main.md", "type": "index", "sub": "自营", "hint": "索引执行器，无直接action；按场景用同目录其他执行器", "siblings": ["商品查询","数据导出","活动修改","生命周期","新上架"]}, ensure_ascii=False))
