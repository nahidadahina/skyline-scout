"""Team-specific net-contribution audit + failure-case selection.

PREDECLARED RULES (written before this script was first run):

Team-specific contribution (K=3 picks, not candidate-level reliability)
    - Same frozen pool as prep-budget: 126 slices x 10 candidates,
      K=3 filled slots, 378 allocated slots per policy. Naive ranks by
      train share; Scout ranks by train Wilson CI low (z=1.96); ties by
      side/ability/zone alphabetical. Reproduction gate: naive
      151/66/161, Scout 253/39/86 held/collapsed/untested.
    - Cohort label (same definition as distinctiveness-audit):
      team_specific = league_same_zone is False (team modal cast-origin
      zone differs from other teams' modal zone, same map/side/ability,
      league modal from train series); league_default = True;
      league_unknown = None. Unknown is never merged into either.
    - CRITICAL label-availability boundary: in the frozen aggregate,
      league fields are populated only when the tendency has a holdout
      sample (tools/corpus.py), so every labelled pick is holdout-tested
      by construction and every untested pick is labelled unknown. This
      audit is therefore retrospective slot accounting with a
      post-hoc label, NOT a pre-freeze observable composition, and the
      labelled team-specific share of all 378 slots is a floor, not the
      true pre-freeze share. Report both denominators: all 378
      allocated slots and tested picks only.
    - Per policy x cohort: selected slots, share of 378, held /
      collapsed / untested, held among tested, yield contribution
      (held/378, in pp), share of the policy's held reads.
    - Net contribution vs naive, by cohort: Scout held minus naive
      held in that cohort (pp of 378 and share of the total +102).
      Cohorts sum to the total by accounting identity. This is slot
      accounting across two different selections, not a causal claim
      that specific reads were converted.
    - Also report: candidate-pool cohort base rates (1,260), slices
      containing >=1 labelled team-specific Scout pick, and the
      evidence-qualified subset (Wilson CI low >= 50%, n >= 12) among
      Scout's labelled team-specific picks.
    - Distinct from distinctiveness-audit, which measures candidate-
      level held rates over all 1,260 tendencies (79.7% vs 31.6%
      among tested); this audit measures what the final 3 slots
      actually contain and where the +102 net held slots sit.

Failure-case selection (from the 4 paired-ledger negative slices)
    - Negative slice: Scout held < naive held at K=3.
    - Declared rule, applied mechanically: largest naive-minus-Scout
      held gap first; tie-break by more Scout collapsed picks, then
      fewer naive collapsed picks, then team A-Z, then map A-Z.
    - The selected case is the worst-gap negative slice, labelled as
      such -- representative of how the ranking can fail, not of a
      typical slice (78 wins / 44 ties / 4 losses overall). All four
      negative gaps are disclosed in the JSON.

Outputs: docs/team-specific-contribution.json/.md and
docs/failure-case.json (facts for the hand-written failure-case.md).
Aggregates only; no raw GRID data. Cast origin, not landing spot.
Run: python3 tools/team_specific_contribution.py
"""
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "grid-corpus-summary.json"
K = 3


def wilson_low(hits, n, z=1.96):
    if not n:
        return 0.0
    p = hits / n
    den = 1 + z * z / n
    centre = p + z * z / (2 * n)
    spread = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - spread) / den


def load_groups():
    data = json.loads(SOURCE.read_text())
    groups = defaultdict(list)
    for sl in data["slices"]:
        for side, tendencies in sl["sides"].items():
            for t in tendencies:
                row = dict(t, team=sl["team"], map=sl["map"], side=side)
                row["train_ci_low"] = wilson_low(
                    row["train_hits"], row["train_sample"])
                groups[(sl["team"], sl["map"])].append(row)
    return dict(sorted(groups.items()))


def _tie(r):
    return (r["side"], r["ability"], r["zone"])


def rank_naive(rows):
    return sorted(rows, key=lambda r: (-r["train_share"],
                                       -r["train_sample"], _tie(r)))


def rank_scout(rows):
    return sorted(rows, key=lambda r: (-r["train_ci_low"],
                                       -r["train_sample"],
                                       -r["train_share"], _tie(r)))


def cohort(r):
    if r["league_same_zone"] is False:
        return "team_specific"
    if r["league_same_zone"] is True:
        return "league_default"
    return "league_unknown"


COHORTS = ("team_specific", "league_default", "league_unknown")


def tally(rows, allocated, policy_held):
    held = sum(r["verdict"] == "held" for r in rows)
    collapsed = sum(r["verdict"] == "collapsed" for r in rows)
    tested = held + collapsed
    return {
        "selected": len(rows),
        "share_of_allocated": round(len(rows) / allocated, 4)
        if allocated else None,
        "held": held,
        "collapsed": collapsed,
        "untested": len(rows) - tested,
        "tested": tested,
        "held_among_tested": round(held / tested, 4) if tested else None,
        "yield_contribution_pp": round(held / allocated * 100, 2)
        if allocated else None,
        "share_of_policy_held": round(held / policy_held, 4)
        if policy_held else None,
    }


def pick_detail(r):
    return {
        "side": r["side"], "ability": r["ability"], "zone": r["zone"],
        "cohort": cohort(r),
        "train_hits": r["train_hits"], "train_sample": r["train_sample"],
        "train_share": r["train_share"],
        "train_wilson_ci_low": round(r["train_ci_low"], 4),
        "holdout_hits": r["holdout_hits"],
        "holdout_sample": r["holdout_sample"],
        "holdout_share": r["holdout_share"],
        "verdict": r["verdict"],
        "league_zone": r["league_zone"],
    }


def build():
    groups = load_groups()
    allocated = K * len(groups)
    picks = {
        "naive_frequency": [r for rows in groups.values()
                            for r in rank_naive(rows)[:K]],
        "scout_evidence_wilson": [r for rows in groups.values()
                                  for r in rank_scout(rows)[:K]],
    }
    for name, expected in (("naive_frequency", (151, 66, 161)),
                           ("scout_evidence_wilson", (253, 39, 86))):
        got = tuple(sum(r["verdict"] == v for r in picks[name])
                    for v in ("held", "collapsed", "untested"))
        if got != expected:
            raise SystemExit(f"reproduction gate failed {name}: {got}")

    policies = {}
    for name, sel in picks.items():
        policy_held = sum(r["verdict"] == "held" for r in sel)
        tested = sum(r["verdict"] != "untested" for r in sel)
        entry = {"allocated_slots": allocated, "held": policy_held,
                 "tested_picks": tested, "cohorts": {}}
        for c in COHORTS:
            rows = [r for r in sel if cohort(r) == c]
            t = tally(rows, allocated, policy_held)
            t["share_of_tested_picks"] = round(
                t["tested"] / tested, 4) if tested else None
            entry["cohorts"][c] = t
        policies[name] = entry

    net = {}
    total_net = (policies["scout_evidence_wilson"]["held"]
                 - policies["naive_frequency"]["held"])
    for c in COHORTS:
        s = policies["scout_evidence_wilson"]["cohorts"][c]
        n = policies["naive_frequency"]["cohorts"][c]
        net[c] = {
            "selected_diff": s["selected"] - n["selected"],
            "held_diff_slots": s["held"] - n["held"],
            "yield_diff_pp": round((s["held"] - n["held"])
                                   / allocated * 100, 2),
            "share_of_total_net_held": round(
                (s["held"] - n["held"]) / total_net, 4)
            if total_net else None,
        }

    pool_rows = [r for rows in groups.values() for r in rows]
    pool = {c: tally([r for r in pool_rows if cohort(r) == c],
                     len(pool_rows),
                     sum(r["verdict"] == "held" for r in pool_rows))
            for c in COHORTS}

    scout_specific = [r for r in picks["scout_evidence_wilson"]
                      if cohort(r) == "team_specific"]
    qualified_specific = [r for r in scout_specific
                          if r["train_ci_low"] >= 0.50
                          and r["train_sample"] >= 12]
    slices_with_specific = len({(r["team"], r["map"])
                                for r in scout_specific})

    # Failure-case selection, declared rule above.
    negatives = []
    for (team, map_name), rows in groups.items():
        naive_picks = rank_naive(rows)[:K]
        scout_picks = rank_scout(rows)[:K]
        nh = sum(r["verdict"] == "held" for r in naive_picks)
        sh = sum(r["verdict"] == "held" for r in scout_picks)
        if sh < nh:
            negatives.append({
                "team": team, "map": map_name,
                "naive_held": nh, "scout_held": sh,
                "gap_naive_minus_scout": nh - sh,
                "naive_collapsed": sum(r["verdict"] == "collapsed"
                                       for r in naive_picks),
                "scout_collapsed": sum(r["verdict"] == "collapsed"
                                       for r in scout_picks),
                "naive_untested": sum(r["verdict"] == "untested"
                                      for r in naive_picks),
                "scout_untested": sum(r["verdict"] == "untested"
                                      for r in scout_picks),
                "naive_picks": [pick_detail(r) for r in naive_picks],
                "scout_picks": [pick_detail(r) for r in scout_picks],
                "all_candidates": [pick_detail(r) for r in
                                   sorted(rows, key=_tie)],
            })
    negatives.sort(key=lambda x: (-x["gap_naive_minus_scout"],
                                  -x["scout_collapsed"],
                                  x["naive_collapsed"],
                                  x["team"], x["map"]))
    if len(negatives) != 4:
        raise SystemExit(f"expected 4 negative slices, got {len(negatives)}")

    contribution = {
        "status": "predeclared rules in "
                  "tools/team_specific_contribution.py docstring, written "
                  "before first run",
        "source": "docs/grid-corpus-summary.json aggregates only; "
                  "no raw GRID data",
        "slices": len(groups), "k": K,
        "allocated_slots_per_policy": allocated,
        "label_availability_boundary": "league fields populated only "
            "when holdout_sample > 0 in the frozen aggregate; labelled "
            "picks are tested by construction, untested picks are "
            "league_unknown; retrospective accounting, not a pre-freeze "
            "observable composition",
        "candidate_pool": pool,
        "policies": policies,
        "net_scout_minus_naive_by_cohort": net,
        "total_net_held_slots": total_net,
        "scout_team_specific_extra": {
            "slices_with_at_least_one_labelled_team_specific_pick":
                slices_with_specific,
            "evidence_qualified_among_scout_team_specific":
                tally(qualified_specific, allocated,
                      policies["scout_evidence_wilson"]["held"]),
        },
        "caveats": [
            "Retrospective slot accounting on a reused holdout with a "
            "post-hoc cohort label; not causal attribution.",
            "Different modal cast-origin zone is not tactical "
            "uniqueness, intent, landing spot, or coaching value.",
            "Validated yield is not win rate or coach adoption.",
            "Untested stays in the 378 denominator; unknown, not failure.",
        ],
    }
    failure = {
        "selection_rule": "negative slices (Scout held < naive held); "
            "largest naive-minus-Scout held gap, then more Scout "
            "collapsed, then fewer naive collapsed, then team A-Z, "
            "then map A-Z; worst-gap case, not a typical slice",
        "negative_slices_total": len(negatives),
        "negative_gaps": [x["gap_naive_minus_scout"] for x in negatives],
        "selected": negatives[0],
        "all_negative_slices_summary": [
            {k: x[k] for k in ("team", "map", "naive_held", "scout_held",
                               "gap_naive_minus_scout", "naive_collapsed",
                               "scout_collapsed", "naive_untested",
                               "scout_untested")}
            for x in negatives],
    }
    return contribution, failure


def pct(x):
    return "n/a" if x is None else f"{x:.1%}"


LABELS = {"team_specific": "Team-specific (different zone)",
          "league_default": "League-default (same zone)",
          "league_unknown": "League-unknown (incl. all untested)"}


def render_md(d):
    scout = d["policies"]["scout_evidence_wilson"]
    naive = d["policies"]["naive_frequency"]
    net = d["net_scout_minus_naive_by_cohort"]
    ss = scout["cohorts"]["team_specific"]
    sn = naive["cohorts"]["team_specific"]
    extra = d["scout_team_specific_extra"]
    qual = extra["evidence_qualified_among_scout_team_specific"]
    lines = [
        "# Team-specific net-contribution audit — what the final 3 slots contain",
        "",
        "Predeclared before running (full rules in the docstring of "
        "`tools/team_specific_contribution.py`). This is **not** the "
        "distinctiveness audit: that measures candidate-level held "
        "rates over all 1,260 tendencies (league-default 349/438 = "
        "79.7% vs team-specific 66/209 = 31.6% among tested). This "
        "audit measures the final K=3 selections themselves — 378 "
        "allocated slots per policy over 126 slices — and where the "
        "+102 net held slots versus naive frequency ranking sit by "
        "cohort. Cohort = league_same_zone (False team-specific / True "
        "league-default / None league-unknown, never merged).",
        "",
        "**Label-availability boundary (read first):** in the frozen "
        "aggregate, league fields are populated only when a tendency "
        "has a holdout sample, so every labelled pick is holdout-tested "
        "by construction and every untested pick falls in "
        "league-unknown. The labelled team-specific share of all 378 "
        "slots is therefore a retrospective floor, not a pre-freeze "
        "observable composition; the tested-picks denominator is given "
        "alongside. This is slot accounting, not causal attribution.",
        "",
        "## Scout K=3 slots by cohort (denominator 378 allocated)",
        "",
        "| Cohort | Selected | Share of 378 | Held | Collapsed | "
        "Untested | Held among tested | Yield contribution | Share of "
        "Scout held | Share of tested picks |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in COHORTS:
        t = scout["cohorts"][c]
        lines.append(
            f"| {LABELS[c]} | {t['selected']} | "
            f"{pct(t['share_of_allocated'])} | {t['held']} | "
            f"{t['collapsed']} | {t['untested']} | "
            f"{pct(t['held_among_tested'])} ({t['held']}/{t['tested']}) | "
            f"{t['yield_contribution_pp']:.1f}pp | "
            f"{pct(t['share_of_policy_held'])} | "
            f"{pct(t['share_of_tested_picks'])} |")
    lines += [
        "",
        "## Naive K=3 slots by cohort (same denominator)",
        "",
        "| Cohort | Selected | Share of 378 | Held | Collapsed | "
        "Untested | Held among tested | Yield contribution |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in COHORTS:
        t = naive["cohorts"][c]
        lines.append(
            f"| {LABELS[c]} | {t['selected']} | "
            f"{pct(t['share_of_allocated'])} | {t['held']} | "
            f"{t['collapsed']} | {t['untested']} | "
            f"{pct(t['held_among_tested'])} ({t['held']}/{t['tested']}) | "
            f"{t['yield_contribution_pp']:.1f}pp |")
    lines += [
        "",
        "## Net contribution vs naive, by cohort (sums to +102 by identity)",
        "",
        "| Cohort | Selected diff | Held diff (slots) | Yield diff | "
        "Share of +102 net |",
        "|---|---:|---:|---:|---:|",
    ]
    for c in COHORTS:
        t = net[c]
        lines.append(
            f"| {LABELS[c]} | {t['selected_diff']:+d} | "
            f"{t['held_diff_slots']:+d} | {t['yield_diff_pp']:+.2f}pp | "
            f"{pct(t['share_of_total_net_held'])} |")
    pool = d["candidate_pool"]
    lines += [
        "",
        f"Candidate-pool base rates (1,260): team-specific "
        f"{pool['team_specific']['selected']}, league-default "
        f"{pool['league_default']['selected']}, league-unknown "
        f"{pool['league_unknown']['selected']}. Scout's labelled "
        f"team-specific picks appear in "
        f"{extra['slices_with_at_least_one_labelled_team_specific_pick']}"
        f"/126 slices; of those {ss['selected']} picks, "
        f"{qual['selected']} are evidence-qualified (Wilson CI low "
        f">= 50%, n >= 12), of which {qual['held']} held and "
        f"{qual['collapsed']} collapsed.",
        "",
        "## Honest reading",
        "",
        f"Opponent-specific reads are a small, fragile part of the "
        f"final brief, not its engine. Only {ss['selected']}/378 Scout "
        f"slots ({pct(ss['share_of_allocated'])}; "
        f"{pct(ss['share_of_tested_picks'])} of tested picks) are "
        f"labelled team-specific, contributing {ss['held']} held reads "
        f"({ss['yield_contribution_pp']:.1f}pp of the 66.9% yield, "
        f"{pct(ss['share_of_policy_held'])} of Scout's held reads), "
        f"and their net contribution versus naive is "
        f"{net['team_specific']['held_diff_slots']:+d} of the +102 "
        f"net held slots "
        f"({pct(net['team_specific']['share_of_total_net_held'])}). "
        f"The bulk of the gain sits in league-default slots "
        f"({net['league_default']['held_diff_slots']:+d} of +102; "
        f"league-unknown {net['league_unknown']['held_diff_slots']:+d}) "
        f"— i.e. in choosing verifiable, "
        f"mostly league-consistent reads and avoiding untested ones — "
        f"which is exactly why the product labels different-zone reads "
        f"as verify-in-VOD fragility warnings instead of prep-first "
        f"recommendations. Anyone buying Scout for opponent-specific "
        f"secrets is buying the wrong thing; what it sells is "
        f"disciplined allocation of three prep slots.",
        "",
        "## Paste-ready wording (for the copy pack; not yet pasted)",
        "",
        f"> How much of Scout's brief is actually opponent-specific? "
        f"Less than the pitch suggests, and we measured it. Of the 378 "
        f"prep slots in the K=3 backtest (126 matchups x 3), only "
        f"{ss['selected']} ({pct(ss['share_of_allocated'])}) are "
        f"labelled team-specific — a different modal cast-origin zone "
        f"from other teams — contributing {ss['held']} validated reads "
        f"({pct(ss['share_of_policy_held'])} of Scout's 253 held) and "
        f"{net['team_specific']['held_diff_slots']:+d} of the +102 net "
        f"held slots versus naive frequency ranking; "
        f"{net['league_default']['held_diff_slots']:+d} of the +102 "
        f"sits in league-default slots. The gain mostly comes from "
        f"league-consistent reads: "
        f"choosing verifiable tendencies and not wasting slots on "
        f"untested ones. (Cohort labels are retrospective — league "
        f"fields exist only for holdout-tested tendencies in the frozen "
        f"aggregate — so the team-specific share of all slots is a "
        f"floor; among tested picks it is "
        f"{pct(ss['share_of_tested_picks'])}.) Different-zone reads "
        f"are therefore shipped as fragility warnings to verify in "
        f"VOD, not as prep-first secrets. Validated yield is not a "
        f"win rate.",
        "",
        f"中文对照：Scout 的简报里真正属于对手特异性的部分有多少？"
        f"比宣传口径少，而且我们测了。K=3 回测的 378 个备战槽"
        f"（126 场 x 3）中，只有 {ss['selected']} 个"
        f"（{pct(ss['share_of_allocated'])}）被标为对手特异性"
        f"（与其它队伍不同的模态施放起源区），贡献 {ss['held']} 条"
        f"已验证读（占 Scout 253 条 held 的 "
        f"{pct(ss['share_of_policy_held'])}），相对朴素频率排序的 "
        f"+102 净 held 槽中占 "
        f"{net['team_specific']['held_diff_slots']:+d}。其余增益来自"
        f"联盟一致与联盟未知读：选可验证的倾向、不把槽位浪费在未"
        f"测试读上。（队列标签是事后的——冻结聚合中联赛字段只存在"
        f"于有留出样本的倾向——所以对手特异性占全部槽位的比例是"
        f"下限；占已测试入选的比例为 "
        f"{pct(ss['share_of_tested_picks'])}。）因此不同区读在产品"
        f"里是「先看录像核实」的脆弱性警告，不是优先备战的秘密。"
        f"验证收益不是胜率。",
        "",
        "## Caveats",
        "",
    ]
    lines += [f"- {x}" for x in d["caveats"]]
    lines.append("")
    return "\n".join(lines)


def main():
    contribution, failure = build()
    (ROOT / "docs" / "team-specific-contribution.json").write_text(
        json.dumps(contribution, indent=2) + "\n")
    (ROOT / "docs" / "team-specific-contribution.md").write_text(
        render_md(contribution))
    (ROOT / "docs" / "failure-case.json").write_text(
        json.dumps(failure, indent=2) + "\n")
    print(json.dumps(contribution["policies"], indent=2))
    print(json.dumps(contribution["net_scout_minus_naive_by_cohort"],
                     indent=2))
    print("extra", json.dumps(
        contribution["scout_team_specific_extra"], indent=2))
    print("negatives", json.dumps(
        failure["all_negative_slices_summary"], indent=2))
    sel = failure["selected"]
    print("selected", sel["team"], sel["map"])
    print("naive picks", json.dumps(sel["naive_picks"], indent=2))
    print("scout picks", json.dumps(sel["scout_picks"], indent=2))


if __name__ == "__main__":
    main()
