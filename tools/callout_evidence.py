#!/usr/bin/env python3
"""Callout naming + round evidence references for the 311 watchcards.

Round 29 fix for the AI-simulated coach panel's unanimous top issue:
sector labels are not playable callouts and cards had no round-level
evidence to verify in VOD.

Method (train only, deterministic, no fabricated links):
- For each existing watchcard (team x map x side x ability, sector
  tendency frozen on train series), re-scan ONLY that slice's train
  series (first ceil(2n/3) chronological series, same freeze as
  tools/corpus.py) in the local GRID starter clone.
- Every train cast of that ability is binned to its nearest public
  callout anchor (docs/callout-anchors.json, valorant-api.com names;
  GRID does not supply callout names). The card's callout label is the
  modal nearest-anchor callout; its count/share over the same train
  sample is reported, so a sector habit split across callouts is
  visible instead of hidden.
- Representative evidence: the modal-callout cast closest to the
  median round-relative cast time (deterministic tie-break
  series/game/round/time). Counterexample: same context cast outside
  the modal callout, preferring the modal other callout, same
  selection rule. If no train cast falls outside the modal callout,
  the counterexample is explicitly null with a reason -- never
  invented.
- Evidence references are series / game / round / round-relative
  timestamp metadata only. No VOD URL exists in the source data, so
  every reference is labelled "evidence reference, not a VOD link".
  Cast origin only; nearest callout is an approximation, not a
  landing spot.

Licence: raw GRID data stays outside the repo; the manifest carries
aggregate callout counts plus minimal round-reference metadata.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from callout_binning import load_anchors, nearest_callout  # noqa: E402
from corpus import MIN_SLICE_SERIES, load_meta, sector  # noqa: E402
from grid_adapter import SIDE_MAP, load_supplement, normalise, stream_zst, _ts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
KEYS = ("player-used-ability", "game-started-round", "round-ended-freezetime")
NO_VOD = "evidence reference, not a VOD link (no VOD URL in source data)"


def card_key(team, map_name, side, ability):
    return f"{team}|{map_name}|{side}|{ability}"


def load_cards():
    data = json.loads((ROOT / "docs" / "watchcards.json").read_text())
    return [c for ws in data["worksheets"] for c in ws["cards"]]


def train_series_by_slice(data_dir):
    slices, team_names, _ = load_meta(Path(data_dir))
    out = {}
    for (tid, map_name), series in slices.items():
        if len(series) < MIN_SLICE_SERIES:
            continue
        k = math.ceil(2 * len(series) / 3)
        out[(team_names.get(tid, tid), map_name.title())] = {
            "team_id": tid, "train": series[:k], "holdout": series[k:]}
    return out


def parse_series_evidence(args):
    """Casts for wanted (team_id,map,side,ability) contexts in one series."""
    data_dir, series_id, wanted, anchors_by_map = args
    data_dir = Path(data_dir)
    positions = load_supplement(data_dir, series_id)
    rows = []
    cur_map, bounds, game_id, round_no, live_start = "", {}, "", 0, None
    feed = data_dir / "val" / f"events_{series_id}_grid.jsonl.zst"
    for line in stream_zst(feed):
        if not any(k in line for k in KEYS):
            continue
        envelope = json.loads(line)
        when = _ts(envelope["occurredAt"])
        for event in envelope["events"]:
            kind = event["type"]
            if kind == "game-started-round":
                state = event["actor"].get("state", {})
                cur_map = state.get("map", {}).get("name", "")
                bounds = state.get("map", {}).get("bounds", {})
                game_id = state.get("id", "")
                for seg in state.get("segments", []):
                    if seg.get("type") == "round" and seg.get("started") \
                            and not seg.get("finished"):
                        round_no = seg.get("sequenceNumber", round_no + 1)
                live_start = None
            elif kind == "round-ended-freezetime":
                live_start = when
            elif kind == "player-used-ability" and cur_map and bounds:
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                ctx = (str(state.get("teamId")), cur_map.title(),
                       SIDE_MAP.get(state.get("side", ""), "defense"),
                       event["target"]["id"])
                if ctx not in wanted:
                    continue
                pos = positions.get(event["id"]) or \
                    state.get("game", {}).get("position")
                if not pos:
                    continue
                anchors = anchors_by_map.get(cur_map.lower())
                if not anchors:
                    continue
                label, super_region, dist = nearest_callout(
                    anchors, pos["x"], pos["y"])
                nx, ny = normalise(pos["x"], pos["y"], bounds)
                rows.append({
                    "ctx": ctx, "series": series_id, "game": game_id,
                    "round": round_no,
                    "round_time_s": round(max(0.0, when - live_start), 1)
                    if live_start else None,
                    "event_utc": envelope["occurredAt"],
                    "callout": label, "super_region": super_region,
                    "anchor_distance": round(dist),
                    "sector": sector(nx, ny),
                })
    return rows


def pick_evidence(rows, role):
    """Median-time cast, deterministic tie-break. None if no rows."""
    if not rows:
        return None
    times = [r["round_time_s"] for r in rows
             if r["round_time_s"] is not None]
    median = statistics.median(times) if times else 0.0
    best = min(rows, key=lambda r: (
        abs((r["round_time_s"] or 0.0) - median),
        r["series"], r["game"], r["round"], r["round_time_s"] or 0.0))
    return {
        "role": role, "series": best["series"], "game": best["game"],
        "round": best["round"], "round_time_s": best["round_time_s"],
        "event_utc": best.get("event_utc"),
        "timestamp_basis": "seconds after freezetime ended (round-relative)",
        "callout": best["callout"], "sector": best["sector"],
        "anchor_distance_game_units": best["anchor_distance"],
        "vod": NO_VOD,
    }


def build_card_entry(card, rows):
    counts = Counter(r["callout"] for r in rows)
    modal, modal_n = sorted(counts.items(),
                             key=lambda kv: (-kv[1], kv[0]))[0]
    reps = [r for r in rows if r["callout"] == modal]
    others = [r for r in rows if r["callout"] != modal]
    counter = None
    if others:
        other_counts = Counter(r["callout"] for r in others)
        modal_other = sorted(other_counts.items(),
                              key=lambda kv: (-kv[1], kv[0]))[0][0]
        counter = pick_evidence(
            [r for r in others if r["callout"] == modal_other],
            "counterexample")
    return {
        "key": card_key(card["team"], card["map"], card["side"],
                        card["ability"]),
        "team": card["team"], "map": card["map"], "side": card["side"],
        "ability": card["ability"], "sector": card["zone"],
        "callout": modal,
        "callout_train_hits": modal_n,
        "callout_train_sample": len(rows),
        "callout_train_share": round(modal_n / len(rows), 3),
        "callout_distribution_top3": [
            {"callout": k, "casts": v} for k, v in
            sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:3]],
        "sector_train_hits": card["train_hits"],
        "sector_train_sample": card["train_sample"],
        "representative": pick_evidence(reps, "representative"),
        "counterexample": counter,
        "counterexample_unavailable_reason": None if counter else
            "no train cast of this ability fell outside the modal "
            "callout; counterexample does not exist in train data",
    }


def build(data_dir="../grid-starter", workers=4):
    cards = load_cards()
    slices = train_series_by_slice(data_dir)
    anchors_by_map = load_anchors()
    wanted_by_series = defaultdict(set)
    ctx_of_card = {}
    for c in cards:
        sl = slices[(c["team"], c["map"])]
        ctx = (sl["team_id"], c["map"], c["side"], c["ability"])
        ctx_of_card[card_key(c["team"], c["map"], c["side"],
                             c["ability"])] = ctx
        for sid in sl["train"]:
            wanted_by_series[sid].add(ctx)
    tasks = [(str(data_dir), sid, wanted, anchors_by_map)
             for sid, wanted in sorted(wanted_by_series.items())]
    rows_by_ctx = defaultdict(list)
    with Pool(workers) as pool:
        for rows in pool.imap_unordered(parse_series_evidence, tasks,
                                        chunksize=8):
            for r in rows:
                rows_by_ctx[r.pop("ctx")].append(r)
    entries = [build_card_entry(
        c, rows_by_ctx[ctx_of_card[card_key(
            c["team"], c["map"], c["side"], c["ability"])]])
        for c in cards]
    # Anchor layout for the neutral schematic (public anchor coords,
    # normalised per map; schematic only, not a map image).
    layout = {}
    anchors_raw = json.loads(
        (ROOT / "docs" / "callout-anchors.json").read_text())["maps"]
    for map_name in sorted({c["map"] for c in cards}):
        anchors = anchors_raw[map_name]
        xs = [a["x"] for a in anchors]
        ys = [a["y"] for a in anchors]
        layout[map_name] = [{
            "label": f"{a['super_region']} {a['name']}",
            "u": round((a["y"] - min(ys)) / (max(ys) - min(ys)), 3),
            "v": round(1 - (a["x"] - min(xs)) / (max(xs) - min(xs)), 3),
        } for a in anchors]
    return {
        "source": "GRID starter train series only (local clone, "
                  "hackathon licence); callout names/anchors from "
                  "valorant-api.com public API; aggregates + minimal "
                  "round-reference metadata only, no raw GRID data",
        "method": "Modal nearest-anchor callout over the card's train "
                  "casts; representative = modal-callout cast closest "
                  "to median round time; counterexample = modal other "
                  "callout cast, same rule; explicit null when none "
                  "exists in train. Cast origin only, nearest-anchor "
                  "approximation, not landing spot. " + NO_VOD + ".",
        "cards_total": len(entries),
        "cards_with_callout": sum(1 for e in entries if e["callout"]),
        "cards_with_representative": sum(
            1 for e in entries if e["representative"]),
        "cards_with_counterexample": sum(
            1 for e in entries if e["counterexample"]),
        "train_series_scanned": len(tasks),
        "entries": entries,
        "schematic_layout": layout,
    }


def main():
    data = build(sys.argv[1] if len(sys.argv) > 1 else "../grid-starter")
    (ROOT / "docs" / "callout-evidence.json").write_text(
        json.dumps(data, indent=2) + "\n")
    print(data["cards_total"], data["cards_with_callout"],
          data["cards_with_representative"],
          data["cards_with_counterexample"],
          data["train_series_scanned"])


if __name__ == "__main__":
    main()
