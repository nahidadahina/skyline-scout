"""Core analytics for Skyline Scout.

Pure, dependency-free functions that turn round-event records (utility
placements and Operator setups) into coach-ready tactical tendencies:
heatmap grids, frequency estimates with Wilson confidence intervals,
Operator timing profiles, and rule-based anti-strat suggestions.

The module is intentionally framework-free so it can be unit-tested in
PyCharm and reused from a CLI, a notebook, or the bundled web server.
"""

from __future__ import annotations

import csv
import io
import math
from collections import Counter, defaultdict
from dataclasses import dataclass

REQUIRED_COLUMNS = {
    "match_id", "round_no", "team", "map", "side", "event_type",
    "ability", "player_role", "x", "y", "round_time_s", "round_won",
}

# Abstract tactical zones per map. Coordinates are normalised to 0-100 on
# both axes; zones are original, simplified callouts (no game assets).
MAP_ZONES: dict[str, list[dict]] = {
    "Harbor": [
        {"name": "A Main", "x": 8, "y": 18, "w": 26, "h": 30},
        {"name": "A Site", "x": 36, "y": 8, "w": 26, "h": 34},
        {"name": "Mid Link", "x": 40, "y": 46, "w": 22, "h": 20},
        {"name": "B Link", "x": 62, "y": 44, "w": 20, "h": 24},
        {"name": "B Site", "x": 66, "y": 70, "w": 28, "h": 26},
        {"name": "Spawn", "x": 6, "y": 70, "w": 24, "h": 24},
    ],
    "Foundry": [
        {"name": "A Lobby", "x": 6, "y": 12, "w": 24, "h": 28},
        {"name": "A Site", "x": 34, "y": 6, "w": 28, "h": 32},
        {"name": "Mid Doors", "x": 42, "y": 44, "w": 20, "h": 22},
        {"name": "B Tunnel", "x": 64, "y": 40, "w": 18, "h": 26},
        {"name": "B Site", "x": 68, "y": 70, "w": 26, "h": 26},
        {"name": "Spawn", "x": 8, "y": 72, "w": 22, "h": 22},
    ],
    "Summit": [
        {"name": "A Ramp", "x": 10, "y": 16, "w": 24, "h": 28},
        {"name": "A Site", "x": 38, "y": 8, "w": 26, "h": 32},
        {"name": "Mid Window", "x": 42, "y": 46, "w": 20, "h": 20},
        {"name": "B Hall", "x": 64, "y": 42, "w": 18, "h": 24},
        {"name": "B Site", "x": 66, "y": 70, "w": 28, "h": 26},
        {"name": "Spawn", "x": 6, "y": 70, "w": 24, "h": 24},
    ],
}


@dataclass
class Event:
    """One observed utility placement or Operator setup."""

    match_id: str
    round_no: int
    team: str
    map_name: str
    side: str
    event_type: str  # "utility" | "operator"
    ability: str
    player_role: str
    x: float
    y: float
    round_time_s: float
    round_won: bool

    @property
    def zone(self) -> str:
        """Return the named zone containing this event, or 'Open Ground'."""
        for zone in MAP_ZONES.get(self.map_name, []):
            if (zone["x"] <= self.x <= zone["x"] + zone["w"]
                    and zone["y"] <= self.y <= zone["y"] + zone["h"]):
                return zone["name"]
        return "Open Ground"


def parse_csv(text: str) -> list[Event]:
    """Parse event CSV text, raising ValueError on schema problems."""
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValueError("CSV has no header row")
    missing = REQUIRED_COLUMNS - {name.strip() for name in reader.fieldnames}
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")
    events: list[Event] = []
    for line_no, row in enumerate(reader, start=2):
        try:
            events.append(Event(
                match_id=row["match_id"].strip(),
                round_no=int(row["round_no"]),
                team=row["team"].strip(),
                map_name=row["map"].strip(),
                side=row["side"].strip().lower(),
                event_type=row["event_type"].strip().lower(),
                ability=row["ability"].strip(),
                player_role=row["player_role"].strip(),
                x=float(row["x"]),
                y=float(row["y"]),
                round_time_s=float(row["round_time_s"]),
                round_won=row["round_won"].strip().lower() in {"1", "true", "yes"},
            ))
        except (KeyError, ValueError, AttributeError) as exc:
            raise ValueError(f"Bad CSV row at line {line_no}: {exc}") from exc
    if not events:
        raise ValueError("CSV contains no event rows")
    return events


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a binomial proportion."""
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return (max(0.0, centre - margin), min(1.0, centre + margin))


def filter_events(events: list[Event], team: str = "", map_name: str = "",
                  side: str = "", event_type: str = "") -> list[Event]:
    """Return events matching every non-empty filter."""
    return [e for e in events
            if (not team or e.team == team)
            and (not map_name or e.map_name == map_name)
            and (not side or e.side == side)
            and (not event_type or e.event_type == event_type)]


def heatmap_grid(events: list[Event], bins: int = 20) -> list[list[int]]:
    """Bin event coordinates into a bins x bins density grid (row = y)."""
    grid = [[0] * bins for _ in range(bins)]
    for e in events:
        col = min(bins - 1, max(0, int(e.x / 100 * bins)))
        row = min(bins - 1, max(0, int(e.y / 100 * bins)))
        grid[row][col] += 1
    return grid


def zone_tendencies(events: list[Event], top_n: int = 5) -> list[dict]:
    """Rank (ability, zone) habits by share of their ability's events."""
    by_ability: dict[str, list[Event]] = defaultdict(list)
    for e in events:
        by_ability[e.ability].append(e)
    tendencies = []
    for ability, group in by_ability.items():
        counts = Counter(e.zone for e in group)
        zone, hits = counts.most_common(1)[0]
        low, high = wilson_interval(hits, len(group))
        zone_events = [e for e in group if e.zone == zone]
        tendencies.append({
            "ability": ability,
            "zone": zone,
            "hits": hits,
            "sample": len(group),
            "share": round(hits / len(group), 3),
            "ci_low": round(low, 3),
            "ci_high": round(high, 3),
            "round_win_rate": round(
                sum(e.round_won for e in zone_events) / len(zone_events), 3),
            "avg_time_s": round(
                sum(e.round_time_s for e in zone_events) / len(zone_events), 1),
        })
    tendencies.sort(key=lambda t: (t["share"], t["sample"]), reverse=True)
    return tendencies[:top_n]


def operator_profile(events: list[Event]) -> dict:
    """Summarise Operator setups: timing buckets, zones, aggression."""
    ops = [e for e in events if e.event_type == "operator"]
    if not ops:
        return {"sample": 0}
    buckets = {"0-20s": 0, "20-40s": 0, "40-70s": 0, "70s+": 0}
    for e in ops:
        if e.round_time_s <= 20:
            buckets["0-20s"] += 1
        elif e.round_time_s <= 40:
            buckets["20-40s"] += 1
        elif e.round_time_s <= 70:
            buckets["40-70s"] += 1
        else:
            buckets["70s+"] += 1
    zones = Counter(e.zone for e in ops)
    roles = Counter(e.player_role for e in ops)
    early = buckets["0-20s"] / len(ops)
    return {
        "sample": len(ops),
        "timing_buckets": buckets,
        "early_share": round(early, 3),
        "style": ("aggressive forward angles" if early >= 0.5
                  else "patient pixel angles" if early <= 0.25
        else "mixed timing"),
        "top_zones": [{"zone": z, "count": c,
                       "share": round(c / len(ops), 3)}
                      for z, c in zones.most_common(4)],
        "primary_role": roles.most_common(1)[0][0],
        "round_win_rate": round(sum(e.round_won for e in ops) / len(ops), 3),
    }


def anti_strat(tendencies: list[dict], profile: dict) -> list[str]:
    """Turn the strongest tendencies into concrete counter-play calls."""
    calls: list[str] = []
    for t in tendencies:
        if t["share"] >= 0.45 and t["sample"] >= 12:
            calls.append(
                f"Pre-clear {t['zone']}: {t['ability']} sits there in "
                f"{t['hits']}/{t['sample']} rounds "
                f"({t['share']:.0%}, 95% CI {t['ci_low']:.0%}-{t['ci_high']:.0%}). "
                f"Send a recon dart or a flash through {t['zone']} before "
                f"committing the execute, around t+{t['avg_time_s']:.0f}s.")
    if profile.get("sample", 0) >= 10:
        top = profile["top_zones"][0]
        calls.append(
            f"Operator watch: primary {profile['primary_role']} holds "
            f"{top['zone']} in {top['share']:.0%} of Operator rounds and "
            f"peeks early (0-20s) in {profile['early_share']:.0%} "
            f"({profile['style']}). Default with utility first, avoid dry "
            f"wide swings into {top['zone']} in the opening 20 seconds.")
    if not calls:
        calls.append("No tendency clears the evidence bar yet "
                     "(>=45% share over >=12 samples). Scout more rounds "
                     "before building a game plan around a pattern.")
    return calls


def analyze(events: list[Event], team: str = "", map_name: str = "",
            side: str = "") -> dict:
    """Full coach report for one filter selection, JSON-serialisable."""
    selected = filter_events(events, team=team, map_name=map_name, side=side)
    utility = [e for e in selected if e.event_type == "utility"]
    tendencies = zone_tendencies(utility)
    profile = operator_profile(selected)
    rounds = {(e.match_id, e.round_no) for e in selected}
    return {
        "filters": {"team": team, "map": map_name, "side": side},
        "evidence": {
            "events": len(selected),
            "rounds": len(rounds),
            "matches": len({e.match_id for e in selected}),
            "utility_events": len(utility),
            "operator_events": profile.get("sample", 0),
        },
        "zones": MAP_ZONES.get(map_name, []),
        "heatmap": heatmap_grid(utility),
        "operator_points": [{"x": e.x, "y": e.y, "zone": e.zone,
                             "time_s": e.round_time_s}
                            for e in selected if e.event_type == "operator"],
        "tendencies": tendencies,
        "operator_profile": profile,
        "anti_strat": anti_strat(tendencies, profile),
    }


def facets(events: list[Event]) -> dict:
    """Distinct filter values present in a dataset."""
    return {
        "teams": sorted({e.team for e in events}),
        "maps": sorted({e.map_name for e in events}),
        "sides": sorted({e.side for e in events}),
    }
