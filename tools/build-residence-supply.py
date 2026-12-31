#!/usr/bin/env python3
"""生産建物1棟で住居何軒ぶんの需要を賄えるか(/wiki/residence-supply)のデータを、ゲームの assets.xml から生成する。

入力 : assets.xml から作った住居・需要・商品・工場（tools/assets_economy.py・assets_factories.py）
       packages/shared/public/productions/（商品アイコンの名前を引くだけ）
出力 : apps/wiki/docs/wiki/residence-supply.json

- 軒数 = (60 ÷ 生産時間 × 産出量) ÷ (住居1軒の消費量 × 難易度の倍率)。端数は切り捨て
- 消費量の単位は t/min（2026-12-31 にユーザーが確認）
- 消費量の値が無い需要(公共施設など)は載せない
- 商品は需要tier順。需要tier = 常に必要になる最初の住民層（効果時だけの需要は数えない。
  効果時だけの商品は、効果時に現れる最初の住民層）。同じ住民層の中は 食料 -> 衣服 -> 家財 -> 文化
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aegyptus_icons import icon_name  # noqa: E402
from assets_economy import load_needs, load_population, load_products  # noqa: E402
from assets_factories import load_production  # noqa: E402
from assets_resolver import Resolver  # noqa: E402
from assets_texts import load_texts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRODUCTIONS = ROOT / 'packages' / 'shared' / 'public' / 'productions'
THUMBS = ROOT / 'apps' / 'wiki' / 'docs' / 'public' / 'icons' / 'goods-thumb'
OUT = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'residence-supply.json'
ZW = '\u200b'

# (表のID, 住居のGUID)。ページの見出し(residence-supply.md)は、この ID で表を呼ぶ
TABLES = [
    ('latium', [3087, 3141, 3142, 3145]),
    ('albion', [6414, 6471, 6472]),
    ('albion-roman', [6475, 6514]),
    ('aegyptus', [149684, 150584, 150585]),
    ('aegyptus-greco-roman', [150586, 150587]),
]
CATEGORY_ORDER = ['Food', 'Fashion', 'Household', 'Culture']
# 難易度「需要の消費」の段階（assets.xml の NeedConsumption のタグ名。低い順）
LEVEL_TAGS = ['Low', 'Medium', 'High', 'VeryHigh']
# 消費量は丸めた値なので、64.998 のような軒数は 65 と数える
TOLERANCE = 0.01


def houses(rate: float, seconds: float, amount: float, factor: float) -> int:
    """建物1棟の毎分の生産量で、需要を賄える住居の軒数"""
    return math.floor(60 / seconds * amount / (rate * factor) + TOLERANCE)


def tier_of(cells: list) -> int:
    """cells は住民層の順の [(消費量, 効果時だけか) または None]。需要tierの位置を返す"""
    always = [i for i, c in enumerate(cells) if c and not c[1]]
    return always[0] if always else next(i for i, c in enumerate(cells) if c)


def ja(x: dict) -> str:
    return x['loca']['japanese'].replace(ZW, '')


def consumption_levels(resolver: Resolver) -> list[dict]:
    """難易度「需要の消費」の段階の名前と倍率"""
    texts = load_texts('japanese')
    for asset in resolver.raw.values():
        node = asset.find('.//NeedConsumption/Low/ConsumptionFactor/../..')
        if node is None:
            continue
        return [{'label': texts[int(node.findtext(f'{tag}/ValueName'))].replace(ZW, ''),
                 'factor': float(node.findtext(f'{tag}/ConsumptionFactor'))} for tag in LEVEL_TAGS]
    sys.exit('難易度「需要の消費」の倍率(NeedConsumption)が assets.xml に見つからない')


def building_icons() -> dict[int, str]:
    """生産建物のGUID -> 商品アイコンの名前（計算機の商品一覧と生産チェーンから引く）"""
    goods = json.loads((PRODUCTIONS / 'list.json').read_text(encoding='utf-8'))['goods']
    out = {}
    for good in goods:
        for stem in good['files'].values():
            chain = json.loads((PRODUCTIONS / f'{stem}.json').read_text(encoding='utf-8'))
            out.setdefault(int(chain['guid']), good['icon'])
    return out


def production_of(factories: list[dict], product: int, icons: dict[int, str]) -> tuple[float, float, str]:
    """商品を作る建物の (生産時間, 産出量, アイコン名)。建物で時間や量が違えば、表にできないので止める"""
    made = [(f, o['amount']) for f in factories for o in f['outputs'] if o['product'] == product]
    kinds = {(f['cycleTime'], amount) for f, amount in made}
    if len(kinds) != 1:
        sys.exit(f'商品 {product} の生産時間・産出量が1通りでない: {sorted(kinds)}')
    icon = next((icons[f['guid']] for f, _ in made if f['guid'] in icons), None)
    if icon and icon.startswith('aegyptus_'):
        icon = icon_name(icon)  # アイギュプト専用の商品は、wiki ではゲーム由来の名前の絵を使う
    if not icon or not (THUMBS / f'{icon}.webp').exists():
        sys.exit(f'商品 {product} のアイコンが見つからない: {icon}')
    seconds, amount = kinds.pop()
    return seconds, amount, icon


def build() -> dict:
    resolver = Resolver()
    population = load_population(resolver)
    residences = {r['guid']: r for r in population['residences']}
    listed = {guid for _, guids in TABLES for guid in guids}
    if set(residences) != listed:
        sys.exit(f'住居が対応表と違う: 増減 {sorted(set(residences) ^ listed)}')
    levels = {lv['guid']: lv for lv in population['populationLevels']}
    needs = {n['guid']: n for n in load_needs(resolver)['needs']}
    products = {p['guid']: p for p in load_products(resolver)['products']}
    factories = [f for f in load_production(resolver)['factories'] if f['inBuildMenu']]
    icons = building_icons()
    consumption = consumption_levels(resolver)

    tables = []
    for table_id, guids in TABLES:
        rows: dict[int, dict] = {}  # 商品 -> {'category', 'cells'}
        for position, guid in enumerate(guids):
            for q in residences[guid]['needs']:
                if q['consumptionRate'] is None:
                    continue
                need = needs[q['need']]
                row = rows.setdefault(need['product'], {'category': need['category'], 'cells': [None] * len(guids)})
                row['cells'][position] = (q['consumptionRate'], q['onlyThroughBuff'])

        tiers = [ja(levels[residences[g]['populationLevel']]) for g in guids]
        groups = [{'tier': name, 'goods': []} for name in tiers]
        # sorted は安定なので、同じ分類の中はゲームの需要の並びのまま
        for product, row in sorted(rows.items(), key=lambda kv: CATEGORY_ORDER.index(kv[1]['category'])):
            seconds, amount, icon = production_of(factories, product, icons)
            groups[tier_of(row['cells'])]['goods'].append({
                'name': ja(products[product]),
                'icon': icon,
                'seconds': int(seconds),
                'cells': [None if c is None else {
                    'houses': [houses(c[0], seconds, amount, lv['factor']) for lv in consumption],
                    'buffOnly': c[1],
                } for c in row['cells']],
            })
        tables.append({'id': table_id, 'tiers': tiers, 'groups': [g for g in groups if g['goods']]})
    return {'levels': [lv['label'] for lv in consumption], 'tables': tables}


def main() -> None:
    data = build()
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    count = sum(len(g['goods']) for t in data['tables'] for g in t['groups'])
    print(f'{OUT.name}: {len(data["tables"])}表・{count}行')


if __name__ == '__main__':
    main()
