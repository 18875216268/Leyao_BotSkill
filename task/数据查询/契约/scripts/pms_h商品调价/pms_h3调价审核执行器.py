#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_h3调价审核.md 文档级执行器（薄包装；契约见 references 文档，实现见共享核心）。
与 pms_h商品调价（调价发起侧）是不同页面/不同接口族。
"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_h3调价审核.md"
FOLDER="pms_h商品调价"
TRIGGERS = ["商品调价审核","待审核的调价","调价审核列表","有哪些活动要审","价格档位审核","批量通过","批量拒绝","批量通过调价申请","批量拒绝调价","拒绝原因有哪些","通过备注有哪些","审核上传图片","审核备注拒绝原因","这条调价申请同意","撤销审核"]
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {
 # ---- 信息查询（读）----
 'auditWaitList': {'method':'POST','path':'/pms-main/sale/auditWaitList/v100','content_type':'json',
                   'desc':'待审列表：page/pageSize + 搜索条件（时间 YYYYMMDD），body 传参', 'source':'pms_h3调价审核.md'},
 'auditWaitListCount': {'method':'POST','path':'/pms-main/sale/auditWaitListCount/v100','content_type':'json',
                        'desc':'待审计数：data.count（无需分页参数）', 'source':'pms_h3调价审核.md'},
 'agreeNoteOptions': {'method':'POST','path':'/api/Purchase/getAuditAgreeNote/v330','content_type':'json',
                      'desc':'批量通过备注候选项（一般为空）', 'source':'pms_h3调价审核.md'},
 'refuseNoteOptions': {'method':'POST','path':'/api/Purchase/getAuditRefuseNote/v330','content_type':'json',
                       'desc':'批量拒绝备注候选项（4个原因）', 'source':'pms_h3调价审核.md'},
 'qiniuConfig': {'method':'POST','path':'/api/general/getQiNiuConfig/v371','content_type':'json',
                 'desc':'图片上传凭证：token/url/path', 'source':'pms_h3调价审核.md'},
 'priceTypeList': {'method':'POST','path':'/api/channel/getPriceTypeList/v350','content_type':'form',
                   'desc':'调价记录价格档位下拉，必传 wholesaleId（form）', 'source':'pms_h3调价审核.md'},
 'priceAdjustLogChart': {'method':'POST','path':'/pms-main/channel/priceAdjustLogChart/v471','content_type':'json',
                         'desc':'调价记录价格走势：wholesaleId/priceType/beginTime/endTime 必填（JSON body）', 'source':'pms_h3调价审核.md'},
 'priceAdjustLogList': {'method':'POST','path':'/pms-main/channel/priceAdjustLogList/v100','content_type':'json',
                        'desc':'调价记录列表（全公司日志，providerId 必填）', 'source':'pms_h3调价审核.md'},
 'adjustPriceAuditLog': {'method':'POST','path':'/pms-main/sale/adjustPriceAuditLog/v100','content_type':'json',
                         'desc':'调价审核日志', 'source':'pms_h3调价审核.md'},
 'viewAuditItem': {'method':'POST','path':'/pms-main/channel/viewAuditItem/v100','content_type':'json',
                    'desc':'详情页单档位待审项：wsdlId；无待审项 data=null', 'source':'pms_h3调价审核.md'},
 # ---- 写操作（须 --confirm-write）----
 'batchHandleAudit': {'method':'POST','path':'/pms-main/sale/batchHandleAudit/v393','content_type':'json',
                      'desc':'批量通过/拒绝：pass(1通过/0拒绝)/note/notePic/wsdlIds[]', 'source':'pms_h3调价审核.md'},
 'handleAuditItem': {'method':'POST','path':'/pms-main/sale/handleAuditItem/v351','content_type':'json',
                     'desc':'单项审核（详情页拒绝/同意）', 'source':'pms_h3调价审核.md'},
 'cancelAudit': {'method':'POST','path':'/sale/cancelAudit/v351','content_type':'json',
                 'desc':'撤销审核', 'source':'pms_h3调价审核.md'},
}
# 显式写操作判定：action 名含 audit 会被通用关键词规则误判为写，此处逐项钉死
WRITE_ACTIONS = {
    'auditWaitList': False, 'auditWaitListCount': False,
    'agreeNoteOptions': False, 'refuseNoteOptions': False,
    'qiniuConfig': False, 'priceTypeList': False,
    'priceAdjustLogChart': False, 'priceAdjustLogList': False,
    'adjustPriceAuditLog': False, 'viewAuditItem': False,
    'batchHandleAudit': True, 'handleAuditItem': True, 'cancelAudit': True,
}

if __name__=='__main__':
    main({
        "doc":DOC, "doc_path":DOC_PATH, "login_path":LOGIN_PATH,
        "system":SYSTEM, "default_base":DEFAULT_BASE,
        "actions":ACTIONS, "write_actions":WRITE_ACTIONS,
    })
