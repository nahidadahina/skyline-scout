"""Matched-slot replacement audit + opponent-fingerprint stress test.

Round 14, GPT-proposed levers. Two adversarial checks on the round-13
fixed-budget headline (K=3 evidence ranking 66.9% vs naive 40.0%):

1. Replacement audit: pair every slot where evidence ranking swaps a
   naive pick for a different tendency (same opponent x map slice,
   same K=3 budget) and score win/loss/tie on holdout verdicts, plus
   how concentrated the gain is across slices. If the headline were
   driven by a few lucky slices, this would show it.

2. Fingerprint stress test: the tempting product idea "surface what
   makes this opponent different from league meta first" (qualified
   tendencies whose frozen zone differs from the league modal zone).
   We test it instead of assuming it: different-zone qualified reads
   vs league-default qualified reads, and a fingerprint-first top-3
   policy vs the shipped evidence ranking, same 311 filled slots.

Train fields only for selection; holdout verdicts score. Aggregates
only (docs/grid-corpus-summary.json); no raw GRID data. Retrospective
audit, not coach feedback, not match-outcome evidence. Cast origin
only, 3x3 sectors.
"""
import json
from pathlib import Path

from tools.coach_decision_sim import load_rows
from tools.prep_budget import group_rows, qualified, rank_evidence, rank_naive

ROOT = Path(__file__).resolve().parent.parent
K = 3


def _key(r):
    return (r["side"], r["ability"], r["zone"])


def replacement_audit(groups, k=K):
    wins = losses = ties = 0
    slice_deltas = []
    for rows in groups.values():
        naive = rank_naive(rows)[:k]
        evidence = rank_evidence(rows)[:k]
        naive_keys = {_key(r) for r in naive}
        evidence_keys = {_key(r) for r in evidence}
        swapped_out = [r for r in naive if _key(r) not in evidence_keys]
        swapped_in = [r for r in evidence if _key(r) not in naive_keys]
        assert len(swapped_out) == len(swapped_in)
        for out_r, in_r in zip(swapped_out, swapped_in):
            out_held = out_r["verdict"] == "held"
            in_held = in_r["verdict"] == "held"
            if in_held and not out_held:
                wins += 1
            elif out_held and not in_held:
                losses += 1
            else:
                ties += 1
        slice_deltas.append(
            sum(r["verdict"] == "held" for r in evidence)
            - sum(r["verdict"] == "held" for r in naive))
    positive = sorted((d for d in slice_deltas if d > 0), reverse=True)
    return {
        "budget_k": k,
        "slices": len(groups),
        "replacements": wins + losses + ties,
        "replacement_wins": wins,
        "replacement_losses": losses,
        "replacement_ties": ties,
        "slices_improved": sum(d > 0 for d in slice_deltas),
        "slices_worse": sum(d < 0 for d in slice_deltas),
        "slices_same": sum(d == 0 for d in slice_deltas),
        "gross_positive_gain": sum(positive),
        "top10_slices_gain": sum(positive[:10]),
        "top10_share_of_gross_gain": round(
            sum(positive[:10]) / sum(positive), 4) if positive else None,
    }


def _tally(rows):
    held = sum(r["verdict"] == "held" for r in rows)
    collapsed = sum(r["verdict"] == "collapsed" for r in rows)
    return {
        "reads": len(rows),
        "held": held,
        "collapsed": collapsed,
        "untested": len(rows) - held - collapsed,
        "held_of_tested": round(held / (held + collapsed), 4)
        if held + collapsed else None,
    }


def fingerprint_stress_test(rows, groups, k=K):
    qualified_rows = [r for r in rows if qualified(r)]
    different = [r for r in qualified_rows
                 if r.get("league_same_zone") is False]
    league_default = [r for r in qualified_rows
                      if r.get("league_same_zone") is True]
    fingerprint_first, evidence_first = [], []
    for slice_rows in groups.values():
        q = [r for r in slice_rows if qualified(r)]
        fingerprint_first += sorted(
            q, key=lambda r: (r.get("league_same_zone") is not False,
                              -r["train_ci_low"],
                              -r["train_sample"], _key(r)))[:k]
        evidence_first += rank_evidence(q)[:k]
    return {
        "evidence_bar": "train Wilson CI low >= 50% and train sample >= 12",
        "qualified_different_zone": _tally(different),
        "qualified_league_default": _tally(league_default),
        "fingerprint_first_top3": _tally(fingerprint_first),
        "evidence_first_top3": _tally(evidence_first),
    }


def build_report():
    rows = load_rows()
    groups = group_rows(rows)
    return {
        "source": "docs/grid-corpus-summary.json aggregates only; "
                  "no raw GRID data",
        "method": "Round-14 adversarial audit of the fixed-budget "
                  "headline: matched-slot replacements at K=3 scored "
                  "on holdout verdicts, plus a stress test of "
                  "different-zone-first (opponent fingerprint) "
                  "ranking. Train fields only for selection.",
        "replacement_audit": replacement_audit(groups),
        "fingerprint_stress_test": fingerprint_stress_test(rows, groups),
        "caveats": [
            "Replacement pairing within a slice is by rank order; "
            "win/loss counts are descriptive, not a significance test.",
            "Different-zone qualified reads are few (small sample); "
            "the stress test warns against specificity-first ranking, "
            "it does not prove different-zone habits are worthless.",
            "Tendency persistence is not match wins or measured "
            "coaching benefit.",
            "Cast origin only, not landing spot; 3x3 sectors.",
        ],
    }


def render_markdown(report):
    a = report["replacement_audit"]
    f = report["fingerprint_stress_test"]
    d, s = f["qualified_different_zone"], f["qualified_league_default"]
    fp, ev = f["fingerprint_first_top3"], f["evidence_first_top3"]
    return f"""# Replacement audit + fingerprint stress test

Adversarial checks on the fixed-budget headline (K=3 evidence ranking
66.9% vs naive 40.0% validated yield, docs/prep-budget.md), proposed
by an external GPT reviewer in round 14 and implemented here.
Retrospective audit, not coach feedback.

## Where does the K=3 advantage come from?

Evidence ranking swaps {a['replacements']} of {a['budget_k'] * a['slices']}
slots versus naive frequency ranking. Scored pairwise on holdout
verdicts: **{a['replacement_wins']} replacement wins, \
{a['replacement_losses']} losses, {a['replacement_ties']} ties**.
The gain is broad, not a few lucky slices: {a['slices_improved']} of
{a['slices']} opponent x map slices improve, {a['slices_worse']} get
worse, {a['slices_same']} are unchanged, and the top 10 slices supply
only {a['top10_share_of_gross_gain']:.1%} of the gross positive gain.

## Fingerprint stress test: different is not the same as reliable

The tempting product move is to surface what makes an opponent
different from league meta first. We tested it. Among evidence-
qualified reads (train Wilson CI low >= 50%, sample >= 12),
different-zone reads held only {d['held']}/{d['held'] + d['collapsed']}
({d['held_of_tested']:.1%} of tested, n={d['reads']}) versus
league-default reads {s['held']}/{s['held'] + s['collapsed']}
({s['held_of_tested']:.1%}, n={s['reads']}). A fingerprint-first top-3
policy validates {fp['held']} reads with {fp['collapsed']} collapsed,
worse than the shipped evidence ranking ({ev['held']} held,
{ev['collapsed']} collapsed) on the same {fp['reads']} filled slots.
So watchcards keep evidence-first ranking and label different-zone
reads as investigate-in-VOD, not prep-first. Specificity is a
question, not an answer.

## Caveats

- Replacement pairing within a slice is by rank order; win/loss
  counts are descriptive, not a significance test.
- Different-zone qualified reads are few; this warns against
  specificity-first ranking, it does not prove different-zone habits
  are worthless (the extreme cases in docs/act-cases.md still stand).
- Tendency persistence is not match wins or measured coaching
  benefit. Cast origin only, not landing spot; 3x3 sectors.
"""


def main():
    report = build_report()
    (ROOT / "docs" / "replacement-audit.json").write_text(
        json.dumps(report, indent=2) + "\n")
    (ROOT / "docs" / "replacement-audit.md").write_text(
        render_markdown(report))
    print(json.dumps(report["replacement_audit"], indent=2))
    print(json.dumps(report["fingerprint_stress_test"], indent=2))


if __name__ == "__main__":
    main()
