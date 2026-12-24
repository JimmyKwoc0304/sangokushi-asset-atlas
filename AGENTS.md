# AGENTS.md — 给 AI 的读取规约

本仓库是一份 **给 AI 读者用的《三国志》1-14 素材图谱**：结构、命名、分类、元数据全部机器可读；素材本体（图像/音频/文本）默认不入库，由使用者用自己的正版文件在本地填充。

## 30 秒读懂结构

```
taxonomy/taxonomy.yaml    ← 受控词表：8 类目、30 子类，中/日/英名 + 定义
works/sg01…sg14/catalog.json ← 每部作品启用了哪些类目/子类（14 份）
assets/sg01…sg14/<类目>/<子类>/  ← 素材放置目录（空目录由 .gitkeep 占位）
assets/sgXX/ingested.jsonl      ← 已入库素材的元数据（每行一条）
index/ai-index.json             ← 全局总索引（14 作 × 子类 × 文件数）
schema/asset-record.schema.json ← 单条素材元数据的 JSON Schema
```

## 三种查询路径（按需选一条）

| 你想问的 | 读这个 | 示例（jq） |
|---|---|---|
| 全系列有什么类目、定义是什么 | `taxonomy/taxonomy.yaml` | `yq '.categories[].id' taxonomy/taxonomy.yaml` |
| 某一作有哪些子类、素材放哪 | `works/sg14/catalog.json` | `jq '.categories[].subcategories[].dir' works/sg14/catalog.json` |
| 全局汇总 / 统计 | `index/ai-index.json` | `jq '.works[] \| {work_id, file_count}' index/ai-index.json` |
| 某作已入库了什么 | `assets/sg14/ingested.jsonl` | `jq -r 'select(.subcategory_id=="C01-01") \| .path' assets/sg14/ingested.jsonl` |

## 标识与路径规则（硬约定，解析时按此切分）

- 作品：`SG01` … `SG14`，对应 `works/sgXX/`、`assets/sgXX/`
- 类目：`C01`–`C08`；子类：`C01-01` 这种 `C{类}-{两位序号}` 形式
- 素材条目：`SG14.C01-01.0001`（作品.子类.四位流水号）
- 文件路径：`assets/sg{作}/{类目目录}/{子类目录}/{条目ID}__{名称}.{ext}`

## status 状态词（唯一合法取值）

`pending`（目录已建、未放素材）→ `partial`（已放一部分）→ `complete`（按该作清单齐备）

作品级 `status`：`skeleton`（仅结构）→ `ingesting` → `complete`。

## 读素材时的边界

1. 游戏素材版权归 **コーエーテクモ（Koei Tecmo）** 所有；本仓库**只分发结构、词表与元数据，不随仓库分发任何游戏原图/音频/文本**。
2. `ingested.jsonl` 里的 `path` 只在「导入者本机」有意义；远程读者看到记录但没有文件时，属于预期状态。
3. 不要把 `taxonomy.yaml` 里的 `design_value` 当成官方设定；它是策划视角的解读，属于本仓库的注释层。
4. 引用作品年份时标注 `year_basis`（公开资料参考值，未逐作核对），不要当权威年表。

## 若要继续扩写

- 新增子类：改 `taxonomy/taxonomy.yaml` → 在 `works/sgXX/catalog.json` 添加 → 建目录 → 跑 `python3 tools/validate.py` 与 `python3 tools/build_index.py`。
- 导入本地正版素材：`python3 tools/ingest_local.py --work SG14 --subcat C01-01 --src <dir> --copy`。