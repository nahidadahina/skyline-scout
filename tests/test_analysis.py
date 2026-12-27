"""Unit tests for analysis.py — run with: python3 -m unittest discover tests"""

import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analysis import (analyze, anti_strat, compare_ability_across_teams, heatmap_grid,
                      holdout_validation, operator_profile,
                      operator_profiles_by_player,
                      parse_csv, rank_tendencies_shrunk, self_scout,
                      shrunk_share, tactical_brief_card, wilson_interval,
                      zone_tendencies)

HEADER = ("match_id,round_no,team,map,side,event_type,ability,"
          "player_role,x,y,round_time_s,round_won\n")


def make_csv(rows: list[str]) -> str:
    return HEADER + "\n".join(rows) + "\n"


class TestAnalysis(unittest.TestCase):
    def setUp(self) -> None:
        rows = []
        # 8 of 10 trapwires on Harbor B Link (zone x62-82, y44-68)
        for i in range(8):
            rows.append(f"M1,{i + 1},Team Nova,Harbor,defense,utility,"
                        f"Trapwire,Sentinel,70,55,10,1")
        for i in range(2):
            rows.append(f"M1,{i + 9},Team Nova,Harbor,defense,utility,"
                        f"Trapwire,Sentinel,15,25,10,0")
        # Operator: 6 early peeks at A Main, 4 late
        for i in range(6):
            rows.append(f"M1,{i + 1},Team Nova,Harbor,defense,operator,"
                        f"Operator,Duelist,15,25,8,1")
        for i in range(4):
            rows.append(f"M1,{i + 7},Team Nova,Harbor,defense,operator,"
                        f"Operator,Duelist,45,20,50,0")
        self.events = parse_csv(make_csv(rows))

    def test_parse_rejects_missing_columns(self) -> None:
        with self.assertRaises(ValueError):
            parse_csv("a,b,c\n1,2,3\n")

    def test_wilson_interval_bounds(self) -> None:
        low, high = wilson_interval(8, 10)
        self.assertTrue(0.0 < low < 0.8 < high <= 1.0)
        self.assertEqual(wilson_interval(0, 0), (0.0, 0.0))

    def test_zone_tendency_finds_planted_habit(self) -> None:
        top = zone_tendencies(
            [e for e in self.events if e.event_type == "utility"])[0]
        self.assertEqual(top["zone"], "B Link")
        self.assertEqual(top["share"], 0.8)
        self.assertEqual(top["sample"], 10)

    def test_heatmap_counts_all_events(self) -> None:
        grid = heatmap_grid(self.events)
        self.assertEqual(sum(sum(r) for r in grid), len(self.events))

    def test_report_and_anti_strat(self) -> None:
        report = analyze(self.events, team="Team Nova", map_name="Harbor")
        self.assertEqual(report["evidence"]["events"], 20)
        self.assertEqual(report["operator_profile"]["early_share"], 0.6)
        self.assertEqual(report["operator_profile"]["style"],
                         "aggressive forward angles")
        calls = anti_strat(report["tendencies"], report["operator_profile"])
        self.assertTrue(any("Operator watch" in c for c in calls))


    def test_operator_profile_timing_bucket_boundaries(self) -> None:
        cases = ((20, "0-20s"), (20.001, "20-40s"),
                 (40, "20-40s"), (40.001, "40-70s"),
                 (70, "40-70s"), (70.001, "70s+"))
        for time_s, expected_bucket in cases:
            with self.subTest(round_time_s=time_s):
                events = parse_csv(make_csv([
                    f"M1,1,T,Harbor,defense,operator,Operator,Duelist,"
                    f"15,25,{time_s},1"
                ]))
                profile = operator_profile(events)
                self.assertEqual(
                    [bucket for bucket, count in
                     profile["timing_buckets"].items() if count],
                    [expected_bucket])

    def test_operator_profile_empty_and_no_operator_events(self) -> None:
        self.assertEqual(operator_profile([]), {"sample": 0})
        utility = parse_csv(make_csv([
            "M1,1,T,Harbor,defense,utility,Trapwire,Sentinel,15,25,10,1"
        ]))
        self.assertEqual(operator_profile(utility), {"sample": 0})

    def test_operator_profile_style_thresholds_are_inclusive(self) -> None:
        cases = (([20, 20, 21, 21], 0.5,
                  "aggressive forward angles"),
                 ([20, 21, 21, 21], 0.25,
                  "patient pixel angles"))
        for times, expected_share, expected_style in cases:
            with self.subTest(early_share=expected_share):
                rows = [
                    f"M1,{i + 1},T,Harbor,defense,operator,Operator,"
                    f"Duelist,15,25,{time_s},1"
                    for i, time_s in enumerate(times)
                ]
                profile = operator_profile(parse_csv(make_csv(rows)))
                self.assertEqual(profile["early_share"], expected_share)
                self.assertEqual(profile["style"], expected_style)

    def test_operator_profiles_exclude_unnamed_and_keep_equal_sample_order(self) -> None:
        header = HEADER.replace("round_won\n", "round_won,player\n")
        rows = [
            "M1,1,T,Harbor,defense,operator,Operator,Duelist,15,25,8,1,Zed",
            "M1,2,T,Harbor,defense,operator,Operator,Duelist,15,25,8,1,",
            "M1,3,T,Harbor,defense,operator,Operator,Duelist,15,25,8,1,Amy",
            "M1,4,T,Harbor,defense,operator,Operator,Duelist,15,25,8,1,Zed",
            "M1,5,T,Harbor,defense,operator,Operator,Duelist,15,25,8,1,Amy",
        ]
        events = parse_csv(header + "\n".join(rows) + "\n")
        profiles = operator_profiles_by_player(events)
        self.assertEqual([(p["player"], p["sample"]) for p in profiles],
                         [("Zed", 2), ("Amy", 2)])
        self.assertEqual(operator_profile(events)["sample"], 5)

    def test_operator_profile_ties_keep_first_seen_zone_and_role(self) -> None:
        rows = [
            "M1,1,T,Harbor,defense,operator,Operator,Sentinel,70,55,8,1",
            "M1,2,T,Harbor,defense,operator,Operator,Duelist,15,25,8,1",
            "M1,3,T,Harbor,defense,operator,Operator,Duelist,70,55,8,1",
            "M1,4,T,Harbor,defense,operator,Operator,Sentinel,15,25,8,1",
        ]
        profile = operator_profile(parse_csv(make_csv(rows)))
        self.assertEqual([(zone["zone"], zone["count"], zone["share"])
                          for zone in profile["top_zones"]],
                         [("B Link", 2, 0.5), ("A Main", 2, 0.5)])
        self.assertEqual(profile["primary_role"], "Sentinel")


class TestCrossTeamComparison(unittest.TestCase):
    def test_cross_team_top_zones_and_intervals(self) -> None:
        events = parse_csv(make_csv([
            "M1,1,Alpha,Harbor,defense,utility,Trapwire,Sentinel,15,25,10,1",
            "M2,1,Alpha,Harbor,defense,utility,Trapwire,Sentinel,15,25,14,1",
            "M1,1,Alpha,Harbor,defense,utility,Trapwire,Sentinel,70,55,20,1",
            "M1,2,Alpha,Harbor,defense,utility,Trapwire,Sentinel,70,55,22,1",
            "M1,1,Beta,Harbor,defense,utility,Trapwire,Sentinel,75,80,5,1",
            "M1,1,Beta,Harbor,defense,utility,Trapwire,Sentinel,75,80,7,1",
            "M1,2,Beta,Harbor,defense,utility,Trapwire,Sentinel,75,80,9,1",
            "M1,3,Beta,Harbor,defense,utility,Trapwire,Sentinel,15,25,11,1",
            "M1,1,Gamma,Harbor,defense,utility,Trapwire,Sentinel,45,20,5,1",
            "M1,2,Gamma,Harbor,defense,utility,Trapwire,Sentinel,70,55,8,1",
            "M1,3,Gamma,Harbor,defense,utility,Trapwire,Sentinel,70,55,12,1",
        ]))
        result = compare_ability_across_teams(events, ability="Trapwire")
        self.assertEqual([row["team"] for row in result["teams"]],
                         ["Alpha", "Beta", "Gamma"])
        for row, zone, hits, sample, hit_rounds, sample_rounds, avg in zip(
                result["teams"], ["A Main", "B Site", "B Link"], [2, 3, 2],
                [4, 4, 3], [2, 2, 2], [3, 3, 3], [12.0, 7.0, 10.0]):
            self.assertEqual((row["zone"], row["hits"], row["sample"]),
                             (zone, hits, sample))
            self.assertEqual((row["hit_rounds"], row["sample_rounds"]),
                             (hit_rounds, sample_rounds))
            self.assertEqual(row["share"], round(hits / sample, 3))
            self.assertEqual((row["ci_low"], row["ci_high"]),
                             tuple(round(v, 3) for v in wilson_interval(hits, sample)))
            self.assertEqual(row["avg_time_s"], avg)

    def test_cross_team_missing_sample_and_pooled(self) -> None:
        events = parse_csv(make_csv([
            "M1,1,Alpha,Harbor,defense,utility,Trapwire,Sentinel,15,25,10,1",
            "M1,2,Alpha,Harbor,defense,utility,Trapwire,Sentinel,70,55,20,1",
            "M1,1,Beta,Harbor,defense,utility,Trapwire,Sentinel,70,55,30,1",
            "M1,3,Gamma,Harbor,defense,operator,Operator,Duelist,15,25,5,1",
        ]))
        result = compare_ability_across_teams(events, ability="Trapwire")
        missing = result["teams"][2]
        self.assertEqual((missing["team"], missing["zone"], missing["hits"],
                          missing["sample"], missing["hit_rounds"],
                          missing["sample_rounds"]), ("Gamma", None, 0, 0, 0, 0))
        for key in ("share", "ci_low", "ci_high", "avg_time_s",
                    "delta_vs_pooled", "ci_overlaps_pooled"):
            self.assertIsNone(missing[key])
        pooled = result["pooled"]
        self.assertEqual((pooled["team"], pooled["zone"], pooled["hits"],
                          pooled["sample"], pooled["hit_rounds"],
                          pooled["sample_rounds"]),
                         ("All teams (pooled)", "B Link", 2, 3, 2, 2))
        self.assertEqual(pooled["share"], 0.667)
        self.assertEqual((pooled["ci_low"], pooled["ci_high"]),
                         tuple(round(v, 3) for v in wilson_interval(2, 3)))
        self.assertEqual(pooled["avg_time_s"], 25.0)
        self.assertEqual(result["teams"][0]["delta_vs_pooled"], -0.167)

    def test_cross_team_auto_pick_and_map_side_filters(self) -> None:
        rows = [f"M1,{i},Alpha,Harbor,defense,utility,Bulk,Sentinel,15,25,10,1"
                for i in range(1, 9)]
        rows += [f"M2,1,{team},Harbor,defense,utility,{ability},Sentinel,15,25,10,1"
                 for team in ("Alpha", "Beta") for ability in ("Wide", "Also", "Zero")]
        rows.append("M2,2,Alpha,Harbor,defense,utility,Wide,Sentinel,15,25,10,1")
        rows += ["M3,1,Outside,Foundry,defense,utility,Other,Sentinel,15,25,10,1",
                 "M4,1,Attack,Harbor,attack,utility,Other,Sentinel,15,25,10,1"]
        events = parse_csv(make_csv(rows))
        result = compare_ability_across_teams(events, map_name="Harbor", side="defense")
        self.assertEqual((result["ability"], result["map"], result["side"]),
                         ("Wide", "Harbor", "defense"))
        self.assertEqual(result["abilities"], [
            {"ability": "Wide", "teams_with_sample": 2, "pooled_sample": 3},
            {"ability": "Also", "teams_with_sample": 2, "pooled_sample": 2},
            {"ability": "Zero", "teams_with_sample": 2, "pooled_sample": 2},
            {"ability": "Bulk", "teams_with_sample": 1, "pooled_sample": 8},
        ])
        self.assertEqual([row["team"] for row in result["teams"]], ["Alpha", "Beta"])
        self.assertEqual(compare_ability_across_teams(events, map_name="Foundry")
                         ["ability"], "Other")
        self.assertEqual([row["team"] for row in compare_ability_across_teams(
            events, side="attack")["teams"]], ["Attack"])

    def test_analyze_comparison_ignores_team_and_unknown_ability(self) -> None:
        events = parse_csv(make_csv([
            "M1,1,Alpha,Harbor,defense,utility,Trapwire,Sentinel,15,25,10,1",
            "M1,2,Beta,Harbor,defense,utility,Trapwire,Sentinel,70,55,10,1",
            "M1,3,Outside,Foundry,defense,utility,Trapwire,Sentinel,15,25,10,1",
        ]))
        known = analyze(events, team="Alpha", map_name="Harbor", side="defense",
                        player="nobody", mode="self", ability="Trapwire")
        self.assertEqual(known["evidence"]["events"], 0)
        self.assertEqual([row["sample"] for row in known["cross_team_comparison"]
                          ["teams"]], [1, 1])
        self.assertEqual(known["cross_team_comparison"]["pooled"]["sample"], 2)
        json.dumps(known)
        report = analyze(events, team="Alpha", map_name="Harbor", side="defense",
                         player="nobody", mode="self", ability="Unknown")
        comparison = report["cross_team_comparison"]
        self.assertEqual(report["filters"]["ability"], "Unknown")
        self.assertEqual(report["evidence"]["events"], 0)
        self.assertEqual(comparison["ability"], "Unknown")
        self.assertEqual([row["team"] for row in comparison["teams"]], ["Alpha", "Beta"])
        for row in comparison["teams"] + [comparison["pooled"]]:
            self.assertEqual(row["sample"], 0)
            self.assertIsNone(row["share"])
            self.assertIsNone(row["ci_low"])
            self.assertIsNone(row["ci_high"])

    def test_cross_team_no_utility_or_events(self) -> None:
        events = parse_csv(make_csv([
            "M1,1,Alpha,Harbor,defense,operator,Operator,Duelist,15,25,5,1",
        ]))
        result = compare_ability_across_teams(events)
        self.assertEqual((result["ability"], result["abilities"]), ("", []))
        self.assertEqual(result["teams"][0]["team"], "Alpha")
        self.assertIsNone(result["teams"][0]["share"])
        self.assertIsNone(result["pooled"]["share"])
        self.assertEqual(compare_ability_across_teams([])["teams"], [])

    def test_cross_team_ci_overlap_reports_both_outcomes(self) -> None:
        rows = []
        for team in ("Alpha", "Beta", "Gamma"):
            for i in range(100):
                x, y = ((15, 25) if team == "Alpha" or (team == "Gamma" and i < 50)
                        else (70, 55))
                rows.append(f"M1,{i + 1},{team},Harbor,defense,utility,Trapwire,"
                            f"Sentinel,{x},{y},10,1")
        result = compare_ability_across_teams(parse_csv(make_csv(rows)))
        self.assertEqual(result["pooled"]["share"], 0.5)
        self.assertEqual([row["ci_overlaps_pooled"] for row in result["teams"]],
                         [False, False, True])
        self.assertEqual([row["delta_vs_pooled"] for row in result["teams"]],
                         [0.5, 0.5, 0.0])

    def test_report_api_passes_ability(self) -> None:
        from app import Handler

        events = parse_csv(make_csv([
            "M1,1,Alpha,Harbor,defense,utility,Trapwire,Sentinel,15,25,10,1",
        ]))
        handler = Handler.__new__(Handler)
        handler.path = "/api/report?ability=Unknown"
        with patch.object(Handler, "events", events), \
                patch.object(Handler, "_json", autospec=True) as send_json:
            handler.do_GET()
        report = send_json.call_args.args[1]
        self.assertEqual(report["filters"]["ability"], "Unknown")
        self.assertEqual(report["cross_team_comparison"]["ability"], "Unknown")
        self.assertIsNone(report["cross_team_comparison"]["pooled"]["share"])


class TestValidationAndPlayers(unittest.TestCase):
    def test_validation_names_line_and_field(self) -> None:
        bad = make_csv(["M1,1,T,Harbor,defense,utility,Trapwire,Sentinel,"
                        "150,55,10,1"])
        with self.assertRaisesRegex(ValueError, "line 2.*'x'.*0-100"):
            parse_csv(bad)
        bad_type = make_csv(["M1,1,T,Harbor,defense,grenade,Trapwire,"
                             "Sentinel,70,55,10,1"])
        with self.assertRaisesRegex(ValueError, "event_type"):
            parse_csv(bad_type)

    def test_header_spaces_and_nonfinite_rejected(self) -> None:
        spaced = (" match_id , round_no , team , map , side , event_type ,"
                  " ability , player_role , x , y , round_time_s ,"
                  " round_won \nM1,1,T,Harbor,defense,utility,Trapwire,"
                  "Sentinel,70,55,10,1\n")
        self.assertEqual(parse_csv(spaced)[0].team, "T")
        for bad_value, name in (("nan", "round_time_s"), ("inf", "x")):
            row = ["M1", "1", "T", "Harbor", "defense", "utility",
                   "Trapwire", "Sentinel", "70", "55", "10", "1"]
            row[8 if name == "x" else 10] = bad_value
            with self.assertRaisesRegex(ValueError, f"'{name}'.*finite"):
                parse_csv(make_csv([",".join(row)]))
        with self.assertRaisesRegex(ValueError, "'round_no'.*integer"):
            parse_csv(make_csv(["M1,one,T,Harbor,defense,utility,Trapwire,"
                                "Sentinel,70,55,10,1"]))

    def test_optional_player_column_and_old_csv_compat(self) -> None:
        old = parse_csv(make_csv(
            ["M1,1,T,Harbor,defense,operator,Operator,Duelist,15,25,8,1"]))
        self.assertEqual(old[0].player, "")
        self.assertEqual(operator_profiles_by_player(old), [])
        header = HEADER.replace("player_role,", "player_role,player_id,")
        rows = []
        for i in range(6):  # Vex: early A Main
            rows.append(f"M1,{i+1},T,Harbor,defense,operator,Operator,"
                        f"Duelist,Vex,15,25,8,1")
        for i in range(6):  # Rook: late, same role, must stay distinct
            rows.append(f"M1,{i+7},T,Harbor,defense,operator,Operator,"
                        f"Duelist,Rook,45,20,50,0")
        events = parse_csv(header + "\n".join(rows) + "\n")
        profiles = {p["player"]: p
                    for p in operator_profiles_by_player(events)}
        self.assertEqual(profiles["Vex"]["early_share"], 1.0)
        self.assertEqual(profiles["Rook"]["early_share"], 0.0)

    def test_self_scout_and_denominator_rounds(self) -> None:
        rows = []
        for i in range(14):  # 14 events but only 7 distinct rounds
            rows.append(f"M1,{i // 2 + 1},Us,Harbor,defense,utility,"
                        "Trapwire,Sentinel,70,55,10,1")
        events = parse_csv(make_csv(rows))
        report = analyze(events, team="Us", map_name="Harbor", mode="self")
        top = report["tendencies"][0]
        self.assertEqual((top["hits"], top["hit_rounds"]), (14, 7))
        self.assertTrue(any("Predictable" in r
                            for r in report["anti_strat"]))
        with self.assertRaises(ValueError):
            analyze(events, mode="bogus")
        self.assertTrue(self_scout([], {"sample": 0}))


class TestBriefCard(unittest.TestCase):
    def test_brief_card_top_actions_and_warnings(self) -> None:
        rows = []
        for i in range(121):  # strong, high-confidence habit
            rows.append(f"M{i // 10},{i % 10 + 1},Nova,Harbor,defense,"
                        "utility,Trapwire,Sentinel,70,55,12,1")
        for i in range(47):
            rows.append(f"M{i // 10},{i % 10 + 1},Nova,Harbor,defense,"
                        "utility,Trapwire,Sentinel,15,25,12,0")
        for i in range(3):  # thin sample must warn
            rows.append(f"M9,{i + 1},Nova,Harbor,defense,utility,"
                        "Camera,Sentinel,45,55,9,1")
        for i in range(2):
            rows.append(f"M9,{i + 4},Nova,Harbor,defense,utility,Camera,"
                        "Sentinel,15,25,9,0")
        events = parse_csv(make_csv(rows))
        report = analyze(events, team="Nova", map_name="Harbor")
        card = report["brief_card"]
        self.assertEqual(card["top_tendencies"][0]["zone"], "B Link")
        self.assertEqual(card["top_tendencies"][0]["confidence"], "high")
        self.assertTrue(any("Pre-clear B Link" in a
                            for a in card["adjustments"]))
        self.assertTrue(any("Low sample" in w for w in card["warnings"]))
        self.assertTrue(card["self_scout_weaknesses"])
        self_card = tactical_brief_card(
            report["tendencies"], report["operator_profile"], mode="self")
        self.assertTrue(any("Vary" in a
                            for a in self_card["adjustments"]))


class TestGridAdapter(unittest.TestCase):
    def test_normalise_and_sector_fallback(self) -> None:
        from tools.grid_adapter import build_events, normalise
        bounds = {"min": {"x": 0, "y": 0}, "max": {"x": 1000, "y": 2000}}
        self.assertEqual(normalise(500, 1000, bounds), (50.0, 50.0))
        self.assertEqual(normalise(-50, 9999, bounds), (0.0, 100.0))
        rows = [{
            "series": "1", "game": "abcdef012345", "round_no": 3,
            "team_id": "1079", "player": "Zellsis", "side": "defense",
            "event_type": "utility", "ability": "razorvine",
            "pos": {"x": 500, "y": 200}, "bounds": bounds, "t": 2.4,
            "round_won": True,
        }, {
            "series": "1", "game": "abcdef012345", "round_no": 3,
            "team_id": "79", "player": "OXY", "side": "attack",
            "event_type": "utility", "ability": "high-gear",
            "pos": {"x": 100, "y": 100}, "bounds": bounds, "t": 5.0,
            "round_won": False,
        }]
        events = build_events(rows, "Sentinels", "1079", "lotus")
        self.assertEqual(len(events), 1)  # opponent row filtered out
        self.assertEqual(events[0].map_name, "Lotus")
        self.assertEqual(events[0].zone, "Sector B1")  # neutral grid
        self.assertEqual(events[0].player, "Zellsis")


class TestHoldoutValidation(unittest.TestCase):
    def test_empty_training_set_does_not_select_holdout_tendencies(self) -> None:
        events = parse_csv(make_csv([
            "grid-1-game,1,T,Lotus,defense,operator,Operator,unknown,50,15,2,1",
            "grid-2-game,1,T,Lotus,defense,utility,cloud,unknown,50,15,2,1",
        ]))
        result = holdout_validation(events, side="defense", train_series=1)
        self.assertEqual(result["train_series"], ["1"])
        self.assertEqual(result["holdout_series"], ["2"])
        self.assertEqual(result["results"], [])
        zero_train = holdout_validation(events, side="defense", train_series=0)
        self.assertEqual(zero_train["train_series"], [])
        self.assertEqual(zero_train["holdout_series"], ["1", "2"])
        self.assertEqual(zero_train["results"], [])
        self.assertEqual(holdout_validation([], side="attack")["results"], [])
        no_holdout = holdout_validation(events, side="defense", train_series=2)
        self.assertEqual(no_holdout["train_series"], ["1", "2"])
        self.assertEqual(no_holdout["holdout_series"], [])
        self.assertEqual(no_holdout["results"], [])

    def test_negative_training_series_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "train_series"):
            holdout_validation([], train_series=-1)

    def test_frozen_tendency_measured_on_later_series(self) -> None:
        rows = []
        # 12 series; habit holds in train, breaks in holdout
        for s in range(12):
            for i in range(4):
                x, y = (50, 15) if s < 10 else (15, 85)
                rows.append(f"grid-{1000 + s}-abcdef012345,{i + 1},T,Lotus,"
                            f"defense,utility,poison-cloud,unknown,{x},{y},2,1")
        events = parse_csv(make_csv(rows))
        result = holdout_validation(events, side="defense", train_series=10)
        self.assertEqual(len(result["holdout_series"]), 2)
        top = result["results"][0]
        self.assertEqual(top["train_share"], 1.0)
        self.assertEqual(top["holdout_share"], 0.0)  # failure stays visible
        self.assertEqual((top["ability"], top["zone"]),
                         ("poison-cloud", "Sector B1"))
        self.assertEqual((top["holdout_hits"], top["holdout_sample"]), (0, 8))
        self.assertEqual(top["holdout_ci_low"], 0.0)
        self.assertGreater(top["holdout_ci_high"], 0.0)
        self.assertEqual((top["series_with_habit_majority"],
                          top["series_observed"]), (10, 12))
        self.assertEqual(top["eligible_rounds"], 48)

    def test_missing_ability_has_no_holdout_estimate(self) -> None:
        events = parse_csv(make_csv([
            "grid-1-game,1,T,Lotus,defense,utility,cloud,unknown,50,15,2,1",
            "grid-1-game,1,T,Lotus,defense,utility,cloud,unknown,50,15,3,1",
            "grid-2-game,1,T,Lotus,defense,utility,flash,unknown,15,85,2,1",
            "grid-2-game,2,T,Lotus,defense,operator,Operator,unknown,50,15,2,1",
            "grid-2-game,3,T,Lotus,attack,operator,Operator,unknown,50,15,2,1",
        ]))
        result = holdout_validation(events, side="defense", train_series=1)
        self.assertEqual(result["train_series"], ["1"])
        self.assertEqual(result["holdout_series"], ["2"])
        self.assertEqual(len(result["results"]), 1)
        top = result["results"][0]
        self.assertEqual(top["ability"], "cloud")
        self.assertEqual((top["holdout_hits"], top["holdout_sample"]), (0, 0))
        self.assertIsNone(top["holdout_share"])
        self.assertIsNone(top["holdout_ci_low"])
        self.assertIsNone(top["holdout_ci_high"])
        self.assertEqual((top["series_with_habit_majority"],
                          top["series_observed"]), (1, 1))
        self.assertEqual(top["train_sample"], 2)
        self.assertEqual((top["cast_rounds"], top["eligible_rounds"]), (1, 3))

    def test_validation_report_handles_missing_holdout_casts(self) -> None:
        from tools import validate

        rows = [f"grid-{i}-game,1,T,Lotus,defense,utility,cloud,unknown,"
                "50,15,2,1" for i in range(1, 11)]
        rows.append("grid-1-game,2,T,Lotus,defense,utility,bolt,unknown,"
                    "50,15,2,1")
        rows.append("grid-11-game,1,T,Lotus,defense,utility,flash,unknown,"
                    "15,85,2,1")
        rows.append("grid-11-game,2,T,Lotus,defense,utility,bolt,unknown,"
                    "50,15,2,1")
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "events.csv").write_text(make_csv(rows), encoding="utf-8")
            with patch.object(validate, "__file__", str(root / "tools/validate.py")), \
                    patch.object(validate, "SLICES", [("T", "Lotus", "events.csv")]), \
                    redirect_stdout(StringIO()):
                validate.main()
            report = json.loads((root / "docs/grid-validation.json").read_text(
                encoding="utf-8"))
            markdown = (root / "docs/VALIDATION.md").read_text(encoding="utf-8")
        top = report["slices"][0]["sides"]["defense"]["results"][0]
        self.assertIsNone(top["holdout_share"])
        self.assertIsNone(top["holdout_ci_low"])
        self.assertIn("no holdout casts", markdown)
        self.assertIn("1/1 (100%, 95% CI", markdown)
        self.assertIn("Eligible rounds include only rounds with observed events",
                      markdown)


class TestShrunkRanking(unittest.TestCase):
    def test_shrunk_share_exact_values_and_zero_sample(self) -> None:
        self.assertAlmostEqual(shrunk_share(3, 3, 0.5, 20), 13 / 23)
        self.assertAlmostEqual(shrunk_share(119, 136, 0.5, 20), 129 / 156)
        self.assertEqual(shrunk_share(0, 0, 0.375, 20), 0.375)

    def test_large_sample_converges_to_observed_share(self) -> None:
        self.assertAlmostEqual(shrunk_share(850_000, 1_000_000, 0.5), 0.85,
                               places=4)

    def test_shrunk_share_rejects_invalid_values(self) -> None:
        invalid = ((-1, 1, 0.5, 20), (2, 1, 0.5, 20), (0, -1, 0.5, 20),
                   (0, 1, -0.1, 20), (0, 1, 1.1, 20), (0, 1, 0.5, 0),
                   (0, 1, 0.5, float("nan")),
                   (0, 1, 0.5, float("inf")),
                   (None, 1, 0.5, 20), (0, float("inf"), 0.5, 20))
        for values in invalid:
            with self.subTest(values=values), self.assertRaises(ValueError):
                shrunk_share(*values)

    def test_shrinkage_reverses_thin_sample_raw_order(self) -> None:
        tendencies = [
            {"ability": "thin", "zone": "A", "hits": 3, "sample": 3,
             "share": 1.0},
            {"ability": "established", "zone": "B", "hits": 119,
             "sample": 136, "share": 0.875},
        ]
        ranked = rank_tendencies_shrunk(
            tendencies, {("thin", "A"): 0.5, ("established", "B"): 0.5})
        self.assertEqual([row["ability"] for row in ranked],
                         ["established", "thin"])
        by_ability = {row["ability"]: row for row in ranked}
        self.assertEqual(by_ability["thin"]["raw_rank"], 1)
        self.assertEqual(by_ability["established"]["raw_rank"], 2)
        self.assertAlmostEqual(by_ability["thin"]["shrunk_share"], 13 / 23,
                               places=3)
        self.assertEqual(by_ability["established"]["shrunk_share"], 0.827)

    def test_league_prior_overrides_fallback_for_matching_key(self) -> None:
        tendencies = [{"ability": "cloud", "zone": "Mid", "hits": 8,
                       "sample": 10, "share": 0.8}]
        ranked = rank_tendencies_shrunk(
            tendencies, {("cloud", "Mid"): 0.25})
        self.assertEqual(ranked[0]["prior_share"], 0.25)
        self.assertEqual(ranked[0]["shrunk_share"], 0.433)
        self.assertEqual(
            rank_tendencies_shrunk(tendencies, {("cloud", "Other"): 0.25})
            [0]["prior_share"], 0.8)

    def test_default_prior_is_mean_of_supplied_shares(self) -> None:
        tendencies = [
            {"ability": "a", "zone": "A", "hits": 9, "sample": 10,
             "share": 0.9},
            {"ability": "b", "zone": "B", "hits": 1, "sample": 10,
             "share": 0.1},
        ]
        ranked = rank_tendencies_shrunk(tendencies)
        self.assertEqual({row["prior_share"] for row in ranked}, {0.5})

    def test_ranking_copies_rows_and_uses_deterministic_ties(self) -> None:
        tendencies = [
            {"ability": "zeta", "zone": "B", "hits": 2, "sample": 4,
             "share": 0.5, "players": ["P"]},
            {"ability": "alpha", "zone": "A", "hits": 1, "sample": 2,
             "share": 0.5, "players": ["Q"]},
        ]
        before = [dict(row) for row in tendencies]
        ranked = rank_tendencies_shrunk(
            tendencies, {("zeta", "B"): 0.5, ("alpha", "A"): 0.5})
        self.assertEqual(tendencies, before)
        self.assertEqual([row["ability"] for row in ranked], ["zeta", "alpha"])
        self.assertIsNot(ranked[0], tendencies[0])
        self.assertIs(ranked[0]["players"], tendencies[0]["players"])
        self.assertEqual([row["shrunk_rank"] for row in ranked], [1, 2])

    def test_empty_and_invalid_tendencies(self) -> None:
        self.assertEqual(rank_tendencies_shrunk([]), [])
        with self.assertRaisesRegex(ValueError, "missing tendency field"):
            rank_tendencies_shrunk([{"ability": "cloud", "zone": "Mid"}])

    def test_analyze_adds_shrunk_output_without_changing_raw_tendencies(self) -> None:
        events = parse_csv(make_csv([
            "M1,1,T,Harbor,defense,utility,Trapwire,Sentinel,70,55,10,1",
            "M1,2,T,Harbor,defense,utility,Trapwire,Sentinel,15,25,10,0",
        ]))
        report = analyze(events, team="T", map_name="Harbor")
        raw = zone_tendencies([event for event in events
                               if event.event_type == "utility"])
        self.assertEqual(report["tendencies"], raw)
        self.assertEqual([row["ability"] for row in report["tendencies_shrunk"]],
                         [row["ability"] for row in raw])
        self.assertEqual(list(report), [
            "filters", "evidence", "zones", "heatmap", "operator_points",
            "tendencies", "tendencies_shrunk", "cross_team_comparison",
            "operator_profile", "operator_profiles_by_player",
            "has_player_identity", "anti_strat", "brief_card",
            "methodology_note"])
        self.assertTrue(report["methodology_note"].startswith(
            "Shares are event-based (hits/sample events); distinct-round "
            "counts are shown alongside."))
        self.assertIn("Shrunk tendencies use empirical-Bayes priors",
                      report["methodology_note"])
        self.assertEqual(analyze(events, team="missing")["tendencies_shrunk"],
                         [])


class ExpandedEvidenceTest(unittest.TestCase):
    """Committed aggregates stay internally consistent (no raw data)."""

    def test_expanded_summary_totals(self):
        root = Path(__file__).resolve().parent.parent
        summary = json.loads((root / "docs/grid-expanded-summary.json")
                             .read_text(encoding="utf-8"))
        self.assertEqual(summary["totals"]["slices"],
                         len(summary["slices"]))
        self.assertGreaterEqual(summary["totals"]["slices"], 20)
        validation = json.loads(
            (root / "docs/grid-validation-expanded.json")
            .read_text(encoding="utf-8"))
        verdicts = validation["verdict_totals"]
        self.assertEqual(sum(verdicts.values()),
                         validation["tendencies_tested"])
        # Collapses are kept, not filtered out of the report.
        self.assertGreater(verdicts["collapsed"], 0)

    def test_callout_map_covers_twelve_maps_honestly(self):
        root = Path(__file__).resolve().parent.parent
        callouts = json.loads((root / "docs/callout-map.json")
                              .read_text(encoding="utf-8"))
        by_map = {m["map"]: m for m in callouts["maps"]}
        self.assertEqual(set(by_map), {
            "Lotus", "Ascent", "Haven", "Split", "Bind", "Pearl",
            "Icebox", "Fracture", "Sunset", "Breeze", "Abyss",
            "Corrode"})
        for entry in by_map.values():
            self.assertEqual(len(entry["sectors"]), 9)
            for sector in entry["sectors"]:
                # No single-callout claims: labels are super-region
                # level only, mixed/empty sectors stay unlabelled.
                self.assertIn(sector["label_confidence"], {
                    "medium_super_region_only", "low", "very_low"})
        # Ascent C3 has no callout anchor and must stay unlabelled.
        c3 = next(s for s in by_map["Ascent"]["sectors"]
                  if s["sector"] == "Sector C3")
        self.assertEqual(c3["label_confidence"], "very_low")


if __name__ == "__main__":
    unittest.main()
