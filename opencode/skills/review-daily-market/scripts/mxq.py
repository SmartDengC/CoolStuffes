#!/usr/bin/env python3
"""轻量妙想金融数据查询（不依赖 pandas/openpyxl，仅需 requests）。

用途：替代 mx-data skill 的 mx_data.py（后者 import pandas，当前环境未安装会报
`ModuleNotFoundError: No module named 'pandas'`）。解析逻辑与 mx_data.py 的
table_to_rows 完全一致。

用法（与 mx_data.py 相同的参数约定）：
    python3 mxq.py "查询问句" [输出目录]
    # 有第二个参数时，最后一个参数视为输出目录，其余拼接为查询句
"""
import os, sys, json, requests

BASE = "https://mkapi2.dfcfs.com/finskillshub/api/claw/query"
KEY = os.environ.get("MX_APIKEY")

def flatten(v):
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return str(v)

def ordered_keys(table, order):
    data_keys = [k for k in table.keys() if k != "headName"]
    kmap = {str(k): k for k in data_keys}
    pref, seen = [], set()
    for key in (order or []):
        ks = str(key)
        if ks in kmap and ks not in seen:
            pref.append(kmap[ks]); seen.add(ks)
    for k in data_keys:
        if str(k) not in seen:
            pref.append(k); seen.add(str(k))
    return pref

def code_map(block):
    for k in ("returnCodeMap", "returnCodeNameMap", "codeMap"):
        d = block.get(k)
        if isinstance(d, dict):
            return {str(x): flatten(y) for x, y in d.items()}
    return {}

def label(key, nmap, cmap):
    m = nmap.get(key)
    if m is None and str(key).isdigit():
        m = nmap.get(int(key))
    if m not in (None, ""):
        return flatten(m)
    mc = cmap.get(key)
    if mc not in (None, ""):
        return flatten(mc)
    if str(key).isdigit():
        return ""
    return key

def table_rows(block):
    table = block.get("table") or {}
    nmap = block.get("nameMap") or {}
    if isinstance(nmap, list):
        nmap = {str(i): v for i, v in enumerate(nmap)}
    elif not isinstance(nmap, dict):
        nmap = {}
    if not isinstance(table, dict):
        return [], []
    headers = table.get("headName") or []
    if not isinstance(headers, list):
        headers = []
    order = ordered_keys(table, block.get("indicatorOrder") or [])
    cmap = code_map(block)
    fieldnames = ["date"]
    for key in order:
        if key == "headName":
            continue
        lb = label(str(key), nmap, cmap)
        if lb:
            fieldnames.append(lb)
    rows = []
    if len(headers) > 0:
        for i, d in enumerate(headers):
            row = {"date": flatten(d)}
            for key in order:
                if key == "headName":
                    continue
                lb = label(str(key), nmap, cmap)
                if not lb:
                    continue
                rv = table.get(key, [])
                row[lb] = flatten(rv[i]) if i < len(rv) else ""
            rows.append(row)
    elif len(headers) == 1:
        for key in order:
            rv = table.get(key, [])
            v = rv[0] if isinstance(rv, list) and rv else rv
            lb = label(str(key), nmap, cmap)
            rows.append({fieldnames[0]: lb, fieldnames[1]: flatten(v)})
    return rows, fieldnames

def main():
    if len(sys.argv) >= 3:
        query = " ".join(sys.argv[1:-1])
        output_dir = sys.argv[-1]
    else:
        query = " ".join(sys.argv[1:])
        output_dir = "/tmp/review"
    r = requests.post(BASE, headers={"Content-Type": "application/json", "apikey": KEY},
                      json={"toolQuery": query}, timeout=40)
    r.raise_for_status()
    res = r.json()
    if res.get("status") != 0:
        print("ERROR", res.get("status"), res.get("message")); return
    inner = res.get("data", {}).get("data", {})
    sr = inner.get("searchDataResultDTO", {})
    dtos = sr.get("dataTableDTOList", [])
    tags = sr.get("entityTagDTOList", [])
    if tags:
        print("ENTITIES:")
        for t in tags:
            print(" -", t.get("fullName", ""), "(", t.get("secuCode", ""), ")", t.get("entityTypeName", ""))
    if not dtos:
        print("NO DATA. raw:", json.dumps(res, ensure_ascii=False)[:2000]); return
    for dto in dtos:
        if not isinstance(dto, dict):
            continue
        title = dto.get("title") or dto.get("inputTitle") or dto.get("entityName") or "表"
        rows, fnames = table_rows(dto)
        print("\n===== %s =====" % title)
        if rows:
            print(" | ".join(fnames))
            for row in rows:
                print(" | ".join(str(row.get(f, "")) for f in fnames))
        cond = dto.get("condition")
        if cond:
            print("CONDITION:", cond)
    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "_last_raw.json"), "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

if __name__ == "__main__":
    main()
