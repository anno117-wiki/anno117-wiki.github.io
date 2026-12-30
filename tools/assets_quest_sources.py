"""assets.xml から、クエストの報酬になるアイテムと、栄誉の殿堂のアイテムを作るモジュール。

目的: 生成スクリプトが読む Planner の item_catalog.json の quest / hallOfFame を、ゲームの assets.xml に置き換える。

作る入手先(1件ごとの dict。tools/assets_item_sources.py と同じ形):
  {'kind': 'quest',      'owner': クエスト(StoryLine)のGUID}
  {'kind': 'hallOfFame'}   どの入手元にも無いアイテム（消去法。下を参照）

クエストの報酬の探し方:
  1. クエスト(StoryLine)の /StoryLine/StartConnector/Item[n]/Component から、部品(Sequence・Decision・Objective など)の参照をたどる。
     たどるのは、部品どうしの流れの参照だけ。次の4つの値は「参照のための値」で、流れではないので、たどらない
     （たどると、別のクエストの部品まで入る）
       ConditionPlayerCounter/Context、ConditionDoesQuestComponentExist/ComponentGUID、ConditionTimer/TimeLimit、EmbeddedInfotip
     449件のうち448件で、Planner の部品の集合と同じ(残り1件は Planner の方が1つ多い)
  2. たどった部品の中に、アイテムを渡す行動があれば、そのクエストの報酬にする
       ActionAddGoodsToItemContainer/Goods/Item[n]/Good/Value   品物(アイテム)を加える
       ActionAddItemToMetaStorage/ItemGUID/Value                 収納に加える
       /Reward/RewardAssets/Item[n]/Reward                      目的の報酬
       ActionReplaceItem/ReplaceItemList/Item[n]/NewItem         アイテムを置き換える(新しい方)
       ActionBindItemToQuest/ItemToBind                          アイテムをクエストに結びつける
  3. 判断(Decision)の選択肢の片方だけで手に入る報酬も、そのクエストの報酬に含まれる。

栄誉の殿堂:
  assets.xml には、栄誉の殿堂のカード(HallOfFameItem)があるが、アイテムとの結びつきは無い（サーバー側とみられる）。
  代わりに、どの入手元（取引・契約・撃破・祭り・来訪者・研究・クエスト・ライバル）にも無いアイテムを栄誉の殿堂とする。
  3.0.2では、Planner の栄誉の殿堂11件とぴったり同じになる。件数が変わったときは、呼び出し側が警告する。

使い方:
    from assets_quest_sources import load_quest_and_fame_sources
    extra = load_quest_and_fame_sources(item_sources)   # {アイテムのGUID: [入手先, ...]}
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_items import EXCLUDED_NAME_PARTS, ITEM_TEMPLATES  # noqa: E402
from assets_resolver import Resolver  # noqa: E402

# クエストの部品のテンプレート(StoryLine は除く。別のクエストには入らない)
NODE_TEMPLATES = {
    'Sequence', 'Decision', 'Function', 'Objective', 'SequenceCharNotif', 'Exit', 'DecisionRoot', 'QuestLine',
    'FunctionImmediate', 'DeliveryObjectiveComponent', 'Loop', 'SelectObjectiveComponent', 'Starter',
    'GoToObjectiveComponent', 'StateChecker', 'StatusQuoObjectiveComponent', 'DenyAndExit', 'SequenceSpeechBubble',
    'DestroyObjectiveComponent', 'Success', 'ComplexCombination', 'PickUpObjectiveComponent',
    'ReligionObjectiveComponent', 'Failure',
}
# 流れではなく、参照のための値（たどらない）
NOT_FLOW = re.compile(r'(ConditionPlayerCounter/Context|ConditionDoesQuestComponentExist/ComponentGUID|ConditionTimer/TimeLimit|EmbeddedInfotip)$')
INDEX = re.compile(r'\[\d+\]')
REWARD_KEY = re.compile(
    r'(ActionAddGoodsToItemContainer/Goods/Item\[\d+\]/Good/Value'
    r'|ActionAddItemToMetaStorage/ItemGUID/Value'
    r'|/Reward/RewardAssets/Item\[\d+\]/Reward'
    r'|ActionReplaceItem/ReplaceItemList/Item\[\d+\]/NewItem'
    r'|ActionBindItemToQuest/ItemToBind)$')


# サイトに載せないクエスト（ユーザー判断 2026-12-31）。クエスト一覧とアイテムの入手先の区分の両方から外す。
# ゲームで見かけたことがなく、日本語の文が無いため仮訳が紛らわしいもの
HIDDEN_QUESTS = {
    40343: 'アルビオンの統治: 罪と罰',
    41830: 'アルビオンの成果',
    149164: '父上へ…',
}


def quest_nodes(R: Resolver, quest: int) -> set[int]:
    """クエストに属する部品(流れの参照だけをたどる)"""
    seen: set[int] = set()
    stack = [int(v) for k, v in R.get(quest)['v'].items() if k.startswith('/StoryLine/StartConnector') and v.isdigit()]
    while stack:
        n = stack.pop()
        if n in seen or n not in R.raw or R.template_of(n) not in NODE_TEMPLATES:
            continue
        seen.add(n)
        for k, v in R.get(n)['v'].items():
            if v.isdigit() and not NOT_FLOW.search(INDEX.sub('', k)):
                m = int(v)
                if m not in seen and m in R.raw and R.template_of(m) in NODE_TEMPLATES:
                    stack.append(m)
    return seen


def load_quest_and_fame_sources(item_sources: dict[int, list[dict]], resolver: Resolver | None = None) -> dict[int, list[dict]]:
    """quest と hallOfFame の入手先。item_sources は assets_item_sources.load_item_sources() の結果"""
    R = resolver or Resolver()
    items = {g for g in R.raw if R.template_of(g) in ITEM_TEMPLATES
             and not any(part in (R.get(g)['name'] or '') for part in EXCLUDED_NAME_PARTS)}
    out: dict[int, list[dict]] = {}
    for q in R.raw:
        if R.template_of(q) != 'StoryLine':
            continue
        found: set[int] = set()
        for n in quest_nodes(R, q) | {q}:
            for k, v in R.get(n)['v'].items():
                if v.isdigit() and int(v) in items and REWARD_KEY.search(k):
                    found.add(int(v))
        for item in sorted(found):
            out.setdefault(item, []).append({'kind': 'quest', 'owner': q})
    for item in sorted(items):
        if item not in item_sources and item not in out:
            out[item] = [{'kind': 'hallOfFame'}]
    return out


if __name__ == '__main__':
    from assets_item_sources import load_item_sources
    extra = load_quest_and_fame_sources(load_item_sources())
    quests = sum(1 for v in extra.values() for s in v if s['kind'] == 'quest')
    fame = [g for g, v in extra.items() if v[0]['kind'] == 'hallOfFame']
    print(f'クエストの報酬 {quests}件・栄誉の殿堂 {len(fame)}件 {sorted(fame)}')
