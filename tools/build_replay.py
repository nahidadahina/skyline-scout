#!/usr/bin/env python3
"""Build the replay demo data: aggregate timeline + local real round.

Three modes, split by the GRID licence boundary (aggregates may be
committed; event-level extracts must never be):

1. Prototype (default): docs/replay-prototype.json from the committed
   aggregate JSON only — top-5 tendencies at their mean cast times.
   ``--check`` fails if the committed file differs from a rebuild, and
   validates the committed aggregate timeline (mode 2) for internal
   consistency without needing any local data.

2. Aggregate timeline (``--aggregate``): docs/replay-aggregate.json —
   real cast-time *distribution* of one slice (default Sentinels on
   Lotus, defense) binned by 2s x sector x ability, computed from the
   local derived CSV in data/grid_local/ (gitignored). The output is
   counts only, so it is committable like the other aggregates. It is
   NOT a single round: scrubbing shows cumulative density across all
   rounds in the slice.

3. Real round (``--real-round``): one actual round's full utility-cast
   sequence (both teams, times relative to freezetime end, cast
   positions) extracted from the local GRID starter data. This is an
   event-level extract: the output path is forced under the gitignored
   data/grid_local/ (or outside the repo) and must never be committed
   or redistributed. The demo page loads it through a file picker.

Usage:
    python3 tools/build_replay.py [--check]
    python3 tools/build_replay.py --aggregate
    python3 tools/build_replay.py --real-round [--series ID] [--round N]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from analysis import replay_timeline  # noqa: E402

AGGREGATE = ROOT / "docs" / "grid-sentinels-lotus-aggregate.json"
OUT = ROOT / "docs" / "replay-prototype.json"
AGGREGATE_OUT = ROOT / "docs" / "replay-aggregate.json"
LOCAL_DIR = ROOT / "data" / "grid_local"
REAL_ROUND_OUT = LOCAL_DIR / "replay-real-round.json"
DEFAULT_CSV = LOCAL_DIR / "sentinels_lotus.csv"
DURATION_S = 100.0  # scrub window; latest mean cast time is 63.5s
BIN_S = 2.0


# ---------------------------------------------------------------- pure

def sector_for_xy(x: float, y: float) -> tuple[str, list[int]]:
    """Neutral 3x3 sector for normalised 0-100 cast coordinates.

    Mirrors analysis.Event.zone for sector maps: first matching cell in
    row-major order wins, cell bounds inclusive.
    """
    for row in range(3):
        for col in range(3):
            x0, y0 = round(col * 100 / 3, 2), round(row * 100 / 3, 2)
            w = h = round(100 / 3, 2)
            if x0 <= x <= x0 + w and y0 <= y <= y0 + h:
                return f"Sector {'ABC'[col]}{row + 1}", [col, row]
    # Coordinates are clamped to 0-100 upstream; out-of-range input is a
    # caller bug, but never crash the demo build over one stray point.
    col = min(2, max(0, int(x * 3 // 100)))
    row = min(2, max(0, int(y * 3 // 100)))
    return f"Sector {'ABC'[col]}{row + 1}", [col, row]


def aggregate_timeline(casts: list[dict], *, bin_s: float = BIN_S,
                       duration_s: float = DURATION_S) -> dict:
    """Bin cast dicts ({t_s, ability, x, y}) into a count timeline.

    Pure function. Casts at/after ``duration_s`` are counted separately
    (``casts_after_window``), never folded into the last bin. Every bin
    in the window is emitted, including empty ones, so scrubbing maps
    1:1 onto bins. Sector/ability dicts omit zero counts.
    """
    if not math.isfinite(bin_s) or bin_s <= 0:
        raise ValueError("bin_s must be positive and finite")
    if not math.isfinite(duration_s) or duration_s <= 0:
        raise ValueError("duration_s must be positive and finite")
    n_bins = int(math.ceil(duration_s / bin_s))
    bins = [{"t0_s": round(i * bin_s, 3),
             "t1_s": round(min(duration_s, (i + 1) * bin_s), 3),
             "count": 0, "sectors": Counter(), "abilities": Counter()}
            for i in range(n_bins)]
    after = 0
    for cast in casts:
        t = float(cast["t_s"])
        if not math.isfinite(t) or t < 0:
            raise ValueError("t_s must be non-negative and finite")
        if t >= duration_s:
            after += 1
            continue
        sector, _ = sector_for_xy(float(cast["x"]), float(cast["y"]))
        bucket = bins[int(t // bin_s)]
        bucket["count"] += 1
        bucket["sectors"][sector] += 1
        bucket["abilities"][str(cast["ability"])] += 1
    for bucket in bins:
        bucket["sectors"] = dict(sorted(bucket["sectors"].items()))
        bucket["abilities"] = dict(sorted(
            bucket["abilities"].items(), key=lambda kv: (-kv[1], kv[0])))
    return {"bin_s": bin_s, "duration_s": duration_s, "bins": bins,
            "casts_in_window": sum(b["count"] for b in bins),
            "casts_after_window": after}


def validate_aggregate_payload(payload: dict) -> list[str]:
    """Internal-consistency problems in a committed aggregate timeline.

    Needs no local data, so --check can run on a fresh clone.
    """
    problems = []
    if payload.get("is_real_round") is not False:
        problems.append("is_real_round must be false")
    if payload.get("source_kind") != "aggregate_cast_time_bins":
        problems.append("source_kind must be aggregate_cast_time_bins")
    if "NOT a single round" not in str(payload.get("note", "")):
        problems.append("note must say NOT a single round")
    bins = payload.get("bins") or []
    bin_s, duration = payload.get("bin_s"), payload.get("duration_s")
    if not bins or not bin_s or not duration:
        return problems + ["missing bins/bin_s/duration_s"]
    if len(bins) != int(math.ceil(duration / bin_s)):
        problems.append("bin count does not cover duration_s")
    total = 0
    for i, bucket in enumerate(bins):
        if abs(bucket["t0_s"] - i * bin_s) > 1e-6:
            problems.append(f"bin {i} t0_s not contiguous")
        if sum(bucket["sectors"].values()) != bucket["count"]:
            problems.append(f"bin {i} sector counts != bin count")
        if sum(bucket["abilities"].values()) != bucket["count"]:
            problems.append(f"bin {i} ability counts != bin count")
        total += bucket["count"]
    sample = payload.get("sample") or {}
    if total != sample.get("casts_in_window"):
        problems.append("bin total != sample.casts_in_window")
    if (sample.get("casts_in_window", 0)
            + sample.get("casts_after_window", 0)
            != sample.get("casts_total_slice")):
        problems.append("in-window + after-window != casts_total_slice")
    return problems


def select_representative_round(rounds: list[dict],
                                focus_team_id: str) -> dict:
    """Pick a representative round summary deterministically.

    ``rounds`` items: {round_no, casts, t_max_s, team_casts {id: n},
    focus_side}. Pistol rounds (1 and 13, atypical economy) are
    excluded; the focus team must be defending and both teams must
    have cast at least 8 times. Among candidates, prefer a typical
    cast count (~40) and a full-length round (~75s last cast).
    """
    candidates = []
    for r in rounds:
        if r["round_no"] in (1, 13) or r.get("focus_side") != "defense":
            continue
        counts = [n for n in r["team_casts"].values() if n > 0]
        if len(counts) < 2 or min(counts) < 8 or r["casts"] < 20:
            continue
        if str(focus_team_id) not in {str(k) for k in r["team_casts"]}:
            continue
        score = abs(r["casts"] - 40) + abs(r["t_max_s"] - 75.0) / 5.0
        candidates.append((score, r["round_no"], r))
    if not candidates:
        raise ValueError("no representative round found "
                         "(need a non-pistol defense round, both teams)")
    candidates.sort(key=lambda item: (item[0], item[1]))
    return candidates[0][2]


def build_real_round_payload(casts: list[dict], *, series: str,
                             round_no: int, map_name: str,
                             focus_team: str, winner: str) -> dict:
    """Assemble the local-only real-round payload from cast dicts.

    Cast dicts: {t_s, ability, side, team, player, x, y} with times
    relative to freezetime end and normalised cast coordinates.
    """
    events = []
    for cast in casts:
        t = float(cast["t_s"])
        if not math.isfinite(t) or t < 0:
            raise ValueError("t_s must be non-negative and finite")
        x = min(100.0, max(0.0, float(cast["x"])))
        y = min(100.0, max(0.0, float(cast["y"])))
        sector, cell = sector_for_xy(x, y)
        events.append({
            "t_s": round(t, 2), "ability": str(cast["ability"]),
            "sector": sector, "sector_cell": cell,
            "side": str(cast["side"]), "team": str(cast["team"]),
            "player": str(cast.get("player", "")),
            "x": round(x, 2), "y": round(y, 2),
        })
    if not events:
        raise ValueError("real round has no utility casts")
    events.sort(key=lambda e: (e["t_s"], e["team"], e["ability"]))
    last_cast = events[-1]["t_s"]
    return {
        "source_kind": "real_round_local_only",
        "is_real_round": True,
        "local_only": True,
        "do_not_commit": True,
        "series": str(series),
        "round_no": int(round_no),
        "map": map_name,
        "focus_team": focus_team,
        "teams": sorted({e["team"] for e in events}),
        "winner": winner,
        # Scrub window only: last cast + 2s, not the round-end time.
        "duration_s": float(math.ceil(last_cast) + 2),
        "last_cast_s": last_cast,
        "cast_count": len(events),
        "note": (
            "REAL single round, LOCAL ONLY: event-level GRID extract — "
            "never commit or redistribute this file. Times are seconds "
            "since freezetime end (setup casts at/before freezetime end "
            "clamp to t=0). Positions are cast positions (where "
            "utility was thrown from), NOT landing locations and NOT a "
            "movement trajectory; casts appear at their cast moment "
            "only. duration_s is a scrub window (last cast + 2s), not "
            "the round-end time."
        ),
        "events": events,
    }


def assert_local_only_path(out: Path, root: Path = ROOT) -> Path:
    """Refuse to write an event-level extract anywhere committable."""
    resolved = out.expanduser().resolve()
    root = root.resolve()
    local = (root / "data" / "grid_local").resolve()
    if resolved == root or root in resolved.parents:
        if local not in resolved.parents:
            raise ValueError(
                f"refusing to write event-level extract to {resolved}: "
                "inside the repo it must live under data/grid_local/ "
                "(gitignored); aggregates only may be committed")
    return resolved


# ------------------------------------------------------------- builders

def build() -> dict:
    """Mode 1: mean-time prototype from the committed aggregate."""
    agg = json.loads(AGGREGATE.read_text(encoding="utf-8"))
    timeline = replay_timeline(agg["defense"]["tendencies"],
                               duration_s=DURATION_S)
    return {
        "team": agg["team"],
        "map": agg["map"],
        "side": "defense",
        "duration_s": timeline["duration_s"],
        "source_kind": timeline["source_kind"],
        "is_real_round": timeline["is_real_round"],
        "source_file": "docs/grid-sentinels-lotus-aggregate.json",
        "note": (
            "Aggregate-derived prototype, NOT a real round and NOT "
            "frame-by-frame replay. Each event is a top-5 defensive "
            "tendency placed at its mean cast time (avg_time_s) in its "
            "modal 3x3 sector, from GRID aggregates only. Scrubbing "
            "reveals habits in mean-time order; it does not reconstruct "
            "any single round's sequence, positions, or movement. "
            "Cast positions only — GRID provides no landing locations."
        ),
        "events": timeline["events"],
    }


def build_aggregate(csv_path: Path, *, team: str = "Sentinels",
                    map_name: str = "Lotus", side: str = "defense",
                    bin_s: float = BIN_S,
                    duration_s: float = DURATION_S) -> dict:
    """Mode 2: binned cast-time counts from the local derived CSV."""
    if not csv_path.exists():
        raise SystemExit(
            f"local derived CSV not found: {csv_path}\n"
            "Generate it first with tools/grid_adapter.py (see its "
            "docstring); it stays in gitignored data/grid_local/.")
    with csv_path.open(newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh)
                if r["team"] == team and r["map"] == map_name
                and r["side"] == side and r["event_type"] == "utility"]
    if not rows:
        raise SystemExit(f"no {team}/{map_name}/{side} utility rows "
                         f"in {csv_path}")
    casts = [{"t_s": float(r["round_time_s"]), "ability": r["ability"],
              "x": float(r["x"]), "y": float(r["y"])} for r in rows]
    timeline = aggregate_timeline(casts, bin_s=bin_s,
                                  duration_s=duration_s)
    return {
        "team": team,
        "map": map_name,
        "side": side,
        "source_kind": "aggregate_cast_time_bins",
        "is_real_round": False,
        "bin_s": timeline["bin_s"],
        "duration_s": timeline["duration_s"],
        "sample": {
            "casts_total_slice": len(rows),
            "casts_in_window": timeline["casts_in_window"],
            "casts_after_window": timeline["casts_after_window"],
            "rounds": len({(r["match_id"], r["round_no"]) for r in rows}),
            "series": len({r["match_id"] for r in rows}),
        },
        "generated_by": ("python3 tools/build_replay.py --aggregate "
                         "(counts binned from the local derived CSV in "
                         "gitignored data/grid_local/; counts only, "
                         "safe to commit)"),
        "note": (
            "Aggregate cast-time timeline, NOT a single round and NOT "
            "a replay of any one round. Each bin counts utility casts "
            f"by {team} on {map_name} ({side}) across every round in "
            "the slice, by 3x3 cast sector and ability; times are "
            "seconds since freezetime end (setup casts clamp to t=0, "
            "hence the first-bin spike). Scrubbing shows cumulative "
            "density — how much utility has typically been thrown by "
            "that point — not a sequence any single round followed. "
            "Cast positions only; GRID provides no landing locations. "
            f"Casts at/after {duration_s:.0f}s are counted in "
            "sample.casts_after_window, outside the scrub window."
        ),
        "bins": timeline["bins"],
    }


def _team_names(data_dir: Path) -> dict[str, str]:
    """GRID team id -> name for Valorant, from meta/teams.csv."""
    names = {}
    path = data_dir / "meta" / "teams.csv"
    if path.exists():
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row.get("title") == "val":
                    names[str(row["team_id"])] = row["name"]
    return names


def _default_data_dir() -> Path:
    env = os.environ.get("STL_DATA_DIR")
    if env:
        return Path(env)
    for candidate in (ROOT.parent / "grid-starter",
                      Path.home() / "workspace" / "grid-starter"):
        if candidate.exists():
            return candidate
    return ROOT.parent / "grid-starter"


def build_real_round(data_dir: Path, *, series: str, team: str,
                     team_id: str, map_name: str,
                     round_no: int | None) -> dict:
    """Mode 3: extract one real round from local GRID starter data."""
    sys.path.insert(0, str(ROOT / "tools"))
    import grid_adapter  # noqa: PLC0415  (local-only, lazy)

    rows = [r for r in grid_adapter.parse_series(
                data_dir, series, team, map_name)
            if r["event_type"] == "utility"]
    if not rows:
        raise SystemExit(f"no utility casts for series {series} "
                         f"on {map_name} under {data_dir}")
    names = _team_names(data_dir)
    by_round: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        by_round[(row["game"], row["round_no"])].append(row)
    # A series can contain several games on the map; stay on the game
    # with the most rounds so round numbers are unambiguous.
    games = Counter(game for game, _ in by_round)
    game = max(sorted(games), key=lambda g: games[g])
    summaries = []
    for (g, rn), casts in sorted(by_round.items()):
        if g != game:
            continue
        focus = [c for c in casts if str(c["team_id"]) == str(team_id)]
        summaries.append({
            "round_no": rn, "casts": len(casts),
            "t_max_s": max(c["t"] for c in casts),
            "team_casts": dict(Counter(str(c["team_id"]) for c in casts)),
            "focus_side": focus[0]["side"] if focus else "",
        })
    if round_no is None:
        chosen = select_representative_round(summaries, team_id)["round_no"]
    else:
        chosen = round_no
        if (game, chosen) not in by_round:
            raise SystemExit(f"round {chosen} not found in series "
                             f"{series} on {map_name}")
    casts = []
    for row in by_round[(game, chosen)]:
        x, y = grid_adapter.normalise(row["pos"]["x"], row["pos"]["y"],
                                      row["bounds"])
        casts.append({
            "t_s": row["t"], "ability": row["ability"],
            "side": row["side"],
            "team": names.get(str(row["team_id"]),
                              f"team {row['team_id']}"),
            "player": row["player"], "x": x, "y": y,
        })
    winner = by_round[(game, chosen)][0].get("winner", "")
    return build_real_round_payload(
        casts, series=series, round_no=chosen,
        map_name=map_name.title(), focus_team=team, winner=winner)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                      help="fail if committed prototype is stale or the "
                           "committed aggregate timeline is inconsistent")
    mode.add_argument("--aggregate", action="store_true",
                      help="rebuild docs/replay-aggregate.json (binned "
                           "counts) from the local derived CSV")
    mode.add_argument("--real-round", action="store_true",
                      help="extract one real round to gitignored "
                           "data/grid_local/replay-real-round.json")
    parser.add_argument("--csv", default=str(DEFAULT_CSV),
                        help="local derived CSV for --aggregate")
    parser.add_argument("--data-dir", default="",
                        help="GRID starter dir for --real-round "
                             "(default: $STL_DATA_DIR or ../grid-starter)")
    parser.add_argument("--series", default="",
                        help="GRID series id (default: first series in "
                             "the committed Sentinels Lotus aggregate)")
    parser.add_argument("--round", type=int, default=None,
                        help="round number (default: representative "
                             "non-pistol defense round)")
    parser.add_argument("--team", default="Sentinels")
    parser.add_argument("--team-id", default="1079")
    parser.add_argument("--map", default="lotus")
    parser.add_argument("--side", default="defense")
    parser.add_argument("--out", default="",
                        help="output path for --real-round (must be "
                             "gitignored or outside the repo)")
    args = parser.parse_args()

    if args.aggregate:
        payload = build_aggregate(Path(args.csv), team=args.team,
                                  map_name=args.map.title(),
                                  side=args.side)
        text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        AGGREGATE_OUT.write_text(text, encoding="utf-8")
        print(f"wrote {AGGREGATE_OUT.relative_to(ROOT)} "
              f"({len(text) // 1024} KiB, "
              f"{payload['sample']['casts_in_window']} casts in window "
              f"across {payload['sample']['rounds']} rounds, "
              f"is_real_round={payload['is_real_round']})")
        return 0

    if args.real_round:
        series = args.series
        if not series:
            agg = json.loads(AGGREGATE.read_text(encoding="utf-8"))
            series = str(agg["series_requested"][0])
        try:
            out = assert_local_only_path(
                Path(args.out) if args.out else REAL_ROUND_OUT)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        payload = build_real_round(
            Path(args.data_dir) if args.data_dir else _default_data_dir(),
            series=series, team=args.team, team_id=args.team_id,
            map_name=args.map, round_no=args.round)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, indent=2,
                                  ensure_ascii=False) + "\n",
                       encoding="utf-8")
        print(f"wrote {out} (LOCAL ONLY, do not commit: series "
              f"{payload['series']} round {payload['round_no']}, "
              f"{payload['cast_count']} casts, "
              f"{' vs '.join(payload['teams'])}, "
              f"winner {payload['winner'] or 'unknown'})")
        return 0

    payload = build()
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print(f"STALE: {OUT.relative_to(ROOT)} differs from rebuild; "
                  "run python3 tools/build_replay.py")
            return 1
        print(f"OK {OUT.relative_to(ROOT)} matches aggregate rebuild "
              f"({len(payload['events'])} events)")
        if AGGREGATE_OUT.exists():
            agg_payload = json.loads(
                AGGREGATE_OUT.read_text(encoding="utf-8"))
            problems = validate_aggregate_payload(agg_payload)
            if problems:
                print(f"INVALID {AGGREGATE_OUT.relative_to(ROOT)}: "
                      + "; ".join(problems))
                return 1
            print(f"OK {AGGREGATE_OUT.relative_to(ROOT)} internally "
                  f"consistent ({agg_payload['sample']['casts_in_window']}"
                  " casts in window, aggregate only)")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(payload['events'])} events, "
          f"is_real_round={payload['is_real_round']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
