#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环境自检：依赖完整性 + 凭证落点 + 执行器可用性（不触网）。

用法：
  python -S task/数据查询/查询引擎/自检.py         # 只检查（推荐，-S 快且依赖探测会自动补 site-packages）
  python -S task/数据查询/查询引擎/自检.py --fix   # 缺失依赖自动安装
  python -S task/数据查询/查询引擎/自检.py --deep  # 额外逐个执行器 --list-actions

注：本包命令统一 -S（禁用 site-packages 以加速启动），但登录器/导出器在运行时
由子进程以正常模式加载第三方库。因此依赖探测必须临时补回 site-packages 路径，
否则会把已安装的 requests/PIL/openpyxl 误报为缺失。
"""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
import argparse, importlib, importlib.util, json, os, subprocess, sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SKILL = ROOT.parent

REQUIRED = [
    ("requests", "requests", "登录器 HTTP 调用"),
    ("PIL", "Pillow", "登录器二维码/图形"),
]
OPTIONAL = [
    ("openpyxl", "openpyxl", "导出 xlsx 校验"),
    ("msoffcrypto", "msoffcrypto-tool", "OOXML 文档级解密"),
    ("pyzipper", "pyzipper", "WinZip AES 加密 zip 解密"),
]
CREDENTIALS = {
    "BI": ("bi_0登录器.py", "%LOCALAPPDATA%\\bi-operations-query\\credential.json"),
    "PMS": ("pms_0登录器.py", "%LOCALAPPDATA%\\pms-operations-query\\credential.json"),
    "SCM": ("scm_0登录器.py", "%LOCALAPPDATA%\\scm-operations-query\\credential.json"),
    "云智库": ("ly_0登录器.py", "%LOCALAPPDATA%\\leyou-cloud\\leyou_token.json"),
}


# 这些包 import 极贵（实测 requests 512ms、openpyxl 739ms），默认改用 find_spec 探测；
# tkinter 例外：可能 find_spec 成功却 import 失败（缺 Tcl/Tk DLL），必须真实导入才能确认。
IMPORT_PROBE = {"tkinter"}


def _ensure_site_packages():
    """-S 启动时补回 site-packages 路径，仅用于依赖探测（不 import 任何库）。

    全包命令统一 -S 以加速；但登录器/导出器由子进程正常加载第三方库，
    所以「装了没」必须在能看到 site-packages 的前提下判断。
    """
    if not any("site-packages" in p for p in sys.path):
        try:
            site_mod = importlib.import_module("site")
            site_mod.main()
        except Exception:
            pass


def module_ok(name: str, deep: bool = False) -> bool:
    """探测依赖是否可用。

    默认 find_spec：只查「装了没」，不执行模块代码（避免拖慢自检）；
    deep=True 或 IMPORT_PROBE 里的包改为真实 import（能发现「装了但坏」）。
    """
    _ensure_site_packages()
    try:
        if deep or name in IMPORT_PROBE:
            importlib.import_module(name)
            return True
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


def pip_name(name: str) -> str:
    return {"PIL": "Pillow", "msoffcrypto": "msoffcrypto-tool"}.get(name, name)


def expand(path: str) -> Path:
    return Path(os.path.expandvars(path))


def install(pkgs: list) -> list:
    results = []
    for pkg in pkgs:
        proc = subprocess.run([sys.executable, "-m", "pip", "install", pkg], capture_output=True, text=True)
        results.append({"package": pkg, "ok": proc.returncode == 0, "detail": (proc.stderr or proc.stdout)[-300:]})
    return results


def check_python() -> dict:
    ok = sys.version_info >= (3, 10)
    return {"ok": ok, "value": ".".join(map(str, sys.version_info[:3])), "need": ">=3.10"}


def check_dependencies(fix: bool, deep: bool = False) -> dict:
    # 每个依赖只探测一次（原来 missing 判定与明细各调一次，重复探测）
    req = [{"module": n, "usage": u, "ok": module_ok(n, deep)} for n, _, u in REQUIRED]
    opt = [{"module": n, "usage": u, "ok": module_ok(n, deep)} for n, _, u in OPTIONAL]
    tk_ok = module_ok("tkinter", deep)
    missing_required = [i["module"] for i in req if not i["ok"]]
    missing_optional = [i["module"] for i in opt if not i["ok"]]
    installs = []
    if fix and missing_required:
        installs = install([pip_name(n) for n in missing_required])
    return {
        # 硬失败只覆盖必需依赖；tkinter（桌面扫码窗）与 OPTIONAL 均为可选能力，
        # 缺失时明确提示即可，不阻断 agent 的取数流程（可用手动/链接方式登录）。
        "ok": not missing_required,
        "required": req,
        "optional": opt,
        "tkinter": {"ok": tk_ok, "usage": "桌面扫码窗"},
        "missing_required": missing_required,
        "missing_optional": missing_optional,
        "installs": installs,
    }


def check_credentials() -> dict:
    items = []
    for system, (login, store) in CREDENTIALS.items():
        path = expand(store)
        items.append({
            "system": system,
            "login": f"auth/{login}",
            "store": str(path),
            "exists": path.exists(),
        })
    return {"ok": all(i["exists"] for i in items), "items": items}


def check_core() -> dict:
    core = HERE / "执行器核心.py"
    ok = core.exists()
    detail = ""
    if ok:
        spec = importlib.util.spec_from_file_location("botskill_core_probe", core)
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
            detail = "import ok"
        except Exception as exc:
            ok = False
            detail = str(exc)[:200]
    return {"ok": ok, "path": str(core), "detail": detail}


def _probe_executor(exe):
    """真实调用 --list-actions，验证可执行且输出合法 JSON；正常返回 None"""
    rel = str(exe.relative_to(ROOT))
    try:
        # --no-auto-login：自检只验证「可执行 + 输出合法」，不应触发登录流程
        proc = subprocess.run([sys.executable, str(exe), "--list-actions", "--no-auto-login"],
                              capture_output=True, timeout=60)
    except Exception as exc:
        return {"executor": rel, "error": type(exc).__name__}
    if proc.returncode != 0:
        return {"executor": rel, "rc": proc.returncode}
    try:
        json.loads(proc.stdout.decode("utf-8"))
    except Exception as exc:
        return {"executor": rel, "error": str(exc)[:120]}
    return None


def check_executors(deep: bool) -> dict:
    """deep 时逐个真实调用 --list-actions（验证可执行性）；并行跑，语义不变"""
    executors = sorted(p for p in ROOT.rglob("*执行器.py"))
    problems = []
    if deep and executors:
        with ThreadPoolExecutor(max_workers=8) as pool:
            problems = [x for x in pool.map(_probe_executor, executors) if x]
    return {"ok": not problems, "count": len(executors), "deep": deep, "problems": problems}


def main() -> int:
    parser = argparse.ArgumentParser(description="任务处理层环境自检")
    parser.add_argument("--fix", action="store_true", help="自动安装缺失的必需依赖")
    parser.add_argument("--deep", action="store_true", help="逐个执行器校验 --list-actions")
    parser.add_argument("--json", action="store_true", help="仅输出 JSON")
    args = parser.parse_args()

    report = {
        "python": check_python(),
        "dependencies": check_dependencies(args.fix, args.deep),
        "core": check_core(),
        "credentials": check_credentials(),
        "executors": check_executors(args.deep),
    }
    ok = report["python"]["ok"] and report["dependencies"]["ok"] and report["core"]["ok"] and report["executors"]["ok"]
    report["ok"] = ok

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
        return 0 if ok else 1

    print("任务处理层自检")
    print(f"  Python      : {report['python']['value']}  {'OK' if report['python']['ok'] else 'FAIL'}")
    deps = report["dependencies"]
    for item in deps["required"] + deps["optional"]:
        mark = "OK" if item["ok"] else ("缺失" if item in deps["required"] else "缺失(可选)")
        print(f"  依赖 {item['module']:<14}: {mark}  ({item['usage']})")
    if not deps["tkinter"]["ok"]:
        print("  依赖 tkinter     : 缺失(可选·桌面扫码窗不可用，可用手动/链接方式登录)")
    print(f"  共享核心    : {'OK' if report['core']['ok'] else 'FAIL'}  {report['core']['detail']}")
    for item in report["credentials"]["items"]:
        print(f"  凭证 {item['system']:<10}: {'已落盘' if item['exists'] else '未落盘(执行时会自动登录)'}  {item['store']}")
    exe = report["executors"]
    print(f"  执行器      : {exe['count']} 个  {'OK' if exe['ok'] else 'FAIL'}")
    for problem in exe["problems"]:
        print(f"    - {problem}")
    if deps["missing_required"]:
        print(f"\n缺必需依赖，请执行：python task/数据查询/查询引擎/自检.py --fix")
    if deps["missing_optional"]:
        print(f"可选依赖缺失（影响导出解密/校验）：pip install {' '.join(pip_name(n) for n in deps['missing_optional'])}")
    for _lv, _msg, _hint in check_index_layer():
        print(f"  索引层 {_lv:<4}: {_msg}  {_hint}")
    print("\n结论：" + ("环境就绪" if ok else "环境不完整，见上方 FAIL/缺失项"))
    return 0 if ok else 1



def check_index_layer():
    """索引层健康检查（读运行时 .db；全部 WARN，不影响既有功能）"""
    import importlib.util as _iu, sqlite3 as _sq
    _sp = _iu.spec_from_file_location("yb_base", Path(__file__).resolve().parent / "基础.py")
    _P = _iu.module_from_spec(_sp); _sp.loader.exec_module(_P)
    res = []
    if not _P.SCHEMA.exists() or not _P.DUMP.exists():
        res.append(("WARN", "数据区/ 缺 schema.sql 或 data.sql", "从仓库恢复"))
    else:
        res.append(("OK", "数据区/ 源文件齐全", f"dump {_P.DUMP.stat().st_size // 1024}KB"))
    if not _P.DB.exists():
        res.append(("WARN", "运行时 .db 不存在（系统/文档/卡片/字段索引均不可用）",
                    "python task/数据查询/查询引擎/初始化.py --restore"))
        return res
    try:
        con = _sq.connect(f"file:{_P.DB}?mode=ro", uri=True, timeout=3)
        n = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
             for t in ("systems", "doc", "card", "field", "concept", "concept_link", "alias")}
        meta = dict(con.execute("SELECT k,v FROM meta"))
        ver = meta.get("schema_version", "?")
        # checksum 验真：重算比对，发现手工改库
        try:
            _sp2 = _iu.spec_from_file_location("yb_rebuild", Path(__file__).resolve().parent / "重构建库.py")
            _rb = _iu.module_from_spec(_sp2); _sp2.loader.exec_module(_rb)
            real = _rb._compute_checksum(con)
            ck_ok = (meta.get("data_checksum") == real)
        except Exception:
            ck_ok = None
        con.close()
        ck_mark = "OK" if ck_ok else ("篡改" if ck_ok is False else "?")
        res.append(("OK", f"运行时 .db 可用 (schema {ver}, 校验和 {ck_mark})", str(n)))
        if ck_ok is False:
            res.append(("WARN", "data_checksum 不符：.db 可能被手工改过",
                        "python -S 初始化.py --import 重建"))
    except Exception as e:
        res.append(("WARN", "运行时 .db 读取失败", str(e)[:80]))
        return res
    # 未 dump 提示
    try:
        if _P.DUMP.exists() and _P.DB.stat().st_mtime > _P.DUMP.stat().st_mtime + 1:
            res.append(("WARN", ".db 比 data.sql 新（有未 dump 的改动）",
                        "python task/数据查询/查询引擎/初始化.py --dump"))
        else:
            res.append(("OK", "data.sql 与 .db 同步", ""))
    except Exception:
        pass
    return res



if __name__ == "__main__":
    raise SystemExit(main())
