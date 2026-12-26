import unittest

from tools.prep_briefs import build, decay_buckets, render_md


class PrepBriefsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build()

    def test_all_maps_present(self):
        # 10 maps have eligible (>=8 series) slices
        self.assertEqual(len(self.report["maps"]), 10)

    def test_grades_sum_to_1260(self):
        total = sum(sum(m["grades"].values())
                    for m in self.report["maps"])
        self.assertEqual(total, 1260)

    def test_decay_monotone_thin_vs_thick(self):
        d = self.report["decay_by_train_sample"]
        self.assertLess(d[0]["held_rate"], d[-1]["held_rate"])
        self.assertEqual(sum(b["tested"] for b in d), 739)

    def test_collapsed_warnings_are_high_train(self):
        for m in self.report["maps"]:
            for r in m["collapsed_warnings"]:
                self.assertGreaterEqual(r["train_share"], 0.7)
                self.assertLess(r["holdout_share"], 0.5)

    def test_render_mentions_caveats(self):
        md = render_md(self.report)
        self.assertIn("not coach feedback", md)
        self.assertIn("does not by itself prove", md)


if __name__ == "__main__":
    unittest.main()
