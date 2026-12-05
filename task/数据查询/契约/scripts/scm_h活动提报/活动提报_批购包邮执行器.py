#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""活动提报_批购包邮.md 文档级执行器（预检/提报/单条/返佣）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC = "活动提报_批购包邮.md"
FOLDER = "scm_h活动提报"
SYSTEM = "scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH = ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH = ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE = "https://scm.ysbang.cn"
COMMON = {"platform": "scm-admin", "version": "1.0.3", "ex": "batchFreeShippingShelf"}

ACTIONS = {
    # ---- 查询 / 预检 ----
    "beforeAddToFsWsAct": {
        "method": "POST", "path": "/scm-goods/freeShipping/beforeAddToFsWsAct", "content_type": "json",
        "defaults": {},
        "note": "【自进化入口】进入页面即调，无入参。返回 url/wholeSaleUrl(模板)、storeTypes、areaGroups、deliver、providerInfo、cashcowFreeMinCash、canShow/agreementHtml、返佣配置、showBlackAreaGroup。模板与字典一律取此处返回，不写死；模板下载后解析非空列头。"},
    "beforeAddToFsWs": {
        "method": "POST", "path": "/scm-goods/freeShipping/beforeAddToFsWs", "content_type": "json",
        "defaults": {}, "note": "单条提报预检。"},
    "getWholesale": {
        "method": "POST", "path": "/scm-goods/freeShipping/getWholesale", "content_type": "json",
        "defaults": {}, "note": "单条提报（编辑页）加载详情。"},
    # ---- 提报（写）----
    "batchAddFS": {
        "method": "POST", "path": "/scm-goods/freeShipping/batchAddFS", "content_type": "multipart",
        "defaults": {},
        "note": "【写，必须 --file <xlsx>】批量上传提报主路径。字段：areaGroupId/copyId(1采购活动ID,0商品ID)/isCopyArea/isCopyStoretype/isCopyRestrictGroup/isCopyDeliverType/isRestrict/restrictGroupId/storetypeGpId/beginDate/endDate/warehouseCode/isCopyTraceCode/manualSyncTraceCode/isTraceCode/isCopyStoretypeGpId/file + 公共参数；条件字段 isRebateCommission/blackProvinceAreaCodes/deliveryProviderId。drugId/wholesaleId不进包；非采购活动ID模式强制 isCopyDeliverType=0。日期动态算(当天00:00 / 当天+10年23:59:59，源码 dayjs().add(10,'year').endOf('date'))，上限2038-01-01；字符串格式按总纲§3从实际请求取。成功ID在 successWholesaleIds。需 --confirm-write。"},
    "addWholesale": {
        "method": "POST", "path": "/scm-goods/freeShipping/addWholesale", "content_type": "json",
        "defaults": {}, "note": "【写】单条提报（编辑页），不传 blackProvinceAreaCodes。40042 时含价格费率变化则页面重载并停止本次提交（需人工核对新费率重试），否则 checkExist=0 重试一次。需 --confirm-write。"},
    "confirmRebateCommissionAgreement": {
        "method": "POST", "path": "/scm-goods/freeShipping/confirmRebateCommissionAgreement", "content_type": "json",
        "defaults": {}, "note": "【写】返佣协议确认；返佣模式提交前必须先调，否则提示请先确认帮帮乐推企业服务协议。需 --confirm-write。"},
}

# 显式读写覆盖（confirm 未命中核心关键字规则；before/get 是只读）
WRITE_ACTIONS = {
    "beforeAddToFsWsAct": False, "beforeAddToFsWs": False, "getWholesale": False,
    "batchAddFS": True, "addWholesale": True, "confirmRebateCommissionAgreement": True,
}

if __name__ == "__main__":
    raise SystemExit(main({
        "doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
        "system": SYSTEM, "account_type": ACCOUNT_TYPE,
        "default_base": DEFAULT_BASE,
        "actions": ACTIONS, "common": COMMON, "write_actions": WRITE_ACTIONS,
    }))
