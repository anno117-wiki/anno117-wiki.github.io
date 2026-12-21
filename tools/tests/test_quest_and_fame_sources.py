"""クエストと栄誉の殿堂の入手先（assets_quest_sources.load_quest_and_fame_sources）。

守ること: 栄誉の殿堂は消去法（どの入手元にも無いアイテム）。assets.xml にはカードとアイテムの結びつきが無いため。
クエストの報酬にあるアイテム・ほかの入手元があるアイテム・開発用のテストアイテムは、栄誉の殿堂にしない。
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_quest_sources import load_quest_and_fame_sources  # noqa: E402
from fake_resolver import FakeResolver  # noqa: E402

TRADED, QUEST_REWARD, ORPHAN, TEST_ITEM = 1, 2, 3, 4
QUEST, SEQUENCE = 500, 501

ASSETS = {
    TRADED: ('Item', {}, 'traded item'),
    QUEST_REWARD: ('Item', {}, 'quest reward'),
    ORPHAN: ('ItemWithBoost', {}, 'orphan item'),
    TEST_ITEM: ('Item', {}, 'TestItem 01'),
    QUEST: ('StoryLine', {'/StoryLine/StartConnector/Item[0]/Connector': str(SEQUENCE)}, 'quest'),
    SEQUENCE: ('Sequence', {'/Sequence/Actions/Item[0]/ActionAddItemToMetaStorage/ItemGUID/Value': str(QUEST_REWARD)}, 'step'),
}


class QuestAndFameSourcesTest(unittest.TestCase):
    def setUp(self) -> None:
        item_sources = {TRADED: [{'kind': 'trader', 'owner': 9, 'pool': 9, 'chance': 1.0}]}
        self.result = load_quest_and_fame_sources(item_sources, FakeResolver(ASSETS))

    def test_quest_reward_is_found_through_the_flow(self) -> None:
        self.assertEqual(self.result.get(QUEST_REWARD), [{'kind': 'quest', 'owner': QUEST}])

    def test_item_without_any_source_is_hall_of_fame(self) -> None:
        self.assertEqual(self.result.get(ORPHAN), [{'kind': 'hallOfFame'}])

    def test_items_with_other_sources_are_not_hall_of_fame(self) -> None:
        self.assertNotIn(TRADED, self.result)

    def test_test_items_are_excluded(self) -> None:
        self.assertNotIn(TEST_ITEM, self.result)


if __name__ == '__main__':
    unittest.main()
