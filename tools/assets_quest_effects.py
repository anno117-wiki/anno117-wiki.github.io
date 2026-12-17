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
from assets_effect_lines import EffectLines, UnsupportedProperty  # noqa: E402

DURATION_KEY = '/Effect/TimedEffect/EffectDuration'
ZERO_WIDTH = '\u200b'
# 「収入を供給されたパンから提供する」は読みにくいので、サイトのアイテム一覧(items.md の tidyText)と同じ書き方にする
SUPPLIED = re.compile(r'^(.+)を供給された(.+)から提供する$')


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


class QuestEffectText:
    def __init__(self) -> None:
        self.lines = EffectLines()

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
        # 対象ごとにまとめる（同じ対象の行は「、」でつなぎ、対象が違えば「／」で分ける）
        groups: list[tuple[str, list[str]]] = []
        for line in lines:
            if line['value'] is None and _ja(line['text']) == story:
                continue  # 数値の無い効果が、物語の一文を行にしたもの
            target = _ja(line['target'])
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
