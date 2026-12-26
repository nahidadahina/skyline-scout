import math
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import feature_model as fm


TARGET = "Team Alpha"
OTHER = "Team Beta"
MAP = "ascent"
SIDE = "attack"
ABILITY = "smoke"
FEATURES = (MAP, SIDE, ABILITY, "early", "unknown", "unknown", "non_pistol")
SLICE = (TARGET, MAP)
N_ZONES = len(fm.ZONES)


def raw_cast(**overrides):
    fields = {
        "team": TARGET,
        "map": "AsCeNt",
        "side": SIDE,
        "ability": ABILITY,
        "zone": "Sector A1",
        "phase": "early",
        "score": "unknown",
        "half": "unknown",
        "pistol": "rest",
    }
    fields.update(overrides)
    return tuple(fields.values())


def cast_key(team=TARGET, map_name=MAP, zone=0, features=FEATURES):
    return (team, map_name, *features[1:], zone)


def distribution(first, second):
    return (first, second) + (0.0,) * (N_ZONES - 2)


def model_stats(probs, zone, weight=1):
    return {
        model: fm.metric_contribution(probs, zone, weight)
        for model in fm.MODELS
    }


def support_histograms():
    support = fm.cell_support({}, {}, FEATURES)
    return {name: Counter() for name in support._fields}


class NormalizeCastTests(unittest.TestCase):
    def test_normalizes_map_feature_order_and_zone(self):
        for zone in fm.ZONES:
            with self.subTest(zone=zone):
                result = fm.normalize_cast(raw_cast(zone=zone))
                self.assertEqual(result, (TARGET, *FEATURES, fm.ZONE_INDEX[zone]))

    def test_post_round_is_excluded(self):
        self.assertIsNone(fm.normalize_cast(raw_cast(phase="post_round")))

    def test_invalid_zone_is_excluded(self):
        self.assertIsNone(fm.normalize_cast(raw_cast(zone="Sector Z9")))

    def test_pistol_collapse(self):
        for label, expected in (
            ("pistol", "pistol"),
            ("post_pistol", "non_pistol"),
            ("rest", "non_pistol"),
            ("unknown", "unknown"),
        ):
            with self.subTest(label=label):
                result = fm.normalize_cast(raw_cast(pistol=label))
                self.assertEqual(result[7], expected)

    def test_unknown_labels_are_preserved(self):
        result = fm.normalize_cast(
            raw_cast(score="unknown", half="unknown", pistol="unknown")
        )
        self.assertIsNotNone(result)
        self.assertEqual(result[5:8], ("unknown", "unknown", "unknown"))

    def test_unexpected_labels_raise(self):
        for field in ("phase", "score", "half", "pistol"):
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    fm.normalize_cast(raw_cast(**{field: "not_a_valid_label"}))


class PredictionTests(unittest.TestCase):
    def assertDistribution(self, probs):
        self.assertEqual(len(probs), N_ZONES)
        self.assertAlmostEqual(sum(probs), 1.0, places=12)
        for probability in probs:
            self.assertTrue(math.isfinite(probability))
            self.assertGreaterEqual(probability, 0.0)
            self.assertLessEqual(probability, 1.0)

    def test_smooth_exact_arithmetic(self):
        prior = distribution(0.75, 0.25)
        counts = [2, 6] + [0] * (N_ZONES - 2)
        result = fm.smooth(counts, prior, 4)
        self.assertAlmostEqual(result[0], 5 / 12)
        self.assertAlmostEqual(result[1], 7 / 12)
        self.assertEqual(list(result[2:]), [0.0] * (N_ZONES - 2))
        self.assertDistribution(result)

    def test_smooth_empty_counts_returns_prior_exactly(self):
        prior = distribution(0.73, 0.27)
        self.assertEqual(fm.smooth([0] * N_ZONES, prior, 30), prior)

    def test_training_cast_accumulates_every_prefix(self):
        counts = {}
        fm.add_training_cast(counts, FEATURES, 0, 3)
        fm.add_training_cast(counts, FEATURES, 0, 5)
        fm.add_training_cast(counts, FEATURES, 1, 2)
        self.assertEqual(set(counts), {FEATURES[:n] for n in fm.LEVEL_LENGTHS})
        for length in fm.LEVEL_LENGTHS:
            with self.subTest(length=length):
                cell = counts[FEATURES[:length]]
                self.assertEqual(cell[0], 8)
                self.assertEqual(cell[1], 2)
                self.assertEqual(sum(cell), 10)

    def test_empty_sources_are_uniform(self):
        unconditional, conditional = fm.predict_source({}, FEATURES)
        self.assertEqual(unconditional, fm.UNIFORM)
        self.assertEqual(conditional, fm.UNIFORM)
        for probs in fm.predict_ladder({}, {}, FEATURES).values():
            self.assertEqual(probs, fm.UNIFORM)

    def test_unseen_ability_backs_off_to_map_side(self):
        counts = {}
        fm.add_training_cast(counts, FEATURES, 2, 90)
        unseen = (*FEATURES[:2], "unseen_ability", *FEATURES[3:])
        expected = fm.smooth(counts[FEATURES[:2]], fm.UNIFORM, fm.SMOOTHING[0])
        unconditional, conditional = fm.predict_source(counts, unseen)
        self.assertEqual(unconditional, expected)
        self.assertEqual(conditional, expected)
        self.assertGreater(conditional[2], fm.UNIFORM[2])

    def test_team_exact_evidence_shrinks_toward_c(self):
        league, team = {}, {}
        fm.add_training_cast(league, FEATURES, 0, 120)
        fm.add_training_cast(team, FEATURES, 1, 30)
        predictions = fm.predict_ladder(league, team, FEATURES)
        self.assertEqual(set(predictions), set(fm.MODELS))
        for model, probs in predictions.items():
            with self.subTest(model=model):
                self.assertDistribution(probs)
        c, e = predictions["c"], predictions["e"]
        self.assertGreater(e[1], c[1])
        self.assertLess(e[1], 1.0)
        self.assertLess(e[0], c[0])
        for zone in range(N_ZONES):
            observed = 30 if zone == 1 else 0
            expected = (observed + fm.ALPHA * c[zone]) / (30 + fm.ALPHA)
            self.assertAlmostEqual(e[zone], expected, places=12)

    def test_empty_team_exact_cell_uses_c_despite_broader_evidence(self):
        league, team = {}, {}
        fm.add_training_cast(league, FEATURES, 0, 100)
        other = (*FEATURES[:-1], "pistol")
        fm.add_training_cast(team, other, 1, 200)
        predictions = fm.predict_ladder(league, team, FEATURES)
        self.assertEqual(predictions["e"], predictions["c"])

    def test_cell_support_distinguishes_ability_and_exact(self):
        league, team = {}, {}
        other = (*FEATURES[:-1], "pistol")
        fm.add_training_cast(league, FEATURES, 0, 12)
        fm.add_training_cast(league, other, 1, 8)
        fm.add_training_cast(team, FEATURES, 2, 10)
        fm.add_training_cast(team, other, 3, 4)
        support = fm.cell_support(league, team, FEATURES)
        self.assertEqual(support.league_ability, 20)
        self.assertEqual(support.team_ability, 14)
        self.assertEqual(support.league_exact, 12)
        self.assertEqual(support.team_exact, 10)
        self.assertAlmostEqual(support.prior_weight, fm.ALPHA / (10 + fm.ALPHA))
        self.assertEqual(fm.cell_support({}, {}, FEATURES).prior_weight, 1.0)


class MetricTests(unittest.TestCase):
    def test_weighted_contribution_and_calibration_bin(self):
        probs = distribution(0.65, 0.35)
        stats = fm.metric_contribution(probs, 1, 4)
        self.assertEqual(len(stats), 34)
        self.assertEqual(stats[0], 4)
        self.assertAlmostEqual(stats[1], -4 * math.log(0.35))
        self.assertEqual(stats[2], 0)
        self.assertAlmostEqual(stats[3], 4 * (0.65**2 + (0.35 - 1)**2))
        for index in range(10):
            offset = 4 + 3 * index
            expected = (4, 0, 2.6) if index == 6 else (0, 0, 0)
            for actual, value in zip(stats[offset:offset + 3], expected):
                self.assertAlmostEqual(actual, value)

    def test_ties_choose_lowest_zone_index(self):
        probs = distribution(0.5, 0.5)
        correct = fm.metric_contribution(probs, 0)
        incorrect = fm.metric_contribution(probs, 1)
        self.assertEqual(correct[2], 1)
        self.assertEqual(incorrect[2], 0)
        self.assertEqual(tuple(correct[19:22]), (1, 1, 0.5))

    def test_perfect_confidence_uses_final_bin(self):
        stats = fm.metric_contribution(distribution(1.0, 0.0), 0)
        self.assertEqual(tuple(stats[-3:]), (1, 1, 1.0))
        self.assertEqual(stats[1], 0.0)
        self.assertEqual(stats[3], 0.0)

    def test_metrics_from_additive_stats(self):
        probs = distribution(0.65, 0.35)
        correct = fm.metric_contribution(probs, 0, 3)
        wrong = fm.metric_contribution(probs, 1)
        total = fm.add_stats(correct, wrong)
        self.assertEqual(total, fm.sum_stats([correct, wrong]))
        metrics = fm.metrics_from_stats(total)
        self.assertAlmostEqual(metrics["log_loss"],
                               -(3 * math.log(0.65) + math.log(0.35)) / 4)
        self.assertAlmostEqual(metrics["top1"], 0.75)
        self.assertAlmostEqual(metrics["brier"], (3 * 2 * 0.35**2 + 2 * 0.65**2) / 4)
        self.assertAlmostEqual(metrics["ece"], abs(0.75 - 0.65))

    def test_ece_weights_absolute_gaps_across_bins(self):
        correct = fm.metric_contribution(distribution(0.65, 0.35), 0, 3)
        wrong = fm.metric_contribution(distribution(0.85, 0.15), 1)
        metrics = fm.metrics_from_stats(fm.add_stats(correct, wrong))
        self.assertAlmostEqual(metrics["ece"], (3 * 0.35 + 0.85) / 4)


class SeriesTests(unittest.TestCase):
    def test_split_series_ceil_and_deduplication(self):
        for n, cut in ((8, 6), (9, 6), (10, 7)):
            with self.subTest(n=n):
                ids = [f"s{i}" for i in reversed(range(n))]
                duplicated = ids[:3] + [ids[0]] + ids[3:] + [ids[-1]]
                train, holdout = fm.split_series(duplicated)
                self.assertEqual(list(train), ids[:cut])
                self.assertEqual(list(holdout), ids[cut:])

    def test_slice_index_eligibility_availability_and_order(self):
        ids = [f"s{i}" for i in range(9)]
        started = {sid: f"2026-01-{9-i:02d}" for i, sid in enumerate(ids)}
        started["s2"] = started["s3"]
        available = set(ids[:8])
        slices = {
            SLICE: ids + ["s1"],
            (OTHER, "bind"): ids[:7] + ["s0", "s8"],
        }
        index = fm.build_slice_index(slices, started, available)
        self.assertEqual(set(index), {SLICE})
        expected = sorted(available, key=lambda sid: (started[sid], sid))
        self.assertEqual(list(index[SLICE]), expected)

    def test_training_excludes_target_from_league_and_filters_map_and_ids(self):
        data = {
            "train": Counter({
                cast_key(zone=0): 11,
                cast_key(team=OTHER, zone=1): 17,
                cast_key(team="Team Gamma", zone=2): 5,
                cast_key(map_name="bind", zone=3): 100,
                cast_key(team=OTHER, map_name="bind", zone=4): 200,
            }),
            "holdout": Counter({cast_key(zone=5): 300}),
        }
        league, team = fm.build_training_counts(data, ["train"], TARGET, MAP)
        for length in fm.LEVEL_LENGTHS:
            key = FEATURES[:length]
            self.assertEqual(sum(league[key]), 22)
            self.assertEqual(league[key][1], 17)
            self.assertEqual(league[key][2], 5)
            self.assertEqual(sum(team[key]), 11)
            self.assertEqual(team[key][0], 11)

    def test_evaluate_slice_same_population_and_holdout_only(self):
        ids = [f"s{i}" for i in range(9)]
        data = {sid: Counter({cast_key(): 5}) for sid in ids}
        data["s6"] = Counter({cast_key(zone=1): 7, cast_key(team=OTHER): 50})
        data["s7"] = Counter({cast_key(zone=2): 3, cast_key(map_name="bind"): 40})
        data["s8"] = Counter({cast_key(team=OTHER): 9})
        results = fm.evaluate_slice(data, SLICE, ids, support_histograms())
        self.assertEqual(set(results), {"s6", "s7"})
        for sid, expected in (("s6", 7), ("s7", 3)):
            self.assertEqual(set(results[sid]), set(fm.MODELS))
            self.assertEqual({stats[0] for stats in results[sid].values()}, {expected})


class AggregationTests(unittest.TestCase):
    def test_cast_weighted_vs_slice_weighted(self):
        probs = distribution(0.8, 0.2)
        holdout = {
            "s1": {SLICE: model_stats(probs, 0, 6)},
            "s2": {SLICE: model_stats(probs, 0, 3),
                   (OTHER, MAP): model_stats(probs, 1, 1)},
        }
        result = fm.aggregate_metrics(holdout)
        for model in fm.MODELS:
            cast = result["cast_weighted"][model]
            sliced = result["slice_weighted"][model]
            self.assertAlmostEqual(cast["top1"], 0.9)
            self.assertAlmostEqual(sliced["top1"], 0.5)
            self.assertAlmostEqual(cast["log_loss"], -(9 * math.log(0.8) + math.log(0.2)) / 10)
            self.assertAlmostEqual(sliced["log_loss"], -(math.log(0.8) + math.log(0.2)) / 2)

    def test_bootstrap_deterministic_and_intervals_cover_estimates(self):
        holdout = {}
        for i in range(12):
            stats = {
                model: fm.metric_contribution(distribution(p, 1 - p), i % 2, 2)
                for model, p in zip(fm.MODELS, (0.55, 0.62, 0.71, 0.78, 0.85))
            }
            holdout[f"s{i}"] = {SLICE: stats}
        first = fm.bootstrap_deltas(holdout, 60, fm.BOOTSTRAP_SEED)
        self.assertEqual(first, fm.bootstrap_deltas(holdout, 60, fm.BOOTSTRAP_SEED))
        for kind in ("cast_weighted", "slice_weighted"):
            self.assertTrue(first[kind])
            for pair, deltas in first[kind].items():
                self.assertTrue(deltas)
                for metric, summary in deltas.items():
                    with self.subTest(kind=kind, pair=pair, metric=metric):
                        low, high = summary["ci95"]
                        estimate = summary["estimate"]
                        self.assertTrue(math.isfinite(estimate))
                        self.assertLessEqual(low, estimate + 1e-10)
                        self.assertLessEqual(estimate, high + 1e-10)

    def test_support_percentiles_are_frequency_weighted(self):
        histograms = support_histograms()
        for name, histogram in histograms.items():
            values = (0.1, 0.5, 0.9) if name == "prior_weight" else (1, 5, 90)
            histogram.update(dict(zip(values, (20, 60, 20))))
        summary = fm.summarize_support(histograms)
        for name in histograms:
            with self.subTest(name=name):
                expected = (0.5, 0.9) if name == "prior_weight" else (5, 90)
                self.assertAlmostEqual(summary[name]["p50"], expected[0])
                self.assertAlmostEqual(summary[name]["p95"], expected[1])


if __name__ == "__main__":
    unittest.main()
