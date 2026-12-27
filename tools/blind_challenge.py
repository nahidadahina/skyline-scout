#!/usr/bin/env python3
"""Blind Prep Challenge manifest (round 27).

Design credit: an external GPT reviewer (relay-claimed gpt-6.3-astra)
chose this lever over schematic minimap visuals, aim-direction reparse
and navigation polish, and set the ship gates below before any code was
written. Forecast: competitiveness +0.25..+0.60 if shipped, 75% gate
pass chance. Implemented and verified here.

The challenge: two frozen tendencies, one prep slot, which one held on
unseen series? Pairs are curated historical contrasts (exactly one HELD,
one COLLAPSED) so the interaction is playable; they are NOT a prevalence
sample and NOT a model-performance benchmark. Among strong-train
tendencies (train >= 70%, n >= 12, holdout n >= 20) 168 held vs 17
collapsed, so an unpaired always-HELD guess would score 90.8% — pairing
is what makes the question honest.

Predeclared ship gates (all enforced here and in tests):
- eligibility: both cards train share >= 70%, train n >= 12,
  holdout n >= 20, existing frozen verdicts only, no untested;
- pairing: exactly one held + one collapsed, same ability,
  |train share gap| <= 8pp, train sample ratio <= 2;
- inventory: >= 12 pairs, no tendency reused, >= 3 maps, >= 4 teams;
- anti-triviality: higher-train-share and larger-train-sample
  heuristics each score 35-65% on the manifest (ties 0.5);
- integrity: every displayed value traces to
  docs/grid-corpus-summary.json aggregates; no synthetic records.

Selection is deterministic: seeded search (seed 7) over valid matchings,
minimising heuristic imbalance. Aggregates only; cast origin, not
landing spot or intent.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "grid-corpus-summary.json"
OUT_JSON = ROOT / "docs" / "blind-challenge.json"
OUT_MD = ROOT / "docs" / "blind-challenge.md"
SEED = 7
TRIALS = 20000
PAIRS_WANTED = 12


def load_rows():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    rows = []
    for sl in data["slices"]:
        for side, tendencies in sl["sides"].items():
            for t in tendencies:
                if (t["train_share"] >= 0.7 and t["train_sample"] >= 12
                        and t["holdout_sample"] >= 20
                        and t["verdict"] in ("held", "collapsed")):
                    rows.append({
                        "team": sl["team"], "map": sl["map"], "side": side,
                        "ability": t["ability"], "zone": t["zone"],
                        "train_hits": t["train_hits"],
                        "train_sample": t["train_sample"],
                        "train_share": t["train_share"],
                        "holdout_hits": t["holdout_hits"],
                        "holdout_sample": t["holdout_sample"],
                        "holdout_share": t["holdout_share"],
                        "verdict": t["verdict"],
                    })
    return rows


def candidates(collapsed, held):
    out = []
    for h in held:
        if h["ability"] != collapsed["ability"]:
            continue
        if abs(h["train_share"] - collapsed["train_share"]) > 0.08:
            continue
        ratio = (max(h["train_sample"], collapsed["train_sample"])
                 / min(h["train_sample"], collapsed["train_sample"]))
        if ratio > 2:
            continue
        out.append(h)
    return out


def heuristic_accuracy(pairs, key):
    score = 0.0
    for collapsed, held in pairs:
        if held[key] > collapsed[key]:
            score += 1
        elif held[key] == collapsed[key]:
            score += 0.5
    return score / len(pairs)


def select_pairs(rows):
    held = [r for r in rows if r["verdict"] == "held"]
    collapsed = [r for r in rows if r["verdict"] == "collapsed"]
    cand = {id(c): candidates(c, held) for c in collapsed}
    rng = random.Random(SEED)
    best = None
    for _ in range(TRIALS):
        order = collapsed[:]
        rng.shuffle(order)
        used, pairs = set(), []
        for c in order:
            opts = [h for h in cand[id(c)] if id(h) not in used]
            if not opts:
                continue
            h = rng.choice(opts)
            used.add(id(h))
            pairs.append((c, h))
        if len(pairs) < PAIRS_WANTED:
            continue
        pairs = pairs[:PAIRS_WANTED]
        imbalance = (abs(heuristic_accuracy(pairs, "train_share") - 0.5)
                     + abs(heuristic_accuracy(pairs, "train_sample") - 0.5))
        if best is None or imbalance < best[0]:
            best = (imbalance, pairs)
            if imbalance == 0:
                break
    if best is None:
        raise SystemExit("NO-SHIP: fewer than 12 valid pairs")
    return best[1]


def check_gates(pairs, rows):
    held_n = sum(1 for r in rows if r["verdict"] == "held")
    coll_n = sum(1 for r in rows if r["verdict"] == "collapsed")
    flat = [r for pair in pairs for r in pair]
    gates = {
        "pairs": len(pairs),
        "maps": len({r["map"] for r in flat}),
        "teams": len({r["team"] for r in flat}),
        "higher_train_share_heuristic":
            round(heuristic_accuracy(pairs, "train_share"), 3),
        "larger_train_sample_heuristic":
            round(heuristic_accuracy(pairs, "train_sample"), 3),
        "eligible_held": held_n,
        "eligible_collapsed": coll_n,
        "always_held_accuracy_on_eligible":
            round(held_n / (held_n + coll_n), 3),
    }
    assert gates["pairs"] >= 12, gates
    assert gates["maps"] >= 3 and gates["teams"] >= 4, gates
    for key in ("higher_train_share_heuristic",
                "larger_train_sample_heuristic"):
        assert 0.35 <= gates[key] <= 0.65, gates
    keys = [(r["team"], r["map"], r["side"], r["ability"], r["zone"])
            for r in flat]
    assert len(set(keys)) == len(keys), "tendency reused"
    for collapsed, held in pairs:
        assert collapsed["verdict"] == "collapsed"
        assert held["verdict"] == "held"
        assert collapsed["ability"] == held["ability"]
        assert abs(collapsed["train_share"] - held["train_share"]) <= 0.08
        ratio = (max(collapsed["train_sample"], held["train_sample"])
                 / min(collapsed["train_sample"], held["train_sample"]))
        assert ratio <= 2
    return gates


def main():
    rows = load_rows()
    pairs = select_pairs(rows)
    gates = check_gates(pairs, rows)
    manifest = {
        "source": "docs/grid-corpus-summary.json aggregates only; "
                  "no raw GRID data",
        "method": "Curated historical contrasts: 12 same-ability pairs, "
                  "exactly one held and one collapsed frozen tendency "
                  "each (train >=70%, train n>=12, holdout n>=20, "
                  "train-share gap <=8pp, sample ratio <=2), selected "
                  "deterministically (seed 7) to balance naive "
                  "heuristics. Not a prevalence sample, not a "
                  "model-performance benchmark. Cast origin only.",
        "design_credit": "External GPT reviewer (relay-claimed "
                         "gpt-6.3-astra) chose the lever and set the "
                         "ship gates; implemented and verified here.",
        "gates": gates,
        "pairs": [
            {"ability": held["ability"],
             "cards": [collapsed, held]}
            for collapsed, held in pairs
        ],
    }
    OUT_JSON.write_text(json.dumps(manifest, indent=1, ensure_ascii=False)
                        + "\n", encoding="utf-8")
    lines = [
        "# Blind Prep Challenge (round 27)",
        "",
        "Two frozen tendencies, one prep slot: which one held on unseen",
        "series? The live demo deals 3 rounds from the 12 curated pairs",
        "in `docs/blind-challenge.json` (`demo/blind-challenge.js`).",
        "",
        "## Why paired",
        "",
        f"Among strong-train tendencies (train >= 70%, n >= 12, holdout",
        f"n >= 20), {gates['eligible_held']} held vs "
        f"{gates['eligible_collapsed']} collapsed — always guessing HELD",
        f"scores {gates['always_held_accuracy_on_eligible']:.1%}. An",
        "unpaired guessing game would be trivial and dishonest. Each",
        "pair therefore contains exactly one held and one collapsed",
        "tendency of the same ability, matched on train share (gap",
        "<= 8pp) and sample size (ratio <= 2).",
        "",
        "## Ship gates (predeclared, all pass)",
        "",
        f"- {gates['pairs']} pairs, no tendency reused, "
        f"{gates['maps']} maps, {gates['teams']} teams.",
        f"- Higher-train-share heuristic: "
        f"{gates['higher_train_share_heuristic']:.1%} on the manifest.",
        f"- Larger-train-sample heuristic: "
        f"{gates['larger_train_sample_heuristic']:.1%} on the manifest.",
        "- Every value traces to `docs/grid-corpus-summary.json`",
        "  aggregates; zero synthetic records, zero untested tendencies.",
        "- Pre-pick UI renders train fields only; holdout values appear",
        "  only after the pick (the manifest itself is public, like the",
        "  rest of the evidence — inspecting it is inspecting the audit).",
        "",
        "## Honest limits",
        "",
        "Pairs are retrospectively curated from known holdout outcomes",
        "for UI-masked play (outcomes are in the public manifest —",
        "honor-system blind), not a prospective test or coach",
        "validation; 3-round scores are illustrative only. The 50%",
        "heuristic scores are a curation target on this manifest, not",
        "a model benchmark. Curated contrasts, not prevalence: in the",
        "full corpus most",
        "strong habits hold, and the challenge deliberately over-samples",
        "collapses so the prep-slot decision is real. A challenge score",
        "does not measure scouting skill and is not the 66.9% vs 40.0%",
        "fixed-budget result. Cast origin only — not landing spot, not",
        "intent. Design credit: external GPT reviewer (relay-claimed",
        "gpt-6.3-astra) chose this lever over schematic minimaps, aim",
        "reparse and navigation polish, and set these gates; forecast",
        "competitiveness +0.25..+0.60, 75% gate-pass chance.",
        "",
        "Regenerate: `python3 tools/blind_challenge.py` (deterministic,",
        "seed 7). Tests: `tests/test_blind_challenge.py`.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print("pairs", gates)


if __name__ == "__main__":
    main()
