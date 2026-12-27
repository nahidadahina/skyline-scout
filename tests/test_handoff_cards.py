import json
import unittest
from pathlib import Path

from tools.handoff_cards import (
    bootstrap_ci, candidate_stats, make_opportunity, placebo_p,
    pooled_estimate, qualifies, select_card)

ROOT = Path(__file__).resolve().parent.parent


def opp(series, game, player, cue, band, hits):
    return {"series": series, "game": game, "player": player,
            "cue": cue, "band": band, "hits": frozenset(hits)}


class OpportunityTest(unittest.TestCase):
    def test_hit_needs_teammate_other_ability_within_window(self):
        made = make_opportunity([
            (2.0, "p1", "smoke", "Sector A1"),
            (4.0, "p2", "flash", "Sector A2"),      # hit
            (4.5, "p1", "dart", "Sector A3"),       # same player
            (5.0, "p3", "smoke", "Sector B1"),      # same ability: kept
            # as a hit (Y != X is enforced per candidate, so baseline
            # rounds opened with Y are not biased to zero)
            (9.0, "p2", "wall", "Sector B2"),       # outside 5s
        ])
        self.assertEqual(made[1], "smoke")
        self.assertEqual(made[3], frozenset(
            {("flash", "Sector A2"), ("smoke", "Sector B1")}))

    def test_tied_or_late_opener_excluded(self):
        self.assertIsNone(make_opportunity([
            (2.0, "p1", "smoke", "Sector A1"),
            (2.0, "p2", "flash", "Sector A2")]))
        self.assertIsNone(make_opportunity([
            (31.0, "p1", "smoke", "Sector A1")]))
        self.assertIsNone(make_opportunity([]))


class CandidateStatsTest(unittest.TestCase):
    def test_baseline_reweighted_to_cue_budget(self):
        opps = ([opp("s1", "g1", "p1", "x", 0, {("y", "Sector A1")})] * 3
                + [opp("s1", "g1", "p1", "x", 0, set())]
                + [opp("s1", "g1", "p1", "z", 0, {("y", "Sector A1")})]
                + [opp("s1", "g1", "p1", "z", 0, set())] * 3
                # unmatched stratum: cue only, excluded from lift
                + [opp("s2", "g2", "p1", "x", 0, {("y", "Sector A1")})])
        stats = candidate_stats(opps, "x", ("y", "Sector A1"))
        self.assertEqual(stats["matched_cue"], 4)
        self.assertEqual(stats["cue_hits"], 3)
        self.assertAlmostEqual(stats["baseline_expected_hits"], 1.0)
        self.assertAlmostEqual(stats["delta"], 0.5)
        self.assertEqual(stats["all_cue"], 5)
        self.assertFalse(qualifies(stats))  # too few matched rounds

    def test_select_card_freezes_qualifying_best_only(self):
        opps = []
        for i in range(6):  # 6 series, overlap in each
            for _ in range(4):
                opps.append(opp(f"s{i}", f"g{i}", "p1", "x", 0,
                                {("y", "Sector A1")}))
            for _ in range(4):
                opps.append(opp(f"s{i}", f"g{i}", "p1", "z", 0, set()))
        card = select_card(opps)
        self.assertIsNotNone(card)
        self.assertEqual((card["cue"], card["target_ability"]),
                         ("x", "y"))
        self.assertEqual(card["train"]["matched_cue"], 24)
        # No signal: follow-up equally common after other openings.
        flat = [dict(o, hits=frozenset({("y", "Sector A1")}))
                for o in opps]
        self.assertIsNone(select_card(flat))


class InferenceTest(unittest.TestCase):
    def test_pooled_estimate_and_bootstrap_deterministic(self):
        self.assertAlmostEqual(
            pooled_estimate([(100, 40, 30.0)]), 10.0)
        self.assertIsNone(pooled_estimate([(0, 0, 0.0)]))
        per_series = {f"s{i}": (20, 10, 6.0) for i in range(10)}
        cohort = list(per_series) + ["zero1", "zero2"]
        a = bootstrap_ci(per_series, cohort, reps=500)
        b = bootstrap_ci(per_series, cohort, reps=500)
        self.assertEqual(a, b)
        self.assertGreater(a[0], 0)

    def test_placebo_centered_near_zero(self):
        strata = [{"c": 10, "hc": 5, "b": 10, "hb": 5}
                  for _ in range(20)]
        result = placebo_p(strata, observed_per100=0.0,
                           total_matched=200, reps=500)
        self.assertLess(abs(result["median_per100"]), 2.0)
        self.assertGreater(result["p_value"], 0.2)


class CommittedAggregateTest(unittest.TestCase):
    def test_report_consistent_and_aggregate_only(self):
        path = ROOT / "docs" / "handoff-cards.json"
        if not path.exists():
            self.skipTest("aggregate not generated yet")
        report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(report["groups_considered"], 252)
        self.assertEqual(report["cards_frozen"], len(report["cards"]))
        hold = report["holdout_pooled"]
        self.assertEqual(
            hold["matched_cue_rounds"],
            sum(c["holdout"]["matched_cue"] for c in report["cards"]))
        self.assertIn(report["verdict"], ("SHIP", "NO-SHIP"))
        self.assertEqual(report["verdict"] == "SHIP",
                         all(report["ship_gates"].values()))
        text = path.read_text(encoding="utf-8")
        for forbidden in ('"player"', '"series":', '"game":'):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
