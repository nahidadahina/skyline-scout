import json
import math
import sys
import unittest
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analysis import Event
from tools import corpus


def run_corpus(series_util):
    series = [str(i) for i in range(8)]
    results = [
        {"series": sid, "util": series_util.get(sid, {}), "util_time": {},
         "rounds": {}, "operator": {}, "operator_player": {},
         "games": [], "corpus_rounds": []}
        for sid in series
    ]
    meta = ({("T", "lotus"): series}, {"T": "Team"},
            {sid: sid for sid in series})
    with patch.object(corpus, "load_meta", return_value=meta), \
            patch.object(corpus, "Pool") as pool, \
            patch.object(Path, "exists", return_value=True), \
            patch.object(Path, "write_text") as write, \
            patch.object(sys, "argv", ["corpus.py"]), \
            redirect_stdout(StringIO()):
        pool.return_value.__enter__.return_value.imap_unordered.return_value = results
        corpus.main()
    return json.loads(write.call_args_list[0].args[0]), write.call_args_list[1].args[0]


class CorpusTests(unittest.TestCase):
    def test_parse_series_extracts_both_kinds_and_prefers_supplement(self):
        bounds = {"min": {"x": 0, "y": 0}, "max": {"x": 100, "y": 100}}
        state = {"id": "game", "map": {"name": "lotus", "bounds": bounds},
                 "segments": [{"type": "round", "started": True,
                               "finished": False, "sequenceNumber": 3}]}
        player = {"name": "player", "teamId": "T", "side": "attacker",
                  "game": {"position": {"x": 50, "y": 50}}}
        events = [
            (0, {"type": "game-started-round", "actor": {"state": state}}),
            (10, {"type": "round-ended-freezetime"}),
            (15, {"type": "player-used-ability", "id": "cast1",
                  "actor": {"state": player}, "target": {"id": "flash"}}),
            (16, {"type": "player-used-ability", "id": "cast2",
                  "actor": {"state": player}, "target": {"id": "flash"}}),
            (17, {"type": "player-damaged-player", "actor": {
                "state": player, "stateDelta": {"game": {
                    "damageDealtSources": [{"source": {"name": "operator"}}]}}}}),
            (18, {"type": "player-killed-player", "actor": {
                "state": player, "stateDelta": {"round": {
                    "weaponKills": {"operator": 1}}}}}),
        ]
        lines = [json.dumps({"occurredAt": f"2026-01-01T00:00:{s:02d}Z",
                             "events": [event]}) for s, event in events]
        with patch.object(corpus, "load_supplement", return_value={
                "cast1": {"x": 10, "y": 10}}), \
                patch.object(corpus, "stream_zst", return_value=iter(lines)):
            result = corpus.parse_series_all(Path("unused"), "1")
        a = ("T", "lotus", "attack", "flash", "Sector A1")
        b = ("T", "lotus", "attack", "flash", "Sector B2")
        self.assertEqual(result["util"], {a: 1, b: 1})
        self.assertEqual(result["util_time"], {a: 5.0, b: 6.0})
        self.assertEqual(result["operator"], {("T", "lotus"): 2})
        self.assertEqual(result["operator_player"], {("T", "lotus", "player"): 2})
        self.assertEqual(result["rounds"], {("T", "lotus"): [("game", 3)]})
        self.assertEqual(result["games"], [("game", "lotus")])
        self.assertEqual(result["corpus_rounds"], [("game", 3)])

    def test_load_meta_filters_deduplicates_and_orders_series(self):
        csv_text = (
            "title,session_valid,series_id,started_at,team1_id,team1_name,"
            "team2_id,team2_name,map\n"
            "val,True,2,2026-02-01,T,Team,U,Other,lotus\n"
            "val,True,1,2026-01-01,T,Team,U,Other,lotus\n"
            "val,True,2,2026-03-01,T,Team,U,Other,lotus\n"
            "val,False,3,2025-01-01,T,Team,U,Other,lotus\n"
            "other,True,4,2025-01-01,T,Team,U,Other,lotus\n"
        )
        with patch("builtins.open", mock_open(read_data=csv_text)):
            slices, names, started = corpus.load_meta(Path("unused"))
        self.assertEqual(slices, {("T", "lotus"): ["1", "2"],
                                  ("U", "lotus"): ["1", "2"]})
        self.assertEqual(names, {"T": "Team", "U": "Other"})
        self.assertEqual(started, {"1": "2026-01-01", "2": "2026-02-01"})

    def test_sector_matches_event_zone_at_boundaries_and_gaps(self):
        cases = [
            (0, 0, "Sector A1"), (100, 100, "Sector C3"),
            (33.33, 33.33, "Sector A1"), (33.34, 33.34, "Sector B2"),
            (66.66, 50, "Sector B2"), (66.665, 50, "Open Ground"),
            (66.67, 50, "Sector C2"), (50, 66.665, "Open Ground"),
            (-0.01, 50, "Open Ground"), (100.01, 50, "Open Ground"),
        ]
        for x, y, expected in cases:
            with self.subTest(x=x, y=y):
                event = Event("m", 1, "T", "Lotus", "defense", "utility",
                              "flash", "role", x, y, 0, False)
                self.assertEqual(event.zone, expected)
                self.assertEqual(corpus.sector(x, y), event.zone)

    def test_modal_tendencies_rank_and_ties(self):
        counts = Counter({("a", "first"): 2, ("a", "second"): 2,
                          ("b", "only"): 3, ("c", "only"): 2,
                          ("d", "only"): 2, ("e", "one"): 3,
                          ("e", "two"): 1, ("f", "one"): 1,
                          ("f", "two"): 3})
        rows = corpus.modal_tendencies(counts)
        self.assertEqual([r["ability"] for r in rows], ["b", "c", "d", "e", "f"])
        self.assertEqual((rows[3]["zone"], rows[3]["share"]), ("one", 0.75))
        tied = corpus.modal_tendencies(counts, top_n=6)[-1]
        self.assertEqual((tied["zone"], tied["hits"], tied["sample"]),
                         ("first", 2, 4))
        self.assertEqual(tied["zone_counts"], {"first": 2, "second": 2})
        self.assertEqual(corpus.modal_tendencies(Counter()), [])
        self.assertEqual(corpus.modal_tendencies(counts, top_n=0), [])
        close = Counter({("larger", "A"): 1001, ("larger", "B"): 1000,
                         ("smaller", "A"): 501, ("smaller", "B"): 500})
        self.assertEqual([r["ability"] for r in corpus.modal_tendencies(close)],
                         ["larger", "smaller"])

    def test_modal_tendencies_ignores_zero_count_entries(self):
        self.assertEqual(corpus.modal_tendencies(Counter({("a", "A"): 0})), [])

    def test_action_grades_and_thresholds(self):
        cases = [("untested", 0, 0, "no-evidence"),
                 ("collapsed", 0, 25, "do-not-act"),
                 ("held", 19, 19, "watch"),
                 ("held", 14, 20, "watch"),
                 ("held", 15, 20, "act")]
        for verdict, hits, sample, expected in cases:
            with self.subTest(verdict=verdict, hits=hits, sample=sample):
                self.assertEqual(corpus.action_grade(verdict, hits, sample), expected)
        with patch.object(corpus, "wilson_interval", return_value=(0.5, 0.9)):
            self.assertEqual(corpus.action_grade("held", 10, 20), "act")

    def test_binomial_probability_extremes_and_empty_sample(self):
        self.assertEqual(corpus.binom_held_prob(0, 0.5), 0.0)
        for n in (1, 2, 400, 401, 1000):
            with self.subTest(n=n):
                self.assertEqual(corpus.binom_held_prob(n, 0.0), 0.0)
                self.assertEqual(corpus.binom_held_prob(n, 1.0), 1.0)

    def test_binomial_probability_symmetry_and_large_sample(self):
        for n in (1, 5, 399, 401, 1001):
            with self.subTest(n=n):
                self.assertAlmostEqual(corpus.binom_held_prob(n, 0.5), 0.5)
        for n in (2, 400, 1000):
            with self.subTest(n=n):
                exact = 0.5 + math.comb(n, n // 2) / 2 ** (n + 1)
                self.assertAlmostEqual(corpus.binom_held_prob(n, 0.5), exact,
                                       delta=0.00002)
        self.assertLess(corpus.binom_held_prob(20000, 0.45), 0.001)
        self.assertGreater(corpus.binom_held_prob(20000, 0.55), 0.999)

    def test_aggregate_baselines_and_zero_confidence_bound(self):
        train = {("T", "lotus", "defense", "x", "A"): 2,
                 ("T", "lotus", "defense", "x", "B"): 1,
                 ("T", "lotus", "defense", "y", "A"): 1,
                 ("other", "lotus", "defense", "x", "A"): 1}
        hold = {("T", "lotus", "defense", "x", "A"): 4,
                ("T", "lotus", "defense", "x", "B"): 3,
                ("T", "lotus", "defense", "y", "B"): 1}
        report, _ = run_corpus({"0": train, "6": hold})
        rows = {r["ability"]: r for r in report["slices"][0]["sides"]["defense"]}
        self.assertEqual(rows["y"]["holdout_ci_low"], 0.0)
        self.assertEqual(rows["y"]["verdict"], "collapsed")
        baseline = report["baselines"]
        self.assertEqual(baseline["mean_train_share"], round((2 / 3 + 1) / 2, 3))
        self.assertEqual(baseline["persistence_mae"], round((abs(2 / 3 - 4 / 7) + 1) / 2, 3))
        exact_prob = sum(math.comb(7, k) * (2 / 3) ** k * (1 / 3) ** (7 - k)
                         for k in range(4, 8))
        self.assertEqual(baseline["no_change_expected_held_rate"],
                         round((exact_prob + 1) / 2, 3))
        league = baseline["league_baseline"]
        self.assertEqual((league["held_rate"], league["cast_weighted_share"],
                          league["same_zone_rate"]), (1.0, round(4 / 7, 3), 1.0))

    def test_no_holdout_evidence_is_reported_without_crashing(self):
        train = {("T", "lotus", "defense", "x", "A"): 1}
        report, markdown = run_corpus({"0": train})
        self.assertIsNone(report["baselines"]["held_rate"])
        self.assertEqual(report["verdict_totals"]["untested"], 1)
        self.assertIn("N/A", markdown)

    def test_per_tendency_league_fields_and_null_semantics(self):
        train = {("T", "lotus", "defense", "x", "A"): 30,
                 ("T", "lotus", "defense", "y", "A"): 5,
                 ("T", "lotus", "defense", "z", "A"): 5,
                 ("other", "lotus", "defense", "x", "B"): 9,
                 ("other", "lotus", "defense", "z", "A"): 9}
        hold = {("T", "lotus", "defense", "x", "A"): 24,
                ("T", "lotus", "defense", "x", "B"): 6,
                ("T", "lotus", "defense", "y", "A"): 3}
        report, _ = run_corpus({"0": train, "6": hold})
        rows = {r["ability"]: r
                for r in report["slices"][0]["sides"]["defense"]}
        # x: league modal zone B differs from team zone A.
        self.assertEqual(rows["x"]["league_zone"], "B")
        self.assertIs(rows["x"]["league_same_zone"], False)
        self.assertEqual(rows["x"]["league_holdout_hits"], 6)
        self.assertEqual(rows["x"]["league_holdout_share"], 0.2)
        self.assertEqual(rows["x"]["action_grade"], "act")
        # y: holdout casts but no other-team casts -> league nulls.
        for field in ("league_zone", "league_same_zone",
                      "league_holdout_hits", "league_holdout_share"):
            self.assertIsNone(rows["y"][field], field)
        # z: league casts exist but no holdout casts -> league nulls.
        self.assertEqual(rows["z"]["holdout_sample"], 0)
        for field in ("league_zone", "league_same_zone",
                      "league_holdout_hits", "league_holdout_share"):
            self.assertIsNone(rows["z"][field], field)

    def test_act_analysis_counts_weighting_and_ranking(self):
        def row(ability, grade, hits, sample, league_zone, league_hits):
            return {"team": "Team", "map": "Lotus", "side": "defense",
                    "ability": ability, "zone": "A",
                    "train_hits": hits, "train_sample": sample,
                    "train_share": round(hits / sample, 3),
                    "holdout_hits": hits, "holdout_sample": sample,
                    "holdout_share": round(hits / sample, 3),
                    "holdout_ci_low": 0.6, "holdout_ci_high": 0.9,
                    "action_grade": grade, "league_zone": league_zone,
                    "league_same_zone": league_zone == "A"
                    if league_zone else None,
                    "league_holdout_hits": league_hits,
                    "league_holdout_share":
                        round(league_hits / sample, 3)
                        if league_hits is not None else None}
        tested = [
            row("same", "act", 24, 30, "A", 24),
            row("diff-big", "act", 40, 50, "B", 5),
            row("diff-small", "act", 18, 20, "B", 2),
            row("diff-behind", "act", 21, 40, "B", 25),
            row("no-league", "act", 20, 25, None, None),
            row("watch-diff", "watch", 9, 10, "B", 0),
        ]
        a = corpus.act_analysis(tested)
        self.assertEqual(a["act_total"], 5)
        self.assertEqual((a["league_same_zone"],
                          a["league_different_zone"],
                          a["league_unknown"]), (1, 3, 1))
        self.assertEqual(a["league_same_zone"]
                         + a["league_different_zone"]
                         + a["league_unknown"], a["act_total"])
        all_act = a["all_act_with_league"]
        self.assertEqual(all_act["tendencies"], 4)
        self.assertEqual(all_act["holdout_sample"], 140)
        self.assertEqual(all_act["team_cast_weighted_share"],
                         round(103 / 140, 3))
        self.assertEqual(all_act["league_cast_weighted_share"],
                         round(56 / 140, 3))
        diff = a["different_zone"]
        self.assertEqual(diff["tendencies"], 3)
        self.assertEqual(diff["team_cast_weighted_share"],
                         round(79 / 110, 3))
        self.assertEqual(diff["league_cast_weighted_share"],
                         round(32 / 110, 3))
        ranked = a["ranked_team_specific_cases"]
        # diff-behind (team share below league) is excluded; ranking
        # is by difference x sample = excess hits (35 before 16).
        self.assertEqual([r["ability"] for r in ranked],
                         ["diff-big", "diff-small"])
        self.assertEqual(ranked[0]["score"], 35.0)
        self.assertEqual(ranked[0]["difference"], 0.7)
        self.assertEqual(a["different_zone_team_ahead"], 2)

    def test_act_analysis_empty_is_reported_without_crashing(self):
        a = corpus.act_analysis([])
        self.assertEqual(a["act_total"], 0)
        self.assertIsNone(
            a["all_act_with_league"]["team_cast_weighted_share"])
        self.assertEqual(a["ranked_team_specific_cases"], [])

    def test_missing_league_evidence_is_unknown_not_zero(self):
        casts = {("T", "lotus", "defense", "x", "A"): 1}
        report, markdown = run_corpus({"0": casts, "6": casts})
        league = report["baselines"]["league_baseline"]
        self.assertIsNone(league["held_rate"])
        self.assertIsNone(league["cast_weighted_share"])
        self.assertIsNone(league["same_zone_rate"])
        self.assertIn("N/A", markdown)


if __name__ == "__main__":
    unittest.main()