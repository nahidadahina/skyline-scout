"""R43 distinctiveness audit (GPT predeclared gate, round 43).

Gate (set before computing, gpt-6.3-astra via relay): team-specific
tendencies (league_same_zone=false) held rate >=60%, outperform
league-default by >=10pp, both cohorts >=100 holdout-tested.
Held = held/(held+collapsed); untested and league-unknown reported
separately. League modal zone uses other teams' casts over the slice's
train series only (tools/corpus.py), so no holdout leakage.
A different modal cast-origin zone does not establish tactical
uniqueness, intent, or coaching value; this measures persistence.
"""
import json, math, pathlib, statistics
ROOT = pathlib.Path(__file__).resolve().parent.parent

def wilson_low(h, n, z=1.96):
    if n == 0: return 0.0
    p = h / n; d = 1 + z * z / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / d

def rows():
    d = json.loads((ROOT / "docs/grid-corpus-summary.json").read_text())
    return [t for s in d["slices"] for v in s["sides"].values() for t in v]

def cohort(sel):
    held = sum(t["verdict"] == "held" for t in sel)
    collapsed = sum(t["verdict"] == "collapsed" for t in sel)
    tested = held + collapsed
    return {"n": len(sel), "held": held, "collapsed": collapsed,
            "untested": sum(t["verdict"] == "untested" for t in sel),
            "tested": tested,
            "held_rate": round(held / tested, 4) if tested else None,
            "median_train_share": round(statistics.median(
                [t["train_share"] for t in sel]), 3) if sel else None,
            "median_train_sample": statistics.median(
                [t["train_sample"] for t in sel]) if sel else None}

def audit():
    r = rows()
    same = cohort([t for t in r if t["league_same_zone"] is True])
    diff = cohort([t for t in r if t["league_same_zone"] is False])
    unknown = cohort([t for t in r if t["league_same_zone"] is None])
    qual = lambda key: cohort([t for t in r if t["league_same_zone"] is key
        and t["train_sample"] >= 12
        and wilson_low(t["train_hits"], t["train_sample"]) >= 0.5])
    a, b, c, dd = same["held"], same["collapsed"], diff["held"], diff["collapsed"]
    odds = (a / b) / (c / dd)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / dd)
    bins = []
    for lo in [0.5, 0.6, 0.7, 0.8, 0.9]:
        bins.append({"bin": f"{lo:.1f}-{lo + 0.1:.1f}",
            "league_default": cohort([t for t in r if t["league_same_zone"] is True
                                      and lo <= t["train_share"] < lo + 0.1]),
            "team_specific": cohort([t for t in r if t["league_same_zone"] is False
                                     and lo <= t["train_share"] < lo + 0.1])})
    gate = {"team_specific_held_rate_min": 0.60,
            "outperform_league_default_pp_min": 10.0,
            "min_tested_each": 100}
    ship = (diff["held_rate"] >= gate["team_specific_held_rate_min"]
            and (diff["held_rate"] - same["held_rate"]) * 100
                >= gate["outperform_league_default_pp_min"]
            and same["tested"] >= gate["min_tested_each"]
            and diff["tested"] >= gate["min_tested_each"])
    return {"round": 43, "gate": gate, "verdict": "SHIP" if ship else "NO-SHIP",
            "league_default": same, "team_specific": diff,
            "league_unknown": unknown,
            "qualified_league_default": qual(True),
            "qualified_team_specific": qual(False),
            "odds_ratio_default_vs_specific": round(odds, 2),
            "odds_ratio_ci95": [round(math.exp(math.log(odds) - 1.96 * se), 2),
                                round(math.exp(math.log(odds) + 1.96 * se), 2)],
            "train_share_bins": bins,
            "caveat": "Retrospective on reused holdout. League modal from "
                      "other teams over train series only (no holdout leakage). "
                      "Team-specific cohort has far smaller median train sample, "
                      "a confounder disclosed above; the evidence-qualified "
                      "subset (CI low >=50%, n>=12) is the cleaner comparison. "
                      "Different modal cast-origin zone is not tactical "
                      "uniqueness, intent, landing spot, or coaching value."}

if __name__ == "__main__":
    r = audit()
    (ROOT / "docs/distinctiveness-audit.json").write_text(json.dumps(r, indent=2))
    s, d = r["league_default"], r["team_specific"]
    qs, qd = r["qualified_league_default"], r["qualified_team_specific"]
    md = ["# Distinctiveness audit (R43)", "",
          "GPT predeclared gate: team-specific held rate >=60%, outperform "
          "league-default by >=10pp, both cohorts >=100 tested. "
          f"Verdict: **{r['verdict']}** — distinctiveness is not promoted as "
          "a validated advantage; it ships as a fragility warning instead.", "",
          f"- League-default (same modal zone as other teams): held "
          f"{s['held']}/{s['tested']} = {s['held_rate']:.1%} "
          f"(median train n={s['median_train_sample']:.0f})",
          f"- Team-specific (different modal zone): held "
          f"{d['held']}/{d['tested']} = {d['held_rate']:.1%} "
          f"(median train n={d['median_train_sample']:.0f})",
          f"- Odds ratio (default vs specific): "
          f"{r['odds_ratio_default_vs_specific']} "
          f"(95% CI {r['odds_ratio_ci95'][0]}-{r['odds_ratio_ci95'][1]})",
          f"- Evidence-qualified subset (Wilson CI low >=50%, n>=12): "
          f"league-default {qs['held']}/{qs['tested']} = {qs['held_rate']:.1%}, "
          f"team-specific {qd['held']}/{qd['tested']} = {qd['held_rate']:.1%}",
          f"- League-unknown: {r['league_unknown']['n']} tendencies "
          f"({r['league_unknown']['untested']} untested), reported separately, "
          "never counted as either cohort.", "",
          "Product consequence: Prep Desk / Counterplay Board label "
          "different-zone reads as fragility warnings (verify in VOD before "
          "any prep slot), consistent with the replacement audit's "
          "specificity-first rejection. Specificity is a question, not an answer.",
          "", r["caveat"]]
    (ROOT / "docs/distinctiveness-audit.md").write_text("\n".join(md) + "\n")
    print(r["verdict"], s["held_rate"], d["held_rate"],
          qs["held_rate"], qd["held_rate"])
