# -*- coding: utf-8 -*-
"""
反查字段中文名（从前端 chunk 源码里找真实 label，不猜）

用法:
  python task/数据查询/查询引擎/反查字段中文名.py recommendToDp
  python task/数据查询/查询引擎/反查字段中文名.py dpOrder --max 5
  python task/数据查询/查询引擎/反查字段中文名.py unitPrice --apply --zh "单体采购价" --doc scm_a1

原理:
  SCM 前端是 Vue3 + Vite 打包，chunk 名散落在 main.js 里（形如 Xxx-abcdef12.js）。
  没有 webpack 映射表，但可用正则从 main.js 全文提取全部 chunk 名，逐个 fetch 搜索。
  命中后向前找最近的 __name:"组件名"，向后取整个组件体，提取其全部 label/title 字面量。

依赖:
  已登录的 Edge 实例（--remote-debugging-port=9333）。

输出:
  JSON: {ok, field, component, chunks_scanned, hits:[{file, component, labels, zh, ctx}]}
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CDP = "http://127.0.0.1:9333"
ASSETS = "https://staticscm.ysbang.cn/web-scm-admin/web/assets/"

JS_COLLECT = r"""
async (assets) => {
  const loaded = [...new Set(performance.getEntriesByType('resource')
    .map(e => e.name).filter(n => n.endsWith('.js')))];
  const mains = loaded.filter(n => n.includes('/main-'));
  const names = new Set();
  const re1 = /["'`](?:\.\/)?([A-Za-z0-9_\-]{2,56}-[a-f0-9]{8}\.js)["'`]/g;
  const re2 = /assets\/([A-Za-z0-9_\-]{2,56}-[a-f0-9]{8}\.js)/g;
  for (const u of mains) {
    try {
      const r = await fetch(u, {cache: 'force-cache'});
      const txt = await r.text();
      let m;
      while ((m = re1.exec(txt)) !== null) names.add(m[1]);
      while ((m = re2.exec(txt)) !== null) names.add(m[1]);
    } catch (e) {}
  }
  const cand = [...names].map(n => assets + n);
  for (const u of loaded) if (!cand.includes(u)) cand.push(u);
  return cand;
}
"""

JS_SEARCH = r"""
async ([urls, field, maxHits]) => {
  const hits = [];
  for (var k = 0; k < urls.length; k++) {
    if (hits.length >= maxHits) break;
    var u = urls[k];
    try {
      var r = await fetch(u, {cache: 'force-cache'});
      if (!r.ok) continue;
      var txt = await r.text();
      var i = txt.indexOf(field);
      if (i < 0) continue;

      // 上下文 ±1400，足够覆盖同组件的 label
      var ctx = txt.slice(Math.max(0, i - 1400), Math.min(txt.length, i + 1400));

      // 组件名：往前找最近的 __name
      var head = txt.slice(Math.max(0, i - 4000), i);
      var names = [];
      var reN = /__name:\s*"([A-Za-z0-9_]+)"/g, mN;
      while ((mN = reN.exec(head)) !== null) names.push(mN[1]);
      var comp = names.length ? names[names.length - 1] : '';

      // label / title
      var labels = [], reL = /(?:label|title)\s*:\s*["']([^"']{1,30})["']/g, mL;
      while ((mL = reL.exec(ctx)) !== null) {
        if (labels.indexOf(mL[1]) < 0) labels.push(mL[1]);
      }
      // 中文串
      var zh = [], reZ = /["']([^"']{0,20}[\u4e00-\u9fa5][^"']{0,20})["']/g, mZ;
      while ((mZ = reZ.exec(ctx)) !== null) {
        if (zh.indexOf(mZ[1]) < 0) zh.push(mZ[1]);
      }

      hits.push({
        file: u.split('/').pop(), pos: i, component: comp,
        labels: labels.slice(0, 14), zh: zh.slice(0, 18),
        ctx: ctx,
      });
    } catch (e) {}
  }
  return {hits: hits, scanned: urls.length};
}
"""


def cdp_alive() -> bool:
    try:
        with urllib.request.urlopen(f"{CDP}/json/version", timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def main() -> int:
    ap = argparse.ArgumentParser(description="反查字段中文名（前端源码）")
    ap.add_argument("field", help="字段名，如 recommendToDp")
    ap.add_argument("--doc", default="", help="写回目标板块（如 scm_a1）")
    ap.add_argument("--max", type=int, default=5, help="最多命中数，默认 5")
    ap.add_argument("--apply", action="store_true", help="写回字段库（需 --doc 和 --zh）")
    ap.add_argument("--zh", default="", help="手工指定中文名（配合 --apply）")
    args = ap.parse_args()

    if not cdp_alive():
        print(json.dumps({"ok": False, "error": "CDP_UNREACHABLE",
                          "hint": "先启动带 --remote-debugging-port=9333 的 Edge 并登录 SCM"},
                         ensure_ascii=False))
        return 2

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(json.dumps({"ok": False, "error": "NO_PLAYWRIGHT",
                          "hint": "pip install playwright"}, ensure_ascii=False))
        return 2

    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp(CDP)
        ctx = b.contexts[0]
        page = ctx.pages[0]
        page.bring_to_front()
        urls = page.evaluate(JS_COLLECT, ASSETS)
        res = page.evaluate(JS_SEARCH, [urls, args.field, args.max])

    hits = res.get("hits") or []
    print(f"扫描 {res.get('scanned', 0)} 个 chunk，命中 {len(hits)} 处\n")

    for h in hits:
        print("=" * 100)
        print(f"【{h['file']}】组件 {h['component'] or '?'}  @{h['pos']}")
        print("=" * 100)
        if h["labels"]:
            print(f"  ⭐ label/title: {h['labels']}")
        if h["zh"]:
            print(f"  ⭐ 中文串: {h['zh']}")
        print()

    result = {"ok": bool(hits), "field": args.field,
              "chunks_scanned": res.get("scanned", 0), "hits": hits}

    if args.apply and args.zh and args.doc:
        builder = Path(__file__).resolve().parent / "建索引.py"
        r = subprocess.run([sys.executable, str(builder),
                            "--rename-field", f"{args.field}={args.zh}", "--doc", args.doc],
                           capture_output=True, timeout=120)
        print(f"[写回] {r.stdout.decode('utf-8', 'replace').strip()[:200]}")
        result["applied"] = r.returncode == 0
        if r.returncode != 0:
            result["apply_error"] = r.stderr.decode("utf-8", "replace").strip()[-300:]

    print(json.dumps(result, ensure_ascii=False)[:2000])
    return 0 if hits else 3


if __name__ == "__main__":
    sys.exit(main())
