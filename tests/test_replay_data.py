"""Provenance tests for the replay prototype data + JS scrub logic.

The prototype must stay honest and in sync: every event in
docs/replay-prototype.json must match the committed aggregate it was
derived from, the not-a-real-round labelling must be present, and the
browser scrub helpers must agree with analysis.events_visible_at
semantics (inclusive boundary, clamp, before-start empty).
"""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ReplayDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.replay = json.loads(
            (ROOT / "docs" / "replay-prototype.json").read_text("utf-8"))
        cls.agg = json.loads(
            (ROOT / "docs" / "grid-sentinels-lotus-aggregate.json")
            .read_text("utf-8"))

    def test_honesty_labelling(self):
        self.assertIs(self.replay["is_real_round"], False)
        self.assertEqual(self.replay["source_kind"],
                         "aggregate_mean_cast_times")
        self.assertIn("NOT a real round", self.replay["note"])

    def test_events_match_aggregate_exactly(self):
        tendencies = {t["ability"]: t
                      for t in self.agg["defense"]["tendencies"]}
        self.assertEqual(len(self.replay["events"]), len(tendencies))
        times = [e["t_s"] for e in self.replay["events"]]
        self.assertEqual(times, sorted(times))
        for event in self.replay["events"]:
            source = tendencies[event["ability"]]
            self.assertEqual(event["t_s"], source["avg_time_s"])
            self.assertEqual(event["zone"], source["zone"])
            self.assertEqual(event["hits"], source["hits"])
            self.assertEqual(event["sample"], source["sample"])
            self.assertEqual(event["share"], source["share"])

    def test_committed_json_matches_rebuild(self):
        result = subprocess.run(
            ["python3", "tools/build_replay.py", "--check"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


@unittest.skipUnless(shutil.which("node"), "node not available")
class ReplayJsTests(unittest.TestCase):
    def test_scrub_helpers_match_python_semantics(self):
        script = """
const r = require(process.argv[1]);
const events = [{t_s: 0}, {t_s: 1.3}, {t_s: 63.5}];
const out = {
  atZero: r.visibleEvents(events, 0, 100).length,
  inclusive: r.visibleEvents(events, 1.3, 100).length,
  beforeStart: r.visibleEvents(events, -1, 100).length,
  afterEnd: r.visibleEvents(events, 999, 100).length,
  clamped: r.clampTime(999, 100),
  cell: r.sectorCell("Sector C2"),
  nonSector: r.sectorCell("B Site"),
  label: r.formatTime(63.5),
};
let threw = false;
try { r.visibleEvents(events, NaN, 100); } catch (e) { threw = true; }
out.nonFiniteThrows = threw;
console.log(JSON.stringify(out));
"""
        result = subprocess.run(
            ["node", "-e", script, str(ROOT / "demo" / "replay.js")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)
        self.assertEqual(out, {
            "atZero": 1, "inclusive": 2, "beforeStart": 0, "afterEnd": 3,
            "clamped": 100, "cell": {"col": 2, "row": 1},
            "nonSector": None, "label": "t+63.5s",
            "nonFiniteThrows": True,
        })


if __name__ == "__main__":
    unittest.main()
