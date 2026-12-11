#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_h1商品调价.md 文档级执行器（薄包装；契约见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_h1商品调价.md"
FOLDER="pms_h商品调价"
TRIGGERS = ["商品调价","改价格","改单体价","直接调价","批量调价","批量调价上传","上传活动价格","一键调价","快速调价","档位价格","各档位价格","六档价格","改活动备注","批量调价模板"]
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {
 # ---- 信息查询（读）----
 'productList': {'method':'POST','path':'/pms-main/channel/getDrugProductList/v1540','content_type':'json','source':'pms_h1商品调价.md'},
 'productCount': {'method':'POST','path':'/pms-main/channel/getDrugProductCount/v1540','content_type':'json','source':'pms_h1商品调价.md'},
 'onSaleProductList': {'method':'POST','path':'/pms-main/channel/getOnSaleProductList/v1540','content_type':'json','source':'pms_h1商品调价.md'},
 'wholesaleDrugList': {'method':'POST','path':'/api/channel/wholesaleDrugList/v1630','content_type':'form','source':'pms_h1商品调价.md'},
 'wholesaleDrugCount': {'method':'POST','path':'/api/channel/wholesaleDrugCount/v1630','content_type':'json','source':'pms_h1商品调价.md'},
 'dayAdjustPriceCount': {'method':'POST','path':'/pms-main/channel/getDayAdjustPriceCount/v1540','content_type':'json','source':'pms_h1商品调价.md'},
 'wholesaleDrugCondList': {'method':'POST','path':'/api/channel/wholesaleDrugCondList/v350','content_type':'json','source':'pms_h1商品调价.md'},
 'userAreaGroup': {'method':'POST','path':'/api/Index/getUserAreaGroup/v436','content_type':'json','source':'pms_h1商品调价.md'},
 'queryNewDrug': {'method':'POST','path':'/pms-main/channel/queryNewDrug/v1540','content_type':'json','source':'pms_h1商品调价.md'},
 'fastAdjustPriceList': {'method':'POST','path':'/pms-main/channel/getFastAdjustPriceList/v1540','content_type':'json','source':'pms_h1商品调价.md'},
 'wholesaleDrugPrice': {'method':'POST','path':'/api/channel/getWholesaleDrugPrice/v508','content_type':'json','desc':'修改价格弹窗档位源','source':'pms_h1商品调价.md'},
 'priceTypeList': {'method':'POST','path':'/api/channel/getPriceTypeList/v350','content_type':'json','desc':'调价记录价格筛选下拉，必传 wholesaleId','source':'pms_h1商品调价.md'},
 # ---- 平台数据（读，每日限流20次）----
 'lineChartData': {'method':'POST','path':'/api/statistics/getLineChartDataByDrugId/V436','content_type':'json','source':'pms_h1商品调价.md'},
 'topData': {'method':'POST','path':'/api/statistics/getTopDataByDrugId/V436','content_type':'json','source':'pms_h1商品调价.md'},
 'marketOverallData': {'method':'POST','path':'/api/statistics/getMarketOverallDataByDrugId/V436','content_type':'json','source':'pms_h1商品调价.md'},
 'saleStoreNumberChart': {'method':'POST','path':'/api/statistics/getDrugSaleStoreNumberForChart/v394','content_type':'json','source':'pms_h1商品调价.md'},
 'platformDataTimes': {'method':'POST','path':'/api/drugs/getPlatformDataTimes/v394','content_type':'json','source':'pms_h1商品调价.md'},
 'drugRecommendIndex': {'method':'POST','path':'/api/drugs/getDrugRecommendIndex/v394','content_type':'json','source':'pms_h1商品调价.md'},
 # ---- 调价记录与审核（读）----
 'drugInfoByWholesaleId': {'method':'POST','path':'/pms-main/channel/getDrugInfoByWholesaleId/v7150','content_type':'json','source':'pms_h1商品调价.md'},
 'priceAdjustLogChart': {'method':'POST','path':'/pms-main/channel/priceAdjustLogChart/v471','content_type':'json','source':'pms_h1商品调价.md'},
 'priceAdjustLogList': {'method':'POST','path':'/pms-main/channel/priceAdjustLogList/v100','content_type':'json','desc':'全公司日志，providerId 必填','source':'pms_h1商品调价.md'},
 'checkWholesaleAudit': {'method':'POST','path':'/pms-main/channel/checkWholesaleAudit/v351','content_type':'json','source':'pms_h1商品调价.md'},
 'viewAuditItem': {'method':'POST','path':'/pms-main/channel/viewAuditItem/v100','content_type':'json','source':'pms_h1商品调价.md'},
 'auditCheckNotice': {'method':'POST','path':'/api/sale/getAuditCheckNotice/v393','content_type':'form','desc':'审核计数 auditNum/passNoticeNum/refuseNoticeNum','source':'pms_h1商品调价.md'},
 'auditingWholesaleList': {'method':'POST','path':'/pms-main/channel/listAuditingAdjustPriceWholesale/v18100','content_type':'json','desc':'审核中活动列表，响应大易超时，建议缩小 pageSize','source':'pms_h1商品调价.md'},
 # ---- 业务操作（写，须 --confirm-write）----
 'updatePrice': {'method':'POST','path':'/api/channel/updatePrice/v397','content_type':'json','desc':'直接调价；prices 为 JSON 字符串','source':'pms_h1商品调价.md'},
 'fastAdjustPriceBatch': {'method':'POST','path':'/pms-main/channel/fastAdjustPriceBatch/v1540','content_type':'json','source':'pms_h1商品调价.md'},
 'uploadFastAdjustPrice': {'method':'POST','path':'/pms-main/channel/uploadFastAdjustPrice/v1820','content_type':'multipart','desc':'批量调价预览（不写库），需 --file','source':'pms_h1商品调价.md'},
 'fastAdjustPriceUploadConfirm': {'method':'POST','path':'/pms-main/channel/fastAdjustPriceUploadConfirm/v1820','content_type':'json','desc':'批量调价落库（写），body 为数组','source':'pms_h1商品调价.md'},
 'editWholesaleNote': {'method':'POST','path':'/pms-main/channel/editWholesaleNote/v1070','content_type':'json','desc':'单条备注，JSON 非 form；备注不可空','source':'pms_h1商品调价.md'},
 'editWholesaleNoteMulti': {'method':'POST','path':'/pms-main/channel/editWholesaleNoteMulti/v1070','content_type':'multipart','desc':'批量备注，需 --file','source':'pms_h1商品调价.md'},
 'saveFastDwrLog': {'method':'POST','path':'/pms-main/channel/saveFastDwrLog/v17100','content_type':'json','desc':'操作日志，随提交触发','source':'pms_h1商品调价.md'},
 # ---- 导出与模板下载 ----
 'exportDrugProductList': {'method':'POST','path':'/pms-main/channel/exportDrugProductList/v1650','content_type':'json','source':'pms_h1商品调价.md'},
 'priceAdjustLogExport': {'method':'POST','path':'/pms-main/channel/priceAdjustLogExport/v100','content_type':'json','source':'pms_h1商品调价.md'},
 'priceTemplateExport': {'method':'POST','path':'/pms-main/channel/fastAdjustPriceTemplate/v1820','content_type':'json','desc':'批量调价模板下载','source':'pms_h1商品调价.md'},
 'noteTemplateExport': {'method':'POST','path':'/api/Index/downloadTemplate/v320','content_type':'form','desc':'批量备注模板下载','source':'pms_h1商品调价.md'},
 'wholesaleDrugExport': {'method':'POST','path':'/channel/wholesaleDrugExport/v1630','content_type':'json','source':'pms_h1商品调价.md'},
 'exportOnSaleProductList': {'method':'POST','path':'/pms-main/channel/exportOnSaleProductList/v18100','content_type':'json','source':'pms_h1商品调价.md'},
}

# 显式写操作覆盖：真写端点显式 True，避免命名歧义漏判；只读特例显式 False。
WRITE_ACTIONS = {
 # 真写端点：显式 True
 'updatePrice': True,
 'fastAdjustPriceBatch': True,
 'uploadFastAdjustPrice': True,       # 上传文件到服务端解析，非纯读；保守按写授权
 'fastAdjustPriceUploadConfirm': True,
 'editWholesaleNote': True,
 'editWholesaleNoteMulti': True,
 'saveFastDwrLog': True,
 # 语义只读特例：以下端点只查看/计数/下载，不改数据，显式声明为读。
 'priceAdjustLogExport': False,
 'checkWholesaleAudit': False,
 'viewAuditItem': False,
 'auditCheckNotice': False,
 'auditingWholesaleList': False,
}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
        "write_actions":WRITE_ACTIONS,
    }))
