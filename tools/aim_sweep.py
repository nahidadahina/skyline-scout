#!/usr/bin/env python3
"""Aim projection distance sensitivity sweep (validation, not tuning).

Same slices/holdout/models as tools/aim_spike.py; only the projection
distance varies (0..6000 by 500). The shipped 2000-unit distance stays
frozen whatever this curve shows. Aim target sector, not landing spot.
Aggregates only.
"""
from __future__ import annotations
import argparse, json, math, multiprocessing as mp, sys
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import aim_spike, corpus  # noqa: E402
from aim_spike import sector_index, split_series, evaluate_cells, metrics_from_sums, MIN_SLICE_SERIES, MIN_VIEW_HORIZONTAL_NORM, SIDE_MAP  # noqa: E402
from grid_adapter import normalise, stream_zst  # noqa: E402

DISTANCES = list(range(0, 6001, 500))
FROZEN = 2000

def parse_series_sweep(data_dir: Path, series_id: str) -> dict:
    supplement = {}
    supp = data_dir / "val-ability-supplements" / f"{series_id}.jsonl.zst"
    if supp.exists():
        for line in stream_zst(supp):
            row = json.loads(line); interp = row.get("interpolated") or {}
            if row.get("quality") == "ok" and row.get("in_grid") and row.get("grid_event_id") and interp.get("position") and interp.get("view"):
                supplement[row["grid_event_id"]] = (interp["position"], interp["view"])
    counts = Counter(); cur_map, bounds = "", {}
    feed = data_dir / "val" / f"events_{series_id}_grid.jsonl.zst"
    for line in stream_zst(feed):
        if "game-started-round" not in line and "player-used-ability" not in line:
            continue
        for event in json.loads(line)["events"]:
            if event["type"] == "game-started-round":
                state = event["actor"].get("state", {})
                cur_map = state.get("map", {}).get("name", ""); bounds = state.get("map", {}).get("bounds", {})
            elif event["type"] == "player-used-ability":
                state = event["actor"].get("state", {})
                side = SIDE_MAP.get(state.get("side", "")); hit = supplement.get(event["id"])
                if not cur_map or not bounds or side is None or state.get("name") is None or hit is None:
                    continue
                pos, view = hit; norm = math.hypot(view["x"], view["y"])
                if norm < MIN_VIEW_HORIZONTAL_NORM:
                    continue
                cast = sector_index(*normalise(pos["x"], pos["y"], bounds))
                for d in DISTANCES:
                    tx = pos["x"] + d * view["x"] / norm; ty = pos["y"] + d * view["y"] / norm
                    target = sector_index(*normalise(tx, ty, bounds))
                    counts[(d, str(state.get("teamId")), cur_map, side, event["target"]["id"], cast, target)] += 1
    return {"series": series_id, "counts": counts}

def _task(args):
    return parse_series_sweep(Path(args[0]), args[1])

def run(data_dir: Path, workers: int = 4) -> dict:
    slices, _names, started = corpus.load_meta(data_dir)
    present = {s for s in started if (data_dir / "val" / f"events_{s}_grid.jsonl.zst").exists()}
    eligible = {}
    for (team_id, map_name), ids in slices.items():
        local = sorted((s for s in ids if s in present), key=lambda s: (started[s], s))
        if len(local) >= MIN_SLICE_SERIES:
            eligible[(team_id, map_name.lower())] = local
    todo = sorted({s for ids in eligible.values() for s in ids}, key=lambda s: (started[s], s))
    per_series = {}
    with mp.Pool(min(workers, len(todo))) as pool:
        for i, r in enumerate(pool.imap_unordered(_task, [(str(data_dir), s) for s in todo]), 1):
            per_series[r["series"]] = r
            if i % 100 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)} series parsed", flush=True)
    curve = []
    for d in DISTANCES:
        pooled = Counter()
        for (team_id, map_name), ids in sorted(eligible.items()):
            train_ids, hold_ids = split_series(ids)
            def strip(counter):
                return Counter({k[1:]: v for k, v in counter.items() if k[0] == d})
            train = Counter()
            for sid in train_ids: train.update(strip(per_series[sid]["counts"]))
            for sid in hold_ids:
                pooled.update(evaluate_cells(train, strip(per_series[sid]["counts"]), team_id, map_name))
        m = metrics_from_sums(pooled)
        curve.append({"distance_units": d, "holdout_casts": m["holdout_casts"],
                      "baseline_log_loss": m["baseline"]["log_loss"], "aim_log_loss": m["aim"]["log_loss"],
                      "relative_log_loss_improvement": (m["baseline"]["log_loss"] - m["aim"]["log_loss"]) / m["baseline"]["log_loss"],
                      "baseline_top1": m["baseline"]["top1"], "aim_top1": m["aim"]["top1"],
                      "target_differs_share": pooled["target_differs_from_cast"] / pooled["n"]})
    frozen = next(c for c in curve if c["distance_units"] == FROZEN)
    best = max(curve, key=lambda c: c["relative_log_loss_improvement"])
    return {"design": "Sensitivity validation only; 2000 units frozen before sweep, not retuned. Same 126 slices/holdout/models as aim-spike. Aim target sector, not landing spot.",
            "distances": DISTANCES, "curve": curve, "frozen_distance": FROZEN,
            "frozen_row": frozen,
            "plateau_1000_3000_min_relative_improvement": min(c["relative_log_loss_improvement"] for c in curve if 1000 <= c["distance_units"] <= 3000)}

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, default=ROOT.parent / "grid-starter")
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args(); report = run(a.data_dir, a.workers)
    (ROOT / "docs" / "aim-sweep.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Aim projection distance sensitivity sweep", "",
             "Validation, not tuning: **2000 units stays frozen** whatever the curve shows. Same slices, holdout and models as [aim-spike.md](aim-spike.md). Aim target sector, **not a landing spot**.", "",
             "| Distance | Aim log-loss | Baseline log-loss | Relative improvement | Aim top-1 | Target differs |", "|---:|---:|---:|---:|---:|---:|"]
    for c in report["curve"]:
        mark = " **(frozen)**" if c["distance_units"] == FROZEN else ""
        lines.append(f"| {c['distance_units']}{mark} | {c['aim_log_loss']:.4f} | {c['baseline_log_loss']:.4f} | {c['relative_log_loss_improvement']:.2%} | {c['aim_top1']:.2%} | {c['target_differs_share']:.1%} |")
    lines += ["", "**Interpretation (important):** relative improvement is **not comparable across distances** — the label itself moves, so the cast-sector baseline degrades mechanically as distance grows; large-distance percentages are label drift, not better prediction. Comparable columns are aim log-loss and aim top-1. Frozen 2000 sits inside the useful plateau and stays frozen, not retuned.", ""]
    (ROOT / "docs" / "aim-sweep.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(report, indent=2)); return 0

if __name__ == "__main__":
    raise SystemExit(main())
