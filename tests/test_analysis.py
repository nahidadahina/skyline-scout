"""Unit tests for analysis.py — run with: python3 -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analysis import (analyze, anti_strat, heatmap_grid, parse_csv,
                      wilson_interval, zone_tendencies)

HEADER = ("match_id,round_no,team,map,side,event_type,ability,"
          "player_role,x,y,round_time_s,round_won\n")


def make_csv(rows: list[str]) -> str:
    return HEADER + "\n".join(rows) + "\n"


class TestAnalysis(unittest.TestCase):
    def setUp(self) -> None:
        rows = []
        # 8 of 10 trapwires on Harbor B Link (zone x62-82, y44-68)
        for i in range(8):
            rows.append(f"M1,{i + 1},Team Nova,Harbor,defense,utility,"
                        f"Trapwire,Sentinel,70,55,10,1")
        for i in range(2):
            rows.append(f"M1,{i + 9},Team Nova,Harbor,defense,utility,"
                        f"Trapwire,Sentinel,15,25,10,0")
        # Operator: 6 early peeks at A Main, 4 late
        for i in range(6):
            rows.append(f"M1,{i + 1},Team Nova,Harbor,defense,operator,"
                        f"Operator,Duelist,15,25,8,1")
        for i in range(4):
            rows.append(f"M1,{i + 7},Team Nova,Harbor,defense,operator,"
                        f"Operator,Duelist,45,20,50,0")
        self.events = parse_csv(make_csv(rows))

    def test_parse_rejects_missing_columns(self) -> None:
        with self.assertRaises(ValueError):
            parse_csv("a,b,c\n1,2,3\n")

    def test_wilson_interval_bounds(self) -> None:
        low, high = wilson_interval(8, 10)
        self.assertTrue(0.0 < low < 0.8 < high <= 1.0)
        self.assertEqual(wilson_interval(0, 0), (0.0, 0.0))

    def test_zone_tendency_finds_planted_habit(self) -> None:
        top = zone_tendencies(
            [e for e in self.events if e.event_type == "utility"])[0]
        self.assertEqual(top["zone"], "B Link")
        self.assertEqual(top["share"], 0.8)
        self.assertEqual(top["sample"], 10)

    def test_heatmap_counts_all_events(self) -> None:
        grid = heatmap_grid(self.events)
        self.assertEqual(sum(sum(r) for r in grid), len(self.events))

    def test_report_and_anti_strat(self) -> None:
        report = analyze(self.events, team="Team Nova", map_name="Harbor")
        self.assertEqual(report["evidence"]["events"], 20)
        self.assertEqual(report["operator_profile"]["early_share"], 0.6)
        self.assertEqual(report["operator_profile"]["style"],
                         "aggressive forward angles")
        calls = anti_strat(report["tendencies"], report["operator_profile"])
        self.assertTrue(any("Operator watch" in c for c in calls))


if __name__ == "__main__":
    unittest.main()
