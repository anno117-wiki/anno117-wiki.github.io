"""assets.xml から、アイテムの入手先(確率つきの抽選分)を作るモジュール。

目的: 生成スクリプトが読む Planner の item_catalog.json の sources を、ゲームの assets.xml に置き換える。
      Planner の確率は、抽選プールの「何も出ない枠」(重みだけあってアイテムが無い枠。契約の報酬プールにある)を数えていない。
      ここでは、枠の重みをすべて数えて確率を出す。

作る入手先(1件ごとの dict):
  {'kind': 'trader',     'owner': 商人のGUID,    'pool': 取引の品物のプール, 'chance': 確率}
  {'kind': 'contract',   'owner': 商人のGUID,    'pool': 契約の報酬プール, 'chance': 確率, 'tier': 0(並)/1(良)/2(最高)}
  {'kind': 'shipDrop',   'owner': 商人のGUID,    'pool': 撃破の報酬プール, 'chance': 確率}
  {'kind': 'festival',   'owner': 祭りのGUID,    'pool': 祭りの報酬プール, 'chance': 確率}
  {'kind': 'visitors',   'owner': 来訪者の設定,   'pool': レア度ごとのプール, 'chance': 確率, 'rarity': 'Legendary' など}
  {'kind': 'research',   'owner': 研究のGUID,    'pool': 研究の報酬プール, 'chance': 確率}
  {'kind': 'rival',      'owner': ライバルのGUID}   (ライバルを倒すと確実に手に入る)

XML での探し方:
  - 商人(Participant)  /Trader/OfferedItems、/ContractProvider/ItemRewards/Item[n]/ItemRewardPool(n=0,1,2 が並・良・最高)、
                       /Participant/ShipDropRewardPool、ライバルは /Participant/ItemGainedWhenDefeated
  - 祭り(Festival)     /Festival/ItemRewardPool
  - 来訪者(VisitorsConfig) /VisitorsConfig/VisitorPools/Item[n]/{Rarity,Pool}。レア度ごとのプールは、中のアイテムが等確率
  - 研究(Tech)         /Tech/Rewards/Items/Item[n]/ItemAsset
  - 抽選プール(RewardPool) /RewardPool/ItemsPool/Item[n]/{ItemLink,Weight}。Weight の省略は /RewardPool/ItemsPool/Weight (既定 1)。
                       ItemLink が別のプールなら、その中の確率を掛ける。ItemLink が無い枠は「何も出ない」
  - 総称(AssetPool)    /AssetPool/AssetList/Item[n]/Asset。等確率

使い方:
    from assets_item_sources import load_item_sources
    sources = load_item_sources()      # {アイテムのGUID: [入手先, ...]}
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_items import ITEM_TEMPLATES  # noqa: E402
from assets_resolver import Resolver  # noqa: E402

POOL_ITEM = re.compile(r'/RewardPool/ItemsPool/Item\[(\d+)\]/(\w+)')
CONTRACT_REWARD = re.compile(r'/ContractProvider/ItemRewards/Item\[(\d+)\]/ItemRewardPool')
TECH_REWARD = re.compile(r'/Tech/Rewards/Items/Item\[(\d+)\]/ItemAsset')
VISITOR_POOL = re.compile(r'/VisitorsConfig/VisitorPools/Item\[(\d+)\]/(Rarity|Pool)')


class ItemSources:
    def __init__(self, resolver: Resolver | None = None) -> None:
        self.R = resolver or Resolver()
        self._memo: dict[int, dict[int, float]] = {}

    def pool_chances(self, guid: int, depth: int = 0) -> dict[int, float]:
        """プールを1回引いたとき、アイテムごとに出る確率。アイテム以外(商品など)は含めない"""
        if guid in self._memo:
            return self._memo[guid]
        r = self.R.get(guid)
        out: dict[int, float] = {}
        if r is None or depth > 8:
            return out
        tpl, v = r['template'], r['v']
        if tpl in ITEM_TEMPLATES:
            out = {guid: 1.0}
        elif tpl == 'AssetPool':
            members = [int(x) for k, x in sorted(v.items()) if k.endswith('/Asset')]
            for m in members:
                for item, p in self.pool_chances(m, depth + 1).items():
                    out[item] = out.get(item, 0.0) + p / len(members)
        elif tpl == 'RewardPool':
            default_weight = float(v.get('/RewardPool/ItemsPool/Weight', '1'))
            entries: dict[int, dict[str, str]] = {}
            for k, x in v.items():
                m = POOL_ITEM.fullmatch(k)
                if m:
                    entries.setdefault(int(m.group(1)), {})[m.group(2)] = x
            weights = {i: float(e['Weight']) if e.get('Weight') not in (None, '') else default_weight for i, e in entries.items()}
            total = sum(weights.values())
            for i, e in entries.items():
                link = e.get('ItemLink')
                if not link or total <= 0:
                    continue  # アイテムの無い枠は「何も出ない」。重みだけ合計に数える
                for item, p in self.pool_chances(int(link), depth + 1).items():
                    out[item] = out.get(item, 0.0) + weights[i] / total * p
        self._memo[guid] = out
        return out


def _indexed(v: dict, pattern: re.Pattern) -> list[tuple[int, str, str]]:
    found = []
    for k, x in v.items():
        m = pattern.fullmatch(k)
        if m:
            found.append((int(m.group(1)), m.group(2) if m.lastindex and m.lastindex > 1 else '', x))
    return sorted(found)


def load_item_sources(resolver: Resolver | None = None) -> dict[int, list[dict]]:
    S = ItemSources(resolver)
    R = S.R
    out: dict[int, list[dict]] = {}

    def add(pool: int, base: dict) -> None:
        for item, chance in S.pool_chances(pool).items():
            if chance <= 0:
                continue  # 重みが 0 の枠は、出ないので入手先にしない
            out.setdefault(item, []).append({**base, 'pool': pool, 'chance': chance})

    for guid in R.raw:
        tpl = R.template_of(guid)
        if tpl is None:
            continue
        r = R.get(guid)
        v = r['v']
        if tpl.startswith('Participant'):
            if v.get('/Trader/OfferedItems'):
                add(int(v['/Trader/OfferedItems']), {'kind': 'trader', 'owner': guid})
            for n, _, pool in _indexed(v, CONTRACT_REWARD):
                add(int(pool), {'kind': 'contract', 'owner': guid, 'tier': n})
            if v.get('/Participant/ShipDropRewardPool'):
                add(int(v['/Participant/ShipDropRewardPool']), {'kind': 'shipDrop', 'owner': guid})
            if v.get('/Participant/ItemGainedWhenDefeated'):
                out.setdefault(int(v['/Participant/ItemGainedWhenDefeated']), []).append({'kind': 'rival', 'owner': guid})
        elif tpl == 'Festival' and v.get('/Festival/ItemRewardPool'):
            add(int(v['/Festival/ItemRewardPool']), {'kind': 'festival', 'owner': guid})
        elif tpl == 'Tech':
            for _, _, pool in _indexed(v, TECH_REWARD):
                add(int(pool), {'kind': 'research', 'owner': guid})
        elif v.get('/VisitorsConfig/VisitorPools/Item[0]/Pool'):
            rarity: dict[int, str] = {}
            pools: dict[int, str] = {}
            for n, key, x in _indexed(v, VISITOR_POOL):
                (rarity if key == 'Rarity' else pools)[n] = x
            for n, pool in pools.items():
                add(int(pool), {'kind': 'visitors', 'owner': guid, 'rarity': rarity.get(n)})
    return out


if __name__ == '__main__':
    src = load_item_sources()
    print(f'入手先のあるアイテム {len(src)}件・入手先 {sum(len(x) for x in src.values())}件')
