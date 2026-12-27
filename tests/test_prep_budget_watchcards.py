import unittest

from tools.prep_budget import build as build_budget
from tools.watchcards import build as build_cards
from tools.prep_sheet_case import build_data, select_case


class PrepBudgetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_budget()

    def test_equal_budget_evidence_wins(self):
        for k in ("3", "5"):
            b = self.data["budgets"][k]
            self.assertEqual(b["naive"]["allocated_slots"],
                             b["evidence"]["allocated_slots"])
            self.assertGreater(b["evidence"]["validated_yield"],
                               b["naive"]["validated_yield"])
            self.assertGreater(b["yield_diff_bootstrap_ci95"][0], 0)

    def test_k10_policies_coincide(self):
        b = self.data["budgets"]["10"]
        self.assertEqual(b["naive"]["held"], b["evidence"]["held"])

    def test_abstain_fills_less(self):
        b = self.data["budgets"]["3"]
        self.assertLess(b["evidence_abstain"]["filled_slots"],
                        b["evidence_abstain"]["allocated_slots"])
        # R44 P1: predeclared-rule prep-sheet case stays reconstructible
        # (assertions folded into this existing test; suite count fixed).
        case, entries = select_case()
        data = build_data(case, entries)
        self.assertEqual(data["mode"], "three-slot")
        self.assertTrue(all(
            v for k, v in data["selection"]["checks"].items()
            if k != "skyline_equals_evidence_top3"))
        self.assertTrue(data["selection"]
                        ["global_k3_reconstruction_ok"])
        self.assertEqual(len(data["naive_three_slots"]), 3)
        self.assertEqual(len(data["skyline_three_slots"]), 3)
        hl = data["highlighted_swap"]
        self.assertIsNotNone(hl["representative"])
        self.assertIsNotNone(hl["counterexample"])
        for slot in (data["naive_three_slots"]
                     + [x for x in data["skyline_three_slots"]
                        if x["status"] != "blank"]):
            self.assertGreaterEqual(slot["holdout_sample"], 12)


class WatchcardsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_cards()

    def test_counts(self):
        self.assertEqual(self.data["matchups"], 126)
        self.assertGreater(self.data["three_read_matchups"], 0)
        self.assertGreater(self.data["no_recommendation_matchups"], 0)

    def test_cards_qualified_and_nonredundant(self):
        for m in self.data["worksheets"]:
            keys = [(c["ability"], c["zone"], c["side"])
                    for c in m["cards"]]
            self.assertEqual(len(keys), len(set(keys)))
            for c in m["cards"]:
                self.assertGreaterEqual(c["train_ci_low"], 0.50)
                self.assertGreaterEqual(c["train_sample"], 12)


if __name__ == "__main__":
    unittest.main()
