import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from early_utility_load import (balanced_accuracy, half_of, label_high,
                                log_loss, segment_of, shrink_rate)


class TestEarlyUtilityLoad(unittest.TestCase):
    def test_label_threshold(self):
        self.assertEqual(label_high(5), 0)
        self.assertEqual(label_high(6), 1)

    def test_half_and_segment(self):
        self.assertEqual(half_of(1), 1)
        self.assertEqual(half_of(12), 1)
        self.assertEqual(half_of(13), 2)
        self.assertEqual(half_of(24), 2)
        self.assertIsNone(half_of(25))
        self.assertEqual(segment_of(4), 0)
        self.assertEqual(segment_of(5), 1)
        self.assertEqual(segment_of(17), 1)
        self.assertEqual(segment_of(24), 2)

    def test_shrink_rate(self):
        self.assertAlmostEqual(shrink_rate(0, 0, 0.4, 30), 0.4)
        self.assertGreater(shrink_rate(9, 10, 0.4, 30), 0.4)
        self.assertLess(shrink_rate(9, 10, 0.4, 30), 0.9)

    def test_balanced_accuracy(self):
        rows = [{"y": 1, "p": 0.9}, {"y": 1, "p": 0.1},
                {"y": 0, "p": 0.2}, {"y": 0, "p": 0.8}]
        self.assertAlmostEqual(balanced_accuracy(rows, "p", 0.5), 0.5)
        self.assertIsNone(balanced_accuracy([{"y": 1, "p": 0.9}], "p", 0.5))

    def test_log_loss_perfect(self):
        rows = [{"y": 1, "p": 1.0}, {"y": 0, "p": 0.0}]
        self.assertLess(log_loss(rows, "p"), 1e-6)


if __name__ == "__main__":
    unittest.main()
