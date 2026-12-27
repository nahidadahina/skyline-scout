#!/usr/bin/env python3
"""Predeclared three-slot prep-sheet case from frozen aggregates (R44 P1).

The selection rule below was frozen in this file before the selection was
run.  It reuses only committed aggregates:

* ``docs/grid-corpus-summary.json`` -- the 126 opponent x map slices, ten
  frozen candidates each, with train fields and holdout verdicts;
* ``docs/prep-budget.json`` -- the frozen K=3 naive-vs-evidence totals,
  used as a global reconstruction check;
* ``docs/watchcards.json`` -- the shipped evidence-qualified prep sheet
  (may abstain; blank slots stay blank);
* ``docs/callout-evidence.json`` -- representative / counterexample
  evidence references for watchcards (metadata only, not VOD links).

No raw GRID data is read or written.  Selection uses train fields only;
holdout fields are used solely for the predeclared "enough holdout
evidence to display" sample floor and for scoring the frozen sheet.
Held/collapsed outcomes never filter the case choice.

Predeclared rule
----------------
Sort slices by stable opponent x map ID: (numeric team_id, map, team).
Take the first slice satisfying ALL of:

1. K=3 reconstructible: exactly ten candidates; naive top-3 by train
   share (``tools.prep_budget.rank_naive``) and the Skyline sheet
   (evidence-qualified watchcards: train Wilson CI low >= 50%,
   train n >= 12, ranked by CI low, non-redundant, at most three,
   blanks retained) rebuilt from the corpus match
   ``docs/watchcards.json`` exactly; and the global K=3 totals rebuilt
   over all 126 slices match ``docs/prep-budget.json``.
2. At least one replacement: a Skyline slot absent from the naive
   three AND a naive slot absent from the Skyline sheet.
3. Holdout evidence enough on both sides: every naive slot and every
   filled Skyline slot has holdout_sample >= 12 (the same floor as the
   train evidence bar).  Verdicts themselves are not a filter.
4. References checkable: the highlighted swapped-in card (first
   swapped-in in Skyline rank order, paired with the first swapped-out
   in naive rank order) has a callout-evidence entry whose sector and
   train sample match the card and whose representative and
   counterexample references are both present, the representative in
   the modal callout and the counterexample outside it.  Every filled
   Skyline card has a representative reference; a missing
   counterexample is shown as an explicit null, never invented.

If no slice satisfies all four, the tool downgrades to a single-item
trade-off (first slice in the same ID order with a replacement whose
highlighted pair meets criteria 3-4 for the pair alone) and says so;
it never fabricates a three-slot sheet.
"""
import json
from pathlib import Path

from tools.coach_decision_sim import load_rows
from tools.prep_budget import qualified, rank_evidence, rank_naive

ROOT = Path(__file__).resolve().parent.parent
HOLDOUT_FLOOR = 12
FIGURE = ROOT / "docs" / "gallery" / "00-prep-sheet-case.png"
JSON_OUT = ROOT / "docs" / "prep-sheet-case.json"
MD_OUT = ROOT / "docs" / "prep-sheet-case.md"

RULE = {
    "sort": "stable opponent x map ID: (numeric team_id, map, team)",
    "k3_reconstructible": (
        "10 candidates; naive top-3 by train share; Skyline sheet = "
        "evidence-qualified watchcards (train Wilson CI low >= 50%, "
        "train n >= 12, ranked by CI low, non-redundant, max 3, blanks "
        "retained) matching docs/watchcards.json; global K=3 totals "
        "match docs/prep-budget.json"),
    "replacement": ">=1 swapped-in and >=1 swapped-out slot",
    "holdout_floor": (
        f"every naive slot and filled Skyline slot has "
        f"holdout_sample >= {HOLDOUT_FLOOR}"),
    "references": (
        "highlighted swapped-in card has matching callout entry with "
        "representative (modal callout) and counterexample (other "
        "callout) references; every filled Skyline card has a "
        "representative reference"),
    "highlight_pairing": (
        "first swapped-in in Skyline rank order paired with first "
        "swapped-out in naive rank order"),
    "outcome_filter": (
        "none: held/collapsed verdicts never filter case selection; "
        "holdout only supplies the sample floor and post-hoc scoring"),
}


def _key(row):
    return (row["side"], row["ability"], row["zone"])


def _slice_sort_key(meta):
    tid = str(meta.get("team_id", ""))
    return (0, int(tid), meta["map"], meta["team"]) if tid.isdigit() \
        else (1, 0, meta["map"], meta["team"])


def load_inputs(root=ROOT):
    corpus = json.loads(
        (root / "docs/grid-corpus-summary.json").read_text())
    meta = {(s["team"], s["map"]): s for s in corpus["slices"]}
    watch = json.loads((root / "docs/watchcards.json").read_text())
    worksheets = {(w["team"], w["map"]): w for w in watch["worksheets"]}
    callouts = json.loads(
        (root / "docs/callout-evidence.json").read_text())
    entries = {e["key"]: e for e in callouts["entries"]}
    budget = json.loads((root / "docs/prep-budget.json").read_text())
    rows = load_rows(root / "docs/grid-corpus-summary.json")
    groups = {}
    for row in rows:
        groups.setdefault((row["team"], row["map"]), []).append(row)
    return meta, worksheets, entries, budget, groups


def skyline_sheet(rows):
    picks, seen = [], set()
    for row in rank_evidence(rows):
        if not qualified(row) or _key(row) in seen:
            continue
        seen.add(_key(row))
        picks.append(row)
        if len(picks) == 3:
            break
    return picks


def global_k3_check(groups, budget):
    def totals(rank):
        held = collapsed = untested = 0
        for rows in groups.values():
            for row in rank(rows)[:3]:
                if row["verdict"] == "held":
                    held += 1
                elif row["verdict"] == "collapsed":
                    collapsed += 1
                else:
                    untested += 1
        return held, collapsed, untested

    frozen = budget["budgets"]["3"]
    rebuilt = {"naive": totals(rank_naive),
               "evidence": totals(rank_evidence)}
    ok = all(
        rebuilt[name] == (frozen[name]["held"], frozen[name]["collapsed"],
                          frozen[name]["untested"])
        for name in rebuilt)
    return ok, {name: {"held": v[0], "collapsed": v[1], "untested": v[2]}
                for name, v in rebuilt.items()}


def _callout_entry(entries, row):
    return entries.get(
        f"{row['team']}|{row['map']}|{row['side']}|{row['ability']}")


def _refs_ok(entries, row):
    entry = _callout_entry(entries, row)
    if not entry:
        return False, None
    rep, counter = entry.get("representative"), entry.get("counterexample")
    ok = (
        entry.get("sector") == row["zone"]
        and entry.get("callout_train_sample") == row["train_sample"]
        and rep and counter
        and rep.get("callout") == entry.get("callout")
        and counter.get("callout") != entry.get("callout"))
    return bool(ok), entry


def evaluate_slice(team_map, rows, meta, worksheets, entries):
    team, map_name = team_map
    naive = rank_naive(rows)[:3]
    skyline = skyline_sheet(rows)
    naive_keys = {_key(r) for r in naive}
    skyline_keys = {_key(r) for r in skyline}
    swapped_in = [r for r in skyline if _key(r) not in naive_keys]
    swapped_out = [r for r in naive if _key(r) not in skyline_keys]

    sheet = worksheets.get(team_map, {})
    rebuilt_cards = [(c["side"], c["ability"], c["zone"],
                      c["train_hits"], c["train_sample"])
                     for c in sheet.get("cards", [])]
    expected_cards = [(r["side"], r["ability"], r["zone"],
                       r["train_hits"], r["train_sample"])
                      for r in skyline]
    reconstructible = len(rows) == 10 and rebuilt_cards == expected_cards
    replacement = bool(swapped_in and swapped_out)
    holdout_ok = all(r["holdout_sample"] >= HOLDOUT_FLOOR
                     for r in naive + skyline)
    highlight = None
    refs_ok = False
    if swapped_in and swapped_out:
        ok, entry = _refs_ok(entries, swapped_in[0])
        every_rep = all(
            (_callout_entry(entries, r) or {}).get("representative")
            for r in skyline)
        refs_ok = bool(ok and every_rep)
        highlight = {"swapped_in": swapped_in[0],
                     "swapped_out": swapped_out[0], "entry": entry}
    checks = {
        "skyline_equals_evidence_top3": (
            [_key(r) for r in skyline]
            == [_key(r) for r in rank_evidence(rows)[:3]]),
        "k3_reconstructible": reconstructible,
        "replacement": replacement,
        "holdout_floor_both_sides": holdout_ok,
        "references_checkable": refs_ok,
    }
    return {
        "team": team, "map": map_name,
        "team_id": str(meta[team_map].get("team_id", "")),
        "candidates": len(rows), "naive": naive, "skyline": skyline,
        "swapped_in": swapped_in, "swapped_out": swapped_out,
        "highlight": highlight, "checks": checks,
        "qualifies": all(v for k, v in checks.items()
                         if k != "skyline_equals_evidence_top3"),
    }


def select_case(root=ROOT):
    meta, worksheets, entries, budget, groups = load_inputs(root)
    global_ok, global_totals = global_k3_check(groups, budget)
    ordered = sorted(groups, key=lambda tm: _slice_sort_key(meta[tm]))
    scanned = 0
    audit = []
    fallback = None
    for team_map in ordered:
        scanned += 1
        case = evaluate_slice(team_map, groups[team_map], meta,
                              worksheets, entries)
        case["scanned_in_id_order"] = scanned
        audit.append({"slice_id": f"{case['team_id']}|{case['map']}",
                      "team": case["team"], "map": case["map"],
                      "checks": case["checks"],
                      "qualifies": case["qualifies"]})
        case["scan_audit"] = list(audit)
        case["global_k3_reconstruction_ok"] = global_ok
        case["global_k3_totals"] = global_totals
        if case["qualifies"] and global_ok:
            case["mode"] = "three-slot"
            return case, entries
        if fallback is None and case["highlight"] and \
                case["checks"]["references_checkable"] and \
                case["highlight"]["swapped_in"]["holdout_sample"] \
                >= HOLDOUT_FLOOR and \
                case["highlight"]["swapped_out"]["holdout_sample"] \
                >= HOLDOUT_FLOOR:
            fallback = case
    if fallback is not None:
        fallback["mode"] = "single-item-downgrade"
        return fallback, entries
    raise RuntimeError("no slice met even the single-item downgrade rule")


def _slot(row, entries, status):
    entry = _callout_entry(entries, row)
    return {
        "status": status,
        "side": row["side"], "ability": row["ability"],
        "zone": row["zone"],
        "callout": entry.get("callout") if entry else None,
        "train_hits": row["train_hits"],
        "train_sample": row["train_sample"],
        "train_share": row["train_share"],
        "train_ci_low": round(row["train_ci_low"], 4),
        "evidence_qualified": qualified(row),
        "league_same_zone": row.get("league_same_zone"),
        "holdout_hits": row["holdout_hits"],
        "holdout_sample": row["holdout_sample"],
        "holdout_share": (round(row["holdout_hits"]
                                / row["holdout_sample"], 4)
                          if row["holdout_sample"] else None),
        "holdout_verdict": row["verdict"],
    }


def _ref(ref):
    if not ref:
        return None
    return {k: ref.get(k) for k in
            ("role", "series", "game", "round", "round_time_s",
             "event_utc", "callout", "sector")}


def build_data(case, entries):
    naive_keys = {_key(r) for r in case["naive"]}
    skyline_keys = {_key(r) for r in case["skyline"]}
    naive = [_slot(r, entries,
                   "kept" if _key(r) in skyline_keys else "swapped-out")
             for r in case["naive"]]
    skyline = [_slot(r, entries,
                     "kept" if _key(r) in naive_keys else "swapped-in")
               for r in case["skyline"]]
    while len(skyline) < 3:
        skyline.append({"status": "blank",
                        "note": "insufficient evidence - slot left "
                                "blank, not filled with a watch read"})
    hl = case["highlight"]
    entry = hl["entry"] or {}
    references = []
    for row in case["skyline"]:
        e = _callout_entry(entries, row) or {}
        references.append({
            "card": f"{row['side']} {row['ability']} ({row['zone']})",
            "callout": e.get("callout"),
            "representative": _ref(e.get("representative")),
            "counterexample": _ref(e.get("counterexample")),
            "counterexample_note": (
                None if e.get("counterexample") else
                "explicit null in docs/callout-evidence.json"),
        })
    return {
        "source": "committed aggregates only (grid-corpus-summary, "
                  "prep-budget, watchcards, callout-evidence); "
                  "no raw GRID data",
        "mode": case["mode"],
        "predeclared_rule": RULE,
        "selection": {
            "team": case["team"], "map": case["map"],
            "team_id": case["team_id"],
            "slice_id": f"{case['team_id']}|{case['map']}",
            "scanned_in_id_order": case["scanned_in_id_order"],
            "slices_total": 126,
            "checks": case["checks"],
            "scan_audit_up_to_selected": case.get("scan_audit", []),
            "global_k3_reconstruction_ok":
                case["global_k3_reconstruction_ok"],
            "global_k3_totals": case["global_k3_totals"],
        },
        "naive_three_slots": naive,
        "skyline_three_slots": skyline,
        "highlighted_swap": {
            "swapped_out": _slot(hl["swapped_out"], entries,
                                 "swapped-out"),
            "swapped_in": _slot(hl["swapped_in"], entries, "swapped-in"),
            "callout": entry.get("callout"),
            "representative": _ref(entry.get("representative")),
            "counterexample": _ref(entry.get("counterexample")),
            "next_check": (
                f"Verify in VOD whether {case['team']} still casts "
                f"{hl['swapped_in']['ability']} from "
                f"{entry.get('callout')} ({hl['swapped_in']['zone']}) "
                f"in early-round defaults, and where the utility "
                f"lands; cast origin is not the landing spot. "
                f"Discuss before committing a prep slot."),
            "action": "discuss / verify first - not a proven counter",
        },
        "skyline_references": references,
        "figure": "docs/gallery/00-prep-sheet-case.png (local gallery "
                  "upload asset; binary PNG is not in the GitHub "
                  "snapshot push)",
        "caveats": [
            "Frozen-holdout decision comparison, not match outcomes, "
            "VOD review, or coach adoption.",
            "Selection used train fields only; holdout verdicts score "
            "the sheet after the fact and did not choose this case.",
            "Representative/counterexample are evidence references "
            "(series/round metadata), not VOD links.",
            "Cast origin sector/callout, not landing spot or intent.",
            "One predeclared-rule case illustrates the mechanism; it "
            "is not a prevalence estimate. The aggregate K=3 result "
            "is 66.9% vs 40.0% (+27.0pp, 95% CI [22.0, 32.0]pp) in "
            "docs/prep-budget.md.",
        ],
    }


def _pct(x):
    return f"{x:.0%}" if x is not None else "n/a"


def _slot_line(slot):
    if slot["status"] == "blank":
        return "- **BLANK** - insufficient evidence; slot left blank."
    callout = f" / {slot['callout']}" if slot.get("callout") else ""
    return (
        f"- **{slot['status'].upper()}** {slot['side']} "
        f"{slot['ability']} cast from {slot['zone']}{callout}: "
        f"train {slot['train_hits']}/{slot['train_sample']} "
        f"({_pct(slot['train_share'])}, Wilson CI low "
        f"{_pct(slot['train_ci_low'])}); holdout "
        f"{slot['holdout_hits']}/{slot['holdout_sample']} "
        f"({_pct(slot['holdout_share'])}, {slot['holdout_verdict']}).")


def _ref_line(label, ref):
    if not ref:
        return f"- {label}: explicit null (none in train)."
    when = (f"t+{ref['round_time_s']}s"
            if ref.get("round_time_s") is not None else ref.get("event_utc"))
    return (f"- {label}: series {ref['series']}, round {ref['round']}, "
            f"{when}, {ref['callout']} ({ref['sector']}) - evidence "
            f"reference, not a VOD link.")


def render_md(data):
    sel, hl = data["selection"], data["highlighted_swap"]
    out, inn = hl["swapped_out"], hl["swapped_in"]
    lines = [
        "# Three-slot prep sheet, changed - one predeclared-rule case",
        "",
        f"**{sel['team']} on {sel['map']}** (slice ID "
        f"`{sel['slice_id']}`), selected by the rule frozen in "
        f"`tools/prep_sheet_case.py` before selection: slices sorted by "
        f"stable opponent x map ID, first slice with a reconstructible "
        f"K=3 comparison, at least one replacement, holdout sample "
        f">= {HOLDOUT_FLOOR} on both sides, and checkable "
        f"representative/counterexample references. It was slice "
        f"#{sel['scanned_in_id_order']} of {sel['slices_total']} in ID "
        f"order. Held/collapsed outcomes did not filter the choice. "
        f"The per-slice scan audit up to the selected slice is in "
        f"the JSON. For this slice the Skyline sheet is also exactly "
        f"the evidence-ranking K=3 top three "
        f"({sel['checks'].get('skyline_equals_evidence_top3')}), so "
        f"the qualified sheet and the equal-budget policy coincide "
        f"here.",
        "",
        "Figure: `docs/gallery/00-prep-sheet-case.png` (1500x1000, "
        "local gallery upload asset; the binary PNG is not carried by "
        "the GitHub snapshot push). Aggregate data: "
        "`docs/prep-sheet-case.json`.",
        "",
        "## Naive frequency sheet (ranked by train share)",
        "",
        *[_slot_line(s) for s in data["naive_three_slots"]],
        "",
        "## Skyline Scout sheet (evidence-qualified, blanks retained)",
        "",
        *[_slot_line(s) for s in data["skyline_three_slots"]],
        "",
        "## The highlighted swap, up close",
        "",
        f"Out: {out['side']} {out['ability']} from {out['zone']} - "
        f"train {out['train_hits']}/{out['train_sample']} "
        f"({_pct(out['train_share'])}) looks worth prepping on share "
        f"alone, but its Wilson CI low is "
        f"{_pct(out['train_ci_low'])}"
        + (" and it does not clear the evidence bar "
           "(CI low >= 50%, n >= 12)."
           if not out["evidence_qualified"] else
           "; it clears the bar but ranks below the swapped-in read "
           "on CI low, so it loses the slot under the budget."),
        "",
        f"In: {inn['side']} {inn['ability']} from {inn['zone']}"
        + (f" / {hl['callout']}" if hl["callout"] else "")
        + f" - train {inn['train_hits']}/{inn['train_sample']} "
        f"({_pct(inn['train_share'])}, CI low "
        f"{_pct(inn['train_ci_low'])}), evidence-qualified. The "
        f"decision was made on train fields only; the frozen holdout "
        f"then scored the swapped-out read "
        f"{out['holdout_hits']}/{out['holdout_sample']} "
        f"({_pct(out['holdout_share'])}, {out['holdout_verdict']}) "
        f"and the swapped-in read "
        f"{inn['holdout_hits']}/{inn['holdout_sample']} "
        f"({_pct(inn['holdout_share'])}, {inn['holdout_verdict']}).",
        "",
        f"Next check before spending the slot: {hl['next_check']}",
        "",
        _ref_line("Representative", hl["representative"]),
        _ref_line("Counterexample", hl["counterexample"]),
        "",
        "## Evidence boundary",
        "",
        *[f"- {c}" for c in data["caveats"]],
        "",
        "Reproduce: `python3 -m tools.prep_sheet_case` (reads only "
        "committed aggregate JSON; regenerates the JSON, this page, "
        "and the gallery PNG).",
        "",
    ]
    if data["mode"] != "three-slot":
        lines.insert(2, "**Downgrade:** no slice met the full "
                        "three-slot rule, so only the single-item "
                        "trade-off below is shown; no sheet was "
                        "fabricated.\n")
    return "\n".join(lines)


# --- figure -------------------------------------------------------------
BG, PANEL, INK, MUTED = "#0b1622", "#122338", "#e8f1f8", "#93aecd"
GREEN, RED, AMBER, BLUE = "#3ddc97", "#ff7a66", "#ffb84d", "#38b6e8"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def render_figure(data, path=FIGURE):
    from PIL import Image, ImageDraw, ImageFont

    def font(size, bold=False):
        return ImageFont.truetype(FONT_B if bold else FONT, size)

    img = Image.new("RGB", (1500, 1000), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1500, 10], fill=BLUE)

    def wrap(text, fnt, width):
        words, lines, cur = text.split(), [], ""
        for word in words:
            trial = f"{cur} {word}".strip()
            if d.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def text(x, y, s, size, color=INK, bold=False, width=None, gap=6):
        fnt = font(size, bold)
        for line in (wrap(s, fnt, width) if width else [s]):
            d.text((x, y), line, font=fnt, fill=color)
            y += size + gap
        return y

    sel = data["selection"]
    text(60, 34, "SKYLINE SCOUT", 26, INK, True)
    text(60, 68, "One prep sheet, changed by evidence", 44, INK, True)
    text(60, 126,
         f"{sel['team']} on {sel['map']} - first slice in stable ID "
         f"order meeting the predeclared rule "
         f"(#{sel['scanned_in_id_order']}/126); outcomes did not "
         f"choose the case", 21, MUTED, width=1380)

    def slot_card(x, y, w, slot, accent):
        d.rounded_rectangle([x, y, x + w, y + 118], 14, fill=PANEL,
                            outline=accent, width=2)
        if slot["status"] == "blank":
            text(x + 22, y + 16, "BLANK SLOT", 22, AMBER, True)
            text(x + 22, y + 52,
                 "Insufficient evidence - left blank, not filled "
                 "with a watch read.", 20, MUTED, width=w - 44)
            return
        badge = {"kept": ("KEPT", MUTED),
                 "swapped-out": ("SWAPPED OUT", RED),
                 "swapped-in": ("SWAPPED IN", GREEN)}[slot["status"]]
        text(x + 22, y + 14, badge[0], 19, badge[1], True)
        title = f"{slot['side']} {slot['ability']} - {slot['zone']}"
        if slot.get("callout"):
            title += f" / {slot['callout']}"
        text(x + 22, y + 42, title, 24, INK, True, width=w - 44)
        text(x + 22, y + 84,
             f"train {slot['train_hits']}/{slot['train_sample']} "
             f"({_pct(slot['train_share'])}, CI low "
             f"{_pct(slot['train_ci_low'])})   holdout "
             f"{slot['holdout_hits']}/{slot['holdout_sample']} "
             f"({_pct(slot['holdout_share'])}, "
             f"{slot['holdout_verdict']})", 20, MUTED)

    for x, heading, slots, accent in (
            (60, "NAIVE SHEET - ranked by train share",
             data["naive_three_slots"], RED),
            (780, "SKYLINE SHEET - evidence-qualified",
             data["skyline_three_slots"], GREEN)):
        text(x, 196, heading, 22, accent, True)
        for i, slot in enumerate(slots):
            slot_card(x, 232 + i * 132, 660, slot, accent)

    hl = data["highlighted_swap"]
    out, inn = hl["swapped_out"], hl["swapped_in"]
    d.rounded_rectangle([60, 640, 1440, 884], 16, fill=PANEL,
                        outline=AMBER, width=2)
    text(88, 660, "THE SWAP, UP CLOSE", 22, AMBER, True)
    why_out = ("does not clear the evidence bar (CI low >= 50%, "
               "n >= 12)" if not out["evidence_qualified"] else
               "clears the bar but ranks below on CI low")
    y = text(88, 696,
             f"Out: {out['side']} {out['ability']} ({out['zone']}) "
             f"train {_pct(out['train_share'])} on "
             f"{out['train_sample']} casts, CI low "
             f"{_pct(out['train_ci_low'])} - {why_out}.   "
             f"In: {inn['side']} {inn['ability']} ({inn['zone']}"
             + (f" / {hl['callout']}" if hl["callout"] else "")
             + f") train {inn['train_hits']}/{inn['train_sample']}, "
             f"CI low {_pct(inn['train_ci_low'])}. "
             f"Train-only decision; frozen holdout then scored out "
             f"{_pct(out['holdout_share'])} ({out['holdout_verdict']}) "
             f"vs in {_pct(inn['holdout_share'])} "
             f"({inn['holdout_verdict']}).",
             21, INK, width=1324)
    rep, counter = hl["representative"], hl["counterexample"]
    text(88, y + 4,
         f"Next check: verify the {inn['ability']} cast origin near "
         f"{hl['callout'] or inn['zone']} recurs in early defaults "
         f"and where it lands - discuss before committing the slot. "
         f"Refs: representative series {rep['series']} round "
         f"{rep['round']}; counterexample series "
         f"{counter['series']} round {counter['round']} "
         f"(evidence references, not VOD links).",
         20, MUTED, width=1324)
    text(88, 822,
         "One case shows the mechanism, not the effect size: across "
         "126 matchups the same K=3 simulation validated 66.9% vs "
         "40.0% (+27.0pp, 95% CI [22.0, 32.0]pp).",
         19, AMBER, width=1324)
    text(60, 906,
         "Frozen-holdout decision comparison - not match outcomes, "
         "VOD review, or coach adoption. Cast origin, not landing "
         "spot. Aggregates only, no raw GRID data.",
         20, MUTED, width=1380)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return path


def main():
    case, entries = select_case()
    data = build_data(case, entries)
    JSON_OUT.write_text(json.dumps(data, indent=2) + "\n")
    MD_OUT.write_text(render_md(data))
    render_figure(data)
    print(f"{data['mode']}: {case['team']} on {case['map']} "
          f"(#{case['scanned_in_id_order']}/126) checks={case['checks']}")
    print(f"wrote {JSON_OUT}, {MD_OUT}, {FIGURE}")


if __name__ == "__main__":
    main()
