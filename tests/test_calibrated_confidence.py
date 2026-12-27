import json, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

class TestCalibratedConfidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads((ROOT / "docs/calibrated-confidence.json").read_text())
        cls.md = (ROOT / "docs/calibrated-confidence.md").read_text()

    def test_gate_predeclared_and_verdict_honest(self):
        self.assertIn("predeclared", self.d["gate_set_by"])
        self.assertEqual(self.d["tested"], 739)
        self.assertEqual(self.d["verdict"], "NO-SHIP")
        self.assertFalse(self.d["headline_upgrade"])

    def test_failed_checks_not_hidden(self):
        c = self.d["checks"]
        self.assertLess(c["mae_rel_reduction_pct"], 3)
        self.assertLess(c["brier_skill_pct"], 5)
        self.assertGreater(c["ece_pp"], 5)
        self.assertEqual(c["lo_n"], 0)

    def test_caveats_present(self):
        joined = " ".join(self.d["caveats"]) + self.md
        for phrase in ("not landing", "not coach", "not a VOD"):
            self.assertIn(phrase, joined)

if __name__ == "__main__":
    unittest.main()
