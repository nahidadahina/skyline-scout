"""Generate the bundled synthetic scouting dataset.

The data is SIMULATED (seeded RNG, fictional teams and maps) so the demo
works offline with zero licensing risk. It plants realistic tendencies —
e.g. Team Nova's Sentinel trapwire habit on Harbor B Link — so coaches can
see exactly how the report surfaces a pattern. Real GRID/telemetry exports
can be dropped in through the CSV upload using the same schema.
"""

from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import MAP_ZONES  # noqa: E402

rng = random.Random(20261219)

# (team, map, ability, role, favourite zone, favourite probability, time range)
HABITS = [
    ("Team Nova", "Harbor", "Trapwire", "Sentinel", "B Link", 0.68, (6, 18)),
    ("Team Nova", "Harbor", "Alarm Bot", "Sentinel", "A Main", 0.55, (4, 14)),
    ("Team Nova", "Foundry", "Trapwire", "Sentinel", "B Tunnel", 0.61, (6, 20)),
    ("Team Quartz", "Harbor", "Recon Dart", "Initiator", "Mid Link", 0.58, (10, 30)),
    ("Team Quartz", "Summit", "Camera", "Sentinel", "A Ramp", 0.64, (5, 16)),
    ("Team Harbor", "Summit", "Turret", "Sentinel", "B Hall", 0.52, (8, 22)),
    ("Team Harbor", "Foundry", "Slow Orb", "Controller", "Mid Doors", 0.57, (12, 35)),
]
# Fictional player identities per (team, role) so per-player profiles
# can be evaluated offline. Deterministic mapping: consumes no RNG,
# so event counts and planted habits are unchanged.
PLAYERS = {
    ("Team Nova", "Sentinel"): "Nova Lark",
    ("Team Nova", "Duelist"): "Nova Vex",
    ("Team Quartz", "Initiator"): "Quartz Iona",
    ("Team Quartz", "Sentinel"): "Quartz Mira",
    ("Team Harbor", "Sentinel"): "Harbor Sable",
    ("Team Harbor", "Controller"): "Harbor Ondine",
    ("Team Harbor", "Duelist"): "Harbor Rook",
}
OPERATOR_HABITS = [
    # (team, map, role, favourite zone, probability, early-peek probability)
    ("Team Nova", "Harbor", "Duelist", "A Main", 0.62, 0.78),
    ("Team Quartz", "Summit", "Sentinel", "Mid Window", 0.55, 0.30),
    ("Team Harbor", "Foundry", "Duelist", "A Lobby", 0.58, 0.66),
]


def point_in(map_name: str, zone_name: str) -> tuple[float, float]:
    zone = next(z for z in MAP_ZONES[map_name] if z["name"] == zone_name)
    return (round(rng.uniform(zone["x"] + 2, zone["x"] + zone["w"] - 2), 1),
            round(rng.uniform(zone["y"] + 2, zone["y"] + zone["h"] - 2), 1))


def random_zone(map_name: str) -> str:
    return rng.choice(MAP_ZONES[map_name])["name"]


def main() -> None:
    rows = []
    match_no = 0
    for team, map_name, ability, role, fav, prob, (t0, t1) in HABITS:
        for _ in range(14):  # matches per habit
            match_no += 1
            for round_no in range(1, 13):
                zone = fav if rng.random() < prob else random_zone(map_name)
                x, y = point_in(map_name, zone)
                rows.append({
                    "match_id": f"M{match_no:03d}", "round_no": round_no,
                    "team": team, "map": map_name, "side": "defense",
                    "event_type": "utility", "ability": ability,
                    "player_role": role, "player": PLAYERS[(team, role)],
                    "x": x, "y": y,
                    "round_time_s": round(rng.uniform(t0, t1), 1),
                    "round_won": int(rng.random() < (0.58 if zone == fav else 0.47)),
                })
    for team, map_name, role, fav, prob, early_prob in OPERATOR_HABITS:
        for _ in range(12):
            match_no += 1
            for round_no in range(1, 13):
                if rng.random() > 0.55:  # Operator not bought every round
                    continue
                zone = fav if rng.random() < prob else random_zone(map_name)
                x, y = point_in(map_name, zone)
                early = rng.random() < early_prob
                rows.append({
                    "match_id": f"M{match_no:03d}", "round_no": round_no,
                    "team": team, "map": map_name, "side": "defense",
                    "event_type": "operator", "ability": "Operator",
                    "player_role": role, "player": PLAYERS[(team, role)],
                    "x": x, "y": y,
                    "round_time_s": round(
                        rng.uniform(3, 20) if early else rng.uniform(25, 75), 1),
                    "round_won": int(rng.random() < 0.56),
                })
    out = Path(__file__).resolve().parent.parent / "data" / "sample_events.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic events to {out}")


if __name__ == "__main__":
    main()
