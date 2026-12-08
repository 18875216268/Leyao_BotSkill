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
  python task/数据查询/查询引擎/建索引.py --rename-field <key>=<中文> --doc <docId>
  python task/数据查询/查询引擎/建索引.py --rename <旧docId> <新docId>
"""
import argparse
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
    """v2.0：从新库 alias/stopword 反推词表（供 索引源.json 持久化，避免全量重建丢词表）。

    新库里：
      - doc keyword 别名   → alias(type='keyword', target_type='doc')  → doc_keywords
      - field synonym      → alias(type='synonym', target_type='concept') → field_alias（按规范名聚合）
      - expand synonym     → alias(type='synonym', target_type='term') → query_expand
      - stopword 表         → stopwords
    whole/root 由 重构建库.py 从 concept/alias 重建，不需在此反推。
    """
    try:
        import sqlite3
        if not P.DB.exists():
            return {}
        con = sqlite3.connect(f"file:{P.DB}?mode=ro", uri=True, timeout=3)
        out = {"doc_keywords": {}, "field_alias": {}, "query_expand": {},
               "stopwords": [], "whole": {}, "root": {}}
        # whole/root 词表：alias(type=whole/root, target_type=term) → {词根: 中文}
        for typ, txt, tid in con.execute(
                "SELECT type, text, target_id FROM alias "
                "WHERE type IN ('whole','root') AND target_type='term'"):
            out["whole" if typ == "whole" else "root"][txt] = tid
        # doc keywords：按 md 路径 stem 聚合（parse_keywords 用 stem 索引；
        # 不能正则去 d_——子分类文档 id 与 stem 不等，如 d_scm_scmyqs_main 的 stem 是 scmyqs_main）
        try:
            stem_by_id = {r[0]: Path(r[1]).stem for r in con.execute("SELECT id, md FROM doc")}
        except Exception:
            stem_by_id = {}
        for tid, txt in con.execute(
                "SELECT target_id, text FROM alias WHERE type='keyword' AND target_type='doc'"):
            stem = stem_by_id.get(tid, "")
            if not stem:   # 空 target 或陈旧 id：跳过，不造空键桶
                continue
            out["doc_keywords"].setdefault(stem, []).append(txt)
        # field alias：按 concept 规范名聚合其 synonym
        for cname, txt in con.execute(
                "SELECT co.canonical_name, a.text FROM alias a "
                "JOIN concept co ON co.id=a.target_id "
                "WHERE a.type='synonym' AND a.target_type='concept' AND a.text!=co.canonical_name"):
            out["field_alias"].setdefault(cname, []).append(txt)
        # expand：target_type='term' 的 synonym，按 target_id 聚合
        for tid, txt in con.execute(
                "SELECT target_id, text FROM alias WHERE type='synonym' AND target_type='term'"):
            out["query_expand"].setdefault(tid, []).append(txt)
        out["stopwords"] = [r[0] for r in con.execute("SELECT word FROM stopword")]
        con.close()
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
    """读执行器 ACTIONS（返回 actions, healthy）。

    AST 读到显式 ACTIONS（含空 dict）即视为合法：索引型执行器本就不提供 action。
    只有 AST 无法解析且 --list-actions 也未正常返回时，才判为读取失败。
    """
    try:
        acts = actions_from_source(exe_path)
        if isinstance(acts, dict):
            return acts, True
    except Exception:
        pass
    try:
        r = subprocess.run([sys.executable, str(exe_path), "--list-actions"],
                           capture_output=True, timeout=60)
        j = json.loads(r.stdout.decode("utf-8", "replace"))
        if r.returncode == 0 and j.get("ok") is True:
            return j.get("actions") or {}, True
        return {}, False
    except Exception:
        return {}, False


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
    """v2.0：从新库 field JOIN concept 读人工字段清单，组装成 {docs:{doc:{fields:[...]}}}。
    name_zh 由 field_concept→concept.canonical_name 解析（manual 优先）。"""
    out = {"version": "2.0", "docs": {}}
    con = _db_conn()
    if con is None:
        return jload(FLD, out)
    try:
        for r in con.execute(
                "SELECT f.doc, f.action, f.name_en, f.fd_id, f.fd_type, f.role, f.aggr, f.src, "
                "f.key_stable, f.kind, f.confidence, f.locked, f.deprecated, "
                "(SELECT co.canonical_name FROM field_concept fc JOIN concept co ON co.id=fc.concept_id "
                " WHERE fc.field_id=f.id ORDER BY CASE fc.mapping_type WHEN 'manual' THEN 0 ELSE 1 END "
                " LIMIT 1) AS name_zh, "
                "(SELECT fc.mapping_type FROM field_concept fc WHERE fc.field_id=f.id "
                " ORDER BY CASE fc.mapping_type WHEN 'manual' THEN 0 ELSE 1 END LIMIT 1) AS translate "
                "FROM field f ORDER BY f.doc, f.action, f.id"):
            d = dict(r)
            docs = out["docs"].setdefault(d["doc"], {"fields": [], "source": "db"})
            docs["fields"].append({
                "action": d["action"], "name_zh": d["name_zh"] or "", "name_en": d["name_en"],
                "fd_id": d["fd_id"], "fd_type": d["fd_type"], "role": d["role"],
                "aggr": d["aggr"], "src": d["src"], "key_stable": bool(d["key_stable"]),
                "kind": d["kind"], "aliases": [],
                "translate": d["translate"] or "auto", "confidence": d["confidence"],
                "locked": bool(d["locked"]), "deprecated": bool(d["deprecated"]),
            })
    finally:
        con.close()
    return out


def db_upsert_fields(doc_id, rows):
    """v2.0：整篇替换该 doc 的 field，中文名/别名写入 concept + alias（保留 locked 人工译名）。"""
    con = _db_conn(write=True)
    if con is None:
        return 0
    try:
        # 旧字段的人工译名（经 concept）与 dynamic_spec
        old = {}
        for r in con.execute(
                "SELECT f.id, f.name_en, f.dynamic_spec, "
                "(SELECT co.canonical_name FROM field_concept fc JOIN concept co ON co.id=fc.concept_id "
                " WHERE fc.field_id=f.id ORDER BY CASE fc.mapping_type WHEN 'manual' THEN 0 ELSE 1 END "
                " LIMIT 1) AS zh, "
                "(SELECT fc.locked FROM field_concept fc WHERE fc.field_id=f.id "
                " ORDER BY CASE fc.mapping_type WHEN 'manual' THEN 0 ELSE 1 END LIMIT 1) AS locked "
                "FROM field f WHERE f.doc=?", (doc_id,)):
            old[r["name_en"]] = dict(r)
        # 级联删除 field_concept（field 有 ON DELETE CASCADE，但显式删更稳）
        con.execute("DELETE FROM field_concept WHERE field_id IN (SELECT id FROM field WHERE doc=?)",
                    (doc_id,))
        con.execute("DELETE FROM field WHERE doc=?", (doc_id,))
        n = 0
        next_cid = [int((con.execute(
            "SELECT max(id) FROM concept").fetchone()[0] or "c_0000").replace("c_", "")) + 1]

        def concept_for(zh, en):
            manual = bool(zh and zh != en)
            canonical = zh if manual else (en or zh)
            key = re.sub(r"[\s\u3000]+", "", str(canonical or "")).lower() or "__empty__"
            row = con.execute("SELECT id FROM concept WHERE "
                              "lower(replace(replace(canonical_name,' ',''),'　',''))=?", (key,)).fetchone()
            if row:
                return row[0]
            cid = "c_%04d" % next_cid[0]
            next_cid[0] += 1
            con.execute("INSERT INTO concept(id,canonical_name,definition,formula,domain,status) "
                        "VALUES(?,?,?,?,?,?)", (cid, canonical, "", "", "", "active"))
            con.execute("INSERT INTO alias(text,type,locale,target_type,target_id) "
                        "VALUES(?,'canonical','zh','concept',?)", (canonical, cid))
            return cid

        for f in rows:
            key_en = f.get("name_en", "")
            prev = old.get(key_en)
            zh = f.get("name_zh", "")
            locked = bool(f.get("locked"))
            if prev and prev.get("locked"):
                zh = prev["zh"] or zh
                locked = True
            en = key_en or f.get("fd_id", "")
            cid = concept_for(zh, en)
            cur = con.execute(
                "INSERT INTO field(doc,action,name_en,fd_id,fd_type,role,aggr,src,kind,"
                "key_stable,deprecated,confidence,locked,dynamic_spec) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (doc_id, f.get("action", "query"), key_en, f.get("fd_id", ""),
                 f.get("fd_type", ""), f.get("role", ""), f.get("aggr", ""), f.get("src", ""),
                 f.get("kind", "response"), int(bool(f.get("key_stable", True))),
                 int(bool(f.get("deprecated", False))), f.get("confidence", ""),
                 int(locked), (f.get("dyn") or (prev or {}).get("dynamic_spec"))))
            fid = cur.lastrowid
            con.execute(
                "INSERT OR IGNORE INTO field_concept(field_id,concept_id,mapping_type,confidence,locked) "
                "VALUES(?,?,?,?,?)",
                (fid, cid, "manual" if zh and zh != en else "auto", f.get("confidence", ""), int(locked)))
            for a in (f.get("aliases") or []):
                con.execute("INSERT OR IGNORE INTO alias(text,type,locale,target_type,target_id) "
                            "VALUES(?,'synonym','zh','concept',?)", (a, cid))
            n += 1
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


def _executor_of(md_path):
    """契约文档 → 对应执行器路径（references/<板块>/<文档>.md → scripts/<板块>/<文档>执行器.py）。
    通用映射，供 --extract-fields 从源码读 action。"""
    rel = md_path.relative_to(REFS)
    return ROOT / "scripts" / rel.parent / (md_path.stem + "执行器.py")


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



def cmd_rename_field(spec, doc_hint, fl):
    """v2.0：改 concept.canonical_name（manual 锁定），旧名转 alias.synonym。"""
    if "=" not in spec:
        print(json.dumps({"ok": False, "error": "BAD_SET", "hint": "格式 key=中文"}, ensure_ascii=False))
        return 2
    key, zh = spec.split("=", 1)
    con = _db_conn(write=True)
    if con is None:
        return out_err("DB_MISSING", "先 初始化.py --restore")
    sql = ("SELECT fc.concept_id, co.canonical_name FROM field_concept fc "
           "JOIN field f ON f.id=fc.field_id JOIN concept co ON co.id=fc.concept_id "
           "WHERE (f.name_en=? OR f.fd_id=?) AND fc.mapping_type='manual'")
    args = [key, key]
    if doc_hint:
        sql += " AND f.doc LIKE ?"
        args.append(f"%{doc_hint}%")
    seen, hits = set(), 0
    for r in con.execute(sql, args).fetchall():
        cid, old = r["concept_id"], r["canonical_name"] or ""
        if cid in seen:
            continue
        seen.add(cid)
        if old and old != zh:
            con.execute("INSERT OR IGNORE INTO alias(text,type,locale,target_type,target_id) "
                        "VALUES(?,'synonym','zh','concept',?)", (old, cid))
        con.execute("UPDATE concept SET canonical_name=? WHERE id=?", (zh, cid))
        con.execute("UPDATE field_concept SET locked=1 WHERE concept_id=?", (cid,))
        hits += 1
    con.commit(); con.close()
    print(json.dumps({"ok": hits > 0, "renamed": hits, "key": key, "canonical_name": zh}, ensure_ascii=False))
    return 0 if hits else 3


# ---------- 组装索引源 ----------

def _load_dyn_map():
    """v2.0：从新库 field.dynamic_spec 读 (doc, name_en) -> dyn 映射，用于 build 回填。"""
    con = _db_conn(write=False)
    if con is None:
        return {}
    try:
        return {(r["doc"], r["name_en"]): r["dynamic_spec"]
                for r in con.execute("SELECT doc,name_en,dynamic_spec FROM field "
                                     "WHERE dynamic_spec IS NOT NULL AND dynamic_spec!=''")}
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
        acts, acts_ok = scan_executor_actions(exe_path)
        if not acts_ok:
            warnings.append(f"{d['id']}: 执行器 ACTIONS 读取失败")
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
        "generated_from": "references/**/*.md + scripts/**/*执行器.py + 索引.db(alias/concept)",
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
        # words 是长期资产：从新库 alias/stopword 反推的词表字典 → six-kind 数组
        # 格式与 重构建库.py 期望的 [kind,k,v] 一致，确保全量重建不丢词表
        wl = []
        for doc_stem, arr in (words.get("doc_keywords") or {}).items():
            wl.append(["doc_kw", doc_stem, json.dumps(arr, ensure_ascii=False)])
        for cname, arr in (words.get("field_alias") or {}).items():
            wl.append(["field_alias", cname, json.dumps(arr, ensure_ascii=False)])
        for root, arr in (words.get("query_expand") or {}).items():
            wl.append(["expand", root, json.dumps(arr, ensure_ascii=False)])
        for root, cn in (words.get("whole") or {}).items():
            wl.append(["whole", root, cn])
        for root, cn in (words.get("root") or {}).items():
            wl.append(["root", root, cn])
        for w in (words.get("stopwords") or []):
            wl.append(["stop", w, ""])
        idx["words"] = wl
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



def main(argv=None):
    ap = argparse.ArgumentParser(description="建立索引源")
    ap.add_argument("--doc", help="只重建某份（id/名称/子串）")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--prune", action="store_true")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--extract-fields", metavar="MD")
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