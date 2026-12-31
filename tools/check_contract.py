#!/usr/bin/env python3
"""Read-only check of docs/agent-maintenance-contract.md boundaries."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []

# Zero third-party dependencies: no requirements / package manifests.
for name in ("requirements.txt", "pyproject.toml", "package.json"):
    if (ROOT / name).exists():
        failures.append(f"dependency manifest present: {name}")

# No GRID raw data tracked by git (local gitignored copies are allowed).
import subprocess

tracked = subprocess.run(
    ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True
).stdout.splitlines()
for rel in tracked:
    if "grid_local" in Path(rel).parts:
        failures.append(f"GRID local data tracked: {rel}")
        break

# No obvious secrets in tracked text files.
secret = re.compile(r"(sk-[A-Za-z0-9]{20,}|api[_-]?key\s*=\s*['\"][^'\"]+)", re.I)
for p in list(ROOT.glob("*.py")) + list((ROOT / "tools").glob("*.py")):
    if secret.search(p.read_text(encoding="utf-8", errors="ignore")):
        failures.append(f"possible secret in {p.relative_to(ROOT)}")

# Protected statistical core still present.
analysis = (ROOT / "analysis.py").read_text(encoding="utf-8")
for token in ("wilson", "schema"):
    if token not in analysis.lower():
        failures.append(f"analysis.py missing expected token: {token}")

if failures:
    print("CONTRACT FAIL")
    for f in failures:
        print("-", f)
    sys.exit(1)
print("CONTRACT OK")
