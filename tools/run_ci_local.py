#!/usr/bin/env python3
"""Local equivalent of docs/ci-workflow.yml.

The live GitHub Actions path (.github/workflows/ci.yml) is blocked by a
403 workflow-permission limit on the connector, so CI is NOT green and
must not be claimed as such. This runner executes the same steps locally:
unit tests, docs check, submission precheck, headline reproduce.
Exit code is non-zero if any step fails.
"""
import subprocess, sys
STEPS = [
    ("Unit tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests"]),
    ("Docs evidence check", [sys.executable, "tools/check_docs.py"]),
    ("Submission precheck", [sys.executable, "tools/submission_precheck.py"]),
    ("Headline reproduce", [sys.executable, "tools/reproduce_headline.py"]),
]
def main():
    failed = []
    for name, cmd in STEPS:
        print(f"\n=== {name}: {' '.join(cmd)} ===")
        if subprocess.run(cmd).returncode != 0:
            failed.append(name)
    print("\nCI-local:", "FAIL " + ", ".join(failed) if failed else "PASS all steps (local equivalent only; live CI not activated)")
    return 1 if failed else 0
if __name__ == "__main__":
    raise SystemExit(main())
