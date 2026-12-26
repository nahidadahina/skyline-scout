"""Tests for the two replay modes: aggregate bins + local real round.

Licence boundary under test: the committed aggregate timeline is
counts only and labelled not-a-single-round; the real-round extract
is labelled local-only and the builder refuses to write it anywhere
committable inside the repo.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

_spec = importlib.util.spec_from_file_location(
    "build_replay", ROOT / "tools" / "build_replay.py")
build_replay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_replay)


def cast(t_s, ability="flash", x=50.0, y=50.0, **extra):
    return {"t_s": t_s, "ability": ability, "x": x, "y": y, **extra}


class AggregateTimelineTests(unittest.TestCase):
    def test_binning_boundaries_and_after_window(self):
        timeline = build_replay.aggregate_timeline([
            cast(0.0), cast(1.99), cast(2.0, "smoke"),
            cast(99.9, "smoke", x=5, y=5), cast(100.0), cast(131.6),
        ], bin_s=2.0, duration_s=100.0)
        self.assertEqual(len(timeline["bins"]), 50)
        self.assertEqual(timeline["bins"][0]["count"], 2)
        self.assertEqual(timeline["bins"][1]["count"], 1)
        self.assertEqual(timeline["bins"][1]["abilities"], {"smoke": 1})
        self.assertEqual(timeline["bins"][49]["sectors"], {"Sector A1": 1})
        self.assertEqual(timeline["casts_in_window"], 4)
        # At/after the window: counted separately, never folded in.
        self.assertEqual(timeline["casts_after_window"], 2)
        for bucket in timeline["bins"]:
            self.assertEqual(sum(bucket["sectors"].values()),
                             bucket["count"])
            self.assertEqual(sum(bucket["abilities"].values()),
                             bucket["count"])

    def test_sector_for_xy_matches_grid(self):
        self.assertEqual(build_replay.sector_for_xy(0, 0),
                         ("Sector A1", [0, 0]))
        self.assertEqual(build_replay.sector_for_xy(50, 50),
                         ("Sector B2", [1, 1]))
        self.assertEqual(build_replay.sector_for_xy(100, 100),
                         ("Sector C3", [2, 2]))
        self.assertEqual(build_replay.sector_for_xy(90, 10),
                         ("Sector C1", [2, 0]))

    def test_invalid_inputs_raise(self):
        with self.assertRaisesRegex(ValueError, "bin_s"):
            build_replay.aggregate_timeline([], bin_s=0)
        with self.assertRaisesRegex(ValueError, "t_s"):
            build_replay.aggregate_timeline([cast(-1)])


class CommittedAggregateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / "docs" / "replay-aggregate.json"
        cls.payload = json.loads(cls.path.read_text("utf-8"))

    def test_labelling_size_and_consistency(self):
        self.assertIs(self.payload["is_real_round"], False)
        self.assertEqual(self.payload["source_kind"],
                         "aggregate_cast_time_bins")
        self.assertIn("NOT a single round", self.payload["note"])
        self.assertLess(self.path.stat().st_size, 200 * 1024)
        self.assertEqual(
            build_replay.validate_aggregate_payload(self.payload), [])

    def test_no_event_level_fields(self):
        # Counts only: no per-cast coordinates, players, or timestamps
        # finer than the bin edges may leak into the committed file.
        for bucket in self.payload["bins"]:
            self.assertEqual(set(bucket),
                             {"t0_s", "t1_s", "count", "sectors",
                              "abilities"})

    def test_check_mode_passes(self):
        result = subprocess.run(
            ["python3", "tools/build_replay.py", "--check"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0,
                         result.stdout + result.stderr)
        self.assertIn("replay-aggregate.json", result.stdout)


class RealRoundTests(unittest.TestCase):
    def summaries(self):
        base = {"casts": 40, "t_max_s": 75.0,
                "team_casts": {"1079": 20, "3412": 20},
                "focus_side": "defense"}
        return [
            {**base, "round_no": 1},                      # pistol: skip
            {**base, "round_no": 13},                     # pistol: skip
            {**base, "round_no": 5, "focus_side": "attack"},
            {**base, "round_no": 6, "team_casts": {"1079": 39, "3412": 1}},
            {**base, "round_no": 9, "casts": 54, "t_max_s": 104.0},
            {**base, "round_no": 10, "casts": 41, "t_max_s": 76.9},
        ]

    def test_select_representative_round(self):
        chosen = build_replay.select_representative_round(
            self.summaries(), "1079")
        self.assertEqual(chosen["round_no"], 10)
        # Deterministic regardless of input order.
        again = build_replay.select_representative_round(
            list(reversed(self.summaries())), "1079")
        self.assertEqual(again["round_no"], 10)

    def test_select_no_candidate_raises(self):
        with self.assertRaisesRegex(ValueError, "no representative"):
            build_replay.select_representative_round(
                [{**self.summaries()[0], "round_no": 3,
                  "focus_side": "attack"}], "1079")

    def test_payload_labelling_sorting_and_sectors(self):
        payload = build_replay.build_real_round_payload([
            cast(12.5, "smoke", x=90, y=10, side="attack",
                 team="LOUD (1)", player="tuyZ"),
            cast(0.0, "wall", x=50, y=50, side="defense",
                 team="Sentinels", player="Zellsis"),
        ], series="2748757", round_no=10, map_name="Lotus",
            focus_team="Sentinels", winner="Sentinels")
        self.assertIs(payload["is_real_round"], True)
        self.assertIs(payload["local_only"], True)
        self.assertIs(payload["do_not_commit"], True)
        self.assertEqual(payload["source_kind"], "real_round_local_only")
        self.assertIn("never commit", payload["note"])
        self.assertIn("NOT landing", payload["note"])
        self.assertEqual([e["ability"] for e in payload["events"]],
                         ["wall", "smoke"])  # chronological
        self.assertEqual(payload["events"][1]["sector"], "Sector C1")
        self.assertEqual(payload["events"][1]["sector_cell"], [2, 0])
        self.assertEqual(payload["cast_count"], 2)
        self.assertEqual(payload["duration_s"], 15.0)  # last cast + 2s

    def test_payload_rejects_empty_and_bad_time(self):
        with self.assertRaisesRegex(ValueError, "no utility casts"):
            build_replay.build_real_round_payload(
                [], series="1", round_no=2, map_name="Lotus",
                focus_team="Sentinels", winner="")
        with self.assertRaisesRegex(ValueError, "t_s"):
            build_replay.build_real_round_payload(
                [cast(-0.5, side="defense", team="Sentinels")],
                series="1", round_no=2, map_name="Lotus",
                focus_team="Sentinels", winner="")

    def test_path_guard(self):
        allowed = build_replay.assert_local_only_path(
            ROOT / "data" / "grid_local" / "replay-real-round.json")
        self.assertTrue(str(allowed).endswith(
            "data/grid_local/replay-real-round.json"))
        # Outside the repo is fine (user's own disk).
        build_replay.assert_local_only_path(Path("/tmp/replay-real.json"))
        for bad in (ROOT / "docs" / "replay-real.json",
                    ROOT / "replay-real.json",
                    ROOT / "data" / "replay-real.json"):
            with self.subTest(path=bad):
                with self.assertRaisesRegex(ValueError, "refusing"):
                    build_replay.assert_local_only_path(bad)

    @unittest.skipUnless(shutil.which("git"), "git not available")
    def test_real_round_output_is_gitignored(self):
        result = subprocess.run(
            ["git", "check-ignore", "data/grid_local/replay-real-round.json"],
            cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0,
                         "real-round output must stay gitignored")


@unittest.skipUnless(shutil.which("node"), "node not available")
class ReplayModesJsTests(unittest.TestCase):
    def test_cumulative_and_validators(self):
        script = """
const r = require(process.argv[1]);
const bins = [
  {t0_s: 0, t1_s: 2, count: 3, sectors: {"Sector B1": 2, "Sector B2": 1},
   abilities: {wall: 2, smoke: 1}},
  {t0_s: 2, t1_s: 4, count: 1, sectors: {"Sector B1": 1},
   abilities: {smoke: 1}},
  {t0_s: 4, t1_s: 6, count: 0, sectors: {}, abilities: {}},
];
const agg = {is_real_round: false,
  source_kind: "aggregate_cast_time_bins", duration_s: 100, bins,
  sample: {casts_in_window: 4}};
const real = {source_kind: "real_round_local_only", is_real_round: true,
  local_only: true, duration_s: 79, events: [
    {t_s: 0, ability: "wall", team: "Sentinels", side: "defense",
     x: 50, y: 50}]};
function rejects(fn) { try { fn(); return false; } catch (e) { return true; } }
const out = {
  beforeStart: r.cumulativeBins(bins, -1, 100).count,
  atZero: r.cumulativeBins(bins, 0, 100).count,
  atTwo: r.cumulativeBins(bins, 2, 100),
  top: r.topEntries({wall: 2, smoke: 2, flash: 5}, 2),
  aggOk: r.validateAggregateTimeline(agg) === agg,
  aggRejectsReal: rejects(() => r.validateAggregateTimeline(
    {...agg, is_real_round: true})),
  aggRejectsBadSum: rejects(() => r.validateAggregateTimeline(
    {...agg, sample: {casts_in_window: 99}})),
  realOk: r.validateRealRound(real) === real,
  realRejectsAggregate: rejects(() => r.validateRealRound(agg)),
  realRejectsBadCoord: rejects(() => r.validateRealRound(
    {...real, events: [{...real.events[0], x: 101}]})),
  realRejectsEmpty: rejects(() => r.validateRealRound(
    {...real, events: []})),
};
console.log(JSON.stringify(out));
"""
        result = subprocess.run(
            ["node", "-e", script, str(ROOT / "demo" / "replay.js")],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)
        self.assertEqual(out["beforeStart"], 0)
        self.assertEqual(out["atZero"], 3)
        self.assertEqual(out["atTwo"], {
            "count": 4, "sectors": {"Sector B1": 3, "Sector B2": 1},
            "abilities": {"wall": 2, "smoke": 2}, "binsIncluded": 2})
        self.assertEqual(out["top"], [["flash", 5], ["smoke", 2]])
        for key in ("aggOk", "aggRejectsReal", "aggRejectsBadSum",
                    "realOk", "realRejectsAggregate", "realRejectsBadCoord",
                    "realRejectsEmpty"):
            self.assertIs(out[key], True, key)


if __name__ == "__main__":
    unittest.main()
