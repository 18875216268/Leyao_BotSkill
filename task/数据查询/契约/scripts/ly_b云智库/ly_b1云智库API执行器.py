#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ly_b1云智库API.md 文档级执行器（薄包装；业务逻辑见 references 文档，实现见共享核心）。"""
from __future__ import annotations
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT.parent.parent / "查询引擎"))
from 执行器核心 import main

DOC="ly_b1云智库API.md"
FOLDER="ly_b云智库"
SYSTEM="ly"
LOGIN_PATH=ROOT.parent / "auth" / "ly_0登录器.py"
DOC_PATH=ROOT.parent / "references" / FOLDER / DOC
DEFAULT_BASE="https://ly.leyopharm.com"
ACTIONS={
 "search": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/tannant/search-tannant",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980",
   "page": 1,
   "pagesize": 10,
   "uuid": "iKMAE54kytaWpL7Z401jh",
   "search_item": "all"
  }
 },
 "categories": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-list",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "detail": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-content",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "stream": {
  "method": "GET",
  "path": "https://api.helplook.net/foreground/chats/stream",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980",
   "token": "@token",
   "content_ids": ""
  }
 },
 "category_tree": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-category-list",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "category_docs": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-list-by-category",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980",
   "page": 1,
   "pagesize": 20,
   "uuid": "iKMAE54kytaWpL7Z401jh",
   "search_item": "all"
  }
 },
 "tags": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-tag",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "tag_docs": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-content-by-tag",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980",
   "page": 1,
   "pagesize": 20,
   "uuid": "iKMAE54kytaWpL7Z401jh",
   "search_item": "all"
  }
 },
 "sections": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-section-list",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "section_content": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-content-by-section",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "versions": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/get-version-list",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "export_pdf": {
  "method": "POST",
  "path": "https://api-get.helplook.net/foreground/content/export-pdf",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "task_status": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/status",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
 },
 "read_history": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/user-read-list",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980",
   "page": 1,
   "pagesize": 20,
   "uuid": "iKMAE54kytaWpL7Z401jh",
   "search_item": "all"
  }
 },
 "share_auth": {
  "method": "GET",
  "path": "https://api-get.helplook.net/foreground/content/share-auth",
  "content_type": "json",
  "defaults": {
   "tannant_id": "8980"
  }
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
