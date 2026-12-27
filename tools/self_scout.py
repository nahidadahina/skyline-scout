"""Self-scout predictability review for Cloud9 and four GC teams.

Turns the frozen tendencies already published in
docs/grid-corpus-summary.json (the same aggregates behind
docs/watchcards.json and the validation reports) into a per-team
self-scout: which of *our own* cast-origin tendencies are predictable
enough that an opponent could prep for them, and what low-cost
variation a coach could drill in response.

Frozen gate (per tendency; nothing is padded to reach it):
  * train sample >= 12 and train Wilson CI low >= 50%
    (the existing watchcard evidence bar);
  * holdout sample >= 10 and holdout share >= 50%, with train
    share >= 50% -- the direction is consistent across the
    chronological split (verdict "held", not collapsed/untested);
  * >= 10 eligible observations in total (eligible = casts of that
    ability, on that side, on that map; train and holdout
    denominators are reported separately, never pooled silently);
  * a league comparator must exist (modal cast sector of all other
    teams on the same map/side/ability over the train series,
    scored on this team's holdout casts);
  * non-redundant: at most one item per (map, side, zone), keeping
    the strongest holdout CI low; qualified duplicates are listed
    as suppressed, not counted twice.

Matches/series honesty: the aggregates carry series counts per
team x map slice, but no exact per-tendency series count. The
">= 2 matches" part of the gate is therefore judged by a provable
lower bound, not an invented count: train and holdout series are
disjoint chronological sets, so a tendency with hits in both splits
was necessarily observed in at least two distinct series. The exact
count is reported as null (unverifiable from aggregates) and every
item is downgraded to that lower-bound claim.

A team needs >= 3 distinct qualifying items to pass the gate. A
team below that is labelled partial coverage and shown with only
what qualified -- the list is never padded with weaker tendencies.

Cloud9 and each GC team (G2 Gozen, Karmine Corp GC, Shopify
Rebellion Gold, FlyQuest Red) are reported separately; no pooling
across teams or cohorts. A predictable tendency is not a proven
exploitable weakness: this is descriptive, not predictive or
causal, cast origin is not landing spot or intent, and a tendency
in the league-default zone is generic predictability, not a
team-specific flaw. Aggregates only; no raw GRID data.
"""
import json
from pathlib import Path

from tools.coach_decision_sim import wilson_low

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "docs" / "grid-corpus-summary.json"
WATCHCARDS = ROOT / "docs" / "watchcards.json"

# (team, cohort) -- cohorts are labels only; teams are never pooled.
TEAMS = [
    ("Cloud9", "Cloud9"),
    ("G2 Gozen", "GC"),
    ("Karmine Corp GC", "GC"),
    ("Shopify Rebellion Gold", "GC"),
    ("FlyQuest Red", "GC"),
]

MIN_TRAIN_SAMPLE = 12
MIN_TRAIN_CI_LOW = 0.50
MIN_HOLDOUT_SAMPLE = 10
MIN_SHARE = 0.50
MIN_TOTAL_OBS = 10
MIN_ITEMS_PER_TEAM = 3


def _watchcard_keys(watchcards):
    keys = set()
    for ws in (watchcards or {}).get("worksheets", []):
        for c in ws.get("cards", []):
            keys.add((c["team"], c["map"], c["side"],
                      c["ability"], c["zone"]))
    return keys


def qualifies(row):
    """Frozen per-tendency gate (see module docstring)."""
    return (
        row["train_sample"] >= MIN_TRAIN_SAMPLE
        and row["train_ci_low"] >= MIN_TRAIN_CI_LOW
        and row["train_share"] >= MIN_SHARE
        and row["holdout_sample"] >= MIN_HOLDOUT_SAMPLE
        and (row["holdout_share"] or 0) >= MIN_SHARE
        and row["train_sample"] + row["holdout_sample"] >= MIN_TOTAL_OBS
        and row["train_hits"] > 0 and row["holdout_hits"] > 0
        and row["league_zone"] is not None
    )


def _confidence(row):
    if row["action_grade"] == "act":
        return ("stronger descriptive support (holdout CI low >= 50% "
                "over >= 20 holdout casts; action grade 'act')")
    if (row["holdout_ci_low"] or 0) >= 0.50:
        return ("moderate descriptive support (holdout CI low >= 50% "
                "but < 20 holdout casts)")
    return ("provisional (held on point estimate, but holdout CI low "
            "< 50% -- direction consistent, precision limited)")


def _comparator(row):
    same = row["league_same_zone"] is True
    gap = round(row["holdout_share"] - row["league_holdout_share"], 4)
    return {
        "league_modal_zone": row["league_zone"],
        "league_same_zone": same,
        "league_holdout_hits": row["league_holdout_hits"],
        "league_holdout_sample": row["holdout_sample"],
        "league_holdout_share": row["league_holdout_share"],
        "team_minus_league_holdout_share": gap,
        "interpretation": (
            "league-default zone: the predictability is generic, "
            "shared with other teams -- not evidence of a "
            "team-specific flaw" if same else
            "different from the league modal zone and ahead of it "
            "on holdout casts: team-specific predictability an "
            "opponent scouting this team could prep for"),
    }


def _adjustment(row):
    where = (f"{row['map']} {row['side']} {row['ability']} "
             f"from {row['zone']}")
    if row["league_same_zone"] is True:
        return (f"Drill a second cast-origin variant (or a fake) for "
                f"{where} so the league-standard default is one "
                f"option, not the only one; review in VOD whether "
                f"the origin telegraphs timing. Do not abandon a "
                f"league-standard setup on this evidence alone.")
    return (f"Prioritise variation for {where}: drill an alternate "
            f"cast origin and occasionally show the league modal "
            f"zone ({row['league_zone']}) as a change-up, since "
            f"this tendency is team-specific rather than "
            f"league-default. Confirm in VOD before changing the "
            f"default.")


def _item(row, watch_keys):
    total_hits = row["train_hits"] + row["holdout_hits"]
    total_sample = row["train_sample"] + row["holdout_sample"]
    return {
        "vulnerability": (
            f"Predictable cast origin: {row['map']} {row['side']} "
            f"{row['ability']} cast from {row['zone']}"),
        "team": row["team"], "map": row["map"], "side": row["side"],
        "ability": row["ability"], "zone": row["zone"],
        "evidence": (
            f"train {row['train_hits']}/{row['train_sample']} "
            f"({row['train_share']:.0%}, Wilson CI low "
            f"{row['train_ci_low']:.0%}); holdout "
            f"{row['holdout_hits']}/{row['holdout_sample']} "
            f"({row['holdout_share']:.0%}, Wilson CI low "
            f"{row['holdout_ci_low']:.0%}); direction consistent "
            f"(held across the chronological split)"),
        "denominator": {
            "definition": ("eligible observations = casts of this "
                           "ability on this side on this map"),
            "train_hits": row["train_hits"],
            "train_sample": row["train_sample"],
            "train_share": row["train_share"],
            "train_ci_low": round(row["train_ci_low"], 4),
            "holdout_hits": row["holdout_hits"],
            "holdout_sample": row["holdout_sample"],
            "holdout_share": row["holdout_share"],
            "holdout_ci_low": row["holdout_ci_low"],
            "holdout_ci_high": row["holdout_ci_high"],
            "total_hits": total_hits,
            "total_sample": total_sample,
        },
        "comparator": _comparator(row),
        "confidence": _confidence(row),
        "action_grade": row["action_grade"],
        "coaching_adjustment": _adjustment(row),
        "matches_gate": {
            "exact_per_tendency_series": None,
            "lower_bound_distinct_series": 2,
            "basis": ("hits in both train and holdout splits, whose "
                      "series sets are disjoint, prove observation "
                      "in >= 2 distinct series; the exact "
                      "per-tendency series count is not in the "
                      "aggregates and is not claimed"),
            "slice_series_context": {
                "series": row["series"],
                "train_series": row["train_series"],
                "holdout_series": row["holdout_series"],
            },
        },
        "in_watchcards": (row["team"], row["map"], row["side"],
                          row["ability"], row["zone"]) in watch_keys,
    }


def _rows(corpus):
    rows = []
    for sl in corpus["slices"]:
        for side, tendencies in sl["sides"].items():
            for t in tendencies:
                row = dict(t, team=sl["team"], map=sl["map"],
                           side=side, series=sl["series"],
                           train_series=sl["train_series"],
                           holdout_series=sl["holdout_series"])
                row["train_ci_low"] = wilson_low(
                    row["train_hits"], row["train_sample"])
                rows.append(row)
    return rows


def build(corpus=None, watchcards=None):
    if corpus is None:
        corpus = json.loads(CORPUS.read_text())
    if watchcards is None:
        watchcards = (json.loads(WATCHCARDS.read_text())
                      if WATCHCARDS.exists() else {})
    watch_keys = _watchcard_keys(watchcards)
    rows = _rows(corpus)
    teams = []
    for team, cohort in TEAMS:
        mine = [r for r in rows if r["team"] == team]
        qualified = [r for r in mine if qualifies(r)]
        # Non-redundant: one per (map, side, zone), strongest first.
        qualified.sort(key=lambda r: (-(r["holdout_ci_low"] or 0),
                                      -(r["train_sample"]
                                        + r["holdout_sample"]),
                                      r["map"], r["side"],
                                      r["ability"], r["zone"]))
        picks, suppressed, seen = [], [], set()
        for r in qualified:
            key = (r["map"], r["side"], r["zone"])
            if key in seen:
                suppressed.append(
                    f"{r['map']} {r['side']} {r['ability']} from "
                    f"{r['zone']} (same map/side/zone as a stronger "
                    f"kept item)")
                continue
            seen.add(key)
            picks.append(r)
        picks.sort(key=lambda r: (-(r["holdout_ci_low"] or 0),
                                  r["map"], r["side"], r["ability"]))
        items = [_item(r, watch_keys) for r in picks]
        maps = sorted({r["map"] for r in mine})
        passed = len(items) >= MIN_ITEMS_PER_TEAM
        teams.append({
            "team": team,
            "cohort": cohort,
            "gate_status": ("pass" if passed else
                            "partial coverage -- gate not met, "
                            "not padded"),
            "items": len(items),
            "coverage": {
                "maps_with_eligible_slice": maps,
                "slices_examined": len({r["map"] for r in mine}),
                "tendencies_examined": len(mine),
                "qualified_before_dedupe": len(qualified),
                "redundant_suppressed": suppressed,
                "league_default_items": sum(
                    1 for i in items
                    if i["comparator"]["league_same_zone"]),
                "team_specific_items": sum(
                    1 for i in items
                    if not i["comparator"]["league_same_zone"]),
                "note": ("only maps with an eligible corpus slice "
                         "(>= 8 series) are covered; no claim is "
                         "made for other maps"),
            },
            "vulnerabilities": items,
        })
    return {
        "source": ("docs/grid-corpus-summary.json frozen tendencies "
                   "(same aggregates as docs/watchcards.json and "
                   "the validation reports); aggregates only, no "
                   "raw GRID data"),
        "method": (
            "Per team, separately (Cloud9 and each GC team never "
            "pooled): a tendency qualifies iff train n >= 12 and "
            "train Wilson CI low >= 50%, holdout n >= 10 with "
            "train and holdout share both >= 50% (direction "
            "consistent / held), >= 10 eligible casts in total, "
            "and a league comparator exists; at most one item per "
            "(map, side, zone). A team passes with >= 3 distinct "
            "items; below that it is partial coverage, never "
            "padded. Exact per-tendency series counts are absent "
            "from the aggregates, so the >= 2 matches condition "
            "is judged by the provable lower bound (hits in both "
            "disjoint train/holdout series sets) and the exact "
            "count is reported as null."),
        "honesty": [
            "A predictable tendency is not a proven exploitable "
            "weakness; no opponent exploitation, round outcome, or "
            "coaching benefit was measured.",
            "Descriptive only: not predictive of future matches "
            "and not causal.",
            "Cast origin only (3x3 sector); landing spot and "
            "intent are not claimed -- confirm in VOD.",
            "League-default items are generic predictability "
            "shared with other teams, not team-specific flaws; "
            "only league-different items are team-specific.",
            "Side-pooled per-map aggregate files "
            "(docs/grid-*-aggregate.json) use different "
            "denominators and were not pooled with these "
            "side-specific tendencies.",
        ],
        "teams": teams,
    }


def render_md(data):
    lines = [
        "# Self-scout — our own predictable tendencies (Cloud9 + GC)",
        "",
        "What would an opponent's watchcard say about *us*? Each "
        "item below is a cast-origin tendency that cleared a frozen "
        "gate: train n >= 12 with Wilson CI low >= 50%, holdout "
        "n >= 10, train and holdout share both >= 50% (direction "
        "consistent), a league comparator, and at most one item "
        "per (map, side, zone). A team needs >= 3 distinct items; "
        "below that the coverage is labelled partial and never "
        "padded. Cloud9 and each GC team are reported separately — "
        "nothing is pooled across teams.",
        "",
        "**Honesty first:** a predictable tendency is not a proven "
        "exploitable weakness. This is descriptive, not predictive "
        "or causal; no exploitation or round outcome was measured. "
        "Cast origin (3x3 sector) is not the landing spot or "
        "intent. Items in the league-default zone are generic "
        "predictability shared with other teams, not team-specific "
        "flaws. Exact per-tendency series counts are not in the "
        "aggregates: the \"across >= 2 matches\" condition is met "
        "by a provable lower bound (hits in both the disjoint "
        "train and holdout series sets), and the exact count is "
        "not claimed.",
        "",
        "| Team | Cohort | Gate | Items | Maps covered | "
        "League-default / team-specific |",
        "|---|---|---|---:|---|---:|",
    ]
    for t in data["teams"]:
        cov = t["coverage"]
        lines.append(
            f"| {t['team']} | {t['cohort']} | {t['gate_status']} "
            f"| {t['items']} | {', '.join(cov['maps_with_eligible_slice'])} "
            f"| {cov['league_default_items']} / "
            f"{cov['team_specific_items']} |")
    lines.append("")
    for t in data["teams"]:
        cov = t["coverage"]
        lines += [
            f"## {t['team']} ({t['cohort']}) — {t['items']} items, "
            f"gate: {t['gate_status']}",
            "",
            f"Coverage: {cov['tendencies_examined']} frozen "
            f"tendencies examined over "
            f"{', '.join(cov['maps_with_eligible_slice'])} (only "
            f"maps with an eligible slice; no claim for other "
            f"maps); {cov['qualified_before_dedupe']} qualified "
            f"before de-duplication"
            + (f"; suppressed as redundant: "
               f"{'; '.join(cov['redundant_suppressed'])}."
               if cov["redundant_suppressed"] else "."),
            "",
        ]
        if not t["vulnerabilities"]:
            lines += ["No tendency cleared the gate — no "
                      "recommendation is invented.", ""]
        for i in t["vulnerabilities"]:
            d, c = i["denominator"], i["comparator"]
            lines += [
                f"- **{i['vulnerability']}.**",
                f"  Evidence: {i['evidence']}. Denominator: "
                f"{d['total_hits']}/{d['total_sample']} eligible "
                f"casts in total ({d['definition']}); train and "
                f"holdout denominators kept separate above. "
                f"Matches: >= 2 distinct series by lower bound "
                f"(exact count not in aggregates; slice context "
                f"{i['matches_gate']['slice_series_context']['series']} "
                f"series).",
                f"  Comparator: league modal zone "
                f"{c['league_modal_zone']}, league holdout "
                f"{c['league_holdout_hits']}/"
                f"{c['league_holdout_sample']} "
                f"({c['league_holdout_share']:.0%}), team minus "
                f"league {c['team_minus_league_holdout_share']:+.0%} "
                f"— {c['interpretation']}.",
                f"  Confidence: {i['confidence']}.",
                f"  Coaching adjustment: {i['coaching_adjustment']}",
            ]
        lines.append("")
    lines += [
        "Source: docs/grid-corpus-summary.json frozen tendencies "
        "(same aggregates as docs/watchcards.json and the "
        "validation reports), regenerated deterministically by "
        "tools/self_scout.py into docs/self-scout.json. "
        "Side-pooled docs/grid-*-aggregate.json files use "
        "different denominators and were not pooled in.",
        "",
    ]
    return "\n".join(lines)


def main():
    data = build()
    (ROOT / "docs" / "self-scout.json").write_text(
        json.dumps(data, indent=2) + "\n")
    (ROOT / "docs" / "self-scout.md").write_text(render_md(data))
    print([(t["team"], t["items"], t["gate_status"])
           for t in data["teams"]])


if __name__ == "__main__":
    main()
