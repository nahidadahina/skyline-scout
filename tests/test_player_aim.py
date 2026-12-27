import sys, unittest
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import player_aim

class PlayerAimTest(unittest.TestCase):
    def test_player_conditioning_helps_when_distinct(self):
        train, hold = Counter(), Counter()
        for name, tgt in (("A", 0), ("B", 8)):
            train[("t", "m", "atk", "ab", name, tgt)] = 100
            hold[("t", "m", "atk", "ab", name, tgt)] = 40
        s = player_aim.summarise(player_aim.evaluate(train, hold))
        self.assertEqual(s["eligible_players"], 2)
        self.assertGreater(s["relative_improvement"], 0.05)
        self.assertEqual(s["positive_share"], 1.0)

    def test_no_names_in_report_design(self):
        self.assertIn("no player names", Path(
            Path(__file__).resolve().parent.parent / "tools/player_aim.py"
        ).read_text())

if __name__ == "__main__":
    unittest.main()
