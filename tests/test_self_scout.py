import json
import unittest
from pathlib import Path

from tools.self_scout import build, render_md

ROOT = Path(__file__).resolve().parent.parent


def tendency(**over):
    row = {
        "ability": "toxic-screen", "zone": "Sector C3",
        "train_hits": 30, "train_sample": 32, "train_share": 0.938,
        "holdout_hits": 20, "holdout_sample": 22,
        "holdout_share": 0.909, "holdout_ci_low": 0.72,
        "holdout_ci_high": 0.97, "verdict": "held",
        "action_grade": "act", "league_zone": "Sector C3",
        "league_same_zone": True, "league_holdout_hits": 20,
        "league_holdout_share": 0.909,
    }
    row.update(over)
    return row


def corpus_with(team_tendencies):
    return {"slices": [{
        "team": team, "map": "Haven", "series": 8,
        "train_series": 6, "holdout_series": 2,
        "sides": {"attack": tendencies, "defense": []},
    } for team, tendencies in team_tendencies]}


class SelfScoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build()
        cls.teams = {t["team"]: t for t in cls.data["teams"]}

    def test_each_team_separate_and_gate_counts(self):
        self.assertEqual(
            [t["team"] for t in self.data["teams"]],
            ["Cloud9", "G2 Gozen", "Karmine Corp GC",
             "Shopify Rebellion Gold", "FlyQuest Red"])
        self.assertEqual(
            {name: t["items"] for name, t in self.teams.items()},
            {"Cloud9": 5, "G2 Gozen": 3, "Karmine Corp GC": 3,
             "Shopify Rebellion Gold": 3, "FlyQuest Red": 9})
        for t in self.data["teams"]:
            self.assertEqual(t["gate_status"], "pass")
            self.assertGreaterEqual(t["items"], 3)
            # No pooling: every item belongs to its own team.
            for i in t["vulnerabilities"]:
                self.assertEqual(i["team"], t["team"])

    def test_every_item_clears_frozen_gate_with_all_fields(self):
        for t in self.data["teams"]:
            keys = [(i["map"], i["side"], i["zone"])
                    for i in t["vulnerabilities"]]
            self.assertEqual(len(keys), len(set(keys)),
                             "redundant map/side/zone kept")
            for i in t["vulnerabilities"]:
                d = i["denominator"]
                self.assertGreaterEqual(d["train_sample"], 12)
                self.assertGreaterEqual(d["train_ci_low"], 0.50)
                self.assertGreaterEqual(d["train_share"], 0.50)
                self.assertGreaterEqual(d["holdout_sample"], 10)
                self.assertGreaterEqual(d["holdout_share"], 0.50)
                self.assertGreaterEqual(d["total_sample"], 10)
                self.assertTrue(i["evidence"])
                self.assertIsNotNone(
                    i["comparator"]["league_modal_zone"])
                self.assertIn("interpretation", i["comparator"])
                self.assertTrue(i["confidence"])
                self.assertTrue(i["coaching_adjustment"])
                # Matches gate: lower bound only, exact count null.
                mg = i["matches_gate"]
                self.assertIsNone(mg["exact_per_tendency_series"])
                self.assertEqual(mg["lower_bound_distinct_series"], 2)
                self.assertGreater(d["train_hits"], 0)
                self.assertGreater(d["holdout_hits"], 0)

    def test_league_default_not_sold_as_team_specific(self):
        for t in self.data["teams"]:
            cov = t["coverage"]
            self.assertEqual(
                cov["league_default_items"]
                + cov["team_specific_items"], t["items"])
            for i in t["vulnerabilities"]:
                if i["comparator"]["league_same_zone"]:
                    self.assertIn("generic",
                                  i["comparator"]["interpretation"])
                    self.assertEqual(
                        i["comparator"]
                        ["team_minus_league_holdout_share"], 0.0)
        # Only Shopify (1) and FlyQuest Red (2) have team-specific
        # items; Cloud9/G2/Karmine items are all league-default.
        self.assertEqual(
            self.teams["Cloud9"]["coverage"]["team_specific_items"], 0)
        self.assertEqual(
            self.teams["Shopify Rebellion Gold"]["coverage"]
            ["team_specific_items"], 1)
        self.assertEqual(
            self.teams["FlyQuest Red"]["coverage"]
            ["team_specific_items"], 2)

    def test_numbers_trace_to_corpus(self):
        corpus = json.loads(
            (ROOT / "docs" / "grid-corpus-summary.json").read_text())
        source = {}
        for sl in corpus["slices"]:
            for side, rows in sl["sides"].items():
                for r in rows:
                    source[(sl["team"], sl["map"], side,
                            r["ability"], r["zone"])] = r
        for t in self.data["teams"]:
            for i in t["vulnerabilities"]:
                r = source[(i["team"], i["map"], i["side"],
                            i["ability"], i["zone"])]
                d = i["denominator"]
                self.assertEqual(d["train_hits"], r["train_hits"])
                self.assertEqual(d["train_sample"], r["train_sample"])
                self.assertEqual(d["holdout_hits"],
                                 r["holdout_hits"])
                self.assertEqual(d["holdout_sample"],
                                 r["holdout_sample"])

    def test_partial_coverage_is_labelled_not_padded(self):
        # One qualifying tendency plus collapsed/untested filler:
        # the team must stay at 1 item, labelled partial.
        data = build(corpus=corpus_with([("Cloud9", [
            tendency(),
            tendency(ability="turret", zone="Sector B3",
                     holdout_hits=2, holdout_share=0.09,
                     verdict="collapsed", action_grade="do-not-act"),
            tendency(ability="spycam", zone="Sector B3",
                     holdout_hits=0, holdout_sample=0,
                     holdout_share=None, holdout_ci_low=None,
                     verdict="untested", action_grade="no-evidence",
                     league_zone=None, league_same_zone=None,
                     league_holdout_hits=None,
                     league_holdout_share=None),
        ])]), watchcards={})
        cloud9 = data["teams"][0]
        self.assertEqual(cloud9["items"], 1)
        self.assertIn("partial coverage", cloud9["gate_status"])
        for other in data["teams"][1:]:
            self.assertEqual(other["items"], 0)
            self.assertIn("partial coverage", other["gate_status"])

    def test_redundant_zone_suppressed_not_double_counted(self):
        rows = [tendency(),
                tendency(ability="poison-cloud",
                         holdout_ci_low=0.60),
                tendency(ability="turret", zone="Sector B3"),
                tendency(ability="spycam", zone="Sector A2")]
        data = build(corpus=corpus_with([("G2 Gozen", rows)]),
                     watchcards={})
        g2 = data["teams"][1]
        self.assertEqual(g2["coverage"]["qualified_before_dedupe"], 4)
        self.assertEqual(g2["items"], 3)
        self.assertEqual(len(g2["coverage"]["redundant_suppressed"]),
                         1)
        self.assertIn("poison-cloud",
                      g2["coverage"]["redundant_suppressed"][0])

    def test_md_honesty_and_determinism(self):
        md = render_md(self.data)
        self.assertEqual(md, render_md(build()))
        for phrase in ("not a proven exploitable weakness",
                       "descriptive, not predictive",
                       "nothing is pooled", "lower bound",
                       "league-default"):
            self.assertIn(phrase, md)
        for t in self.data["teams"]:
            self.assertIn(t["team"], md)


if __name__ == "__main__":
    unittest.main()
