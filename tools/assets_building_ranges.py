"""assets.xml から、建物の範囲(範囲効果の範囲と、資源を集める範囲)を作るモジュール。

目的: 建物データページ(tools/build-building-specs.py)の範囲の欄を、Planner の写しから、
      実機の表示に合う決まりに置き換える(2026-12-01 ユーザー決定。実機の撮影は _local/ps5-captures/20261201-*)。

作る項目:
  load_building_ranges(guids) -> {guid(文字列): {'effect': {...} | None, 'gather': {...} | None}}
    effect: 範囲効果の範囲。{'type': 'Radius' | 'StreetDistance', 'value': float, 'source': 決めた理由}
    gather: 資源を集める範囲(採集する建物)。{'areaType': 'Forest' など, 'radius': float, 'neededArea': float}

範囲効果の範囲を出す建物(実機で、置いたあと選ぶと円が出るもの):
  1. 建物自身の効果 /Building/FunctionalEffects・/PublicService/PublicServiceEffect を持つ
  2. スキル(Tech)の効果で、効果(AdditionalFunctionalEffect)を足される
     ※ 専門家(アイテム)・祭り・守護神・決定などで足される分は数えない。専門家を配置しないかぎり実機に出ないため
       (専門家の無い大麦農場・製材所は円が出ない、スキルで効果を得た漁師小屋は半径22ほどの円が出る)
  3. 攻撃範囲を表示する(/Unit/ShowAttackRange。門・塔)
  4. 建設の制限範囲がある(/BuildingRestriction/RestrictionRadius。オフィキウム)
範囲の種類と値:
  4 があれば、それを最優先する(実機で円として出るのは制限範囲。総督のヴィラは効果が道で40、円は半径36ほど)。
  1・2 は、その効果の EffectScope で決める(Radius -> /EffectSource/RadiusDistance、StreetDistance -> StreetDistance)。
  建物自身の効果を、スキルで足される効果より優先する(見張り・医院は自前が StreetDistance、スキルが Radius)。
  EffectScope がそのどちらでもない(ObjectsInArea など)ときは、StreetDistance があればそれ、無ければ RadiusDistance。
  3 は RadiusDistance、4 は RestrictionRadius。

資源を集める範囲: /FreeAreaProductivity/InfluenceRadius と NeededArea(木こり 8・80。実機の円と「159/80」の表示に合う)。

使い方:
    from assets_building_ranges import load_building_ranges
    ranges = load_building_ranges(['2955', '2878'])
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_effects import load_effects  # noqa: E402
from assets_resolver import Resolver  # noqa: E402

OWN_EFFECT = re.compile(r'/Building/FunctionalEffects/Item\[\d+\]/FunctionalEffect')
ADDED_EFFECT = re.compile(r'.*AdditionalFunctionalEffect(/Item\[\d+\]/FunctionalEffect)?')


def _num(s) -> float | None:
    try:
        n = float(s)
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None


def _tech_granted_effects(resolver: Resolver, effects: dict) -> dict[str, set[str]]:
    """スキル(Tech)が参照する効果のうち、効果を足すバフを持つもの -> {建物 GUID: 足される効果の GUID}"""
    tech_effects = set()
    for guid, el in resolver.raw.items():
        if resolver.template_of(guid) != 'Tech':
            continue
        for node in el.iter():
            text = (node.text or '').strip()
            if text in effects:
                tech_effects.add(text)
    granted: dict[str, set[str]] = {}
    for e in tech_effects:
        added = set()
        for buff in effects[e]['buffs']:
            asset = resolver.get(int(buff))
            if not asset:
                continue
            added |= {str(v) for k, v in asset['v'].items() if ADDED_EFFECT.fullmatch(k) and v}
        if not added:
            continue
        for target in effects[e]['targets']:
            granted.setdefault(str(target), set()).update(added)
    return granted


def _effect_range(v: dict, scopes: list[str]) -> dict | None:
    radius = _num(v.get('/EffectSource/RadiusDistance'))
    street = _num(v.get('/EffectSource/StreetDistance'))
    for scope in scopes:
        if scope == 'Radius' and radius:
            return {'type': 'Radius', 'value': radius}
        if scope == 'StreetDistance' and street:
            return {'type': 'StreetDistance', 'value': street}
    if scopes:
        if street:
            return {'type': 'StreetDistance', 'value': street}
        if radius:
            return {'type': 'Radius', 'value': radius}
    return None


def building_range(guid: int, resolver: Resolver, effects: dict, granted: dict[str, set[str]]) -> dict:
    asset = resolver.get(guid)
    if not asset:
        raise KeyError(f'資産がありません: {guid}')
    v = asset['v']

    def scopes_of(effect_ids) -> list[str]:
        return [effects[e]['scope'] for e in sorted(effect_ids) if e in effects]

    own = {str(s) for k, s in v.items() if OWN_EFFECT.fullmatch(k) and s}
    if v.get('/PublicService/PublicServiceEffect'):
        own.add(str(v['/PublicService/PublicServiceEffect']))
    effect = None
    # 建設の制限範囲を最優先する。実機で出る円はこちら(総督のヴィラ: 効果は道で40だが、円は半径36ほど。2026-12-01 ユーザー目測)
    if _num(v.get('/BuildingRestriction/RestrictionRadius')):
        effect = {'type': 'Radius', 'value': _num(v['/BuildingRestriction/RestrictionRadius']), 'source': 'restriction'}
    for source, ids in (('own', own), ('tech', granted.get(str(guid), set()))):
        if effect:
            break
        found = _effect_range(v, scopes_of(ids))
        if found:
            effect = {**found, 'source': source}
    if not effect and v.get('/Unit/ShowAttackRange') == '1' and _num(v.get('/EffectSource/RadiusDistance')):
        effect = {'type': 'Radius', 'value': _num(v['/EffectSource/RadiusDistance']), 'source': 'attack'}

    gather = None
    influence = _num(v.get('/FreeAreaProductivity/InfluenceRadius'))
    if influence:
        gather = {
            'areaType': v.get('/FreeAreaProductivity/FreeAreaType') or '',
            'radius': influence,
            'neededArea': _num(v.get('/FreeAreaProductivity/NeededArea')),
        }
    return {'effect': effect, 'gather': gather}


def load_building_ranges(guids, resolver: Resolver | None = None) -> dict[str, dict]:
    """指定した建物の範囲。全資産を走査してスキルの効果を集めるので、1回の呼び出しでまとめて引く"""
    resolver = resolver or Resolver()
    effects = load_effects(resolver)
    granted = _tech_granted_effects(resolver, effects)
    return {str(g): building_range(int(g), resolver, effects, granted) for g in guids}
