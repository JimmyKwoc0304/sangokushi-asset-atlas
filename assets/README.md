# 素材放置区

本目录按 `作品 / 类目 / 子类` 三级组织：

```
assets/
  sg01/                       ← 三国志 I
    01_人物像/
      01_武将头像/
        .gitkeep              ← 空目录占位；实际素材放这里
    …
    ingested.jsonl            ← 导入后生成的元数据（每行一条）
```

## 规则

1. 素材文件名：`{条目ID}__{名称}.{ext}`，如 `SG14.C01-01.0001__曹操.png`。
2. 每放进一条素材，就在 `assets/sgXX/ingested.jsonl` 追加一条记录（字段见 `schema/asset-record.schema.json`）；用 `tools/ingest_local.py` 会自动完成。
3. 子类状态：`pending` → `partial` → `complete`，同步回 `works/sgXX/catalog.json`。
4. 公开仓库里请保持本目录为空（只留 `.gitkeep`）：游戏素材有版权，不要 push 到这里。