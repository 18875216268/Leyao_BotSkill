# -*- coding: utf-8 -*-
"""技能内唯一的基础设施模块：运行时路径 + 通用 IO 工具。

其他脚本统一这样引入（3 行，不重复定义工具）：
    import importlib.util as _iu
    _s = _iu.spec_from_file_location("yb_base", Path(__file__).resolve().parent / "基础.py")
    P = _iu.module_from_spec(_s); _s.loader.exec_module(P)

之后用 P.DB / P.jload / P.jdump / P.out / P.sha1_of ...

设计约束：
- 技能目录只放「源」；所有派生物（.db/向量/缓存/备份/基线/模型）在用户数据目录。
- 本模块不 import 任何第三方库（只用标准库）。
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path


# ============ 一、路径 ============

def skill_root() -> Path:
    """数据查询层根（含 契约/查询引擎/数据区 的那一层：task/数据查询/）"""
    return Path(__file__).resolve().parents[1]


def runtime_dir() -> Path:
    """唯一用户数据目录（与 L3 记忆层同源，只分区不另起根）：
    Windows  %LEYAO_SEED_HOME%\\query  或  %LOCALAPPDATA%\\leyao-seed\\query
    macOS    $LEYAO_SEED_HOME/query  或  ~/Library/Application Support/leyao-seed/query
    Linux    $LEYAO_SEED_HOME/query  或  $XDG_DATA_HOME/leyao-seed/query

    L3 记忆层用 os-data/ 子区，L2 查询层用 query/ 子区。
    旧版 yaobangbang 目录已弃用；迁移见 数据区/README.md。
    """
    override = os.environ.get("LEYAO_SEED_HOME")
    if override:
        base = Path(override)
    elif sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")) / "leyao-seed"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / "leyao-seed"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share")) / "leyao-seed"
    d = base / "query"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:
        d = skill_root() / ".runtime"
        d.mkdir(parents=True, exist_ok=True)
    return d


SKILL    = skill_root()
DATA     = SKILL / "数据区"
SCHEMA   = DATA / "schema.sql"
DUMP     = DATA / "data.sql"
README   = DATA / "README.md"

RUNTIME  = runtime_dir()
DB       = RUNTIME / "索引.db"
FLAG     = RUNTIME / ".init.json"
IDX_JSON = RUNTIME / "索引源.json"
BASELINE = RUNTIME / "baseline"
BACKUP   = RUNTIME / "backup"


def ensure_dirs():
    for d in (BASELINE, BACKUP):
        d.mkdir(parents=True, exist_ok=True)


def describe() -> dict:
    return {
        "skill": str(SKILL), "data": str(DATA),
        "schema": str(SCHEMA), "dump": str(DUMP),
        "runtime": str(RUNTIME), "db": str(DB),
        "db_exists": DB.exists(), "dump_exists": DUMP.exists(),
        "flag_exists": FLAG.exists(),
    }


# ============ 二、通用工具 ============

def jload(path, default=None):
    """读 JSON；失败返回 default（默认 {}）"""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default if default is not None else {}


def jdump(path, obj):
    """写 JSON（UTF-8、2 空格保持、ensure_ascii=False）"""
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def out(obj, code=0):
    """打印 JSON 到 stdout 并返回退出码（CLI 统一输出）"""
    print(json.dumps(obj, ensure_ascii=False))
    return code


def sha1_of(path):
    """文件 sha1，形如 sha1:<40hex>；失败返回空串"""
    try:
        return "sha1:" + hashlib.sha1(Path(path).read_bytes()).hexdigest()
    except Exception:
        return ""


def now_iso():
    """本地时间 ISO8601（带时区偏移）"""
    return time.strftime("%Y-%m-%dT%H:%M:%S+08:00")


def out_err(code, message, **extra):
    """结构化错误输出"""
    obj = {"ok": False, "error": code, "message": message}
    obj.update(extra)
    return out(obj, 2)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ensure_dirs()
    print(json.dumps(describe(), ensure_ascii=False, indent=1))
