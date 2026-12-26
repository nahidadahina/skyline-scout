"""Consistency checks between docs/act-cases.json and the corpus summary.

The act deep cases are a selection from docs/grid-corpus-summary.json;
every number in them must reproduce from the summary's per-tendency
rows, and the act_analysis aggregates must recompute from those rows.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUMMARY = json.loads((ROOT / "docs/grid-corpus-summary.json")
                     .read_text(encoding="utf-8"))
CASES = json.loads((ROOT / "docs/act-cases.json")
                   .read_text(encoding="utf-8"))
CALLOUTS = json.loads((ROOT / "docs/callout-map.json")
                      .read_text(encoding="utf-8"))


def all_rows():
    for slice_ in SUMMARY["slices"]:
        for side, rows in slice_["sides"].items():
            for row in rows:
                yield {**row, "team": slice_["team"],
                       "map": slice_["map"], "side": side}


def find_row(case):
    matches = [r for r in all_rows()
               if (r["team"], r["map"], r["side"], r["ability"])
               == (case["team"], case["map"], case["side"],
                   case["ability"])]
    assert len(matches) == 1, case
    return matches[0]


class ActAnalysisConsistencyTests(unittest.TestCase):
    def test_act_totals_recompute_from_rows(self):
        rows = list(all_rows())
        act = [r for r in rows if r["action_grade"] == "act"]
        a = SUMMARY["act_analysis"]
        self.assertEqual(len(rows), SUMMARY["totals"]["tendencies_frozen"])
        self.assertEqual(len(act), SUMMARY["action_grade_totals"]["act"])
        self.assertEqual(a["act_total"], len(act))
        same = [r for r in act if r["league_same_zone"] is True]
        diff = [r for r in act if r["league_same_zone"] is False]
        unknown = [r for r in act if r["league_zone"] is None]
        self.assertEqual((a["league_same_zone"],
                          a["league_different_zone"],
                          a["league_unknown"]),
                         (len(same), len(diff), len(unknown)))
        self.assertEqual(len(same) + len(diff) + len(unknown), len(act))

    def test_league_null_semantics_over_all_rows(self):
        for row in all_rows():
            league = (row["league_zone"], row["league_same_zone"],
                      row["league_holdout_hits"],
                      row["league_holdout_share"])
            if row["holdout_sample"] == 0 or row["league_zone"] is None:
                self.assertEqual(league, (None, None, None, None), row)
            else:
                self.assertIsInstance(row["league_same_zone"], bool)
                self.assertEqual(
                    row["league_same_zone"],
                    row["league_zone"] == row["zone"])
                self.assertAlmostEqual(
                    row["league_holdout_share"],
                    row["league_holdout_hits"] / row["holdout_sample"],
                    delta=0.00051)

    def test_cast_weighted_shares_recompute(self):
        act = [r for r in all_rows() if r["action_grade"] == "act"
               and r["league_zone"] is not None]
        subsets = {
            "all_act_with_league": act,
            "same_zone": [r for r in act if r["league_same_zone"]],
            "different_zone": [r for r in act
                               if not r["league_same_zone"]],
        }
        for key, rows in subsets.items():
            got = SUMMARY["act_analysis"][key]
            sample = sum(r["holdout_sample"] for r in rows)
            self.assertEqual(got["tendencies"], len(rows), key)
            self.assertEqual(got["holdout_sample"], sample, key)
            self.assertEqual(got["team_hits"],
                             sum(r["holdout_hits"] for r in rows), key)
            self.assertEqual(got["league_hits"],
                             sum(r["league_holdout_hits"] for r in rows),
                             key)
            if sample:
                self.assertAlmostEqual(
                    got["team_cast_weighted_share"],
                    got["team_hits"] / sample, delta=0.00051, msg=key)
                self.assertAlmostEqual(
                    got["league_cast_weighted_share"],
                    got["league_hits"] / sample, delta=0.00051, msg=key)

    def test_ranked_cases_sorted_and_match_rows(self):
        ranked = SUMMARY["act_analysis"]["ranked_team_specific_cases"]
        scores = [r["score"] for r in ranked]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(
            len(ranked),
            SUMMARY["act_analysis"]["different_zone_team_ahead"])
        for case in ranked:
            row = find_row(case)
            self.assertEqual(row["action_grade"], "act")
            self.assertIs(row["league_same_zone"], False)
            self.assertGreater(case["difference"], 0)
            self.assertAlmostEqual(
                case["score"],
                (row["holdout_hits"] - row["league_holdout_hits"]),
                delta=0.001)
            for field in ("zone", "league_zone", "train_hits",
                          "train_sample", "train_share", "holdout_hits",
                          "holdout_sample", "holdout_share",
                          "league_holdout_hits", "league_holdout_share"):
                self.assertEqual(case[field], row[field], field)


class ActCasesFileTests(unittest.TestCase):
    def test_case_counts_and_selection_criteria(self):
        strong = CASES["strong_cases"]
        counter = CASES["counterexamples"]
        self.assertTrue(5 <= len(strong) <= 8, len(strong))
        self.assertTrue(2 <= len(counter) <= 3, len(counter))
        different = [c for c in strong
                     if c["kind"] == "act_different_zone"]
        no_league = [c for c in strong
                     if c["kind"] == "act_no_league_baseline"]
        self.assertEqual(len(different) + len(no_league), len(strong))
        # The different-zone tier is exhaustive: every such act
        # tendency in the corpus is listed, however few exist.
        self.assertEqual(
            len(different),
            SUMMARY["act_analysis"]["league_different_zone"])
        for case in strong:
            row = find_row(case)
            self.assertEqual(row["action_grade"], "act", case)
            self.assertGreaterEqual(row["holdout_sample"], 20, case)
        for case in different:
            row = find_row(case)
            self.assertIs(row["league_same_zone"], False, case)
            self.assertGreater(row["holdout_share"],
                               row["league_holdout_share"], case)
        for case in no_league:
            row = find_row(case)
            self.assertIsNone(row["league_zone"], case)
            self.assertIsNone(case["difference"], case)
        for case in counter:
            row = find_row(case)
            generic = (row["action_grade"] == "act"
                       and row["league_same_zone"] is True)
            contrast = row["action_grade"] in ("watch", "do-not-act")
            self.assertTrue(generic or contrast, case)

    def test_case_numbers_match_summary_rows(self):
        for case in CASES["strong_cases"] + CASES["counterexamples"]:
            row = find_row(case)
            for field in ("zone", "league_zone", "league_same_zone",
                          "train_hits", "train_sample", "train_share",
                          "holdout_hits", "holdout_sample",
                          "holdout_share", "holdout_ci_low",
                          "holdout_ci_high", "league_holdout_hits",
                          "league_holdout_share"):
                self.assertEqual(case[field], row[field],
                                 f"{case['team']} {field}")
            if row["league_zone"] is not None:
                self.assertAlmostEqual(
                    case["difference"],
                    (row["holdout_hits"] - row["league_holdout_hits"])
                    / row["holdout_sample"], delta=0.00051)
            self.assertTrue(case["coach_action"].strip())
            self.assertTrue(case["caveat"].strip())

    def test_callout_annotation_matches_calibration_map(self):
        sectors = {}
        for map_ in CALLOUTS["maps"]:
            for sector in map_["sectors"]:
                sectors[(map_["map"], sector["sector"])] = sector
        for case in CASES["strong_cases"] + CASES["counterexamples"]:
            callout = case["callout"]
            sector = sectors.get((case["map"], case["zone"]))
            if sector is None:
                # No calibration entry (e.g. Summit): no super-region
                # may be claimed.
                self.assertIsNone(callout["super_region"], case)
                continue
            self.assertEqual(callout["label_confidence"],
                             sector["label_confidence"], case)
            if sector["label_confidence"] == "medium_super_region_only":
                self.assertEqual(
                    callout["super_region"],
                    next(iter(sector["super_region_counts_inside"])),
                    case)
            else:
                # Mixed/empty sectors never get a single label.
                self.assertIsNone(callout["super_region"], case)

    def test_headline_numbers_match_summary(self):
        a = SUMMARY["act_analysis"]
        headline = CASES["act_headline"]
        for field in ("act_total", "league_same_zone",
                      "league_different_zone", "league_unknown"):
            self.assertEqual(headline[field], a[field], field)
        for subset in ("all_act_with_league", "different_zone"):
            for field in ("tendencies", "holdout_sample",
                          "team_cast_weighted_share",
                          "league_cast_weighted_share"):
                self.assertEqual(headline[subset][field],
                                 a[subset][field], f"{subset}.{field}")


if __name__ == "__main__":
    unittest.main()
