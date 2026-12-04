#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_f1批次查询.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_f1批次查询.md"
FOLDER="pms_f批次管理"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS={
 "query_variety": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/stockDetailList/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md",
  "defaults": {
   "orderBy": "",
   "storehouse": [],
   "giftHadStock": "",
   "staffName": "",
   "bpManagerName": "",
   "chargeUserName": "",
   "spuCode": "",
   "drug": "",
   "otherGoodsCode": "",
   "leyoDrugCode": "",
   "manufacturer": "",
   "enterprise": "",
   "warehouseId": "",
   "isShowGoodsType": 0,
   "hadStock": 1,
   "drugId": "",
   "batchCode": ""
  }
 },
 "variety_sum": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/sumStockDetailList/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md",
  "defaults": {
   "orderBy": "",
   "storehouse": [],
   "giftHadStock": "",
   "staffName": "",
   "bpManagerName": "",
   "chargeUserName": "",
   "spuCode": "",
   "drug": "",
   "otherGoodsCode": "",
   "leyoDrugCode": "",
   "manufacturer": "",
   "enterprise": "",
   "warehouseId": "",
   "isShowGoodsType": 0,
   "hadStock": 1,
   "drugId": "",
   "batchCode": ""
  }
 },
 "query_batch": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/batchNoList/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md",
  "defaults": {
   "orderBy": "",
   "storehouse": [],
   "giftHadStock": "",
   "staffName": "",
   "bpManagerName": "",
   "chargeUserName": "",
   "spuCode": "",
   "drug": "",
   "otherGoodsCode": "",
   "leyoDrugCode": "",
   "manufacturer": "",
   "enterprise": "",
   "warehouseId": "",
   "isShowBatchType": 0,
   "hadStock": 1,
   "drugId": "",
   "batchCode": "",
   "angleId": "",
   "isSaleStatusList": [],
   "busiFlag": [],
   "assFlag": "",
   "companyName": "",
   "settleMethodPreIdList": [],
   "settleMethodSonIdList": [],
   "validDate": "",
   "inTime": [],
   "clearTime": [],
   "orderDetailType": [],
   "stockDayType": 1,
   "stockDay": "",
   "stockDayCompareType": "1",
   "stockDays28": "",
   "leyoTags": [],
   "provTags": []
  }
 },
 "batch_sum": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/sumBatchNoList/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md",
  "defaults": {
   "orderBy": "",
   "storehouse": [],
   "giftHadStock": "",
   "staffName": "",
   "bpManagerName": "",
   "chargeUserName": "",
   "spuCode": "",
   "drug": "",
   "otherGoodsCode": "",
   "leyoDrugCode": "",
   "manufacturer": "",
   "enterprise": "",
   "warehouseId": "",
   "isShowBatchType": 0,
   "hadStock": 1,
   "drugId": "",
   "batchCode": "",
   "angleId": "",
   "isSaleStatusList": [],
   "busiFlag": [],
   "assFlag": "",
   "companyName": "",
   "settleMethodPreIdList": [],
   "settleMethodSonIdList": [],
   "validDate": "",
   "inTime": [],
   "clearTime": [],
   "orderDetailType": [],
   "stockDayType": 1,
   "stockDay": "",
   "stockDayCompareType": "1",
   "stockDays28": "",
   "leyoTags": [],
   "provTags": []
  }
 },
 "query_stop": {
  "method": "POST",
  "path": "/datacenter_pms/web/batchSale/batchSaleList/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md",
  "defaults": {}
 },
 "stop_sum": {
  "method": "POST",
  "path": "/datacenter_pms/web/batchSale/batchSaleListData/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md",
  "defaults": {}
 },
 "inspect_batch": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/batchUpdateMtime/pv27120",
  "content_type": "json",
  "source": "pms_f1批次查询.md",
  "defaults": {
   "orderBy": "",
   "storehouse": [],
   "giftHadStock": "",
   "staffName": "",
   "bpManagerName": "",
   "chargeUserName": "",
   "spuCode": "",
   "drug": "",
   "otherGoodsCode": "",
   "leyoDrugCode": "",
   "manufacturer": "",
   "enterprise": "",
   "warehouseId": "",
   "isShowGoodsType": 0,
   "hadStock": 1,
   "drugId": "",
   "batchCode": ""
  }
 },
 "export_variety": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/varietySyncExport/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "export_batch": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/batchSyncExport/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "saveSale": {
  "method": "POST",
  "path": "/datacenter_pms/web/batchSale/saveSale/pv10120",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "backSale": {
  "method": "POST",
  "path": "/datacenter_pms/web/batchSale/backSale/pv10120",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "saleWarehouseList": {
  "method": "POST",
  "path": "/datacenter_pms/web/batchSale/saleWarehouseList/pv10120",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "varietyAsyncExport": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/varietyAsyncExport/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "batchAsyncExport": {
  "method": "POST",
  "path": "/datacenter_pms/web/stock/batchAsyncExport/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "exportBatchSaleList": {
  "method": "POST",
  "path": "/datacenter_pms/web/batchSale/exportBatchSaleList/pv27270",
  "content_type": "json",
  "source": "pms_f1批次查询.md"
 },
 "query_storehouse": {
  "method": "POST",
  "path": "/datacenter_pms/web/search/queryStorehouse/pv4970",
  "content_type": "json"
 },
 "warehouse_option": {
  "method": "POST",
  "path": "/datacenter_pms/web/search/warehouseOption/pv870",
  "content_type": "json"
 },
 "sub_provider_list": {
  "method": "POST",
  "path": "/api/User/getSubProviderList/v370",
  "content_type": "form"
 }
}

if __name__=="__main__":
    raise SystemExit(main({
        "doc":DOC,
        "doc_path":DOC_PATH,
        "login_path":LOGIN_PATH,
        "system":SYSTEM,
        "default_base":DEFAULT_BASE,
        "actions":ACTIONS,
    }))
