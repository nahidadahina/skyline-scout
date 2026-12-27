import unittest

from tools.blind_placebo import build, held_gain, placebo_distribution


def row(team, verdict, ci, share=0.9):
    return {"team": team, "map": "Lotus", "side": "defense",
            "ability": "a", "zone": "Sector A1", "verdict": verdict,
            "train_ci_low": ci, "train_share": share, "train_sample": 20}


class BlindPlaceboTest(unittest.TestCase):
    def test_gain_counts_evidence_minus_naive(self):
        groups = {("T", "Lotus"): [
            row("T", "held", 0.9, 0.6), row("T", "collapsed", 0.1, 0.99),
            row("T", "collapsed", 0.1, 0.98), row("T", "collapsed", 0.1, 0.97)]}
        self.assertEqual(held_gain(groups, k=1), 1)

    def test_placebo_deterministic_and_centered(self):
        groups = {("T", "Lotus"): [row("T", "held", 0.9),
                                   row("T", "collapsed", 0.1),
                                   row("T", "collapsed", 0.2),
                                   row("T", "untested", 0.3)]}
        a = placebo_distribution(groups, reps=200)
        b = placebo_distribution(groups, reps=200)
        self.assertEqual(a, b)
        self.assertLess(abs(sum(a) / len(a)), 0.5)

    def test_build_passes_predeclared_threshold(self):
        report = build(reps=500)
        self.assertEqual(report["observed_held_gain"], 102)
        self.assertEqual(report["verdict"], "PASS")
        self.assertLess(report["permutation_p_value"], 0.01)


if __name__ == "__main__":
    unittest.main()
