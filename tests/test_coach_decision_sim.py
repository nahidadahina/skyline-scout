import unittest

from tools.coach_decision_sim import build_report, evaluate, wilson_low


def row(**kw):
    base = dict(train_hits=8, train_sample=10, train_share=0.8,
                holdout_hits=6, holdout_sample=10, verdict="held",
                league_same_zone=True)
    base.update(kw)
    base["train_ci_low"] = wilson_low(base["train_hits"], base["train_sample"])
    return base


class CoachDecisionSimTests(unittest.TestCase):
    def test_wilson_low_bounds(self):
        self.assertEqual(wilson_low(0, 0), 0.0)
        self.assertLess(wilson_low(8, 10), 0.8)
        self.assertGreater(wilson_low(80, 100), wilson_low(8, 10))

    def test_wasted_counts_only_collapsed_tested(self):
        rows = [row(), row(verdict="collapsed", holdout_hits=2),
                row(verdict="untested", holdout_sample=0, holdout_hits=0)]
        result = evaluate(rows, lambda r: True, total_held=1)
        self.assertEqual(result["prep_slots"], 3)
        self.assertEqual(result["wasted_collapsed"], 1)
        self.assertEqual(result["untested_unknown"], 1)
        self.assertEqual(result["precision_tested"], 0.5)

    def test_report_policies_are_train_only(self):
        report = build_report([row(), row(train_share=0.5, train_hits=5)])
        self.assertEqual(
            report["policies"]["naive_frequency_70"]["prep_slots"], 1)
        self.assertIn("circular", report["method"])

    def test_real_corpus_headline_numbers(self):
        report = build_report()
        self.assertEqual(report["tendencies"], 1260)
        naive = report["policies"]["naive_frequency_70"]
        self.assertEqual((naive["prep_slots"], naive["wasted_collapsed"]),
                         (870, 158))
        bar = report["policies"]["evidence_bar_70_n12"]
        self.assertEqual(bar["wasted_collapsed"], 31)
        self.assertGreater(bar["precision_tested"],
                           naive["precision_tested"])


if __name__ == "__main__":
    unittest.main()
