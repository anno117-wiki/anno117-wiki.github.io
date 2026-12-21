"""assets.xml から、アイテムの効果・強化後の効果の文(「生産性: +20%」など)を作るモジュール。

目的: tools/apply-items-v3.py が読む Planner の item_catalog.json の buffs(lines・functional)を、assets.xml に置き換える。
      文の形と並びは、Planner から作っていた文(apply-items-v3.py の lines())と同じにする。
        ふつうの行        「<文言>: <値>」
        範囲効果の行      「<対象の名前>: <文言> <値>」（あとで「範囲効果: …」に直す。対象は範囲効果の効果の対象）
        追加の品物        「1tの鉱物をサイクル毎に追加で生産: 」（値は空）

並び: バフの項目が XML に書かれている順（Planner と同じ）。範囲効果の行は、そのバフの最後に付く。
知らない項目が値を持っていたら UnsupportedProperty で止まる（黙って抜かさない）。

使い方:
    from assets_item_effects import ItemEffectText
    t = ItemEffectText()
    t.effect_lines(80221)   # 効果
    t.boost_lines(80221)    # 強化後の効果
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_effect_lines import ATTRIBUTES, AFTER_AREA_SPECS, PRODUCTIVITY, UnsupportedProperty, _items  # noqa: E402
from assets_quest_effects import BASE_SPEED, BONUS, FORWARD, GOOD_CONSUMPTION, PERCENT_SPECS, VALUE_SPECS, WORKFORCE, _QuestEffectLines  # noqa: E402

ZW = '​'

# 「<項目>/Value」と「<項目>/Percental」の組で、アイテムの効果に出てくる項目: (バフの項目, 文言表の文言, 符号を逆にするか, Percental が無くても % を付けるか)
# 文言は、ゲーム自身の効果の説明（ItemInfotipTextFeature の BuffUpgradeTextAndIcons）に使われているもの
ITEM_VALUE_SPECS = (
    ('/FactoryUpgrade/NeededAreaUpgrade', 'BuffNeededAreaPercent/Text', False, False),
    ('/HealthUpgrade/SelfHealUpgrade', 'BuffSelfHeal/Text', False, True),
    ('/HealthUpgrade/EncampedUnitSelfHealMultiplierUpgrade', 'BuffEncampedUnitSelfHealMultiplier/Text', False, False),
    ('/MovementUpgrade/BuffReduceDamageImpactUpgrade', 'BuffReduceSpeedImpactOfDamage/Text', True, True),
    ('/MovementUpgrade/BuffFavorableWindAngle', 'BuffFavorableWindAngle/Text', False, False),
    ('/UnitUpgrade/AccuracyUpgrade', 'BuffUnitAccuracy/Text', False, True),
    ('/UnitUpgrade/AccuracyArcherModuleUpgrade', 'BuffUnitAccuracyArcherModule/Text', False, True),
    ('/UnitUpgrade/AccuracyCatapultModuleUpgrage', 'BuffUnitAccuracyCatapultModule/Text', False, True),  # 「Upgrage」はゲームの綴り
    ('/UnitUpgrade/AttackSpeedTorchPercentualUpgrade', 'BuffUnitAttackSpeedTorchPercentual/Text', False, True),
    ('/UnitUpgrade/OffenseArcherModuleRangedUpgrade', 'BuffUnitOffenseArcherModuleRanged/Text', False, False),
    ('/UnitUpgrade/OffenseCatapultModuleRangedUpgrade', 'BuffUnitOffenseCatapultModuleRanged/Text', False, False),
    ('/UnitUpgrade/RewardMoneyPerDestroyedShipUpgrade', 'BuffUnitRewardMoneyPerDestroyedShip/Text', False, False),
    ('/UnitUpgrade/DistanceAttackRangeArcherModulePercentualUpgrade', 'BuffUnitDistanceAttackRangeArcherModulePercentual/Text', False, True),
    ('/UnitUpgrade/DistanceAttackRangeCatapultModulePercentualUpgrade', 'BuffUnitDistanceAttackRangeCatapultModulePercentual/Text', False, True),
    ('/UnitUpgrade/AccuracyBallistaModuleUpgrage', 'BuffUnitAccuracyBallistaModule/Text', False, True),
    ('/UnitUpgrade/AttackCone_BallistaModule', 'BuffUnitAttackConeBallistaModule/Text', False, False),
    ('/UnitUpgrade/AttackCone_CatapultModule', 'BuffUnitAttackConeCatapultModule/Text', False, False),
    ('/UnitUpgrade/DiscoveryRadiusUpgrade', 'BuffUnitDiscoveryRadius/Text', False, True),
    ('/UnitUpgrade/DistanceAttackRangeBallistaModulePercentualUpgrade', 'BuffUnitDistanceAttackRangeBallistaModulePercentual/Text', False, True),
    ('/UnitUpgrade/DistanceAttackRangePercentualUpgrade', 'BuffUnitDistanceAttackRangePercentual/Text', False, True),
    ('/AqueductUpgrade/DistributorConsumedWaterUpgrade', 'BuffAqueductConsumption/Text', False, True),
    ('/CityInstitutionUpgrade/ResolverRepairDurationUpgrade', 'BuffCityInstitutionRepairDuration/Text', False, True),
    ('/CityInstitutionUpgrade/ResolverResolveDurationUpgrade', 'BuffCityInstitutionResolverDuration/Text', False, True),
    ('/MovementUpgrade/BuffReduceNegativeWindImpactUpgrade', 'BuffReduceNegativeSpeedImpactOfWind/Text', False, True),
    ('/MovementUpgrade/BuffTransferSpeedUpgrade', 'BuffTransferSpeed/Text', False, True),
    ('/RaceTrackUpgrades/TrainingChargesUpgrade', 'BuffTrainingChargesUpgrade/Text', False, False),
    ('/RepairCraneUpgrade/HealPerMinuteUpgrade', 'BuffHealRate/Text', False, True),
    ('/RepairCraneUpgrade/HealRadiusUpgrade', 'BuffHealRadius/Text', False, True),
    ('/RepairCraneUpgrade/MaximumRepairTargetsUpgrade', 'BuffMaximumRepairTargets/Text', False, False),
    ('/RepairCraneUpgrade/HealBuildingsPerMinuteUpgrade', '=建物の修復速度', False, True),  # 文言表に無い。旧データの言い方
    ('/UnitUpgrade/OffenseBallistaModuleRangedUpgrade', 'BuffUnitOffenseBallistaModuleRanged/Text', False, False),
)
# 「/Value」の無い、値そのものを持つ項目: (バフの項目, 文言表の文言, 単位)
ITEM_PLAIN_SPECS = (
    ('/FactoryUpgrade/FuelDurationPercent', 'BuffFuelDuration/Text', '%'),
    ('/AreaBuff/FestivalEffectDurationPercentageUpgrade', 'BuffFestivalDuration/Text', '%'),
    ('/WarehouseUpgrade/StorageCapacityModifier', 'BuffIslandStorage/Text', ''),
)
# 値がそのまま「±N%」の項目で、アイテムに出てくるもの
ITEM_PERCENT_SPECS = (
    ('/TradeShipUpgrade/ActiveTradePriceInPercent', 'BuffActiveTradePrice/Text'),
)
# アイテムの効果では、倉庫の積み込み速度も「品物の移送速度」と呼ぶ（Planner と同じ。クエストの効果は「積み込み速度」）
ITEM_TABLE_KEY = {'BuffWarehouseLoadingSpeed/Text': 'BuffLoadingSpeed/Text'}
SKIP_PREFIX = ('/Standard', '/Text', '/Buff/', '/Locked')
# 値が 0 や意味のない既定値のときは何もしない（FertilityPercent は工場の肥沃度の既定値、EffectScaleApplyToAmount は追加の品物の付属）
IGNORED = {'/FactoryUpgrade/FertilityPercent', '/FactoryUpgrade/AdditionalOutput/EffectScaleApplyToAmount'}


def _ja(loca: dict | None) -> str:
    return (loca or {}).get('japanese', '').replace(ZW, '')


class ItemEffectText(_QuestEffectLines):
    # --- バフ1つ ---
    def _prop_of(self, key: str) -> str:
        return '/' + '/'.join(key.split('/')[1:3])

    def buff_lines(self, buff: int) -> list[str]:
        bv = self.R.get(buff)['v']
        rows: list[tuple[int, str, str | None]] = []  # (XML での位置, 文言, 値)

        def at(prefix: str) -> int:
            for i, k in enumerate(bv):
                if k.startswith(prefix):
                    return i
            return 10 ** 6

        def add(prefix: str, text: dict | None, value: str | None) -> None:
            rows.append((at(prefix), _ja(text), value))

        used: set[str] = set()

        def take(prefix: str) -> None:
            used.add(prefix)

        # 生産性
        raw = bv.get('/FactoryUpgrade/ProductivityUpgrade/Value')
        if raw is not None:
            take('/FactoryUpgrade/ProductivityUpgrade')
            add('/FactoryUpgrade/ProductivityUpgrade', self._table('BuffProductivity/Text'), self._value(float(raw), '%'))
        # 建物への属性の加算
        for attr in ATTRIBUTES:
            raw = bv.get(f'/BuildingUpgrade/AdditionalAttributes/{attr}/AmountOrPercent/Value')
            if raw is not None:
                take('/BuildingUpgrade/AdditionalAttributes')
                percent = bv.get(f'/BuildingUpgrade/AdditionalAttributes/{attr}/AmountOrPercent/Percental') == '1'
                add(f'/BuildingUpgrade/AdditionalAttributes/{attr}', self._table(f'BuffAdditionalNeedAttributes/Attributes/{attr}/Text'),
                    self._value(float(raw), '%' if percent else ''))
        # 値だけで決まる項目
        for spec in AFTER_AREA_SPECS:
            raw = bv.get(f'/{spec.path}/Value')
            if raw is not None:
                take('/' + '/'.join(spec.path.split('/')[:2]))
                add(f'/{spec.path}', self._table(f'{spec.buff_type}/Text'), self._value(float(raw), spec.unit, spec.flip))
        raw = bv.get('/WarehouseUpgrade/OverflowStorageRiskMultiplierUpgrade/Value')
        if raw is not None:
            take('/WarehouseUpgrade/OverflowStorageRiskMultiplierUpgrade')
            add('/WarehouseUpgrade/OverflowStorageRiskMultiplierUpgrade', self._table('BuffOverflowStorageRiskMultiplier/TextThresholds/Item[0]/Text'),
                self._value(float(raw), '%'))
        for key, label in (('CanUseForest', 'ForestText'), ('CanUseMeadow', 'MeadowText'), ('CanUseMarsh', 'MarshText')):
            if bv.get(f'/FactoryUpgrade/{key}') == '1':
                take(f'/FactoryUpgrade/{key}')
                add(f'/FactoryUpgrade/{key}', self._table(f'BuffCanUseTerrain/{label}'), '+1')
        for i, product in sorted(_items(bv, '/DistributionUpgrade/AddDeltas', 'Product')):
            take('/DistributionUpgrade/AddDeltas')
            amount = float(bv.get(f'/DistributionUpgrade/AddDeltas/Item[{i}]/Amount', 0))
            add('/DistributionUpgrade/AddDeltas', self._name_of(int(product)), self._value(amount))
        # 追加の品物（Planner は生産性の直後に置く。複数あれば Item[n] の順）
        out_pos = at('/FactoryUpgrade/AdditionalOutput')
        if '/FactoryUpgrade/ProductivityUpgrade/Value' in bv:
            out_pos = at('/FactoryUpgrade/ProductivityUpgrade') + 0.5
        for n, _ in sorted(_items(bv, '/FactoryUpgrade/AdditionalOutput', 'Amount')):
            base = f'/FactoryUpgrade/AdditionalOutput/Item[{n}]'
            if not float(bv.get(f'{base}/Amount') or 0):
                continue
            take('/FactoryUpgrade/AdditionalOutput')
            amount = self._plain(self._number(float(bv[f'{base}/Amount'])))
            cycle = int(float(bv.get(f'{base}/AdditionalOutputCycle', 1)))
            every = cycle == 1
            if bv.get(f'{base}/ForceProductSameAsFactoryOutput') == '1':
                key = 'ForceProductSameAsFactoryOutputEveryCycleText' if every else 'ForceProductSameAsFactoryOutputText'
                text = self._fill(self._table(f'BuffAdditionalFactoryOutput/{key}'), amount, *(() if every else (self._plain(str(cycle)),)))
            else:
                key = 'TextWithSpecifiedProductEveryCycle' if every else 'TextWithSpecifiedProduct'
                text = self._fill(self._table(f'BuffAdditionalFactoryOutput/{key}'), amount, self._name_of(int(bv[f'{base}/Product'])),
                                  *(() if every else (self._plain(str(cycle)),)))
            rows.append((out_pos, _ja(text), ''))
        # 範囲内の需要の属性、追加の肥沃度、肥沃度、効果範囲、NPCへの売却（EffectLines と同じ）
        sources = [int(x) for _, x in sorted(_items(bv, '/ResidenceUpgrade/NeedProvidedNeedAttributes/ChangeNeedAttributesOf', 'ProvidedProduct'))]
        for attr in ATTRIBUTES:
            raw = bv.get(f'/ResidenceUpgrade/NeedProvidedNeedAttributes/AdditionalNeedAttributes/{attr}/AmountOrPercent/Value')
            if raw is not None:
                take('/ResidenceUpgrade/NeedProvidedNeedAttributes')  # 供給元が無い形は、効果に出さない（Planner と同じ）
                for provided in sources:
                    text = self._fill(self._table('BuffAdditionalNeedAttributes/AttributeFromProvidedNeed'),
                                      self._table(f'BuffAdditionalNeedAttributes/Attributes/{attr}/Text'), self._name_of(provided))
                    add('/ResidenceUpgrade/NeedProvidedNeedAttributes', text, self._value(float(raw)))
        # 「<品物>の供給が必要」（住民の需要が増える）
        for n, need in sorted(_items(bv, '/ResidenceUpgrade/ProvidedNeedUpgrade', 'ProvidedNeed')):
            take('/ResidenceUpgrade/ProvidedNeedUpgrade')
            add('/ResidenceUpgrade/ProvidedNeedUpgrade', self._fill(self._table('BuffResidenceProvidedNeedText'), self._name_of(int(need))), '')
        added = bv.get('/FactoryUpgrade/AddedFertility')
        if added:
            take('/FactoryUpgrade/AddedFertility')
            pct = float(bv.get('/FactoryUpgrade/FertilityPercent', 0))
            add('/FactoryUpgrade/AddedFertility', self._fill(self._table('BuffFertility/Text'), self._name_of(int(added))), self._value(pct, '%', signed=False))
        added = bv.get('/AreaBuff/AddedAreaFertility')
        if added:
            take('/AreaBuff/AddedAreaFertility')
            pct = float(bv.get('/AreaBuff/AreaFertilityPercent', 0))
            add('/AreaBuff/AddedAreaFertility', self._name_of(int(added)), self._value(pct, '%', signed=False))
        raw = bv.get('/AreaBuff/RadiusEffectRangeUpgrade/Value')
        if raw is not None:
            take('/AreaBuff/RadiusEffectRangeUpgrade')
            target = bv.get('/AreaBuff/RadiusEffectRangeTarget/Item[0]/Target')
            add('/AreaBuff/RadiusEffectRangeUpgrade', self._fill(self._table('BuffEffectRadius/Text'), self._name_of(int(target)) if target else None),
                self._value(float(raw), '%'))
        # 範囲全体の属性・割合・値の組・労働力・消費（クエストの効果と同じ）
        for attr in ATTRIBUTES:
            raw = bv.get(f'{BONUS}{attr}/ValueOrPercent/Value')
            if raw is not None:
                take('/AreaNeedAttributeBuff')
                percent = bv.get(f'{BONUS}{attr}/ValueOrPercent/Percental') == '1'
                add(f'{BONUS}{attr}', self._table(f'BuffAdditionalNeedAttributes/Attributes/{attr}/Text'), self._value(float(raw), '%' if percent else ''))
        for path, table_key in PERCENT_SPECS + ITEM_PERCENT_SPECS:
            table_key = ITEM_TABLE_KEY.get(table_key, table_key)
            raw = bv.get(path)
            if raw not in (None, '', '0'):
                take(self._prop_of(path))
                add(path, self._table(table_key), self._value(float(raw), '%'))
        for path, table_key in ((BASE_SPEED[:-1], 'BuffSpeed/Text'),) + VALUE_SPECS:
            raw = bv.get(f'{path}/Value')
            if raw not in (None, '', '0'):
                take(self._prop_of(path))
                percent = bv.get(f'{path}/Percental') == '1' or 'Percentual' in path  # 名前に Percentual が付く項目は % で表示される
                text = self._plain(table_key[1:]) if table_key.startswith('=') else self._table(table_key)
                add(path, text, self._value(float(raw), '%' if percent else ''))
        for path, table_key, flip, always_percent in ITEM_VALUE_SPECS:
            raw = bv.get(f'{path}/Value')
            if raw not in (None, '', '0'):
                take(self._prop_of(path))
                percent = always_percent or bv.get(f'{path}/Percental') == '1'
                text = self._plain(table_key[1:]) if table_key.startswith('=') else self._table(table_key)
                add(path, text, self._value(float(raw), '%' if percent else '', flip))
        for path, table_key, unit in ITEM_PLAIN_SPECS:
            raw = bv.get(path)
            if raw not in (None, '', '0'):
                take(path)
                add(path, self._table(table_key), self._value(float(raw), unit))
        old_w, new_w = bv.get('/MaintenanceUpgrade/ReplaceWorkforce/OldWorkforce'), bv.get('/MaintenanceUpgrade/ReplaceWorkforce/NewWorkforce')
        if old_w and new_w:
            take('/MaintenanceUpgrade/ReplaceWorkforce')
            add('/MaintenanceUpgrade/ReplaceWorkforce', self._fill(self._table('BuffReplaceWorkforceText'), self._name_of(int(new_w)), self._name_of(int(old_w))), '')
        for i, w in sorted(_items(bv, '/BuildingUpgrade/AdditionalWorkforces', 'WorkforceGUID')):
            take('/BuildingUpgrade/AdditionalWorkforces')
            add('/BuildingUpgrade/AdditionalWorkforces', self._name_of(int(w)), '')
        for i, old_i in sorted(_items(bv, '/FactoryUpgrade/ReplaceInputs', 'OldInput')):
            take('/FactoryUpgrade/ReplaceInputs')
            add('/FactoryUpgrade/ReplaceInputs', self._fill(self._table('BuffFactoryInput/InputReplaceInputText'), self._name_of(int(old_i)),
                                                            self._name_of(int(bv.get(f'/FactoryUpgrade/ReplaceInputs/Item[{i}]/NewInput') or 0))), '')  # 新しい品物が無い形もある（なくす置換）
        for i, need in sorted(_items(bv, '/ResidenceUpgrade/AdditionalNeedsDemand/Needs', 'Need')):
            take('/ResidenceUpgrade/AdditionalNeedsDemand')
            add('/ResidenceUpgrade/AdditionalNeedsDemand', self._fill(self._table('BuffResidenceAdditionalNeedDemand/Text'), self._name_of(int(need))), '')
        immunity = bv.get('/IncidentInfectableUpgrade/IncidentImmunity')
        if immunity:
            take('/IncidentInfectableUpgrade')
            add('/IncidentInfectableUpgrade', self._fill(self._table('BuffInfectableImmunity/Text'), self._plain(immunity.replace(';', '・'))), '')
        lode = bv.get('/AreaBuff/GenerateLimitedLodeFertility')
        if lode:
            take('/AreaBuff/GenerateLimitedLode')
            nums = [self._plain(self._number(float(x))) for k, x in bv.items() if k.startswith('/AreaBuff/GenerateLimitedLode') and k != '/AreaBuff/GenerateLimitedLodeFertility' and x not in ('', '0')]
            add('/AreaBuff/GenerateLimitedLodeFertility', self._fill(self._table('BuffGenerateLimitedLodeText'), self._name_of(int(lode)), *nums), '')
        for i, reward in sorted(_items(bv, '/AreaPassiveTradeUpgrade/PassiveTradeReward', 'RewardProduct')):
            take('/AreaPassiveTradeUpgrade')
            base = f'/AreaPassiveTradeUpgrade/PassiveTradeReward/Item[{i}]'
            sentence = self._fill(self._table('BuffPassiveTradeBonus/RewardText'), self._name_of(int(bv[f'{base}/SoldProduct'])),
                                  self._plain(self._number(float(bv[f'{base}/SoldAmount']))), self._name_of(int(reward)),
                                  self._plain(self._number(float(bv[f'{base}/RewardAmount']))))
            add('/AreaPassiveTradeUpgrade', self._table('BuffPassiveTradeBonus/Text'), _ja(sentence))
        raw = bv.get(f'{WORKFORCE}Amount/Value')
        if raw not in (None, '', '0') and bv.get(f'{WORKFORCE}WorkforceGUID'):
            take('/AreaMaintenanceUpgrade')
            percent = bv.get(f'{WORKFORCE}Amount/Percental') == '1'
            add(WORKFORCE, self._name_of(int(bv[f'{WORKFORCE}WorkforceGUID'])), self._value(float(raw), '%' if percent else ''))
        raw = bv.get(f'{GOOD_CONSUMPTION}AmountInPercent')
        if raw not in (None, '', '0') and bv.get(f'{GOOD_CONSUMPTION}ProvidedNeedProduct'):
            take('/ResidenceUpgrade')
            add(GOOD_CONSUMPTION, self._fill(self._plain('{}の消費'), self._name_of(int(bv[f'{GOOD_CONSUMPTION}ProvidedNeedProduct']))),
                self._value(float(raw), '%'))
        # 読んでいない項目が値を持っていたら止まる
        handled_props = set(used) | {self._prop_of(p) for p in used} | {
            '/BuildingUpgrade/AdditionalFunctionalEffect', '/AreaBuff/RadiusEffectRangeTarget', '/AreaBuff/AreaFertilityPercent',
            }
        for key, value in bv.items():
            if key.startswith(SKIP_PREFIX) or value in ('', '0', '[NONE]') or key in IGNORED:
                continue
            if key.endswith('/Percental') or key.startswith(FORWARD):
                continue
            prop = self._prop_of(key)
            if prop in handled_props or any(key.startswith(u) for u in used):
                continue
            raise UnsupportedProperty(f'{key} = {value}')
        rows.sort(key=lambda r: r[0])
        return [f'{text}: {value}' if value is not None else text for _, text, value in rows]

    def functional_lines(self, buff: int) -> list[str]:
        """範囲効果(AdditionalFunctionalEffect)の行。「<対象の名前>: <文言> <値>」"""
        fe = self.R.get(buff)['v'].get('/BuildingUpgrade/AdditionalFunctionalEffect')
        if not fe:
            return []
        ev = self.R.get(int(fe))['v']
        targets = [int(x) for _, x in sorted(_items(ev, '/Effect/Targets', 'GUID'))]
        target = '、'.join(n for n in (_ja(self._name_of(t)) for t in targets) if n)
        out = []
        for _, b in sorted(_items(ev, '/Effect/Buffs', 'GUID')):
            for line in self.buff_lines(int(b)):
                text, _, value = line.rpartition(': ')
                out.append(f'{target}: {text} {value}' if target else line)
        return out

    def _lines(self, guid: int, base: str) -> list[str]:
        v = self.R.get(guid)['v']
        out: list[str] = []
        for _, b in sorted(_items(v, base, 'GUID')):
            out += self.buff_lines(int(b))
            out += self.functional_lines(int(b))
        return out

    def effect_lines(self, guid: int) -> list[str]:
        return self._lines(guid, '/Effect/Buffs')

    def boost_lines(self, guid: int) -> list[str]:
        return self._lines(guid, '/ItemWithBoost/BoostBuffs')

    def mythic_lines(self, guid: int) -> list[str]:
        """ヒロイック(Mythic)の専門家の追加分: 「必要名声: N」と、神話効果(/Item[0]/MythicEffect)の行。ヒロイックでなければ空"""
        v = self.R.get(guid)['v']
        mythic = v.get('/Item[0]/MythicEffect')
        if not mythic or mythic == '0':
            return []
        out = []
        if v.get('/Item[0]/NeededPrestige'):
            out.append(f"必要名声: {self._number(float(v['/Item[0]/NeededPrestige']))}")
        return out + self._lines(int(mythic), '/Effect/Buffs')
