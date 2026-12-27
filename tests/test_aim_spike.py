import math
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import aim_spike as aim

BOUNDS = {"min": {"x": 0.0, "y": 0.0}, "max": {"x": 9000.0, "y": 9000.0}}


class SectorAndProjectionTests(unittest.TestCase):
    def test_sector_index_corners_and_centre(self):
        self.assertEqual(aim.sector_index(0, 0), 0)
        self.assertEqual(aim.sector_index(50, 50), 4)
        self.assertEqual(aim.sector_index(100, 100), 8)
        self.assertEqual(aim.sector_name(8), "Sector C3")

    def test_east_projection_crosses_sector(self):
        # Cast at x=2900 (sector A column), aim east 2000 -> x=4900 (B).
        cast, target = aim.cast_and_target_sectors(
            {"x": 2900.0, "y": 4500.0}, {"x": 1.0, "y": 0.0, "z": 0.0},
            BOUNDS)
        self.assertEqual((cast, target), (3, 4))

    def test_projection_clamps_at_map_edge(self):
        cast, target = aim.cast_and_target_sectors(
            {"x": 8500.0, "y": 4500.0}, {"x": 1.0, "y": 0.0, "z": 0.0},
            BOUNDS)
        self.assertEqual((cast, target), (5, 5))

    def test_pitch_ignored_and_near_vertical_rejected(self):
        # Steep pitch but clear horizontal component: still projected.
        self.assertIsNotNone(aim.cast_and_target_sectors(
            {"x": 4500.0, "y": 4500.0}, {"x": 0.5, "y": 0.0, "z": 0.87},
            BOUNDS))
        self.assertIsNone(aim.cast_and_target_sectors(
            {"x": 4500.0, "y": 4500.0}, {"x": 0.01, "y": 0.0, "z": 1.0},
            BOUNDS))


class ModelTests(unittest.TestCase):
    def test_empty_counts_return_uniform_prior(self):
        dist = aim.predict_distribution([0] * 9, [0] * 9)
        self.assertEqual(dist, aim.UNIFORM)

    def test_distribution_sums_to_one_and_favours_observed(self):
        side = [90] + [0] * 8
        ability = [90] + [0] * 8
        dist = aim.predict_distribution(side, ability)
        self.assertAlmostEqual(sum(dist), 1.0)
        self.assertEqual(max(range(9), key=dist.__getitem__), 0)
        self.assertGreater(dist[0], 0.5)

    def test_split_series_ceil_two_thirds(self):
        train, hold = aim.split_series([str(i) for i in range(8)])
        self.assertEqual((len(train), len(hold)), (6, 2))
        train, hold = aim.split_series([str(i) for i in range(9)])
        self.assertEqual((len(train), len(hold)), (6, 3))

    def test_evaluate_cells_aim_beats_baseline_when_target_shifted(self):
        # Train: casts always sector 3, aim target always sector 4.
        train = Counter({("t", "ascent", "attack", "smoke", 3, 4): 100})
        hold = Counter({("t", "ascent", "attack", "smoke", 3, 4): 10,
                        ("other", "ascent", "attack", "smoke", 3, 4): 5})
        sums = aim.evaluate_cells(train, hold, "t", "ascent")
        self.assertEqual(sums["n"], 10)  # other team not scored
        metrics = aim.metrics_from_sums(sums)
        self.assertLess(metrics["aim"]["log_loss"],
                        metrics["baseline"]["log_loss"])
        self.assertEqual(metrics["aim"]["top1"], 1.0)
        self.assertEqual(metrics["baseline"]["top1"], 0.0)
        self.assertEqual(sums["target_differs_from_cast"], 10)


class GateTests(unittest.TestCase):
    def test_ship_on_log_loss_boundary(self):
        gate = aim.gate_verdict(2.0, 1.9, 0.30, 0.31)
        self.assertTrue(gate["ship"])
        self.assertAlmostEqual(gate["relative_log_loss_improvement"],
                               0.05)

    def test_ship_on_top1_threshold(self):
        # 0.35 - 0.30 is 0.04999... in binary floating point, so test
        # just above the 5pp threshold rather than on its representation.
        gate = aim.gate_verdict(2.0, 1.99, 0.30, 0.351)
        self.assertTrue(gate["ship"])

    def test_no_ship_below_both_thresholds(self):
        gate = aim.gate_verdict(2.0, 1.91, 0.30, 0.349)
        self.assertFalse(gate["ship"])
        self.assertEqual(gate["verdict"], "NO-SHIP")

    def test_bootstrap_is_deterministic(self):
        rows = [{"n": 10, "baseline_log_loss_sum": 20.0,
                 "aim_log_loss_sum": 18.0, "baseline_correct": 3,
                 "aim_correct": 4}] * 5
        first = aim.bootstrap_gate(rows, reps=50, seed=1)
        second = aim.bootstrap_gate(rows, reps=50, seed=1)
        self.assertEqual(first, second)
        self.assertTrue(math.isfinite(
            first["relative_log_loss_improvement_ci95"][0]))


if __name__ == "__main__":
    unittest.main()
