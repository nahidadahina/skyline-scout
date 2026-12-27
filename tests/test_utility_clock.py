import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from utility_clock import best_window, coverage

class TestUtilityClock(unittest.TestCase):
    def test_best_window_picks_dense(self):
        s, cov = best_window([7.1, 7.5, 8.0, 9.0, 20.0])
        self.assertEqual(s, 4)  # earliest window covering the dense cluster
        self.assertAlmostEqual(cov, 0.8)
    def test_tie_earliest(self):
        s, _ = best_window([1.0, 20.0])
        self.assertEqual(s, 0)
    def test_coverage_half_open(self):
        self.assertAlmostEqual(coverage([6.0, 11.9, 12.0], 6), 2/3)
    def test_empty(self):
        self.assertEqual(coverage([], 0), 0.0)
    def test_window_bounds(self):
        s, cov = best_window([29.0, 29.5])
        self.assertLessEqual(s, 24)
        self.assertEqual(cov, 1.0)
if __name__ == "__main__":
    unittest.main()
