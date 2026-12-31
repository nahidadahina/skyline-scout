#!/usr/bin/env python3
"""Executable falsification template (the bonus-story act, productized).

Declare a claim, a strong baseline, and a pass threshold BEFORE looking
at results; the tool prints a predeclared verdict sheet. It computes
nothing about your data — it enforces the discipline: threshold first,
baseline named, negative result publishable.

Example (the strong-baseline challenge we ran on ourselves):
  python3 tools/hypothesis_template.py --claim "Scout beats support-gated analyst" \
    --baseline "train n>=12 then share" --metric "validated yield pp" \
    --threshold 2.0 --observed 1.1 --ci-low -1.3 --ci-high 3.4
Verdict: NOT DEMONSTRATED (CI includes 0) — publish anyway.
"""
import argparse
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--claim", required=True)
    p.add_argument("--baseline", required=True, help="strongest simple alternative, named")
    p.add_argument("--metric", required=True)
    p.add_argument("--threshold", type=float, required=True, help="predeclared pass bar")
    p.add_argument("--observed", type=float, default=None)
    p.add_argument("--ci-low", type=float, default=None)
    p.add_argument("--ci-high", type=float, default=None)
    a = p.parse_args()
    print(f"Claim: {a.claim}\nStrong baseline: {a.baseline}\nMetric: {a.metric}")
    print(f"Predeclared threshold: {a.threshold}")
    if a.observed is None:
        print("Verdict: PENDING — freeze this sheet before running the test.")
        return 0
    print(f"Observed: {a.observed} (CI [{a.ci_low}, {a.ci_high}])")
    if a.ci_low is not None and a.ci_low <= 0 <= (a.ci_high or 0):
        verdict = "NOT DEMONSTRATED (CI includes 0) — publish the negative result"
    elif a.observed >= a.threshold:
        verdict = "PASS — claim survives its strong baseline"
    else:
        verdict = "FAIL — below predeclared threshold; revise the claim, not the bar"
    print("Verdict:", verdict)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
