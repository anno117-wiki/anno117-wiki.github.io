#!/usr/bin/env python3
"""アイテムごとの入手先の区分を作る（アイテム一覧の「入手先」絞り込み用）。

入力 : _local/anno-official-data/v3.0.2-steam/assets.xml （取得先の元データ。取引・契約・撃破ドロップ・祭り・来訪者・スキルの報酬は tools/assets_item_sources.py、クエスト・栄誉の殿堂は tools/assets_quest_sources.py）
       （アイテムの GUID の一覧も assets.xml から。tools/assets_items.py。2026-12-21 までは Planner の item_catalog.json）
       packages/shared/public/data/items-full.json （アイテムの一覧。guid の突き合わせ先と、表示用の取得先の文）
       _local/anno-official-data/official_master.csv （祭りの名前）
出力 : apps/wiki/docs/wiki/item-source-kinds.json   {guid: [区分, ...]}
       apps/wiki/docs/wiki/item-trade-chances.json  {guid: {交易商の名前: 取引1回でそのアイテムが出る確率(0〜1)}}（元データの取引のみ。カエシリアは固定の品なので無い）
       apps/wiki/docs/wiki/item-source-owners.json  {guid: {区分: [相手の名前, ...]}}
         相手 = 取引・契約・撃破ドロップの交易商など、祭りの名前（「どの相手から入るか」の絞り込み用）

なぜ元データから作るか:
  items-full.json の取得先は、確率つきの取得先が11件以上ある項目を
  「多数の交易商・祭りからランダム入手（低確率）」の1文に畳んである。畳まれた項目の内訳（取引・契約・撃破・来訪者・祭り）は
  文から読めないので、絞り込みに使う区分は、元データの kind から作る。

区分は、表示用の取得先の文から作ったものとも合わせる（元データに無い区分があれば足す）。
元データとの食い違いは、画面に出して知らせる。

実行: python tools/build-item-source-kinds.py   （元データは Windows の開発PCの _local/ にだけある）
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_item_sources import load_item_sources  # noqa: E402
from assets_items import load_item_catalog  # noqa: E402
from assets_quest_sources import HIDDEN_QUESTS, load_quest_and_fame_sources  # noqa: E402
from assets_resolver import DATA_DIR, Resolver  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ROOT / 'packages' / 'shared' / 'public' / 'data' / 'items-full.json'
OUT = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'item-source-kinds.json'
OUT_OWNERS = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'item-source-owners.json'
OUT_CHANCES = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'item-trade-chances.json'
MASTER = ROOT / '_local' / 'anno-official-data' / 'official_master.csv'

# 絞り込みの選択肢の並び（apps/wiki/docs/wiki/items.data.ts の SOURCE_KIND_ORDER と同じ）
KIND_ORDER = [
    '来訪者イベントの報酬', '取引', '契約', '敵の撃破ドロップ',
    'スキルの報酬', 'クエストの報酬', '祭りの報酬', '栄誉の殿堂',
]
CATALOG_KIND = {
    'visitors': '来訪者イベントの報酬',
    'trader': '取引',
    'contract': '契約',
    'shipDrop': '敵の撃破ドロップ',
    'rival': '敵の撃破ドロップ',
    'research': 'スキルの報酬',
    'quest': 'クエストの報酬',
    'festival': '祭りの報酬',
    'hallOfFame': '栄誉の殿堂',
}


# 相手の名前。アイテム一覧の取得先の文（「ウァレリアとの取引」など）と同じ表記にそろえる。
# 元データには、キャンペーン専用の交易商（ユリア・アウグスタ）、皇帝（ユリア）、ライバル（契約の相手）も入っているが、
# 取得先の文には出していないので、ここにも入れない（入れると、文と絞り込みが食い違う）。
NPC_NAME = {
    27079: 'マンクス', 27124: 'コルヴィヌス', 32777: 'ディアナ', 32778: 'ウァレリア（ラティウム）', 153068: 'ウァレリア（アイギュプト）',
    37494: 'ウォアダ', 37495: 'カエソ', 145051: 'カエシリア', 153067: 'ヘロン地方長官',
    153069: 'カシュタのカンディス', 31637: 'カリドゥス',
}
OWNER_KIND = {'trader': '取引', 'contract': '契約', 'shipDrop': '敵の撃破ドロップ', 'festival': '祭りの報酬'}
TEXT_SUFFIX = {'取引': 'との取引', '契約': 'との契約', '敵の撃破ドロップ': 'との撃破ドロップ', '祭りの報酬': 'の報酬'}
# ウァレリアは、元データに2人いる（32778 はラティウムの交易商、153068 はアイギュプトの交易商。AllowedRegions で確認）。
# 取得先の文は両方を「ウァレリア」と書くので、絞り込みでは地域を付けて分ける。文から拾う名前は、地域が分からないので入れない
# （元データの相手で足りる。文にだけあるウァレリアは無いことを確認済み）
UNSPLIT_TEXT_NAMES = {'ウァレリア'}
# 取得先の文に出ていない祭り（元データにあるが、名前が公式データに無いもの）は入れない


def festival_names() -> dict[int, str]:
    import csv
    names: dict[int, str] = {}
    for row in csv.DictReader(MASTER.open(encoding='utf-8')):
        if row.get('template') == 'Festival' and row.get('officialJA'):
            names[int(row['\ufeffguid'])] = row['officialJA'].replace('\u200b', '')
    return names


def owners_from_text(source: str) -> tuple[str, str] | None:
    """表示用の取得先の文（「ウァレリアとの取引（1.018%）」）から、区分と相手の名前を取り出す"""
    s = re.sub(r'（[^（）]*%）$', '', source)
    s = re.sub(r'（(並|良|最高)）$', '', s)
    for kind, suffix in TEXT_SUFFIX.items():
        if s.endswith(suffix) and not s.startswith(('来訪者', 'スキル', 'クエスト')):
            return kind, s[: -len(suffix)]
    return None


def kind_from_text(source: str) -> str | None:
    """表示用の取得先の文から区分を決める（畳んだ文は、内訳が分からないので None）"""
    s = re.sub(r'（[\d.]+%）$', '', source)
    if s.startswith('来訪者イベント'):
        return '来訪者イベントの報酬'
    if 'との取引' in s:
        return '取引'
    if 'との契約' in s:
        return '契約'
    if 'との撃破ドロップ' in s or s.endswith('を撃破'):
        return '敵の撃破ドロップ'
    if s.startswith('スキル「'):
        return 'スキルの報酬'
    if s.startswith('クエスト'):
        return 'クエストの報酬'
    if '祭の報酬' in s:
        return '祭りの報酬'
    if s.startswith('栄誉の殿堂'):
        return '栄誉の殿堂'
    return None


def main() -> int:
    try:
        R = Resolver()
    except FileNotFoundError as e:
        print(f'[ERROR] 元データがありません: {e}\n  （{DATA_DIR} は Windows の開発PCにだけあります）', file=sys.stderr)
        return 1
    # アイテムの一覧も取得先も、すべて assets.xml から（クエスト・栄誉の殿堂も）。解決器は1つを使い回す
    guids = [it['guid'] for it in load_item_catalog(R)['items']]
    from_assets = load_item_sources(R)
    extra = load_quest_and_fame_sources(from_assets, R)
    catalog = [{'guid': g, 'sources': from_assets.get(g, [])
                + [s for s in extra.get(g, []) if not (s['kind'] == 'quest' and s['owner'] in HIDDEN_QUESTS)]}
               for g in guids]
    kinds_by_guid: dict[str, set[str]] = {}
    unknown_kinds: set[str] = set()
    for it in catalog:
        ks = kinds_by_guid.setdefault(str(it['guid']), set())
        for s in it.get('sources', []):
            k = CATALOG_KIND.get(s['kind'])
            if k:
                ks.add(k)
            else:
                unknown_kinds.add(s['kind'])
    if unknown_kinds:
        print(f'[注意] 区分に対応しない元データの kind があります: {sorted(unknown_kinds)}')

    festivals = festival_names()
    owners_by_guid: dict[str, dict[str, set[str]]] = {}
    chances_out: dict[str, dict[str, float]] = {}
    for it in catalog:
        d = owners_by_guid.setdefault(str(it['guid']), {})
        for s in it.get('sources', []):
            if s['kind'] == 'trader' and s['owner'] in NPC_NAME:
                c = chances_out.setdefault(str(it['guid']), {})
                c[NPC_NAME[s['owner']]] = max(c.get(NPC_NAME[s['owner']], 0), s['chance'])
            kind = OWNER_KIND.get(s['kind'])
            if not kind:
                continue
            name = festivals.get(s['owner']) if kind == '祭りの報酬' else NPC_NAME.get(s['owner'])
            if name:
                d.setdefault(kind, set()).add(name)

    items = json.loads(ITEMS.read_text(encoding='utf-8'))
    owners_out: dict[str, dict[str, list[str]]] = {}
    result: dict[str, list[str]] = {}
    only_text: list[str] = []      # 表示の文にあって、元データに無い区分
    no_catalog: list[str] = []
    for item in items:
        guid = str(item['guid'])
        from_text = {k for k in map(kind_from_text, item.get('source') or []) if k}
        if guid not in kinds_by_guid:
            no_catalog.append(guid)
        from_catalog = kinds_by_guid.get(guid, set())
        extra = from_text - from_catalog
        if extra and guid in kinds_by_guid:
            only_text.append(f'{guid} {item.get("nameJa")}: {sorted(extra)}')
        merged = from_catalog | from_text
        result[guid] = [k for k in KIND_ORDER if k in merged]
        owners = {k: set(v) for k, v in owners_by_guid.get(guid, {}).items()}
        for source in item.get('source') or []:
            parsed = owners_from_text(source)
            if parsed and parsed[1] not in UNSPLIT_TEXT_NAMES:
                owners.setdefault(parsed[0], set()).add(parsed[1])
        if owners:
            owners_out[guid] = {k: sorted(owners[k]) for k in KIND_ORDER if k in owners}

    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    OUT_OWNERS.write_text(json.dumps(owners_out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    # 相手の並びは NPC_NAME の順にそろえる（毎回同じ並びにして、差分を小さくする）
    npc_order = list(NPC_NAME.values())
    chances_out = {g: dict(sorted(c.items(), key=lambda kv: npc_order.index(kv[0]))) for g, c in chances_out.items()}
    OUT_CHANCES.write_text(json.dumps(chances_out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    names = sorted({n for v in owners_out.values() for ns in v.values() for n in ns})
    print(f'{OUT_OWNERS.relative_to(ROOT)}: {len(owners_out)}件・相手 {len(names)}種')
    counts = {k: sum(1 for v in result.values() if k in v) for k in KIND_ORDER}
    print(f'{OUT.relative_to(ROOT)}: {len(result)}件')
    for k, n in counts.items():
        print(f'  {k}: {n}')
    print(f'区分が空の項目: {sum(1 for v in result.values() if not v)}件 / 元データに無い項目: {len(no_catalog)}件')
    if only_text:
        print(f'[注意] 表示の文にだけある区分（元データに無い）: {len(only_text)}件')
        for line in only_text[:20]:
            print('  ' + line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
