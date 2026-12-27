import json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class SimulatedCoachReview(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT/"docs/simulated-coach-review.json").read_text())
        self.doc = (ROOT/"docs/simulated-coach-review.md").read_text()
        self.page = (ROOT/"index.html").read_text()
    def test_disclaimer_everywhere(self):
        for text in (self.manifest["disclaimer"], self.doc, self.page):
            self.assertIn("not real coach feedback", text.lower())
        self.assertIn("not testimonials", self.doc.lower())
    def test_four_models_critical(self):
        reviews = self.manifest["reviews"]
        self.assertEqual(len(reviews), 4)
        for r in reviews:
            self.assertTrue(0 <= r["trust_score_0_10"] <= 10)
            self.assertTrue(r["would_not_use_for"])
            self.assertTrue(r["top_fix_before_real_match"])
        # panel must not read as puffery: nobody gives match-call trust
        self.assertLessEqual(max(r["trust_score_0_10"] for r in reviews), 7)
    def test_no_real_coach_claim(self):
        for bad in ("coach feedback confirms", "coaches love", "validated by coaches"):
            self.assertNotIn(bad, self.doc.lower())
            self.assertNotIn(bad, self.page.lower())
if __name__ == "__main__":
    unittest.main()
