# -*- coding: utf-8 -*-
"""建立/更新索引源：references/**/*.md + scripts/**/*执行器.py + .db 的 fields → 运行时 索引源.json

零依赖（仅标准库）。用法：
  python task/数据查询/查询引擎/建索引.py                  # 全量重建
  python task/数据查询/查询引擎/建索引.py --doc <关键词>    # 只重建某份（精确 id → name → 子串）
  python task/数据查询/查询引擎/建索引.py --check          # 只检查是否过期（不写盘）
  python task/数据查询/查询引擎/建索引.py --diff           # 与现有索引源比对（不写盘）
  python task/数据查询/查询引擎/建索引.py --prune          # 清理孤儿（默认 dry-run）
  python task/数据查询/查询引擎/建索引.py --prune --yes    # 真删（先备份）
  python task/数据查询/查询引擎/建索引.py --extract-fields <md>   # 从文档 §5 提取字段 → 字段清单
  python task/数据查询/查询引擎/建索引.py --from-bi <docId> --page <pageId>  # 从 BI 抓字段（需凭证）
  python task/数据查询/查询引擎/建索引.py --retranslate    # 用译名表重译 auto 字段
  python task/数据查询/查询引擎/建索引.py --rename-field <key>=<中文> --doc <docId>
  python task/数据查询/查询引擎/建索引.py --rename <旧docId> <新docId>
"""
import argparse
import hashlib
import ast
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
# ---- 路径统一（技能只放源，派生物入用户数据目录）----
import importlib.util as _iu
_p = Path(__file__).resolve().parent / "基础.py"
_s = _iu.spec_from_file_location("yb_base", _p)
P = _iu.module_from_spec(_s); _s.loader.exec_module(P)
P.ensure_dirs()
# 统一基础设施（路径 + jload/jdump/out/sha1_of）
jload, jdump, out, sha1_of, out_err = P.jload, P.jdump, P.out, P.sha1_of, P.out_err


sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1] / "契约"
DATA = P.DATA
REFS = ROOT / "references"
SCRIPTS = ROOT / "scripts"
AUTH = ROOT / "auth"
FLD = P.RUNTIME / "字段清单.json"   # 仅作 .db 不可用时的兜底（正常走 .db）
IDX = P.RUNTIME / "索引源.json"   # 临时件，导入 .db 后可删
TRANS = P.DATA / "译名表.json"     # 迁移后从 .db words 读
WORDS = P.DATA / "词表.json"
BACKUP = P.BACKUP

SCHEMA = "1.0"
FORMAT = 1
SYS_NAMES = {
    "pms": "PMS 药师帮统一商品采购平台",
    "scm": "SCM 药师帮供应链平台",
    "bi": "观远 BI",
    "ly": "乐药云智库",
    "as": "集团包",
}
SYS_BASE = {
    "pms": "https://pms.ysbang.cn",
    "scm": "https://scm.ysbang.cn/web-scm-admin/web/index.html",
    "bi": "https://bi.leyopharm.com",
    "ly": "https://leyohrai.helplook.net",
}


def load_words_from_db():
    """词汇优先从 .db 的 words 表读（迁移后 JSON 已删除）"""
    try:
        import sqlite3
        if not P.DB.exists():
            return {}
        con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
        rows = con.execute("SELECT kind,k,v FROM words").fetchall()
        con.close()
        out = {"doc_keywords": {}, "field_alias": {}, "query_expand": {}, "stopwords": []}
        for kind, k, v in rows:
            if kind == "doc_kw":
                out["doc_keywords"][k] = json.loads(v or "[]")
            elif kind == "field_alias":
                out["field_alias"][k] = json.loads(v or "[]")
            elif kind == "expand":
                out["query_expand"][k] = json.loads(v or "[]")
            elif kind == "stop":
                out["stopwords"].append(k)
        return out
    except Exception:
        return {}


def doc_id_of(md_path):
    """references/<系统>_<板块>[/子分类]/<文档>.md → d_<系统>_<文档stem去系统前缀>

    子分类（如 scm_a商品/自营/）不参与 doc_id，向上找到「系统_板块」层。
    """
    folder = md_path.parent.name
    _p = md_path.parent
    while _p.name:
        if re.match(r"^(scm|pms|bi|ly|as)_", _p.name):
            folder = _p.name
            break
        if _p.parent == _p:
            break
        _p = _p.parent
    syskey = folder.split("_")[0]
    stem = md_path.stem
    if stem.startswith(syskey + "_"):
        stem = stem[len(syskey) + 1:]
    sid = re.sub(r"[^\w\u4e00-\u9fff]+", "_", stem)
    if md_path.stem == "业务说明":
        return f"d_{syskey}_{sid}_{md_path.parent.name}"
    return f"d_{syskey}_{sid}"


# ---------- 文档解析 ----------

def parse_site(md_text):
    """解析 §1.1 站点信息表 → dict"""
    out = {}
    m = re.search(r"^###\s*1\.1[^\n]*\n(.*?)(?=\n###\s|\n##\s)", md_text, re.S | re.M)
    if not m:
        return out
    for row in re.finditer(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", m.group(1), re.M):
        k, v = row.group(1).strip(), row.group(2).strip()
        if k in ("项", "---") or set(k) <= set("-: "):
            continue
        out[k] = v
    return out


def extract_url(text):
    m = re.search(r"(https?://[^\s`）)\]]*#/[^\s`）)\]]+)", text)
    if m:
        return m.group(1)
    m = re.search(r"\*\*页面\*\*：`([^`]+)`", text)
    return m.group(1) if m else ""


def parse_keywords(md_text, doc_stem, words):
    """keywords：词表补充 → H1 + §0 摘要 → 目录名"""
    custom = (words.get("doc_keywords") or {}).get(doc_stem)
    if custom:
        # 人工维护的词表不静默截断（上限放宽到 24，防止无界膨胀）
        return list(custom)[:24]
    kws = []
    h1 = re.search(r"^#\s+(.+)$", md_text, re.M)
    if h1:
        kws += [w for w in re.split(r"[\s·、，,（）()]+", h1.group(1)) if 2 <= len(w) <= 8]
    m = re.search(r"^##\s*0\.[^\n]*\n(.*?)(?=\n##\s)", md_text, re.S | re.M)
    if m:
        for w in re.findall(r"[\u4e00-\u9fff]{2,8}", m.group(1))[:20]:
            kws.append(w)
    seen, out = set(), []
    for w in kws:
        if w in seen or w in ("API", "文档"):
            continue
        seen.add(w)
        out.append(w)
        if len(out) >= 10:
            break
    return out


def strip_prefix(s):
    return re.sub(r"^[a-z]+_[a-z0-9]+", "", s)


def parse_card_names(md_text):
    """从文档表格里提取 card_NN → 卡片中文名（取第一个不像 id/类型的单元格）"""
    names = {}
    skip = re.compile(r"^(card_\d{2}|[0-9a-z]{20,24}|CHART|CUSTOM|SELECTOR|TEXT|TABLE|—|-|★|✓|\d+维/\d+指标)$")
    for line in md_text.splitlines():
        m = re.search(r"`(card_\d{2})`", line)
        if not m or not line.strip().startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        for c in cells:
            if c and not skip.match(c) and not re.fullmatch(r"[\d\s/\-—]+", c):
                names.setdefault(m.group(1), c)
                break
    return names


def actions_from_source(exe_path):
    """从执行器源码直读 ACTIONS（不启子进程；支持引用顶层字面量常量）

    返回 dict，结构不支持时返回 None 由调用方回落。
    """
    tree = ast.parse(Path(exe_path).read_text(encoding="utf-8"))
    consts, node_actions = {}, None
    for node in tree.body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)):
            continue
        name = node.targets[0].id
        if name == "ACTIONS":
            node_actions = node.value
            continue
        try:
            consts[name] = ast.literal_eval(node.value)
        except Exception:
            pass
    if node_actions is None:
        return None
    if isinstance(node_actions, ast.Name):
        return consts.get(node_actions.id)
    if isinstance(node_actions, ast.Dict):
        out = {}
        for k, v in zip(node_actions.keys, node_actions.values):
            if k is None or v is None:
                raise ValueError("dict unpack not supported")
            key = ast.literal_eval(k)
            if isinstance(v, ast.Name):
                if v.id not in consts:
                    raise ValueError("unknown const: " + v.id)
                out[key] = consts[v.id]
            else:
                out[key] = ast.literal_eval(v)
        return out
    return ast.literal_eval(node_actions)


def scan_executor_actions(exe_path):
    """读执行器 ACTIONS：优先 AST 直读源码（快两个数量级），异常回落 --list-actions"""
    try:
        acts = actions_from_source(exe_path)
        if isinstance(acts, dict) and acts:
            return acts
    except Exception:
        pass
    try:
        r = subprocess.run([sys.executable, str(exe_path), "--list-actions"],
                           capture_output=True, timeout=60)
        j = json.loads(r.stdout.decode("utf-8", "replace"))
        return j.get("actions") or {}
    except Exception:
        return {}


def scan_docs(words):
    docs = []
    for md in sorted(REFS.rglob("*.md")):
        # 向上找到「系统_板块」层，支持 自营/摇钱树 等子分类
        board_dir = md.parent
        while board_dir.name:
            if re.match(r"^(scm|pms|bi|ly|as)_", board_dir.name):
                break
            if board_dir.parent == board_dir or board_dir == REFS:
                board_dir = None
                break
            board_dir = board_dir.parent
        if board_dir is None or not board_dir.name:
            continue
        folder = board_dir.name
        # `xxx_公共` 是系统级公共约定目录，不是板块（无执行器、无业务说明）
        if folder.endswith("_公共"):
            continue
        syskey = folder.split("_")[0]
        if syskey not in SYS_NAMES:
            continue
        # 执行器：保留子分类层级（scripts/scm_a商品/自营/xxx执行器.py）
        _sub = md.parent.relative_to(board_dir) if md.parent != board_dir else None
        exe = (SCRIPTS / folder / _sub / (md.stem + "执行器.py")) if _sub \
            else (SCRIPTS / folder / (md.stem + "执行器.py"))
        if not exe.exists():
            continue
        text = md.read_text(encoding="utf-8", errors="ignore")
        site = parse_site(text)
        board_raw = site.get("板块名称") or folder.split("_", 1)[-1]
        board = re.sub(r"[（(].*?[)）]", "", board_raw).strip() or folder.split("_", 1)[-1]
        perm = site.get("账号权限") or ""
        perm_norm = "仅摇钱树" if "摇钱树" in perm else ("仅自营" if "自营" in perm else ("通用" if perm else "通用"))
        name = strip_prefix(md.stem)
        kws = parse_keywords(text, md.stem, words)
        summary = (site.get("说明") or f"{board} · {name}")[:120]
        search_text = " ".join([SYS_NAMES.get(syskey, syskey), board, name,
                                " ".join(kws), summary])
        docs.append({
            "id": doc_id_of(md),
            "system": syskey,
            "board": board,
            "sub": "",
            "name": name,
            "permission": perm_norm,
            "url": site.get("页面 URL", "").strip("`") or extract_url(text),
            "md": md.relative_to(ROOT).as_posix(),
            "exe": exe.relative_to(ROOT).as_posix(),
            "doc_hash": sha1_of(md),
            "exe_hash": sha1_of(exe),
            "keywords": kws,
            "summary": summary,
            "search_text": search_text,
            "extra": {},
        })
    return docs


# ---------- 字段 ----------

CARD_ROW = re.compile(
    r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*`?(card_\d{2})`?\s*\|\s*`?([0-9a-z]{20,24})?`?\s*\|"
    r"\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*`?([0-9a-zA-Z]{8,40})`?\s*\|\s*([A-Z]+|—)\s*\|\s*([^|]*?)\s*\|\s*([^|]+?)\s*\|",
    re.M,
)


def extract_fields_bi(md_text):
    """从摇钱树 §5.0 的 10 列表格提取字段"""
    out = []
    m = re.search(r"^###\s*5\.0[^\n]*\n(.*?)(?=\n###\s|\n##\s)", md_text, re.S | re.M)
    if not m:
        return out
    for r in CARD_ROW.finditer(m.group(1)):
        grp, card, act, cd, fname, role, fd, ftype, aggr, src = r.groups()
        if fname.strip() in ("—", "-"):
            continue
        out.append({
            "action": act.strip(),
            "name_zh": fname.strip(),
            "name_en": fname.strip(),
            "fd_id": fd.strip() or "—",
            "fd_type": (ftype.strip() if ftype.strip() in
                        ("STRING", "DOUBLE", "DATE", "LONG", "INT", "ARRAY", "OBJECT") else "—"),
            "role": role.strip() if role.strip() in ("维度", "指标") else "—",
            "aggr": aggr.strip(),
            "src": src.strip() if src.strip() in ("数据源", "卡片计算", "数据源·未引用", "无独立字段") else "数据源",
            "key_stable": True,
            "kind": "response",
            "aliases": [],
            "translate": "manual",
            "confidence": "high",
            "locked": False,
            "deprecated": False,
        })
    return out


KEY_LIST = re.compile(r"`([a-zA-Z][a-zA-Z0-9_]*(?:/[a-zA-Z][a-zA-Z0-9_]*){3,})`")
TBL_KEY = re.compile(r"^\|\s*`([a-zA-Z][a-zA-Z0-9_]{2,40})`\s*\|\s*([a-zA-Z\[\]]+)[^|]*\|", re.M)

# 通用参数 / 协议字段（非业务字段，不建索引）
GENERIC = {
    # 鉴权与运行时
    "token", "buildTime", "timestamp", "appVersion", "platform", "module", "__module__",
    "providerId", "userId", "archType", "isAuth8",
    # 分页
    "pageSize", "pageNo", "current", "size", "page", "limit", "offset", "totalRecord",
    "totalPage", "total", "totalCount",
    # 响应包装
    "code", "message", "data", "success", "msg", "result", "error", "status_code",
    # 观远 BI 取数体协议字段
    "filters", "treeFilters", "dynamicParams", "dynamicFieldFilters", "combinationFilters",
    "layerTreeFilters", "headerSortings", "rowExpand", "sorting", "zoneFilter", "zoneData",
    "view", "taskRequestId", "isUniversalStructure", "name", "records", "values",
    "metadataVersion", "cacheControl", "cellMerge", "noMergeRow", "noMergeColumn",
}


def _mk_field(k, kind, name_zh=""):
    _zh = (name_zh or "").strip()
    return {
        "action": "query",
        "name_zh": _zh,
        "name_en": k,
        "fd_id": k,
        "fd_type": "STRING",
        "role": "—",
        "aggr": "",
        "src": "数据源",
        "key_stable": False,
        "kind": kind,
        "aliases": [],
        "translate": "manual" if _zh else "auto",
        "confidence": "high" if _zh else "low",
        "locked": bool(_zh),
        "deprecated": False,
    }


def extract_fields_rest(md_text):
    """PMS/SCM：① `a/b/c` 斜杠列表 ② 表格里的 `key` | 类型 行（过滤通用参数）"""
    out, seen = [], set()
    for m in KEY_LIST.finditer(md_text):
        for k in m.group(1).split("/"):
            k = k.strip()
            if not (3 <= len(k) <= 40) or k in seen or not re.search(r"[a-z]", k):
                continue
            if k in GENERIC:
                continue
            seen.add(k)
            out.append(_mk_field(k, "response"))
    for m in TBL_KEY.finditer(md_text):
        k = m.group(1).strip()
        if k in seen or k in GENERIC or not (3 <= len(k) <= 40):
            continue
        seen.add(k)
        out.append(_mk_field(k, "response"))
    return out




COL_NAME = ("控件", "UI", "名称", "筛选项", "维度", "指标", "字段", "前端", "前端列名", "前端名称")
COL_FD = ("fdId", "sourceCdId", "fd_id", "字段ID")
COL_TYPE = ("fdType", "类型", "类别")


def _pick(cells, header, cands):
    for i, h in enumerate(header):
        if any(c.lower() == str(h).strip().lower() for c in cands):
            return cells[i].strip().strip("`") if i < len(cells) else ""
    return ""


# 允许单元格被 ** 加粗包裹（如 | **供乐药价(单体)** | **`cUnitPrice`** |）
TBL_ZH_KEY = re.compile(
    r"^\|\s*\*{0,2}\s*([^|`\n*]{2,50}?)\s*\*{0,2}\s*\|\s*\*{0,2}\s*"
    r"`([a-zA-Z][a-zA-Z0-9_]{2,40})`\s*\*{0,2}\s*\|", re.M)
TBL_KEY_ZH = re.compile(
    r"^\|\s*\*{0,2}\s*`([a-zA-Z][a-zA-Z0-9_]{2,40})`\s*\*{0,2}\s*\|\s*"
    r"\*{0,2}\s*([^|`\n*]{2,50}?)\s*\*{0,2}\s*\|", re.M)
_CJK = re.compile(r"[\u4e00-\u9fff]")
_ZH_STOP = ("对象", "说明", "详见", "见 §", "同上", "示例", "数组", "字典",
            "必需", "必填", "可选", "默认", "条件显示", "数值", "模式",
            "筛选")
# 以这些括号后缀结尾的是说明，不是译名（「（单体）」「（连锁）」是业务档位，保留）
_ZH_BAD_SUFFIX = ("（数值）", "(数值)", "（必填）", "(必填)", "（可选）", "(可选)",
                  "（条件显示）", "(条件显示)")
# 非字段的 key（dyn 机制名、表格列名）
_KEY_SKIP = {"api_field", "api_dict", "fixed_enum", "kind", "action", "path",
             "pattern", "match", "name_field", "hint", "dyn"}


def _clean_zh(s):
    return re.sub(r"[*`]", "", s).strip().strip("：:").strip()


_TBL_DYN_HEAD = re.compile(
    r"^\|\s*字段\s*\|\s*kind\s*\|\s*action\s*\|\s*pattern\s*\|\s*match\s*\|\s*name_field\s*\|", re.M)


def _expand_range(name_cell):
    """`unitPrice1`~`unitPrice9` → [unitPrice1..unitPrice9]；`a` → [a]"""
    m = re.match(r"^`([A-Za-z][\w]*?)(\d+)`\s*~\s*`([A-Za-z][\w]*?)(\d+)`$",
                 name_cell.strip())
    if m:
        pre, a, pre2, b = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
        if pre == pre2 and b >= a and b - a < 30:
            return [f"{pre}{i}" for i in range(a, b + 1)]
    m = re.match(r"^`([A-Za-z][\w]*)`$", name_cell.strip())
    return [m.group(1)] if m else []


def _parse_enum_map(text):
    """0=非控非禁/1=控销/2=禁销 → {"0":"非控非禁",...}"""
    out = {}
    for part in re.split(r"[/,、]", text or ""):
        mm = re.match(r"\s*(\d+)\s*=\s*(.+?)\s*$", part)
        if mm:
            out[mm.group(1)] = mm.group(2)
    return out


def extract_dyn_table(md_text, action_paths=None):
    """从「dyn 字段清单」表提取 {字段名: dyn dict}。

    action_paths: {action: path}，用于补 path 字段。
    """
    paths = action_paths or {}
    out = {}
    lines = md_text.splitlines()
    for i, ln in enumerate(lines):
        if not _TBL_DYN_HEAD.match(ln.strip()):
            continue
        j = i + 1
        if j < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[j].strip()):
            j += 1
        while j < len(lines):
            row = lines[j].strip()
            if not row.startswith("|"):
                break
            cells = [c.strip() for c in row.strip("|").split("|")]
            if len(cells) < 6:
                j += 1
                continue
            names = _expand_range(cells[0])
            kind = cells[1].strip()
            action = cells[2].strip().strip("`")
            pattern = cells[3].strip().strip("`")
            match = cells[4].strip().strip("`")
            nf = cells[5].strip().strip("`")
            note = cells[6] if len(cells) > 6 else ""
            if not names or kind not in ("api_field", "api_dict", "fixed_enum"):
                j += 1
                continue
            for nm in names:
                d = {"kind": kind, "_note": note.strip()}
                if kind == "fixed_enum":
                    d["map"] = _parse_enum_map(note)
                else:
                    d["action"] = action
                    if action in paths:
                        d["path"] = paths[action]
                    if kind == "api_field":
                        d["pattern"] = pattern or nm
                    if match and match != "-":
                        d["match"] = match
                    if nf and nf != "-":
                        d["name_field"] = nf
                    d["hint"] = ("档位数量与中文名随账号权限变，禁止硬编码"
                                 if kind == "api_field"
                                 else "值需查字典接口，禁止硬编码")
                out[nm] = d
            j += 1
        break
    return out


def extract_fields_zh_en(md_text, actions=None):
    """提取「中文名 ⇄ 字段名」对照表（两种列序都支持）。

    过滤规则：key 不得是 action 名、中文必须含 CJK、中文不得是描述性短语。
    """
    acts = {str(a).lower() for a in (actions or [])}
    out, seen = [], {}
    for pat, zh_first in ((TBL_ZH_KEY, True), (TBL_KEY_ZH, False)):
        for m in pat.finditer(md_text):
            zh, key = ((m.group(1), m.group(2)) if zh_first
                       else (m.group(2), m.group(1)))
            key, zh = key.strip(), _clean_zh(zh)
            if key in GENERIC or key.lower() in acts or key in _KEY_SKIP:
                continue
            if not _CJK.search(zh) or any(s in zh for s in _ZH_STOP):
                continue
            if zh.endswith(_ZH_BAD_SUFFIX):
                continue
            if not (3 <= len(key) <= 40 and 2 <= len(zh) <= 30):
                continue
            prev = seen.get(key)
            if prev is not None:
                # 同一字段在不同 UI 位置叫法不同 → 收进 aliases
                if zh != prev["name_zh"] and zh not in prev["aliases"]:
                    prev["aliases"].append(zh)
                continue
            f = _mk_field(key, "response", zh)
            seen[key] = f
            out.append(f)
    return out


def extract_fields_generic(md_text):
    """通用：表头含 fdId/sourceCdId 的表格（BI 自营文档、以及未来所有字段字典）"""
    out, seen = [], set()
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        # 识别表头行
        if ln.startswith("|") and ("fdId" in ln or "sourceCdId" in ln):
            header = [c.strip().strip("`") for c in ln.strip("|").split("|")]
            j = i + 1
            # 跳过分隔行
            if j < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[j].strip()):
                j += 1
            while j < len(lines):
                row = lines[j].strip()
                if not row.startswith("|"):
                    break
                cells = [c.strip() for c in row.strip("|").split("|")]
                name = _pick(cells, header, COL_NAME)
                fd = _pick(cells, header, COL_FD).strip("`")
                ftype = _pick(cells, header, COL_TYPE)
                if name and fd and 8 <= len(fd) <= 40 and fd not in seen:
                    seen.add(fd)
                    out.append({
                        "action": "query",
                        "name_zh": name,
                        "name_en": name,
                        "fd_id": fd,
                        "fd_type": ftype if ftype in ("STRING", "DOUBLE", "DATE", "LONG", "INT", "ARRAY", "OBJECT") else "STRING",
                        "role": "维度",
                        "aggr": "",
                        "src": "数据源",
                        "key_stable": True,
                        "kind": "response",
                        "aliases": [],
                        "translate": "manual",
                        "confidence": "high",
                        "locked": False,
                        "deprecated": False,
                    })
                j += 1
            i = j
            continue
        i += 1
    return out


def translate_one(key, tr):
    whole = tr.get("whole") or {}
    root = tr.get("root") or {}
    if key in whole:
        return whole[key], 1, 1
    parts = [p for p in re.split(r"[\s_\-]+", re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", key)) if p]
    out, hit = [], 0
    for p in parts:
        low = p.lower()
        if low in whole:
            out.append(whole[low]); hit += 1
        elif low in root:
            out.append(root[low]); hit += 1
        elif re.fullmatch(r"\d+", p):
            out.append(p); hit += 1
        else:
            out.append(p)
    return "".join(out), hit, len(parts)




# ---------- 字段：直接读写 .db（迁移后无 JSON 中间件） ----------

def _db_conn(write=False):
    import sqlite3
    if not P.DB.exists():
        return None
    mode = "" if write else "?mode=ro"
    uri = f"file:{P.DB}{mode}" + ("&uri=true" if mode else "")
    try:
        con = sqlite3.connect(uri, uri=True, timeout=5) if uri else sqlite3.connect(str(P.DB), timeout=5)
    except Exception:
        con = sqlite3.connect(str(P.DB), timeout=5)
    con.row_factory = sqlite3.Row
    return con


def load_field_list():
    """从 .db 读字段，组装成 {docs: {doc: {fields: [...]}}}"""
    out = {"version": "1.0", "docs": {}}
    con = _db_conn()
    if con is None:
        return jload(FLD, out)
    try:
        for r in con.execute("SELECT * FROM fields ORDER BY doc,action,id"):
            d = dict(r)
            docs = out["docs"].setdefault(d["doc"], {"fields": [], "source": "db"})
            docs["fields"].append({
                "action": d["action"], "name_zh": d["name_zh"], "name_en": d["name_en"],
                "fd_id": d["fd_id"], "fd_type": d["fd_type"], "role": d["role"],
                "aggr": d["aggr"], "src": d["src"], "key_stable": bool(d["key_stable"]),
                "kind": d["kind"], "aliases": json.loads(d["aliases"] or "[]"),
                "translate": d["translate"], "confidence": d["confidence"],
                "locked": bool(d["locked"]), "deprecated": bool(d["deprecated"]),
                "search_text": d["search_text"],
            })
    finally:
        con.close()
    return out


def db_upsert_fields(doc_id, rows):
    """整篇替换该 doc 的字段（保留 locked 的人工译名）"""
    con = _db_conn(write=True)
    if con is None:
        return 0
    try:
        old = {}
        for r in con.execute("SELECT name_en,name_zh,aliases,translate,locked,confidence,dyn "
                             "FROM fields WHERE doc=?", (doc_id,)):
            old[r["name_en"]] = dict(r)
        con.execute("DELETE FROM fields WHERE doc=?", (doc_id,))
        n = 0
        def _as_list(v):
            """DB 里 aliases 是 JSON 文本；兼容被二次序列化的历史值。"""
            if isinstance(v, list):
                return list(v)
            if not v:
                return []
            s = str(v).strip()
            for _ in range(3):
                if not (s.startswith("[") or s.startswith('"')):
                    break
                try:
                    d = json.loads(s)
                except Exception:
                    break
                if isinstance(d, list):
                    return [str(x) for x in d]
                s = d if isinstance(d, str) else s
            return []

        for f in rows:
            prev = old.get(f.get("name_en"))
            if prev and prev["locked"]:
                _new = _as_list(f.get("aliases"))
                _old = _as_list(prev["aliases"])
                _merged = list(dict.fromkeys(_old + _new))
                f = {**f, "name_zh": prev["name_zh"], "aliases": _merged,
                     "translate": "manual", "locked": 1, "confidence": "high"}
            # dyn（动态翻译来源）只要历史有值就保留，不要求 locked
            if prev and prev.get("dyn"):
                f = {**f, "dyn": prev["dyn"]}
            con.execute(
                "INSERT INTO fields(doc,action,name_zh,name_en,fd_id,fd_type,role,aggr,src,"
                "key_stable,kind,aliases,translate,confidence,locked,deprecated,search_text,dyn) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (doc_id, f.get("action", "query"), f.get("name_zh", ""), f.get("name_en", ""),
                 f.get("fd_id", ""), f.get("fd_type", ""), f.get("role", ""), f.get("aggr", ""),
                 f.get("src", ""), int(bool(f.get("key_stable", True))), f.get("kind", "response"),
                 json.dumps(f.get("aliases") or [], ensure_ascii=False), f.get("translate", ""),
                 f.get("confidence", ""), int(bool(f.get("locked"))), int(bool(f.get("deprecated"))),
                 f.get("search_text", ""), f.get("dyn")))
            n += 1
        # 同步 cards.nfield
        con.execute("UPDATE cards SET nfield=(SELECT count(*) FROM fields WHERE doc=? AND action=cards.action "
                    "AND deprecated=0) WHERE doc=?", (doc_id, doc_id))
        con.commit()
        return n
    finally:
        con.close()


def save_field_list(obj):
    """兼容：写 .db（逐 doc 替换）"""
    n = 0
    for doc, d in (obj.get("docs") or {}).items():
        n += db_upsert_fields(doc, d.get("fields") or [])
    return n






def resolve_doc_path(arg):
    """兼容：绝对路径 / 技能根相对 / 工作区相对 / 仅文件名"""
    s = str(arg).replace("\\", "/")
    cands = [Path(arg), ROOT / s, REFS / s, ROOT.parent / s]
    for c in cands:
        if c.exists() and c.is_file():
            return c
    name = Path(s).name
    for c in REFS.rglob(name):
        return c
    return None


# ---------- BI 卡片配置抓取（--from-bi） ----------

def _executor_of(md_path):
    """references/<板块>/<文档>.md → scripts/<板块>/<文档>执行器.py"""
    rel = md_path.relative_to(REFS)
    return ROOT / "scripts" / rel.parent / (md_path.stem + "执行器.py")


def _exec_get(exe, path, out_file, timeout=40):
    """用执行器发 GET（复用其鉴权/UA/错误处理，避免重复实现请求头）

    --out 落盘的是 {status, content_type, bytes, json}，这里取其中的 json 正文。
    """
    try:
        subprocess.run([sys.executable, str(exe), "--method", "GET", "--path", path,
                        "--no-auto-login", "--timeout", str(timeout),
                        "--out", str(out_file)],
                       capture_output=True, timeout=timeout + 40)
        d = json.loads(Path(out_file).read_text(encoding="utf-8"))
        body = d.get("json") if isinstance(d, dict) and "json" in d else d
        if isinstance(body, dict) and body.get("result") == "fail":
            return None, "BI_FAIL:" + str(body.get("error", {}).get("message"))[:40]
        return body, ""
    except Exception as e:
        return None, type(e).__name__ + ":" + str(e)[:60]


def _fields_of_card(cd, cfg):
    """从卡片配置解析维度/指标：response.content.meta.chartMain.zoneData"""
    body = cfg.get("response") or cfg.get("content") or {}
    content = body.get("content") or {}
    z = ((content.get("meta") or {}).get("chartMain") or {}).get("zoneData") or {}
    out, seen = [], set()
    for slot in ("row", "column", "metric"):
        for f in (z.get(slot) or []):
            fd = (f.get("fdId") or "").strip()
            if not fd or fd in seen:
                continue
            seen.add(fd)
            mt = (f.get("metaType") or "").upper()
            role = "指标" if mt == "METRIC" else ("维度" if mt == "DIM" else ("指标" if slot == "metric" else "维度"))
            nm = re.sub(r"\s+", " ", str(f.get("name") or fd)).strip()
            out.append({
                "action": cd, "name_zh": nm, "name_en": nm, "fd_id": fd,
                "fd_type": f.get("fdType") or "STRING", "role": role,
                "aggr": f.get("aggrType") or "", "src": "卡片计算",
                "key_stable": True, "kind": "response", "aliases": [],
                "translate": "manual", "confidence": "high",
                "locked": False, "deprecated": False,
            })
    return out


def _extract_cdids(md_text):
    """只认明确标注 cdId 的，避免把 fdId/dsId 混进来"""
    ids = set()
    for m in re.finditer(r'"cdId"\s*:\s*"([a-z][0-9a-f]{20,23})"', md_text):
        ids.add(m.group(1))
    for line in md_text.splitlines():
        if line.strip().startswith("|") and "cdId" in line:
            for c in line.strip().strip("|").split("|"):
                c = c.strip().strip("`")
                if re.fullmatch(r"[a-z][0-9a-f]{20,23}", c):
                    ids.add(c)
    return sorted(ids)


def cmd_from_bi(doc_arg, page_id=None, dry=False):
    """从观远 BI 卡片配置抓字段 → 合并进 .db（文档筛选表优先）

    请求全部经该文档的执行器发出，鉴权/UA/错误处理复用核心，不重复实现。
    """
    md = resolve_doc_path(doc_arg)
    if md is None:
        return out_err("FILE_NOT_FOUND", "找不到文档: " + str(doc_arg))
    exe = _executor_of(md)
    if not exe.exists():
        return out_err("EXECUTOR_MISSING", "缺少执行器: " + str(exe.relative_to(ROOT)))
    did = doc_id_of(md)
    text = md.read_text(encoding="utf-8", errors="ignore")

    _acts = list((d.get('actions') or {}).keys()) if isinstance(d, dict) else []
    base = (extract_fields_zh_en(text, _acts)
            or extract_fields_generic(text) or extract_fields_bi(text)
            or extract_fields_rest(text))
    by_fd = {f["fd_id"]: f for f in base if f.get("fd_id")}

    import tempfile
    tmpdir = Path(tempfile.mkdtemp(prefix="bi_cards_"))
    failed, cdids = [], []

    # 页面优先：一次拿该页全部卡片
    if page_id:
        page, err = _exec_get(exe, "/api/page/" + page_id, tmpdir / "page.json")
        if err:
            failed.append({"page": page_id, "err": err})
        else:
            body = (page or {}).get("response") or (page or {}).get("content") or {}
            cdids = [c["cdId"] for c in (body.get("cards") or []) if c.get("cdId")]
    if not cdids:
        cdids = _extract_cdids(text)
    if not cdids:
        return out_err("NO_CDID_FOUND", "文档里没有明确的 cdId，且 --page 无效", doc=did)

    added, merged = 0, []
    for i, cd in enumerate(cdids):
        cfg, err = _exec_get(exe, "/api/card/" + cd, tmpdir / ("c%d.json" % i))
        if err or not cfg:
            failed.append({"cd": cd, "err": err})
            continue
        for f in _fields_of_card(cd, cfg):
            if f["fd_id"] in by_fd:
                prev = by_fd[f["fd_id"]]
                prev.setdefault("cards", []).append(cd)
                if prev not in merged:
                    merged.append(prev)
            else:
                f["cards"] = [cd]
                merged.append(f)
                by_fd[f["fd_id"]] = f
                added += 1
    in_merged = {f.get("fd_id") for f in merged}
    for fd, f in by_fd.items():
        if fd not in in_merged:
            merged.append(f)

    import shutil as _sh
    _sh.rmtree(tmpdir, ignore_errors=True)

    if dry:
        return out({"ok": True, "doc": did, "dry_run": True, "cdids": len(cdids),
                    "from_doc": len(base), "from_bi_added": added,
                    "total": len(merged), "failed": failed[:5]})

    n = db_upsert_fields(did, merged)
    return out({"ok": True, "doc": did, "cdids": len(cdids), "from_doc": len(base),
                "from_bi_added": added, "written": n, "failed": failed[:5]})


def cmd_extract_fields(md_rel, tr, fl):
    md = resolve_doc_path(md_rel)
    if md is None:
        print(json.dumps({"ok": False, "error": "FILE_NOT_FOUND", "arg": str(md_rel)}, ensure_ascii=False))
        return 2
    text = md.read_text(encoding="utf-8", errors="ignore")
    did = doc_id_of(md)
    # 分册（_查询_/_字段_/…）归一：合并同板块全部分册 + 主文档，doc_id 归主文档
    _SUB = ("_查询_", "_字段_", "_导出_", "_商品修改_", "_生命周期_",
            "_查询与导出_", "_业务操作_")
    _stem = md.stem
    if any(k in _stem for k in _SUB):
        _parts = _stem.split("_")
        _suf = _parts[-1]
        _pre = "_".join(_parts[:-2]) if len(_parts) >= 3 else _stem
        _texts = []
        _main = md.parent / f"{_pre}_{_suf}.md"
        if _main.exists():
            _texts.append(_main.read_text(encoding="utf-8", errors="ignore"))
        for _sub in sorted(md.parent.glob(f"{_pre}_*{_suf}.md")):
            _texts.append(_sub.read_text(encoding="utf-8", errors="ignore"))
        if _texts:
            text = "\n".join(_texts)
            did = f"d_{_pre}_{_suf}"
            # 分册自身没有执行器，改用主文档推导
            _exe = _executor_of(_main if _main.exists() else md)
        else:
            _exe = _executor_of(md)
    else:
        _exe = _executor_of(md)
    _acts = []
    if _exe is not None:
        try:
            _src = actions_from_source(_exe)
            _acts = (list(_src.keys()) if isinstance(_src, dict)
                     else [a.get("name") for a in _src if isinstance(a, dict)])
        except Exception:
            _acts = []
    zh_en = extract_fields_zh_en(text, _acts)
    bi = extract_fields_bi(text)
    gen = extract_fields_generic(text)
    rows = zh_en or bi or gen or extract_fields_rest(text)

    # dyn 清单表 → 挂到对应字段（表里有但字段列表没有的，补一条）
    _apaths = {}
    if _exe is not None:
        try:
            _raw = actions_from_source(_exe)
            _it = (_raw.items() if isinstance(_raw, dict)
                   else [(a.get("name"), a) for a in _raw if isinstance(a, dict)])
            _apaths = {str(k): (v.get("path") or "") for k, v in _it if isinstance(v, dict)}
        except Exception:
            _apaths = {}
    _dyn = extract_dyn_table(text, _apaths)
    if _dyn:
        _bykey = {f["name_en"]: f for f in rows}
        for _nm, _dv in _dyn.items():
            _note = _dv.pop("_note", "") or ""
            # api_field 用 pattern 作显示名（中文名本身是动态的）
            _zh = (_dv.get("pattern", "") if _dv.get("kind") == "api_field"
                   else re.sub(r"[（(].*?[）)]", "", _note).strip())
            _js = json.dumps(_dv, ensure_ascii=False)
            if _nm in _bykey:
                _bykey[_nm]["dyn"] = _js
                if not _bykey[_nm].get("name_zh") and _zh:
                    _bykey[_nm]["name_zh"] = _zh
                    _bykey[_nm]["confidence"] = "high"
                    _bykey[_nm]["locked"] = True
                    _bykey[_nm]["translate"] = "manual"
            else:
                _nf = _mk_field(_nm, "response", _zh)
                _nf["dyn"] = _js
                rows.append(_nf)
    if not rows:
        print(json.dumps({"ok": False, "error": "NO_FIELDS_FOUND", "doc": did,
                          "hint": "该文档没有 §5.0 表格或 `a/b/c` key 列表"}, ensure_ascii=False))
        return 3
    # 只有「纯英文 key 列表」才走词根翻译；表格类提取已带中文名，不再覆盖
    if not (zh_en or bi or gen):
        for f in rows:
            zh, hit, tot = translate_one(f["name_en"], tr)
            f["name_zh"] = zh
            f["confidence"] = "high" if hit == tot else "low"
    # 直接写 .db（db_upsert_fields 内部已保留 locked 的人工译名）
    n_written = db_upsert_fields(did, rows)
    low = sum(1 for f in rows if f.get("confidence") == "low")
    print(json.dumps({"ok": True, "doc": did, "fields": n_written,
                      "low_confidence": low, "written": "db"}, ensure_ascii=False))
    return 0


def cmd_retranslate(tr, fl):
    con = _db_conn(write=True)
    if con is None:
        return out_err("DB_MISSING", "先 初始化.py --restore")
    n = 0
    rows = con.execute("SELECT id,name_en FROM fields WHERE locked=0 AND translate='auto' "
                       "AND key_stable=0 AND deprecated=0").fetchall()
    for r in rows:
        zh, hit, tot = translate_one(r["name_en"], tr)
        con.execute("UPDATE fields SET name_zh=?, confidence=? WHERE id=?",
                    (zh, "high" if hit == tot else "low", r["id"]))
        n += 1
    con.commit(); con.close()
    print(json.dumps({"ok": True, "retranslated": n}, ensure_ascii=False))
    return 0


def cmd_rename_field(spec, doc_hint, fl):
    if "=" not in spec:
        print(json.dumps({"ok": False, "error": "BAD_SET", "hint": "格式 key=中文"}, ensure_ascii=False))
        return 2
    key, zh = spec.split("=", 1)
    con = _db_conn(write=True)
    if con is None:
        return out_err("DB_MISSING", "先 初始化.py --restore")
    sql = "SELECT id,name_zh,aliases FROM fields WHERE (name_en=? OR fd_id=?)"
    args = [key, key]
    if doc_hint:
        sql += " AND doc LIKE ?"
        args.append(f"%{doc_hint}%")
    hits = 0
    for r in con.execute(sql, args).fetchall():
        aliases = json.loads(r["aliases"] or "[]")
        old = r["name_zh"] or ""
        if old and old != zh and old not in aliases:
            aliases = (aliases + [old])[:8]
        con.execute("UPDATE fields SET name_zh=?, aliases=?, translate='manual', locked=1, "
                    "confidence='high' WHERE id=?",
                    (zh, json.dumps(aliases, ensure_ascii=False), r["id"]))
        hits += 1
    con.commit(); con.close()
    print(json.dumps({"ok": hits > 0, "renamed": hits, "key": key, "name_zh": zh}, ensure_ascii=False))
    return 0 if hits else 3


# ---------- 组装索引源 ----------

def _load_dyn_map():
    """从 DB 读 (doc, name_en) -> dyn 映射，用于 build 时回填。"""
    con = _db_conn(write=False)
    if con is None:
        return {}
    try:
        cols = {r[1] for r in con.execute("PRAGMA table_info(fields)")}
        if "dyn" not in cols:
            return {}
        return {(r["doc"], r["name_en"]): r["dyn"]
                for r in con.execute("SELECT doc,name_en,dyn FROM fields "
                                     "WHERE dyn IS NOT NULL AND dyn!=''")}
    except Exception:
        return {}
    finally:
        con.close()


def build_index(only_doc=None, write=True):
    _DYN_MAP = _load_dyn_map()
    words = load_words_from_db() or jload(WORDS, {})
    tr = jload(TRANS, {})
    fl = load_field_list()
    docs = scan_docs(words)
    if only_doc:
        keep = [d for d in docs
                if d["id"] == only_doc or d["name"] == only_doc or only_doc in d["name"] or only_doc in d["id"]]
        if not keep:
            print(json.dumps({"ok": False, "error": "DOC_NOT_FOUND", "arg": only_doc}, ensure_ascii=False))
            return None, 2
        docs = keep
    cards, fields = [], []
    warnings = []
    for d in docs:
        exe_path = ROOT / d["exe"]
        acts = scan_executor_actions(exe_path)
        if not acts:
            warnings.append(f"{d['id']}: 执行器 --list-actions 无返回")
        # cards
        fld_doc = (fl.get("docs") or {}).get(d["id"]) or {}
        per_action = {}
        for f in fld_doc.get("fields", []):
            if f.get("deprecated"):
                continue
            per_action.setdefault(f.get("action") or "query", []).append(f)
        card_names = parse_card_names((ROOT / d["md"]).read_text(encoding="utf-8", errors="ignore"))
        for act in acts:
            fs = per_action.get(act, [])
            cname = acts[act].get("name") or card_names.get(act) or act
            cards.append({
                "doc": d["id"], "action": act,
                "name": cname,
                "group": "", "cd_id": acts[act].get("cdId", "") or acts[act].get("cd_id", ""),
                "nfield": len(fs),
                "search_text": f"{cname} {act} {d['name']} {d['board']}",
            })
        # fields
        for f in fld_doc.get("fields", []):
            if f.get("deprecated"):
                continue
            if not f.get("dyn"):
                f["dyn"] = _DYN_MAP.get((d["id"], f.get("name_en") or f.get("fd_id")))
            fields.append({
                "doc": d["id"], "action": f.get("action") or "query",
                "name_zh": f.get("name_zh") or f.get("name_en") or "",
            "dyn": f.get("dyn"),
                "name_en": f.get("name_en") or f.get("fd_id") or "",
                "fd_id": f.get("fd_id") or "—",
                "fd_type": f.get("fd_type") or "—",
                "role": f.get("role") or "—",
                "aggr": f.get("aggr") or "",
                "src": f.get("src") or "数据源",
                "key_stable": bool(f.get("key_stable", True)),
                "kind": f.get("kind") or "response",
                "aliases": f.get("aliases") or [],
                "translate": f.get("translate") or "manual",
                "confidence": f.get("confidence") or "high",
                "locked": bool(f.get("locked")),
                "deprecated": bool(f.get("deprecated")),
                "search_text": " ".join([f.get("name_zh") or "", f.get("name_en") or "",
                                         " ".join(f.get("aliases") or []), d["name"], d["board"]]),
            })
    systems = []
    used = {d["system"] for d in docs}
    for key in sorted(used):
        lg = AUTH / f"{key}_0登录器.py"
        systems.append({"id": key, "name": SYS_NAMES.get(key, key.upper()),
                        "login": (lg.relative_to(ROOT).as_posix() if lg.exists() else f"auth/{key}_0登录器.py"),
                        "base": SYS_BASE.get(key, ""),
                        "auth_note": ""})
    idx = {
        "schema": SCHEMA, "format": FORMAT,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
        "generated_from": "references/**/*.md + scripts/**/*执行器.py + 索引.db(fields)",
        "counts": {"systems": len(systems), "docs": len(docs),
                   "cards": len(cards), "fields": len(fields)},
        "systems": systems, "docs": docs, "cards": cards, "fields": fields,
    }
    if write:
        P.BACKUP.mkdir(parents=True, exist_ok=True)
        if IDX.exists():
            shutil.copy(IDX, BACKUP / f"索引源-{time.strftime('%Y%m%d-%H%M%S')}.json")
            for old in sorted(BACKUP.glob("索引源-*.json"))[:-3]:
                old.unlink()
        # words 是长期资产：一并写进 JSON，确保 .db 被删也能恢复
        try:
            import sqlite3 as _sq
            _wc = _sq.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
            idx["words"] = [list(r) for r in _wc.execute("SELECT kind,k,v FROM words").fetchall()]
            _wc.close()
        except Exception:
            idx.setdefault("words", [])
        jdump(IDX, idx)
    if warnings:
        print(json.dumps({"warnings": warnings[:5]}, ensure_ascii=False))
    return idx, 0


def cmd_check():
    if not IDX.exists():
        print(json.dumps({"ok": False, "error": "INDEX_MISSING",
                          "hint": "先跑 建索引.py"}, ensure_ascii=False))
        return 2
    old = jload(IDX, {})
    new, _ = build_index(write=False)
    if not new:
        return 2
    old_docs = {d["id"]: d for d in old.get("docs", [])}
    new_docs = {d["id"]: d for d in new.get("docs", [])}
    changed = [i for i in new_docs if i in old_docs and
               (new_docs[i]["doc_hash"] != old_docs[i]["doc_hash"] or
                new_docs[i]["exe_hash"] != old_docs[i]["exe_hash"])]
    added = [i for i in new_docs if i not in old_docs]
    removed = [i for i in old_docs if i not in new_docs]
    mismatch = []
    for i in new_docs:
        if i in old_docs:
            oa = {c["action"] for c in old.get("cards", []) if c["doc"] == i}
            na = {c["action"] for c in new.get("cards", []) if c["doc"] == i}
            if oa != na:
                mismatch.append({"doc": i, "only_in_executor": sorted(na - oa),
                                 "only_in_index": sorted(oa - na)})
    stale = bool(changed or added or removed or mismatch)
    print(json.dumps({"ok": True, "stale": stale, "changed": changed[:10],
                      "added": added[:10], "removed": removed[:10],
                      "action_mismatch": mismatch[:5],
                      "counts": new["counts"]}, ensure_ascii=False))
    return 0


def cmd_diff():
    if not IDX.exists():
        print(json.dumps({"ok": False, "error": "INDEX_MISSING"}, ensure_ascii=False))
        return 2
    old = jload(IDX, {})
    new, _ = build_index(write=False)
    def cnt(i, k):
        return len(i.get(k) or [])
    print(json.dumps({
        "ok": True,
        "systems": {"before": cnt(old, "systems"), "after": cnt(new, "systems")},
        "docs": {"before": cnt(old, "docs"), "after": cnt(new, "docs")},
        "cards": {"before": cnt(old, "cards"), "after": cnt(new, "cards")},
        "fields": {"before": cnt(old, "fields"), "after": cnt(new, "fields")},
        "field_delta": cnt(new, "fields") - cnt(old, "fields"),
    }, ensure_ascii=False))
    return 0


def cmd_prune(yes):
    old = jload(IDX, {})
    new, _ = build_index(write=False)
    if not new:
        return 2
    new_ids = {d["id"] for d in new.get("docs", [])}
    orphans = [d["id"] for d in old.get("docs", []) if d["id"] not in new_ids]
    fl = load_field_list()
    orphan_fields = [k for k in (fl.get("docs") or {}) if k not in new_ids]
    print(json.dumps({"ok": True, "dry_run": not yes,
                      "orphan_docs": orphans, "orphan_fields": orphan_fields}, ensure_ascii=False))
    if yes and (orphans or orphan_fields):
        for k in orphan_fields:
            fl["docs"].pop(k, None)
        save_field_list(fl)
        build_index(write=True)
        print(json.dumps({"pruned": True, "docs": len(orphans), "fields": len(orphan_fields)},
                         ensure_ascii=False))
    return 0


def cmd_rename(old, new):
    fl = load_field_list()
    if old in (fl.get("docs") or {}):
        fl["docs"][new] = fl["docs"].pop(old)
        save_field_list(fl)
        print(json.dumps({"ok": True, "renamed": f"{old} → {new}",
                          "hint": "记得改 SKILL 全景表与其他文档引用"}, ensure_ascii=False))
        return 0
    print(json.dumps({"ok": False, "error": "DOC_NOT_FOUND", "arg": old}, ensure_ascii=False))
    return 3



def build_id_types(con):
    """标识符字典：system+doc+name+kind 四列联合唯一；整行相同才去重，其余统统新增。

    数据来源（全部从已建好的表读，零外部依赖）：
      fields  → response_field
      执行器  → request_param / auth_token / card_id
      cards   → card_id（若有 cd_id）
    """
    import re as _re
    idp = _re.compile(r"^[a-zA-Z][\w]*(Id|ID|Key|Token|slug|Flag)$")
    auth = {"cmsToken", "uIdToken", "uIdToken.sig", "ysbang_adminToken",
            "ysbang_adminremember", "PHPSESSID", "rcfp", "token", "token_sy", "token_hp"}
    docmap = {r[0]: r[1] for r in con.execute("SELECT id, system FROM docs")}
    rows = set()
    # A. 响应字段
    for doc, en, zh in con.execute("SELECT doc, name_en, name_zh FROM fields"):
        en = str(en or "")
        if en and idp.match(en) and doc in docmap:
            rows.add((docmap[doc], doc, en, "response_field", str(zh or "")))
    # B. 执行器 defaults + path 里的 cdId
    for exe in sorted((Y / "scripts").rglob("*执行器.py")):
        stem = exe.stem.replace("执行器", "")
        docid = next((d for d in docmap if d.endswith(stem)), None)
        if not docid:
            continue
        try:
            acts = json.loads(subprocess.run([sys.executable, str(exe), "--list-actions"],
                                             capture_output=True, timeout=60).stdout.decode("utf-8")).get("actions", {})
        except Exception:
            continue
        for act in acts.values():
            for pn in (act.get("defaults") or {}):
                if idp.match(str(pn)):
                    k = "auth_token" if pn in auth else "request_param"
                    rows.add((docmap[docid], docid, str(pn), k, ""))
            m = _re.search(r"/api/card/([A-Za-z0-9]+)/data", str(act.get("path", "")))
            if m:
                rows.add((docmap[docid], docid, "cdId", "card_id", m.group(1)))
    # C. cards.cd_id（若已填）
    for doc, cd in con.execute("SELECT doc, cd_id FROM cards WHERE cd_id IS NOT NULL AND cd_id!=''"):
        if doc in docmap:
            rows.add((docmap[doc], doc, "cdId", "card_id", str(cd)))
    con.executemany(
        "INSERT OR IGNORE INTO id_types(system,doc,name,kind,meaning,example) VALUES(?,?,?,?,?,?)",
        [(a, b, c, d, e, "") for a, b, c, d, e in rows])
    con.commit()
    return len(rows)



def main(argv=None):
    ap = argparse.ArgumentParser(description="建立索引源")
    ap.add_argument("--doc", help="只重建某份（id/名称/子串）")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--prune", action="store_true")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--extract-fields", metavar="MD")
    ap.add_argument("--from-bi", metavar="DOCID")
    ap.add_argument("--page", metavar="PAGEID")
    ap.add_argument("--retranslate", action="store_true")
    ap.add_argument("--rename-field", metavar="KEY=中文")
    ap.add_argument("--rename", nargs=2, metavar=("OLD", "NEW"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)

    if a.check:
        return cmd_check()
    if a.diff:
        return cmd_diff()
    if a.prune:
        return cmd_prune(a.yes)
    if a.extract_fields:
        return cmd_extract_fields(a.extract_fields, jload(TRANS, {}), load_field_list())
    if a.from_bi:
        return cmd_from_bi(a.from_bi, a.page, a.dry_run)
    if a.retranslate:
        return cmd_retranslate(jload(TRANS, {}), load_field_list())
    if a.rename_field:
        return cmd_rename_field(a.rename_field, a.doc, load_field_list())
    if a.rename:
        return cmd_rename(a.rename[0], a.rename[1])

    idx, rc = build_index(only_doc=a.doc, write=not a.dry_run)
    if idx is None:
        return rc
    if a.dry_run:
        print(json.dumps({"ok": True, "dry_run": True, "counts": idx["counts"]}, ensure_ascii=False))
        return 0
    print(json.dumps({"ok": True, "written": str(IDX),
                      "bytes": IDX.stat().st_size, **idx["counts"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())