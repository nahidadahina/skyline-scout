import json
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools import expand_slices, validate_expanded


class TestExpandSlices(unittest.TestCase):
    def test_slugify_and_slice_filenames(self):
        self.assertEqual(expand_slices.slugify("  VISA KRÜ Blaze!  "),
                         "visa-kru-blaze")
        self.assertEqual(expand_slices.slugify("MIBR (1)"), "mibr-1")
        for name in (expand_slices.csv_name, expand_slices.aggregate_name):
            filenames = [name(row) for row in expand_slices.SLICES]
            self.assertEqual(len(filenames), len(set(filenames)))
        self.assertEqual(expand_slices.csv_name(expand_slices.SLICES[2]),
                         "g2_lotus.csv")

    def test_series_filter_deduplication_and_chronological_order(self):
        csv_text = (
            "title,session_valid,series_id,started_at,team1_id,team1_name,"
            "team2_id,team2_name,map\n"
            "val,True,late,2026-01-01T10:00:00Z,T,Team,U,Other,lotus\n"
            "val,True,early,2026-01-02T00:00:00Z,T,Team,U,Other,lotus\n"
            "val,True,early,2026-01-01T11:00:00+02:00,U,Other,T,Team,lotus\n"
            "val,True,tie,2026-01-01T09:00:00Z,T,Team,U,Other,lotus\n"
            "val,False,invalid,2025-01-01T00:00:00Z,T,Team,U,Other,lotus\n"
            "lol,True,other,2025-01-01T00:00:00Z,T,Team,U,Other,lotus\n"
            "val,True,map,2025-01-01T00:00:00Z,T,Team,U,Other,haven\n"
            "val,True,team,2025-01-01T00:00:00Z,X,X,U,Other,lotus\n"
        )
        with patch("builtins.open", mock_open(read_data=csv_text)):
            series = expand_slices.series_for_slice(Path("unused"), "Team", "T", "lotus")
        self.assertEqual(series, ["early", "tie", "late"])

    def test_series_rejects_team_id_name_mismatch(self):
        csv_text = (
            "title,session_valid,series_id,started_at,team1_id,team1_name,"
            "team2_id,team2_name,map\n"
            "val,True,1,2026-01-01T00:00:00Z,U,Other,T,Wrong,lotus\n"
        )
        with patch("builtins.open", mock_open(read_data=csv_text)):
            with self.assertRaisesRegex(SystemExit, "team name mismatch"):
                expand_slices.series_for_slice(Path("unused"), "Team", "T", "lotus")

    def test_dry_run_does_not_require_frozen_slice_raw_files(self):
        slices = [("Old", "1", "lotus", True, "old.csv"),
                  ("New", "2", "lotus", False, None)]
        def series(_data_dir, team, _team_id, _map_name):
            return [f"{team}{i}" for i in range(8)]

        output = StringIO()
        with patch.object(expand_slices, "SLICES", slices), \
                patch.object(expand_slices, "series_for_slice", side_effect=series), \
                patch.object(Path, "exists", lambda path: "Old" not in path.name), \
                patch.object(sys, "argv", ["expand_slices.py", "--dry-run"]), \
                redirect_stdout(output):
            expand_slices.main()
        self.assertIn("16 unique series, 16 slice-series", output.getvalue())
        self.assertIn("all required series files present", output.getvalue())
        self.assertNotIn("MISSING", output.getvalue())

    def test_expansion_summary_deduplicates_shared_series(self):
        slices = [("Old", "1", "lotus", True, "old.csv"),
                  ("New", "2", "lotus", False, None),
                  ("Another", "3", "lotus", False, None)]
        series_by_team = {
            "Old": [f"old{i}" for i in range(8)],
            "New": ["old0"] + [f"new{i}" for i in range(7)],
            "Another": ["new0"] + [f"another{i}" for i in range(7)],
        }
        output = {}
        mapped = {}

        def parsed(_function, tasks):
            return iter((sid, map_name,
                         [{"series": sid, "team_id": "2", "winner": "New"},
                          {"series": sid, "team_id": "3", "winner": "Another"}])
                        for _data_dir, sid, map_name in reversed(tasks))

        def build(rows, team, _team_id, _map_name):
            mapped[team] = [row["series"] for row in rows[::2]]
            self.assertTrue(all(row["round_won"] == (row["winner"] == team)
                                for row in rows))
            return rows

        def report(_events, team, **_kwargs):
            count = {"New": 3, "Another": 5}[team]
            return {"evidence": {"events": count, "rounds": count,
                                 "matches": 1}, "tendencies": [],
                    "operator_profile": {}, "operator_profiles_by_player": [],
                    "brief_card": {}}

        def write(path, text, **_kwargs):
            output[path.name] = text

        with patch.object(expand_slices, "SLICES", slices), \
                patch.object(expand_slices, "series_for_slice",
                             side_effect=lambda _d, team, _i, _m: series_by_team[team]), \
                patch.object(expand_slices, "Pool") as pool, \
                patch.object(expand_slices, "build_events", side_effect=build), \
                patch.object(expand_slices, "events_to_csv", return_value="csv"), \
                patch.object(expand_slices, "analyze", side_effect=report), \
                patch.object(Path, "exists", return_value=True), \
                patch.object(Path, "mkdir"), \
                patch.object(Path, "read_text", return_value=json.dumps(
                    {"evidence": {"events": 2, "rounds": 2}})), \
                patch.object(Path, "write_text", write), \
                patch.object(sys, "argv", ["expand_slices.py"]), \
                redirect_stdout(StringIO()):
            pool.return_value.__enter__.return_value.imap_unordered.side_effect = parsed
            expand_slices.main()
        summary = json.loads(output["grid-expanded-summary.json"])
        totals = summary["totals"]
        self.assertEqual((totals["slices"], totals["unique_series"],
                          totals["slice_series"]), (3, 22, 24))
        self.assertEqual((totals["events_sum_over_slices"],
                          totals["rounds_sum_over_slices"]), (10, 10))
        self.assertEqual(mapped, {team: series_by_team[team]
                                  for team in ("New", "Another")})


class TestValidateExpanded(unittest.TestCase):
    def test_verdict_uses_exact_counts_at_threshold(self):
        for hits, sample, expected in [(0, 0, "untested"),
                                        (0, 1, "collapsed"),
                                        (1000, 2001, "collapsed"),
                                        (1, 2, "held"), (2, 3, "held")]:
            with self.subTest(hits=hits, sample=sample):
                result = {"holdout_hits": hits, "holdout_sample": sample,
                          "holdout_share": round(hits / sample, 3) if sample else None}
                self.assertEqual(validate_expanded.verdict(result), expected)

    def test_summary_counts_only_tested_and_keeps_frozen_total(self):
        rows = [
            {"holdout_hits": hits, "holdout_sample": sample,
             "holdout_share": round(hits / sample, 3) if sample else None,
             "holdout_ci_low": 0.0, "holdout_ci_high": 1.0,
             "ability": "flash", "zone": "A", "train_hits": 1,
             "train_sample": 1, "train_share": 1.0,
             "series_with_habit_majority": 0, "series_observed": 0,
             "cast_rounds": 1, "eligible_rounds": 1}
            for hits, sample in [(1, 2), (1000, 2001), (0, 0)]
        ]
        series = [str(i) for i in range(8)]
        result = {"train_series": series[:6], "holdout_series": series[6:],
                  "series": series, "results": rows}
        slices = [("Team", "T", "lotus", False, None)]
        output = {}
        def write(path, text, **_kwargs):
            output[path.name] = text

        with patch.object(validate_expanded, "SLICES", slices), \
                patch.object(validate_expanded, "series_for_slice", return_value=series), \
                patch.object(validate_expanded, "parse_csv", return_value=[]), \
                patch.object(validate_expanded, "holdout_validation",
                             return_value=result) as holdout, \
                patch.object(validate_expanded, "analyze", return_value={"brief_card": {}}), \
                patch.object(Path, "exists", return_value=True), \
                patch.object(Path, "read_text", return_value=""), \
                patch.object(Path, "write_text", write), redirect_stdout(StringIO()):
            validate_expanded.main()
        self.assertEqual(holdout.call_count, 2)
        for call in holdout.call_args_list:
            self.assertEqual(call.kwargs["train_series_ids"], series[:6])
            self.assertEqual(call.kwargs["holdout_series_ids"], series[6:])
        report = json.loads(output["grid-validation-expanded.json"])
        self.assertEqual(report["verdict_totals"],
                         {"held": 2, "collapsed": 2, "untested": 2})
        self.assertEqual(report["tendencies_tested"], 4)
        self.assertIn("6 frozen tendencies", output["VALIDATION-EXPANDED.md"])
        self.assertIn("1000/2001 (<50%,", output["VALIDATION-EXPANDED.md"])


if __name__ == "__main__":
    unittest.main()