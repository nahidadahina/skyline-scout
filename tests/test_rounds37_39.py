import unittest,json,pathlib
from tools.counterfactual_prep import audit as a37
from tools.stability_stress import audit as a38
from tools.evidence_audit import audit as a39
ROOT=pathlib.Path(__file__).resolve().parent.parent
class R37(unittest.TestCase):
 def test_gate(self): self.assertEqual(a37()["verdict"],"SHIP")
 def test_rows(self): self.assertEqual(len(a37()["rows"]),3)
 def test_caveat(self): self.assertIn("not match-outcome",a37()["caveat"])
class R38(unittest.TestCase):
 def test_contexts(self): self.assertGreaterEqual(a38(rounds=5)["contexts"],100)
 def test_median(self): self.assertGreaterEqual(a38(rounds=20)["median_jaccard"],0.7)
 def test_caveat(self): self.assertIn("not real distribution shift",a38(rounds=2)["caveat"])
class R39(unittest.TestCase):
 def test_coverage(self): self.assertEqual(a39()["coverage"],1.0)
 def test_cards(self): self.assertEqual(a39()["cards"],311)
 def test_caveat(self): self.assertIn("not a VOD link",a39()["caveat"])
if __name__=="__main__": unittest.main()
