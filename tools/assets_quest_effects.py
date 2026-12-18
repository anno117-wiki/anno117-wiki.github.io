"""クエストの報酬の効果(Effect)の中身を、1行の文にするモジュール。

例: 「パトリキの住居: 幸福度 +2（4時間）」

元データは assets.xml の Effect 資産（バフの数値・対象・効果時間）。文にする部分は、研究の効果で使っている
assets_effect_lines.EffectLines をそのまま使う（ゲーム自身の文言表 BuffUpgradeTextAndIcons を使うので、言い回しは公式）。

載せる範囲（誤った数値を載せないための決まり）:
  - EffectLines が文にできる効果だけ載せる。未対応のバフの項目（範囲全体の属性値・兵士の能力など、
    意味や単位が確かめられないもの）を1つでも含む効果は、None を返す（札は名前だけになる）
  - 物語の一文（効果の InfoDescription）は載せない。数値が無く、説明文だけが行になる効果も、None を返す
  - 数値は assets.xml の値のまま。実機では未確認

使い方:
    from assets_quest_effects import QuestEffectText
    text = QuestEffectText().text(94974)   # 'パトリキの住居: 幸福度 +2（4時間）'
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assets_effect_lines import ATTRIBUTES, EffectLines, UnsupportedProperty  # noqa: E402

DURATION_KEY = '/Effect/TimedEffect/EffectDuration'
ZERO_WIDTH = '\u200b'
# 「収入を供給されたパンから提供する」は読みにくいので、サイトのアイテム一覧(items.md の tidyText)と同じ書き方にする
SUPPLIED = re.compile(r'^(.+)を供給された(.+)から提供する$')
# 効果の範囲（EffectScope）の呼び方。島全体・地域全体に効く効果は、対象の建物が無いのでこれを対象の欄に出す
SCOPE_LABEL = {'Area': '島全体', 'AreasInSession': '地域全体'}
BONUS = '/AreaNeedAttributeBuff/BonusAttributes/'
# 値がそのまま「±N%」の項目: (バフの項目, 文言表の文言)。文言はゲーム自身の効果の説明に使われているもの
PERCENT_SPECS = (
    ('/BuildingUpgrade/WorkforceModifierInPercent', 'BuffOutputWorkforce/Text'),         # 住民による労働力
    ('/WarehouseUpgrade/AdditionalLoadingSpeedInPercent', 'BuffWarehouseLoadingSpeed/Text'),  # 積み込み速度
    ('/RecruitmentUpgrade/RecruitmentSpeedInPercent', 'BuffConstructionSpeed/RecruitmentText'),  # 兵士の募集速度
    ('/ResidenceUpgrade/ConsumptionModifierInPercent', 'BuffConsumptionModifier/Text'),  # 消費
)
BASE_SPEED = '/MovementUpgrade/BuffBaseSpeedUpgrade/'  # 移動速度。Percental が 1 のときだけ % と分かる（0 のときの単位は不明で、数字のみ）


def duration_text(ms: str | None) -> str:
    """効果時間（ミリ秒）を「4時間」「10分」にする。時間が無い（ずっと続く）ときは空"""
    if not ms:
        return ''
    minutes = round(float(ms) / 60000)
    if minutes % 60 == 0:
        return f'{minutes // 60}時間'
    return f'{minutes}分'


def _ja(loca: dict | None) -> str:
    """文言(日本語)から、単語間のゼロ幅スペース・改行・末尾のコロンを除く"""
    text = (loca or {}).get('japanese', '').replace(ZERO_WIDTH, '').replace('\n', ' ')
    return text.strip().rstrip('：:').strip()


class _QuestEffectLines(EffectLines):
    """EffectLines に、範囲全体の需要の属性（名声・知識・信仰など。例: 知識 +250）の行を足したもの"""

    @staticmethod
    def _check_supported(bv: dict) -> None:
        own = tuple(path for path, _ in PERCENT_SPECS) + (BASE_SPEED,)
        EffectLines._check_supported({k: v for k, v in bv.items() if not k.startswith((BONUS, *own))})

    def _for_buff(self, bv: dict):
        yield from super()._for_buff(bv)
        for attr in ATTRIBUTES:
            raw = bv.get(f'{BONUS}{attr}/ValueOrPercent/Value')
            if raw is not None:
                percent = bv.get(f'{BONUS}{attr}/ValueOrPercent/Percental') == '1'
                yield True, self._table(f'BuffAdditionalNeedAttributes/Attributes/{attr}/Text'), self._value(float(raw), '%' if percent else '')
        for path, table_key in PERCENT_SPECS:
            raw = bv.get(path)
            if raw not in (None, '', '0'):
                yield True, self._table(table_key), self._value(float(raw), '%')
        raw = bv.get(f'{BASE_SPEED}Value')
        if raw not in (None, '', '0'):
            percent = bv.get(f'{BASE_SPEED}Percental') == '1'
            yield True, self._table('BuffSpeed/Text'), self._value(float(raw), '%' if percent else '')


class QuestEffectText:
    def __init__(self) -> None:
        self.lines = _QuestEffectLines()

    def text(self, effect_guid: int) -> str | None:
        """効果の中身の1行。文にできなければ None"""
        asset = self.lines.R.get(int(effect_guid))
        if asset is None:
            return None
        try:
            lines = self.lines._for_effect(int(effect_guid))
        except UnsupportedProperty:
            return None
        story = _ja(self.lines._loca(asset['v'].get('/Standard/InfoDescription')))
        scope = SCOPE_LABEL.get(asset['v'].get('/Effect/EffectScope'), '')
        # 対象ごとにまとめる（同じ対象の行は「、」でつなぎ、対象が違えば「／」で分ける）
        groups: list[tuple[str, list[str]]] = []
        for line in lines:
            if line['value'] is None and _ja(line['text']) == story:
                continue  # 数値の無い効果が、物語の一文を行にしたもの
            target = _ja(line['target']) or scope
            label = self._label(_ja(line['text']), line['value'])
            if not label:
                continue
            if groups and groups[-1][0] == target:
                groups[-1][1].append(label)
            else:
                groups.append((target, [label]))
        if not groups:
            return None
        body = '／'.join((f'{t}: ' if t else '') + '、'.join(labels) for t, labels in groups)
        duration = duration_text(asset['v'].get(DURATION_KEY))
        return f'{body}（{duration}）' if duration else body

    @staticmethod
    def _label(text: str, value: str | None) -> str:
        if not text:
            return ''
        m = SUPPLIED.match(text)
        if m:
            text = f'{m.group(2)}の供給を受けると、{m.group(1)}'
        return f'{text} {value}' if value else text
