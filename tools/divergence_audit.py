#!/usr/bin/env python3
"""Slot-level divergence audit: Scout picks vs strong-baseline picks.

PREDECLARED: all 126 matchups; manual/strong-baseline selection identical
to tools/workflow_cost.py (support gate n>=12, then train share, Wilson
low >=50% bar, max 3); Scout picks = shipped watchcards. Report every
divergent slot with holdout verdict both ways, no subset selection,
outcome reported either way. Cast origin, not landing spot.
Outputs docs/divergence-audit.json/.md.
"""
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from workflow_cost import candidates, manual_sheet

ROOT = Path(__file__).resolve().parent.parent

def main():
    corpus = json.loads((ROOT / "docs/grid-corpus-summary.json").read_text())
    watch = json.loads((ROOT / "docs/watchcards.json").read_text())
    ws_by_key = {(w["team"], w["map"]): w for w in watch["worksheets"]}
    rows_out, shared = [], 0
    scout_only = manual_only = 0
    so_held = mo_held = so_tested = mo_tested = 0
    for s in corpus["slices"]:
        rows = candidates(s)
        by_key = {(r["side"], r["ability"], r["zone"]): r for r in rows}
        picks, _ = manual_sheet(rows)
        ws = ws_by_key[(s["team"], s["map"])]
        mk = {(p["side"], p["ability"], p["zone"]) for p in picks}
        sk = {(c["side"], c["ability"], c["zone"]) for c in ws["cards"]}
        shared += len(mk & sk)
        for label, keys in (("scout_only", sk - mk), ("manual_only", mk - sk)):
            for k in sorted(keys):
                r = by_key.get(k, {})
                verdict = r.get("verdict", "unknown")
                if label == "scout_only":
                    scout_only += 1
                    so_tested += verdict in ("held", "collapsed")
                    so_held += verdict == "held"
                else:
                    manual_only += 1
                    mo_tested += verdict in ("held", "collapsed")
                    mo_held += verdict == "held"
                rows_out.append({
                    "team": s["team"], "map": s["map"], "path": label,
                    "side": k[0], "ability": k[1], "zone": k[2],
                    "train_hits": r.get("train_hits"), "train_sample": r.get("train_sample"),
                    "train_share": r.get("train_share"),
                    "holdout_hits": r.get("holdout_hits"), "holdout_sample": r.get("holdout_sample"),
                    "verdict": verdict})
    data = {"protocol": "predeclared in tools/divergence_audit.py; all 126 matchups; every divergent slot listed",
            "shared_slots": shared, "scout_only": scout_only, "manual_only": manual_only,
            "scout_only_held": f"{so_held}/{so_tested} tested",
            "manual_only_held": f"{mo_held}/{mo_tested} tested",
            "divergent_slots": rows_out,
            "caveats": ["Small divergent counts; no significance claimed.",
                        "Neither selection rule is ground truth.",
                        "Cast origin, not landing spot; aggregates only."]}
    (ROOT / "docs/divergence-audit.json").write_text(json.dumps(data, indent=2) + "\n")
    lines = ["# Divergence audit — Scout vs strong-baseline slot picks", "",
             f"Shared picks: {shared}. Scout-only: {scout_only} "
             f"(held {so_held}/{so_tested} tested). Manual-only: {manual_only} "
             f"(held {mo_held}/{mo_tested} tested).", "",
             "Every divergent slot (predeclared, all 126 matchups):", "",
             "| Team | Map | Path | Side | Ability | Zone | Train | Holdout | Verdict |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows_out:
        lines.append(f"| {r['team']} | {r['map']} | {r['path']} | {r['side']} | {r['ability']} "
                     f"| {r['zone']} | {r['train_hits']}/{r['train_sample']} "
                     f"| {r['holdout_hits']}/{r['holdout_sample']} | {r['verdict']} |")
    lines += ["", "Caveats: small counts, no significance claimed; neither rule is "
              "ground truth; cast origin, not landing spot."]
    (ROOT / "docs/divergence-audit.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({k: v for k, v in data.items() if k != "divergent_slots"}, indent=2))

if __name__ == "__main__":
    main()
