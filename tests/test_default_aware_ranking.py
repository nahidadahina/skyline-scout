import json
import unittest
from pathlib import Path

from tools.default_aware_ranking import build, rank_default_aware, score

ROOT = Path(__file__).resolve().parent.parent


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = build(resamples=2000)
        cls.saved = json.loads(
            (ROOT / "docs" / "default-aware-ranking.json").read_text())

    def test_verdict_no_ship(self):
        self.assertEqual(self.r["verdict"], "NO-SHIP")
        self.assertEqual(self.saved["verdict"], "NO-SHIP")

    def test_formula_frozen(self):
        base = {"train_ci_low": 0.5}
        self.assertAlmostEqual(
            score(dict(base, league_same_zone=True)), 0.6)
        self.assertAlmostEqual(
            score(dict(base, league_same_zone=False)), 0.4)
        self.assertAlmostEqual(
            score(dict(base, league_same_zone=None)), 0.5)

    def test_k3_yields(self):
        b = self.saved["budgets"]["3"]
        self.assertAlmostEqual(
            b["evidence"]["validated_yield"], 0.6693, places=3)
        self.assertAlmostEqual(
            b["default_aware"]["validated_yield"], 0.6905, places=3)
        self.assertLess(b["default_aware"]["validated_yield"], 0.72)

    def test_gate_checks(self):
        c = self.saved["gate_checks"]
        self.assertFalse(c["k3_yield_ge_72"])
        self.assertFalse(c["k3_bootstrap_ci_low_ge_2pp"])
        self.assertFalse(c["k3_waste_down_ge_2pp"])
        self.assertTrue(c["k5_regress_le_1pp"])
        self.assertTrue(c["k10_regress_le_1pp"])
        self.assertTrue(c["stratified_advantage_ge_10pp"])
        self.assertTrue(c["stratified_ci_low_gt_0"])

    def test_stratification_not_sample_artifact(self):
        s = self.saved["stratification"]
        self.assertAlmostEqual(
            s["overlap_weighted_advantage_pp"], 30.83, places=1)
        self.assertGreater(s["cluster_bootstrap_ci95"][0], 0)

    def test_bootstrap_ci_excludes_zero_but_below_gate(self):
        ci = self.saved["k3_yield_diff_cluster_bootstrap_ci95"]
        self.assertGreater(ci[0], 0)
        self.assertLess(ci[0], 0.02)

    def test_ranking_prefers_same_zone_on_tie(self):
        rows = [
            {"train_ci_low": 0.5, "league_same_zone": False,
             "train_sample": 20, "train_share": 0.8,
             "side": "attack", "ability": "a", "zone": "Z1"},
            {"train_ci_low": 0.5, "league_same_zone": True,
             "train_sample": 20, "train_share": 0.8,
             "side": "attack", "ability": "b", "zone": "Z2"},
        ]
        self.assertEqual(rank_default_aware(rows)[0]["ability"], "b")

    def test_caveat_present(self):
        self.assertIn("exploratory", self.saved["caveat"])
        md = (ROOT / "docs" / "default-aware-ranking.md").read_text()
        self.assertIn("NO-SHIP", md)
        self.assertIn("not independent out-of-sample", md)


if __name__ == "__main__":
    unittest.main()
