"""効果文をサイトの書き方にする変換（apply-items-v3.py の to_site_wording）。

守ること: 新旧どちらの書き方も同じ形になり、何度かけても結果が変わらない（冪等）。
サイトの書き方が正で、assets.xml の文言表の語順には戻さない（ユーザー判断 2026-12-21）。
"""
import importlib.util
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
# ファイル名にハイフンがあるので import 文では読めない。読み込みだけで、main() は走らない
_spec = importlib.util.spec_from_file_location('apply_items_v3', TOOLS / 'apply-items-v3.py')
apply_items_v3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(apply_items_v3)
to_site_wording = apply_items_v3.to_site_wording

CASES = [
    # (入力, サイトの書き方)
    ('名声を供給されたサンダルから提供する: +3', 'サンダルを供給: 名声 +3'),  # assets.xml の文言表の形
    ('サンダル: 名声 +3', 'サンダルを供給: 名声 +3'),  # 2.1由来の旧データの形
    ('劇場を供給: 名声 +1', '劇場を供給: 名声 +1'),  # すでにサイトの書き方
    ('1tの布を10サイクル毎に追加で生産: ', '追加の品物: 布 1/10'),
    ('1tの銀をサイクル毎に追加で生産: ', '追加の品物: 銀 1/1'),  # 毎サイクルは 1/1
    ('生産性: +50%', '生産性: +50%'),  # 供給・追加の品物でない行は変えない
    ('範囲効果: 幸福度 +2', '範囲効果: 幸福度 +2'),  # 「範囲効果」は供給ではない
    ('すべて: 収入 +1', 'すべて: 収入 +1'),
]


class SiteWordingTest(unittest.TestCase):
    def test_converts_to_site_wording(self) -> None:
        for text, expected in CASES:
            with self.subTest(text=text):
                self.assertEqual(to_site_wording(text), expected)

    def test_is_idempotent(self) -> None:
        for text, _ in CASES:
            with self.subTest(text=text):
                once = to_site_wording(text)
                self.assertEqual(to_site_wording(once), once)


if __name__ == '__main__':
    unittest.main()
