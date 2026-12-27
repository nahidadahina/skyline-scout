import unittest
from tools.distinctiveness_audit import audit

class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = audit()
    def test_verdict_no_ship(self): self.assertEqual(self.r["verdict"], "NO-SHIP")
    def test_cohorts(self):
        self.assertEqual(self.r["league_default"]["tested"], 438)
        self.assertEqual(self.r["team_specific"]["tested"], 209)
    def test_rates(self):
        self.assertAlmostEqual(self.r["league_default"]["held_rate"], 0.7968, places=3)
        self.assertAlmostEqual(self.r["team_specific"]["held_rate"], 0.3158, places=3)
    def test_qualified(self):
        self.assertAlmostEqual(self.r["qualified_league_default"]["held_rate"], 0.9078, places=3)
        self.assertAlmostEqual(self.r["qualified_team_specific"]["held_rate"], 0.5, places=3)
    def test_unknown_separate(self):
        self.assertEqual(self.r["league_unknown"]["untested"], 521)
    def test_odds_ratio(self):
        self.assertGreater(self.r["odds_ratio_ci95"][0], 1.0)
