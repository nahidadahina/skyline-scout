"""Conditional-deviation validation: unit logic + committed aggregates."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from tools import conditional_deviation as cd  # noqa: E402
from tools import corpus  # noqa: E402
from grid_adapter import _ts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def key(team, ability, zone, phase="setup", score="tied", half="first",
        pistol="rest", side="defense", map_name="lotus"):
    return (team, map_name, side, ability, zone, phase, score, half, pistol)


def synthetic_report():
    """One slice, 8 series (train 0-5, holdout 6-7).

    Ability x: team casts zone A in setup, zone B early; league always
    A. Conditioning on phase must widen the gap (gain +0.5); the other
    families see a single bucket and must show zero gain. Ability y is
    below the team-train eligibility floor and must be excluded.
    """
    train = Counter({
        key("T", "x", "Sector A1", phase="setup"): 30,
        key("T", "x", "Sector B2", phase="early"): 20,
        key("U", "x", "Sector A1", phase="setup"): 20,
        key("U", "x", "Sector A1", phase="early"): 20,
        key("T", "y", "Sector A1", phase="setup"): 5,
        key("U", "y", "Sector A1", phase="setup"): 20,
    })
    hold = Counter({
        key("T", "x", "Sector A1", phase="setup"): 10,
        key("T", "x", "Sector B2", phase="early"): 10,
        key("T", "x", "Sector A1", phase="post_round"): 3,
        key("T", "y", "Sector A1", phase="setup"): 6,
    })
    per_series = {str(i): {"series": str(i), "util": {}} for i in range(8)}
    per_series["0"]["util"] = dict(train)
    per_series["6"]["util"] = dict(hold)
    slices = {("T", "lotus"): [str(i) for i in range(8)]}
    return cd.build_report(per_series, slices, {"T": "Team", "U": "Other"})


class BucketTests(unittest.TestCase):
    def test_phase_boundaries(self):
        self.assertEqual(cd.phase_bucket(None, False), "setup")
        self.assertEqual(cd.phase_bucket(0, False), "early")
        self.assertEqual(cd.phase_bucket(20, False), "early")
        self.assertEqual(cd.phase_bucket(20.1, False), "mid")
        self.assertEqual(cd.phase_bucket(50, False), "mid")
        self.assertEqual(cd.phase_bucket(50.1, False), "late")
        self.assertEqual(cd.phase_bucket(5, True), "post_round")
        self.assertEqual(cd.phase_bucket(None, True), "post_round")

    def test_score_half_pistol_boundaries(self):
        self.assertEqual(cd.score_bucket(3), "leading")
        self.assertEqual(cd.score_bucket(0), "tied")
        self.assertEqual(cd.score_bucket(-1), "trailing")
        self.assertEqual(cd.score_bucket(None), "unknown")
        for round_no, half, pistol in [
                (1, "first", "pistol"), (2, "first", "post_pistol"),
                (3, "first", "rest"), (12, "first", "rest"),
                (13, "second", "pistol"), (14, "second", "post_pistol"),
                (24, "second", "rest"), (25, "overtime", "rest"),
                (0, "unknown", "unknown")]:
            with self.subTest(round_no=round_no):
                self.assertEqual(cd.half_bucket(round_no), half)
                self.assertEqual(cd.pistol_bucket(round_no), pistol)

    def test_fast_ts_matches_adapter_ts(self):
        for text in ("2026-01-01T00:00:00Z", "2026-01-01T23:59:59.500Z",
                     "2026-01-02T00:00:01.250Z", "2025-06-30T12:34:56Z"):
            self.assertAlmostEqual(cd._fast_ts(text), _ts(text), places=6)
        # Midnight rollover inside a round stays a small positive diff.
        self.assertAlmostEqual(
            cd._fast_ts("2026-01-02T00:00:01Z")
            - cd._fast_ts("2026-01-01T23:59:59Z"), 2.0, places=6)

    def test_sector_cache_matches_corpus_sector(self):
        for x in (0, 16.6, 33.33, 33.335, 33.34, 50, 66.66, 66.665,
                  66.67, 100):
            for y in (0, 33.335, 50, 100):
                self.assertEqual(cd._sector(x, y), corpus.sector(x, y))


class ParseTests(unittest.TestCase):
    def test_parse_labels_phase_score_half_pistol(self):
        bounds = {"min": {"x": 0, "y": 0}, "max": {"x": 100, "y": 100}}
        state = {"id": "game", "map": {"name": "lotus", "bounds": bounds},
                 "segments": [{"type": "round", "started": True,
                               "finished": False, "sequenceNumber": 13}],
                 "teams": [{"id": "T", "score": 8, "side": "attacker"},
                           {"id": "U", "score": 4, "side": "defender"}]}
        player = {"name": "p", "teamId": "T", "side": "attacker",
                  "game": {"position": {"x": 50, "y": 50}}}
        cast = {"type": "player-used-ability", "id": "c",
                "actor": {"state": player}, "target": {"id": "flash"}}
        events = [
            (0, {"type": "game-started-round", "actor": {"state": state}}),
            (5, dict(cast)),                      # setup, before live
            (10, {"type": "round-ended-freezetime"}),
            (25, dict(cast)),                     # early (15s)
            (75, dict(cast)),                     # late (65s)
            (80, {"type": "team-won-round"}),
            (82, dict(cast)),                     # post-round
        ]
        lines = [json.dumps({"occurredAt": f"2026-01-01T00:01:{s:02d}Z"
                             if s < 60 else
                             f"2026-01-01T00:02:{s - 60:02d}Z",
                             "events": [event]}) for s, event in events]
        with patch.object(cd, "load_supplement", return_value={}), \
                patch.object(cd, "stream_zst", return_value=iter(lines)):
            result = cd.parse_series_cond(Path("unused"), "1")
        base = ("T", "lotus", "attack", "flash", "Sector B2")
        self.assertEqual(result["util"], {
            base + ("setup", "leading", "second", "pistol"): 1,
            base + ("early", "leading", "second", "pistol"): 1,
            base + ("late", "leading", "second", "pistol"): 1,
            base + ("post_round", "leading", "second", "pistol"): 1,
        })


class BuildReportTests(unittest.TestCase):
    def test_phase_conditioning_gain_is_paired_and_exact(self):
        report = synthetic_report()
        fam = report["families"]["round_phase"]
        s = fam["summary"]
        self.assertEqual((s["units"], s["holdout_casts"]), (2, 20))
        self.assertEqual(s["difference_conditional"], 0.5)
        self.assertEqual(s["difference_unconditional"], 0.0)
        self.assertEqual(s["gain"], 0.5)
        self.assertEqual(s["different_zone_rate"], 0.5)
        self.assertEqual(s["different_zone_rate_unconditional"], 0.0)
        early = fam["by_bucket"]["early"]
        self.assertEqual((early["team_share_conditional"],
                          early["league_share_conditional"],
                          early["gain"]), (1.0, 0.0, 1.0))
        self.assertEqual(fam["by_bucket"]["setup"]["gain"], 0.0)
        self.assertEqual(fam["by_bucket"]["late"]["units"], 0)
        self.assertIsNone(fam["by_bucket"]["late"]["gain"])

    def test_single_bucket_families_show_zero_gain(self):
        report = synthetic_report()
        for family in ("score_state", "half", "pistol_cycle"):
            with self.subTest(family=family):
                s = report["families"][family]["summary"]
                self.assertEqual(s["units"], 1)
                self.assertEqual(s["gain"], 0.0)
                self.assertEqual(s["difference_conditional"],
                                 s["difference_unconditional"])

    def test_eligibility_exclusion_and_coverage_counted(self):
        fam = synthetic_report()["families"]["round_phase"]
        self.assertEqual(fam["candidate_units"], 3)
        self.assertEqual(fam["candidate_holdout_casts"], 26)
        self.assertEqual(fam["excluded_units"],
                         {"team_train_below_min": 1})
        self.assertEqual(fam["holdout_cast_coverage"], round(20 / 26, 4))
        # Post-round holdout casts never enter conditional candidates.
        self.assertEqual(fam["candidate_holdout_casts"], 26)

    def test_totals_and_replication_fields(self):
        totals = synthetic_report()["totals"]
        self.assertEqual(totals["slices_used"], 1)
        self.assertEqual(totals["tendencies_frozen"], 2)
        self.assertEqual(totals["utility_casts"], 115 + 29)
        self.assertEqual(
            totals["bucket_coverage_all_casts"]["round_phase"]
            ["post_round"], 3)

    def test_bootstrap_deterministic_and_degenerate_cases(self):
        units = synthetic_report()["families"]["round_phase"]["units"]
        first = cd.bootstrap_gain_ci(units, reps=200, seed=7)
        self.assertEqual(first, cd.bootstrap_gain_ci(units, reps=200,
                                                     seed=7))
        self.assertLessEqual(first[0], 0.5)
        self.assertGreaterEqual(first[1], 0.5)
        one = [dict(units[0], gain_hits=5, holdout_sample=10)]
        self.assertEqual(cd.bootstrap_gain_ci(one, reps=50), (0.5, 0.5))
        self.assertEqual(cd.bootstrap_gain_ci([]), (None, None))

    def test_summarize_empty(self):
        s = cd.summarize_units([])
        self.assertEqual((s["units"], s["holdout_casts"]), (0, 0))
        self.assertIsNone(s["gain"])
        self.assertIsNone(s["different_zone_rate"])


class CommittedAggregateTests(unittest.TestCase):
    """docs/conditional-deviation.json recomputes from its unit rows."""

    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(
            (ROOT / "docs" / "conditional-deviation.json")
            .read_text(encoding="utf-8"))
        cls.corpus = json.loads(
            (ROOT / "docs" / "grid-corpus-summary.json")
            .read_text(encoding="utf-8"))
        cls.markdown = (ROOT / "docs" / "conditional-deviation.md") \
            .read_text(encoding="utf-8")

    def test_reconciles_with_corpus_frame(self):
        totals, corpus_totals = self.report["totals"], self.corpus["totals"]
        self.assertEqual(totals["utility_casts"],
                         corpus_totals["utility_casts"])
        self.assertEqual(totals["series_parsed"],
                         corpus_totals["series_parsed"])
        self.assertEqual(totals["slices_used"],
                         corpus_totals["slices_with_holdout"])
        self.assertEqual(totals["tendencies_frozen"],
                         corpus_totals["tendencies_frozen"])
        self.assertEqual(totals["verdicts"], self.corpus["verdict_totals"])

    def test_all_predeclared_families_present(self):
        self.assertEqual(set(self.report["families"]),
                         {"round_phase", "score_state", "half",
                          "pistol_cycle"})
        self.assertEqual(set(self.report["predeclared"]["families"]),
                         set(self.report["families"]))

    def test_summaries_recompute_from_units(self):
        for family, fam in self.report["families"].items():
            with self.subTest(family=family):
                recomputed = cd.summarize_units(fam["units"])
                for field, value in recomputed.items():
                    self.assertEqual(fam["summary"][field], value, field)
                self.assertEqual(
                    sum(b["holdout_casts"]
                        for b in fam["by_bucket"].values()),
                    fam["summary"]["holdout_casts"])
                self.assertAlmostEqual(
                    fam["summary"]["gain"],
                    fam["summary"]["difference_conditional"]
                    - fam["summary"]["difference_unconditional"],
                    delta=0.0002)
                self.assertEqual(
                    fam["holdout_cast_coverage"],
                    round(fam["summary"]["holdout_casts"]
                          / fam["candidate_holdout_casts"], 4))
                self.assertLessEqual(
                    fam["summary"]["gain_ci95_low"],
                    fam["summary"]["gain_ci95_high"])

    def test_units_meet_eligibility_thresholds(self):
        for fam in self.report["families"].values():
            for unit in fam["units"]:
                self.assertGreaterEqual(unit["team_train_sample"],
                                        cd.MIN_TEAM_TRAIN)
                self.assertGreaterEqual(unit["league_train_sample"],
                                        cd.MIN_LEAGUE_TRAIN)
                self.assertGreaterEqual(unit["holdout_sample"],
                                        cd.MIN_HOLDOUT)
                self.assertEqual(
                    unit["gain_hits"],
                    (unit["team_hits"] - unit["league_hits"])
                    - (unit["team_hits_unconditional"]
                       - unit["league_hits_unconditional"]))

    def test_markdown_reports_every_family_gain(self):
        for family, fam in self.report["families"].items():
            self.assertIn(family, self.markdown)
            gain_pp = f"{fam['summary']['gain'] * 100:+.2f}pp"
            self.assertIn(gain_pp, self.markdown)


if __name__ == "__main__":
    unittest.main()
