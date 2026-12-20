#!/usr/bin/env python3
"""アイテムごとの入手先の区分を作る（アイテム一覧の「入手先」絞り込み用）。

入力 : _local/anno-official-data/v3.0.1-planner/item_catalog.json （取得先の元データ。種類 kind つき）
       packages/shared/public/data/items-full.json （アイテムの一覧。guid の突き合わせ先と、表示用の取得先の文）
出力 : apps/wiki/docs/wiki/item-source-kinds.json  {guid: [区分, ...]}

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

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / '_local' / 'anno-official-data' / 'v3.0.1-planner' / 'item_catalog.json'
ITEMS = ROOT / 'packages' / 'shared' / 'public' / 'data' / 'items-full.json'
OUT = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'item-source-kinds.json'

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
    if not CATALOG.exists():
        print(f'[ERROR] 元データがありません: {CATALOG}\n  （_local/ は Windows の開発PCにだけあります）', file=sys.stderr)
        return 1
    catalog = json.loads(CATALOG.read_text(encoding='utf-8'))
    catalog = catalog if isinstance(catalog, list) else next(v for v in catalog.values() if isinstance(v, list))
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

    items = json.loads(ITEMS.read_text(encoding='utf-8'))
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

    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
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
