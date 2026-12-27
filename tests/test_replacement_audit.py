import unittest

from tools.coach_decision_sim import load_rows
from tools.prep_budget import group_rows
from tools.replacement_audit import (
    build_report, fingerprint_stress_test, replacement_audit)


class ReplacementAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_rows()
        cls.groups = group_rows(cls.rows)
        cls.audit = replacement_audit(cls.groups)
        cls.fingerprint = fingerprint_stress_test(cls.rows, cls.groups)

    def test_replacement_counts_reconcile(self):
        a = self.audit
        self.assertEqual(
            a["replacements"],
            a["replacement_wins"] + a["replacement_losses"]
            + a["replacement_ties"])
        self.assertEqual(
            a["slices_improved"] + a["slices_worse"] + a["slices_same"],
            a["slices"])

    def test_evidence_swaps_win_far_more_than_lose(self):
        a = self.audit
        self.assertEqual(a["replacement_wins"], 107)
        self.assertEqual(a["replacement_losses"], 5)
        self.assertEqual(a["slices_improved"], 78)
        self.assertEqual(a["slices_worse"], 4)

    def test_gain_is_not_concentrated(self):
        self.assertLess(
            self.audit["top10_share_of_gross_gain"], 0.30)

    def test_fingerprint_first_is_worse_than_evidence_first(self):
        f = self.fingerprint
        self.assertEqual(f["fingerprint_first_top3"]["reads"],
                         f["evidence_first_top3"]["reads"])
        self.assertLess(f["fingerprint_first_top3"]["held"],
                        f["evidence_first_top3"]["held"])
        self.assertGreater(f["fingerprint_first_top3"]["collapsed"],
                           f["evidence_first_top3"]["collapsed"])

    def test_different_zone_qualified_hold_less(self):
        f = self.fingerprint
        self.assertLess(
            f["qualified_different_zone"]["held_of_tested"],
            f["qualified_league_default"]["held_of_tested"])

    def test_report_shape(self):
        report = build_report()
        self.assertIn("replacement_audit", report)
        self.assertIn("fingerprint_stress_test", report)
        self.assertTrue(report["caveats"])


if __name__ == "__main__":
    unittest.main()
