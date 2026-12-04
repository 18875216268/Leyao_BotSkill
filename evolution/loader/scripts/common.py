#!/usr/bin/env python3
"""共享基础件：路径/本地配置/JSON 读写/时间/输出。

红线：本包只放规则、模板与脚本；运行数据与配置（含秘钥）一律只落外部数据区，不写包内。
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
CN = timezone(timedelta(hours=8))


def _writable(d: Path) -> bool:
    try:
        d.mkdir(parents=True, exist_ok=True)
        probe = d / ".write-probe"
        probe.write_text("", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:
        return False


def _resolve_home() -> Path:
    env = (os.environ.get("LEYAO_KB_HOME") or "").strip()
    if env:
        return Path(env).expanduser().resolve()
    # 其余安装方式（独立部署 / 任意机器）：同样统一落**用户数据区**（家目录），
    # 不再写 <skill 同级>（避免落进某个项目/包内、跨机器不一致）；家目录不可写时才兜底同级。
    home = Path.home() / ".leyao-kb"
    if _writable(home):
        return home
    cand = SKILL_ROOT.parent / ".leyao-kb"
    return cand if _writable(cand) else home


HOME = _resolve_home()
CACHE_F = HOME / "cache.jsonl"
MEMORY_F = HOME / "memory.jsonl"
FEEDBACK_F = HOME / "feedback.jsonl"
REFLECT_F = HOME / "reflect.jsonl"
CONFIG_F = HOME / "config.local.json"      # 本地配置（敏感/环境参数只存本地；包内零秘钥）
# 云智库登录态：用户级固定路径，支持 LEYOU_CLOUD_HOME 覆盖；与 BI/PMS/SCM 登录器凭证同构（各自用户级目录，env 覆盖）。
_leyou_override = os.environ.get("LEYOU_CLOUD_HOME", "").strip()
if _leyou_override:
    _LEYOU_BASE = Path(_leyou_override).expanduser()
elif os.name == "nt":
    _LEYOU_BASE = Path(os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")) / "leyou-cloud"
else:
    _xdg = os.environ.get("XDG_DATA_HOME", "").strip()
    _LEYOU_BASE = (Path(_xdg).expanduser() if _xdg else Path.home() / ".local" / "share") / "leyou-cloud"
LEYOU_TOKEN_F = _LEYOU_BASE / "leyou_token.json"


def ensure_home() -> Path:
    HOME.mkdir(parents=True, exist_ok=True)
    return HOME


def now_iso() -> str:
    return datetime.now(CN).isoformat(timespec="seconds")


def load_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def load_config() -> dict:
    """本地配置（用户数据区 `config.local.json`；**不入包/不入仓**）——缺失或不可解析返回 {}。

    字段：`pool.write_token`（公共池写令牌）。说明见 `references/leyou-cli.md`。
    """
    data = load_json(CONFIG_F, {})
    return data if isinstance(data, dict) else {}


def append_jsonl(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False) + "\n")


def read_jsonl(path: Path, limit: int = 0) -> list:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out[-limit:] if limit else out


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def age_hours(iso: str) -> float:
    try:
        t = datetime.fromisoformat(str(iso))
        if t.tzinfo is None:
            t = t.replace(tzinfo=CN)
        return max(0.0, (datetime.now(CN) - t).total_seconds() / 3600.0)
    except (TypeError, ValueError):
        return 24.0 * 365


def emit(data: dict) -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")


def log(msg: str) -> None:
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    print(msg, file=sys.stderr)
