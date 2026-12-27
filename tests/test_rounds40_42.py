import unittest
from tools.calibration_abstention import audit as a
from tools.repro_manifest import audit as m
class T(unittest.TestCase):
 def test_cal(self): self.assertEqual(a()["calibration_verdict"],"SHIP")
 def test_bins(self): self.assertEqual(len(a()["calibration_bins"]),5)
 def test_abs(self): self.assertEqual(a()["abstention_verdict"],"SHIP")
 def test_frontier(self): self.assertEqual(len(a()["abstention_frontier"]),5)
 def test_manifest(self): self.assertGreaterEqual(m()["files"],15)
 def test_det(self): self.assertEqual(m()["entries"],m()["entries"])
