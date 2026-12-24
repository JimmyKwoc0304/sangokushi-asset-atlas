#!/usr/bin/env python3
"""把本地正版游戏文件（已解包/截图/导出）按分类学导入素材目录，并生成元数据。

设计原则：素材只从用户自己的正版介质里来，脚本不联网、不下载版权素材。

用法（仓库根目录）：
  # 单个子类导入：把一批头像放进 SG14 的 C01-01
  python3 tools/ingest_local.py --work SG14 --subcat C01-01 --src ~/sg14/portraits

  # 递归导入整个目录，按文件名关键词自动分流到子类
  python3 tools/ingest_local.py --work SG14 --src ~/sg14/extracted --auto

  # 只建记录不改文件（干跑）
  python3 tools/ingest_local.py --work SG14 --subcat C01-01 --src ~/dir --dry-run

规则：
- 文件名含关键词时优先按关键词分流（关键词表见 KEYWORDS）；
- 无关键词时按扩展名兜底（图片→C01-01 所在类目下由 --subcat 指定，音频→C07-01，文本→C08-01）；
- 复制后重命名为 {asset_id}__{原文件名}.{ext}，序号取该子类当前已有记录的最大值 +1；
- 记录追加写入 assets/sgXX/ingested.jsonl（每行一条 JSON），并更新 catalog 中该子类 status。
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from _generate_skeleton import CAT_DIRS  # noqa: E402

KEYWORDS = [
    ("C01-01", ["头像", "顔", "portrait", "face", "head"]),
    ("C01-02", ["立绘", "立ち絵", "tachi", "fullbody"]),
    ("C01-03", ["表情", "差分", "expression", "face_"]),
    ("C02-01", ["大地图", "worldmap", "strategy_map", "map_all"]),
    ("C02-03", ["战场", "battlefield", "battle_map"]),
    ("C03-01", ["部队", "士兵", "troop", "soldier", "unit"]),
    ("C03-02", ["兵种", "阵形", "formation", "兵科"]),
    ("C04-01", ["宝物", "名品", "treasure", "item"]),
    ("C05-04", ["图标", "icon", "光标", "cursor", "button", "btn"]),
    ("C06-01", ["事件", "event", "cg"]),
    ("C07-01", ["bgm", "音乐", "theme"]),
    ("C07-02", ["sfx", "音效", "se_", "sound"]),
    ("C07-03", ["voice", "语音", "ボイス"]),
    ("C08-01", ["武将", "officer", "general", "person"]),
    ("C08-02", ["剧本", "都市", "势力", "scenario", "city", "faction"]),
    ("C08-04", ["说明书", "manual", "guide"]),
]
IMG_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp", ".tga"}
AUD_EXT = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".mid", ".mod"}


def subcat_meta(work, subcat):
    wid = work.lower()
    cat_id = subcat.split("-")[0]
    cat_dir, sub_dirs = CAT_DIRS[cat_id]
    return os.path.join(ROOT, "assets", wid, cat_dir, sub_dirs[subcat]), f"assets/{wid}/{cat_dir}/{sub_dirs[subcat]}"


def route(name, ext, default_subcat):
    low = name.lower()
    for sid, kws in KEYWORDS:
        if any(k in low for k in kws):
            return sid
    if ext in AUD_EXT:
        return "C07-01"
    if ext in {".txt", ".csv", ".json", ".md"}:
        return "C08-01"
    return default_subcat


def next_seq(records, prefix):
    n = 0
    for r in records:
        if r["asset_id"].startswith(prefix):
            n = max(n, int(r["asset_id"].rsplit(".", 1)[1]))
    return n + 1


def load_records(wid):
    p = os.path.join(ROOT, "assets", wid, "ingested.jsonl")
    if not os.path.isfile(p):
        return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True, help="SG01..SG14")
    ap.add_argument("--subcat", help="目标子类，如 C01-01；不传时需配合 --auto")
    ap.add_argument("--src", required=True, help="本地素材目录")
    ap.add_argument("--auto", action="store_true", help="按文件名关键词自动分流")
    ap.add_argument("--copy", action="store_true", help="复制文件（默认只登记路径，不搬运）")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    work = args.work.upper()
    wid = work.lower()
    if not os.path.isdir(args.src):
        sys.exit(f"源目录不存在: {args.src}")
    if not args.subcat and not args.auto:
        sys.exit("需要 --subcat 或 --auto")

    rec_path = os.path.join(ROOT, "assets", wid, "ingested.jsonl")
    records = load_records(wid)
    seq_cache = {}
    added = 0

    for dirpath, _, files in os.walk(args.src):
        for fn in sorted(files):
            src = os.path.join(dirpath, fn)
            stem, ext = os.path.splitext(fn)
            ext = ext.lower()
            sub = route(fn, ext, args.subcat) if args.auto else args.subcat
            if sub is None:
                print(f"跳过（无法判定子类）: {fn}")
                continue
            dst_dir, rel_dir = subcat_meta(work, sub)
            prefix = f"{work}.{sub}."
            key = (work, sub)
            n = seq_cache.get(key) or next_seq(records, prefix)
            seq_cache[key] = n + 1
            aid = f"{work}.{sub}.{n:04d}"
            rel = f"{rel_dir}/{aid}__{stem}{ext}"
            rec = {
                "asset_id": aid, "work_id": work, "category_id": sub.split("-")[0], "subcategory_id": sub,
                "name": stem, "path": rel, "status": "partial",
                "file": {"ext": ext, "bytes": os.path.getsize(src),
                         "sha256": hashlib.sha256(open(src, "rb").read()).hexdigest()},
                "provenance": {"origin": "local_game_files", "license": "归コーエーテクモ所有，仅本地研究"},
                "ingested_at": date.today().isoformat(),
            }
            records.append(rec)
            added += 1
            if args.copy and not args.dry_run:
                os.makedirs(os.path.join(ROOT, rel_dir), exist_ok=True)
                shutil.copy2(src, os.path.join(ROOT, rel))

    if args.dry_run:
        print(f"[dry-run] 将登记 {added} 条记录")
        return
    os.makedirs(os.path.dirname(rec_path), exist_ok=True)
    with open(rec_path, "a", encoding="utf-8") as f:
        for r in records[-added:]:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"登记 {added} 条 -> {os.path.relpath(rec_path, ROOT)}；素材复制={'是' if args.copy else '否（仅登记路径，可手动放置）'}")


if __name__ == "__main__":
    main()
