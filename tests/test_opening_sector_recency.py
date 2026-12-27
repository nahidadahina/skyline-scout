import sys, unittest
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from opening_sector_recency import (
    RECENCY_WEIGHTS, bootstrap_ci, eligible_targets, half_of,
    label_from_earliest, lift_pp, predict, score_labels)


class TestOpeningSectorRecency(unittest.TestCase):
    def test_half_of(self):
        self.assertEqual(half_of(1), 1)
        self.assertEqual(half_of(12), 1)
        self.assertEqual(half_of(13), 2)
        self.assertEqual(half_of(24), 2)
        self.assertIsNone(half_of(25))
        self.assertIsNone(half_of(0))

    def test_label_earliest(self):
        self.assertEqual(
            label_from_earliest([(3.0, "Sector B2"), (1.5, "Sector A1")]),
            "Sector A1")

    def test_label_simultaneous_spanning_sectors_unknown(self):
        self.assertIsNone(label_from_earliest(
            [(1.0, "Sector A1"), (1.0, "Sector B2")]))

    def test_label_simultaneous_same_sector_known(self):
        self.assertEqual(label_from_earliest(
            [(1.0, "Sector A1"), (1.0, "Sector A1")]), "Sector A1")

    def test_label_window_and_invalid(self):
        self.assertIsNone(label_from_earliest([(20.0, "Sector A1")]))
        self.assertIsNone(label_from_earliest([(-1.0, "Sector A1")]))
        self.assertIsNone(label_from_earliest([(1.0, "Open Ground")]))
        self.assertIsNone(label_from_earliest([]))

    def test_recency_beats_frequency_on_order(self):
        # Newest opening A, then three B: frequency says B (3-1),
        # recency weights 4 vs 3+2+1=6 still B; two newest A wins.
        history = ["Sector A1", "Sector A1", "Sector B2", "Sector B2"]
        self.assertEqual(predict(history, RECENCY_WEIGHTS, Counter()),
                         "Sector A1")
        self.assertEqual(predict(history, (1, 1, 1, 1), Counter()),
                         "Sector A1")  # 2-2 tie, ascending name

    def test_unknown_weight_lost_not_shifted(self):
        # Unknown newest: A gets weight 3, B gets 2+1=3, tie -> freq.
        history = [None, "Sector A1", "Sector B2", "Sector B2"]
        freq = Counter({"Sector B2": 10, "Sector A1": 1})
        self.assertEqual(predict(history, RECENCY_WEIGHTS, freq),
                         "Sector B2")

    def test_tie_break_freq_then_name(self):
        history = ["Sector B2", "Sector A1", None, None]
        self.assertEqual(predict(history, (1, 1, 1, 1), Counter()),
                         "Sector A1")
        freq = Counter({"Sector B2": 5})
        self.assertEqual(predict(history, (1, 1, 1, 1), freq),
                         "Sector B2")
        self.assertIsNone(predict([None] * 4, RECENCY_WEIGHTS, Counter()))

    def test_eligible_targets_rules(self):
        labels = {r: "Sector A1" for r in range(1, 25)}
        rounds = [r for r, _h in eligible_targets(labels)]
        self.assertEqual(rounds, list(range(5, 13)) + list(range(17, 25)))
        # Unknown target excluded; <3 known history excluded.
        labels[6] = None
        labels[7] = None
        labels[8] = None
        rounds = [r for r, _h in eligible_targets(labels)]
        self.assertNotIn(6, rounds)
        self.assertNotIn(9, rounds)   # history 8,7,6 unknown, 5 known
        # round 10 history = 9 known, 8/7/6 unknown -> not eligible
        self.assertNotIn(10, rounds)
        self.assertIn(12, rounds)

    def test_history_never_crosses_half(self):
        labels = {r: "Sector A1" for r in range(1, 25)}
        for r, history in eligible_targets(labels):
            self.assertEqual(len(history), 4)
            if r == 17:
                self.assertEqual(history, ["Sector A1"] * 4)

    def test_score_and_lift(self):
        sets = [{
            "series": "s1", "team": "t", "map": "lotus",
            "side": "attack", "game": "g",
            "labels": {**{r: "Sector B2" for r in range(1, 5)},
                       5: "Sector B2",
                       **{r: None for r in range(6, 25)}},
        }]
        per_series, totals = score_labels(sets, lambda *a: Counter())
        self.assertEqual(totals, [1, 1, 1, 0])
        self.assertEqual(lift_pp(totals), 0.0)
        self.assertEqual(per_series["s1"], [1, 1, 1, 0])
        self.assertIsNone(lift_pp([0, 0, 0, 0]))

    def test_bootstrap_deterministic_and_brackets(self):
        per_series = {f"s{i}": [10, 6, 4, 3] for i in range(20)}
        ci1 = bootstrap_ci(per_series, reps=500, seed=4107)
        ci2 = bootstrap_ci(per_series, reps=500, seed=4107)
        self.assertEqual(ci1, ci2)
        self.assertAlmostEqual(ci1[0], 20.0)
        self.assertAlmostEqual(ci1[1], 20.0)
        self.assertEqual(bootstrap_ci({}, reps=10), [None, None])


if __name__ == "__main__":
    unittest.main()
