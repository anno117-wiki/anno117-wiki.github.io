#!/usr/bin/env python3
"""商品需要逆引き(/wiki/needs-index)のデータを、ゲームの assets.xml から生成する。

入力 : assets.xml から作った住居・需要・商品（tools/assets_economy.py）
出力 : apps/wiki/docs/wiki/needs-index.json

- 載せるのは常にある需要だけ。効果を受けたときだけ現れる需要(IsOnlyAvailableThroughBuff)は載せない
- 行は分類、商品の日本語名の順。アイギュプトだけの商品は、後ろに日本語名の順でまとめる
- 住民層の札は ラティウム -> ローマ文化のアルビオン -> ケルト -> アイギュプト の順。
  アイギュプトだけの商品は、アイギュプトを先に並べる
- 日本語は単語間にゼロ幅スペース(U+200B)があるので除く
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_economy import load_needs, load_population, load_products  # noqa: E402
from assets_resolver import Resolver  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'needs-index.json'
ZW = '\u200b'
# 住居のGUID -> (層, 地域)。この順が、住民層の札の並び順になる
RESIDENCES = {
    3087: ('libertus', 'Roman'), 3141: ('plebeian', 'Roman'), 3142: ('equites', 'Roman'), 3145: ('patrician', 'Roman'),
    6475: ('plebeian', 'RomanCeltic'), 6514: ('equites', 'RomanCeltic'),
    6414: ('libertus', 'Celtic'), 6471: ('plebeian', 'Celtic'), 6472: ('equites', 'Celtic'),
    149684: ('thresher', 'Egyptian'), 150584: ('potter', 'Egyptian'), 150585: ('priestess', 'Egyptian'),
    150586: ('scribe', 'Egyptian'), 150587: ('gymnasiarch', 'Egyptian'),
}
# 分類の地域名は 'Roman Celtic'(空白あり)、札の地域名は 'RomanCeltic'
DEMAND_REGION = {'RomanCeltic': 'Roman Celtic'}
CATEGORY = {'Wonders': 'Wonder'}
# 行の並びに使う分類の順(ページのタブと同じ)
CATEGORY_ORDER = ['Food', 'Fashion', 'Household', 'Public', 'Culture', 'Boardgames', 'Wonder']


def ja(x: dict) -> str:
    return x['loca']['japanese'].replace(ZW, '')


def build() -> list[dict]:
    resolver = Resolver()
    residences = {r['guid']: r for r in load_population(resolver)['residences']}
    if set(residences) != set(RESIDENCES):
        sys.exit(f'住居が対応表と違う: 増減 {sorted(set(residences) ^ set(RESIDENCES))}')
    needs = {n['guid']: n for n in load_needs(resolver)['needs']}
    products = {p['guid']: p for p in load_products(resolver)['products']}

    index: dict[int, dict] = {}
    egyptian_only: set[str] = set()
    for guid, (tier, region) in RESIDENCES.items():
        for q in residences[guid]['needs']:
            if q['onlyThroughBuff']:
                continue
            need = needs[q['need']]
            key = need['product'] or need['guid']
            source = products.get(key, need)
            entry = index.setdefault(key, {
                'productGuid': str(key),
                'productNameEn': source['loca']['english'],
                'productNameJa': ja(source),
                'demands': [],
                'tiers': [],
            })
            if source.get('productionRegions') == ['Egyptian']:
                egyptian_only.add(entry['productGuid'])
            demand = {'region': DEMAND_REGION.get(region, region),
                      'category': CATEGORY.get(need['category'], need['category'])}
            if demand not in entry['demands']:
                entry['demands'].append(demand)
            entry['tiers'].append({'tier': tier, 'region': region})

    for entry in index.values():
        if entry['productGuid'] in egyptian_only:
            entry['tiers'].sort(key=lambda t: t['region'] != 'Egyptian')
    def order(entry: dict) -> tuple:
        if entry['productGuid'] in egyptian_only:
            return (1, 0, entry['productNameJa'])
        # 分類が2つある商品は、1つ目(ラティウム側)の分類の位置に置く
        return (0, CATEGORY_ORDER.index(entry['demands'][0]['category']), entry['productNameJa'])

    return sorted(index.values(), key=order)


def main() -> None:
    rows = build()
    OUT.write_text(json.dumps({'needsByProduct': rows}, ensure_ascii=False, indent=1) + '\n',
                   encoding='utf-8', newline='\n')
    print(f'逆引き {len(rows)}商品を出力 -> {OUT}')


if __name__ == '__main__':
    main()
