#!/usr/bin/env python3
"""アイテムの items-full.json に、ゲーム3.0の変更を当てる。

入力 : _local/anno-official-data/v3.0.1-planner/item_catalog.json (Anno 117 Planner v1.0.0。効果文)
       _local/anno-official-data/v3.0.2-steam/assets.xml (確率つきの取得先。tools/assets_item_sources.py)
       説明文・覚醒のヒントと条件は assets.xml (tools/assets_item_conditions.py)
出力 : packages/shared/public/data/items-full.json (既存の項目は直接直し、新しい項目を足す)

注意: tools/build-items-ja.py は2.1のゲームデータ(assets.xml)から全件を作り直すスクリプトで、3.0のデータでは動かない。
      build-items-ja.py を実行したあとは、必ずこのスクリプトも実行して3.0の変更を当て直すこと。
      そのあと tools/normalize-item-quest-sources.py で、入手先のクエスト名をクエスト一覧の名前にそろえる。

やること:
1. 3.0で値が変わった既存の項目を直す(水道スペシャリスト2件。他の既存項目は、カタログの数値と突き合わせて差が無いことを確認済み)
2. 3.0で消えた項目(90573 花形の潜り手)と、専門家ではない項目(157067 厄介な監査)を取り除く
3. 2.1に無かった項目(DLC03の専門家・船長)を足す(あれば作り直す)
   - 効果文: カタログの効果行から「項目: 値」「対象: 項目 値」を作る
   - 取得先: build-items-ja.py と同じ書式にする(「NPC名との取引・契約・撃破ドロップ」「祭りの報酬」「来訪者イベントの報酬」など)。
     取引・祭りなどの確率つきの取得先が11件以上ある項目は「多数の交易商・祭りからランダム入手（低確率）」にまとめる
3b. 全項目の確率つきの取得先(取引・契約・撃破ドロップ・祭り・来訪者・スキルの報酬)を assets.xml から作り直す(tools/assets_item_sources.py)。
    表示する行が11件以上なら、まとめ表示にする。クエスト・栄誉の殿堂も assets.xml から作る(tools/assets_quest_sources.py)。ライバル撃破の行はそのまま残す
4. 手で確かめた直しを当てる
5. 全項目の説明文・覚醒のヒントと条件を assets.xml の値にする
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_item_conditions import load_item_texts  # noqa: E402
from assets_item_sources import load_item_sources  # noqa: E402
from assets_quest_sources import load_quest_and_fame_sources  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PLANNER = ROOT / '_local' / 'anno-official-data' / 'v3.0.1-planner'
CATALOG = PLANNER / 'item_catalog.json'
# クエストの名前: 取得先のクエスト(GUID) -> 題名の文字ID(quests.json) -> 日本語(quest_texts_japanese.json)
QUESTS = PLANNER / 'quests.json'
QUEST_TEXTS = PLANNER / 'quest_texts_japanese.json'
# 日本語の題名が空のクエストは、英語の題名を出す(Item Inspector の英語テキストに入っている)
EN_TEXTS = ROOT / '_local' / 'anno-official-data' / 'v3.0.1-item-inspector' / 'loca' / 'english.json'
# 2.1にあった項目(これ以外が3.0の新しい項目で、毎回作り直す)
ITEMS_V21 = ROOT / '_local' / 'anno-official-data' / 'v3.0.1-item-inspector' / 'items-2.1.csv'
ITEMS = ROOT / 'packages' / 'shared' / 'public' / 'data' / 'items-full.json'
# クエスト一覧（クエストの名前。tools/build-quests-data.py が作る）
QUESTS_LIST = ROOT / 'apps' / 'wiki' / 'docs' / 'wiki' / 'quests-list.json'
# 3.0.2で、どの入手元にも無いアイテム（栄誉の殿堂）の数。変わったら警告する
HALL_OF_FAME_COUNT = 11
ZW = '​'
# 90573: 3.0で消えた「花形の潜り手」。157067: 「厄介な監査」はクエストで付く負の効果で、専門家ではない(分類なし・Quest)
REMOVED = {'90573', '157067'}
VALUE_FIX = {  # guid -> [(旧, 新)] 効果文の差し替え(3.0のパッチノートと、Planner のカタログの値)
    '42054': [('水の供給: +200%', '水の供給: +100%')],
    '106397': [('水の供給: +50%', '水の供給: +25%')],
}
# 強化後の効果を、Item Inspector 3.0 の items.csv の値で丸ごと差し替える(guid -> 効果のリスト)
# ティランナ: 2.1は追加の品物がティリアンパープル。3.0は顔料になり、品物の置換(ティリアンパープル→顔料)も付く
BOOST_FIX = {
    '160513': ['生産性: +50%', '追加の品物: 顔料 1/2', '品物の置換: ティリアンパープル → 顔料', '維持費: -35%'],
}
# 強化後の効果がゲームの不具合とみられるもの(Item Inspector 3.0.1 の items.csv で確認。実機では未確認。2026-11-19 ユーザー判断)。
# 3.0の新しい項目は手順3で作り直されるため、手順4の最後に当てる
BOOST_NOTE = {
    # セベクホテプ: パンティテスの強化効果(160086 パンの消費 -30%)の使い回し。対象のナイルの造船所はパンを消費しない
    # 3.0.2で強化後の効果が専用の値に直った（船の建造速度 +100%・建造費 -60%・範囲効果 知識 +3）
    '185142': ['維持費: -35%（未確認です）', '範囲効果: 知識 +2（未確認です）', '範囲効果: 名声 +1（未確認です）'],  # プラウトゥス（3.0.2。幸福度 +2 から知識 +2 に）
    '185136': ['船の建造速度: +100%（未確認です）', '船の建造費: -60%（未確認です）', '範囲効果: 知識 +3（未確認です）'],
    # コンセンティア: 3.0.2で強化後の効果もフーイと別になった（Buff 185164。3.0.1まではフーイと同じ 185131）
    '185162': ['生産性: +75%（未確認です）', '追加の品物: ブローチ 1/6（未確認です）', '必要な労働力: +50%（未確認です）'],
    # エウリュレオーニス: 強化すると募集費用 -75%→-20%、募集速度 +100%→+40% に弱まる(3.0から同じ)
    '156729': ['兵士の募集費用: -20%', '兵士の募集速度: +40%', '人々: +0.5', '幸福度: -1', '信仰: +10'],
    # ラムセス: Planner では強化効果(183261)が空だが、3.0.1 の assets.xml には住居の幸福度 +2・信仰 +3 がある。
    # 通常の効果(183260)にある対象の指定(シストラム 151701)が強化後には無い
    '183259': ['幸福度: +2', '信仰: +3', '（対象の指定がデータにありません。動作は未確認です）'],
}
# 符号の修正(Item Inspector v3.0.0.1・Planner v1.2.0 で直った。2026-11-09)
# 新しい項目は毎回カタログ(v1.0.0)から作り直すため、追加の後に当てる。効果・強化後の効果の両方が対象
# 河川の流れ: 「+」から「-」に。71521 は PS5 実機(2026-11-15)で「積荷による減速 +65%」「向かい風による影響 +65%」を確認済み
RIVER = '河川の流れによる悪影響：: '
# 実機(PS5)の表記は「積荷による減速」(2026-11-15 ユーザー確認)。2.1由来の「積荷の重量による減速」を直す
CARGO_OLD, CARGO_NEW = '積荷の重量による減速', '積荷による減速'
SIGN_FIX = {  # guid -> [(旧の効果文, 新の効果文)]
    '159509': [(RIVER + '+10%', RIVER + '-10%')],
    '181028': [(RIVER + '+20%', RIVER + '-20%')],
    '181024': [(RIVER + '+100%', RIVER + '-100%')],
    '180888': [(RIVER + '+50%', RIVER + '-50%'), (RIVER + '+100%', RIVER + '-100%')],
    '71521': [('積荷の重量による減速：-65%', '積荷の重量による減速：+65%'), ('向かい風による影響: -65%', '向かい風による影響: +65%'),
              ('積荷の重量による減速：-75%', '積荷の重量による減速：+75%'), ('向かい風による影響: -75%', '向かい風による影響: +75%')],
}
# DLC03のヒロイックの専門家5件の効果。カタログにはヒロイック効果（島単体の効果）と専用の名声コストが無く、
# セベクホテプは効果の中身も違っていたため、アイテム一覧画面のツールチップ（PS5実機、2026-11-16 ユーザー確認）の値で差し替える。
# 書き方は2.1のヒロイックの専門家（「範囲効果: 名声 +2」「必要名声: 5000」「効果範囲: 酒場 +20%」）に揃える。
# 強化後の効果は画面に出ないので変えない（「すべての施設: 」だけ「範囲効果: 」に直す）
HEROIC_FIX = {
    '185129': ['生産性: +35%', '維持費: -50%', '必要な労働力: +35%', '範囲効果: 人々 +1', '範囲効果: 健康 +1',
               '必要名声: 16000', 'ナツメヤシ農場: 追加の品物: ビール 1/7'],  # フーイ
    # コンセンティア: 3.0.1でフーイと別の効果になった（Planner v1.4.0・Item Inspector 3.0.1.0 の Buff 185163）。
    # 3.0.1の値はPS5の実機では未確認。ヒロイック効果と名声コスト（MythicEffect・NeededPrestige）は3.0から変わっていない
    # 3.0.2: ヒロイック効果がフーイの使い回し（ナツメヤシ農場のビール）から、服屋の範囲効果（収入 +2・名声 +1。Buff 185168）に変わった
    '185162': ['生産性: +50%', '必要な労働力: +50%',
               '必要名声: 12000', '服屋（島単体）: 範囲効果: 収入 +2', '服屋（島単体）: 範囲効果: 名声 +1'],  # コンセンティア
    '185136': ['船の建造速度: +75%', '船の建造費: -40%', '範囲効果: 知識 +3', '必要名声: 14000', '交易収益: +25%'],  # セベクホテプ
    '185170': ['生産性: +35%', '維持費: -15%', '必要名声: 16000',
               '石炭に依存する施設: 燃料の効率 +100%', '石炭に依存する施設: 幸福度 範囲効果 -1'],  # タウセルト
    # 3.0.2: 範囲効果が 幸福度 +1 から 知識 +1 に変わった（Buff 185145。3.0.1まではタウセルトの 166582 の使い回し）
    '185142': ['維持費: -25%', '範囲効果: 知識 +1', '範囲効果: 名声 +1', '必要名声: 10000',
               '効果範囲: 祭壇 +20%', '名声: +3%'],  # プラウトゥス
}
# レジェンダリーの専門家の表記の直し（アイテム一覧画面のツールチップ、PS5実機、2026-11-16 ユーザー確認）
# guid -> [(旧の文字列, 新の文字列, 強化後の効果にも当てるか)]。効果文の中の部分文字列を置き換える
LEGENDARY_TEXT_FIX = {
    '175089': [('すべての施設: 筆記板の供給が必要 ', '住居の需要を提供する: 筆記板', True)],  # スプリウス・ウェロ
    '172289': [('品物の移送速度', '積み込み速度', True)],  # ユリア・プブリカ（画面は「積み込み速度」）
    # 小スコルピオ: 3.0.1で効果が兵士の募集速度に変わった。画面（2026-11-19 ユーザー確認）は「地域における募集スピード +75%」
    '166523': [('すべての施設: 兵士の募集速度 ', '地域における募集スピード: ', True),
               ('募集施設: 兵士の募集速度 ', '地域における募集スピード: ', True)],
    '179657': [('追加生産力：スイレンの生産力: 75%', '追加生産力：スイレンの生産力: +75%', False)],  # スイレン採集者（画面は+75%。レア）
    '179659': [('追加生産力：ザクロの生産力: 75%', '追加生産力：ザクロの生産力: +75%', False)],  # 果樹園の監督（画面は+75%）
    '179655': [('追加生産力：ゴマの生産力: 75%', '追加生産力：ゴマの生産力: +75%', False)],  # 油の種に囁く者（画面は+75%）
    # ラエウィヌス: データは量30・間隔10分（GenerateLimitedLodeAmount/Minutes）。英文は「Replenishes {}t of {} every {} minutes」で
    # 30t・10分ごとの意味。日本語の公式文「{}を{}分毎に{}t補充する」は語順が英文と違い、実機は「30を黒曜石鉱床分毎に10t補充する」と崩れて出る（2026-12-11）
    '160528': [('有限の鉱床: 黒曜石鉱床 30 10', '有限の鉱床: 10分ごとに黒曜石鉱床が30t補充される（島単体）', False)],
    # 交易収益: データは「獲得する品物 量・売却する品物 量」（PassiveTradeReward）。公式の日本語文「NPCに{}を{}t売却するごとに{}を{}t獲得する」は
    # 語順が英文と違い、実機では値が入れ違って崩れて出る（2026-12-11 ユーザー確認）。「売却 → 獲得」の文に直す
    '160084': [('交易収益: 1 金 25 パン', '交易収益: パン25tを売却するごとに金1tを獲得', False),
               ('交易収益: 1 ワイン 10 パン', '交易収益: パン10tを売却するごとにワイン1tを獲得', False)],
    '160494': [('交易収益: 1 黒曜石 1 金', '交易収益: 金1tを売却するごとに黒曜石1tを獲得', False)],
}
# 2.1から在るアイテムは「対象」の文字列を作り直さないので、3.0.1で変わった対象をここで直す（guid -> [(旧, 新)]）
# 近視の石工: 3.0.1で小像のチェーンの対象が大理石工房から大理石の採石場に（Item Inspector 3.0.1.0 の Targets 3138→2954）
TARGET_FIX = {
    '156688': [('大理石工房', '大理石の採石場')],
    # 3.0.2: 防具チェーンの対象（資産プール182367）にラティウムの木こりが加わった
    '50291': [('防具工房、', '防具工房、木こり、'), ('養豚場、', '養豚場、サンガ牛牧場、'),
              ('防具、鉄鉱山', '鉄鉱山')],  # 「防具」は建物名でないので削る
    # 対象の文が2.1のデータのままで、3.0で生産チェーンに加わったアイギュプトなどの建物が抜けていた（2026-12-14 に全540件を照合）
    '44086': [('塩田', '塩田、サンガ牛牧場、木こり')],
    '44142': [('養豚場', '養豚場、雁狩り小屋')],
    '44082': [('オーロックス牧場', 'オーロックス牧場、サンガ牛牧場')],
    # 対象の建物が少ない生産チェーンは、建物名を全部書いてリンクできるようにする（ユーザー指示 2026-12-14）
    '179649': [('ハスの茶の生産チェーン', '青スイレン農園、養蜂場、煎じ茶工房')],
    '184812': [('日干しレンガの生産チェーン', '泥レンガ集積場、葦採集者、泥干し工房')],
    '184821': [('ラクダの生産チェーン', 'ラクダ牧場')],
    '181017': [('象牙の小箱の生産チェーン', '大型獣の狩猟小屋、金鉱、金選鉱、金細工工房、錠前師')],
    # 「生産施設」はほぼ全ての生産施設を指すので、意味が分かる名前にする（ユーザー指示 2026-12-14）
    '80221': [('生産施設', 'すべての生産施設')],
    # 武器鍛冶師は建物名でない。assets.xml の対象は武器工房
    '51450': [('武器鍛冶師', '武器工房')],
    # ゲームの表記は「すべての葦農場」だが、assets.xml の対象は葦採集者だけ（葦畑は含まない。ユーザー指示 2026-12-14）
    '159505': [('すべての葦農場', '葦採集者')],
    # ゲームの表記は「すべての施設」だが中身は住居だけで、同じ名前で中身の違う集まりが2つある。住居名を書く（ユーザー指示 2026-12-14）
    '155786': [('すべての施設', '陶工の住居、奉唱巫女の住居')],
    '183253': [('すべての施設', 'エクィテスの住居、パトリキの住居、アルダーの住居、ノビレスの住居、奉唱巫女の住居、ギムナシアリコスの住居')],
    # 3.0.2: 金鉱石の専門家の対象が金鉱1種から、金選鉱・金鉱の総称（資産プール68109）に広がった
    '144876': [('金鉱', '金鉱山と砂金採り')],
    '144878': [('金鉱', '金鉱山と砂金採り')],
}
# 3.0.1で効果・対象が変わり、PS5の実機ではまだ確かめていないもの。アイテム一覧で名前の横に「未確認」の札を出す
CAUTION_301 = '3.0.1で変わった値です（未確認）'
# 3.0.1で変わった6名（タンティエマニ・コンセンティア・デキムス・小スコルピオ・ガイウス・近視の石工）は
# 2026-11-19 にPS5のアイテム一覧の画面で確認済み（ユーザーのスクショ）。新しく変わったものが出たらここに足す
CHANGED_301 = {
}
# 3.0.2 で効果が変わり、PS5の実機ではまだ確かめていないもの（層重ねの鎧職人。ヒロイック3名の通常の効果は2026-12-17に確認し、強化後は BOOST_NOTE の行に注記）
CAUTION_302 = '3.0.2で変わった値です（未確認）'
CHANGED_302: set = set()  # 層重ねの鎧職人（50291）は2026-12-18 に実機で、ラティウムの木こりに効果が出るのを確認したので外した。新しく変わったものが出たらここに足す
# ミウト・キャットゥルス: 実機の画面（アイテム一覧のツールチップ、2026-11-16）は「（総督のヴィラ）: ネズミの危険性を抑える。」で、
# 範囲は総督のヴィラ、ネズミの危険性の数値は表示されない（ユーザー指示で、数値は「ゲーム内で確認できません」とする）
NO_NUMBER_NOTE = '（数値はゲーム内で確認できません）'
VILLA_ITEMS = {'159507', '181026'}  # ミウト、キャットゥルス
ALLOCATION_JA = {'Villa': '住居', 'Ship': '船'}
CONTRACT_TIER_JA = {0: '並', 1: '良', 2: '最高'}
POOL_THRESHOLD = 11
# 2.1からある項目の取得先を作り直すときに表示する相手(元データの GUID -> 表示名)。tools/build-item-source-kinds.py の NPC_NAME と同じ。
# 元データには、キャンペーン専用の交易商・皇帝(ユリア・アウグスタ)、ライバル(契約の相手)も入っているが、取得先の文には出さない。
SHOWN_OWNER = {
    27079: 'マンクス', 27124: 'コルヴィヌス', 32777: 'ディアナ', 32778: 'ウァレリア', 153068: 'ウァレリア',
    37494: 'ウォアダ', 37495: 'カエソ', 145051: 'カエシリア', 153067: 'ヘロン地方長官',
    153069: 'カシュタのカンディス', 31637: 'カリドゥス',
}
POOL_KIND_ORDER = {'research': 0, 'visitors': 1, 'festival': 2, 'trader': 3, 'contract': 4, 'shipDrop': 5}
def tx(t) -> str:
    return (t.get('japanese', '') if isinstance(t, dict) else str(t or '')).replace(ZW, '')


def main() -> None:
    cat = json.loads(CATALOG.read_text(encoding='utf-8'))
    assets = cat['assets']
    known = {r['GUID'] for r in csv.DictReader(ITEMS_V21.open(encoding='utf-8'))}
    items = json.loads(ITEMS.read_text(encoding='utf-8'))
    quest_texts = json.loads(QUEST_TEXTS.read_text(encoding='utf-8'))
    en_texts = json.loads(EN_TEXTS.read_text(encoding='utf-8'))
    quest_name = {}
    for q in json.loads(QUESTS.read_text(encoding='utf-8'))['quests']:
        title = str(q.get('title'))
        ja_name = quest_texts.get(title, '').replace(ZW, '')
        en_name = en_texts.get(title, '').replace(ZW, '')
        if ja_name:
            quest_name[str(q['guid'])] = f'クエスト「{ja_name}」'
        elif en_name:
            quest_name[str(q['guid'])] = f'クエスト「{en_name}」（日本語名は未確認です）'

    def name(guid) -> str:
        a = assets.get(str(guid))
        return tx(a['loca']) if a and a.get('loca') else ''

    def pool_names(guids) -> str:
        return '、'.join(n for n in (name(g) for g in guids) if n)

    def lines(buffs) -> list[str]:
        out = []
        for b in buffs or []:
            for l in b.get('lines', []):
                out.append(f"{tx(l['text'])}: {l['value']}")
            f = b.get('functional')
            if f:
                target = pool_names(f.get('targets', []))
                for fb in f['buffs']:
                    for l in fb.get('lines', []):
                        out.append(f"{target}: {tx(l['text'])} {l['value']}" if target else f"{tx(l['text'])}: {l['value']}")
        return out

    def sources(item) -> tuple[list[str], bool]:
        fixed, pool, caution = [], [], False
        for s in item['sources']:
            kind, pct = s['kind'], f"{s['chance'] * 100:.3f}%" if 'chance' in s else ''
            owner = name(s['owner']) if 'owner' in s else ''
            if kind == 'trader' and owner:
                pool.append(f'{owner}との取引（{pct}）')
            elif kind == 'contract' and owner:
                pool.append(f"{owner}との契約（{CONTRACT_TIER_JA.get(s.get('tier'), '？')}）（{pct}）")
            elif kind == 'shipDrop' and owner:
                pool.append(f'{owner}との撃破ドロップ（{pct}）')
            elif kind == 'festival' and owner:
                pool.append(f'{owner}の報酬（{pct}）')
            elif kind == 'visitors':
                pool.append(f'来訪者イベントの報酬（{pct}）')
            elif kind == 'quest' and quest_name.get(str(s.get('owner'))):
                fixed.append(quest_name[str(s['owner'])])
            elif kind == 'hallOfFame':
                fixed.append('栄誉の殿堂')
            elif kind == 'rival' and owner:
                fixed.append(f'{owner}を撃破')
            else:
                fixed.append('未確認です')
                caution = True
        results = fixed + (['多数の交易商・祭りからランダム入手（低確率）'] if len(pool) >= POOL_THRESHOLD else pool)
        return list(dict.fromkeys(results)), caution

    # 1. 値の修正と 2. 削除
    for it in items:
        for old, new in VALUE_FIX.get(str(it['guid']), []):
            if new in it['effects']:
                continue
            if old not in it['effects']:
                sys.exit(f"{it['nameJa']}: 直す文が見つからない: {old} / {it['effects']}")
            it['effects'] = [new if e == old else e for e in it['effects']]
    for it in items:
        if str(it['guid']) in BOOST_FIX:
            it['boostEffects'] = BOOST_FIX[str(it['guid'])]
    before = len(items)
    items = [i for i in items if str(i['guid']) not in REMOVED]
    removed = before - len(items)

    # 3. 追加
    added = []
    for q in cat['items']:
        guid = str(q['guid'])
        if guid in known or guid in REMOVED:
            continue
        src, caution = sources(q)
        boost = q.get('boost')
        entry = {
            'guid': guid,
            'nameJa': tx(q['loca']),
            'nameEn': q['loca']['english'],
            'rarity': q['rarity'],
            'niche': q['niche'],
            'price': str(int(q['tradePrice'])) if q.get('tradePrice') else '',
            'description': '',  # 手順5で入れる
            'effects': lines(q['effect'].get('buffs')),
        }
        if boost:
            entry['boostHint'] = tx(boost.get('hint'))
            entry['boostEffects'] = lines(boost.get('buffs'))
            entry['boostCondition'] = ''  # 手順5で入れる
        entry['targets'] = pool_names(q['effect'].get('targets', []))
        entry['source'] = src
        entry['sourceCaution'] = caution
        entry['allocation'] = ALLOCATION_JA.get(q['allocation'], q['allocation'])
        index = next((n for n, i in enumerate(items) if str(i['guid']) == guid), None)
        if index is None:
            items.append(entry)
        else:
            items[index] = entry
        added.append(entry['nameJa'])


    # 3b. 全項目の取得先のうち、確率つきの抽選分(取引・契約・撃破ドロップ・祭り・来訪者・スキルの報酬)を assets.xml から作り直す。
    #     2.1の文のままだと、3.0で加わった相手(ヘロン・カンディス)が抜ける。Planner の確率は契約・撃破ドロップで
    #     「何も出ない枠」を数えておらず、値が大きい。tools/assets_item_sources.py はその枠も数える(2.1の旧データと一致を確認済み)。
    #     クエスト・栄誉の殿堂・ライバル撃破の行はそのまま残す。表示する行が11件以上なら、まとめ表示にする
    item_sources = load_item_sources()
    extra_sources = load_quest_and_fame_sources(item_sources)
    quest_title = {q['guid']: q['name'] for q in json.loads(QUESTS_LIST.read_text(encoding='utf-8'))}
    fame = [g for g, v in extra_sources.items() if v[0]['kind'] == 'hallOfFame']
    if len(fame) != HALL_OF_FAME_COUNT:
        print(f'[警告] 栄誉の殿堂（どの入手元にも無いアイテム）が {len(fame)}件です（以前は {HALL_OF_FAME_COUNT}件）: {sorted(fame)}')
    pool_line = re.compile(r'（[\d.]+%）$')
    refreshed = 0
    for it in items:
        guid = str(it['guid'])
        shown = {}  # (種類, 契約の段階, 相手) -> (並び順, 確率)。ウァレリアのように同じ名前が2人いるものは、確率の高い方を出す
        entries = 0
        for s in item_sources.get(int(guid), []):
            kind = s['kind']
            if kind == 'rival':
                continue
            if kind == 'research' or kind == 'festival':
                owner = name(s['owner'])
            elif kind == 'visitors':
                owner = ''
            else:
                owner = SHOWN_OWNER.get(s['owner'], '')
                if not owner:
                    continue
            entries += 1
            key = (kind, s.get('tier'), owner)
            order = (POOL_KIND_ORDER[kind], list(SHOWN_OWNER.values()).index(owner) if owner in SHOWN_OWNER.values() else 0, s.get('tier') or 0)
            shown[key] = (order, max(s['chance'], shown.get(key, (None, 0))[1]))
        # クエスト（クエスト一覧に無いクエストは出さない。使われていない部品など）と栄誉の殿堂も assets.xml から作る
        fixed = [f"クエスト「{quest_title[s['owner']]}」" for s in sorted(extra_sources.get(int(guid), []), key=lambda s: s.get('owner', 0))
                 if s['kind'] == 'quest' and s['owner'] in quest_title]
        if any(s['kind'] == 'hallOfFame' for s in extra_sources.get(int(guid), [])):
            fixed.append('栄誉の殿堂')
        kept = fixed + [x for x in it.get('source', []) if not pool_line.search(x) and not x.startswith('クエスト「') and x != '栄誉の殿堂'
                        and x not in ('多数の交易商・祭りからランダム入手（低確率）', '来訪者イベントの報酬')]
        if entries >= POOL_THRESHOLD:
            lines_new = kept + ['多数の交易商・祭りからランダム入手（低確率）']
        else:
            texts_new = []
            for (kind, tier, owner), (order, chance) in sorted(shown.items(), key=lambda kv: kv[1][0]):
                pct = f'{chance * 100:.3f}%'
                texts_new.append('来訪者イベントの報酬（' + pct + '）' if kind == 'visitors'
                                 else f'スキル「{owner}」の報酬（{pct}）' if kind == 'research'
                                 else f'{owner}の報酬（{pct}）' if kind == 'festival'
                                 else f'{owner}との取引（{pct}）' if kind == 'trader'
                                 else f'{owner}との契約（{CONTRACT_TIER_JA.get(tier, "？")}）（{pct}）' if kind == 'contract'
                                 else f'{owner}との撃破ドロップ（{pct}）')
            lines_new = kept + texts_new
        lines_new = list(dict.fromkeys(lines_new))
        if lines_new != it.get('source'):
            it['source'] = lines_new
            refreshed += 1

    # 対象の直しは、3.0の項目を作り直した後に当てる
    for it in items:
        for old, new in TARGET_FIX.get(str(it['guid']), []):
            # 直し済みなら何もしない（語を足す直しは新が旧を含み、削る直しは旧が新を含む）
            if new in it['targets'] and (old in new or old not in it['targets']):
                continue
            if old not in it['targets']:
                sys.exit(f"{it['nameJa']}: 直す対象が見つからない: {old} / {it['targets']}")
            it['targets'] = it['targets'].replace(old, new)

    # 4. 符号を直す(すでに直っていれば何もしない)
    for it in items:
        for old, new in SIGN_FIX.get(str(it['guid']), []):
            for key in ('effects', 'boostEffects'):
                if key in it:
                    it[key] = [new if e == old else e for e in it[key]]
        for key in ('effects', 'boostEffects'):
            if key in it:
                it[key] = [e.replace(CARGO_OLD, CARGO_NEW) for e in it[key]]
        for old, new, also_boost in LEGENDARY_TEXT_FIX.get(str(it['guid']), []):
            keys = ('effects', 'boostEffects') if also_boost else ('effects',)
            for key in keys:
                if key in it:
                    it[key] = [e.replace(old, new) for e in it[key]]
        # 公式の日本語「新しい需要が解除された！」は英文 "New needs unlocked!" の訳で不自然（解放が自然）。効果は住居への追加の需要
        # （AdditionalNeedsDemand）なので、意味が分かる文に直す（ユーザー指示 2026-12-11。ヒロイックの専門家6名）
        for key in ('effects', 'boostEffects'):
            if key in it:
                it[key] = [e.replace('新しい需要が解除された！: ', '住居に新しい需要が加わる: ') for e in it[key]]
        # 範囲効果の表記: ゲームの画面は「収入 範囲効果 +2」。カタログの「すべての施設: 」を「範囲効果: 」にそろえる（ユーザー指示 2026-11-16）
        for key in ('effects', 'boostEffects'):
            if key in it:
                it[key] = [('範囲効果: ' + e[len('すべての施設: '):]) if e.startswith('すべての施設: ') else e for e in it[key]]
        if str(it['guid']) in VILLA_ITEMS:
            if str(it['guid']) != '181026':  # キャットゥルスは3.0.2で対象が穀物庫に直った。数値の扱いは据え置き
                it['targets'] = '総督のヴィラ'
            for key in ('effects', 'boostEffects'):
                if key in it:
                    it[key] = [re.sub(r'^(ネズミの危険性を抑える。): -?\d+%$', r'\1' + NO_NUMBER_NOTE, e) for e in it[key]]
        # ヒロイック（Mythic）は同じ専門家を1人までしか得られず、得るたびに来訪者の抽選の箱が減って確率が変わる。
        # そのため来訪者の確率は出さない（ユーザー指示 2026-11-17。2.1由来は1/30、DLC03は1/35で、どちらも一定ではない）
        if it.get('rarity') == 'Mythic':
            it['source'] = list(dict.fromkeys(
                '来訪者イベントの報酬' if s.startswith('来訪者イベントの報酬（') else s for s in it.get('source', [])))
        if str(it['guid']) in CHANGED_301:
            it['caution'] = CAUTION_301
        if str(it['guid']) in CHANGED_302:
            it['caution'] = CAUTION_302
        if str(it['guid']) in HEROIC_FIX:
            it['effects'] = list(HEROIC_FIX[str(it['guid'])])
            it['boostEffects'] = [e.replace('すべての施設: ', '範囲効果: ') for e in it.get('boostEffects', [])]
        if str(it['guid']) in BOOST_NOTE:
            it['boostEffects'] = list(BOOST_NOTE[str(it['guid'])])

    # 5. 説明文・覚醒のヒントと条件(覚醒の無い項目は、持っていないキーを足さない)
    texts = load_item_texts()
    for it in items:
        found = texts.get(str(it['guid']))
        if found is None:
            sys.exit(f"{it['nameJa']}: assets.xml にアイテムが無い: {it['guid']}")
        for key, value in found.items():
            if key in it or value:
                it[key] = value

    ITEMS.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding='utf-8', newline='\n')
    print(f'削除 {removed}件、追加 {len(added)}件、取得先を作り直した既存項目 {refreshed}件、合計 {len(items)}件')


if __name__ == '__main__':
    main()
