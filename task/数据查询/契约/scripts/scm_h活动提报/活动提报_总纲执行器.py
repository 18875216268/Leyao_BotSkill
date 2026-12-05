#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""活动提报_总纲.md 文档级执行器（薄包装；公共流程：验证/下架/自进化入口）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC = "活动提报_总纲.md"
FOLDER = "scm_h活动提报"
SYSTEM = "scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH = ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH = ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE = "https://scm.ysbang.cn"
COMMON = {"platform": "scm-admin", "version": "1.0.3"}

ACTIONS = {
    # ---- 查询 / 验证 ----
    "wsList": {
        "method": "POST", "path": "/scm-goods/wholesaleDrug/wsList", "content_type": "json",
        "defaults": {"status": -1, "pageNo": 1, "pageSize": 20, "searchInfo": ""},
        "note": "验证活动：按源活动ID或商品ID查，status=-1全状态；status 0/1=存在。列表可能延迟，按活动ID单独复查（总纲 §6）。"},
    "getAreaGroupDropList": {
        "method": "POST", "path": "/scm-goods/wholesaleDrug/getAreaGroupDropList", "content_type": "json",
        "defaults": {}, "note": "业务商圈字典 [{id,groupName,...}]，取 id 填表；动态，不写死。"},
    "getStoreTypeGroup": {
        "method": "POST", "path": "/scm-goods/wholesaleDrug/getStoreTypeGroup", "content_type": "json",
        "defaults": {}, "note": "供货对象字典 [{id,groupName,storeSubtypes}]，取 id 填表；动态。"},
    "getStoreGroupList": {
        "method": "POST", "path": "/scm-goods/wholesaleDrug/getStoreGroupList", "content_type": "json",
        "defaults": {}, "note": "控销组字典；isRestrict 非0时 restrictGroupId 取返回的 storeGroupId。"},
    "getWarehouseList": {
        "method": "POST", "path": "/scm-goods/provider/getWarehouseList", "content_type": "json",
        "defaults": {}, "note": "发货仓字典；radio必选、选定后不可改；动态取 warehouseCode。"},
    "getConfigUnitsByDrugId": {
        "method": "POST", "path": "/scm-goods/wholesaleDrug/getConfigUnitsByDrugId", "content_type": "json",
        "defaults": {}, "note": "非中药单位白名单（中文单位）；Excel「最小发货单位」必须从中取。"},
    "getTcmUnits": {
        "method": "POST", "path": "/scm-goods/wholesaleDrug/getTcmUnits", "content_type": "json",
        "defaults": {}, "note": "中药单位白名单。"},
    # ---- 下架（写）----
    "applyOffGroup": {
        "method": "POST", "path": "/scm-goods/GroupWs/applyOff", "content_type": "json",
        "defaults": {}, "note": "【写】普通拼团下架。入参 {wholesaleId, pauseNote}；pauseNote=原因：备注。复查 status=3。需 --confirm-write。"},
    "applyOffClinic": {
        "method": "POST", "path": "/scm-goods/clinicGroup/applyOff", "content_type": "json",
        "defaults": {}, "note": "【写】诊所拼团下架（wholesaleType=拼团 且 clinicType∉[0,3]）。入参 {wholesaleId, pauseNote}。需 --confirm-write。"},
    "pauseFs": {
        "method": "POST", "path": "/scm-goods/WholesaleDrugES2/pause", "content_type": "json",
        "defaults": {}, "note": "【写】批购包邮/一口价下架。入参 {id, pauseNote}（参数名是 id 不是 wholesaleId）。复查 status=4。需 --confirm-write。"},
}

# 显式写操作覆盖（pause 未命中核心关键字规则）
WRITE_ACTIONS = {
    "applyOffGroup": True, "applyOffClinic": True, "pauseFs": True,
}

if __name__ == "__main__":
    raise SystemExit(main({
        "doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
        "system": SYSTEM, "account_type": ACCOUNT_TYPE,
        "default_base": DEFAULT_BASE,
        "actions": ACTIONS, "common": COMMON, "write_actions": WRITE_ACTIONS,
    }))
