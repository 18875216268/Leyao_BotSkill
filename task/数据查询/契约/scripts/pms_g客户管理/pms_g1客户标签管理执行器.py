#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pms_g1客户标签管理.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="pms_g1客户标签管理.md"
FOLDER="pms_g客户管理"
SYSTEM="pms"
LOGIN_PATH=ROOT.parent / "auth" / "pms_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://pms.ysbang.cn"
ACTIONS = {
 # ---- 信息查询（读）----
 'labelList': {'method': 'POST', 'path': '/operation-service/customerLabel/labelList/v100',
               'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'providerList': {'method': 'POST', 'path': '/operation-service/customerLabel/provider/list/v100',
                  'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'listBusinessScene': {'method': 'POST', 'path': '/operation-service/customerLabel/listBusinessScene/v100',
                       'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'listUpdateMethod': {'method': 'POST', 'path': '/operation-service/customerLabel/listUpdateMethod/v100',
                      'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'categoryList': {'method': 'POST', 'path': '/operation-service/customer-label-category/list/v100',
                  'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'labelOptions': {'method': 'POST', 'path': '/operation-service/customerLabel/labelOptions/v100',
                  'content_type': 'json', 'desc': '源码预留端点，前端无调用点',
                  'source': 'pms_g1客户标签管理.md'},
 'pageBusinessSceneRoles': {'method': 'POST', 'path': '/operation-service/customerLabel/pageBusinessSceneRoles/v100',
                            'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'pageMerpRolesForBusinessScene': {'method': 'POST', 'path': '/operation-service/customerLabel/pageMerpRolesForBusinessScene/v100',
                                   'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'userImportLogList': {'method': 'POST', 'path': '/operation-service/customerLabel/userImportLogList/v100',
                       'content_type': 'json', 'desc': '批量任务列表（只读，仅本人近1个月）',
                       'source': 'pms_g1客户标签管理.md'},
 'labelInfo': {'method': 'POST', 'path': '/operation-service/customerLabel/labelInfo/v100',
               'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'customerList': {'method': 'POST', 'path': '/operation-service/customerLabel/customerList/v100',
                  'content_type': 'json', 'desc': '详情客户列表，分页用 current/size',
                  'source': 'pms_g1客户标签管理.md'},
 'getSubProviderList': {'method': 'POST', 'path': '/pms-main/merpUser/getSubProviderList/v2050',
                        'content_type': 'json', 'desc': '创建人远程搜索候选（filterable+remote）',
                        'source': 'pms_g1客户标签管理.md'},
 'getRoleTypeInfo': {'method': 'POST', 'path': '/pms-main/merpUser/getRoleTypeInfo/v486',
                     'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'getUserFavoriteList': {'method': 'POST', 'path': '/pms-main/merpUser/getUserFavoriteList/v1011',
                         'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'checkLabelImportBusy': {'method': 'POST', 'path': '/operation-service/customerLabel/checkLabelImportBusy/v100',
                          'content_type': 'json', 'desc': '批量上传前并发预检（只读）',
                          'source': 'pms_g1客户标签管理.md'},
 # ---- 写操作（须 --confirm-write 授权）----
 'addLabel': {'method': 'POST', 'path': '/operation-service/customerLabel/addLabel/v100',
              'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'editLabel': {'method': 'POST', 'path': '/operation-service/customerLabel/editLabel/v100',
               'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'delLabel': {'method': 'POST', 'path': '/operation-service/customerLabel/delLabel/v100',
              'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'catAdd': {'method': 'POST', 'path': '/operation-service/customer-label-category/add/v100',
            'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'catUpdate': {'method': 'POST', 'path': '/operation-service/customer-label-category/update/v100',
               'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'catCheckExistTag': {'method': 'POST', 'path': '/operation-service/customer-label-category/check-exist-tag/v100',
                      'content_type': 'json', 'desc': '删分类前校验是否有关联标签（只读）',
                      'source': 'pms_g1客户标签管理.md'},
 'catDelete': {'method': 'POST', 'path': '/operation-service/customer-label-category/delete/v100',
               'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'saveBusinessSceneRoles': {'method': 'POST', 'path': '/operation-service/customerLabel/saveBusinessSceneRoles/v100',
                            'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'delCustomer': {'method': 'POST', 'path': '/pms_operation/web/customerLabel/delCustomer/pv12220',
                 'content_type': 'json', 'source': 'pms_g1客户标签管理.md'},
 'uploadCustomerFile': {'method': 'POST', 'path': '/operation-service/customerLabel/uploadCustomerFile/v100',
                        'content_type': 'multipart', 'desc': '批量上传客户 Excel，需 --file',
                        'source': 'pms_g1客户标签管理.md'},
 # ---- 数据导出 ----
 'labelListExport': {'method': 'POST', 'path': '/operation-service/customerLabel/labelListExport/v100',
                     'content_type': 'json', 'desc': '主列表导出，复用筛选去掉分页',
                     'source': 'pms_g1客户标签管理.md'},
 'customerListAsyncExport': {'method': 'POST', 'path': '/pms_operation/web/customerLabel/customerListAsyncExport/v100',
                             'content_type': 'json', 'desc': '详情客户异步导出，进度走 userImportLogList',
                             'source': 'pms_g1客户标签管理.md'},
}

# 显式写操作覆盖：
#  - 真写端点显式 True（避免命名/路径歧义漏判）
#  - 名字含 import 但语义只读的端点显式 False（否则核心 is_write_action 误判为写）
WRITE_ACTIONS = {
 'addLabel': True, 'editLabel': True, 'delLabel': True,
 'catAdd': True, 'catUpdate': True, 'catDelete': True,
 'saveBusinessSceneRoles': True, 'delCustomer': True, 'uploadCustomerFile': True,
 'userImportLogList': False, 'checkLabelImportBusy': False, 'catCheckExistTag': False,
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
