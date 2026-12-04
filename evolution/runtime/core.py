#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""进化层共享内核：纯函数，零依赖，无副作用。

三套代码（recall / ingest / session / memos_client）统一从这里 import，
消除重复实现。本模块不读写任何文件、不依赖环境变量。
"""
from __future__ import annotations
import hashlib
import math
import re
from collections import Counter

# 中文 bigram + 英文整词（与 v3 recall.tokenize 逐字等价，已实测一致）
_CJK = re.compile(r"[\u4e00-\u9fff]+|[a-z0-9_]+")


def tokenize(text: str) -> list[str]:
    out: list[str] = []
    for seg in _CJK.findall(str(text).lower()):
        if seg[0].isascii() and (seg[0].isdigit() or seg[0].isalpha()):
            out.append(seg)
        elif len(seg) == 1:
            out.append(seg)
        else:
            out.extend(seg[i:i + 2] for i in range(len(seg) - 1))
    return out


def normalize_text(text: str) -> str:
    """文本规范化：全角→半角、去空白/标点，用于近重复比较。"""
    s = str(text or "")
    # 全角 → 半角
    s = "".join(chr(ord(c) - 0xFEE0) if 0xFF01 <= ord(c) <= 0xFF5E else c for c in s)
    s = s.replace("\u3000", " ")
    s = re.sub(r"[\s\-_/、，。；：（）()\[\]{}·]+", "", s)
    return s.lower()


def jaccard(a: str, b: str, *, normalized: bool = True) -> float:
    """bigram Jaccard 相似度。

    normalized=True 时先 normalize_text（默认）——消除格式差异造成的假相似。
    实测本项目阈值 0.58：近重复 0.636~0.760，独立口径 0.054~0.414。
    """
    x = set(tokenize(normalize_text(a) if normalized else a))
    y = set(tokenize(normalize_text(b) if normalized else b))
    return len(x & y) / len(x | y) if x | y else 0.0


def unit_id(unit: dict) -> str:
    """稳定 id：description + trigger 的 SHA1 前 12 位（全代码库唯一实现）。"""
    raw = (unit.get("description", "") + "|" + " ".join(
        str(t) for t in (unit.get("trigger") or []))).encode("utf-8")
    return "u" + hashlib.sha1(raw).hexdigest()[:12]


def bm25_idf(n: int, df: int) -> float:
    return math.log(1 + (n - df + 0.5) / (df + 0.5))


def build_df(docs: list[list[str]]) -> tuple[dict, float]:
    """构建 df 和 avgdl（供缓存使用）。"""
    df: Counter = Counter()
    for d in docs:
        df.update(set(d))
    avgdl = sum(len(d) for d in docs) / len(docs) if docs else 1.0
    return dict(df), avgdl


def bm25_score(doc_tokens: list[str], query_tokens: list[str], df: dict,
               n: int, avgdl: float, k1: float = 1.5, b: float = 0.75,
               w: float = 1.0) -> float:
    """单文档 BM25 打分（长度降权内置）。w 为调用方权重（如来源/层权重）。"""
    if not doc_tokens:
        return 0.0
    tf = Counter(doc_tokens)
    dl = len(doc_tokens)
    score = 0.0
    for t in query_tokens:
        if t not in tf or t not in df:
            continue
        idf = bm25_idf(n, df[t])
        score += idf * (tf[t] * (k1 + 1)) / (tf[t] + k1 * (1 - b + b * dl / avgdl))
    if dl > avgdl * 2:  # 长文档降权
        score *= (avgdl * 2) / dl
    return score * w


if __name__ == "__main__":
    import json
    print(json.dumps({
        "tokenize_sample": tokenize("客户欠款口径"),
        "normalize_sample": normalize_text("客户，欠款 口径"),
        "id_sample": unit_id({"description": "测试", "trigger": ["测试"]}),
        "jaccard_sample": round(jaccard("客户欠款口径A", "客户欠款口径B"), 3),
    }, ensure_ascii=False, indent=1))
