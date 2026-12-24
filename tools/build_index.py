#!/usr/bin/env python3
"""重建 index/ai-index.json：把 14 部作品压成一份 AI 可直接读的总索引。

索引只放「定位信息」：作品、标题、年份、catalog 路径、启用的子类 id、已入库文件数。
目录名、子类定义请分别查 works/sgXX/catalog.json 与 taxonomy/taxonomy.yaml。

用法（仓库根目录）：python3 tools/build_index.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKS_DIR = os.path.join(ROOT, "works")
ASSETS_DIR = os.path.join(ROOT, "assets")
OUT = os.path.join(ROOT, "index", "ai-index.json")


def count_files(path):
    n = 0
    for _, _, files in os.walk(path):
        n += sum(1 for f in files if not f.startswith("."))
    return n


def main():
    works = []
    for wid in sorted(os.listdir(WORKS_DIR)):
        p = os.path.join(WORKS_DIR, wid, "catalog.json")
        if not os.path.isfile(p):
            continue
        catalog = json.load(open(p, encoding="utf-8"))

        subs, files = [], 0
        for c in catalog["categories"]:
            for s in c["subcategories"]:
                subs.append(s["id"])
                d = os.path.join(ASSETS_DIR, wid, c["dir"], s["dir"])
                files += count_files(d) if os.path.isdir(d) else 0

        works.append({
            "work_id": catalog["work_id"],
            "title": catalog["titles"]["zh-Hans"],
            "title_ja": catalog["titles"]["ja"],
            "year": catalog["release"]["year"],
            "catalog": f"works/{wid}/catalog.json",
            "root": catalog["root"],
            "status": catalog["status"],
            "subcategories": subs,
            "file_count": files,
        })

    index = {
        "schema": "sangokushi-asset-atlas/ai-index@1",
        "generated_by": "tools/build_index.py",
        "totals": {
            "works": len(works),
            "subcategories": sum(len(w["subcategories"]) for w in works),
            "files": sum(w["file_count"] for w in works),
        },
        "works": works,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(f"index written: {index['totals']}  ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
