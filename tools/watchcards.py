"""Opponent watchcards: three evidence-qualified reads per matchup.

Turns per-map prep briefs into a pre-match worksheet: for each
opponent x map slice, up to three non-redundant tendencies (distinct
ability+zone) that clear the evidence bar (train Wilson CI low >= 50%,
train sample >= 12), ranked by CI low. Each card states what to watch,
what to check in VOD, and a conservative conditional response. Slices
with nothing qualified get an explicit insufficient-evidence state --
no recommendation is invented. Cast origin only; landing spot and
intent are not claimed. Aggregates only; no raw GRID data.
"""
import json
from pathlib import Path

from tools.coach_decision_sim import load_rows
from tools.prep_budget import group_rows, qualified, rank_evidence

ROOT = Path(__file__).resolve().parent.parent


def card(r):
    league = ("league-default zone" if r["league_same_zone"] is True else
              "different from league modal zone"
              if r["league_same_zone"] is False else "no league baseline")
    return {
        "watch": f"{r['side']} {r['ability']} cast from {r['zone']}",
        "evidence": f"train {r['train_hits']}/{r['train_sample']} "
                    f"({r['train_share']:.0%}), Wilson CI low "
                    f"{r['train_ci_low']:.0%}",
        "distinctiveness": league,
        "check": "Does the same cast origin recur in early-round defaults? "
                 "Confirm utility destination in VOD (cast origin is not "
                 "the landing spot).",
        "response": "Review the opening setup before committing an "
                    "anti-strat; prep the counter only if the check "
                    "confirms recurrence.",
        "confidence": "evidence-qualified (CI low >= 50%, n >= 12)",
        "team": r["team"], "map": r["map"], "side": r["side"],
        "ability": r["ability"], "zone": r["zone"],
        "train_hits": r["train_hits"], "train_sample": r["train_sample"],
        "train_share": r["train_share"],
        "train_ci_low": round(r["train_ci_low"], 4),
        "league_same_zone": r["league_same_zone"],
    }


def build(rows=None):
    rows = load_rows() if rows is None else rows
    groups = group_rows(rows)
    matchups, full, none = [], 0, 0
    for (team, map_name), rs in groups.items():
        picks, seen = [], set()
        for r in rank_evidence(rs):
            if not qualified(r):
                continue
            key = (r["ability"], r["zone"], r["side"])
            if key in seen:
                continue
            seen.add(key)
            picks.append(card(r))
            if len(picks) == 3:
                break
        if len(picks) == 3:
            full += 1
        if not picks:
            none += 1
        matchups.append({
            "team": team, "map": map_name, "cards": picks,
            "state": ("three-read worksheet" if len(picks) == 3 else
                      "partial worksheet" if picks else
                      "insufficient evidence — no recommendation"),
        })
    return {
        "source": "docs/grid-corpus-summary.json aggregates only; "
                  "no raw GRID data",
        "method": "Up to 3 non-redundant evidence-qualified tendencies "
                  "per opponent x map (train Wilson CI low >= 50%, "
                  "n >= 12), ranked by CI low. Train fields only. "
                  "Cast origin, not landing spot or intent.",
        "matchups": len(matchups),
        "three_read_matchups": full,
        "no_recommendation_matchups": none,
        "cards_total": sum(len(m["cards"]) for m in matchups),
        "worksheets": matchups,
    }


def render_md(data):
    lines = [
        "# Opponent watchcards — three reads or an honest blank",
        "",
        f"Of {data['matchups']} opponent x map matchups, "
        f"**{data['three_read_matchups']} have three evidence-qualified, "
        f"non-redundant reads** and "
        f"**{data['no_recommendation_matchups']} receive no "
        "recommendation** (insufficient evidence — the worksheet stays "
        "blank rather than inventing a read). "
        f"{data['cards_total']} cards total. Evidence bar: train Wilson "
        "CI low >= 50% and train sample >= 12, ranked by CI low; "
        "equal-budget validation in docs/prep-budget.md. Cast origin "
        "only — landing spot and intent are not claimed; confirm in VOD.",
        "",
        "## Example worksheets",
        "",
    ]
    shown = 0
    for m in data["worksheets"]:
        if len(m["cards"]) == 3 and shown < 3:
            shown += 1
            lines.append(f"### {m['team']} — {m['map']}")
            lines.append("")
            for c in m["cards"]:
                lines += [
                    f"- **WATCH:** {c['watch']}. **EVIDENCE:** "
                    f"{c['evidence']}; {c['distinctiveness']}.",
                    f"  **CHECK:** {c['check']}",
                    f"  **RESPONSE:** {c['response']}",
                ]
            lines.append("")
    lines += [
        "Full worksheets for every matchup: docs/watchcards.json "
        "(`tools/watchcards.py`).",
        "",
    ]
    return "\n".join(lines)


def main():
    data = build()
    (ROOT / "docs" / "watchcards.json").write_text(
        json.dumps(data, indent=2) + "\n")
    (ROOT / "docs" / "watchcards.md").write_text(render_md(data))
    print(data["matchups"], data["three_read_matchups"],
          data["no_recommendation_matchups"], data["cards_total"])


if __name__ == "__main__":
    main()
