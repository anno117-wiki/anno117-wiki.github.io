"""クエストの分かれ道の条件のうち、「内部の変数を比べる条件」(ConditionCompareVariable) を読める文にする。

変数名は開発者が付けた英語名で、意味はこの表に作者が書いた（名前と、その変数を書き換える選択肢・場面からの読み取り。実機では未確認）。
表に無い変数は「内部の記録「名前」…」という形で、名前と値をそのまま出す。

読み方の約束（実データで確かめた）:
  - 比べる相手の値が省略された条件は「偽（0）」と比べている。例: 依頼を断ると true になる変数の条件で、
    「満たす」側が、断っていない場合に進む場面につながっている。
  - 比べ方（ComparisonOperation）が省略されたものは「以上」（AtLeast）とみなす。ゲームの既定値（properties.xml の
    ConditionCompareVariable の DefaultValues）がそうなっている。例: 「マンクスのローマ好感度が50以上」
"""

# 真偽の変数: 変数名 -> (真のときの文, 偽のときの文)
BOOL_VARS = {
    "004_FoundPhilosophers": ("哲学者を見つけた", "哲学者をまだ見つけていない"),
    "Act3_Calidus_got_Caeso_deal": ("カリドゥスの提案をカエソに伝えた", "カリドゥスの提案をカエソに伝えていない"),
    "Bribe": ("賄賂を使った", "賄賂を使っていない"),
    "WeightedDie": ("平民からサイコロを買った", "平民からサイコロを買っていない"),
    "DiceDone": ("サイコロの件を終えた", "サイコロの件を終えていない"),
    "IngredientExamined": ("材料を調べた", "材料を調べていない"),
    "KitchenDone": ("調理場の件を終えた", "調理場の件を終えていない"),
    "LegateDone": ("軍団長の件を終えた", "軍団長の件を終えていない"),
    "KilledFavillus": ("ファビルスを倒した", "ファビルスを倒していない"),
    "SearchedDock": ("港を調べた", "港を調べていない"),
    "SearchedDrome": ("競馬場を調べた", "競馬場を調べていない"),
    "SearchedTavern": ("酒場を調べた", "酒場を調べていない"),
    "PlayerStockedUpInTime": ("艦隊が来る前に備蓄を済ませた", "艦隊が来る前に備蓄を済ませていない"),
    "GotCrewList": ("追加雇用者の名簿を手に入れた", "追加雇用者の名簿を手に入れていない"),
    "GotKashtaBlade": ("カシュタの武器を手に入れた", "カシュタの武器を手に入れていない"),
    "GotKitchenKnife": ("包丁を手に入れた", "包丁を手に入れていない"),
    "GotLovePendant": ("愛のペンダントを手に入れた", "愛のペンダントを手に入れていない"),
    "GotMurderWeapon": ("凶器を手に入れた", "凶器を手に入れていない"),
    "GotTheaterPlay": ("劇の証拠を手に入れた", "劇の証拠を手に入れていない"),
    "JumpTo_AnubimGates": ("アヌビスの門への移動先を表示した", "アヌビスの門への移動先を表示していない"),
    "JumpTo_SnakeBlade": ("蛇の刃への移動先を表示した", "蛇の刃への移動先を表示していない"),
    "TheaterPlay_HintPossible": ("劇場の手がかりを聞ける", "劇場の手がかりをまだ聞けない"),
    "UnlockDiverHintAtValeria": ("潜水夫の手がかりを解放した", "潜水夫の手がかりを解放していない"),
    "ValeriaHub_AddKitchenStaffAnswer": ("調理場の使用人の答えを加えた", "調理場の使用人の答えを加えていない"),
    "ValeriaHub_AddLeadKashtanBlade": ("カシュタの刃の手がかりを加えた", "カシュタの刃の手がかりを加えていない"),
    "Campaign_Act2_IsRomanized": ("ローマ化した", "ローマ化していない"),
    "Campaign_Act2_StartedThroughCampaign": ("キャンペーンから第2幕を始めた", "キャンペーンから第2幕を始めていない（単独で始めた）"),
    "Campaign_Act3_StartedThroughCampaign": ("キャンペーンから第3幕を始めた", "キャンペーンから第3幕を始めていない（単独で始めた）"),
    "Campaign_FreeBenBaalion": ("ベン・バーリオンを自由にした", "ベン・バーリオンを自由にしていない"),
    "Campaign_LuciusAlive": ("ルキウスが生きている", "ルキウスが生きていない"),
    "Campaign_LuciusPaid": ("ルキウスに5,000デナリウスを渡した", "ルキウスに5,000デナリウスを渡していない"),
    "Campaign_MarciaConvinced": ("マルキアを説得した", "マルキアを説得していない"),
    "Campaign_MilitaryDone": ("軍事の件を終えた", "軍事の件を終えていない"),
    "DLC01_QL4-5_found_special_rock": ("特別な岩を見つけた", "特別な岩を見つけていない"),
    "DLC01_QL4-5_met_sybil_in_winter": ("冬にシビュラに会った", "冬にシビュラに会っていない"),
    "DLC03_MainStory_FinalDecisionActive": ("最終決断の場面に入っている", "最終決断の場面に入っていない"),
    "DeniedQuest": ("依頼を断った", "依頼を断っていない"),
    "DianaQuestDenied": ("ディアナの依頼を断った", "ディアナの依頼を断っていない"),
    "QuestDenied": ("依頼を断った", "依頼を断っていない"),
    "QuestAbandon": ("依頼を放棄した", "依頼を放棄していない"),
    "QuestAccepted": ("依頼を受けた", "依頼を受けていない"),
    "EscortEnd": ("護衛が終わった", "護衛が終わっていない"),
    "EvidencePublished": ("証拠を公表した", "証拠を公表していない"),
    "ExaminedCrewList": ("乗組員名簿を調べた", "乗組員名簿を調べていない"),
    "ExaminedKashtaBlade": ("カシュタの刃を調べた", "カシュタの刃を調べていない"),
    "ExaminedKitchenBlade": ("台所の刃を調べた", "台所の刃を調べていない"),
    "ExaminedLovePendant": ("愛のペンダントを調べた", "愛のペンダントを調べていない"),
    "ExaminedOrnateBlade": ("装飾された刃を調べた", "装飾された刃を調べていない"),
    "ExaminedTheaterPlay": ("劇を調べた", "劇を調べていない"),
    "FirstEvidenceFound_ValeriaNewInformation": ("最初の証拠でウァレリアの新しい情報が出た", "最初の証拠でウァレリアの新しい情報が出ていない"),
    "GotMummy1": ("ミイラ1を手に入れた", "ミイラ1を手に入れていない"),
    "GotMummy2": ("ミイラ2を手に入れた", "ミイラ2を手に入れていない"),
    "GotMummy3": ("ミイラ3を手に入れた", "ミイラ3を手に入れていない"),
    "HideForDecimus": ("デキムスから隠した", "デキムスから隠していない"),
    "OpenedCrate": ("木箱を開けた", "木箱を開けていない"),
    "PlayerArrivedInTime": ("間に合った", "間に合わなかった"),
    "SPQL019Accepted": ("カエソの輸送船の襲撃に同意した", "カエソの輸送船の襲撃に同意していない"),
    "ValeriaHub_AddLeadPendantLocation": ("ペンダントの手がかりを加えた", "ペンダントの手がかりを加えていない"),
    "ValeriaHub_AddLeadSnakeBlade": ("蛇の刃の手がかりを加えた", "蛇の刃の手がかりを加えていない"),
    "ValeriaHub_AddLeadTheaterPlay": ("劇の手がかりを加えた", "劇の手がかりを加えていない"),
    "ValeriaHub_FirstTimeExit": ("初めて出ようとしている", "初めてではない"),
    "ValeriaHub_FirstTimeOpened": ("初めて開いた", "初めてではない"),
    "MainStory_UpgradeRoman": ("ローマ層への進化を済ませた", "ローマ層への進化を済ませていない"),
    "good_food": ("晩餐の料理が良い出来だった", "晩餐の料理が良い出来ではなかった"),
    "good_god": ("晩餐の神への捧げ物が良い出来だった", "晩餐の神への捧げ物が良い出来ではなかった"),
    "good_song": ("晩餐の歌が良い出来だった", "晩餐の歌が良い出来ではなかった"),
    "perfect_banquet": ("晩餐が完璧だった", "晩餐が完璧ではなかった"),
    "BreadBasket_MainStory": ("穀物の本筋を進めている", "穀物の本筋を進めていない"),
    "Act1_BlockReactions": ("反応を止めている", "反応を止めていない"),
    "Campaign_StopDianaClickable": ("ディアナを選べなくした", "ディアナを選べなくしていない"),
    "Achievement_AnOfferYouCantRefuse_Valeria": ("ウァレリアの依頼に答えた", "ウァレリアの依頼にまだ答えていない"),
}

# 数の変数: 変数名 -> (名前, {値: 意味の文})。値の意味が分かるものだけ、右の表に書く
NUM_VARS = {
    "CluesGathered": ("集めた手がかりの数", {}),
    "Convincing": ("説得の得点", {}),  # ゲームの説明: 十分に高いとヒエロが戻ってくる
    "TimePassed": ("待った時間", {}),
    "CorrectAnswers": ("クイズの正解数", {}),
    "Investigation": ("屋敷の調査の進み具合", {}),  # ゲームの説明: ヘロンの師の手紙を見つけると進む
    "MegaReward": ("もらう報酬の種類", {1: "パトリキ向けの報酬", 2: "観客向けの報酬", 3: "中立の報酬"}),
    # 女王の建築家の繰り返しの選択画面。ゲームの説明: 選んだ選択肢を、次から外すための記録
    "Contract": ("「契約」の選択肢", {0: "「契約」の選択肢をまだ選んでいない", 1: "「契約」の選択肢をすでに選んだ"}),
    "Power": ("「武力」の選択肢", {0: "「武力」の選択肢をまだ選んでいない", 1: "「武力」の選択肢をすでに選んだ"}),
    "Trade": ("「交易網」の選択肢", {0: "「交易網」の選択肢をまだ選んでいない", 1: "「交易網」の選択肢をすでに選んだ"}),
    "Wealth": ("「富」の選択肢", {0: "「富」の選択肢をまだ選んでいない", 1: "「富」の選択肢をすでに選んだ"}),
    "AllianceState": ("同盟の相手", {0: "一人で対処する", 1: "ウァレリアと組んだ", 2: "ディアナと組んだ"}),
    "Annoyance DLC03_01": ("依頼を後回しにした回数", {}),  # ゲームの説明: 依頼の始まりを先送りした回数
    "AnubimGateNumber": ("アヌビスの門の番号", {}),
    "Campaign_Act1_DianaBirthdayPartyTracker": ("ディアナの誕生会の選択", {1: "ディアナをかばった", 2: "ディアナに来てほしいと乞うた"}),
    "Campaign_Act2_SuccessLevelGnaeus": ("第2幕でのグナエウスの成功度", {}),
    "Campaign_Act2_VoadaSolution": ("ウォアダの件の解決方法", {1: "軍事で解決した", 2: "外交で解決した"}),
    "Campaign_Act3_JuliaQuestCounter": ("第3幕のユリアの依頼の進み具合", {}),
    "Campaign_GnaeusPower": ("グナエウスの勢力", {}),
    "Campaign_JuliaPower": ("ユリアの勢力", {}),
    "Campaign_PowerStruggleSolution": ("権力争いの決着", {0: "キャンペーンが終わっていない", 1: "カリドゥスが勝った", 2: "ユリアが勝った"}),
    "Campaign_RememberRopeAmount": ("第1幕の第6部で記録した貯蔵庫の縄の在庫", {}),  # 貯蔵庫の縄を10刻み（最大70）で記録し、島を取り戻すときに同じだけ縄を返す
    "Colosseum_AudienceFavor": ("観客の支持", {}),
    "Colosseum_NeutralFavor": ("中立の支持", {}),
    "Colosseum_PatricianFavor": ("パトリキの支持", {}),
    "CultorStone": ("異端教団への入信を希望した回数", {}),
    "DLC03_EMA Path": ("選んだ道", {1: "穀物税の管理を掌握する", 2: "ヘロンの副業に加わる"}),
    "Act2_ConstructionMaterialCounter": ("建設資材の進み具合", {}),
    "INT Escort Loop Variable": ("護衛の繰り返し回数", {}),
    "Julia_MerchantSuccess": ("ユリアの商人の成功度", {}),
    "MM_HowManyCorrectAnswers": ("正解の数", {}),
    "MummificationSupplyStatus": ("ミイラ化の供給", {1: "ウァレリアまたはカンディスの注文に応じた", 2: "ヘロンの注文に応じた", 3: "何も供給しない"}),
    "MummyCondition": ("ミイラの状態の値", {}),
    "RNG": ("乱数の結果", {}),
    "Recurrence": ("「後で戻って決断する」を選んだ回数", {}),
    "RockfallCollectiblesCounter": ("落石で集めた品の数", {}),
    "Rockfall_CompletionType": ("落石の終わり方", {0: "どちらでもない", 1: "陸で終えた", 2: "船で終えた"}),
    "SPQLW006_Virtue": ("徳の得点", {}),
    "SPQL_ManxTendency": ("マンクスのローマ好感度", {}),  # ゲームの説明文: 全クエストを通じたマンクスのローマへの感情。高いほどローマ寄り（初期値50）
    "SpeakerSentAround": ("弁士を追い払った回数", {}),
    "ThievesVariable": ("泥棒の進み具合", {}),
    "TilesTracker": ("タイルの進み具合", {}),
    "Worthiness": ("ふさわしさの得点", {}),
    "insignificant_beast_counter": ("取るに足らない獣を選んだ回数", {}),
    "VulcanSacrifices": ("ウルカヌスに捧げた品物の数", {}),
    "Vulcanic_Fervour": ("ウルカヌス信仰の熱意", {}),
}

# 比べ方 -> 数の言い方
OP_SUFFIX = {"Equals": "", "MoreThan": "より多い", "LessThan": "未満", "AtMost": "以下", "AtLeast": "以上"}

_VALUE_KEYS = ("BoolValue", "IntValue", "FloatValue")
_VARIABLE_KEYS = ("IntVariableName", "FloatVariableName", "AssetVariableName", "BoolVariableName")


def _second(p):
    """比べる相手を (値, 変数名) で返す。省略されていれば (None, None)。"""
    value = variable = None
    for k, v in p.items():
        if not k.startswith("SecondVariable.Values."):
            continue
        tail = k.rsplit(".", 1)[-1]
        if tail in _VALUE_KEYS:
            value = v
        elif tail in _VARIABLE_KEYS:
            variable = v
    return value, variable


def _number(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f.is_integer() else f


def _label(var):
    if var in NUM_VARS:
        return NUM_VARS[var][0]
    return f"内部の記録「{var}」"


def variable_condition(p):
    """ConditionCompareVariable の引数（辞書）を読める文にする。"""
    var = p.get("VariableToCheck")
    if not var:
        return None
    op = p.get("ComparisonOperation", "AtLeast")
    value, other = _second(p)

    # 別の変数と比べる（例: グナエウスの勢力がユリアの勢力より多い）
    if other is not None:
        if var == "Challenger" and other == "InvalidChallenger":
            return "挑戦者が決まっていない" if op == "Equals" else "挑戦者が決まっている"
        suffix = OP_SUFFIX.get(op)
        if suffix is None:
            return None
        if var == "MP_VolcanoQuestLineOwner":
            return "この島の持ち主が、ウルカヌスのクエストの参加者である"
        return f"{_label(var)}が{_label(other)}" + ("と同じ" if op == "Equals" else suffix)

    # 真偽の変数（相手の値の省略は偽）
    if var in BOOL_VARS:
        true_text, false_text = BOOL_VARS[var]
        wants_true = value in ("1", "true", "True")
        if op != "Equals":
            return None
        return true_text if wants_true else false_text

    # 数の変数（相手の値の省略は0）
    n = _number(value) if value is not None else 0
    suffix = OP_SUFFIX.get(op)
    if n is None or suffix is None:
        return None
    if var in NUM_VARS:
        label, meanings = NUM_VARS[var]
        if op == "Equals" and n in meanings:
            return meanings[n]
        return f"{label}が{n:,}" + suffix if op != "Equals" else f"{label}が{n:,}"
    return f"{_label(var)}が{n:,}" + (suffix if op != "Equals" else "")


# ---- 変数以外の条件 ----
# 内部の部品の番号（クエストの別の場面など）は名前が引けない。分かる範囲だけを文にする。

_TAG_NAMES = {
    "Decimus_Ship1": "デキムスの船1",
    "Decimus_Ship2": "デキムスの船2",
    "MainStoryIsland": "メインストーリーの島",
    "RaceShip042": "レースの船",
}


def _tag(v):
    return _TAG_NAMES.get(v, "指定の島" if v and v.endswith("Island") else "指定のもの")


def _place(p, gname):
    """数える範囲（島の目印やセッション）。無ければ空"""
    tagged = p.get("ReadTaggedLocation")
    if tagged:
        return _tag(tagged) + "に"
    if p.get("CounterScope") == "Session":
        nm = gname(p.get("CounterScopeContext"))
        return f"{nm}に" if nm else ""
    return ""


def game_condition(tpl, p, gname):
    """変数以外の条件を文にする。読めなければ None。gname(guid) は名前を引く関数。"""
    if tpl == "ConditionPlayerCounter":
        ctr, amt = p.get("PlayerCounter"), p.get("CounterAmount", "1")
        less = p.get("ComparisonOp") == "LessThan"
        if ctr is None and gname(p.get("Context")):
            # 数える種類の指定が無く、対象が建物のもの = 建物の数
            return f"{_place(p, gname)}{gname(p.get('Context'))}が{amt}" + ("未満" if less else "以上")
        if ctr == "QuestComponentCreated":
            return "クエストの別の場面がまだ始まっていない" if less else "クエストの別の場面が始まっている"
        if ctr == "QuestComponentEnded":
            return "クエストの別の場面が終わっている"
        if ctr == "QuestObjectiveComponentSolved":
            return "別の目標を達成している"
        if ctr == "PatronDevotion":
            return f"指定の神の信仰度が{amt}以上"
        return None
    if tpl == "ConditionDoesQuestComponentExist":
        return "クエストの別の場面が進行中"
    if tpl == "ConditionDiplomacyState":
        nm = gname(p.get("Profile2"))
        return f"{nm}との外交の状態による" if nm else None
    if tpl == "ConditionAreaOwnedByHuman":
        return "指定の島をプレイヤーが所有している"
    if tpl == "ConditionObjectCount":
        tag, n = p.get("ObjectFilter.ReadObjectLabelOrTag"), p.get("Amount", "1")
        return f"{_tag(tag)}の数が{n}" if tag else None
    if tpl == "ConditionObjectPosition":
        target = gname(p.get("TargetPositionObjects.Values.ObjectFilter.ObjectGUID"))
        who = _tag(p.get("CheckedObjects.Values.ObjectFilter.ReadObjectLabelOrTag"))
        if not target:
            return None
        near = f"{target}の半径{p.get('Radius')}以内に"
        return near + (f"{who}がいる" if p.get("ExpectObjectExists", "1") != "0" else "自分の所有物がない")
    if tpl == "ConditionVolcanoPhaseActive":
        nm = gname(p.get("VolcanoPhase"))
        return f"火山が{nm}の段階" if nm else None
    if tpl == "ConditionSectorProjectPhaseActive":
        nm = gname(p.get("SectorProjectTrader"))
        return f"{nm}の事業が完了している" if nm and p.get("CheckForFinishedSectorProject") else None
    if tpl == "ConditionReligion":
        return "指定の島で、指定の神が信仰されている"
    return None
