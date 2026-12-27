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
# Optional identity column: "player" (or alias "player_id"). Old CSVs
# without it still parse; profiles then stay honestly role-level.
OPTIONAL_COLUMNS = {"player", "player_id"}
VALID_EVENT_TYPES = {"utility", "operator"}
VALID_SIDES = {"attack", "defense", "atk", "def"}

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


def zones_for(map_name: str) -> list[dict]:
    """Named zones for a map.

    Bundled abstract maps use hand-drawn callouts. Any other map (e.g.
    a real GRID map such as Lotus) falls back to a neutral 3x3 sector
    grid (columns A-C, rows 1-3) over normalised coordinates, so real
    telemetry gets honest sector tendencies instead of invented
    callouts we have not calibrated.
    """
    if map_name in MAP_ZONES:
        return MAP_ZONES[map_name]
    zones = []
    for row in range(3):
        for col in range(3):
            zones.append({
                "name": f"Sector {'ABC'[col]}{row + 1}",
                "x": round(col * 100 / 3, 2), "y": round(row * 100 / 3, 2),
                "w": round(100 / 3, 2), "h": round(100 / 3, 2),
            })
    return zones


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
    player: str = ""  # optional identity; "" means role-level only

    @property
    def zone(self) -> str:
        """Return the named zone containing this event, or 'Open Ground'."""
        for zone in zones_for(self.map_name):
            if (zone["x"] <= self.x <= zone["x"] + zone["w"]
                    and zone["y"] <= self.y <= zone["y"] + zone["h"]):
                return zone["name"]
        return "Open Ground"


def parse_csv(text: str) -> list[Event]:
    """Parse and validate event CSV text.

    Raises ValueError naming the line and field on schema problems:
    missing columns, empty required text, unknown event_type/side,
    coordinates outside 0-100, negative times, or bad numbers. The
    optional ``player``/``player_id`` column enables per-player
    profiles; without it events stay role-level.
    """
    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None:
        raise ValueError("CSV has no header row")
    # Normalise headers so " team " etc. read back under clean names.
    reader.fieldnames = [name.strip() if name else name
                         for name in reader.fieldnames]
    headers = {name for name in reader.fieldnames if name}
    missing = REQUIRED_COLUMNS - headers
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")
    player_col = "player" if "player" in headers else (
        "player_id" if "player_id" in headers else "")
    events: list[Event] = []
    for line_no, row in enumerate(reader, start=2):
        def field(name: str) -> str:
            value = (row.get(name) or "").strip()
            if not value:
                raise ValueError(f"line {line_no}: field '{name}' is empty")
            return value

        try:
            event_type = field("event_type").lower()
            if event_type not in VALID_EVENT_TYPES:
                raise ValueError(
                    f"line {line_no}: field 'event_type' must be one of "
                    f"{sorted(VALID_EVENT_TYPES)}, got '{event_type}'")
            side = field("side").lower()
            if side not in VALID_SIDES:
                raise ValueError(
                    f"line {line_no}: field 'side' must be one of "
                    f"{sorted(VALID_SIDES)}, got '{side}'")
            try:
                round_no = int(field("round_no"))
            except ValueError:
                raise ValueError(
                    f"line {line_no}: field 'round_no' must be an integer")
            if round_no < 1:
                raise ValueError(
                    f"line {line_no}: field 'round_no' must be >= 1")
            coords = {}
            for name in ("x", "y", "round_time_s"):
                try:
                    coords[name] = float(field(name))
                except ValueError:
                    raise ValueError(
                        f"line {line_no}: field '{name}' must be a number")
                if not math.isfinite(coords[name]):
                    raise ValueError(
                        f"line {line_no}: field '{name}' must be finite")
            x, y = coords["x"], coords["y"]
            for name, value in (("x", x), ("y", y)):
                if not 0.0 <= value <= 100.0:
                    raise ValueError(
                        f"line {line_no}: field '{name}'={value} "
                        "outside 0-100 normalised range")
            round_time_s = coords["round_time_s"]
            if round_time_s < 0:
                raise ValueError(
                    f"line {line_no}: field 'round_time_s' must be >= 0")
            won_raw = field("round_won").lower()
            if won_raw not in {"1", "0", "true", "false", "yes", "no"}:
                raise ValueError(
                    f"line {line_no}: field 'round_won' must be 1/0, "
                    f"true/false or yes/no, got '{won_raw}'")
            events.append(Event(
                match_id=field("match_id"),
                round_no=round_no,
                team=field("team"),
                map_name=field("map"),
                side=side,
                event_type=event_type,
                ability=field("ability"),
                player_role=field("player_role"),
                x=x, y=y,
                round_time_s=round_time_s,
                round_won=won_raw in {"1", "true", "yes"},
                player=(row.get(player_col) or "").strip() if player_col else "",
            ))
        except ValueError as exc:
            if str(exc).startswith("line "):
                raise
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
                  side: str = "", event_type: str = "",
                  player: str = "") -> list[Event]:
    """Return events matching every non-empty filter."""
    return [e for e in events
            if (not team or e.team == team)
            and (not map_name or e.map_name == map_name)
            and (not side or e.side == side)
            and (not event_type or e.event_type == event_type)
            and (not player or e.player == player)]


def _comparison_row(team: str, events: list[Event]) -> dict:
    """Summarise the most frequent zone, retaining empty samples as unknown."""
    row = {
        "team": team, "zone": None, "hits": 0, "sample": len(events),
        "hit_rounds": 0, "sample_rounds": 0, "share": None,
        "ci_low": None, "ci_high": None, "avg_time_s": None,
    }
    if not events:
        return row
    counts = Counter(e.zone for e in events)
    zone = min(counts, key=lambda name: (-counts[name], name))
    hits = [e for e in events if e.zone == zone]
    low, high = wilson_interval(len(hits), len(events))
    row.update({
        "zone": zone,
        "hits": len(hits),
        "hit_rounds": len({(e.match_id, e.round_no) for e in hits}),
        "sample_rounds": len({(e.match_id, e.round_no) for e in events}),
        "share": round(len(hits) / len(events), 3),
        "ci_low": round(low, 3),
        "ci_high": round(high, 3),
        "avg_time_s": round(sum(e.round_time_s for e in hits) / len(hits), 1),
    })
    return row


def compare_ability_across_teams(events: list[Event], ability: str = "",
                                 map_name: str = "", side: str = "") -> dict:
    """Compare each team's top zone for an ability with the pooled top zone.

    Shares describe each row's own top zone, which may differ between teams.
    Confidence interval overlap is descriptive, not a significance test.
    """
    filtered = filter_events(events, map_name=map_name, side=side)
    by_ability: dict[str, list[Event]] = defaultdict(list)
    for event in filtered:
        if event.event_type == "utility":
            by_ability[event.ability].append(event)
    abilities = [{"ability": name,
                  "teams_with_sample": len({e.team for e in group}),
                  "pooled_sample": len(group)}
                 for name, group in by_ability.items()]
    abilities.sort(key=lambda item: (-item["teams_with_sample"],
                                     -item["pooled_sample"], item["ability"]))
    if not ability and abilities:
        ability = abilities[0]["ability"]
    selected = by_ability.get(ability, [])
    by_team: dict[str, list[Event]] = defaultdict(list)
    for event in selected:
        by_team[event.team].append(event)
    pooled = _comparison_row("All teams (pooled)", selected)
    teams = []
    for team in sorted({e.team for e in filtered}):
        row = _comparison_row(team, by_team.get(team, []))
        if row["share"] is None or pooled["share"] is None:
            row["delta_vs_pooled"] = None
            row["ci_overlaps_pooled"] = None
        else:
            row["delta_vs_pooled"] = round(row["share"] - pooled["share"], 3)
            row["ci_overlaps_pooled"] = (
                row["ci_low"] <= pooled["ci_high"]
                and pooled["ci_low"] <= row["ci_high"])
        teams.append(row)
    return {"ability": ability, "map": map_name, "side": side,
            "abilities": abilities, "teams": teams, "pooled": pooled}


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
        # Alphabetical tie-break (unified across tools).
        zone, hits = sorted(counts.items(),
                            key=lambda kv: (-kv[1], kv[0]))[0]
        low, high = wilson_interval(hits, len(group))
        zone_events = [e for e in group if e.zone == zone]
        tendencies.append({
            "ability": ability,
            "zone": zone,
            "hits": hits,
            "sample": len(group),
            # Denominator clarity: share is event-based; distinct rounds
            # are reported separately so same-round duplicates are visible.
            "hit_rounds": len({(e.match_id, e.round_no)
                                for e in zone_events}),
            "sample_rounds": len({(e.match_id, e.round_no) for e in group}),
            "players": sorted({e.player for e in zone_events if e.player}),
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


def _finite_number(value: object, name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be finite and numeric") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} must be finite and numeric")
    return number


def shrunk_share(hits: float, sample: float, prior_share: float,
                 prior_strength: float = 20.0) -> float:
    """Return the empirical-Bayes share estimate for one tendency."""
    hits = _finite_number(hits, "hits")
    sample = _finite_number(sample, "sample")
    prior_share = _finite_number(prior_share, "prior_share")
    prior_strength = _finite_number(prior_strength, "prior_strength")
    if sample < 0 or hits < 0 or hits > sample:
        raise ValueError("hits and sample must satisfy 0 <= hits <= sample")
    if not 0 <= prior_share <= 1:
        raise ValueError("prior_share must be between 0 and 1")
    if prior_strength <= 0:
        raise ValueError("prior_strength must be positive")
    if sample == 0:
        return prior_share
    return (hits + prior_strength * prior_share) / (sample + prior_strength)


def rank_tendencies_shrunk(tendencies: list[dict],
                           league_shares: dict | None = None,
                           prior_strength: float = 20.0) -> list[dict]:
    """Return copied tendencies ranked by prior-shrunk share.

    ``league_shares`` may map ``(ability, zone)`` pairs to league shares.
    Missing priors use the mean share across the supplied tendencies.
    """
    if not tendencies:
        return []
    if league_shares is not None and not isinstance(league_shares, dict):
        raise ValueError("league_shares must be a mapping")

    try:
        shares = [_finite_number(tendency["share"], "share")
                  for tendency in tendencies]
    except KeyError as exc:
        raise ValueError(f"missing tendency field: {exc.args[0]}") from exc
    fallback_prior = sum(shares) / len(tendencies)
    ranked = []
    for tendency in tendencies:
        copied = dict(tendency)
        try:
            key = (tendency["ability"], tendency["zone"])
            league_prior = (league_shares.get(key)
                            if league_shares is not None else None)
            prior = (fallback_prior if league_prior is None else
                     _finite_number(league_prior, "league share"))
            estimate = shrunk_share(
                tendency["hits"], tendency["sample"], prior, prior_strength)
        except KeyError as exc:
            raise ValueError(f"missing tendency field: {exc.args[0]}") from exc
        copied["prior_share"] = prior
        copied["shrunk_share"] = round(estimate, 3)
        ranked.append(copied)

    raw_order = sorted(
        range(len(ranked)),
        key=lambda index: (-_finite_number(ranked[index]["share"], "share"),
                           -_finite_number(ranked[index]["sample"], "sample"),
                           ranked[index]["ability"], ranked[index]["zone"]))
    for rank, index in enumerate(raw_order, start=1):
        ranked[index]["raw_rank"] = rank

    ranked.sort(key=lambda tendency: (
        -tendency["shrunk_share"],
        -_finite_number(tendency["sample"], "sample"),
        tendency["ability"], tendency["zone"]))
    for rank, tendency in enumerate(ranked, start=1):
        tendency["shrunk_rank"] = rank
    return ranked


def sector_cell(zone: str) -> tuple[int, int] | None:
    """Return the zero-based column and row for an exact sector name."""
    if (isinstance(zone, str) and len(zone) == 9 and zone.startswith("Sector ")
            and zone[7] in "ABC" and zone[8] in "123"):
        return (ord(zone[7]) - ord("A"), int(zone[8]) - 1)
    return None


def replay_timeline(tendencies: list[dict], duration_s: float = 100.0) -> dict:
    """Build a synthetic timeline from aggregate mean cast times, not a round."""
    try:
        duration_s = float(duration_s)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("duration_s must be positive and finite") from exc
    if not math.isfinite(duration_s) or duration_s <= 0:
        raise ValueError("duration_s must be positive and finite")

    events = []
    for tendency in tendencies:
        for field in ("ability", "zone", "avg_time_s"):
            if field not in tendency:
                raise ValueError(f"missing {field}")
        try:
            avg_time_s = float(tendency["avg_time_s"])
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("avg_time_s must be non-negative and finite") from exc
        if not math.isfinite(avg_time_s) or avg_time_s < 0:
            raise ValueError("avg_time_s must be non-negative and finite")
        cell = sector_cell(tendency["zone"])
        events.append({
            "t_s": min(duration_s, max(0.0, avg_time_s)),
            "ability": tendency["ability"],
            "zone": tendency["zone"],
            "hits": tendency["hits"],
            "sample": tendency["sample"],
            "share": tendency["share"],
            "sector_cell": list(cell) if cell is not None else None,
        })
    events.sort(key=lambda event: (event["t_s"], event["ability"]))
    return {"duration_s": duration_s, "source_kind": "aggregate_mean_cast_times",
            "is_real_round": False, "events": events}


def events_visible_at(timeline: dict, t_s: float) -> list[dict]:
    """Return aggregate-derived events visible at the inclusive scrub time."""
    if not math.isfinite(t_s):
        raise ValueError("t_s must be finite")
    return [event for event in timeline["events"] if event["t_s"] <= t_s]


def series_key(match_id: str) -> str:
    """Series identifier inside a match_id (GRID ids embed the series)."""
    parts = match_id.split("-")
    return parts[1] if len(parts) > 2 and parts[0] == "grid" else match_id


def holdout_validation(events: list[Event], side: str = "",
                       train_series: int = 10, top_n: int = 5,
                       train_series_ids: list[str] | None = None,
                       holdout_series_ids: list[str] | None = None) -> dict:
    """Chronological holdout: freeze tendencies on early series, test late.

    Observed series for the selected side are ordered by their numeric GRID
    id (chronological for the starter data). Tendencies are selected on the
    first ``train_series`` series only, then the same (ability, zone) share
    is measured on the remaining series without retuning — so a habit that
    was noise in training visibly fails instead of being re-picked. Also
    reports the round-opportunity denominator: in how many observed rounds
    on this side the cast happened at all. Rounds without any events cannot
    be counted.

    Callers that know the true chronological (started_at) order may pass
    ``train_series_ids``/``holdout_series_ids`` explicitly instead; the
    split is then used exactly as given.
    """
    if train_series < 0:
        raise ValueError("train_series must be non-negative")
    observed = [e for e in events if not side or e.side == side]
    util = [e for e in observed if e.event_type == "utility"]
    if train_series_ids is not None or holdout_series_ids is not None:
        train_ids = list(train_series_ids or [])
        hold_ids = list(holdout_series_ids or [])
        if set(train_ids) & set(hold_ids):
            raise ValueError("train/holdout series overlap")
        series = train_ids + hold_ids
    else:
        series = sorted({series_key(e.match_id) for e in observed},
                        key=lambda s: (len(s), s))
        if len(series) <= train_series:
            return {"side": side, "series": series, "train_series": series,
                    "holdout_series": [], "results": []}
        train_ids, hold_ids = series[:train_series], series[train_series:]
    train_id_set, hold_id_set = set(train_ids), set(hold_ids)
    train = [e for e in util if series_key(e.match_id) in train_id_set]
    hold = [e for e in util if series_key(e.match_id) in hold_id_set]
    eligible_rounds = {(e.match_id, e.round_no) for e in observed}
    results = []
    for tendency in zone_tendencies(train, top_n=top_n):
        ability, zone = tendency["ability"], tendency["zone"]
        hold_ability = [e for e in hold if e.ability == ability]
        hold_hits = [e for e in hold_ability if e.zone == zone]
        per_series = []
        for sid in series:
            group = [e for e in util if e.ability == ability
                     and series_key(e.match_id) == sid]
            if group:
                per_series.append({
                    "series": sid,
                    "hits": sum(1 for e in group if e.zone == zone),
                    "sample": len(group),
                })
        cast_rounds = {(e.match_id, e.round_no) for e in util
                       if e.ability == ability and e.zone == zone}
        low, high = wilson_interval(len(hold_hits), len(hold_ability))
        results.append({
            "ability": ability, "zone": zone,
            "train_hits": tendency["hits"], "train_sample": tendency["sample"],
            "train_share": tendency["share"],
            "holdout_hits": len(hold_hits),
            "holdout_sample": len(hold_ability),
            "holdout_share": round(len(hold_hits) / len(hold_ability), 3)
            if hold_ability else None,
            "holdout_ci_low": round(low, 3) if hold_ability else None,
            "holdout_ci_high": round(high, 3) if hold_ability else None,
            "series_with_habit_majority": sum(
                1 for p in per_series if p["hits"] * 2 > p["sample"]),
            "series_observed": len(per_series),
            "per_series": per_series,
            "cast_rounds": len(cast_rounds),
            "eligible_rounds": len(eligible_rounds),
        })
    return {"side": side, "series": series, "train_series": train_ids,
            "holdout_series": hold_ids, "results": results}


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
                f"{t['hits']}/{t['sample']} events "
                f"({t.get('hit_rounds', t['hits'])} distinct rounds) "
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


def operator_profiles_by_player(events: list[Event]) -> list[dict]:
    """Per-player Operator profiles; empty when no player identity.

    Never invents identity: events without a player name are excluded
    here and remain visible only in the role-level aggregate profile.
    """
    by_player: dict[str, list[Event]] = defaultdict(list)
    for e in events:
        if e.event_type == "operator" and e.player:
            by_player[e.player].append(e)
    profiles = []
    for player, group in by_player.items():
        profile = operator_profile(group)
        profile["player"] = player
        profile["team"] = Counter(e.team for e in group).most_common(1)[0][0]
        profile["role"] = Counter(
            e.player_role for e in group).most_common(1)[0][0]
        profiles.append(profile)
    profiles.sort(key=lambda p: p["sample"], reverse=True)
    return profiles


def self_scout(tendencies: list[dict], profile: dict) -> list[str]:
    """Predictability risks in OUR OWN habits (self-scouting mode).

    Same evidence bar as anti-strat, framed as what an opponent who
    scouted us would exploit, plus a concrete variation to practise.
    """
    risks: list[str] = []
    for t in tendencies:
        if t["share"] >= 0.45 and t["sample"] >= 12:
            risks.append(
                f"Predictable: our {t['ability']} sits in {t['zone']} in "
                f"{t['hits']}/{t['sample']} events ({t['share']:.0%}, "
                f"95% CI {t['ci_low']:.0%}-{t['ci_high']:.0%}). An opponent "
                f"who scouted us will pre-clear {t['zone']} around "
                f"t+{t['avg_time_s']:.0f}s. Practise a second setup and "
                "vary timing before this becomes a free read.")
    if profile.get("sample", 0) >= 10:
        top = profile["top_zones"][0]
        if top["share"] >= 0.4 or profile["early_share"] >= 0.5:
            risks.append(
                f"Operator tell: our {profile['primary_role']} holds "
                f"{top['zone']} in {top['share']:.0%} of Operator rounds, "
                f"early peek {profile['early_share']:.0%} "
                f"({profile['style']}). Rotate the opening angle and mix "
                "in late setups so the first 20 seconds stop being free "
                "information.")
    if not risks:
        risks.append("No self-tendency clears the predictability bar yet "
                     "(>=45% share over >=12 samples). Keep varying "
                     "setups; re-check after more matches.")
    return risks


def _confidence_label(tendency: dict) -> str:
    """Plain-language confidence from sample size and CI width."""
    width = tendency["ci_high"] - tendency["ci_low"]
    if tendency["sample"] >= 50 and width <= 0.25:
        return "high"
    if tendency["sample"] >= 12 and width <= 0.40:
        return "medium"
    return "low"


def tactical_brief_card(tendencies: list[dict], profile: dict,
                        mode: str = "opponent") -> dict:
    """One-screen coach decision card: top tendencies -> actions.

    Rule-based only (no model): each of the top three tendencies gets a
    concrete adjustment, its evidence and confidence, and a low-sample
    warning when the numbers are thin. Self-scout weaknesses are always
    included so a coach sees both sides of the same evidence.
    """
    top = []
    warnings: list[str] = []
    # Rank decision-ready habits first: a thin-sample 80% must not
    # outrank a high-sample tendency that clears the evidence bar.
    ranked = sorted(
        tendencies,
        key=lambda t: (t["share"] >= 0.45 and t["sample"] >= 12,
                       t["share"], t["sample"]),
        reverse=True)
    for t in ranked[:3]:
        confidence = _confidence_label(t)
        warning = ""
        if t["sample"] < 30:
            warning = (f"Low sample ({t['sample']} events): treat as a "
                       "hypothesis, scout more rounds before committing.")
            warnings.append(f"{t['ability']} in {t['zone']}: {warning}")
        elif t["ci_high"] - t["ci_low"] > 0.30:
            warning = "Wide confidence interval: share is imprecise."
            warnings.append(f"{t['ability']} in {t['zone']}: {warning}")
        if mode == "self":
            action = (f"Vary the {t['ability']} setup away from {t['zone']} "
                      f"and shift timing from ~t+{t['avg_time_s']:.0f}s; "
                      "practise a second setup.")
        else:
            action = (f"Pre-clear {t['zone']} with recon/flash around "
                      f"t+{t['avg_time_s']:.0f}s before committing.")
        top.append({
            "ability": t["ability"],
            "zone": t["zone"],
            "hits": t["hits"],
            "sample": t["sample"],
            "hit_rounds": t.get("hit_rounds", t["hits"]),
            "share": t["share"],
            "ci_low": t["ci_low"],
            "ci_high": t["ci_high"],
            "confidence": confidence,
            "action": action,
            "warning": warning,
        })
    adjustments = [item["action"] for item in top
                   if item["share"] >= 0.45 and item["sample"] >= 12]
    if profile.get("sample", 0) >= 10 and profile.get("top_zones"):
        zone = profile["top_zones"][0]
        if mode == "self":
            adjustments.append(
                f"Rotate our Operator opening angle away from "
                f"{zone['zone']} ({zone['share']:.0%}) and mix late setups; "
                f"early peek is {profile['early_share']:.0%}.")
        else:
            adjustments.append(
                f"Default with utility first into {zone['zone']}: Operator "
                f"holds it in {zone['share']:.0%} of rounds, early peek "
                f"{profile['early_share']:.0%} ({profile['style']}).")
    if not adjustments:
        adjustments.append(
            "No adjustment clears the evidence bar yet "
            "(>=45% share over >=12 events); keep scouting.")
    return {
        "mode": mode,
        "top_tendencies": top,
        "adjustments": adjustments,
        "warnings": warnings,
        "self_scout_weaknesses": self_scout(tendencies, profile),
    }


def analyze(events: list[Event], team: str = "", map_name: str = "",
            side: str = "", player: str = "", mode: str = "opponent",
            ability: str = "") -> dict:
    """Full coach report for one filter selection, JSON-serialisable.

    mode="opponent" yields anti-strat calls; mode="self" yields
    predictability risks for our own team (self-scouting).
    """
    if mode not in {"opponent", "self"}:
        raise ValueError("mode must be 'opponent' or 'self'")
    selected = filter_events(events, team=team, map_name=map_name, side=side,
                             player=player)
    utility = [e for e in selected if e.event_type == "utility"]
    tendencies = zone_tendencies(utility)
    profile = operator_profile(selected)
    rounds = {(e.match_id, e.round_no) for e in selected}
    return {
        "filters": {"team": team, "map": map_name, "side": side,
                    "player": player, "mode": mode, "ability": ability},
        "evidence": {
            "events": len(selected),
            "rounds": len(rounds),
            "matches": len({e.match_id for e in selected}),
            "utility_events": len(utility),
            "operator_events": profile.get("sample", 0),
        },
        "zones": zones_for(map_name),
        "heatmap": heatmap_grid(utility),
        "operator_points": [{"x": e.x, "y": e.y, "zone": e.zone,
                             "time_s": e.round_time_s}
                            for e in selected if e.event_type == "operator"],
        "tendencies": tendencies,
        "tendencies_shrunk": rank_tendencies_shrunk(tendencies),
        "cross_team_comparison": compare_ability_across_teams(
            events, ability=ability, map_name=map_name, side=side),
        "operator_profile": profile,
        "operator_profiles_by_player": operator_profiles_by_player(selected),
        "has_player_identity": any(e.player for e in selected),
        "anti_strat": (self_scout(tendencies, profile) if mode == "self"
                       else anti_strat(tendencies, profile)),
        "brief_card": tactical_brief_card(tendencies, profile, mode=mode),
        "methodology_note": (
            "Shares are event-based (hits/sample events); distinct-round "
            "counts are shown alongside. Wilson 95% CI; recommendations "
            "require >=45% share over >=12 events and are hypotheses to "
            "validate, not certainties. Shrunk tendencies use empirical-Bayes "
            "priors to rank habits without changing the raw shares."),
    }


def facets(events: list[Event]) -> dict:
    """Distinct filter values present in a dataset."""
    return {
        "teams": sorted({e.team for e in events}),
        "maps": sorted({e.map_name for e in events}),
        "sides": sorted({e.side for e in events}),
        "players": sorted({e.player for e in events if e.player}),
    }
