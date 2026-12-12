#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用户区与包内路径的唯一权威。

零副作用：import 时不建目录、不写文件、不缓存 env。
所有 *_dir() 只返回路径；目录由 CLI 入口显式调用 ensure_userarea() 创建。

解析语义（刻意偏离 XDG 的"相对路径静默忽略"）：
- LEYAO_SEED_HOME 绝对路径 → 采用（先 expanduser）
- 相对路径 → 报错退出（静默忽略会让 L2/L3 再次分叉）
- 未设置 / 空 / 空白 → 平台默认
- 平台默认无法解析 → 报错退出，不回落包内
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ENV_OVERRIDE = "LEYAO_SEED_HOME"
APP_NAME = "leyao-seed"


def skill_root() -> Path:
    """技能包根（只读）。"""
    return Path(__file__).resolve().parents[1]


def _expand_absolute(raw: str, label: str) -> Path:
    """expanduser 后必须是绝对路径；否则显式报错，不静默忽略。"""
    p = Path(raw.strip()).expanduser()
    if not p.is_absolute():
        raise RuntimeError(f"{label} 必须是绝对路径（expanduser 后），当前值：{raw!r}")
    return p


def user_home() -> Path:
    """唯一用户区根：调用时读 env + 三平台分支，无缓存。"""
    raw = os.environ.get(ENV_OVERRIDE)
    if raw is not None and raw.strip():
        return _expand_absolute(raw, ENV_OVERRIDE)

    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        p = Path(base).expanduser() / APP_NAME
    elif sys.platform == "darwin":
        p = Path.home() / "Library" / "Application Support" / APP_NAME
    else:
        xdg = os.environ.get("XDG_DATA_HOME")
        base = Path(xdg).expanduser() if xdg and xdg.strip() else Path.home() / ".local" / "share"
        if not base.is_absolute():
            raise RuntimeError(f"XDG_DATA_HOME 必须是绝对路径，当前值：{xdg!r}")
        p = base / APP_NAME

    if not p.is_absolute():
        raise RuntimeError(f"无法解析平台默认用户区（platform={sys.platform!r}）")
    return p


def data_dir() -> Path:
    return user_home() / "data"


def inbox_dir() -> Path:
    return data_dir() / "inbox"


def index_dir() -> Path:
    return data_dir() / "index"


def cache_dir() -> Path:
    return user_home() / "cache"


def backup_dir() -> Path:
    return user_home() / "_backup"


# ---- 写者统一取路径入口（A1：写者侧文件名在此收敛） ----
# 说明：读侧仍有历史字面量（recall.py 的 archive.json / feedback.jsonl、
# resources/migrate_userarea.py 的 index.json 等），因 recall 属冻结锚且
# 架构守门 #10 要求其含 archive.json，故读侧保留；本入口覆盖全部写者。
def inbox_file(name: str) -> Path:
    """inbox 下具名文件：写者不再各自拼 inbox_dir()/文件名。

    安全约束：name 必须是纯 basename（不含路径分隔符、不为 '.'/'..'、非绝对），
    防止 ingest --as 等外部参数借 ../ 或绝对路径逃出用户区 inbox。
    """
    p = Path(name)
    if (not name) or p.name != name or name in (".", "..") or p.is_absolute():
        raise ValueError(f"inbox_file: 非法文件名(须为纯basename): {name!r}")
    return inbox_dir() / name


def archive_file() -> Path:
    """唯一归档文件（correct / distill / disable 三写者共用）。"""
    return inbox_file("archive.json")


def feedback_file() -> Path:
    return inbox_file("feedback.jsonl")


def distilled_file() -> Path:
    return inbox_file("distilled_units.json")


def session_file() -> Path:
    return inbox_file("session_units.json")


def index_cache_file() -> Path:
    return cache_dir() / "index.json"


def ensure_userarea() -> None:
    """显式建三类分区（幂等）。POSIX mode=0700；Windows 靠 LocalAppData ACL，不强 chmod。"""
    kwargs: dict = {"parents": True, "exist_ok": True}
    if sys.platform != "win32":
        kwargs["mode"] = 0o700
    for d in (data_dir(), inbox_dir(), index_dir(), cache_dir(), backup_dir()):
        d.mkdir(**kwargs)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\n".join(f"{k}={v()}" for k, v in (
        ("skill_root", skill_root), ("user_home", user_home), ("data", data_dir),
        ("inbox", inbox_dir), ("index", index_dir), ("cache", cache_dir),
        ("backup", backup_dir), ("archive", archive_file),
        ("feedback", feedback_file), ("distilled", distilled_file),
        ("session", session_file), ("index_cache", index_cache_file))))
