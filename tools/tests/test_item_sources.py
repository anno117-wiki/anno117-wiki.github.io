"""抽選プールの確率（assets_item_sources.ItemSources.pool_chances）。

守ること: 契約の報酬プールの「何も出ない枠」（重みだけあってアイテムが無い枠）も、重みの合計に数える。
Planner はこれを数えておらず、契約の確率が2〜10倍になっていた（2026-12-21 に発覚）。
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_item_sources import ItemSources  # noqa: E402
from fake_resolver import FakeResolver  # noqa: E402

ITEM_A, ITEM_B, ITEM_C = 1, 2, 3


def item(guid: int) -> tuple[str, dict, str]:
    return ('Item', {}, f'item {guid}')


def reward_pool(*slots: tuple[int | None, str | None], default_weight: str | None = None) -> tuple[str, dict, str]:
    """slots: (ItemLink または None（何も出ない枠）, Weight または None（省略）)"""
    values: dict[str, str] = {}
    if default_weight is not None:
        values['/RewardPool/ItemsPool/Weight'] = default_weight
    for i, (link, weight) in enumerate(slots):
        values[f'/RewardPool/ItemsPool/Item[{i}]/ItemLink'] = '' if link is None else str(link)
        if weight is not None:
            values[f'/RewardPool/ItemsPool/Item[{i}]/Weight'] = weight
    return ('RewardPool', values, 'pool')


def chances(assets: dict, pool: int) -> dict[int, float]:
    return ItemSources(FakeResolver(assets)).pool_chances(pool)


class PoolChancesTest(unittest.TestCase):
    def test_empty_slot_counts_toward_total(self) -> None:
        # アイテムAが重み1、何も出ない枠が重み9 -> Aは10%（何も出ない枠を数えないと100%になる）
        assets = {ITEM_A: item(ITEM_A), 100: reward_pool((ITEM_A, '1'), (None, '9'))}
        result = chances(assets, 100)
        self.assertEqual(set(result), {ITEM_A})
        self.assertAlmostEqual(result[ITEM_A], 0.1)

    def test_weights_split_by_ratio(self) -> None:
        assets = {ITEM_A: item(ITEM_A), ITEM_B: item(ITEM_B), 100: reward_pool((ITEM_A, '3'), (ITEM_B, '1'))}
        result = chances(assets, 100)
        self.assertAlmostEqual(result[ITEM_A], 0.75)
        self.assertAlmostEqual(result[ITEM_B], 0.25)

    def test_omitted_weight_uses_pool_default(self) -> None:
        # Weight を省いた枠は /RewardPool/ItemsPool/Weight（ここでは2）を使う
        assets = {ITEM_A: item(ITEM_A), ITEM_B: item(ITEM_B),
                  100: reward_pool((ITEM_A, None), (ITEM_B, '6'), default_weight='2')}
        result = chances(assets, 100)
        self.assertAlmostEqual(result[ITEM_A], 0.25)
        self.assertAlmostEqual(result[ITEM_B], 0.75)

    def test_nested_pool_multiplies(self) -> None:
        # 外のプールで内のプールが50%、内のプールでCが50% -> Cは25%
        assets = {ITEM_A: item(ITEM_A), ITEM_C: item(ITEM_C),
                  200: reward_pool((ITEM_C, '1'), (None, '1')),
                  100: reward_pool((200, '1'), (ITEM_A, '1'))}
        result = chances(assets, 100)
        self.assertAlmostEqual(result[ITEM_C], 0.25)
        self.assertAlmostEqual(result[ITEM_A], 0.5)

    def test_asset_pool_is_uniform(self) -> None:
        assets = {ITEM_A: item(ITEM_A), ITEM_B: item(ITEM_B),
                  300: ('AssetPool', {'/AssetPool/AssetList/Item[0]/Asset': str(ITEM_A),
                                      '/AssetPool/AssetList/Item[1]/Asset': str(ITEM_B)}, 'pool')}
        result = chances(assets, 300)
        self.assertAlmostEqual(result[ITEM_A], 0.5)
        self.assertAlmostEqual(result[ITEM_B], 0.5)

    def test_non_item_links_are_left_out(self) -> None:
        # 商品（アイテムでないもの）は確率に含めないが、重みは合計に数える
        assets = {ITEM_A: item(ITEM_A), 50: ('Product', {}, 'good'), 100: reward_pool((ITEM_A, '1'), (50, '1'))}
        result = chances(assets, 100)
        self.assertEqual(set(result), {ITEM_A})
        self.assertAlmostEqual(result[ITEM_A], 0.5)


if __name__ == '__main__':
    unittest.main()
