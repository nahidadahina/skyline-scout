import json
import math
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import feature_model as fm
import feature_model_v2 as v2


TARGET = "Team Alpha"
OTHER = "Team Beta"
MAP = "ascent"
BASE = (MAP, "attack", "smoke", "early", "first", "tied", "non_pistol")


def raw_cast(**overrides):
    fields = {
        "team": TARGET, "map": "AsCeNt", "side": "attack",
        "ability": "smoke", "zone": "Sector A1", "phase": "early",
        "score": "tied", "half": "first", "pistol": "rest",
        "economy": "even", "prev": "won", "player": "p1",
    }
    fields.update(overrides)
    return tuple(fields.values())


def cast_key(team=TARGET, zone=0, economy="even", prev="won",
             player="p1", base=BASE):
    return (team, *base, economy, prev, player, zone)


class BucketTests(unittest.TestCase):
    def test_economy_bucket_boundaries(self):
        cases = [
            (-20000, "big_deficit"), (-15001, "big_deficit"),
            (-15000, "deficit"), (-5001, "deficit"),
            (-5000, "even"), (0, "even"), (5000, "even"),
            (5001, "advantage"), (15000, "advantage"),
            (15001, "big_advantage"),
            (None, "unknown"), (float("nan"), "unknown"),
            ("rich", "unknown"),
        ]
        for diff, expected in cases:
            with self.subTest(diff=diff):
                self.assertEqual(v2.economy_bucket(diff), expected)

    def test_economy_bucket_symmetric(self):
        mirror = {"big_deficit": "big_advantage",
                  "deficit": "advantage", "even": "even",
                  "advantage": "deficit",
                  "big_advantage": "big_deficit"}
        for diff in range(-30000, 30001, 137):
            self.assertEqual(mirror[v2.economy_bucket(diff)],
                             v2.economy_bucket(-diff))

    def test_prev_bucket(self):
        self.assertEqual(v2.prev_bucket(1, None, TARGET), "first")
        self.assertEqual(v2.prev_bucket(1, TARGET, TARGET), "first")
        self.assertEqual(v2.prev_bucket(2, TARGET, TARGET), "won")
        self.assertEqual(v2.prev_bucket(13, OTHER, TARGET), "lost")
        self.assertEqual(v2.prev_bucket(25, TARGET, TARGET), "won")
        self.assertEqual(v2.prev_bucket(2, None, TARGET), "unknown")
        self.assertEqual(v2.prev_bucket(0, TARGET, TARGET), "unknown")
        self.assertEqual(v2.prev_bucket(None, TARGET, TARGET), "unknown")


class TruncateEnvelopeTests(unittest.TestCase):
    EVENT = (b'{"id":"e1","includesFullState":false,'
             b'"type":"team-won-round","actor":{"id":"t1"},'
             b'"seriesStateDelta":{"big":1},"seriesState":{"big":2}}')

    def test_truncates_single_event_snapshot(self):
        line = (b'{"occurredAt":"2026-01-01T00:00:00Z","events":['
                + self.EVENT + b"]}\n")
        envelope = v2.truncate_envelope(line)
        self.assertEqual(envelope["events"][0]["type"], "team-won-round")
        self.assertNotIn("seriesState", envelope["events"][0])

    def test_multi_event_falls_back(self):
        line = (b'{"occurredAt":"2026-01-01T00:00:00Z","events":['
                + self.EVENT + b"," + self.EVENT + b"]}\n")
        self.assertIsNone(v2.truncate_envelope(line))

    def test_no_marker_falls_back(self):
        self.assertIsNone(v2.truncate_envelope(b'{"events":[]}\n'))

    def test_ability_without_target_falls_back(self):
        event = self.EVENT.replace(b"team-won-round",
                                   b"player-used-ability")
        line = (b'{"occurredAt":"2026-01-01T00:00:00Z","events":['
                + event + b"]}\n")
        self.assertIsNone(v2.truncate_envelope(line))


class NormalizeTests(unittest.TestCase):
    def test_normalizes_and_collapses_pistol(self):
        result = v2.normalize_cast_v2(raw_cast())
        self.assertEqual(result, (TARGET, *BASE, "even", "won", "p1", 0))
        result = v2.normalize_cast_v2(raw_cast(pistol="post_pistol"))
        self.assertEqual(result[7], "non_pistol")

    def test_post_round_and_invalid_zone_excluded(self):
        self.assertIsNone(v2.normalize_cast_v2(raw_cast(phase="post_round")))
        self.assertIsNone(v2.normalize_cast_v2(raw_cast(zone="Sector Z9")))

    def test_unknown_buckets_preserved(self):
        result = v2.normalize_cast_v2(
            raw_cast(economy="unknown", prev="unknown", player=""))
        self.assertEqual(result[8:11], ("unknown", "unknown", "unknown"))

    def test_unexpected_labels_raise(self):
        for field in ("economy", "prev", "phase", "score", "half",
                      "pistol"):
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    v2.normalize_cast_v2(raw_cast(**{field: "bogus"}))


class PredictionTests(unittest.TestCase):
    def counts(self, team_counter, league_counter):
        data = {"train": Counter()}
        for key, weight in team_counter.items():
            data["train"][key] += weight
        for key, weight in league_counter.items():
            data["train"][key] += weight
        counts, team_players, league_players = v2.build_training(
            data, ["train"], TARGET, MAP)
        return counts, team_players, league_players

    def test_unseen_player_backs_off_to_base(self):
        counts, _, _ = self.counts(
            Counter({cast_key(zone=0): 50}),
            Counter({cast_key(team=OTHER, zone=1, player="p9"): 80}))
        preds, support = v2.predict_all(
            counts, cast_key(player="unseen-player"))
        # League never saw this player: c_player is exactly c.
        self.assertEqual(preds["c_player"], preds["c"])
        # Team exact player cell empty: d_player is exactly d, and
        # e_player is exactly c_player.
        self.assertEqual(preds["d_player"], preds["d"])
        self.assertEqual(preds["e_player"], preds["c_player"])
        self.assertEqual(support["player_team_exact"], 0)
        self.assertEqual(support["player_league_exact"], 0)

    def test_feature_cell_shrinkage_arithmetic(self):
        counts, _, _ = self.counts(
            Counter({cast_key(zone=0): 70,
                     cast_key(zone=1, economy="deficit"): 30}),
            Counter({cast_key(team=OTHER, zone=2): 90}))
        preds, support = v2.predict_all(counts, cast_key(zone=0))
        self.assertEqual(support["economy_team_exact"], 70)
        self.assertEqual(support["economy_league_exact"], 90)
        for zone in range(fm.N_ZONES):
            team_n = 70 if zone == 0 else 0
            league_n = 90 if zone == 2 else 0
            expected_c = (league_n + 70 * preds["c"][zone]) / 160
            expected_d = (team_n + 70 * preds["d"][zone]) / 140
            expected_e = (team_n + fm.ALPHA * preds["c_economy"][zone]) \
                / (70 + fm.ALPHA)
            self.assertAlmostEqual(preds["c_economy"][zone], expected_c)
            self.assertAlmostEqual(preds["d_economy"][zone], expected_d)
            self.assertAlmostEqual(preds["e_economy"][zone], expected_e)
        for probs in preds.values():
            self.assertAlmostEqual(sum(probs), 1.0, places=12)

    def test_sensitivity_strengths_bracket_primary(self):
        counts, _, _ = self.counts(
            Counter({cast_key(zone=0): 40}),
            Counter({cast_key(team=OTHER, zone=1): 40}))
        preds, _ = v2.predict_all(counts, cast_key(zone=0))
        # Weaker smoothing (35) trusts the team cell more than 140.
        self.assertGreater(preds["d_economy_s35"][0],
                           preds["d_economy"][0])
        self.assertGreater(preds["d_economy"][0],
                           preds["d_economy_s140"][0])
        self.assertGreater(preds["e_economy_a15"][0],
                           preds["e_economy_a60"][0])

    def test_player_sets_split_by_team(self):
        _, team_players, league_players = self.counts(
            Counter({cast_key(player="p1"): 3}),
            Counter({cast_key(team=OTHER, player="p2"): 4,
                     cast_key(team=OTHER, player="p1"): 1}))
        self.assertEqual(team_players, {"p1"})
        self.assertEqual(league_players, {"p1", "p2"})

    def test_training_filters_map(self):
        other_map = (TARGET, "bind", *BASE[1:], "even", "won", "p1", 0)
        counts, team_players, _ = self.counts(
            Counter({cast_key(zone=0): 5, other_map: 100}),
            Counter())
        self.assertEqual(sum(counts["base"][1][BASE]), 5)
        self.assertEqual(team_players, {"p1"})


class EvaluationTests(unittest.TestCase):
    def synthetic_holdout(self):
        ids = [f"s{i}" for i in range(9)]
        data = {sid: Counter({cast_key(zone=0): 20,
                              cast_key(team=OTHER, zone=1,
                                       player="p2"): 20})
                for sid in ids}
        acc = v2.Accumulators()
        rows = v2.evaluate_slice(data, (TARGET, MAP), ids, acc)
        holdout = {sid: {(TARGET, MAP): row} for sid, row in rows.items()}
        return holdout, acc

    def test_evaluate_slice_population_and_subgroups(self):
        holdout, acc = self.synthetic_holdout()
        # ceil(2*9/3)=6 train, 3 holdout series x 20 target casts.
        self.assertEqual(acc.holdout_casts, 60)
        self.assertEqual(len(holdout), 3)
        subgroups = v2.finalize_subgroups(acc)
        self.assertEqual(subgroups["economy"]["even"]["holdout_casts"], 60)
        self.assertEqual(
            subgroups["player"]["seen_team"]["holdout_casts"], 60)
        self.assertEqual(acc.player_seen_league, 0)
        metrics = v2.aggregate_metrics(holdout)
        for model in v2.ALL_MODELS:
            self.assertTrue(math.isfinite(
                metrics["cast_weighted"][model]["log_loss"]))

    def test_bootstrap_deterministic_and_holm(self):
        holdout, _ = self.synthetic_holdout()
        metrics = v2.aggregate_metrics(holdout)
        first = v2.bootstrap_comparisons(holdout, metrics, reps=80)
        second = v2.bootstrap_comparisons(holdout, metrics, reps=80)
        self.assertEqual(first, second)
        for feature in v2.FEATURES:
            entry = first[f"d_{feature}_vs_d"]
            self.assertIn("holm_p", entry)
            self.assertGreaterEqual(entry["holm_p"],
                                    entry["p_gain_le_zero"] - 1e-12)
            gain = entry["cast_weighted"]["relative_gain_pct"]
            self.assertLessEqual(gain["ci95"][0], gain["estimate"] + 1e-9)
            self.assertLessEqual(gain["estimate"], gain["ci95"][1] + 1e-9)

    def test_holm_adjust_known_values(self):
        adjusted = v2.holm_adjust({"a": 0.01, "b": 0.04, "c": 0.03})
        self.assertAlmostEqual(adjusted["a"], 0.03)
        self.assertAlmostEqual(adjusted["c"], 0.06)
        self.assertAlmostEqual(adjusted["b"], 0.06)
        self.assertEqual(v2.holm_adjust({"x": 0.9}), {"x": 0.9})


class ConclusionTests(unittest.TestCase):
    def test_all_negative_adds_interpretation(self):
        verdicts = {f: {"relative_gain_pct": -0.1, "gain_ci95": [-0.2, 0.0],
                        "holm_p": 1.0, "label": "not supported (no gain)"}
                    for f in v2.FEATURES}
        text = v2.build_conclusion(verdicts)
        self.assertIn("Interpretation:", text)
        verdicts["economy"]["relative_gain_pct"] = 0.2
        self.assertNotIn("Interpretation:", v2.build_conclusion(verdicts))


class ReportTests(unittest.TestCase):
    def test_write_report_round_trip_no_player_ids(self):
        holdout, acc = EvaluationTests().synthetic_holdout()
        metrics = v2.aggregate_metrics(holdout)
        comparisons = v2.bootstrap_comparisons(holdout, metrics, reps=40)
        report = dict(
            population={"parsed_series": 9, "holdout_casts": 60},
            metrics=metrics, comparisons=comparisons,
            verdicts=v2.feature_verdicts(comparisons),
            subgroups=v2.finalize_subgroups(acc),
            support=fm.summarize_support(dict(acc.support)),
            player_seen_league_fraction=0.0,
            base_replication={"c": 0.0, "d": 0.0, "e": 0.0},
            gpt_review=v2.GPT_REVIEW, conclusion="synthetic",
        )
        with tempfile.TemporaryDirectory() as tmp:
            json_path = Path(tmp) / "r.json"
            md_path = Path(tmp) / "r.md"
            v2.write_report(report, json_path, md_path)
            loaded = json.loads(json_path.read_text())
            text = md_path.read_text()
        self.assertEqual(set(loaded["verdicts"]), set(v2.FEATURES))
        self.assertIn("Verdicts", text)
        self.assertNotIn('"p1"', json.dumps(loaded))


if __name__ == "__main__":
    unittest.main()
