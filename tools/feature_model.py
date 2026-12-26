"""Contextual utility-placement prediction with hierarchical team shrinkage.

Experiment design
-----------------
Compare five frozen-count predictors on chronological team-map holdouts:
(a) league unconditional, (b) team unconditional, (c) league conditional,
(d) team conditional, and (e) hierarchical team conditional.

Parser decision: reuse conditional_deviation.parse_series_cond rather than
implement a second GRID parser. This deliberately changes the proposed score
feature: use the parser's leading/tied/trailing sign buckets, not +/-3 score
margins. The latter cannot be recovered from the aggregated parser output.
Collapse post_pistol and rest into non_pistol, retaining pistol for regulation
rounds 1 and 13. Preserve unknown contextual values as explicit buckets rather
than dropping casts. Retain the parser's phase boundaries, but exclude
post_round casts consistently from training and evaluation because the target
is utility placement during active play, including setup.

Training is restricted to the target slice's training series and map.
"League" means other teams in those series, not the entire corpus.
All smoothing constants and the primary decision rule are fixed in advance.

Only aggregate reports may be written. No event-level or player-level output.
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import random
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import NamedTuple, TypeAlias

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(TOOLS))

import conditional_deviation
import corpus


# Frozen experiment configuration.
DEFAULT_DATA_DIR = ROOT.parent / "grid-starter"
JSON_PATH = ROOT / "docs" / "feature-model.json"
MD_PATH = ROOT / "docs" / "feature-model.md"
MIN_SLICE_SERIES = 8
BOOTSTRAP_REPS = 5_000
BOOTSTRAP_SEED = 20260217
MEANINGFUL_GAIN = 0.01
SMOOTHING = (9.0, 20.0, 30.0, 40.0, 50.0, 60.0)
ALPHA = 30.0
N_BINS = 10

ZONES = tuple(f"Sector {row}{col}" for row in "ABC" for col in range(1, 4))
ZONE_INDEX = {zone: i for i, zone in enumerate(ZONES)}
N_ZONES = len(ZONES)
UNIFORM = (1.0 / N_ZONES,) * N_ZONES
ZERO_COUNTS = (0,) * N_ZONES

SIDES = frozenset(("attack", "defense"))
PHASES = frozenset(("setup", "early", "mid", "late"))
SCORES = frozenset(("leading", "tied", "trailing", "unknown"))
HALVES = frozenset(("first", "second", "overtime", "unknown"))
PISTOL_BUCKETS = {
    "pistol": "pistol",
    "post_pistol": "non_pistol",
    "rest": "non_pistol",
    "unknown": "unknown",
}

MODELS = ("a", "b", "c", "d", "e")
MODEL_NAMES = {
    "a": "League unconditional",
    "b": "Team unconditional",
    "c": "League conditional",
    "d": "Team conditional",
    "e": "Hierarchical team conditional",
}
COMPARISONS = (
    ("e", "c"),
    ("b", "a"),
    ("c", "a"),
    ("d", "c"),
    ("e", "b"),
    ("e", "d"),
)
METRICS = ("log_loss", "top1", "brier", "ece")

Vector: TypeAlias = tuple[float, ...]
Key: TypeAlias = tuple[str, ...]
# Feature order is chosen so every smoothing level is a simple prefix.
# (map, side, ability, phase, half, score, pistol)
Features: TypeAlias = tuple[str, str, str, str, str, str, str]
# (team, map, side, ability, phase, half, score, pistol, zone_index)
CastKey: TypeAlias = tuple[str, str, str, str, str, str, str, str, int]
SeriesCounts: TypeAlias = Counter[CastKey]
Counts: TypeAlias = dict[Key, list[int]]
ReadCounts: TypeAlias = Mapping[Key, Sequence[int]]
Predictions: TypeAlias = dict[str, Vector]
LEVEL_LENGTHS = (2, 3, 4, 5, 6, 7)


def normalize_cast(raw_key: Sequence[str]) -> CastKey | None:
    """Convert a parser utility key to canonical order; None excludes a cast.

    Score is already oriented to the casting team by the source parser.
    Do not infer score margins or round numbers from categorical labels.
    Unexpected contextual labels are errors, not silent population changes.
    """
    team, map_name, side, ability, zone, phase, score, half, pistol = raw_key
    if phase == "post_round":
        return None
    if not team or not map_name or not ability or zone not in ZONE_INDEX:
        return None
    if side not in SIDES:
        return None
    if phase not in PHASES:
        raise ValueError(f"Unexpected phase bucket: {phase!r}")
    if score not in SCORES:
        raise ValueError(f"Unexpected score bucket: {score!r}")
    if half not in HALVES:
        raise ValueError(f"Unexpected half bucket: {half!r}")
    if pistol not in PISTOL_BUCKETS:
        raise ValueError(f"Unexpected pistol bucket: {pistol!r}")
    return (
        team, map_name.lower(), side, ability, phase, half, score,
        PISTOL_BUCKETS[pistol], ZONE_INDEX[zone],
    )


def add_training_cast(
    counts: Counts, features: Features, zone: int, weight: int
) -> None:
    """Accumulate one weighted cell at all six levels of a source hierarchy."""
    if len(features) != 7 or not 0 <= zone < N_ZONES or weight <= 0:
        raise ValueError("Invalid training cell")
    for length in LEVEL_LENGTHS:
        key = features[:length]
        row = counts.get(key)
        if row is None:
            row = [0] * N_ZONES
            counts[key] = row
        row[zone] += weight


def smooth(counts: Sequence[int], prior: Sequence[float], strength: float) -> Vector:
    """Dirichlet-style smoothing; an empty cell returns its prior exactly."""
    if len(counts) != N_ZONES or len(prior) != N_ZONES:
        raise ValueError("Expected nine-zone vectors")
    if not math.isfinite(strength) or strength <= 0:
        raise ValueError("Smoothing strength must be finite and positive")
    total = sum(counts)
    if total == 0:
        return tuple(prior)
    denominator = total + strength
    return tuple(
        (n + strength * p) / denominator for n, p in zip(counts, prior)
    )


def predict_source(counts: ReadCounts, features: Features) -> tuple[Vector, Vector]:
    """Return (unconditional A, conditional C) for one training source."""
    if len(features) != 7:
        raise ValueError("Expected seven conditioning features")
    prior = UNIFORM
    unconditional = UNIFORM
    for length, strength in zip(LEVEL_LENGTHS, SMOOTHING):
        row = counts.get(features[:length], ZERO_COUNTS)
        prior = smooth(row, prior, strength)
        if length == 3:
            unconditional = prior
    return unconditional, prior


def predict_ladder(
    league: ReadCounts, team: ReadCounts, features: Features
) -> Predictions:
    """Predict all five models without modifying training counts.

    The hierarchical model uses only exact-cell team evidence and the league
    conditional prior. It does not reuse the team backoff distribution.
    """
    a, c = predict_source(league, features)
    b, d = predict_source(team, features)
    e = smooth(team.get(features, ZERO_COUNTS), c, ALPHA)
    return {"a": a, "b": b, "c": c, "d": d, "e": e}


class CellSupport(NamedTuple):
    league_ability: int
    team_ability: int
    league_exact: int
    team_exact: int
    prior_weight: float


def cell_support(
    league: ReadCounts, team: ReadCounts, features: Features
) -> CellSupport:
    """Training support and exact league-prior weight for model (e)."""
    base = features[:3]
    team_exact = sum(team.get(features, ZERO_COUNTS))
    return CellSupport(
        sum(league.get(base, ZERO_COUNTS)),
        sum(team.get(base, ZERO_COUNTS)),
        sum(league.get(features, ZERO_COUNTS)),
        team_exact,
        ALPHA / (team_exact + ALPHA),
    )


# Additive sufficient statistics, suitable for grouping by slice and series.
# Layout: n, sum_log_loss, sum_correct, sum_brier, followed by ten triples
# (bin_count, bin_correct, bin_confidence_sum). ECE is finalized only after
# pooling the intended population; averaging per-series ECE would be wrong.
Stats: TypeAlias = tuple[float, ...]
STATS_SIZE = 4 + 3 * N_BINS
ZERO_STATS: Stats = (0.0,) * STATS_SIZE
ModelStats: TypeAlias = dict[str, Stats]


def top_zone(probabilities: Sequence[float]) -> int:
    """Return the lowest zone index among tied maximum probabilities."""
    return max(range(N_ZONES), key=probabilities.__getitem__)


def metric_contribution(
    probabilities: Sequence[float], zone: int, weight: int = 1
) -> Stats:
    """Return additive metrics for a weighted observation without mutation."""
    if len(probabilities) != N_ZONES or not 0 <= zone < N_ZONES:
        raise ValueError("Invalid probability vector or observed zone")
    if weight <= 0:
        raise ValueError("Observation weight must be positive")
    predicted = top_zone(probabilities)
    confidence = probabilities[predicted]
    correct = float(predicted == zone)
    observed = probabilities[zone]
    if not 0.0 < observed <= 1.0 or not 0.0 < confidence <= 1.0:
        raise ValueError("Invalid observed probability or confidence")
    # Sum over classes, not the mean over classes.
    brier = sum(
        (p - float(i == zone)) ** 2 for i, p in enumerate(probabilities)
    )
    result = [0.0] * STATS_SIZE
    result[0] = float(weight)
    result[1] = -weight * math.log(observed)
    result[2] = weight * correct
    result[3] = weight * brier
    bin_index = min(N_BINS - 1, int(confidence * N_BINS))
    offset = 4 + 3 * bin_index
    result[offset] = float(weight)
    result[offset + 1] = weight * correct
    result[offset + 2] = weight * confidence
    return tuple(result)


def add_stats(left: Stats, right: Stats, scale: float = 1.0) -> Stats:
    """Return left + scale * right, including all calibration-bin totals."""
    return tuple(a + scale * b for a, b in zip(left, right, strict=True))


def sum_stats(rows: Iterable[Stats]) -> Stats:
    """Pool sufficient statistics without changing any input rows."""
    totals = [0.0] * STATS_SIZE
    for row in rows:
        for i, value in enumerate(row):
            totals[i] += value
    return tuple(totals)


def empty_model_stats() -> ModelStats:
    return {model: ZERO_STATS for model in MODELS}


def ladder_contribution(
    predictions: Mapping[str, Vector], zone: int, weight: int = 1
) -> ModelStats:
    """Evaluate every model on exactly the same weighted observation."""
    return {
        model: metric_contribution(predictions[model], zone, weight)
        for model in MODELS
    }


def add_model_stats(
    left: ModelStats, right: ModelStats, scale: float = 1.0
) -> ModelStats:
    return {
        model: add_stats(left[model], right[model], scale)
        for model in MODELS
    }


def metrics_from_stats(stats: Stats) -> dict[str, float]:
    """Finalize pooled metrics; top1 and ECE are fractions, not percentages."""
    n = stats[0]
    if n <= 0:
        raise ValueError("Cannot compute metrics for an empty population")
    calibration_error = sum(
        abs(stats[i + 1] - stats[i + 2])
        for i in range(4, STATS_SIZE, 3)
    )
    return {
        "log_loss": stats[1] / n,
        "top1": stats[2] / n,
        "brier": stats[3] / n,
        "ece": calibration_error / n,
    }


SliceKey: TypeAlias = tuple[str, str]
SeriesIndex: TypeAlias = dict[SliceKey, list[str]]
CorpusCounts: TypeAlias = dict[str, SeriesCounts]
Holdout: TypeAlias = dict[str, dict[SliceKey, ModelStats]]
SupportHist: TypeAlias = dict[str, Counter]


def _parse_one(job: tuple[Path, str]) -> tuple[str, SeriesCounts, Counter]:
    data_dir, sid = job
    parsed = conditional_deviation.parse_series_cond(data_dir, sid)
    if parsed["series"] != sid:
        raise ValueError(f"Series ID mismatch for {sid}")
    counts = Counter()
    audit = Counter()
    for raw, weight in parsed["util"].items():
        if not isinstance(weight, int) or weight <= 0:
            raise ValueError("Invalid parser multiplicity")
        key = normalize_cast(raw)
        if key is None:
            audit["post_round" if raw[5] == "post_round" else "invalid"] += weight
        else:
            counts[key] += weight
            audit["valid"] += weight
    return sid, counts, audit


def parse_corpus(
    data_dir: Path, series_ids: Iterable[str], workers: int = 4
) -> tuple[CorpusCounts, Counter]:
    """Read each selected archive exactly once; propagate parser failures."""
    if workers < 1:
        raise ValueError("workers must be positive")
    jobs = [(data_dir, sid) for sid in dict.fromkeys(series_ids)]
    result = {}
    audit = Counter(valid=0, post_round=0, invalid=0)
    if not jobs:
        return result, audit
    with mp.Pool(min(workers, len(jobs))) as pool:
        for i, (sid, counts, totals) in enumerate(
            pool.imap_unordered(_parse_one, jobs, chunksize=1), 1
        ):
            result[sid] = counts
            audit.update(totals)
            if i % 50 == 0 or i == len(jobs):
                print(f"Parsed {i}/{len(jobs)} series", file=sys.stderr, flush=True)
    return result, audit


def build_slice_index(
    slices: Mapping[SliceKey, Sequence[str]], series_started: Mapping,
    available: Iterable[str],
) -> SeriesIndex:
    """Eligibility uses distinct available metadata series, not cast support."""
    present = set(available) & set(series_started)
    grouped = defaultdict(set)
    for (team, map_name), ids in slices.items():
        grouped[team, map_name.lower()].update(present.intersection(ids))
    return {
        key: sorted(ids, key=lambda sid: (series_started[sid], sid))
        for key, ids in sorted(grouped.items())
        if len(ids) >= MIN_SLICE_SERIES
    }


def split_series(series_ids: Sequence[str]) -> tuple[list[str], list[str]]:
    ids = list(dict.fromkeys(series_ids))
    cut = (2 * len(ids) + 2) // 3
    return ids[:cut], ids[cut:]


def build_training_counts(
    data: CorpusCounts, train_ids: Sequence[str], target: str, map_name: str
) -> tuple[Counts, Counts]:
    league, team = {}, {}
    for sid in train_ids:
        for key, weight in data[sid].items():
            if key[1] == map_name:
                source = team if key[0] == target else league
                add_training_cast(source, key[1:8], key[8], weight)
    return league, team


def evaluate_slice(
    data: CorpusCounts, slice_key: SliceKey, series_ids: Sequence[str],
    support: SupportHist,
) -> dict[str, ModelStats]:
    target, map_name = slice_key
    train, test = split_series(series_ids)
    league, team = build_training_counts(data, train, target, map_name)
    cache = {}
    result = {}
    for sid in test:
        totals = empty_model_stats()
        for key, weight in data[sid].items():
            if key[:2] != slice_key:
                continue
            features = key[1:8]
            if features not in cache:
                cache[features] = (
                    predict_ladder(league, team, features),
                    cell_support(league, team, features),
                )
            predictions, cell = cache[features]
            for name, value in zip(CellSupport._fields, cell):
                support.setdefault(name, Counter())[value] += weight
            totals = add_model_stats(
                totals, ladder_contribution(predictions, key[8], weight)
            )
        if totals["a"][0]:
            result[sid] = totals
    return result


def summarize_support(histograms: SupportHist) -> dict:
    result = {}
    for name, hist in histograms.items():
        n = sum(hist.values())
        ordered = sorted(hist.items())
        summary = {"mean": sum(x * w for x, w in ordered) / n,
                   "zero_fraction": hist[0] / n}
        for pct in (5, 25, 50, 75, 95):
            cumulative = 0
            for value, weight in ordered:
                cumulative += weight
                if cumulative >= math.ceil(n * pct / 100):
                    summary[f"p{pct}"] = value
                    break
        if name == "prior_weight":
            summary["full_prior_fraction"] = hist[1.0] / n
        result[name] = summary
    return result


def aggregate_metrics(holdout: Holdout) -> dict:
    """Pool calibration bins globally for casts and separately within slices."""
    by_slice = {}
    for rows in holdout.values():
        for key, row in rows.items():
            if key not in by_slice:
                by_slice[key] = row
            else:
                by_slice[key] = add_model_stats(by_slice[key], row)
    if not by_slice:
        raise ValueError("No evaluable holdout casts")
    cast, equal = {}, {}
    for model in MODELS:
        rows = [row[model] for row in by_slice.values()]
        cast[model] = metrics_from_stats(sum_stats(rows))
        individual = [metrics_from_stats(row) for row in rows]
        equal[model] = {
            metric: math.fsum(x[metric] for x in individual) / len(individual)
            for metric in METRICS
        }
    return {"cast_weighted": cast, "slice_weighted": equal}


def _percentile(values: Sequence[float], q: float) -> float:
    position = (len(values) - 1) * q
    lo = int(position)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (position - lo) * (values[hi] - values[lo])


def _paired_values(left: Sequence[float], right: Sequence[float]) -> tuple:
    # Positive gain favors the first model; raw differences are first minus second.
    return (left[0] - right[0], 100 * (left[1] - right[1]),
            left[2] - right[2], left[3] - right[3],
            100 * (right[0] - left[0]) / right[0])


DELTA_NAMES = ("log_loss", "top1_pp", "brier", "ece", "relative_gain_pct")


def bootstrap_deltas(
    holdout: Holdout, reps: int = BOOTSTRAP_REPS, seed: int = BOOTSTRAP_SEED
) -> dict:
    """Global paired cluster bootstrap, conditional on the frozen training fits."""
    if not holdout or reps < 1:
        raise ValueError("Bootstrap requires holdout series and positive reps")
    point = aggregate_metrics(holdout)
    rng = random.Random(seed)
    # Compress each calibration triple to its signed correct-confidence residual.
    # Store sparse additive entries to avoid carrying 170 values per slice row.
    width = 3 + N_BINS
    size = 1 + len(MODELS) * width
    clusters = []
    for sid in sorted(holdout):
        cluster = []
        for key, row in sorted(holdout[sid].items()):
            flat = [row["a"][0]]
            for model in MODELS:
                s = row[model]
                flat.extend(s[1:4])
                flat.extend(s[i + 1] - s[i + 2] for i in range(4, STATS_SIZE, 3))
            cluster.append((key, [(i, v) for i, v in enumerate(flat) if v]))
        clusters.append(cluster)

    def finalize(row):
        n = row[0]
        return [
            (row[i] / n, row[i + 1] / n, row[i + 2] / n,
             sum(map(abs, row[i + 3:i + width])) / n)
            for i in range(1, size, width)
        ]

    pairs = [(MODELS.index(a), MODELS.index(b)) for a, b in COMPARISONS]
    samples = {kind: [[[] for _ in DELTA_NAMES] for _ in pairs] for kind in point}
    count = len(clusters)
    for _ in range(reps):
        multiplicities = Counter(rng.randrange(count) for _ in range(count))
        pooled = [0.0] * size
        slices = {}
        for index, mult in multiplicities.items():
            for key, entries in clusters[index]:
                if key not in slices:
                    slices[key] = [0.0] * size
                dest = slices[key]
                for i, value in entries:
                    increment = mult * value
                    dest[i] += increment
                    pooled[i] += increment
        sums = [[0.0] * len(METRICS) for _ in MODELS]
        for row in slices.values():
            for acc, values in zip(sums, finalize(row)):
                for j, value in enumerate(values):
                    acc[j] += value
        equal = [[v / len(slices) for v in acc] for acc in sums]
        for kind, scores in (("cast_weighted", finalize(pooled)), ("slice_weighted", equal)):
            for store, (a, b) in zip(samples[kind], pairs):
                for dest, value in zip(store, _paired_values(scores[a], scores[b])):
                    dest.append(value)

    result = {}
    for kind, scores in point.items():
        result[kind] = {}
        for (a, b), store in zip(COMPARISONS, samples[kind]):
            estimate = _paired_values(
                [scores[a][m] for m in METRICS], [scores[b][m] for m in METRICS]
            )
            comparison = {}
            for name, value, draws in zip(DELTA_NAMES, estimate, store):
                draws.sort()
                comparison[name] = {
                    "estimate": value,
                    "ci95": [_percentile(draws, q) for q in (0.025, 0.975)],
                }
            result[kind][f"{a}_vs_{b}"] = comparison
    return result


METHODS = (
    "Eligible team-map slices have at least eight distinct available series. "
    "Sort by start time then series ID; train on the first ceil(2n/3), freeze "
    "counts, and evaluate every valid target-team holdout cast without support filtering.",
    "League means other teams on the same map in those exact training series, "
    "an opponent-conditioned sample rather than a representative league.",
    "Reuse parser phases including setup; exclude post_round in both populations. "
    "Use casting-team leading/tied/trailing sign rather than proposed +/-3 margins. "
    "Collapse post_pistol/rest to non_pistol; pistol is regulation rounds 1 and 13. "
    "Retain unknown contextual buckets. Parser labels are reused, not independently reconstructed.",
    "Smooth from uniform through map/side, ability, phase, half, score, pistol "
    "with strengths 9, 20, 30, 40, 50, 60. Model e uses exact team counts "
    "with 30 equivalent casts from c. Empty cells return their prior.",
    "Primary: cast-weighted natural log-loss. Top-1 ties use lowest zone ID. "
    "Brier sums nine squared errors. ECE uses ten equal-width top-confidence bins. "
    "Equal-slice results average finalized within-slice metrics.",
    "Paired percentile bootstrap: 5,000 replicates, each resampling holdout "
    "series with replacement, seed 20260217. Shared series retain all slice rows. "
    "Equal-slice replicates average represented slices only, which can shift slice "
    "weighting within replicates. Frozen-fit intervals do not capture training "
    "uncertainty or all dependence from shared training histories.",
    "Primary rule: e versus c relative log-loss gain >=1% and its 95% CI above zero. "
    "Other comparisons are secondary and exploratory, with unadjusted intervals. "
    "Previous exploration limits confirmatory claims.",
)


def write_report(report: dict) -> None:
    lines = ["# Feature model", "", report["conclusion"], "",
             "## Population", ""]
    for name, value in report["population"].items():
        lines.append(f"- {name.replace('_', ' ')}: {value:,}")
    for kind, scores in report["metrics"].items():
        lines.extend(["", f"## {kind.replace('_', ' ').title()}", "",
                      "| Model | Log-loss | Top-1 | Brier | ECE |",
                      "|---|---:|---:|---:|---:|"])
        for model, row in scores.items():
            lines.append(f"| ({model}) {MODEL_NAMES[model]} | {row['log_loss']:.6f} "
                         f"| {row['top1']:.3%} | {row['brier']:.6f} | {row['ece']:.3%} |")
        lines.extend(["", "First minus second for absolute deltas; positive relative "
                      "gain favors first. Brackets show paired 95% CIs.", "",
                      "| Pair | Δ log-loss | Δ top-1 (pp) | Δ Brier | Δ ECE (fraction) | Gain (%) |",
                      "|---|---:|---:|---:|---:|---:|"])
        for pair, values in report["comparisons"][kind].items():
            cells = []
            for name in DELTA_NAMES:
                item = values[name]
                lo, hi = item["ci95"]
                cells.append(f"{item['estimate']:.5f} [{lo:.5f}, {hi:.5f}]")
            lines.append(f"| {pair.replace('_', ' ')} | " + " | ".join(cells) + " |")
    lines.extend(["", "## Cast-weighted training support", "",
                  f"One observation per evaluated holdout cast "
                  f"(N={report['population']['holdout_casts']:,}).", "",
                  "| Quantity | Mean | Zero fraction | P5 | P25 | P50 | P75 | P95 |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for name, row in report["support"].items():
        fields = ("mean", "zero_fraction", "p5", "p25", "p50", "p75", "p95")
        lines.append(f"| {name} | " + " | ".join(f"{row[k]:.4f}" for k in fields) + " |")
    full = report["support"]["prior_weight"]["full_prior_fraction"]
    lines.extend(["", f"Model e uses the league prior alone for {full:.2%} of casts.",
                  "", "## Methods and deviations", "", *(f"- {s}" for s in METHODS)])
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.workers < 1 or (args.limit is not None and args.limit < 1):
        parser.error("--workers and --limit must be positive")
    slices, _, started = corpus.load_meta(args.data_dir)
    ids = sorted((sid for sid in started if
                  (args.data_dir / "val" / f"events_{sid}_grid.jsonl.zst").exists()),
                 key=lambda sid: (started[sid], sid))
    data, audit = parse_corpus(args.data_dir, ids[:args.limit], args.workers)
    index = build_slice_index(slices, started, data)
    holdout, support = defaultdict(dict), {}
    evaluated = 0
    for key, series in index.items():
        rows = evaluate_slice(data, key, series, support)
        evaluated += bool(rows)
        for sid, row in rows.items():
            holdout[sid][key] = row
    population = dict(parsed_series=len(data), eligible_slices=len(index),
                      holdout_slices=evaluated, holdout_series=len(holdout),
                      holdout_casts=sum(support.get("team_exact", {}).values()),
                      valid_corpus_casts=audit["valid"], excluded_post_round=audit["post_round"],
                      excluded_invalid=audit["invalid"])
    print(json.dumps(population), flush=True)
    if not holdout:
        print("No evaluable holdout casts; no reports written.", file=sys.stderr)
        return 0 if args.limit is not None else 1
    metrics = aggregate_metrics(holdout)
    comparisons = bootstrap_deltas(holdout)
    gain = comparisons["cast_weighted"]["e_vs_c"]["relative_gain_pct"]
    lo, hi = gain["ci95"]
    passed = gain["estimate"] >= 100 * MEANINGFUL_GAIN and lo > 0
    conclusion = (f"Hierarchical versus league conditional: {gain['estimate']:.3f}% "
                  f"relative log-loss gain (95% paired frozen-fit series-bootstrap "
                  f"CI [{lo:.3f}%, {hi:.3f}%]). ")
    conclusion += ("Stated numerical criterion met: personalization gain versus "
                   "league conditional demonstrated under this protocol."
                   if passed else "Stated numerical criterion not met; meaningful "
                   "personalization gain not established, which does not prove "
                   "absence of team signal.")
    d_cast = metrics["cast_weighted"]["d"]["log_loss"]
    e_cast = metrics["cast_weighted"]["e"]["log_loss"]
    d_slice = metrics["slice_weighted"]["d"]["log_loss"]
    e_slice = metrics["slice_weighted"]["e"]["log_loss"]
    if d_cast < e_cast and d_slice < e_slice:
        conclusion += (f" Team conditional (d) nevertheless achieved lower log-loss "
                       f"than hierarchical (e) under both weightings (cast "
                       f"{d_cast:.6f} vs {e_cast:.6f}; slice {d_slice:.6f} vs "
                       f"{e_slice:.6f}), so hierarchical superiority over "
                       f"team-only conditioning is not demonstrated.")
    print(conclusion)
    if args.limit is None:
        write_report(dict(population=population, metrics=metrics, comparisons=comparisons,
                          support=summarize_support(support), meaningful_gain=passed,
                          conclusion=conclusion, methods=METHODS, models=MODEL_NAMES,
                          bootstrap_reps=BOOTSTRAP_REPS, bootstrap_seed=BOOTSTRAP_SEED))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
