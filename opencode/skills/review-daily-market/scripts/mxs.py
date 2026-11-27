#!/usr/bin/env python3
"""轻量妙想资讯搜索（仅需 requests），额外提取新闻来源 URL。

用法（与 mx_search.py 相同的参数约定）：
    python3 mxs.py "搜索问句" [输出目录]
输出每条：标题、[日期|机构|类型]、URL（若有）、正文前400字。
"""
import os, sys, json, requests

BASE = "https://mkapi2.dfcfs.com/finskillshub/api/claw/news-search"
KEY = os.environ.get("MX_APIKEY")

def get_url(item):
    for k in ("url", "link", "sourceUrl", "source_url", "newsUrl", "pageUrl", "webUrl"):
        v = item.get(k)
        if v:
            return v
    return ""

def main():
    if len(sys.argv) >= 3:
        query = " ".join(sys.argv[1:-1])
        output_dir = sys.argv[-1]
    else:
        query = " ".join(sys.argv[1:])
        output_dir = "/tmp/review"
    r = requests.post(BASE, headers={"Content-Type": "application/json", "apikey": KEY},
                      json={"query": query}, timeout=40)
    r.raise_for_status()
    res = r.json()
    if res.get("status") != 0:
        print("ERROR", res.get("status"), res.get("message")); return
    inner = res.get("data", {}).get("data", {})
    sr = inner.get("llmSearchResponse", {})
    items = sr.get("data", [])
    if not items:
        print("NO ITEMS. raw:", json.dumps(res, ensure_ascii=False)[:3000]); return
    for i, it in enumerate(items, 1):
        title = it.get("title", "无标题")
        content = it.get("content", "")
        date = it.get("date", "")
        ins = it.get("insName", "")
        itype = it.get("informationType", "")
        url = get_url(it)
        print("\n### %d. %s" % (i, title))
        print("[%s | %s | %s]" % (date, ins, itype))
        if url:
            print("URL: %s" % url)
        if content:
            print(content[:400])
    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "_last_search.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

if __name__ == "__main__":
    main()
