#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_h2调价记录.md 文档级执行器（薄包装；契约见 references/pms_h商品调价/，实现见共享核心）。
本册处理全公司调价日志的查询与导出；调价发起见 pms_h1，审批见 pms_i1。
"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_h2调价记录.md"
FOLDER="pms_h商品调价"
TRIGGERS = ["调价记录","调价记录列表","全公司调价日志","导出调价记录","调价记录导出字段","按活动ID查调价记录","查某操作人的调价记录","看看调价历史","按商品编码查调价记录"]
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {
 'priceAdjustLogList': {'method':'POST','path':'/pms-main/channel/priceAdjustLogList/v100','content_type':'json',
                        'desc':'调价记录列表：6筛选项+page/pageSize；活动ID用 wholesaleDrugId（wholesaleId不过滤）',
                        'source':'pms_h2调价记录.md'},
 'priceAdjustLogChart': {'method':'POST','path':'/pms-main/channel/priceAdjustLogChart/v471','content_type':'json',
                         'desc':'价格走势：wholesaleId/priceType/beginTime/endTime，日期必填',
                         'source':'pms_h2调价记录.md'},
 'priceAdjustLogExport': {'method':'POST','path':'/pms-main/channel/priceAdjustLogExport/v100','content_type':'json',
                          'desc':'导出：仅6筛选项无分页，返回 data.{fileName,excel二维数组(17列)}',
                          'source':'pms_h2调价记录.md'},
}
# 全部只读；显式钉死避免被通用写关键词（export 含 import 子串等）误判
WRITE_ACTIONS = {
 'priceAdjustLogList': False, 'priceAdjustLogChart': False, 'priceAdjustLogExport': False,
}

if __name__=='__main__':
    main({
        "doc":DOC, "doc_path":DOC_PATH, "login_path":LOGIN_PATH,
        "system":SYSTEM, "default_base":DEFAULT_BASE,
        "actions":ACTIONS, "write_actions":WRITE_ACTIONS,
    })
