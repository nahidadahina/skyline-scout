"""Coach prep-policy simulation on frozen tendencies (train-only rules).

Policies use ONLY training-period fields (train share/sample, train
Wilson CI, league zone from train series), then are scored on the
holdout verdicts already published in docs/grid-corpus-summary.json.
This is a retrospective policy audit, not coach feedback and not a
claim about match outcomes. Action grades (act/watch/do-not-act) are
deliberately NOT used as a policy: they were derived from holdout,
so grading a policy by them would be circular.

Prep-cost accounting: a "wasted prep slot" is a prepped tendency that
collapsed on holdout. Untested tendencies are unknown, never counted
as wasted. Minutes-per-slot is a sensitivity assumption, labelled.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "grid-corpus-summary.json"


def wilson_low(hits, n, z=1.96):
    if not n:
        return 0.0
    p = hits / n
    den = 1 + z * z / n
    centre = p + z * z / (2 * n)
    spread = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - spread) / den


def load_rows(path=SOURCE):
    data = json.loads(Path(path).read_text())
    rows = []
    for sl in data["slices"]:
        for side, tendencies in sl["sides"].items():
            for t in tendencies:
                row = dict(t, team=sl["team"], map=sl["map"], side=side)
                row["train_ci_low"] = wilson_low(
                    row["train_hits"], row["train_sample"])
                rows.append(row)
    return rows


POLICIES = {
    "naive_frequency_70": (
        "Prep every tendency with train share >= 70% (naive report)",
        lambda r: r["train_share"] >= 0.70),
    "evidence_bar_70_n12": (
        "Train share >= 70% and train sample >= 12",
        lambda r: r["train_share"] >= 0.70 and r["train_sample"] >= 12),
    "evidence_bar_70_n20": (
        "Train share >= 70% and train sample >= 20",
        lambda r: r["train_share"] >= 0.70 and r["train_sample"] >= 20),
    "ci_bar_n12": (
        "Train Wilson CI low >= 50% and train sample >= 12",
        lambda r: r["train_ci_low"] >= 0.50 and r["train_sample"] >= 12),
    "league_same_evidence": (
        "League-same-zone + train >= 70% + sample >= 12 (default confirmations)",
        lambda r: r["league_same_zone"] is True
        and r["train_share"] >= 0.70 and r["train_sample"] >= 12),
    "league_diff_evidence": (
        "League-different-zone + train >= 70% + sample >= 12 (team-specific bets)",
        lambda r: r["league_same_zone"] is False
        and r["train_share"] >= 0.70 and r["train_sample"] >= 12),
}


def evaluate(rows, predicate, total_held=457):
    selected = [r for r in rows if predicate(r)]
    tested = [r for r in selected if r["holdout_sample"]]
    held = [r for r in tested if r["verdict"] == "held"]
    wasted = [r for r in tested if r["verdict"] == "collapsed"]
    casts = sum(r["holdout_sample"] for r in tested)
    hits = sum(r["holdout_hits"] for r in tested)
    return {
        "prep_slots": len(selected),
        "tested": len(tested),
        "untested_unknown": len(selected) - len(tested),
        "held": len(held),
        "wasted_collapsed": len(wasted),
        "precision_tested": round(len(held) / len(tested), 4) if tested else None,
        "holdout_cast_share": round(hits / casts, 4) if casts else None,
        "held_coverage": round(len(held) / total_held, 4),
        "wasted_hours_at_15min": round(len(wasted) * 0.25, 1),
        "wasted_hours_at_30min": round(len(wasted) * 0.5, 1),
        "wasted_hours_at_60min": round(len(wasted) * 1.0, 1),
    }


def build_report(rows=None):
    rows = load_rows() if rows is None else rows
    total_held = sum(1 for r in rows if r["verdict"] == "held")
    return {
        "source": "docs/grid-corpus-summary.json aggregates only; no raw GRID data",
        "method": ("Train-only prep policies scored on published holdout "
                   "verdicts. Retrospective audit, not coach feedback, "
                   "not match-outcome evidence. Action grades excluded "
                   "as policy input (derived from holdout; circular)."),
        "tendencies": len(rows),
        "total_held": total_held,
        "policies": {
            name: {"description": desc, **evaluate(rows, pred, total_held)}
            for name, (desc, pred) in POLICIES.items()
        },
        "caveats": [
            "Wasted = prepped and collapsed on holdout; untested is unknown, not wasted.",
            "Minutes per prep slot are sensitivity assumptions (15/30/60), not measured coach time.",
            "Precision trades against coverage: stricter bars prep less and miss held habits.",
            "League-different-zone bets are rare and unstable at sector granularity; see callout binning.",
        ],
    }


def render_markdown(report):
    lines = [
        "# Coach decision simulation — prep-policy audit",
        "",
        "What would different prep rules have cost, measured on the",
        "1,260 frozen tendencies (train-only rules, holdout-scored)?",
        "This is a retrospective audit of decision rules, **not coach",
        "feedback** and not evidence about match outcomes. Action",
        "grades are excluded as policy input because they were derived",
        "from holdout — using them would be circular.",
        "",
        "| Policy | Prep slots | Tested | Held | Wasted (collapsed) | Precision | Cast share | Held coverage |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, p in report["policies"].items():
        lines.append(
            f"| {name} | {p['prep_slots']} | {p['tested']} | {p['held']} "
            f"| {p['wasted_collapsed']} | {p['precision_tested']:.1%} "
            f"| {p['holdout_cast_share']:.1%} | {p['held_coverage']:.1%} |")
    naive = report["policies"]["naive_frequency_70"]
    bar = report["policies"]["evidence_bar_70_n12"]
    ci = report["policies"]["ci_bar_n12"]
    lines += [
        "",
        "## Read",
        "",
        f"- A naive frequency report (train >= 70%) preps "
        f"{naive['prep_slots']} tendencies; {naive['wasted_collapsed']} of the "
        f"{naive['tested']} testable ones collapsed "
        f"({naive['precision_tested']:.1%} precision). At an assumed "
        f"30 minutes of prep per tendency that is "
        f"{naive['wasted_hours_at_30min']} wasted hours across the corpus "
        f"(sensitivity: {naive['wasted_hours_at_15min']}h at 15 min, "
        f"{naive['wasted_hours_at_60min']}h at 60 min — assumptions, not "
        "measured coach time).",
        f"- Adding a sample bar (>= 12) cuts wasted slots "
        f"{naive['wasted_collapsed']} -> {bar['wasted_collapsed']} and lifts "
        f"precision to {bar['precision_tested']:.1%}, at coverage cost "
        f"({bar['held_coverage']:.1%} of all held habits prepped).",
        f"- A CI bar (train Wilson low >= 50%, n >= 12) keeps more "
        f"coverage ({ci['held_coverage']:.1%}) at "
        f"{ci['precision_tested']:.1%} precision and "
        f"{ci['wasted_collapsed']} wasted slots — the better default "
        "when prep time allows.",
        "- League-same-zone habits are the reliable default "
        "confirmations; league-different-zone sector bets are rare "
        "and unstable (see docs/callout-binning.md for the finer-bin "
        "view). Skyline Scout's brief therefore separates the two "
        "instead of ranking by frequency alone.",
        "",
        "## Caveats",
        "",
    ]
    lines += [f"- {c}" for c in report["caveats"]]
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    report = build_report()
    (ROOT / "docs" / "coach-decision-sim.json").write_text(
        json.dumps(report, indent=2) + "\n")
    (ROOT / "docs" / "coach-decision-sim.md").write_text(
        render_markdown(report))
    print(json.dumps(report["policies"], indent=2))
