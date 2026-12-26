#!/usr/bin/env python3
"""GRID starter-data adapter for Skyline Scout.

Reads the official Sky's The Limit 2026 GRID starter repository
(https://github.com/cloud9esports/stl-hackathon-2026-grid-starter),
which must live OUTSIDE this project repo, and maps one team's casts
on one map onto Skyline Scout's CSV schema.

Data honesty / licence:
- GRID records that an ability was cast; the supplement adds the
  caster's position and aim at cast time. Landing locations are NOT
  provided, so every utility row here is a *cast position*, never a
  claimed landing spot.
- Operator rows are Operator *engagements* (damage/kill events with
  the Operator), the closest observable proxy in the feed; they are
  not claimed setups.
- The starter data is licensed for hackathon project building only:
  no redistribution. This tool writes the derived CSV to an ignored
  local directory (data/grid_local/) and only aggregate statistics
  may be committed. Never commit .zst/.jsonl files or extracts.

Usage:
    STL_DATA_DIR=../grid-starter python3 tools/grid_adapter.py \
        --team Sentinels --map lotus \
        --series 2748757,2748765,... \
        --out data/grid_local/sentinels_lotus.csv \
        --aggregate docs/grid-sentinels-lotus-aggregate.json

Requires the `zstd` CLI (or the optional `zstandard` package) to
stream the compressed feeds; everything else is stdlib.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import io
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import Event, analyze  # noqa: E402

SIDE_MAP = {"attacker": "attack", "defender": "defense"}


def normalise(x: float, y: float, bounds: dict) -> tuple[float, float]:
    """Map game coordinates to the 0-100 plane using GRID map bounds."""
    min_x, max_x = bounds["min"]["x"], bounds["max"]["x"]
    min_y, max_y = bounds["min"]["y"], bounds["max"]["y"]
    nx = (x - min_x) / (max_x - min_x) * 100
    ny = (y - min_y) / (max_y - min_y) * 100
    return (round(min(100.0, max(0.0, nx)), 2),
            round(min(100.0, max(0.0, ny)), 2))


def stream_zst(path: Path):
    """Yield text lines from a .zst file without decompressing to disk."""
    try:
        import zstandard  # type: ignore
        with zstandard.open(path, "rt", encoding="utf-8") as fh:
            yield from fh
        return
    except ImportError:
        pass
    proc = subprocess.Popen(["zstd", "-dc", str(path)],
                            stdout=subprocess.PIPE, text=True)
    assert proc.stdout is not None
    yield from proc.stdout
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"zstd failed on {path}")


def _ts(text: str) -> float:
    return datetime.datetime.fromisoformat(
        text.replace("Z", "+00:00")).timestamp()


def load_supplement(data_dir: Path, series_id: str) -> dict:
    """grid_event_id -> interpolated cast position for one series."""
    path = data_dir / "val-ability-supplements" / f"{series_id}.jsonl.zst"
    positions: dict[str, dict] = {}
    if not path.exists():
        return positions
    for line in stream_zst(path):
        row = json.loads(line)
        interp = row.get("interpolated")
        if row.get("grid_event_id") and interp and interp.get("position"):
            positions[row["grid_event_id"]] = interp["position"]
    return positions


def parse_series(data_dir: Path, series_id: str, team: str,
                 map_name: str) -> list[dict]:
    """Extract one team's casts + Operator engagements on one map."""
    positions = load_supplement(data_dir, series_id)
    rows: list[dict] = []
    winners: dict[tuple, str] = {}
    cur_map = ""
    bounds: dict = {}
    game_id = ""
    round_no = 0
    live_start: float | None = None
    feed = data_dir / "val" / f"events_{series_id}_grid.jsonl.zst"
    for line in stream_zst(feed):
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
            elif kind == "team-won-round" and cur_map == map_name:
                winners[(game_id, round_no)] = \
                    event["actor"].get("state", {}).get("name", "")
            elif cur_map != map_name or not bounds:
                continue
            elif kind == "player-used-ability":
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                pos = positions.get(event["id"]) or \
                    state.get("game", {}).get("position")
                if not pos:
                    continue
                rows.append({
                    "series": series_id, "game": game_id,
                    "round_no": round_no, "team_id": state.get("teamId"),
                    "player": state.get("name", ""),
                    "side": SIDE_MAP.get(state.get("side", ""), "defense"),
                    "event_type": "utility",
                    "ability": event["target"]["id"],
                    "pos": pos, "bounds": bounds,
                    "t": max(0.0, when - live_start) if live_start else 0.0,
                })
            elif kind in ("player-killed-player", "player-damaged-player"):
                actor = event["actor"]
                state = actor.get("state", {})
                delta = actor.get("stateDelta", {}).get("round", {}) or {}
                is_operator = bool(
                    (delta.get("weaponKills") or {}).get("operator"))
                if not is_operator:
                    sources = (actor.get("stateDelta", {})
                               .get("game", {})
                               .get("damageDealtSources") or [])
                    is_operator = any(
                        (s.get("source") or {}).get("name") == "operator"
                        for s in sources)
                pos = state.get("game", {}).get("position")
                if is_operator and pos:
                    rows.append({
                        "series": series_id, "game": game_id,
                        "round_no": round_no,
                        "team_id": state.get("teamId"),
                        "player": state.get("name", ""),
                        "side": SIDE_MAP.get(state.get("side", ""),
                                             "defense"),
                        "event_type": "operator", "ability": "Operator",
                        "pos": pos, "bounds": bounds,
                        "t": max(0.0, when - live_start)
                        if live_start else 0.0,
                    })
    # Keep only the scouted team: resolve team id from round winners /
    # roster-free signal — the caller passes the GRID team name and we
    # match via the winner table plus a name->id map built from casts
    # is impossible, so team filtering happens in build_events using
    # the team id discovered from meta (see --team-id).
    for row in rows:
        row["winner"] = winners.get((row["game"], row["round_no"]), "")
        row["round_won"] = row["winner"] == team
    return rows


def build_events(rows: list[dict], team: str, team_id: str,
                 map_name: str) -> list[Event]:
    """Map raw GRID rows for one team onto Skyline Scout events."""
    events = []
    for row in rows:
        if str(row["team_id"]) != str(team_id):
            continue
        x, y = normalise(row["pos"]["x"], row["pos"]["y"], row["bounds"])
        events.append(Event(
            match_id=f"grid-{row['series']}-{row['game'][:8]}",
            round_no=max(1, row["round_no"]), team=team,
            map_name=map_name.title(), side=row["side"],
            event_type=row["event_type"], ability=row["ability"],
            player_role="unknown", x=x, y=y,
            round_time_s=round(row["t"], 1),
            round_won=bool(row["round_won"]), player=row["player"],
        ))
    return events


def events_to_csv(events: list[Event]) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["match_id", "round_no", "team", "map", "side",
                     "event_type", "ability", "player_role", "player",
                     "x", "y", "round_time_s", "round_won"])
    for e in events:
        writer.writerow([e.match_id, e.round_no, e.team, e.map_name,
                         e.side, e.event_type, e.ability, e.player_role,
                         e.player, e.x, e.y, e.round_time_s,
                         1 if e.round_won else 0])
    return out.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",
                        default=os.environ.get("STL_DATA_DIR",
                                               "../grid-starter"))
    parser.add_argument("--team", default="Sentinels")
    parser.add_argument("--team-id", default="1079",
                        help="GRID team id (from meta/teams.csv)")
    parser.add_argument("--map", default="lotus")
    parser.add_argument("--series", required=True,
                        help="comma-separated GRID series ids")
    parser.add_argument("--out", default="data/grid_local/grid_events.csv")
    parser.add_argument("--aggregate", default="",
                        help="optional aggregate JSON path (committable)")
    parser.add_argument("--side", default="",
                        help="optional side filter for the aggregate")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    rows: list[dict] = []
    for series_id in args.series.split(","):
        series_id = series_id.strip()
        print(f"parsing series {series_id} ...", flush=True)
        rows.extend(parse_series(data_dir, series_id, args.team, args.map))
    events = build_events(rows, args.team, args.team_id, args.map)
    if not events:
        raise SystemExit("no events mapped; check team id / series / map")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(events_to_csv(events), encoding="utf-8")
    print(f"wrote {len(events)} events to {out_path} "
          "(derived extract: keep out of git)")

    report = analyze(events, team=args.team,
                     map_name=args.map.title(), side=args.side)
    summary = {
        "source": "GRID starter data (Sky's The Limit 2026), "
                  "hackathon use only; aggregates only, no raw data",
        "team": args.team, "map": args.map.title(), "side": args.side,
        "series_requested": args.series.split(","),
        "series_note": "series_requested is the adapter input list; evidence.matches is the number of series that actually produced events for this team/map.",
        "evidence": report["evidence"],
        "tendencies": report["tendencies"],
        "operator_profile": report["operator_profile"],
        "operator_profiles_by_player":
            report["operator_profiles_by_player"],
        "brief_card": report["brief_card"],
        "note": "Utility positions are cast positions (GRID does not "
                "provide landing locations). Operator rows are "
                "Operator damage/kill engagements, not claimed setups. "
                "Zones are a neutral 3x3 sector grid, not calibrated "
                "callouts.",
    }
    print(json.dumps(summary["evidence"], indent=2))
    for t in summary["tendencies"]:
        print(f"{t['ability']} -> {t['zone']}: {t['hits']}/{t['sample']} "
              f"({t['share']:.0%}, CI {t['ci_low']:.0%}-{t['ci_high']:.0%}, "
              f"avg t+{t['avg_time_s']}s)")
    if args.aggregate:
        Path(args.aggregate).write_text(
            json.dumps(summary, indent=2), encoding="utf-8")
        print(f"wrote aggregate to {args.aggregate}")


if __name__ == "__main__":
    main()
