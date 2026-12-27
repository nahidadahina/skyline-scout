#!/usr/bin/env python3
"""Opponent Utility Clock (round 20, GPT-proposed design).

Design credit: external GPT reviewer (relay-claimed gpt-6.3-astra)
proposed this lever, thresholds and ship gates; implemented and
verified here. GPT forecast before implementation: 35-100 evaluated
clocks, league coverage 35-48%, personalized 46-59%, holdout lift
+7 to +13pp, ~55-65% chance of passing all gates.

Question: does an opponent-specific 6-second timing window capture
more opening utility casts (first cast per team/round/ability within
30s of freezetime end, grouped by team x map x side x ability x
cast-origin sector) than an equally sized league-standard window
(same map/side/ability/sector, other teams)? Decision enabled: when
to rehearse a response, not just what to anticipate. Timing is
conditional on the cast occurring from that sector; occurrence
tendency is reported separately elsewhere. Cast origin, not landing.

Frozen method: 126 eligible slices, chronological split as corpus.py
(first ceil(2n/3) series train). Windows [s, s+6) for integer s in
0..24, ties earliest start. Freeze candidates with >=20 train obs
across >=3 series, >=50 league train obs, personalized train
coverage >=50%, train advantage >=15pp. Holdout: clocks with >=5
holdout obs evaluated; primary metric macro-averaged paired coverage
difference; 5,000 series-cluster bootstrap replicates (seed 20020).
Ship gates (GPT): >=25 evaluated clocks, >=8 opponents, >=250
holdout obs, lift >=8pp, bootstrap CI lower >0, >=55% clocks beat
league. Aggregates only; raw GRID data stays outside the repo.
"""
from __future__ import annotations
import argparse, json, math, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from corpus import load_meta, sector
from grid_adapter import SIDE_MAP, load_supplement, normalise, stream_zst, _ts

ROOT = Path(__file__).resolve().parent.parent
MIN_SLICE_SERIES = 8
MAX_T = 30.0
WIN = 6
KEYS = ("player-used-ability", "game-started-round", "round-ended-freezetime")

def best_window(times):
    best_s, best_c = 0, -1
    for s in range(0, 25):
        c = sum(1 for t in times if s <= t < s + WIN)
        if c > best_c:
            best_s, best_c = s, c
    return best_s, (best_c / len(times) if times else 0.0)

def coverage(times, s):
    return sum(1 for t in times if s <= t < s + WIN) / len(times) if times else 0.0

def parse_series(data_dir, series_id):
    positions = load_supplement(data_dir, series_id)
    rounds = defaultdict(dict)  # (team,map,side,game,round) -> ability -> (t,sector)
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
                    if seg.get("type") == "round" and seg.get("started") and not seg.get("finished"):
                        round_no = seg.get("sequenceNumber", round_no + 1)
                live_start = None
            elif kind == "round-ended-freezetime":
                live_start = when
            elif kind == "player-used-ability" and cur_map and bounds and live_start is not None:
                state = event["actor"].get("state", {})
                if state.get("name") is None:
                    continue
                t = when - live_start
                if t < 0 or t >= MAX_T:
                    continue
                pos = positions.get(event["id"]) or state.get("game", {}).get("position")
                if not pos:
                    continue
                x, y = normalise(pos["x"], pos["y"], bounds)
                key = (str(state.get("teamId")), cur_map,
                       SIDE_MAP.get(state.get("side", ""), "defense"),
                       game_id, round_no)
                ability = event["target"]["id"]
                cur = rounds[key].get(ability)
                if cur is None or t < cur[0]:
                    rounds[key][ability] = (t, sector(x, y))
    obs = defaultdict(list)  # (team,map,side,ability,sector) -> [(series,t)]
    for (team, map_name, side, _g, _r), abilities in rounds.items():
        for ability, (t, sec) in abilities.items():
            obs[(team, map_name, side, ability, sec)].append((series_id, round(t, 3)))
    return {"series": series_id, "obs": { "|".join(k): v for k, v in obs.items() } }

def _task(args):
    data_dir, sid, cache_dir = args
    cache = Path(cache_dir) / f"{sid}.json" if cache_dir else None
    if cache and cache.exists():
        return {"series": sid, "obs": json.loads(cache.read_text())}
    result = parse_series(Path(data_dir), sid)
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(result["obs"]))
    return result

def build(data_dir, workers=4, cache_dir=None):
    slices, team_names, series_started = load_meta(data_dir)
    eligible = {k: v for k, v in slices.items() if len(v) >= MIN_SLICE_SERIES}
    needed = sorted({sid for v in eligible.values() for sid in v},
                    key=lambda s: (series_started[s], s))
    per_series = {}
    with Pool(workers) as pool:
        for i, result in enumerate(pool.imap_unordered(
                _task, [(str(data_dir), s, cache_dir) for s in needed]), 1):
            per_series[result["series"]] = result["obs"]
            if i % 100 == 0 or i == len(needed):
                print(f"  {i}/{len(needed)} series parsed", flush=True)
    # train/holdout ids per slice
    splits = {}
    for key, series in eligible.items():
        k = math.ceil(2 * len(series) / 3)
        splits[key] = (series[:k], series[k:])
    def collect(team_id, map_name, ids):
        out = defaultdict(list)
        for sid in ids:
            for k, v in per_series.get(sid, {}).items():
                parts = k.split("|")
                if parts[0] == team_id and parts[1] == map_name:
                    out[tuple(parts[2:])].extend(v)
        return out
    # league train pools per (map, side, ability, sector): list of (team, t)
    league = defaultdict(list)
    for (team_id, map_name), (train_ids, _h) in splits.items():
        for (side, ability, sec), obs in collect(team_id, map_name, train_ids).items():
            for _sid, t in obs:
                league[(map_name, side, ability, sec)].append((team_id, t))
    clocks = []
    for (team_id, map_name), (train_ids, hold_ids) in sorted(splits.items()):
        train = collect(team_id, map_name, train_ids)
        hold = collect(team_id, map_name, hold_ids)
        for (side, ability, sec), obs in sorted(train.items()):
            times = [t for _s, t in obs]
            if len(times) < 20 or len({s for s, _t in obs}) < 3:
                continue
            league_times = [t for tm, t in league[(map_name, side, ability, sec)] if tm != team_id]
            if len(league_times) < 50:
                continue
            p_s, p_cov = best_window(times)
            l_s, l_cov = best_window(league_times)
            if p_cov < 0.50 or (p_cov - l_cov) < 0.15:
                continue
            hold_obs = hold.get((side, ability, sec), [])
            hold_times = [t for _s, t in hold_obs]
            clocks.append({
                "team": team_names.get(team_id, team_id), "map": map_name.title(),
                "side": side, "ability": ability, "sector": sec,
                "window_s": [p_s, p_s + WIN], "league_window_s": [l_s, l_s + WIN],
                "train_n": len(times), "train_coverage": round(p_cov, 4),
                "league_train_n": len(league_times),
                "league_train_coverage": round(l_cov, 4),
                "holdout_n": len(hold_times),
                "holdout_coverage": round(coverage(hold_times, p_s), 4) if hold_times else None,
                "league_holdout_coverage": round(coverage(hold_times, l_s), 4) if hold_times else None,
                "_hold_obs": hold_obs, "_p_s": p_s, "_l_s": l_s,
            })
    evaluated = [c for c in clocks if c["holdout_n"] >= 5]
    def macro_lift(clock_list, weights=None):
        lifts = []
        for c in clock_list:
            obs = c["_hold_obs"]
            if weights is not None:
                tot = sum(weights.get(s, 0) for s, _t in obs)
                if tot < 5:
                    continue
                p = sum(weights.get(s, 0) for s, t in obs if c["_p_s"] <= t < c["_p_s"] + WIN) / tot
                l = sum(weights.get(s, 0) for s, t in obs if c["_l_s"] <= t < c["_l_s"] + WIN) / tot
            else:
                p, l = c["holdout_coverage"], c["league_holdout_coverage"]
            lifts.append(p - l)
        return (sum(lifts) / len(lifts)) if lifts else None
    lift = macro_lift(evaluated)
    cohort = sorted({s for c in evaluated for s, _t in c["_hold_obs"]})
    rng = random.Random(20020)
    draws = []
    for _ in range(5000):
        if not cohort:
            break
        weights = Counter(rng.choice(cohort) for _ in cohort)
        v = macro_lift(evaluated, weights)
        if v is not None:
            draws.append(v)
    draws.sort()
    ci = [round(draws[int(0.025 * (len(draws) - 1))], 4),
          round(draws[int(0.975 * (len(draws) - 1))], 4)] if draws else [None, None]
    total_hold = sum(c["holdout_n"] for c in evaluated)
    beat = (sum(1 for c in evaluated if c["holdout_coverage"] > c["league_holdout_coverage"])
            / len(evaluated)) if evaluated else 0.0
    gates = {
        "evaluated_clocks>=25": len(evaluated) >= 25,
        "distinct_opponents>=8": len({c["team"] for c in evaluated}) >= 8,
        "holdout_obs>=250": total_hold >= 250,
        "lift>=8pp": lift is not None and lift >= 0.08,
        "ci_lower>0": ci[0] is not None and ci[0] > 0,
        "clocks_beating_league>=55%": beat >= 0.55,
    }
    for c in clocks:
        for k in ("_hold_obs", "_p_s", "_l_s"):
            c.pop(k, None)
    clocks.sort(key=lambda c: -(c["holdout_n"]))
    return {
        "source": "GRID starter data (Sky's The Limit 2026), hackathon use only; aggregates only, no raw data",
        "design_credit": "External GPT reviewer (relay-claimed gpt-6.3-astra) proposed the lever, thresholds and ship gates; implemented and verified here. Forecast: 35-100 evaluated clocks, lift +7 to +13pp, ~55-65% pass chance.",
        "method": "First cast per team/round/ability within 30s of freezetime end, grouped team x map x side x ability x cast-origin sector; 6s windows [s,s+6) s=0..24; personalized vs league (other teams) best train window; freeze >=20 train obs/>=3 series, >=50 league obs, train coverage >=50%, advantage >=15pp; holdout clocks >=5 obs; macro-averaged paired lift; 5,000 series-cluster bootstrap.",
        "clocks_frozen": len(clocks),
        "evaluated_clocks": len(evaluated),
        "distinct_opponents": len({c["team"] for c in evaluated}),
        "holdout_obs": total_hold,
        "personalized_coverage_macro": round(sum(c["holdout_coverage"] for c in evaluated) / len(evaluated), 4) if evaluated else None,
        "league_coverage_macro": round(sum(c["league_holdout_coverage"] for c in evaluated) / len(evaluated), 4) if evaluated else None,
        "lift_pp": round(lift * 100, 2) if lift is not None else None,
        "ci95_pp": [round(ci[0] * 100, 2) if ci[0] is not None else None,
                    round(ci[1] * 100, 2) if ci[1] is not None else None],
        "clocks_beating_league_fraction": round(beat, 4),
        "ship_gates": gates,
        "verdict": "SHIP" if all(gates.values()) else "NO-SHIP",
        "clocks": clocks,
        "caveats": [
            "Timing conditional on the opening cast occurring from that sector; not occurrence probability, landing spot, visibility or safe entry.",
            "Cast-origin sectors, not landing spots; setup casts before freezetime end excluded.",
            "Best-window selection inflates train coverage; only frozen holdout lift is evidence.",
            "League pool is other eligible teams' train-period casts on the same map; chronological splits differ per slice.",
        ],
    }

def render_md(r):
    lines = [
        "# Opponent Utility Clock — when is the window?",
        "",
        "Design credit: external GPT reviewer (relay-claimed `gpt-6.3-astra`) proposed this lever, its thresholds and ship gates; implemented and verified here. GPT forecast: 35–100 evaluated clocks, holdout lift +7 to +13pp, ~55–65% pass chance.",
        "",
        "Watchcards say **what** to anticipate; the Utility Clock says **when** to rehearse the response. Does an opponent-specific 6-second timing window capture more opening casts (first cast per team/round/ability within 30s, by cast-origin sector) than an equally sized league-standard window?",
        "",
        f"- Clocks frozen: {r['clocks_frozen']}; evaluated (≥5 holdout obs): {r['evaluated_clocks']} across {r['distinct_opponents']} opponents, {r['holdout_obs']} holdout observations.",
        f"- Holdout coverage (macro): personalized **{r['personalized_coverage_macro']}** vs league **{r['league_coverage_macro']}** — lift **{r['lift_pp']}pp** (95% series-cluster bootstrap CI {r['ci95_pp']}pp); {r['clocks_beating_league_fraction']} of clocks beat league.",
        f"- **Verdict: {r['verdict']}** under predeclared gates ({'; '.join(k + '=' + str(v) for k, v in r['ship_gates'].items())}).",
        "",
        "| Team | Map | Side | Ability | Sector | Window (s) | League window | Train cov / league | Holdout cov / league (n) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for c in r["clocks"][:40]:
        lines.append(f"| {c['team']} | {c['map']} | {c['side']} | {c['ability']} | {c['sector']} | {c['window_s'][0]}–{c['window_s'][1]} | {c['league_window_s'][0]}–{c['league_window_s'][1]} | {c['train_coverage']} / {c['league_train_coverage']} | {c['holdout_coverage']} / {c['league_holdout_coverage']} ({c['holdout_n']}) |")
    lines += ["", "## Caveats", ""] + [f"- {c}" for c in r["caveats"]] + [""]
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.environ.get("STL_DATA_DIR", "../grid-starter"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--cache-dir", default=None)
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()
    report = build(data_dir, workers=args.workers, cache_dir=args.cache_dir)
    (ROOT / "docs" / "utility-clock.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    (ROOT / "docs" / "utility-clock.md").write_text(render_md(report), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("clocks_frozen", "evaluated_clocks", "distinct_opponents", "holdout_obs", "personalized_coverage_macro", "league_coverage_macro", "lift_pp", "ci95_pp", "clocks_beating_league_fraction", "ship_gates", "verdict")}, indent=1))

if __name__ == "__main__":
    main()
