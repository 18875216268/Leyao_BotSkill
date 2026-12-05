#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""活动提报_拼团.md 文档级执行器（查询/预检/提报/诊所/自进化入口）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC = "活动提报_拼团.md"
FOLDER = "scm_h活动提报"
SYSTEM = "scm"
ACCOUNT_TYPE = "自营"  # 权限类型（非账号）；由登录器按类型解析凭证
LOGIN_PATH = ROOT.parent / "auth" / "scm_0登录器.py"
DOC_PATH = ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE = "https://scm.ysbang.cn"
COMMON = {"platform": "scm-admin", "version": "1.0.3", "ex": "PinTuanBatchShelf"}

ACTIONS = {
    # ---- 查询 ----
    "getAllUsefulGroupThemes": {
        "method": "POST", "path": "/scm-goods/theme/getAllUsefulGroupThemes", "content_type": "json",
        "defaults": {}, "note": "全部主题+分类：allThemes/recommendThemes/themeLabelListOutModels；分类体系后端下发，不写死。操作前自进化：python -S task/数据查询/契约/scripts/scm_h活动提报/拼团_主题漂移检测.py（退出码0无漂移/2需看输出区分新账号建档或真漂移/1失败），真漂移时加 --evolve 生成适配引导。"},
    "applyRules": {
        "method": "POST", "path": "/scm-goods/theme/applyRules", "content_type": "json",
        "defaults": {}, "note": "全局规则 HTML（无入参，规则 tooltip）。"},
    "beforeAddToGroupWsAct": {
        "method": "POST", "path": "/scm-goods/drug/beforeAddToGroupWsAct", "content_type": "json",
        "defaults": {}, "note": "选主题预检：--set themeId=<id>。返回 themeInfo(describe/priceAutoRule/drugIds/busiScopeIds/timeRangeList) + url/wholeSaleUrl/nightGroupUrl + needNewTemplate/showBlackAreaGroup/deliver/providerInfo。动态内容必读。"},
    "exportThemeDrug": {
        "method": "POST", "path": "/export-file/file/exportThemeDrug/v100", "content_type": "json",
        "defaults": {}, "note": "下载指定商品清单：--set id=<themeId> --set providerId=<providerId>。drugIds 非空/accessNewFlag=1 时先下载，只提报清单内商品；drugIds='-1' 可能无实际清单，以下载内容为准。"},
    "getRecGroupConfig": {
        "method": "POST", "path": "/scm-goods/provider/getRecGroupConfig", "content_type": "json",
        "defaults": {}, "note": "参团设置读取（无入参）；返回 priceCutList 下拉与复制开关，按实际返回字段处理。"},
    "getPtoolList": {
        "method": "POST", "path": "/scm-goods/Ptool/getPtoolList", "content_type": "json",
        "defaults": {}, "note": "拼团工具列表；部分账号未启用时返回 40002（账号能力差异，非错误）。"},
    "checkProdDateNecessary": {
        "method": "POST", "path": "/scm-goods/sysConf/checkProdDateNecessary", "content_type": "json",
        "defaults": {}, "note": "生产日期必填校验。"},
    "getUsefulClinicThemes": {
        "method": "POST", "path": "/scm-goods/theme/getUsefulClinicThemes", "content_type": "json",
        "defaults": {}, "note": "诊所主题列表。"},
    "getClinicProviders": {
        "method": "POST", "path": "/scm-goods/provider/getClinicProviders", "content_type": "json",
        "defaults": {}, "note": "诊所供应商列表（可能为空）。"},
    # ---- 预检 / 预览（multipart）----
    "beforeAddToGroupWs": {
        "method": "POST", "path": "/scm-goods/drug/beforeAddToGroupWs", "content_type": "json",
        "defaults": {}, "note": "单ID预检：{themeId,isCopyStoretype,isCopyArea,copyId,storetypeGpId,areaGroupId,wholesaleId|drugId,warehouseCode,timeRangeId,copyThemeIds,isFromFindGoods}→40001检查商品通过。"},
    "importBatchGroupWs": {
        "method": "POST", "path": "/scm-goods/excelGoods/importBatchGroupWs", "content_type": "multipart",
        "defaults": {}, "note": "【multipart，必须 --file <xlsx>】读取活动信息→预览。文件字段名 file；其余 themeId/providerId/isCopyStoretypeGpId/isCopyArea/importType/storetypeGpId/areaGroupId/warehouseCode/isCopyVirtual/isCopyRestrict/isCopyDeliverType/isCheckDiff/isCopyTraceCode/manualSyncTraceCode/isTraceCode/timeRangeId。返回 noteList 预览行（含 accessPrice，核对成团价≤准入价）。注意是 excelGoods 不是 drug。"},
    "iBGCheckIsNewTemplate": {
        "method": "POST", "path": "/scm-goods/excelGoods/iBGCheckIsNewTemplate", "content_type": "multipart",
        "defaults": {}, "note": "【multipart，--file】夜间新模板校验（needNewTemplate=1 时）。"},
    # ---- 提报（写）----
    "importGroupWs": {
        "method": "POST", "path": "/scm-goods/drug/importGroupWs", "content_type": "json",
        "defaults": {},
        "note": "【写】批量提报（Excel活动ID/单活动ID/近7天/Top200/Excel商品ID 5种共用）。importType/addType 刻意不列固定值——随主题/账号变化，按总纲§3从实际提交请求取，不用前端映射表推算。成功ID在 successNoteList[].wholesaleId。需 --confirm-write 且 --payload-file 提供完整 body。"},
    "addToGroupWs": {
        "method": "POST", "path": "/scm-goods/drug/addToGroupWs", "content_type": "json",
        "defaults": {}, "note": "【写】单个商品ID提报（跳 GroupEdit），无 importType；字段以实际提交请求为准（Playwright 监听）。写前经 beforeAddToGroupWs 预检。需 --confirm-write。"},
    "editRecGroupConfig": {
        "method": "POST", "path": "/scm-goods/provider/editRecGroupConfig", "content_type": "json",
        "defaults": {}, "note": "【写】参团设置保存；空参报 40003 请选择活动来源，需 activitySource。需 --confirm-write。"},
    "iBGTemplateChangeOldToNew": {
        "method": "POST", "path": "/scm-goods/excelGoods/iBGTemplateChangeOldToNew", "content_type": "multipart",
        "defaults": {}, "note": "【写，multipart】夜间模板旧转新。需 --confirm-write。"},
    # ---- 诊所族 ----
    "beforeAddToClinicGroupWsAct": {
        "method": "POST", "path": "/scm-goods/clinicGroup/beforeAddToClinicGroupWsAct", "content_type": "json",
        "defaults": {}, "note": "诊所：选主题预检（仅公共参数；ex 由 COMMON 统一注入 PinTuanBatchShelf）。"},
    "beforeAddToClinicGroupWs": {
        "method": "POST", "path": "/scm-goods/clinicGroup/beforeAddToClinicGroupWs", "content_type": "json",
        "defaults": {}, "note": "诊所：采购活动ID预检（含 importType/wholesaleId；ex 由 COMMON 统一注入）。"},
    "addToClinicGroupWsAct": {
        "method": "POST", "path": "/scm-goods/clinicGroup/addToClinicGroupWsAct", "content_type": "json",
        "defaults": {}, "note": "诊所：预检拿商品详情，入参 {wholesaleId,copyId,themeId,areaGroupId,isCopyArea,warehouseCode,isCopyVirtual,isCopyRestrict,isCopyTraceCode}。"},
    "importClinicGroupWs": {
        "method": "POST", "path": "/scm-goods/clinicGroup/importClinicGroupWs", "content_type": "multipart",
        "defaults": {}, "note": "【写，multipart，--file】诊所批量提报。需 --confirm-write。"},
    "addToClinicGroupWs": {
        "method": "POST", "path": "/scm-goods/clinicGroup/addToClinicGroupWs", "content_type": "json",
        "defaults": {}, "note": "【写】诊所单ID最终提交（跳 clinic-group-single-shelf 后）。约62字段含 oldData（源活动DTO的JSON字符串快照）。需 --confirm-write。"},
    "batchClinicGroupWs": {
        "method": "POST", "path": "/scm-goods/clinicGroup/batchClinicGroupWs", "content_type": "json",
        "defaults": {}, "note": "【写】诊所批量提交（推荐参团/智能推荐）。需 --confirm-write。"},
}

# 显式读写覆盖：before*/export* 是只读预检/导出，核心关键字会误判为写
WRITE_ACTIONS = {
    "getAllUsefulGroupThemes": False, "applyRules": False,
    "beforeAddToGroupWsAct": False, "exportThemeDrug": False,
    "getRecGroupConfig": False, "getPtoolList": False, "checkProdDateNecessary": False,
    "getUsefulClinicThemes": False, "getClinicProviders": False,
    "beforeAddToGroupWs": False, "importBatchGroupWs": False, "iBGCheckIsNewTemplate": False,
    "beforeAddToClinicGroupWsAct": False, "beforeAddToClinicGroupWs": False,
    "addToClinicGroupWsAct": False,
    # 真实写（部分命中关键字，显式声明确保不漏）
    "importGroupWs": True, "addToGroupWs": True, "editRecGroupConfig": True,
    "iBGTemplateChangeOldToNew": True,
    "importClinicGroupWs": True, "addToClinicGroupWs": True, "batchClinicGroupWs": True,
}

if __name__ == "__main__":
    raise SystemExit(main({
        "doc": DOC, "doc_path": DOC_PATH, "login_path": LOGIN_PATH,
        "system": SYSTEM, "account_type": ACCOUNT_TYPE,
        "default_base": DEFAULT_BASE,
        "actions": ACTIONS, "common": COMMON, "write_actions": WRITE_ACTIONS,
    }))
