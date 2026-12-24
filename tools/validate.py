#!/usr/bin/env python3
"""校验：词表 ↔ 作品目录 ↔ 目录骨架 三者一致。

检查项：
1) 每部作品 catalog 里的类目/子类 id 都在 taxonomy 中存在；
2) 每个子类在 assets/ 下都有对应目录；
3) asset_id 符合命名规则且不重复（扫描 assets/sgXX/ingested.jsonl）。

用法（仓库根目录）：python3 tools/validate.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID_RE = re.compile(r"^SG(\d{2})\.C(\d{2})-(\d{2})\.(\d{4})$")


def load_taxonomy():
    import yaml
    with open(os.path.join(ROOT, "taxonomy", "taxonomy.yaml"), encoding="utf-8") as f:
        tax = yaml.safe_load(f)
    cats, subs = {}, {}
    for c in tax["categories"]:
        cats[c["id"]] = c
        for s in c["subcategories"]:
            subs[s["id"]] = s
    return cats, subs


def main():
    cats, subs = load_taxonomy()
    errors = []
    seen = set()

    works_dir = os.path.join(ROOT, "works")
    for wid in sorted(os.listdir(works_dir)):
        p = os.path.join(works_dir, wid, "catalog.json")
        if not os.path.isfile(p):
            continue
        catalog = json.load(open(p, encoding="utf-8"))
        for c in catalog["categories"]:
            if c["id"] not in cats:
                errors.append(f"{wid}: 未知类目 {c['id']}")
            for s in c["subcategories"]:
                if s["id"] not in subs:
                    errors.append(f"{wid}: 未知子类 {s['id']}")
                d = os.path.join(ROOT, "assets", wid, c["dir"], s["dir"])
                if not os.path.isdir(d):
                    errors.append(f"{wid}: 缺少目录 {os.path.relpath(d, ROOT)}")

        rec = os.path.join(ROOT, "assets", wid, "ingested.jsonl")
        if os.path.isfile(rec):
            for ln, line in enumerate(open(rec, encoding="utf-8"), 1):
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                if not ID_RE.match(r.get("asset_id", "")):
                    errors.append(f"{wid}/ingested.jsonl:{ln}: asset_id 不合规 {r.get('asset_id')}")
                if r["asset_id"] in seen:
                    errors.append(f"{wid}/ingested.jsonl:{ln}: asset_id 重复 {r['asset_id']}")
                seen.add(r["asset_id"])
                if not os.path.isfile(os.path.join(ROOT, r["path"])):
                    errors.append(f"{wid}/ingested.jsonl:{ln}: 文件不存在 {r['path']}")

    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} issue(s)")
        sys.exit(1)
    print(f"OK: taxonomy={len(cats)} categories / {len(subs)} subcategories, records={len(seen)}")


if __name__ == "__main__":
    main()
