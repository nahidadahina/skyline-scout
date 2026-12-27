#!/usr/bin/env python3
"""Aim-direction spike: does cast position+view predict a target super-region?

PRE-DECLARED DESIGN (frozen before any aggregate result was computed;
no parameter below may be tuned to rescue the gate):

- Label ("target super-region"): for each utility cast, take the
  supplement's interpolated cast position and view vector, project the
  horizontal aim direction a fixed 2,000 game units from the cast
  position (pitch ignored: the super-region is 2-D), normalise with the
  map bounds, clamp to the 0-100 plane, and take the neutral 3x3 sector
  (Sector A1..C3, same grid as analysis.zones_for). This is an
  aim-projected target sector, NOT a claimed landing location: GRID
  provides no landing locations.
- Aim model: P(target sector | side, ability) estimated from the
  slice's training casts (their position+view define their labels).
- Baseline ("cast-sector"): P(cast sector | side, ability) estimated
  from the same training casts, used unchanged to predict the holdout
  target sector. Identical conditioning keys and smoothing; the only
  difference is view-derived target vs cast location, so the comparison
  isolates what aim direction adds. The holdout cast's own view is the
  label source and is never used as a feature (that would be leakage:
  the label is a deterministic function of it).
- Smoothing (both models, mirroring tools/feature_model.py strengths):
  side-level distribution smoothed toward uniform with strength 9,
  then (side, ability) counts smoothed toward the side distribution
  with strength 20. Empty cells return their prior.
- Sample: every team x map slice with >= 8 locally present series
  (meta/games.csv, valid VAL, started_at order). Chronological holdout
  per slice: first ceil(2n/3) series train, rest holdout, exactly as
  tools/corpus.py / tools/feature_model.py. Only series in eligible
  slices are parsed. A cast enters only if its supplement row is
  quality="ok", in_grid, with interpolated position+view, the event
  state has a player name and attacker/defender side, map bounds are
  known, and the horizontal view norm is >= 0.10 (near-vertical views
  have no meaningful horizontal aim). All round phases are included
  (setup lineups are aim-relevant), as in tools/corpus.py.
- Primary metrics: cast-weighted holdout natural log-loss and top-1
  (ties -> lowest sector index), pooled over eligible slices; each
  holdout cast is scored once, under its own team's slice. Slice-
  weighted means and a paired holdout-series cluster bootstrap
  (2,000 reps, seed 20261227, frozen training fits) are secondary.
- FROZEN GATE: SHIP iff cast-weighted log-loss improves relatively by
  >= 5% versus baseline OR top-1 improves by >= 5 percentage points.
  Otherwise NO-SHIP. No re-parameterisation after seeing results.

Licence: raw GRID data lives outside this repo (../grid-starter);
only aggregate statistics are written (docs/aim-spike.json/.md).
No event-level or player-level output.

Usage:
    python3 tools/aim_spike.py [--data-dir ../grid-starter] [--workers 4]
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(TOOLS))

import corpus  # noqa: E402
from grid_adapter import SIDE_MAP, normalise, stream_zst  # noqa: E402

# Frozen constants (see pre-declared design above).
PROJECTION_DISTANCE = 2000.0  # game units, horizontal
MIN_VIEW_HORIZONTAL_NORM = 0.10
MIN_SLICE_SERIES = 8
SIDE_SMOOTHING = 9.0
ABILITY_SMOOTHING = 20.0
GATE_LOG_LOSS_RELATIVE = 0.05
GATE_TOP1_PP = 0.05
BOOTSTRAP_REPS = 2000
BOOTSTRAP_SEED = 20261227
N_SECTORS = 9
UNIFORM = (1.0 / N_SECTORS,) * N_SECTORS

DESIGN = {
    "label": "3x3 sector containing cast position + 2000 game units "
             "along the horizontal aim direction (interpolated "
             "position+view from the ability supplement; pitch "
             "ignored; normalised by map bounds and clamped). "
             "Aim-projected target sector, not a landing location.",
    "aim_model": "P(target sector | side, ability) from training casts",
    "baseline": "P(cast sector | side, ability) from the same training "
                "casts, predicting the holdout target sector",
    "leakage_guard": "holdout view defines the label and is never a "
                     "feature; identical keys/smoothing for both models",
    "smoothing": "side level toward uniform strength 9; (side, ability) "
                 "toward side distribution strength 20; empty cell "
                 "returns prior",
    "sample": "team x map slices with >=8 locally present valid VAL "
              "series; chronological holdout, train first ceil(2n/3); "
              "casts require supplement quality=ok, in_grid, "
              "interpolated position+view, named player, "
              "attacker/defender side, known bounds, horizontal view "
              "norm >= 0.10; all round phases included",
    "primary_metrics": "cast-weighted holdout log-loss and top-1, "
                       "pooled over eligible slices, each holdout cast "
                       "scored once under its own team's slice",
    "gate": "SHIP iff relative log-loss improvement >= 5% OR top-1 "
            "improvement >= 5pp (cast-weighted); else NO-SHIP. "
            "Frozen before results; no tuning to rescue the gate.",
}


def sector_index(nx: float, ny: float) -> int:
    """3x3 sector index (row-major by y, then x) on the 0-100 plane."""
    col = min(2, max(0, int(nx // (100.0 / 3.0))))
    row = min(2, max(0, int(ny // (100.0 / 3.0))))
    return row * 3 + col


def sector_name(index: int) -> str:
    return f"Sector {'ABC'[index % 3]}{index // 3 + 1}"


def cast_and_target_sectors(pos: dict, view: dict, bounds: dict):
    """(cast_sector, target_sector) or None if aim is near-vertical."""
    norm = math.hypot(view["x"], view["y"])
    if norm < MIN_VIEW_HORIZONTAL_NORM:
        return None
    cast = sector_index(*normalise(pos["x"], pos["y"], bounds))
    tx = pos["x"] + PROJECTION_DISTANCE * view["x"] / norm
    ty = pos["y"] + PROJECTION_DISTANCE * view["y"] / norm
    target = sector_index(*normalise(tx, ty, bounds))
    return cast, target


def smooth(counts, prior, strength: float) -> tuple:
    total = sum(counts)
    if total == 0:
        return tuple(prior)
    return tuple((n + strength * p) / (total + strength)
                 for n, p in zip(counts, prior))


def predict_distribution(side_counts, ability_counts) -> tuple:
    """Hierarchical (side) -> (side, ability) smoothed distribution."""
    side_prior = smooth(side_counts, UNIFORM, SIDE_SMOOTHING)
    return smooth(ability_counts, side_prior, ABILITY_SMOOTHING)


def split_series(series_ids):
    ids = list(dict.fromkeys(series_ids))
    cut = math.ceil(2 * len(ids) / 3)
    return ids[:cut], ids[cut:]


def gate_verdict(baseline_log_loss: float, aim_log_loss: float,
                 baseline_top1: float, aim_top1: float) -> dict:
    relative = (baseline_log_loss - aim_log_loss) / baseline_log_loss
    top1_pp = aim_top1 - baseline_top1
    ship = relative >= GATE_LOG_LOSS_RELATIVE or top1_pp >= GATE_TOP1_PP
    return {
        "relative_log_loss_improvement": relative,
        "top1_improvement_pp": top1_pp * 100.0,
        "ship": ship,
        "verdict": "SHIP" if ship else "NO-SHIP",
    }


# Counter key: (team_id, map, side, ability, cast_sector, target_sector)
def parse_series_aim(data_dir: Path, series_id: str) -> dict:
    supplement: dict[str, tuple[dict, dict]] = {}
    supp_path = (data_dir / "val-ability-supplements"
                 / f"{series_id}.jsonl.zst")
    if supp_path.exists():
        for line in stream_zst(supp_path):
            row = json.loads(line)
            interp = row.get("interpolated") or {}
            if (row.get("quality") == "ok" and row.get("in_grid")
                    and row.get("grid_event_id")
                    and interp.get("position") and interp.get("view")):
                supplement[row["grid_event_id"]] = (
                    interp["position"], interp["view"])

    counts: Counter = Counter()
    audit: Counter = Counter()
    cur_map, bounds = "", {}
    feed = data_dir / "val" / f"events_{series_id}_grid.jsonl.zst"
    for line in stream_zst(feed):
        if ("game-started-round" not in line
                and "player-used-ability" not in line):
            continue
        envelope = json.loads(line)
        for event in envelope["events"]:
            kind = event["type"]
            if kind == "game-started-round":
                state = event["actor"].get("state", {})
                cur_map = state.get("map", {}).get("name", "")
                bounds = state.get("map", {}).get("bounds", {})
            elif kind == "player-used-ability":
                audit["ability_events"] += 1
                state = event["actor"].get("state", {})
                side = SIDE_MAP.get(state.get("side", ""))
                hit = supplement.get(event["id"])
                if not cur_map or not bounds or side is None \
                        or state.get("name") is None:
                    audit["excluded_no_map_side_or_name"] += 1
                    continue
                if hit is None:
                    audit["excluded_no_ok_supplement"] += 1
                    continue
                sectors = cast_and_target_sectors(hit[0], hit[1], bounds)
                if sectors is None:
                    audit["excluded_near_vertical_view"] += 1
                    continue
                counts[(str(state.get("teamId")), cur_map, side,
                        event["target"]["id"], sectors[0],
                        sectors[1])] += 1
                audit["included"] += 1
    return {"series": series_id, "counts": counts, "audit": audit}


def _task(args):
    data_dir, series_id = args
    return parse_series_aim(Path(data_dir), series_id)


def _vectors(counter: Counter, team_id: str, map_name: str):
    """Train count vectors: {(side, ability): [cast vec, target vec]},
    plus per-side vectors. Only the target team's casts on the map."""
    by_key: dict = {}
    by_side: dict = {}
    for (tid, m, side, ability, cast, target), n in counter.items():
        if tid != team_id or m != map_name:
            continue
        for store, key in ((by_key, (side, ability)), (by_side, side)):
            pair = store.setdefault(key, [[0] * N_SECTORS,
                                          [0] * N_SECTORS])
            pair[0][cast] += n
            pair[1][target] += n
    return by_key, by_side


def evaluate_cells(train_counter: Counter, holdout_counter: Counter,
                   team_id: str, map_name: str) -> dict:
    """Score baseline vs aim on one slice's holdout cells.

    Returns additive sums (n, log-loss sums, correct counts) plus
    descriptive target-vs-cast sector movement counts.
    """
    by_key, by_side = _vectors(train_counter, team_id, map_name)
    cache: dict = {}
    out = Counter()
    for (tid, m, side, ability, cast, target), n in \
            holdout_counter.items():
        if tid != team_id or m != map_name:
            continue
        key = (side, ability)
        if key not in cache:
            side_pair = by_side.get(side, [[0] * N_SECTORS] * 2)
            key_pair = by_key.get(key, [[0] * N_SECTORS] * 2)
            cache[key] = (
                predict_distribution(side_pair[0], key_pair[0]),
                predict_distribution(side_pair[1], key_pair[1]),
            )
        baseline, aim = cache[key]
        out["n"] += n
        out["baseline_log_loss_sum"] += -n * math.log(baseline[target])
        out["aim_log_loss_sum"] += -n * math.log(aim[target])
        out["baseline_correct"] += n * (
            max(range(N_SECTORS), key=baseline.__getitem__) == target)
        out["aim_correct"] += n * (
            max(range(N_SECTORS), key=aim.__getitem__) == target)
        out["target_differs_from_cast"] += n * (target != cast)
        dist = max(abs(target % 3 - cast % 3),
                   abs(target // 3 - cast // 3))
        out[f"sector_chebyshev_{dist}"] += n
    return dict(out)


def metrics_from_sums(sums: dict) -> dict:
    n = sums["n"]
    return {
        "holdout_casts": n,
        "baseline": {
            "log_loss": sums["baseline_log_loss_sum"] / n,
            "top1": sums["baseline_correct"] / n,
        },
        "aim": {
            "log_loss": sums["aim_log_loss_sum"] / n,
            "top1": sums["aim_correct"] / n,
        },
    }


def bootstrap_gate(per_series_sums: list[dict],
                   reps: int = BOOTSTRAP_REPS,
                   seed: int = BOOTSTRAP_SEED) -> dict:
    """Paired cluster bootstrap over holdout series (secondary)."""
    rng = random.Random(seed)
    rel, pp = [], []
    keys = ("n", "baseline_log_loss_sum", "aim_log_loss_sum",
            "baseline_correct", "aim_correct")
    for _ in range(reps):
        totals = Counter()
        for _ in range(len(per_series_sums)):
            row = per_series_sums[rng.randrange(len(per_series_sums))]
            for k in keys:
                totals[k] += row.get(k, 0)
        m = metrics_from_sums(totals)
        rel.append((m["baseline"]["log_loss"] - m["aim"]["log_loss"])
                   / m["baseline"]["log_loss"])
        pp.append((m["aim"]["top1"] - m["baseline"]["top1"]) * 100.0)
    rel.sort()
    pp.sort()

    def ci(values):
        return [values[int(0.025 * len(values))],
                values[min(len(values) - 1, int(0.975 * len(values)))]]

    return {"reps": reps, "seed": seed,
            "relative_log_loss_improvement_ci95": ci(rel),
            "top1_improvement_pp_ci95": ci(pp)}


def run(data_dir: Path, workers: int = 4) -> dict:
    slices, _team_names, started = corpus.load_meta(data_dir)
    present = {sid for sid in started
               if (data_dir / "val"
                   / f"events_{sid}_grid.jsonl.zst").exists()}
    eligible = {}
    for (team_id, map_name), ids in slices.items():
        local = sorted((s for s in ids if s in present),
                       key=lambda s: (started[s], s))
        if len(local) >= MIN_SLICE_SERIES:
            eligible[(team_id, map_name.lower())] = local
    todo = sorted({sid for ids in eligible.values() for sid in ids},
                  key=lambda s: (started[s], s))
    per_series: dict[str, dict] = {}
    with mp.Pool(min(workers, len(todo))) as pool:
        for i, result in enumerate(pool.imap_unordered(
                _task, [(str(data_dir), s) for s in todo]), 1):
            per_series[result["series"]] = result
            if i % 100 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} series parsed", flush=True)

    audit: Counter = Counter()
    for r in per_series.values():
        audit.update(r["audit"])

    pooled: Counter = Counter()
    per_slice_metrics = []
    per_series_sums: dict[str, Counter] = defaultdict(Counter)
    by_side: dict[str, Counter] = defaultdict(Counter)
    holdout_series = set()
    for (team_id, map_name), ids in sorted(eligible.items()):
        train_ids, hold_ids = split_series(ids)
        train_counter: Counter = Counter()
        for sid in train_ids:
            train_counter.update(per_series[sid]["counts"])
        slice_sums: Counter = Counter()
        for sid in hold_ids:
            sums = evaluate_cells(train_counter,
                                  per_series[sid]["counts"],
                                  team_id, map_name)
            if not sums.get("n"):
                continue
            holdout_series.add(sid)
            slice_sums.update(sums)
            per_series_sums[sid].update(sums)
            # By-side descriptive split of the same scored casts.
            for side in ("attack", "defense"):
                side_counter = Counter(
                    {k: v for k, v in per_series[sid]["counts"].items()
                     if k[2] == side})
                by_side[side].update(evaluate_cells(
                    train_counter, side_counter, team_id, map_name))
        if slice_sums.get("n"):
            pooled.update(slice_sums)
            per_slice_metrics.append(metrics_from_sums(slice_sums))

    primary = metrics_from_sums(pooled)
    gate = gate_verdict(primary["baseline"]["log_loss"],
                        primary["aim"]["log_loss"],
                        primary["baseline"]["top1"],
                        primary["aim"]["top1"])
    slice_weighted = {
        model: {
            metric: sum(m[model][metric] for m in per_slice_metrics)
            / len(per_slice_metrics)
            for metric in ("log_loss", "top1")
        } for model in ("baseline", "aim")
    }
    n = pooled["n"]
    return {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon "
                  "use only; aggregates only, no raw/event-level data",
        "design_predeclared": DESIGN,
        "population": {
            "eligible_slices": len(eligible),
            "slices_with_holdout_casts": len(per_slice_metrics),
            "series_parsed": len(per_series),
            "holdout_series": len(holdout_series),
            "ability_events_in_parsed_series": audit["ability_events"],
            "casts_included_in_parsed_series": audit["included"],
            "excluded_no_ok_supplement":
                audit["excluded_no_ok_supplement"],
            "excluded_no_map_side_or_name":
                audit["excluded_no_map_side_or_name"],
            "excluded_near_vertical_view":
                audit["excluded_near_vertical_view"],
            "holdout_casts_scored": n,
        },
        "primary_cast_weighted": primary,
        "gate": gate,
        "slice_weighted_secondary": slice_weighted,
        "by_side_secondary": {
            side: metrics_from_sums(sums)
            for side, sums in sorted(by_side.items()) if sums.get("n")
        },
        "bootstrap_secondary": bootstrap_gate(
            [dict(s) for s in per_series_sums.values()]),
        "holdout_target_movement": {
            "target_differs_from_cast_share":
                pooled["target_differs_from_cast"] / n,
            "sector_chebyshev_distance_shares": {
                str(d): pooled[f"sector_chebyshev_{d}"] / n
                for d in (0, 1, 2)
            },
        },
    }


def write_report(report: dict) -> None:
    p, g, pop = (report["primary_cast_weighted"], report["gate"],
                 report["population"])
    sw, boot, move = (report["slice_weighted_secondary"],
                      report["bootstrap_secondary"],
                      report["holdout_target_movement"])
    lines = [
        "# Aim-direction spike — target super-region vs cast-sector "
        "baseline",
        "",
        f"**Verdict: {g['verdict']}** (frozen gate: relative log-loss "
        f"improvement >= 5% OR top-1 +5pp). Aim log-loss "
        f"{p['aim']['log_loss']:.4f} vs baseline "
        f"{p['baseline']['log_loss']:.4f} "
        f"({g['relative_log_loss_improvement']:.2%} relative "
        f"improvement); aim top-1 {p['aim']['top1']:.2%} vs baseline "
        f"{p['baseline']['top1']:.2%} "
        f"({g['top1_improvement_pp']:+.2f}pp).",
        "",
        "## Pre-declared design (frozen before results)",
        "",
        *(f"- **{k}**: {v}" for k, v in report["design_predeclared"]
          .items()),
        "",
        "## Population",
        "",
        *(f"- {k.replace('_', ' ')}: {v:,}" for k, v in pop.items()),
        "",
        "## Results (same holdout casts for both models)",
        "",
        "| Model | Log-loss | Top-1 |",
        "|---|---:|---:|",
        f"| Cast-sector baseline | {p['baseline']['log_loss']:.6f} "
        f"| {p['baseline']['top1']:.3%} |",
        f"| Aim target-sector | {p['aim']['log_loss']:.6f} "
        f"| {p['aim']['top1']:.3%} |",
        "",
        f"Slice-weighted (secondary): baseline log-loss "
        f"{sw['baseline']['log_loss']:.4f} / top-1 "
        f"{sw['baseline']['top1']:.2%}; aim log-loss "
        f"{sw['aim']['log_loss']:.4f} / top-1 {sw['aim']['top1']:.2%}.",
        "",
        f"Paired holdout-series bootstrap ({boot['reps']} reps, seed "
        f"{boot['seed']}, frozen fits; secondary, not the gate): "
        f"relative log-loss improvement 95% CI "
        f"[{boot['relative_log_loss_improvement_ci95'][0]:.2%}, "
        f"{boot['relative_log_loss_improvement_ci95'][1]:.2%}]; top-1 "
        f"improvement 95% CI "
        f"[{boot['top1_improvement_pp_ci95'][0]:+.2f}pp, "
        f"{boot['top1_improvement_pp_ci95'][1]:+.2f}pp].",
        "",
        "By side (secondary):",
        "",
        "| Side | Holdout casts | Baseline LL | Aim LL | Baseline "
        "top-1 | Aim top-1 |",
        "|---|---:|---:|---:|---:|---:|",
        *(f"| {side} | {m['holdout_casts']:,} | "
          f"{m['baseline']['log_loss']:.4f} | {m['aim']['log_loss']:.4f} "
          f"| {m['baseline']['top1']:.2%} | {m['aim']['top1']:.2%} |"
          for side, m in report["by_side_secondary"].items()),
        "",
        f"Holdout aim target differs from cast sector for "
        f"{move['target_differs_from_cast_share']:.1%} of casts "
        f"(sector Chebyshev distance shares: "
        + ", ".join(f"{d}: {s:.1%}" for d, s in
                    move["sector_chebyshev_distance_shares"].items())
        + "). The target sector is an aim projection, not a landing "
          "location; no event-level data is published.",
        "",
    ]
    (ROOT / "docs" / "aim-spike.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n",
        encoding="utf-8")
    (ROOT / "docs" / "aim-spike.md").write_text(
        "\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path,
                        default=ROOT.parent / "grid-starter")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    report = run(args.data_dir, args.workers)
    write_report(report)
    print(json.dumps({"population": report["population"],
                      "primary_cast_weighted":
                          report["primary_cast_weighted"],
                      "gate": report["gate"]}, indent=2))
    print("wrote docs/aim-spike.json and docs/aim-spike.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
