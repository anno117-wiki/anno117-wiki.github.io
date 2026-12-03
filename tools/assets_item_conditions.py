"""assets.xml から、アイテムの説明文・覚醒(強化)のヒント・覚醒の条件を日本語で作るモジュール。

使い方:
    from assets_item_conditions import load_item_texts
    texts = load_item_texts()
    texts['41350']  # {'description': '…', 'boostHint': '…', 'boostCondition': '特性 島の上: 健康 1000以上'}
    覚醒できないアイテムの boostHint と boostCondition は空文字

条件の言葉はゲームの日本語テキスト(文字ID)から引く。実機で確かめた言い回しと、表記が未確認の注記は
このファイルの中に書く。知らない条件の型・値が来たら止まる(黙って抜かさない)。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_items import load_item_catalog  # noqa: E402
from assets_resolver import Resolver  # noqa: E402
from assets_texts import load_texts  # noqa: E402

ZW = '​'
BASE = '/ItemWithBoost/BoostCondition/Values/PreConditionList/Condition'
COMPARE_JA = {'AtLeast': '以上', 'AtMost': '以下', 'LessThan': '未満', 'MoreThan': '超'}

# 言葉の文字ID(複数あるものは空白でつなぐ)
TYPE_IDS = {
    'ConditionNeedAttributeCounter': (-6907409456541782824, -6914796270700478523),
    'ConditionObjectCount': (-6909050664680798634,),
    'ConditionActiveEmperor': (-6909286393160361264, -6910778800790301118),
    'ConditionReligion': (-6914126446077893143,),
    'ConditionMonumentEventActive': (-6912188219464097135,),
    'ConditionEmperorRelation': (-6900988673237471031, -6909286393160361264),
    'ConditionDiplomacyState': (-6901372654787949026,),
    'ConditionWarState': (-6916305455916138439,),
    'ConditionDominantPatron': (-6917281781830473807,),
    'ConditionInStorage': (-6904656400857447148, -6916792298682888435),
    'ConditionTradeRouteCount': (-6915569607474692589,),
    'ConditionFestivalActive': (-6911236995181305030, -6908773579491322283),
    'ConditionRaceOutcome': (-6899894517186160753,),
}
COUNTER_IDS = {
    'NavalStrength': (-6903178156203890847,),
    'ArmyStrength': (-6916030253858215742,),
    'MoneyBalance': (-6910768626546451500,),
    'ActiveEmperorReputation': (-6900988673237471031, -6909286393160361264),
    'ContractsCompleted': (-6915965511056834686,),
    'ShipsSoldToParticipant': (-6915345810045190210,),
    'IslandsDiscovered': (-6917195644310704229,),
    'GoodsInStock': (-6904656400857447148, -6916792298682888435),
    'ItemsInStock': (-6914097598100160370, -6916792298682888435),
}
ATTRIBUTE_IDS = {
    'Belief': -6917117282888968611, 'FireSafety': -6913876283495722297, 'Happiness': -6915056271707822368,
    'Health': -6912510107473053226, 'Knowledge': -6908049578864304337, 'Money': -6910799479763478465,
    'Prestige': -6911554866663245776, 'Population': -6916310552575698080,
}
SCOPE_IDS = {'Global': (), 'Area': (-6902656537549924720,), 'Session': (-6914487889124229090, -6907135442311038421)}
ZONE_IDS = {
    'HostileZone': -6917403091401205128, 'UnrulyZone': -6915583492848202370, 'CasualZone': -6914671557303069450,
    'EffortZone': -6917351903766265206, 'ChallengeZone': -6901978489714054004,
    'RebellionPending': -6912437379731661339, 'Rebellion': -6912555987231726209,
    'ProConsul': -6904131997685258147, 'Consul': -6916032052665441306,
}
DIPLOMACY_IDS = {
    'Undiscovered': -6910984867916216313, 'Alliance': -6909792988828917153, 'DefensivePact': -6913251946263130178,
    'Peace': -6913646454384213306, 'War': -6903421091051165993,
}
MODULE_IDS = {
    'RequiredModuleCount': (-6903948808470486709,),
    'RequiredMilitaryModuleCount': (-6903948808470486709, -6905451000995360298),
    'ShipConfiguration': (-6910601933138024387,),
}
RELIGION_NONE_ID = -6899884938127726030
FESTIVAL_ANY_ID = -6915762395677959303
# 資産に文字IDが無く、言葉を直接指定するもの(52097 = 標準の旗艦の構成)
NAME_IDS = {52097: (-6914984016984180941, -6912105848696448949)}
# 日本語テキストが空の戦況は独自訳
WAR_STATE_JA = {'Dominating': '優勢', 'Struggling': '苦戦', 'CloseToWin': '勝利間近'}
COIN = 1010017
ALL_ITEMS_POOL = 113059
# クララ・トゲイルの条件の対象。オフィキウムのスロットは3で4体全員は置けないため「いずれか」(置き場所は類推で未確認)
TOGEIL_POOL = 159708
# 真のとき文章で出す変数条件(貯まり方は外部サイトの記載。実機では未確認)
VARIABLE_TRUE_JA = {
    'PopularityMax': '人気度が上限に達する。ストーリーのレースを進めるか、ヴィラ・オフィキウムに配置して使うと貯まる（未確認です）',
}
# 画面の表記を確かめていないものに付ける注記(guid -> 注記)
UNVERIFIED_NOTE = {
    156201: '（条件の種類は未確認です）',
    155327: '（表記は未確認です）',
    185162: '（表記は未確認です）',
}


def plain(s: str) -> str:
    return re.sub(r'<[^>]+>', '', s.replace(ZW, '')).strip()


class ItemTexts:
    def __init__(self, resolver: Resolver) -> None:
        self.R = resolver
        self.ja = load_texts('japanese')
        self.assets = load_item_catalog(resolver)['assets']

    def words(self, *ids: int) -> str:
        """文字IDの言葉。{…} の差し込みと、その後に残る空のかっこは除く"""
        parts = []
        for i in ids:
            t = re.sub(r'\{[^}]*\}', '', self.ja.get(i, '').replace(ZW, ''))
            t = re.sub(r'[（(]\s*/?\s*[）)]', '', t).strip()
            if not t:
                raise ValueError(f'日本語テキストが無い: {i}')
            parts.append(t)
        return ' '.join(parts).replace('{}', '').rstrip(':').strip()

    def name(self, guid) -> str:
        g = int(guid)
        if g in NAME_IDS:
            return self.words(*NAME_IDS[g])
        a = self.assets.get(g)
        if a is None:
            raise ValueError(f'資産が無い: {g}')
        n = ((a.get('loca') or {}).get('japanese') or '').replace(ZW, '').strip()
        if n:
            return n
        if a.get('members'):
            return '、'.join(self.name(m) for m in a['members'])
        raise ValueError(f'名前が無い: {g}')

    def condition(self, guid: int, v: dict) -> str:
        kind = v.get(f'{BASE}/Template')
        if not kind:
            raise ValueError('条件の型が無い')
        # 容れ物の名前は型と同じ(祭典の試合中だけ綴りが違う)
        box = 'ConditionMonumentEventsActive' if kind == 'ConditionMonumentEventActive' else kind

        def get(key: str, default: str = '') -> str:
            return v.get(f'{BASE}/Values/{box}/{key}') or default

        def items(key: str, field: str) -> list[str]:
            pattern = re.compile(re.escape(f'{BASE}/Values/{box}/{key}/Item[') + r'(\d+)\]/' + field)
            found = [(int(m.group(1)), val) for k, val in v.items() if (m := pattern.fullmatch(k)) and val]
            return [val for _, val in sorted(found)]

        def amount(num: str, op: str) -> str:
            return f'{num}{COMPARE_JA[op]}'

        def labeled(text: str) -> str:
            return f'{self.words(*TYPE_IDS[kind])}: {text}'

        note = UNVERIFIED_NOTE.get(guid, '')
        if kind == 'ConditionNeedAttributeCounter':
            attr = self.words(ATTRIBUTE_IDS[get('NeedAttributeType', 'Population')])
            return labeled(f"{attr} {amount(get('NeedAttributeAmount'), get('ComparisonOpType', 'AtLeast'))}")
        if kind == 'ConditionPlayerCounter':
            return self.player_counter(get, amount) + note
        if kind == 'ConditionObjectCount':
            target = v.get(f'{BASE}/Values/ObjectFilter/ObjectGUID')
            text = labeled(f"{self.name(target)} {amount(get('Amount'), get('ComparisonOp', 'AtLeast'))}")
            matcher = v.get(f'{BASE}/Values/ObjectFilter/Matcher')
            return f'{text}、{self.ship_matcher(int(matcher))}' if matcher and matcher != '0' else text
        if kind == 'ConditionItemUsed':
            return self.item_used(int(get('TargetItem')), get('ItemAmount'))
        if kind == 'ConditionActiveEmperor':
            return labeled(self.name(get('EmperorParticipant')))
        if kind == 'ConditionReligion':
            deity = get('ReligionAsset', '0')
            return labeled(self.words(RELIGION_NONE_ID) if deity == '0' else self.name(deity))
        if kind == 'ConditionDominantPatron':
            return labeled(self.name(get('PatronGUID')))
        if kind == 'ConditionMonumentEventActive':
            return labeled(', '.join(self.name(g) for g in items('MonumentEventsActive', 'MonumentEventGUID')))
        if kind == 'ConditionEmperorRelation':
            zones = (get('AllowedZones') or get('AllowedSpecialStates')).split(';')
            return labeled(';'.join(self.words(ZONE_IDS[z]) for z in zones))
        if kind == 'ConditionDiplomacyState':
            return labeled(f"{self.words(DIPLOMACY_IDS[get('DesiredState', 'War')])}、{self.name(get('Profile2'))}")
        if kind == 'ConditionWarState':
            return labeled(';'.join(WAR_STATE_JA[s] for s in get('WarStates').split(';')))
        if kind == 'ConditionInStorage':
            goods = list(zip(items('InStorageGoods', 'Product'), items('InStorageGoods', 'Amount'), strict=True))
            if len(goods) != 1:
                raise ValueError(f'貯蔵所の品物が1つでない: {goods}')
            return labeled(f"{self.name(goods[0][0])} {amount(goods[0][1], get('InStorageCompareOp', 'AtLeast'))}")
        if kind == 'ConditionTradeRouteCount':
            return labeled(amount(get('TradeRouteCount'), get('CountComparisonOp', 'AtLeast')))
        if kind == 'ConditionFestivalActive':
            extra = [k for k, val in v.items() if k.startswith(f'{BASE}/Values/{box}/') and val not in ('', '0')]
            if extra:
                raise ValueError(f'祭りの指定がある条件は未対応: {extra}')
            return labeled(self.words(FESTIVAL_ANY_ID))
        if kind == 'ConditionRaceOutcome':
            event = self.name(get('CompareEventGuid/Value'))
            return labeled(f"{event} {get('CompareRaceFinishPosition/Value')}位")
        if kind == 'ConditionCompareVariable':
            if get('SecondVariable/Values/BoolVariableOrValue/BoolValue') != '1':
                raise ValueError('偽を調べる変数条件は未対応')
            return VARIABLE_TRUE_JA[get('VariableToCheck')]
        if kind == 'ConditionRomanization':
            # 「超」の指定だけ表記に出す。それ以外(省略時の「以上」)は画面の表記が分からないので数値だけ
            over = ' 超' if get('ComparisonOperator') == 'MoreThan' else ''
            return f"ローマ化 {get('TargetValue')}{over}{note}"
        raise ValueError(f'未対応の条件の型: {kind}')

    def player_counter(self, get, amount) -> str:
        counter = get('PlayerCounter', 'ObjectCount')
        context = int(get('Context', '0'))
        count = amount(get('CounterAmount'), get('ComparisonOp', 'AtLeast'))
        scope = SCOPE_IDS[get('CounterScope', 'Global')]
        suffix = f'、{self.words(*scope)}' if scope else ''
        if counter in ('ObjectCount', 'PopulationByGroup'):
            return f'{self.name(context)} {count}{suffix}'
        if counter == 'GoodsInStock' and context == COIN:
            return f"{self.words(*COUNTER_IDS['MoneyBalance'])}: {count}{suffix}"
        target = f'{self.name(context)} ' if context else ''
        return f'{self.words(*COUNTER_IDS[counter])}: {target}{count}{suffix}'

    def ship_matcher(self, guid: int) -> str:
        """船の条件の追加指定(別の資産 Matcher に書かれている)"""
        v = self.R.get(guid)['v']
        prefix = '/Matcher/Criterion/Values/MatcherCriterionShipConfiguration/'
        found = {k: v[prefix + k] for k in MODULE_IDS if v.get(prefix + k, '0') not in ('', '0')}
        if len(found) != 1:
            raise ValueError(f'船の条件の指定が1つでない: {guid} {found}')
        key, value = next(iter(found.items()))
        if key == 'ShipConfiguration':
            return f'{self.words(*MODULE_IDS[key])}、{self.name(value)}'
        return f'{self.words(*MODULE_IDS[key])}、{value}'

    def item_used(self, target: int, count: str) -> str:
        # 公式の定型文は島全体の合計と読めるため、実機(PS5、2026-10-26 ユーザー確認)の意味で書く
        if target == ALL_ITEMS_POOL:
            return f'同一の提督のヴィラにアイテム {count}以上'
        if count != '1':
            raise ValueError(f'指定アイテムを2つ以上使う条件は未対応: {target} {count}')
        if target == TOGEIL_POOL:
            names = self.name(target).replace('、', '・')
            return f'同一のヴィラまたはオフィキウムに、{names}のいずれかを配置'
        a = self.assets.get(target)
        if a is None or a.get('members'):
            raise ValueError(f'総称を指定する条件は未対応: {target}')
        return f'同一のヴィラまたはオフィキウムに{self.name(target)}を配置'

    def texts(self, guid: int) -> dict:
        r = self.R.get(guid)
        v = r['v']

        def text(path: str) -> str:
            line = v.get(path)
            return plain(self.ja.get(int(line), '')) if line and line != '0' else ''

        boost = r['template'] == 'ItemWithBoost'
        try:
            condition = self.condition(guid, v) if boost else ''
        except (KeyError, ValueError, TypeError) as e:
            raise SystemExit(f'アイテム {guid}({r["name"]})の覚醒の条件を作れない: {e!r}')
        return {
            'description': text('/Standard/InfoDescription'),
            'boostHint': text('/ItemWithBoost/BoostHint') if boost else '',
            'boostCondition': condition,
        }


def load_item_texts(resolver: Resolver | None = None) -> dict[str, dict]:
    R = resolver or Resolver()
    maker = ItemTexts(R)
    return {str(i['guid']): maker.texts(i['guid']) for i in load_item_catalog(R)['items']}
