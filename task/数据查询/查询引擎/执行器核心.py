# -*- coding: utf-8 -*-
# pyright: reportMissingTypeArgument=false, reportUnknownParameterType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportUnknownArgumentType=false
# pyright: reportAttributeAccessIssue=false, reportOptionalMemberAccess=false, reportArgumentType=false, reportIndexIssue=false, reportAny=false
# pyright: reportMissingTypeStubs=false, reportUnusedParameter=false, reportUnusedVariable=false, reportUnusedCallResult=false, reportUnnecessaryIsInstance=false
"""文档级执行器共享核心。

只提供通用能力：凭证读取、参数解析、URL 构造、HTTP 发送、响应输出。
业务事实仍在 references API 文档与各文档执行器的 ACTIONS 表里。
"""
from __future__ import annotations
import argparse, hashlib, importlib.util, io, json, os, re, socket, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

SUCCESS_CODES = {"40001", "0", "200", "SUCCESS", "success"}
BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
BASE_BY_PREFIX = [
    ("/datacenter_pms/", "https://pms.leyopharm.com"),
    ("/pms_performace/", "https://pms.leyopharm.com"),
    ("/pms_operation/", "https://pms.leyopharm.com"),
    ("/operation-service/", "https://pms.leyopharm.com"),
    ("/datacenter_scm/", "https://pms.leyopharm.com"),
]


def load_cred(login_path: Path, account_type: str | None = None) -> dict:
    """读凭证。account_type 为权限类型（自营/摇钱树）时，由登录器按类型解析归档凭证——
    不硬编码任何账号，只传权限类型；空则读当前主凭证（兼容旧调用）。"""
    spec = importlib.util.spec_from_file_location("credential_module_for_executor", login_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # 优先：按权限类型取凭证（登录器提供此门面时）
    if account_type:
        by_type = getattr(module, "load_credential_by_type", None)
        if callable(by_type):
            try:
                cred = by_type(account_type)
                if isinstance(cred, dict) and cred:
                    return cred
            except Exception:
                pass
    for name in ("load_credential", "get_credential"):
        fn = getattr(module, name, None)
        if not fn:
            continue
        try:
            cred = fn()
            if isinstance(cred, dict) and cred:
                return cred
        except Exception:
            continue
    return {}


def token_of(cred: dict, system: str = "") -> str:
    system = str(system).lower()
    if system == "scm":
        # ★ token（ysbang_adminToken）才是列表/导出接口的会话令牌；
        #   cms_token 是 /scm-goods/ 等 Java 服务的令牌，两者对应不同数据集，
        #   用 cms_token 提交导出会进慢队列（templateId=1018516）且任务列表看不到正常任务
        for key in ("token", "cms_token"):
            if cred.get(key):
                return str(cred[key])
    for key in ("token", "uIdToken", "access_token", "accessToken", "gdpat", "apiKey", "token_sy", "cms_token"):
        if cred.get(key):
            return str(cred[key])
    headers = cred.get("headers") or {}
    for key in ("token", "X-Personal-Token", "x-personal-token", "authorization", "Authorization"):
        if headers.get(key):
            value = str(headers[key])
            return value[7:] if value.lower().startswith("bearer ") else value
    return ""


def _status_credential(login_path: Path):
    r = subprocess.run([sys.executable, str(login_path), "--status"], capture_output=True, timeout=60)
    if r.returncode != 0:
        return None
    try:
        data = json.loads(r.stdout.decode("utf-8", errors="replace"))
        return data if isinstance(data, dict) and token_of(data) else None
    except Exception:
        return None


def auto_login(login_path: Path, timeout: int = 180):
    """黑盒调用登录器 --reuse，并轮询 --status；不读源码、不拼登录流程。"""
    existing = _status_credential(login_path)
    if existing:
        return existing, {"login": "reused", "waited": 0}
    proc = None
    print(json.dumps({"event": "AUTO_LOGIN_START", "login": login_path.name, "timeout": timeout}, ensure_ascii=False), file=sys.stderr, flush=True)
    try:
        proc = subprocess.Popen([sys.executable, str(login_path), "--reuse"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as exc:
        print(json.dumps({"event": "AUTO_LOGIN_FAILED", "reason": str(exc)[:300]}, ensure_ascii=False), file=sys.stderr, flush=True)
        return None, {"login": "failed", "reason": str(exc)[:300]}
    started = time.time()
    last_tick = 0
    while time.time() - started < timeout:
        cred = _status_credential(login_path)
        if cred:
            if proc.poll() is None:
                proc.terminate()
            waited = int(time.time() - started)
            print(json.dumps({"event": "AUTO_LOGIN_OK", "waited": waited}, ensure_ascii=False), file=sys.stderr, flush=True)
            return cred, {"login": "succeeded", "waited": waited}
        if proc.poll() not in (None, 0):
            print(json.dumps({"event": "AUTO_LOGIN_FAILED", "reason": "LOGIN_PROCESS_EXITED", "code": proc.returncode}, ensure_ascii=False), file=sys.stderr, flush=True)
            return None, {"login": "failed", "reason": "LOGIN_PROCESS_EXITED", "code": proc.returncode}
        waited = int(time.time() - started)
        if waited - last_tick >= 15:
            print(json.dumps({"event": "AUTO_LOGIN_WAIT", "waited": waited}, ensure_ascii=False), file=sys.stderr, flush=True)
            last_tick = waited
        time.sleep(2)
    if proc.poll() is None:
        proc.terminate()
    print(json.dumps({"event": "AUTO_LOGIN_TIMEOUT", "waited": timeout}, ensure_ascii=False), file=sys.stderr, flush=True)
    return None, {"login": "timeout", "waited": timeout}


def is_auth_error(status: int, body: str, system: str = "") -> bool:
    text = body or ""
    lowered = text.lower()
    if status == 401:
        return True
    if any(x in lowered for x in ("not login", "session has expired", "token expired", "token is invalid", "登录失效", "凭证过期")):
        return True
    if status == 403:
        if any(x in lowered for x in ("approval", "permission", "forbidden", "无权限")):
            return False
        return system in ("bi", "ly", "scm")
    try:
        j = json.loads(text)
        code = str(j.get("code", ""))
        if code in ("40005", "40007", "40149", "40151", "40167"):
            return True
        if system == "ly" and code == "507":
            return True
    except Exception:
        pass
    return False


def is_write_action(action: str, path: str = "") -> bool:
    """判定写操作：同时看 action 名与接口 path，避免只看名称漏判。

    - 只读前缀（get/list/... / before/validate/preview）短路，避免 getCloseTypesArr
      （含 set）、beforeAddToXxx（含 add）等预检接口被误判。
    - 导出链路白名单：取导出密码 / 记密码查看次数虽名含 get/update，但业务语义属
      「查询+导出」读操作（用户口径），短路为读，不要求写授权。覆盖全板块同类接口。
    - 写关键字命中 action 名或 path 任一即为写。path 覆盖 pause / batchRestart /
      serverLog/save 这类 action 名不含动词的真实写操作。
    - 执行器可用 spec["write_actions"] 显式覆盖（True/False）修正特例。
    """
    a = (action or "").lower()
    p = (path or "").lower()
    # 导出链路读操作白名单（跨板块通用）
    export_read_paths = ("exportpassword", "selectexportpassword", "getexportpassword",
                         "updatepasswordnum", "password_num")
    if any(w in p for w in export_read_paths) or a in (
            "password", "password_num", "updatepasswordnum", "exportpassword"):
        return False
    if (a.startswith(("get", "list", "query", "page", "search", "count", "detail",
                      "fetch", "load", "find", "before", "validate", "preview"))
            or "before" in a):
        return False
    write_words = ("create", "update", "delete", "del", "add", "remove", "set", "save", "edit",
                   "modify", "cancel", "void", "give", "import", "batch-", "upload", "apply",
                   "submit", "pause", "restart", "batchend", "change", "confirm", "audit",
                   "interrupt", "write")
    return any(w in a for w in write_words) or any(w in p for w in write_words)


def dynamic_value(value, cred=None):
    """把 @today/@yesterday/@month_start 解析为上海时区日期；@token 解析为凭证 token。"""
    if not isinstance(value, str) or not value.startswith("@"):
        return value
    if value == "@token":
        c = cred or {}
        hdr = {str(k).lower(): v for k, v in (c.get("headers") or {}).items()}
        return (c.get("token") or hdr.get("x-auth-token") or hdr.get("token")
                or hdr.get("authorization", "").replace("Bearer ", "") or "")
    if value in ("@provider_id", "@providerId", "@provider_id_m"):
        # 机构 ID 由凭证动态给出（文档约定：不得硬编码账号/公司 ID）
        c = cred or {}
        key = "provider_id" if value != "@provider_id_m" else "provider_id_m"
        raw = c.get(key)
        if raw in (None, ""):
            raw = (c.get("provider_info") or {}).get(key)
        if raw in (None, ""):
            return ""
        # 数字型保持 int（PMS 的 JSON 反序列化要求 long，不接受字符串）
        return int(raw) if str(raw).isdigit() else raw
    from datetime import datetime, timedelta, timezone
    today = datetime.now(timezone(timedelta(hours=8))).date()
    if value == "@today":
        return today.isoformat()
    if value == "@yesterday":
        return (today - timedelta(days=1)).isoformat()
    if value == "@month_start":
        return today.replace(day=1).isoformat()
    m = re.fullmatch(r"@days_ago_(\d{1,3})", value or "")
    if m:
        return (today - timedelta(days=int(m.group(1)))).isoformat()
    return value


def resolve_dynamic(obj, cred=None):
    if isinstance(obj, dict):
        return {k: resolve_dynamic(v, cred) for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve_dynamic(v, cred) for v in obj]
    return dynamic_value(obj, cred)


def login_actions(login_path: Path) -> list:
    login = f"python auth/{login_path.name}"
    return [
        {"step": 1, "kind": "agent_run", "command": f"{login} --status", "purpose": "复查本地凭证是否有效"},
        {"step": 2, "kind": "agent_run", "command": f"{login} --check", "purpose": "检查登录器桌面/依赖环境"},
        {"step": 3, "kind": "agent_run", "command": f"{login} --reuse", "purpose": "重新调起登录器；脚本会自动轮询落盘"},
        {"step": 4, "kind": "ask_user", "purpose": "仅在前三步仍失败后，请用户处理桌面窗口/扫码/账号权限"},
    ]


def error_result(error: str, message: str, system: str, login_path: Path, action: str | None = None, extra: dict | None = None, ask_user: bool = False) -> dict:
    result = {
        "ok": False,
        "error": error,
        "message": message,
        "system": system,
        "action": action,
        "ask_user": ask_user,
        "agent_actions": [],
    }
    if error in ("AUTH_REQUIRED", "AUTH_LOGIN_FAILED", "HTTP_AUTH_FAILED"):
        result["agent_actions"] = login_actions(login_path)
    elif error in ("NO_PERMISSION", "FORBIDDEN"):
        result["agent_actions"] = [
            {"step": 1, "kind": "agent_decide", "purpose": "不要重登；判断是否为账号权限、审批或导出审批"},
            {"step": 2, "kind": "ask_user", "purpose": "请用户开通权限或完成审批"},
        ]
    elif error == "TIMEOUT":
        result["agent_actions"] = [
            {"step": 1, "kind": "agent_narrow", "purpose": "加日期/维度筛选或降低 limit/pageSize，缩小数据量后重试"},
            {"step": 2, "kind": "agent_wait", "purpose": "等待后重试，不重复提交写操作"},
        ]
    elif error in ("RATE_LIMIT", "SERVICE_BUSY"):
        result["agent_actions"] = [
            {"step": 1, "kind": "agent_retry", "purpose": "缩小日期/降低 pageSize 后重试一次"},
            {"step": 2, "kind": "agent_wait", "purpose": "等待后重试，不重复提交写操作"},
        ]
    elif error in ("PARAM_ERROR", "BAD_SET", "UNKNOWN_ACTION"):
        result["agent_actions"] = [
            {"step": 1, "kind": "agent_run", "command": "--list-actions", "purpose": "查看 action 的 path、method 与默认参数"},
            {"step": 2, "kind": "agent_rebuild", "purpose": "按对应 references 文档补齐必填参数后重试"},
        ]
    elif error == "WRITE_CONFIRM_REQUIRED":
        result["agent_actions"] = [
            {"step": 1, "kind": "ask_user", "purpose": "写操作必须先取得用户明确授权"},
            {"step": 2, "kind": "agent_retry", "purpose": "授权后带 --confirm-write 重试"},
        ]
    elif error in ("HTTP_ERROR", "REQUEST_FAILED"):
        result["agent_actions"] = [
            {"step": 1, "kind": "agent_classify", "purpose": "根据 status/body 判断是鉴权、权限、限流、参数还是服务错误"},
            {"step": 2, "kind": "agent_retry", "purpose": "可安全重试的只读请求重试一次；写操作不自动重试"},
            {"step": 3, "kind": "ask_user", "purpose": "分类仍不明确或需要账号/权限时再问用户"},
        ]
    if extra:
        result.update(extra)
    return result



def _json_data(out: dict):
    j = out.get("json") if isinstance(out, dict) else None
    return j.get("data") if isinstance(j, dict) else None


def find_action_by(actions: dict, name_words=(), path_words=(), exclude=()):
    # 词表统一 lower：调用方常传驼峰路径（listExportInfoByType / getExportTaskListByType），
    # 与已 lower 的 low_path 比较时必须同大小写，否则静默漏命中（曾致 c1/c2 异步导出停 PENDING）。
    low_name_words = tuple(str(x).lower() for x in name_words)
    low_path_words = tuple(str(x).lower() for x in path_words)
    low_exclude = tuple(str(x).lower() for x in exclude)
    for name, spec in actions.items():
        low_name = name.lower()
        low_path = str(spec.get("path", "")).lower()
        if any(x in low_name for x in low_exclude) or any(x in low_path for x in low_exclude):
            continue
        if any(x in low_name for x in low_name_words) or any(x in low_path for x in low_path_words):
            return name, spec
    return None, None


def perform_named_action(spec: dict, action_name: str, payload: dict, cred: dict, system: str, timeout: int):
    action_spec = spec["actions"].get(action_name) or {}
    path = fill_path(action_spec.get("path") or action_name, payload)
    base = base_of(cred, None, spec["default_base"], path)
    url = path if path.startswith("http") else base.rstrip("/") + "/" + path.lstrip("/")
    body = dict(spec.get("common") or {})
    body.update(payload)
    return send(
        action_spec.get("method") or "POST",
        url,
        body,
        cred,
        action_spec.get("content_type") or "json",
        timeout,
        action_spec.get("inject", True),
        system,
        spec.get("common"),
    )


def extract_task_id(data):
    if not isinstance(data, dict):
        return None
    for key in ("exportInfoId", "taskId", "exportTaskId", "id"):
        if data.get(key) not in (None, "", 0, "0"):
            return data[key]
    nested = data.get("data")
    if isinstance(nested, dict):
        return extract_task_id(nested)
    return None


def all_dicts(value):
    if isinstance(value, dict):
        yield value
        for v in value.values():
            yield from all_dicts(v)
    elif isinstance(value, list):
        for v in value:
            yield from all_dicts(v)


def find_task_record(data, task_id):
    if task_id is not None:
        for obj in all_dicts(data):
            for key in ("exportInfoId", "taskId", "exportTaskId", "id"):
                if str(obj.get(key, "")) == str(task_id) and any(k in obj for k in ("fileStatus", "status", "url", "fileUrl")):
                    return obj
    for obj in all_dicts(data):
        if any(k in obj for k in ("fileStatus", "status", "url", "fileUrl")):
            return obj
    return None


def task_state(item):
    value = item.get("fileStatus", item.get("status", item.get("state")))
    if value is None:
        return "UNKNOWN"
    text = str(value).upper()
    if text in ("1", "FINISHED", "SUCCESS", "DONE", "COMPLETED", "已完成"):
        return "FINISHED"
    if text in ("2", "3", "4", "FAILED", "FAIL", "DELETED", "EXPIRED", "CANCELLED",
                "已过期", "已删除", "导出失败"):
        return "FAILED"
    return "PENDING"


def task_url(item):
    for key in ("url", "fileUrl", "downloadUrl", "download_url"):
        if item.get(key):
            return str(item[key])
    return None


def safe_filename(name: str) -> str:
    name = os.path.basename(str(name or "export.bin"))
    return re.sub(r"[^\w.\-()（）\u4e00-\u9fff]+", "_", name) or "export.bin"


def download_bytes(url: str, cred: dict, timeout: int):
    from urllib.parse import quote, urlsplit, urlunsplit
    parts = urlsplit(url)
    safe_url = urlunsplit((parts.scheme, parts.netloc, quote(parts.path), quote(parts.query), quote(parts.fragment)))
    headers = dict(cred.get("headers") or {})
    headers.setdefault("accept", "*/*")
    req = urllib.request.Request(safe_url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read()
        return raw, response.headers.get("content-disposition", "")


def _decrypt_module():
    """加载公共解密模块（单一权威：解密逻辑只在 文件解密.py 实现）。"""
    mod_path = Path(__file__).resolve().parent / "文件解密.py"
    import importlib.util
    spec = importlib.util.spec_from_file_location("文件解密", mod_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def decrypt_office_bytes(raw: bytes, password: str | None):
    """兼容包装：仅 OOXML 文档级加密返回明文；ZipCrypto 请用 process_export_blob。"""
    if not password:
        return None
    return _decrypt_module().decrypt_ooxml(raw, password).get("data")


def verify_xlsx(raw: bytes):
    return _decrypt_module().verify_xlsx(raw)


def process_export_blob(raw: bytes, out_dir: Path, base_name: str, password: str | None):
    """委托公共解密模块完成下载包落盘 → 加密探测 → 解密 → xlsx 校验。"""
    return _decrypt_module().process(raw, out_dir, base_name, password)


def follow_export(spec: dict, action: str, out: dict, cred: dict, system: str, login_path: Path, export_dir: Path | None, timeout: int, poll_timeout: int, interval: int):
    # 同步二进制下载流：响应本身即文件（如调价记录导出 12MB xlsx），直接落盘。
    # 这类端点由浏览器 <a download>/form submit 触发，fetch 拿到的是二进制而非 JSON 包装。
    if out.get("binary") and out.get("_raw_bytes"):
        target = export_dir or (login_path.parent.parent / "exports" / system)
        base_name = safe_filename(action + ".xlsx")
        return {"mode": "sync-binary", "status": "DOWNLOADED",
                **process_export_blob(out["_raw_bytes"], target, base_name, None)}
    data = _json_data(out)
    if not isinstance(data, dict):
        return None
    # 同步导出：data.url 直接下载
    direct_url = data.get("url") or data.get("fileUrl") or data.get("downloadUrl")
    if direct_url:
        raw, cd = download_bytes(str(direct_url), cred, timeout)
        name = re.search(r'filename\*?=(?:UTF-8\'\')?([^;]+)', cd)
        base_name = safe_filename(name.group(1).strip('"') if name else os.path.basename(str(direct_url).split("?", 1)[0]) or "export.zip")
        target = export_dir or (login_path.parent.parent / "exports" / system)
        return {"mode": "sync", "status": "DOWNLOADED", **process_export_blob(raw, target, base_name, None)}

    task_id = extract_task_id(data)
    if not task_id:
        return None
    task_name, task_spec = find_action_by(
        spec["actions"],
        name_words=("task",),
        path_words=("listExportInfoByType", "getExportTaskListByType", "export-task/list", "/api/task/", "history"),
        exclude=("password", "download"))
    if not task_name:
        return {"mode": "async", "taskId": task_id, "status": "PENDING", "reason": "NO_TASK_ACTION"}
    export_type = data.get("exportInfoType") or data.get("type") or 1
    task_payload = {"current": 1, "size": 50, "type": export_type, "taskId": task_id, "id": task_id, "exportInfoId": task_id}
    started = time.time()
    record = None
    last_status = "PENDING"
    while time.time() - started < poll_timeout:
        task_out = perform_named_action(spec, task_name, task_payload, cred, system, timeout)
        record = find_task_record(_json_data(task_out), task_id)
        last_status = task_state(record) if record else "PENDING"
        if last_status in ("FINISHED", "FAILED"):
            break
        time.sleep(interval)
    if not record:
        return {"mode": "async", "taskId": task_id, "status": "PENDING", "reason": "TASK_NOT_FOUND", "lastStatus": last_status}
    if last_status == "FAILED":
        return {"mode": "async", "taskId": task_id, "status": "FAILED", "record": record}
    if last_status != "FINISHED":
        return {"mode": "async", "taskId": task_id, "status": "PENDING", "lastStatus": last_status, "agent_actions": [{"step": 1, "kind": "agent_retry", "purpose": "任务尚未完成；稍后继续轮询同一 taskId"}]}

    password = record.get("password")
    pwd_name, pwd_spec = find_action_by(spec["actions"], name_words=("password",), path_words=("selectExportPassword", "getExportPassword"), exclude=())
    if not password and pwd_name:
        pwd_out = perform_named_action(spec, pwd_name, {"id": task_id, "taskId": task_id, "exportInfoId": task_id}, cred, system, timeout)
        pwd_data = _json_data(pwd_out)
        if isinstance(pwd_data, dict):
            password = pwd_data.get("password") or pwd_data.get("pwd")
        elif isinstance(pwd_data, str):
            password = pwd_data
    url = task_url(record)
    if not url:
        return {"mode": "async", "taskId": task_id, "status": "FINISHED", "reason": "NO_DOWNLOAD_URL", "record": record, "hasPassword": bool(password)}
    raw, cd = download_bytes(url, cred, timeout)
    name = re.search(r'filename\*?=(?:UTF-8\'\')?([^;]+)', cd)
    base_name = safe_filename(name.group(1).strip('"') if name else record.get("fileName") or f"export_{task_id}.zip")
    target = export_dir or (login_path.parent.parent / "exports" / system)
    return {"mode": "async", "taskId": task_id, "status": "DOWNLOADED", "url": url, **process_export_blob(raw, target, base_name, password)}


def base_of(cred: dict, override: str | None, default_base: str, path: str) -> str:
    if override:
        return override.rstrip("/")
    for prefix, base in BASE_BY_PREFIX:
        if path.lower().startswith(prefix):
            return base
    for key in ("baseUrl", "baseURL", "apiBase", "pmsBase", "scmBase", "biBase", "host"):
        if cred.get(key):
            return str(cred[key]).rstrip("/")
    return default_base.rstrip("/")


def coerce(value: str):
    if value.startswith("json:"):
        return json.loads(value[5:])
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.lower() in ("null", "none"):
        return None
    try:
        return int(value)
    except Exception:
        pass
    try:
        return float(value)
    except Exception:
        pass
    return value


def set_path(obj: dict, key: str, value):
    current = obj
    parts = key.split(".")
    for part in parts[:-1]:
        current = current.setdefault(part, {})
    current[parts[-1]] = value


def fill_path(path: str, params: dict) -> str:
    def repl(match):
        key = match.group(1)
        return str(params.get(key, "{" + key + "}"))
    return re.sub(r"\{([^}]+)\}", repl, path)


def flatten_form(payload: dict):
    from urllib.parse import urlencode
    flat = []
    for key, value in payload.items():
        if isinstance(value, list):
            for index, item in enumerate(value):
                flat.append((f"{key}[{index}]", json.dumps(item, ensure_ascii=False) if isinstance(item, (list, dict)) else item))
        elif isinstance(value, dict):
            for sub_key, item in value.items():
                flat.append((f"{key}[{sub_key}]", json.dumps(item, ensure_ascii=False) if isinstance(item, (list, dict)) else item))
        elif value is not None:
            flat.append((key, value))
    return urlencode(flat)


def build_multipart(fields: dict, file_path: Path, file_field: str = "file"):
    boundary = "----leyao-seed" + hashlib.sha1(file_path.name.encode("utf-8")).hexdigest()[:16]
    buf = io.BytesIO()
    for key, value in fields.items():
        buf.write(f"--{boundary}\r\n".encode("utf-8"))
        buf.write(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("utf-8"))
        buf.write(f"{value}\r\n".encode("utf-8"))
    buf.write(f"--{boundary}\r\n".encode("utf-8"))
    buf.write(f'Content-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'.encode("utf-8"))
    buf.write("Content-Type: application/octet-stream\r\n\r\n".encode("utf-8"))
    buf.write(file_path.read_bytes())
    buf.write(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    return buf.getvalue(), f"multipart/form-data; boundary={boundary}"


def send(method: str, url: str, payload: dict, cred: dict, content_type: str, timeout: int, inject: bool, system: str = "", common: dict | None = None, file_path: Path | None = None):
    headers = dict(cred.get("headers") or {})
    system = str(system).lower()
    token = token_of(cred, system)
    body_common = dict(common or {})
    if system == "scm":
        headers.setdefault("Referer", "https://scm.ysbang.cn/web-scm-admin/web/index.html")
        headers.setdefault("Origin", "https://scm.ysbang.cn")
        if cred.get("provider_id_m"):
            headers.setdefault("provideridm", str(cred["provider_id_m"]))
        body_common.setdefault("token", token)
        body_common.setdefault("platform", "scm-admin")
        body_common.setdefault("version", "1.0.3")
        body_common.setdefault("ua", headers.get("user-agent") or "Mozilla/5.0 Chrome 120")
        body_common.setdefault("lastBuildTime", time.strftime("%Y-%m-%d %H:%M"))
    elif system == "ly":
        headers.setdefault("x-auth-token", token)
        headers.setdefault("Referer", "https://ly.leyopharm.com/")
        headers.setdefault("Accept-Language", "zh-CN,zh;q=0.9")
        if cred.get("uuid"):
            body_common.setdefault("uuid", str(cred["uuid"]))
        body_common.setdefault("tannant_id", "8980")
    elif system == "bi":
        headers.setdefault("x-dom-id", "Z3VhbmJp")
        headers.setdefault("raw-backend-response", "TRUE")
    elif system == "pms":
        headers["token"] = token
        headers.setdefault("X-Personal-Token", token)
    if system in ("pms", "scm"):
        headers["timestamp"] = str(int(time.time()))
    if system == "pms" and token and "/operation-service/" in url.lower():
        headers.setdefault("authorization", "Bearer " + token)
    headers.setdefault("User-Agent", BROWSER_UA)
    headers.setdefault("accept", "application/json, text/plain, */*")

    module_name = ""
    lowered = url.lower()
    if "/datacenter_pms/web/pms/saleoutpro/" in lowered or "/datacenter_pms/web/pms/stock/" in lowered:
        module_name = "sales_statistics_pro"
    elif "/datacenter_pms/web/stock/" in lowered or "/datacenter_pms/web/batchSale/" in lowered:
        module_name = "inventory-details"
    elif "/pms_performace/web/batch-management/" in lowered:
        module_name = "batch_table"
    elif "/pms-main/drugInfo/" in lowered or "/pms-main/merpuser/" in lowered or "/api/drugs/" in lowered:
        module_name = "variety_data"
    if "/pms_operation/" in lowered:
        module_name = headers.get("module") or "promo_profit_monitor"
    if module_name:
        headers["module"] = module_name
        headers["__module__"] = module_name
        headers.setdefault("appversion", "14.30.1")
    if system == "pms" and headers.get("module") and not headers.get("__module__"):
        headers["__module__"] = headers["module"]

    # 顶层数组 body（如批量确认 [{...}]）：整段 payload 直接作为请求体，
    # 公共参数/token 仍由 header 注入；数组元素自身若要带 token/module 由调用方在 payload-file 内给出。
    array_body = isinstance(payload, list)
    body = list(payload) if array_body else dict(body_common)
    if not array_body:
        body.update(payload or {})

    def runtime_value(key):
        if key == "providerId":
            for alias in ("providerId", "provider_id"):
                if cred.get(alias) not in (None, ""):
                    return cred[alias]
        if key == "userId":
            user = cred.get("user") or {}
            if user.get("userId") not in (None, ""):
                return user["userId"]
        if key == "appVersion":
            h = cred.get("headers") or {}
            return h.get("appversion") or h.get("appVersion") or "14.30.1"
        if key in ("module", "__module__"):
            h = cred.get("headers") or {}
            if h.get("module") not in (None, ""):
                return h["module"]
        if key in cred and cred[key] not in (None, ""):
            return cred[key]
        user = cred.get("user") or {}
        if key in user and user[key] not in (None, ""):
            return user[key]
        provider_info = cred.get("provider_info") or {}
        if key in provider_info and provider_info[key] not in (None, ""):
            return provider_info[key]
        return None

    inject_keys = ()
    if system == "scm":
        inject_keys = ("providerId", "userId", "platform", "archType", "appVersion", "module", "__module__")
    elif system == "pms" and content_type == "form":
        inject_keys = ("providerId", "userId", "platform", "archType", "appVersion", "module", "__module__")
    elif system == "pms":
        inject_keys = ("providerId", "userId", "archType", "platform", "appVersion", "module", "__module__")
    if inject_keys and not array_body:
        for key in inject_keys:
            if key not in body:
                value = runtime_value(key)
                if value in (None, ""):
                    if key == "platform":
                        value = "web"
                    elif key == "archType":
                        value = "1"
                    elif key == "appVersion":
                        value = headers.get("appversion") or headers.get("appVersion") or "14.30.1"
                    elif key in ("module", "__module__"):
                        value = module_name or headers.get("module") or headers.get("__module__")
                if value not in (None, ""):
                    body[key] = value
        body.setdefault("timestamp", str(int(time.time())))

    if inject and method != "GET" and system != "bi" and not array_body:
        body.setdefault("token", token)
        body.setdefault("buildTime", time.strftime("%Y-%m-%d %H:%M:%S"))

    data = None
    if method == "GET":
        from urllib.parse import urlencode
        query = []
        for key, value in (body.items() if isinstance(body, dict) else []):
            query.append((key, json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value))
        if query:
            url += "?" + urlencode(query)
    elif content_type == "multipart":
        if not file_path or not file_path.exists():
            raise FileNotFoundError("multipart 请求需要 --file <文件路径>")
        headers.pop("content-type", None)
        data, ctype = build_multipart(body, file_path)
        headers["content-type"] = ctype
    elif content_type == "form":
        headers["content-type"] = "application/x-www-form-urlencoded"
        data = flatten_form(body).encode("utf-8")
    else:
        headers["content-type"] = "application/json"
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")

    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
        ctype = response.headers.get("content-type", "")

    out = {"status": response.status, "content_type": ctype, "bytes": len(raw)}
    if "json" in ctype:
        try:
            out["json"] = json.loads(raw.decode("utf-8"))
        except Exception:
            out["text"] = raw.decode("utf-8", errors="replace")
    elif any(k in ctype for k in ("octet-stream", "zip", "excel", "spreadsheet", "pdf")):
        out["binary"] = True
        out["head_hex"] = raw[:16].hex()
        out["_raw_bytes"] = raw
    else:
        # 很多接口用 text/html 包 JSON（如 helplook），先尝试按文本处理
        try:
            text = raw.decode("utf-8")
            if "\x00" in text[:4096]:
                raise ValueError("binary")
            out["text"] = text
        except Exception:
            out["binary"] = True
            out["head_hex"] = raw[:16].hex()
            out["_raw_bytes"] = raw
    out["_body"] = body
    return out


def summarize(out: dict) -> str:
    # 三级兼容：out["json"] → out["text"] 解析 → out 本身（部分接口成功时无 code，直接返回响应体）
    result = out.get("json")
    if not isinstance(result, dict):
        txt = out.get("text")
        if isinstance(txt, str) and txt.strip().startswith("{"):
            try:
                result = json.loads(txt)
            except Exception:
                result = None
    if not isinstance(result, dict):
        result = out if isinstance(out, dict) else {}
    if not isinstance(result, dict):
        return out.get("content_type", "binary" if out.get("binary") else "")
    parts = []
    for key in ("code", "message", "count", "total", "pages", "current", "size"):
        if key in result:
            parts.append(f"{key}={result[key]}")
    data = result.get("data")
    if isinstance(data, dict):
        for key in ("records", "list", "data", "chart", "headers"):
            if isinstance(data.get(key), list):
                parts.append(f"{key}={len(data[key])}")
        for key in ("count", "total", "pages", "current", "size", "url", "taskId", "lineUpNumber", "exportInfoId"):
            if key in data:
                parts.append(f"d.{key}={data[key]}")
    return " ".join(parts) or "keys=" + ",".join(list(result.keys())[:10])


_GROUP_RULES = (
    ("lifecycle", ("pause", "restart", "batchend")),
    ("export", ("export", "download")),
    ("edit", ("edit", "add", "update", "upload", "save", "del", "remove",
              "mark", "change", "fix", "submit")),
    ("query", ("list", "get", "count", "search", "detail", "statistic",
               "check", "query", "log_")),
)


def group_actions(acts: dict) -> dict:
    """按语义把 action 分成 query / export / edit / lifecycle / other。

    只按 action 名判断，与板块无关，任何执行器通用。
    """
    out = {"query": [], "export": [], "edit": [], "lifecycle": [], "other": []}
    for name in sorted(acts):
        low = name.lower()
        for grp, keys in _GROUP_RULES:
            if any(k in low for k in keys):
                out[grp].append(name)
                break
        else:
            out["other"].append(name)
    return {k: v for k, v in out.items() if v}


def build_parser(doc_label: str):
    parser = argparse.ArgumentParser(description=f"{doc_label} 文档级执行器")
    parser.add_argument("--list-actions", action="store_true")
    parser.add_argument("--group",
                        help="配合 --list-actions：只列某组 action"
                             "（query/export/edit/lifecycle/other）")
    parser.add_argument("--action", help="action 名；--list-actions 查看")
    parser.add_argument("--set", action="append", default=[], help="key=value；支持 json:/true/false/null/数字")
    parser.add_argument("--payload-file")
    parser.add_argument("--method")
    parser.add_argument("--path", help="显式 path，优先于 action")
    parser.add_argument("--base", help="显式 base URL")
    parser.add_argument("--content-type", choices=["json", "form", "multipart"])
    parser.add_argument("--out", help="JSON 响应写 JSON；二进制响应写原文件")
    parser.add_argument("--print-data", action="store_true",
                        help="把上游返回的 data 原样打到 stdout（默认只在 summary 里给行数）")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--confirm-write", help="写操作确认 token；建议 <action>:<原因>")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--file", help="multipart 上传的文件路径（仅 multipart 类 action 需要）")
    parser.add_argument("--no-auto-login", action="store_true", help="禁用凭证失效时自动调用登录器")
    parser.add_argument("--login-timeout", type=int, default=180, help="自动登录轮询超时秒数")
    parser.add_argument("--no-export-follow", action="store_true", help="导出请求成功后不自动下载/轮询/解密")
    parser.add_argument("--export-dir", help="导出下载/解密输出目录")
    parser.add_argument("--export-timeout", type=int, default=60, help="导出文件下载超时秒数")
    parser.add_argument("--poll-timeout", type=int, default=600, help="异步导出任务轮询超时秒数")
    parser.add_argument("--poll-interval", type=int, default=3, help="异步导出任务轮询间隔秒数")
    parser.add_argument("--search", help="知识/参数文档本地关键词检索")
    return parser


PUBLIC_ACTIONS = {
    "scm": {
        "task": {"method": "POST", "path": "/export-file/file/getExportTaskRecord/v100",
                 "content_type": "json"},
        "interrupt_task": {"method": "POST", "path": "/export-file/file/interruptTask/v100",
                           "content_type": "json"},
    },
}


def main(spec: dict, argv=None) -> int:
    doc_label = spec["doc"]
    declared = dict(spec.get("actions") or {})
    merged = dict(declared)
    for public_name, public_action in (PUBLIC_ACTIONS.get(str(spec.get("system", "")).lower()) or {}).items():
        merged.setdefault(public_name, public_action)
    spec["actions"] = merged          # 内部查找用（含公共 action）
    spec["_declared"] = declared      # --list-actions 只暴露文档声明的 action
    parser = build_parser(doc_label)
    args = parser.parse_args(argv)

    if args.list_actions:
        _all = spec.get("_declared") or spec["actions"]
        _groups = group_actions(_all)
        _out = {"doc": doc_label, "doc_path": str(spec["doc_path"])}
        if args.group and args.group != "all":
            if args.group not in _groups:
                print(json.dumps({"ok": False, "error": "UNKNOWN_GROUP",
                                  "group": args.group,
                                  "available": sorted(_groups)},
                                 ensure_ascii=False, indent=1))
                return 2
            _out["group"] = args.group
            _out["actions"] = {k: _all[k] for k in _groups[args.group]}
        else:
            _out["actions"] = _all
            _out["groups"] = {k: len(v) for k, v in _groups.items()}
            _out["groups_hint"] = "--list-actions --group <名称> 只列该组"
        print(json.dumps(_out, ensure_ascii=False, indent=1))
        return 0

    pre_action = args.action or "call"
    pre_spec = spec["actions"].get(pre_action, {})

    search_query = args.search
    if not search_query and pre_spec.get("local") and pre_action == "search":
        search_query = "信息查询"
    if search_query:
        text = spec["doc_path"].read_text(encoding="utf-8", errors="replace") if spec["doc_path"].exists() else ""
        hits = [line.strip() for line in text.splitlines() if search_query.lower() in line.lower()][:100]
        print(json.dumps({"ok": True, "doc": doc_label, "query": search_query, "hits": hits}, ensure_ascii=False, indent=1))
        return 0

    if not args.action and not args.path:
        parser.error("需要 --action 或 --path，或使用 --list-actions/--search")

    action = pre_action
    action_spec = pre_spec
    system = str(spec.get("system", "")).lower()

    if not args.path and action not in spec["actions"]:
        print(json.dumps(error_result(
            "UNKNOWN_ACTION",
            f"action '{action}' 不存在；用 --list-actions 查看可用 action，或用 --path 显式指定接口",
            system, spec["login_path"], action,
        ), ensure_ascii=False))
        return 2

    if action_spec.get("content_type") == "multipart" and not args.file:
        print(json.dumps(error_result(
            "PARAM_ERROR",
            "multipart 请求必须提供 --file <文件路径>",
            system, spec["login_path"], action,
            {"hint": "例如 --action upload_image --file D:\\tmp\\image.png"},
        ), ensure_ascii=False))
        return 2
    path = args.path or action_spec.get("path") or action
    method = args.method or action_spec.get("method") or "POST"
    content_type = args.content_type or action_spec.get("content_type") or "json"

    # 写操作判定：执行器可用 spec["write_actions"] 显式覆盖（action→bool），
    # 解决"pause/confirm/change 等真实写操作未命中关键字"与"before/import 预览被误判"两类问题。
    # 未显式声明的 action 仍走原有关键字规则，保持向后兼容。
    _explicit_write = spec.get("write_actions") or {}
    is_write = _explicit_write[action] if action in _explicit_write else is_write_action(action, path)
    if is_write and not args.confirm_write and not args.dry_run:
        print(json.dumps(error_result("WRITE_CONFIRM_REQUIRED", "写操作需要显式确认", system, spec["login_path"], action), ensure_ascii=False))
        return 2

    payload = {}
    for key, value in (spec.get("common") or {}).items():
        payload[key] = value
    for key, value in (action_spec.get("defaults") or {}).items():
        payload[key] = value
    # 顶层数组 body：payload-file 的内容为 list 时，直接作为请求体（如批量确认 [{...}]
    # 这类接口 body 是数组而非对象）。用 --payload-file 传 JSON 数组即可；--set 仍可叠加到
    # 数组元素不适用，故此时忽略 --set（数组场景无需 set）。
    if args.payload_file:
        file_payload = json.loads(Path(args.payload_file).read_text(encoding="utf-8"))
        if isinstance(file_payload, list):
            payload = file_payload
            if args.set:
                print(json.dumps(error_result(
                    "BAD_SET", "顶层数组 body 不支持 --set；请把完整数组写入 --payload-file",
                    system, spec["login_path"], action), ensure_ascii=False))
                return 2
        elif isinstance(file_payload, dict):
            payload.update(file_payload)
        else:
            print(json.dumps(error_result(
                "BAD_PAYLOAD", "payload-file 顶层必须是对象或数组",
                system, spec["login_path"], action), ensure_ascii=False))
            return 2
    if isinstance(payload, dict):
        for item in args.set:
            if "=" not in item:
                print(json.dumps(error_result("BAD_SET", "参数必须为 key=value", system, spec["login_path"], action, {"value": item}), ensure_ascii=False))
                return 2
            key, value = item.split("=", 1)
            set_path(payload, key, coerce(value))

    cred = load_cred(spec["login_path"], spec.get("account_type"))
    login_meta = None
    # 写操作无凭证不自动登录（避免弹 GUI 代扫码后直接写）；要求用户先手动登录
    if (not token_of(cred) and not args.dry_run and not args.no_auto_login
            and not is_write):
        cred, login_meta = auto_login(spec["login_path"], args.login_timeout)
        token = token_of(cred or {})
    else:
        token = token_of(cred)
    if not token and not args.dry_run:
        err = error_result(
            "AUTH_REQUIRED",
            "登录器未能在超时内完成自动登录",
            system,
            spec["login_path"],
            action,
            {"login": login_meta} if login_meta else None,
            ask_user=False,
        )
        print(json.dumps(err, ensure_ascii=False))
        return 2

    payload = resolve_dynamic(payload, cred)
    path = fill_path(path, payload)
    base = base_of(cred, args.base, spec["default_base"], path)
    url = path if path.startswith("http") else base.rstrip("/") + "/" + path.lstrip("/")

    if args.dry_run:
        print(json.dumps({"ok": True, "dry_run": True, "action": action, "method": method, "url": url, "content_type": content_type, "payload": payload}, ensure_ascii=False, indent=1))
        return 0

    timeout = int(action_spec.get("timeout") or args.timeout)

    def call_once():
        return send(method, url, payload, cred, content_type, timeout, action_spec.get("inject", True), system, spec.get("common"), Path(args.file) if args.file else None)

    auto_retried = False
    while True:
        try:
            out = call_once()
            result_json = out.get("json") or {}
            body_text = json.dumps(result_json, ensure_ascii=False) if isinstance(result_json, dict) else ""
            if (not auto_retried and not args.no_auto_login and not is_write and
                    (str(result_json.get("code", "")) in ("40005", "40007", "40149", "40151", "40167") or
                     is_auth_error(200, body_text, system))):
                cred, login_meta = auto_login(spec["login_path"], args.login_timeout)
                if token_of(cred or {}):
                    auto_retried = True
                    continue
            break
        except urllib.error.HTTPError as error:
            body = error.read().decode("utf-8", errors="replace")[:1000]
            if (not auto_retried and not args.no_auto_login and not is_write and is_auth_error(error.code, body, system)):
                cred, login_meta = auto_login(spec["login_path"], args.login_timeout)
                if token_of(cred or {}):
                    auto_retried = True
                    continue
            biz_code = ""
            biz_msg = ""
            try:
                parsed = json.loads(body)
                if isinstance(parsed, dict):
                    biz_code = str(parsed.get("code") or ((parsed.get("error") or {}).get("status")) or "")
                    biz_msg = str(parsed.get("message") or ((parsed.get("error") or {}).get("message")) or "")
            except Exception:
                pass
            if biz_code == "40002" or "cancelTimeout" in body or "timed out" in body.lower():
                print(json.dumps(error_result("TIMEOUT", biz_msg or "查询超时", system, spec["login_path"], action,
                                              {"status": error.code, "body": body,
                                               "hint": "BI 取数任务超时：请加日期/维度筛选或减小数据量后重试"},
                                              ask_user=False), ensure_ascii=False))
                return 2
            if (biz_code == "1004" and system == "bi" and not is_write
                    and not auto_retried and not args.no_auto_login):
                cred, login_meta = auto_login(spec["login_path"], args.login_timeout)
                if token_of(cred or {}):
                    auto_retried = True
                    continue
            if biz_code in ("1004", "40006", "40050") or "无权" in biz_msg:
                print(json.dumps(error_result("NO_PERMISSION", biz_msg or f"HTTP {error.code}", system, spec["login_path"],
                                              action, {"status": error.code, "body": body, "login": login_meta}, ask_user=True),
                                 ensure_ascii=False))
                return 2
            if error.code == 401:
                err_name = "HTTP_AUTH_FAILED"
            elif error.code in (400, 422):
                err_name = "PARAM_ERROR"
            elif error.code == 403:
                err_name = "NO_PERMISSION" if any(x in body.lower() for x in ("permission", "forbidden", "approval", "无权限")) else "FORBIDDEN"
            elif error.code == 429:
                err_name = "RATE_LIMIT"
            elif error.code >= 500:
                err_name = "SERVICE_BUSY"
            else:
                err_name = "HTTP_ERROR"
            print(json.dumps(error_result(err_name, f"HTTP {error.code}", system, spec["login_path"], action, {"status": error.code, "body": body, "login": login_meta}), ensure_ascii=False))
            return 2
        except (TimeoutError, socket.timeout) as error:
            if (not auto_retried and not args.no_auto_login and not is_write):
                cred, login_meta = auto_login(spec["login_path"], args.login_timeout)
                if token_of(cred or {}, system):
                    auto_retried = True
                    continue
            print(json.dumps(error_result(
                "TIMEOUT", f"请求超时（{error}）：会话可能已失效，已尝试自动重登一次", system, spec["login_path"], action,
                {"login": login_meta} if login_meta else None), ensure_ascii=False))
            return 2
        except Exception as error:
            print(json.dumps(error_result("REQUEST_FAILED", str(error)[:500], system, spec["login_path"], action), ensure_ascii=False))
            return 2

    if args.out:
        out_path = Path(args.out)
        if out.get("binary"):
            out_path.write_bytes(out["_raw_bytes"])
        else:
            # 文本正文若是 JSON，直接写解析后的对象（Agent 免二次解析）；否则保留包装
            body = out
            txt = out.get("text")
            if isinstance(txt, str) and txt.strip()[:1] in ("{", "["):
                try:
                    body = json.loads(txt)
                except Exception:
                    body = out
            if body is out:
                body = {k: v for k, v in out.items() if k != "_body"}
            out_path.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    result_json = out.get("json")
    if not isinstance(result_json, dict):
        # 兼容 1：content-type 非 json，但正文是 JSON（如云智库 api-get.helplook.net）
        txt = out.get("text")
        if isinstance(txt, str) and txt.strip()[:1] in ("{", "["):
            try:
                result_json = json.loads(txt)
            except Exception:
                result_json = None
    if not isinstance(result_json, dict):
        # 兼容 2：执行器直接透传上游响应（out 本身就是响应体）
        result_json = out if isinstance(out, dict) and any(k in out for k in ("code", "data", "msg")) else {}
    code = str(result_json.get("code", "")) if isinstance(result_json, dict) else ""
    result_flag = str(result_json.get("result", "")).lower() if isinstance(result_json, dict) else ""
    # 有些接口成功时没有 code（直接返回 {data:...}，如云智库搜索）
    ok = (code in SUCCESS_CODES or result_flag == "ok" or "json" not in out
          or (code == "" and isinstance(result_json, dict) and "data" in result_json))
    result = {
        "ok": ok,
        "doc": doc_label,
        "action": action,
        "code": code,
        "message": result_json.get("message") if isinstance(result_json, dict) else None,
        "summary": summarize(out),
        "agent_actions": [],
    }
    if not ok:
        lowered = json.dumps(result_json, ensure_ascii=False).lower()
        if result_flag == "fail" and isinstance(result_json.get("error"), dict):
            err_obj = result_json["error"]
            result["code"] = str(err_obj.get("status", code))
            result["message"] = err_obj.get("message") or result["message"]
        if code in ("40005", "40007", "40149", "40151", "40167") or any(x in lowered for x in ("not login", "session has expired", "token expired")):
            result.update(error_result("HTTP_AUTH_FAILED", result["message"] or "登录失效", system, spec["login_path"], action))
            result.update({"code": code, "summary": result["summary"]})
        elif code in ("40003", "40008", "5001"):
            result.update(error_result("PARAM_ERROR", result["message"] or "参数错误", system, spec["login_path"], action))
            result.update({"code": code, "summary": result["summary"]})
        elif code in ("40006", "1004"):
            result.update(error_result("NO_PERMISSION", result["message"] or "无权限", system, spec["login_path"], action, ask_user=True))
            result.update({"code": code, "summary": result["summary"]})
        elif code in ("42053", "40002", "14001") or "繁忙" in lowered or "too many" in lowered:
            result.update(error_result("SERVICE_BUSY", result["message"] or "服务繁忙", system, spec["login_path"], action))
            result.update({"code": code, "summary": result["summary"]})
        else:
            result["agent_actions"] = [
                {"step": 1, "kind": "agent_classify", "purpose": "按 code/message 判断业务拒绝、参数或权限"},
                {"step": 2, "kind": "ask_user", "purpose": "仅当业务规则或账号信息无法自动判断时询问"},
            ]
    if login_meta:
        result["login"] = login_meta
    if args.out:
        result["out"] = args.out
    # 数据可及性：默认只在 summary 给行数；--print-data 时把 data 原样带出
    _d = result_json.get("data") if isinstance(result_json, dict) else None
    # 部分接口无 data 层（如云智库顶层直接是 list/results），回退到响应体本身
    if not _d and isinstance(result_json, dict):
        _d = result_json
    if _d is not None:
        _rows = None
        for _k in ("results", "records", "list", "data"):
            if isinstance((_d or {}).get(_k), list) if isinstance(_d, dict) else False:
                _rows = _d[_k]
                break
        if _rows is not None:
            _nf = len(_rows[0]) if _rows and isinstance(_rows[0], dict) else 0
            result["data_shape"] = {"rows": len(_rows), "fields_per_row": _nf}
            result["summary"] = (result.get("summary") or "") + f" rows={len(_rows)} fields={_nf}"
        if getattr(args, "print_data", False):
            result["data"] = _d
    is_export_action = ("export" in action.lower() or "export" in str(action_spec.get("path", "")).lower())
    if ok and is_export_action and not args.no_export_follow and not args.dry_run:
        try:
            export_follow = follow_export(
                spec,
                action,
                out,
                cred,
                system,
                spec["login_path"],
                Path(args.export_dir) if args.export_dir else None,
                args.export_timeout,
                args.poll_timeout,
                args.poll_interval,
            )
            if export_follow:
                result["export"] = export_follow
        except Exception as error:
            post = error_result("EXPORT_POSTPROCESS_FAILED", str(error)[:500], system, spec["login_path"], action)
            post["agent_actions"] = [
                {"step": 1, "kind": "agent_classify", "purpose": "判断是下载URL、任务轮询、密码、解压还是xlsx校验失败"},
                {"step": 2, "kind": "agent_retry", "purpose": "用 --no-export-follow 先确认导出接口本身成功，再单独处理后处理"},
                {"step": 3, "kind": "ask_user", "purpose": "仅当凭证/权限/文件损坏需要用户处理时询问"},
            ]
            result["export"] = post
            result["ok"] = False
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1