"""Tests for callout-level binning and unified modal tie-breaks."""
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from corpus import modal_tendencies  # noqa: E402
from callout_binning import load_anchors, nearest_callout  # noqa: E402


class NearestCalloutTest(unittest.TestCase):
    ANCHORS = [
        {"name": "Main", "super_region": "C", "x": 0, "y": 0},
        {"name": "Site", "super_region": "C", "x": 1000, "y": 0},
        {"name": "Lobby", "super_region": "A", "x": 0, "y": 1000},
    ]

    def test_nearest_anchor_label_and_super_region(self):
        label, super_region, dist = nearest_callout(self.ANCHORS, 100, 0)
        self.assertEqual(label, "C Main")
        self.assertEqual(super_region, "C")
        self.assertAlmostEqual(dist, 100.0)

    def test_exact_tie_breaks_by_label(self):
        # Equidistant from C Main and A Lobby: alphabetical label wins.
        label, super_region, _ = nearest_callout(self.ANCHORS, 0, 500)
        self.assertEqual(label, "A Lobby")
        self.assertEqual(super_region, "A")

    def test_anchors_cover_thirteen_corpus_maps(self):
        anchors = load_anchors()
        self.assertEqual(len(anchors), 13)
        self.assertIn("summit", anchors)
        self.assertTrue(all(len(v) >= 17 for v in anchors.values()))


class UnifiedTieBreakTest(unittest.TestCase):
    def test_modal_tendency_tie_breaks_alphabetically(self):
        # Insertion order puts Sector B1 first; alphabetical must win.
        counts = Counter({("poison-cloud", "Sector B1"): 10,
                          ("poison-cloud", "Sector A1"): 10})
        top = modal_tendencies(counts)
        self.assertEqual(top[0]["zone"], "Sector A1")
        self.assertEqual(top[0]["hits"], 10)


if __name__ == "__main__":
    unittest.main()
