#!/usr/bin/env python3
"""アイギュプトの住民層ごとの需要を、ゲームの assets.xml から生成する。

入力 : assets.xml から作った人口層・住居・需要・商品（tools/assets_economy.py）
出力 : apps/wiki/docs/wiki/population-aegyptus.json
         tiers      : 層ごとの全需要と、1つ下の層から増える需要(住民層ページ用)

- 層の順序は residences の upgrades(昇格先)から作る(麦打ち人 -> 陶工 -> 奉唱巫女、麦打ち人 -> 書記 -> ギムナシアリコス)
- 上位の層は下位の層の需要も消費する(住民層ページの「上位互換消費」)
- 商品需要逆引き(needs-index.json)は tools/build-needs-index.py が作る
- 日本語は単語間にゼロ幅スペース(U+200B)があるので除く
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_economy import load_needs, load_population, load_products  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'population-aegyptus.json'
ZW = '​'
CATEGORY_JA = {'Food': '食料', 'Fashion': 'ファッション', 'Household': '家庭', 'Public': '公共サービス', 'Culture': '文化', 'Wonders': '驚異'}
CATEGORY_ORDER = list(CATEGORY_JA)

TIER_KEY = {149681: 'thresher', 150510: 'potter', 150511: 'priestess', 150534: 'scribe', 150542: 'gymnasiarch'}


def ja(x: dict) -> str:
    return x['loca']['japanese'].replace(ZW, '')


def main() -> None:
    pop = load_population()  # assets.xml から作る(Planner の population.json と同じ形)
    needs = {n['guid']: n for n in load_needs()['needs']}
    products = {p['guid']: p for p in load_products()['products']}
    levels = {x['guid']: x for x in pop['populationLevels']}
    residences = {r['guid']: r for r in pop['residences'] if 'Egyptian' in r['regions']}
    by_level = {r['populationLevel']: r for r in residences.values()}
    if set(by_level) != set(TIER_KEY):
        sys.exit(f'想定外の層: {sorted(by_level)}')

    def need_name(n: dict) -> str:
        return ja(products[n['product']]) if n.get('product') in products else ja(n)

    def need_set(r: dict) -> list[int]:
        return [q['need'] for q in r['needs']]

    # 昇格の元(1つ下の層)を求める
    parent = {}
    for r in residences.values():
        for up in r['upgrades']:
            parent[residences[up]['populationLevel']] = r['populationLevel']

    tiers = []
    for lv_guid, r in sorted(by_level.items(), key=lambda kv: levels[kv[0]]['tier']):
        below = set(need_set(by_level[parent[lv_guid]])) if lv_guid in parent else set()
        def group(ids):
            out: dict[str, list[str]] = {}
            for i in ids:
                n = needs[i]
                out.setdefault(n['category'], []).append(need_name(n))
            return [{'category': CATEGORY_JA[c], 'names': out[c]} for c in CATEGORY_ORDER if c in out]
        tiers.append({
            'key': TIER_KEY[lv_guid],
            'nameJa': ja(levels[lv_guid]),
            'parent': TIER_KEY[parent[lv_guid]] if lv_guid in parent else None,
            'all': group(need_set(r)),
            'added': group([i for i in need_set(r) if i not in below]),
        })

    OUT.write_text(json.dumps({'source': 'ゲーム内データ(アップデート3.0)', 'tiers': tiers},
                              ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(tiers)}層を出力 -> {OUT}')


if __name__ == '__main__':
    main()
