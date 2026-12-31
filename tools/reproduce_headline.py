#!/usr/bin/env python3
"""Recompute Skyline Scout's headline result from the frozen ledgers.

Scope (read this before quoting the output): this script recomputes the
published arithmetic from the committed, publicly distributable aggregate
ledgers in ``docs/`` -- ``prep-budget.json`` (fixed-budget slot outcomes)
and ``paired-ledger.json`` (per-slice paired comparison). It does NOT
re-run the raw GRID pipeline: the licensed raw data is not in this
repository and is not redistributed, so tendency extraction, the
train/holdout split, and per-slice ranking cannot be re-derived here.
What it proves is narrower and checkable by anyone with a fresh
checkout: the frozen aggregate counts reproduce the headline numbers
(+27.0pp, 66.9% vs 40.0%, paired 78/44/4, Shapley +15.5/+11.5pp)
exactly, and the two ledgers agree with each other.

Zero dependencies, standard library only. Exit code 0 iff every check
passes, so it can gate CI or a PyCharm run configuration
(``.run/Reproduce_Headline_Results.run.xml``).
"""

import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# Published headline values (README / docs/prep-budget.md /
# docs/paired-ledger.md / docs/yield-decomposition.md). Counts are
# checked exactly; percentages to the published 0.1pp rounding.
PUBLISHED = {
    "slices": 126,
    "slots_per_policy": 378,
    "naive": {"held": 151, "collapsed": 66, "untested": 161, "yield_pct": 40.0},
    "evidence": {"held": 253, "collapsed": 39, "untested": 86, "yield_pct": 66.9},
    "gain_pp": 27.0,
    "paired": {"wins": 78, "ties": 44, "losses": 4},
    "shapley_coverage_pp": 15.5,
    "shapley_quality_pp": 11.5,
}

CHECKS = []


def check(label, computed, published, tol=0.0):
    ok = abs(computed - published) <= tol
    CHECKS.append(ok)
    shown = f"{computed:.4g}" if isinstance(computed, float) else str(computed)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}: computed {shown} "
          f"vs published {published}")
    return ok


def load(name):
    with open(DOCS / name, encoding="utf-8") as fh:
        return json.load(fh)


def receipt(passed, total, started):
    """Compact, paste-able run receipt; conclusion stays above it."""
    try:
        commit = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:  # noqa: BLE001 - receipt must never break the gate
        commit = ""
    print(f"Receipt: {passed}/{total} checks | commit "
          f"{commit or 'unknown (not a git checkout)'} | "
          f"python {platform.python_version()} "
          f"{platform.system()} {platform.machine()} | "
          f"{time.monotonic() - started:.2f}s | "
          "sources docs/prep-budget.json + docs/paired-ledger.json")


def main():
    started = time.monotonic()
    budget = load("prep-budget.json")
    paired = load("paired-ledger.json")
    k3 = budget["budgets"]["3"]
    naive, evidence = k3["naive"], k3["evidence"]

    print("Skyline Scout — headline reproduction from frozen ledgers")
    print("Sources: docs/prep-budget.json, docs/paired-ledger.json "
          "(aggregate counts only; no raw GRID data)")
    print()

    print("1) Fixed budget K=3: validated yield (held / allocated slots)")
    check("slices", budget["slices"], PUBLISHED["slices"])
    for name, policy in (("naive", naive), ("evidence", evidence)):
        pub = PUBLISHED[name]
        slots = policy["allocated_slots"]
        check(f"{name} slots", slots, PUBLISHED["slots_per_policy"])
        for field in ("held", "collapsed", "untested"):
            check(f"{name} {field}", policy[field], pub[field])
        check(f"{name} held+collapsed+untested = slots",
              policy["held"] + policy["collapsed"] + policy["untested"], slots)
        yield_pct = 100.0 * policy["held"] / slots
        # Published to 0.1pp from the ledger's stored 4dp rate
        # (naive 151/378 = 39.947% -> stored 0.3995 -> 40.0%).
        check(f"{name} yield %", yield_pct, pub["yield_pct"], tol=0.06)
        # The ledger's stored rate must match its own counts.
        check(f"{name} stored validated_yield matches counts",
              policy["validated_yield"], policy["held"] / slots, tol=5e-5)
    gain_pp = 100.0 * (evidence["held"] - naive["held"]) / naive["allocated_slots"]
    check("yield gain (pp)", gain_pp, PUBLISHED["gain_pp"], tol=0.05)
    check("ledger yield_gain_pp matches counts",
          k3["yield_gain_pp"], gain_pp, tol=0.01)
    print(f"     -> evidence {evidence['held']}/{evidence['allocated_slots']} "
          f"= {100.0 * evidence['held'] / evidence['allocated_slots']:.1f}% vs "
          f"naive {naive['held']}/{naive['allocated_slots']} "
          f"= {100.0 * naive['held'] / naive['allocated_slots']:.2f}% "
          f"(published 40.0%) "
          f"(+{gain_pp:.1f}pp); extra held {evidence['held'] - naive['held']} "
          f"= {naive['untested'] - evidence['untested']} fewer untested + "
          f"{naive['collapsed'] - evidence['collapsed']} fewer collapsed")
    print()

    print("2) Paired per-slice ledger (evidence vs naive, same slices)")
    check("paired slices", paired["slices"], PUBLISHED["slices"])
    check("paired k", paired["k"], 3)
    for field in ("wins", "ties", "losses"):
        check(f"paired {field}", paired[field], PUBLISHED["paired"][field])
    check("wins+ties+losses = slices",
          paired["wins"] + paired["ties"] + paired["losses"], paired["slices"])
    # Cross-ledger identity: the paired total must equal the slot gain.
    check("paired total_diff_slots = evidence held - naive held",
          paired["total_diff_slots"], evidence["held"] - naive["held"])
    check("paired mean_diff_slots matches total/slices",
          paired["mean_diff_slots"],
          paired["total_diff_slots"] / paired["slices"], tol=5e-5)
    print(f"     -> {paired['wins']} wins / {paired['ties']} ties / "
          f"{paired['losses']} losses across {paired['slices']} slices; "
          f"total +{paired['total_diff_slots']} held slots")
    print()

    print("3) Shapley split: yield = tested coverage x held-among-tested")
    def components(policy):
        slots = policy["allocated_slots"]
        tested = policy["held"] + policy["collapsed"]
        return tested / slots, policy["held"] / tested

    cov_n, qual_n = components(naive)
    cov_e, qual_e = components(evidence)
    # Shapley: each factor's change times the average of the other factor.
    coverage_pp = 100.0 * (cov_e - cov_n) * (qual_n + qual_e) / 2.0
    quality_pp = 100.0 * (qual_e - qual_n) * (cov_n + cov_e) / 2.0
    print(f"     coverage {100 * cov_n:.1f}% -> {100 * cov_e:.1f}%; "
          f"held-among-tested {100 * qual_n:.1f}% -> {100 * qual_e:.1f}%")
    check("Shapley coverage effect (pp)", coverage_pp,
          PUBLISHED["shapley_coverage_pp"], tol=0.05)
    check("Shapley conditional-quality effect (pp)", quality_pp,
          PUBLISHED["shapley_quality_pp"], tol=0.05)
    check("Shapley parts sum to total gain (pp)",
          coverage_pp + quality_pp, gain_pp, tol=1e-9)
    print(f"     -> +{coverage_pp:.1f}pp from choosing verifiable reads, "
          f"+{quality_pp:.1f}pp from better picks among tested reads")
    print()

    passed, total = sum(CHECKS), len(CHECKS)
    print(f"Consistency: {passed}/{total} checks passed")
    if passed == total:
        print("RESULT: PASS — frozen ledgers reproduce the headline "
              "(+27.0pp, 66.9% vs 40.0%, paired 78/44/4, "
              "Shapley +15.5/+11.5pp).")
        print("Scope: aggregate-ledger arithmetic only. Raw GRID data is "
              "licensed and not redistributed; tendency extraction, "
              "splitting and ranking are not re-run here.")
        receipt(passed, total, started)
        return 0
    print("RESULT: FAIL — a ledger no longer matches the published headline.")
    receipt(passed, total, started)
    return 1


if __name__ == "__main__":
    sys.exit(main())
