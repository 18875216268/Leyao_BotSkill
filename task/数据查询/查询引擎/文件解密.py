#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公共文件解密模块：Excel / 导出包各类加密的探测、解密与校验。

定位（单一权威）：
- 所有「加密识别 → 解密 → xlsx 校验」逻辑只在本模块实现。
- 执行器核心与各文档执行器只做编排，不再各自写解密分支。
- agent 可直接 import 使用：sys.path.insert(0, <查询引擎目录>); import 文件解密。

支持的加密类型（detect 返回 kind）：
- plain       : 未加密的原始 xlsx / zip
- zipcrypto   : 标准 PKZIP 传统加密（flag_bits & 0x1）。PMS 导出包实测为此类。
- aes-zip     : WinZip AES（method=99 / extra 0x9901）。pyzipper 可选依赖，缺失时明确报错。
- ooxml       : OOXML 文档级加密（OLE Compound File，msoffcrypto 可解）。
- unknown     : 无法识别。

边界（红线）：
- 密码由调用方传入，本模块不读取凭证文件、不落盘、不打印、不写入任何产物。
- 只做本地字节处理，不发起网络请求；下载由执行器核心负责。
"""
from __future__ import annotations
import hashlib
import io
import os
import re
import zipfile

# 可选依赖：缺失时对应分支给出明确错误码，不影响 ZipCrypto 主链路。
try:
    import msoffcrypto  # type: ignore
    _HAS_MSOFF = True
except Exception:  # pragma: no cover - 环境相关
    msoffcrypto = None  # type: ignore
    _HAS_MSOFF = False

try:
    import pyzipper  # type: ignore
    _HAS_PYZIPPER = True
except Exception:  # pragma: no cover - 环境相关
    pyzipper = None  # type: ignore
    _HAS_PYZIPPER = False


def safe_filename(name: str) -> str:
    """清洗文件名，保留中文/括号，去掉路径穿越与非法字符。"""
    name = os.path.basename(str(name or "export.bin"))
    return re.sub(r"[^\w.\-()（）\u4e00-\u9fff]+", "_", name) or "export.bin"


def _is_ooxml_encrypted(raw: bytes) -> bool:
    """OOXML 文档级加密文件是 OLE Compound File（D0CF11E0）。"""
    return raw[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def detect(raw: bytes) -> dict:
    """探测字节流的加密类型，不做解密、不消耗密码。

    返回 {kind, password_required, is_zip, members:[{name, encrypted, method}]}
    """
    info = {"kind": "unknown", "password_required": False, "is_zip": False, "members": []}
    if not raw:
        return info
    if _is_ooxml_encrypted(raw):
        info.update(kind="ooxml", password_required=True)
        return info
    if not zipfile.is_zipfile(io.BytesIO(raw)):
        info["kind"] = "plain"
        return info

    info["is_zip"] = True
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            for i in zf.infolist():
                if i.is_dir():
                    continue
                method_name = {0: "store", 8: "deflate", 99: "aes"}.get(i.compress_type, str(i.compress_type))
                is_aes = i.compress_type == 99 or b"\x99\x01" in i.extra
                is_enc = bool(i.flag_bits & 0x1)
                info["members"].append({
                    "name": safe_filename(i.filename),
                    "encrypted": is_enc or is_aes,
                    "method": method_name,
                    "aes": is_aes,
                })
    except Exception as e:
        info["kind"] = "unknown"
        info["error"] = str(e)
        return info

    enc = [m for m in info["members"] if m["encrypted"]]
    if not enc:
        info["kind"] = "plain"
    elif any(m["aes"] for m in enc):
        info.update(kind="aes-zip", password_required=True)
    else:
        info.update(kind="zipcrypto", password_required=True)
    return info


def decrypt_zipcrypto(raw: bytes, password: str) -> dict:
    """解密标准 ZipCrypto 包内所有成员。

    Python 标准库 zipfile 原生支持 ZipCrypto（zf.open(info, pwd=...)），无需第三方库。
    返回 {ok, kind, members:[{name, data, plain?}], error}
    """
    out = {"ok": False, "kind": "zipcrypto", "members": [], "error": None}
    if password is None:
        out["error"] = "NO_PASSWORD"
        return out
    pwd = password.encode("utf-8") if isinstance(password, str) else password
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            for i in zf.infolist():
                if i.is_dir():
                    continue
                try:
                    # 关键：加密条目必须走 zf.open(info, pwd=)，直接 zf.read(info) 会抛 RuntimeError
                    data = zf.read(i) if not (i.flag_bits & 0x1) else zf.open(i, pwd=pwd).read()
                    out["members"].append({"name": safe_filename(i.filename), "data": data, "ok": True})
                except RuntimeError as e:
                    msg = str(e).lower()
                    code = "BAD_PASSWORD" if ("password" in msg or "decrypt" in msg) else "MEMBER_ERROR"
                    out["members"].append({"name": safe_filename(i.filename), "data": None, "ok": False, "error": code})
            out["ok"] = bool(out["members"]) and all(m["ok"] for m in out["members"])
            if not out["ok"] and not any(m.get("error") == "BAD_PASSWORD" for m in out["members"]):
                out["error"] = "PARTIAL_FAILURE"
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def decrypt_aes_zip(raw: bytes, password: str) -> dict:
    """解密 WinZip AES 加密 zip（method=99 / extra 0x9901），逐成员隔离错误。

    pyzipper 为可选依赖；缺失时返回 AES_ZIP_NEEDS_PYZIPPER，不静默失败。
    返回 {ok, kind, members:[{name, data, ok, error}], error}
    """
    out = {"ok": False, "kind": "aes-zip", "members": [], "error": None}
    if not _HAS_PYZIPPER:
        out["error"] = "AES_ZIP_NEEDS_PYZIPPER"
        return out
    if password is None:
        out["error"] = "NO_PASSWORD"
        return out
    pwd = password.encode("utf-8") if isinstance(password, str) else password
    try:
        with pyzipper.AESZipFile(io.BytesIO(raw), "r") as zf:
            zf.setpassword(pwd)
            for i in zf.infolist():
                if i.is_dir():
                    continue
                try:
                    data = zf.read(i)
                    out["members"].append({"name": safe_filename(i.filename), "data": data, "ok": True})
                except Exception as e:
                    msg = str(e).lower()
                    code = "BAD_PASSWORD" if ("password" in msg or "decrypt" in msg) else "MEMBER_ERROR"
                    out["members"].append({"name": safe_filename(i.filename), "data": None,
                                           "ok": False, "error": code})
        out["ok"] = bool(out["members"]) and all(m["ok"] for m in out["members"])
        if not out["ok"] and not any(m.get("error") == "BAD_PASSWORD" for m in out["members"]):
            out["error"] = "PARTIAL_FAILURE"
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def decrypt_ooxml(raw: bytes, password: str) -> dict:
    """解密 OOXML 文档级加密（msoffcrypto）。返回 {ok, data, error}。"""
    out = {"ok": False, "data": None, "error": None}
    if not _HAS_MSOFF:
        out["error"] = "MSOFFCRYPTO_MISSING"
        return out
    if not password:
        out["error"] = "NO_PASSWORD"
        return out
    try:
        office = msoffcrypto.OfficeFile(io.BytesIO(raw))
        office.load_key(password=password)
        buf = io.BytesIO()
        office.decrypt(buf)
        out.update(ok=True, data=buf.getvalue())
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"
    return out


def verify_xlsx(raw: bytes) -> dict | None:
    """校验是否为可读 xlsx，返回 {sheet, rows, cols}；失败返回 None。"""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        try:
            ws = wb[wb.sheetnames[0]]
            return {"sheet": ws.title, "rows": ws.max_row, "cols": ws.max_column}
        finally:
            wb.close()
    except Exception:
        return None


def decrypt_blob(raw: bytes, password: str | None) -> dict:
    """统一入口：探测 + 按类型解密 + 校验。

    返回 {kind, password_required, ok, members:[{name, data, xlsx, ok}], error, sha256}
    - 未加密：原样返回 members（data=raw），不调用解密。
    - zipcrypto：用标准库解密包内所有成员。
    - ooxml：用 msoffcrypto 解密整文件。
    - aes-zip：缺 pyzipper 时返回明确错误，不静默失败。
    """
    result = {
        "kind": "unknown", "password_required": False, "ok": False,
        "members": [], "error": None, "sha256": hashlib.sha256(raw).hexdigest(),
    }
    d = detect(raw)
    result["kind"] = d["kind"]
    result["password_required"] = d.get("password_required", False)
    if "error" in d:
        result["error"] = d["error"]
        return result

    if d["kind"] == "plain":
        # 未加密也可能是「含多条目的 zip」，按实际成员展开，避免丢 note.txt 等附件。
        if d.get("is_zip"):
            try:
                with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                    for i in zf.infolist():
                        if i.is_dir():
                            continue
                        data = zf.read(i)
                        result["members"].append({
                            "name": safe_filename(i.filename), "data": data, "ok": True,
                            "xlsx": verify_xlsx(data),
                        })
            except Exception as e:
                result["error"] = f"PLAIN_ZIP_READ_FAILED: {e}"
                return result
        else:
            result["members"] = [{"name": "export.xlsx", "data": raw, "ok": True,
                                  "xlsx": verify_xlsx(raw)}]
        result["ok"] = bool(result["members"])
        return result

    if not password:
        result["error"] = "PASSWORD_REQUIRED"
        return result

    if d["kind"] == "zipcrypto":
        dec = decrypt_zipcrypto(raw, password)
        for m in dec["members"]:
            m2 = {"name": m["name"], "data": m.get("data"), "ok": m.get("ok", False),
                  "error": m.get("error")}
            if m2["data"] is not None:
                m2["xlsx"] = verify_xlsx(m2["data"])
            result["members"].append(m2)
        result["ok"] = dec["ok"]
        member_errors = [m.get("error") for m in result["members"] if m.get("error")]
        result["error"] = dec.get("error") or (member_errors[0] if member_errors else None)
        return result

    if d["kind"] == "ooxml":
        dec = decrypt_ooxml(raw, password)
        result["ok"] = dec["ok"]
        result["error"] = dec.get("error")
        result["members"] = [{"name": "export.xlsx", "data": dec.get("data"),
                              "ok": dec["ok"], "error": dec.get("error"),
                              "xlsx": verify_xlsx(dec["data"]) if dec["ok"] else None}]
        return result

    if d["kind"] == "aes-zip":
        dec = decrypt_aes_zip(raw, password)
        for m in dec["members"]:
            m2 = {"name": m["name"], "data": m.get("data"), "ok": m.get("ok", False),
                  "error": m.get("error")}
            if m2["data"] is not None:
                m2["xlsx"] = verify_xlsx(m2["data"])
            result["members"].append(m2)
        result["ok"] = dec["ok"]
        member_errors = [m.get("error") for m in result["members"] if m.get("error")]
        result["error"] = dec.get("error") or (member_errors[0] if member_errors else None)
        return result

    result["error"] = "UNSUPPORTED_ENCRYPTION"
    return result


def process(raw: bytes, out_dir, base_name: str, password: str | None) -> dict:
    """解密并落盘。执行器核心 follow_export 的落点。

    返回 {files:[{path, role, xlsx?, decrypted?, error?}], sha256, kind, ok, error}
    - 原始下载包始终落盘（role=downloaded），不因解密失败丢失。
    - 解密产物另存 *.decrypted.xlsx（role=decrypted），成功时附 xlsx 校验摘要。
    - 不写密码、不写 url 中的账号信息。
    """
    from pathlib import Path
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    result = {"files": [], "sha256": hashlib.sha256(raw).hexdigest(),
              "kind": "unknown", "ok": False, "error": None}

    main = out / safe_filename(base_name)
    main.write_bytes(raw)
    result["files"].append({"path": str(main), "role": "downloaded"})

    dec = decrypt_blob(raw, password)
    result["kind"] = dec["kind"]
    result["error"] = dec.get("error")

    is_plain = dec["kind"] == "plain"
    for m in dec["members"]:
        if not m.get("ok") or m.get("data") is None:
            result["files"].append({"name": m.get("name"), "role": "decrypted",
                                    "ok": False, "error": m.get("error") or dec.get("error")})
            continue
        data = m["data"]
        if is_plain and len(dec["members"]) == 1:
            # 单个裸文件/单条目：原始下载包已落盘，只补校验摘要，不重复写第二份。
            result["files"][-1]["xlsx"] = m.get("xlsx")
            continue
        name = safe_filename(m["name"])
        if is_plain:
            item_path = out / name          # 未加密：保持原文件名
            role = "unzipped"
        else:
            # 解密产物保留原扩展名（note.txt 解出来仍是 txt），只在无扩展名时补 .xlsx；
            # 用 .decrypted 后缀标记来源，避免覆盖同名原文件。
            stem, dot, ext = name.rpartition(".")
            if not dot or not stem:
                stem, ext = name, "xlsx"
            item_path = out / f"{stem}.decrypted.{ext}"
            role = "decrypted"
        item_path.write_bytes(data)
        result["files"].append({"path": str(item_path), "role": role, "ok": True,
                                "xlsx": m.get("xlsx")})

    result["ok"] = dec["ok"]
    return result


if __name__ == "__main__":
    # CLI：python 文件解密.py <zip路径> <密码> [输出目录]
    import json
    import sys
    from pathlib import Path
    usage = "用法: python 文件解密.py <文件路径> <密码> [输出目录]"
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        print(usage)
        raise SystemExit(0)
    if len(argv) < 2:
        print(json.dumps({"ok": False, "error": "BAD_ARGS", "message": usage},
                         ensure_ascii=False))
        raise SystemExit(2)
    p = Path(argv[0])
    if not p.is_file():
        print(json.dumps({"ok": False, "error": "FILE_NOT_FOUND",
                          "message": f"文件不存在: {p}",
                          "hint": "检查路径；导出包须先下载到本地再解密"},
                         ensure_ascii=False))
        raise SystemExit(2)
    od = argv[2] if len(argv) > 2 else str(p.parent / "decrypted")
    r = process(p.read_bytes(), od, p.name, argv[1])
    print(json.dumps(r, ensure_ascii=False, indent=2))
    raise SystemExit(0 if r.get("ok") else 1)
