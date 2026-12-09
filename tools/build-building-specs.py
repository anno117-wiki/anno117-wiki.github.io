"""建物データページ(wiki/building-specs)用のJSONを作る。

元データ: PC版(Steam)の assets.xml(_local/anno-official-data/v3.0.1-steam/)。
  建物・商品・住民層は tools/assets_buildings.py・assets_economy.py、占有マスは assets_building_sizes.py(.ifo)、
  範囲は assets_building_ranges.py。労働力の名前だけ official_master.csv で補う。
  (2026-12-01 まで Planner 3.0 の buildings.json などを読んでいた。置き換えの経緯は引き継ぎ書「建物データの置き換え」)
出力: apps/wiki/docs/wiki/building-specs-list.json

対象は「案A」: 装飾品・防衛施設・地面の模様・景観の模様・道を除いた建物。
日本語文字列は単語間にゼロ幅スペース(U+200B)が入っているので除去する。
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_building_ranges import load_building_ranges  # noqa: E402
from assets_building_sizes import BuildingSizes  # noqa: E402
from assets_buildings import load_buildings  # noqa: E402
from assets_economy import load_population, load_products  # noqa: E402
from assets_resolver import Resolver  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MASTER_CSV = ROOT / "_local" / "anno-official-data" / "official_master.csv"
OUT = ROOT / "apps" / "wiki" / "docs" / "wiki" / "building-specs-list.json"

# 除外する分類(英語の分類名)
EXCLUDED_CATEGORIES = {
    "Ornament",
    "Defensive Building",
    "Ground Patterns",
    "Landscaping Patterns",
    "Road",
    "Ambrosian Ruin",  # キャンペーン用の廃墟(テンプレートが DEPRECATEDProvinceStoryRuin)
    "Pyramid Restoration Project",  # ピラミッドの修復の段階(円形闘技場・競馬場と同じく、建設途中の段階は載せない)
}
# 内部名にこの語を含む建物は載せない: 水道の補助(MaxGround)・使われていない水路(Inactive)
EXCLUDED_NAME_PARTS = ("MaxGround", "Inactive")
# assets.xml にあるが載せない建物(2026-12-02 ユーザー了承。docs-notes/research-building-list-diff.md)
#  - 畑のモジュール16件: 乾燥地用(Dry)は今の「畑」の行と全く同じ内容、氾濫原用(Riverbank)は同じ内容に「氾濫原限定」が付くだけで、情報が増えない
#  - エジプト用の金鉱: Planner の建設メニューに無く、実機で建てられるか未確認(確かめるまで載せない)
# 氾濫原の農場6件(155404〜155409)は、氾濫原限定の別の建物なので載せる(実機で建てられる。2026-11-26 確認)
NOT_LISTED_GUIDS = {
    153555, 154039, 154040, 154041, 154056, 154057, 154058, 154068, 154069, 154070,  # 乾燥地の畑のモジュール
    155413, 155575, 155576, 155577, 155578, 155579,  # 氾濫原の畑のモジュール
    152249,  # エジプト用の金鉱
}
# システム側(NPC)の港とピラミッドの波止場。プレイヤーが建てるものではないので載せない(ユーザー指示 2026-11-10)
EXCLUDED_GUIDS = {
    33048,  # ウァレリアのマリーナ
    155936,  # クロコピス
    37204,  # マンクスの港
    145104,  # カエシリアの港
    33047,  # ディアナの港
    37203,  # 行政官の港
    153121,  # ナウクラティス港
    154552,  # ピラミッドの波止場
    # 円形闘技場・競馬場の建設途中の段階(完成した建物の行に建設費の合計がある)
    97847, 97848, 97849,  # キャンペーン用の闘技場: 基礎・外壁・闘技場
    36908, 36911, 36912,  # 円形闘技場(闘技場の名前の段階): 基礎・外壁・闘技場
    153790, 153791, 153792, 153793,  # 競馬場: 基礎・追跡する・ファサードとアーチ・観客席とロッジ
}
# 名前順ではなく、アップグレード(段階)の順に並べる建物の組。各組の先頭の建物の分類・名前の位置に、組ごとまとめて並ぶ
# 住居は住民層の順(Planner の population.json の tier の順)。倉庫は段階ごとに地域を ラティウム→アルビオン→アイギュプト の順
UPGRADE_ORDER = [
    [3087, 3141, 3142, 3145],  # ラティウムの住居: リベルトゥス・プレブス・エクィテス・パトリキ
    [6414, 6471, 6472, 6475, 6514],  # アルビオンの住居: ウェーダー・スミス・アルダー・メルカトル・ノビレス
    [149684, 150584, 150585, 150586, 150587],  # アイギュプトの住居: 麦打ち人・陶工・奉唱巫女・書記・ギムナシアリコス
    [3310, 149842, 3311, 149848, 3312, 7057, 149849, 3313],  # 倉庫・改良型倉庫・倉庫(特大/大)・倉庫(超特大)
    [152969, 153059, 153060],  # アイギュプトの穀物庫: 穀物庫・大型穀物庫・広大な穀物庫
]
REGION_JA = {"Roman": "ラティウム", "Celtic": "アルビオン", "Egyptian": "アイギュプト"}
REGION_ORDER = ["Roman", "Celtic", "Egyptian"]


def clean(text):
    return text.replace("​", "").strip() if isinstance(text, str) else ""


def ja(loca):
    return clean((loca or {}).get("japanese", ""))


def number(n):
    """8.0 を 8 にする(assets.xml の数は小数で来る)"""
    return int(n) if isinstance(n, float) and n.is_integer() else n


def product_names(products_json, population_json):
    names = {p["guid"]: ja(p["loca"]) for p in products_json["products"]}
    # 労働力(住民層ごとの商品)は products.json に無いので、公式の一覧表(guid,種別,内部名,アイコン,英名,日本語名)から補う
    with open(MASTER_CSV, encoding="utf-8", newline="") as f:
        for row in csv.reader(f):
            if len(row) >= 6 and row[0].isdigit() and row[1] == "Product":
                names.setdefault(int(row[0]), row[5].strip())
    # アイギュプトの労働力は上にも無いので、住民層の名前から「○○の労働力」と作る(既存の命名に合わせる)
    for level in population_json["populationLevels"]:
        workforce = level.get("workforce")
        if workforce and ja(level.get("loca")):
            names.setdefault(workforce, f"{ja(level['loca'])}の労働力")
    return names


def costs(entries, names):
    result = []
    for e in entries or []:
        name = names.get(e["product"])
        if not name:
            raise ValueError(f"商品名が見つかりません: {e['product']}")
        result.append({"name": name, "amount": number(e["amount"])})
    return result


def generalize_workforce(entries):
    """住民層ごとの労働力(リベルトゥスの労働力など)を「労働力」にそろえる。地域をまたいで同じ行にまとめるため"""
    return [
        {"name": "労働力" if e["name"].endswith("労働力") else e["name"], "amount": e["amount"]}
        for e in entries
    ]


# アイギュプトの農場は、同じ作物に「農地版」と「氾濫原版」の2つの建物がある(assets.xml の Production Field ... / Production Riverbank ...)。
# 配置制限は、農地版を「農地」、氾濫原版を「氾濫原」とする。氾濫原にしか無い建物(葦採集者など)は「氾濫原限定」のまま。
# 氾濫原版のうち4種はスキルの研究で解放される(Unlocks の UnlockReward。2026-12-10 確認)。大麻・オーツ麦の氾濫原版は解放するスキルが無い
FARMLAND_FARM_GUIDS = {151993, 152142, 151994, 152143, 152144, 152151}  # 大麦・亜麻・ゴマ・小麦・大麻・オーツ麦の農地版
FLOODPLAIN_FARM_GUIDS = {155404, 155405, 155406, 155407, 155408, 155409}  # 同じ6種の氾濫原版
FLOODPLAIN_FARM_SKILL = {
    155404: "洪水農場",  # 大麦
    155406: "洪水農場",  # ゴマ
    155405: "クマトの農業",  # 亜麻
    155407: "クマトの農業",  # 小麦
}


def placement(b, resolver):
    labels = []
    if b["guid"] in FARMLAND_FARM_GUIDS:
        labels.append("農地")
    elif b["guid"] in FLOODPLAIN_FARM_GUIDS:
        labels.append("氾濫原")
    # 氾濫原限定は印が無いので、内部名の「Riverbank」で判別する(ユーザー確認 2026-11-10: 川岸の建物は全て氾濫原限定)
    elif "Riverbank" in (b.get("name") or ""):
        labels.append("氾濫原限定")
    # 川・山のスロットは /Slot/SlotType(Planner の riverBuilding・mountainBuilding と全件一致。2026-12-01)
    slot = resolver.get(b["guid"])["v"].get("/Slot/SlotType")
    if slot == "River":
        labels.append("川スロット")
    if slot == "Mountain":
        labels.append("山スロット")
    return labels


# 実機(PS5)で測った基本距離(砂利道でつないだときのタイル数)。元データと違うときは実機を優先する
MEASURED_STREET_DISTANCE = {
    153592: 25,  # レプリカのスフィンクスの祭壇(元データ27。2026-11-12 ユーザー実測)
    144812: 19,  # ウルカヌスの祭壇・全地域の行(元データ20。2026-11-12 ユーザーがアイギュプトの砂利道で実測。アルビオン専用の 144813 は未測定)
}


# 元データの地域が実際と違うとき、地域を直接指定する。
# ウルカヌスの祭壇(144812): 元データ(Planner・assets.xml とも)は地域にアルビオン(Celtic)も入れているが、アルビオン専用の 144813 が別にあり、
# v2.1 のデータでも 144812 はラティウム・アイギュプト(Roman;Egyptian)だけ。2026-11-17 ユーザー指示でアルビオンを外した
REGION_OVERRIDE = {
    144812: ["Roman", "Egyptian"],
}


# 実機(PS5)で確かめた建設費の合計。元データの constructionCosts が実際に納める材料と合わないときに使う
# 円形闘技場: 元データ(デナリウス75,000・木板250・瓦500・コンクリート310・大理石450・モザイク300)は、
# 工程I〜IVで実際に納める材料と合わない。wiki/splendor.md の工程の表(全フェーズを実機で確認済み)の合計にする
MEASURED_CONSTRUCTION = {
    3621: [
        ("デナリウス", 75000), ("木板", 250), ("コンクリート", 810), ("瓦", 600),
        ("大理石", 600), ("縄", 300), ("モザイク", 300), ("金", 60),
    ],
}


def construction(b, names):
    if b["guid"] in MEASURED_CONSTRUCTION:
        return [{"name": n, "amount": a} for n, a in MEASURED_CONSTRUCTION[b["guid"]]]
    return costs(b.get("constructionCosts"), names)


def radius_text(b, ranges):
    """範囲効果の範囲(tools/assets_building_ranges.py の決まり。範囲効果を持たない建物は空)"""
    if b["guid"] in MEASURED_STREET_DISTANCE:
        return f"基本距離{MEASURED_STREET_DISTANCE[b['guid']]}タイル（実機）"
    r = ranges[str(b["guid"])]["effect"]
    if not r:
        return ""
    if r["type"] == "Radius":
        return f"半径{r['value']:g}タイル"
    if r["type"] == "StreetDistance":
        # 基本距離: 砂利道でつないだときの距離(元データの値)。舗装道・大理石の道では、これより遠くまで届く
        return f"基本距離{r['value']:g}タイル"
    raise ValueError(f"未知の範囲の種類: {r['type']} (guid {b['guid']})")


# 資源を集める範囲の種類のゲーム内の呼び名(実機の「要件」の欄。2026-12-02 確認。養蜂場・馬追いはどちらも「農地」)
AREA_NAMES = {"Forest": "森", "Marsh": "湿地", "Embankment": "氾濫原", "Meadow": "農地", "Beehive": "農地"}


def gather_text(b, ranges):
    """資源を集める範囲と必要量(木こりなど)。例: 森 半径8タイル・必要量80"""
    g = ranges[str(b["guid"])]["gather"]
    if not g:
        return ""
    if g["areaType"] not in AREA_NAMES:
        raise ValueError(f"未知の集める範囲の種類: {g['areaType']} (guid {b['guid']})")
    return f"{AREA_NAMES[g['areaType']]} 半径{g['radius']:g}タイル・必要量{g['neededArea']:g}"


def range_cell(b, ranges):
    """範囲の欄。効果の範囲と集める範囲の両方を持つときは、区別のため効果の方に「効果」を付ける"""
    effect, gather = radius_text(b, ranges), gather_text(b, ranges)
    if effect and gather:
        return f"効果 {effect} ／ {gather}"
    return effect or gather


def icon_key(resolver, guid):
    """建物のアイコン名(icon_3d_ と拡張子を除いた部分)。アイコンが引けないときは空文字"""
    asset = resolver.get(guid)
    path = asset["v"].get("/Standard/IconFilename") if asset else ""
    name = Path(path).stem if path else ""
    return name.removeprefix("icon_3d_")


# 大理石の道は、費用が長さで決まる(建設費は /Cost/ItemsPerCost タイルごと)。維持費は1タイルあたりの値なので、実機の表示と同じ10タイル分にする
MARBLE_ROAD_GUID = 77947
# 名声の例は実機(PS5)の1つの島で測った値(2026-12-08)。計算式はデータに無い
# 注記のあとに付ける関連リンク(経済ガイドの「名声を装飾で上げる」の節)
MARBLE_ROAD_NOTE_LINK = {"text": "詳しくは経済ガイドへ", "href": "/guide/economy-guide#ornament-prestige"}
MARBLE_ROAD_NOTE = (
    "研究「税金街道」で建設費が半分になります。敷くと名声が増えますが、敷くほど1タイルあたりの増えは小さくなります"
    "（ある島での実機の例: 10タイルで+41、100タイルで+255、400タイルで+428）。"
)


def marble_road_fields(guid, resolver):
    """大理石の道の行だけに足す(上書きする)欄"""
    if guid != MARBLE_ROAD_GUID:
        return {}
    v = resolver.get(guid)["v"]
    maintenance = round(float(v["/MeshGraphStyle/MaintenancePerUnitLength"]) * 10, 2)
    return {
        "constructionUnit": f"{v['/Cost/ItemsPerCost']}タイルあたり",
        "maintenance": [{"name": "デナリウス", "amount": number(maintenance)}],
        "maintenanceUnit": "10タイルあたり",
        "note": MARBLE_ROAD_NOTE,
        "noteLink": MARBLE_ROAD_NOTE_LINK,
    }


def build_row(b, names, resolver, sizes, ranges):
    category = b.get("category")
    regions = [r for r in REGION_ORDER if r in REGION_OVERRIDE.get(b["guid"], b.get("regions") or [])]
    tiles = sizes.tiles(b["guid"])
    if not tiles:
        raise ValueError(f"占有マスが取れません: {b['guid']} ({sizes.size_problem(b['guid'])})")
    row = {
        "guid": str(b["guid"]),
        "name": ja(b.get("loca")),
        "nameEn": (b.get("loca") or {}).get("english", ""),
        "icon": icon_key(resolver, b["guid"]),
        "category": ja(category),
        "regions": [REGION_JA[r] for r in regions],
        "width": tiles[0],
        "height": tiles[1],
        "radius": range_cell(b, ranges),
        "placement": placement(b, resolver),
        "construction": construction(b, names),
        "maintenance": generalize_workforce(costs(b.get("maintenanceCosts"), names)),
    }
    if b["guid"] in FLOODPLAIN_FARM_SKILL:
        row["unlockSkill"] = FLOODPLAIN_FARM_SKILL[b["guid"]]
    row.update(marble_road_fields(b["guid"], resolver))
    return row


def merge_same_rows(rows):
    """地域以外の内容が全て同じ行を1つにまとめ、地域を並べる(ラティウム・アルビオン等)

    建物は回して置けるので、縦と横が入れ替わっているだけのサイズ(5x6 と 6x5)は同じものとして扱う。
    元データは地域ごとに縦横が逆に入っていることがある(市場: ラティウム 5x6・アルビオン 6x5。2026-11-25 ユーザー指摘)。
    まとめた行のサイズは、先に出てきた行(元データで先の建物)のまま。"""
    merged = {}
    for row in rows:
        content = {k: v for k, v in row.items() if k not in ("guid", "regions", "nameEn", "icon", "width", "height")}
        content["size"] = sorted([row["width"], row["height"]])
        key = json.dumps(content, ensure_ascii=False, sort_keys=True)
        if key in merged:
            first = merged[key]
            first["regions"] = [r for r in REGION_JA.values() if r in first["regions"] or r in row["regions"]]
        else:
            merged[key] = row
    return list(merged.values())


def sort_key_factory(rows):
    """分類・名前の順。ただし UPGRADE_ORDER の組は、先頭の建物の位置にアップグレード順でまとめる"""
    by_guid = {r["guid"]: r for r in rows}
    position = {}
    for group in UPGRADE_ORDER:
        members = [by_guid[str(g)] for g in group if str(g) in by_guid]
        if len(members) != len(group):
            raise ValueError(f"アップグレード順の建物が一覧にありません: {group}")
        head = members[0]
        for i, m in enumerate(members):
            position[m["guid"]] = (head["category"], head["name"], i)

    def key(r):
        return position.get(r["guid"]) or (r["category"], r["name"], 0, r["guid"])

    return key


def wanted(b):
    """載せる建物か(名前・分類・地域の有無は build_row のあとで見る)"""
    category = (b.get("category") or {}).get("english")
    if category in EXCLUDED_CATEGORIES or b["guid"] in EXCLUDED_GUIDS or b["guid"] in NOT_LISTED_GUIDS:
        return False
    return not any(part in (b.get("name") or "") for part in EXCLUDED_NAME_PARTS)


def main():
    resolver = Resolver()
    buildings = [b for b in load_buildings(resolver).values() if wanted(b)]
    names = product_names(load_products(resolver), load_population(resolver))
    sizes = BuildingSizes(resolver)
    ranges = load_building_ranges([b["guid"] for b in buildings], resolver)
    rows = []  # 名前・分類・地域のどれかが無いもの(スタンプ等、建物でないもの)は載せない
    for b in buildings:
        if not ja(b.get("loca")) or not ja(b.get("category")) or not (b.get("regions") or []):
            continue
        row = build_row(b, names, resolver, sizes, ranges)
        if row["regions"]:
            rows.append(row)
    rows = merge_same_rows(rows)
    rows.sort(key=sort_key_factory(rows))
    categories = sorted({r["category"] for r in rows if r["category"]})
    OUT.write_text(
        json.dumps({"categories": categories, "buildings": rows}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"建物 {len(rows)} 件 / 分類 {len(categories)} 種 -> {OUT}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as e:
        print(f"失敗: {e}", file=sys.stderr)
        sys.exit(1)
