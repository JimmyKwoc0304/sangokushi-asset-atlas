#!/usr/bin/env python3
"""生成 14 部作品的作品目录（works/sgXX/catalog.json）与素材放置目录骨架。

用法：python3 tools/_generate_skeleton.py   # 在仓库根目录执行
只需运行一次；之后目录结构以 catalog.json 为准，可用 tools/build_index.py 复核。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 类目目录 → 子类（id, 目录名）
CAT_DIRS = {
    "C01": ("01_人物像", {"C01-01": "01_武将头像", "C01-02": "02_半身全身立绘", "C01-03": "03_表情状态差分", "C01-04": "04_新武将组件"}),
    "C02": ("02_地图与场景", {"C02-01": "01_战略大地图", "C02-02": "02_城市据点外观", "C02-03": "03_战场地图", "C02-04": "04_内政室内场景"}),
    "C03": ("03_战斗单位与演出", {"C03-01": "01_部队士兵精灵", "C03-02": "02_兵种与阵形图标", "C03-03": "03_兵器攻城器械", "C03-04": "04_战斗特效动画"}),
    "C04": ("04_道具与装备", {"C04-01": "01_宝物名品", "C04-02": "02_武器防具", "C04-03": "03_消耗道具"}),
    "C05": ("05_界面UI", {"C05-01": "01_标题主菜单", "C05-02": "02_内政都市界面", "C05-03": "03_军事人事外交界面", "C05-04": "04_通用图标光标边框"}),
    "C06": ("06_事件CG与影像", {"C06-01": "01_历史事件CG", "C06-02": "02_个人剧情英杰传CG", "C06-03": "03_片头过场影像"}),
    "C07": ("07_音频", {"C07-01": "01_BGM", "C07-02": "02_音效SFX", "C07-03": "03_语音", "C07-04": "04_主题歌"}),
    "C08": ("08_文本与数据", {"C08-01": "01_武将数据", "C08-02": "02_剧本势力都市数据", "C08-03": "03_事件文本台词", "C08-04": "04_说明书攻略资料"}),
}

# 每部作品：标题 / 年份 / 设计签名 / 素材画像 / 启用的子类
WORKS = {
    "sg01": dict(zh="三国志", ja="三國志", en="Romance of the Three Kingdoms", year=1985,
                 sig="系列原点：全国一张图＋都市数值＋命令制行军，确立「君主—都市—武将」三角。",
                 profile="8 位/单色位图时代：小尺寸头像、平铺地图瓦片、方格部队单位。素材总量最小，头像承担全部角色识别。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C05-01 C05-02 C05-03 C05-04 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg02": dict(zh="三国志II", ja="三國志II", en="Romance of the Three Kingdoms II", year=1989,
                 sig="把「新君主」与更细的都市经营拉进剧本，战斗与外交成为独立命令面。",
                 profile="16 色位图：头像仍为小方图，地图瓦片更细；战斗与内政共用一套图标语言。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C03-02 C05-01 C05-02 C05-03 C05-04 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg03": dict(zh="三国志III", ja="三國志III", en="Romance of the Three Kingdoms III", year=1992,
                 sig="剧本选择与势力外交成型，武将与都市的关系更数据化（相性、忠诚、军师）。",
                 profile="256 色过渡期：头像开始有彩色层次，地图与 UI 用色块＋图标区分命令类别。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C03-02 C05-01 C05-02 C05-03 C05-04 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg04": dict(zh="三国志IV", ja="三國志IV", en="Romance of the Three Kingdoms IV", year=1994,
                 sig="引入「国家／放浪」等弹性规则，剧本与都市数量扩张，成为后续多剧本结构的范本。",
                 profile="CD-ROM 时代起步：出现宝物图标与事件插图，头像分辨率与色彩继续提升，音频有独立音轨。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C03-02 C03-03 C04-01 C05-01 C05-02 C05-03 C05-04 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg05": dict(zh="三国志V", ja="三國志V", en="Romance of the Three Kingdoms V", year=1995,
                 sig="阵形、单挑与计略对抗把战斗变成可读的胜负结构，人物性格开始落到头像气质上。",
                 profile="系列公认的头像美学高峰之一：人物辨识度高，战斗出现阵形图标与特效帧。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C03-02 C03-03 C03-04 C04-01 C05-01 C05-02 C05-03 C05-04 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg06": dict(zh="三国志VI", ja="三國志VI", en="Romance of the Three Kingdoms VI", year=1998,
                 sig="从命令制转向更连续的调度，重视战场节奏与武将个性。",
                 profile="Windows 原生、256 色向真彩过渡：UI 更密，BGM 曲目与事件演出增加。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C03-02 C03-04 C04-01 C05-01 C05-02 C05-03 C05-04 C06-01 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg07": dict(zh="三国志VII", ja="三國志VII", en="Romance of the Three Kingdoms VII", year=2000,
                 sig="首次可扮演武将：从君主视角切到个人生涯，事件 CG 与个人剧情成为新素材大类。",
                 profile="个人剧情 CG、宝物、人际关系界面集中出现；头像数量与风格分化明显。",
                 subs="C01-01 C02-01 C02-02 C02-03 C02-04 C03-01 C03-02 C03-04 C04-01 C04-02 C05-01 C05-02 C05-03 C05-04 C06-01 C06-02 C07-01 C07-02 C08-01 C08-02 C08-03"),
    "sg08": dict(zh="三国志VIII", ja="三國志VIII", en="Romance of the Three Kingdoms VIII", year=2001,
                 sig="扮演武将的完全体：多剧本、多职业路径、个人结局，把「武将一生」做成系统。",
                 profile="事件 CG 与结局演出最多的一作之一；都市内景、设施图、道具图标体系成熟。",
                 subs="C01-01 C02-01 C02-02 C02-03 C02-04 C03-01 C03-02 C03-04 C04-01 C04-02 C04-03 C05-01 C05-02 C05-03 C05-04 C06-01 C06-02 C07-01 C07-02 C08-01 C08-02 C08-03"),
    "sg09": dict(zh="三国志IX", ja="三國志IX", en="Romance of the Three Kingdoms IX", year=2003,
                 sig="做减法的一作：压缩部分内政细节，用设施／动员／连携把战争推到台前。",
                 profile="水墨风大地图与战场地形是核心资产；部队、设施、战法特效占素材大头。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C03-02 C03-03 C03-04 C04-01 C05-01 C05-02 C05-03 C05-04 C06-01 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg10": dict(zh="三国志X", ja="三國志X", en="Romance of the Three Kingdoms X", year=2004,
                 sig="回归扮演武将，用人生事件＋都市经营＋舌战把个人线重新做厚。",
                 profile="事件 CG、舌战与单挑演出、宝物图标丰富；地图与内政界面信息密度高。",
                 subs="C01-01 C02-01 C02-02 C02-03 C02-04 C03-01 C03-02 C03-04 C04-01 C04-02 C05-01 C05-02 C05-03 C05-04 C06-01 C06-02 C07-01 C07-02 C07-04 C08-01 C08-02 C08-03"),
    "sg11": dict(zh="三国志11", ja="三國志XI", en="Romance of the Three Kingdoms XI", year=2006,
                 sig="3D 化：六角格战略地图＋3D 战斗，特技与兵器成为主要区分维度。",
                 profile="3D 地形与模型贴图首次成为主要素材；头像仍为 2D 手绘，UI 图标量最大。",
                 subs="C01-01 C02-01 C02-02 C02-03 C03-01 C03-02 C03-03 C03-04 C04-01 C04-02 C05-01 C05-02 C05-03 C05-04 C06-01 C07-01 C07-02 C08-01 C08-02 C08-04"),
    "sg12": dict(zh="三国志12", ja="三國志XII", en="Romance of the Three Kingdoms XII", year=2012,
                 sig="即时化与「连携」：战斗从回合拉到实时，武将个性靠技能与关系触发。",
                 profile="高清头像（含表情差分）与 3D 战场模型并重；UI 走现代平面化，图标体系规整。",
                 subs="C01-01 C01-03 C02-01 C02-02 C02-03 C03-01 C03-02 C03-03 C03-04 C04-01 C04-02 C05-01 C05-02 C05-03 C05-04 C06-01 C07-01 C07-02 C07-03 C08-01 C08-02 C08-04"),
    "sg13": dict(zh="三国志13", ja="三國志XIII", en="Romance of the Three Kingdoms XIII", year=2016,
                 sig="「英杰传」把个人剧情做成可玩剧本，「绊」把关系做成可见的成长资产。",
                 profile="大量个人剧情 CG 与配音；3D 地图＋城池模型；半身立绘重新回到对话界面。",
                 subs="C01-01 C01-03 C02-01 C02-02 C02-03 C02-04 C03-01 C03-02 C03-03 C03-04 C04-01 C04-02 C05-01 C05-02 C05-03 C05-04 C06-01 C06-02 C07-01 C07-02 C07-03 C08-01 C08-02 C08-03"),
    "sg14": dict(zh="三国志14", ja="三國志XIV", en="Romance of the Three Kingdoms XIV", year=2020,
                 sig="「战线／施政」：用区域涂色表达控制权，把一兵一城的选择压缩到地图上。",
                 profile="头像数量与规格为系列之最（含 DLC 追加）；3D 地形＋2D 地图层；数据表与施政面板占比高。",
                 subs="C01-01 C01-03 C02-01 C02-02 C02-03 C03-01 C03-02 C03-03 C03-04 C04-01 C04-02 C05-01 C05-02 C05-03 C05-04 C06-01 C07-01 C07-02 C07-03 C08-01 C08-02 C08-04"),
}


def main():
    for wid, w in WORKS.items():
        cats = {}
        for sid in w["subs"].split():
            cats.setdefault(sid.split("-")[0], []).append(sid)

        categories = []
        for cat_id in sorted(cats):
            cat_dir, sub_dirs = CAT_DIRS[cat_id]
            sub_entries = []
            for sid in cats[cat_id]:
                sub_dir = sub_dirs[sid]
                sub_entries.append({"id": sid, "dir": sub_dir, "status": "pending"})
                d = os.path.join(ROOT, "assets", wid, cat_dir, sub_dir)
                os.makedirs(d, exist_ok=True)
                keep = os.path.join(d, ".gitkeep")
                if not os.path.exists(keep):
                    open(keep, "a").close()
            categories.append({"id": cat_id, "dir": cat_dir, "subcategories": sub_entries})

        catalog = {
            "schema": "sangokushi-asset-atlas/work-catalog@1",
            "work_id": "SG" + wid[2:],
            "titles": {"zh-Hans": w["zh"], "ja": w["ja"], "en": w["en"]},
            "release": {"year": w["year"], "year_basis": "公开资料参考值，未逐作核对"},
            "design_signature": w["sig"],
            "asset_profile": w["profile"],
            "root": "assets/" + wid,
            "status": "skeleton",
            "categories": categories,
        }
        os.makedirs(os.path.join(ROOT, "works", wid), exist_ok=True)
        with open(os.path.join(ROOT, "works", wid, "catalog.json"), "w", encoding="utf-8") as f:
            json.dump(catalog, f, ensure_ascii=False, separators=(",", ":"))
            f.write("\n")

    print("generated", len(WORKS), "works")


if __name__ == "__main__":
    main()
