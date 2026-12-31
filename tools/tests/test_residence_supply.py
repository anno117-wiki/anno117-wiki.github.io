"""住居の軒数の計算と需要tier（build-residence-supply.py）。

守ること: 軒数は生産時間と難易度の倍率を織り込んで切り捨てる。需要tierは「常に必要になる最初の住民層」。
"""
import importlib.util
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))
# ファイル名にハイフンがあるので import 文では読めない。読み込みだけで、main() は走らない
_spec = importlib.util.spec_from_file_location('build_residence_supply', TOOLS / 'build-residence-supply.py')
supply = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(supply)


class HousesTest(unittest.TestCase):
    def test_production_time_and_difficulty(self):
        self.assertEqual(supply.houses(0.01785, 60, 1, 1), 56)  # 1分に1t
        self.assertEqual(supply.houses(0.01785, 60, 1, 1.75), 32)  # 消費が1.75倍
        self.assertEqual(supply.houses(0.0087, 90, 1, 1), 76)  # 90秒の建物は毎分 2/3t

    def test_rounded_rate_keeps_the_intended_count(self):
        # 1/0.015385 = 64.998... は 65軒と数える
        self.assertEqual(supply.houses(0.015385, 60, 1, 1), 65)


class TierTest(unittest.TestCase):
    def test_buff_only_demand_does_not_decide_the_tier(self):
        self.assertEqual(supply.tier_of([(0.016, True), (0.016, False)]), 1)

    def test_good_demanded_only_through_buff(self):
        self.assertEqual(supply.tier_of([None, (0.005, True), (0.004, True)]), 1)


if __name__ == '__main__':
    unittest.main()
