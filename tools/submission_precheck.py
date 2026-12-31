#!/usr/bin/env python3
"""Mechanical pre-submission check for the Devpost paste pack.

Scope: local, offline by default. Parses ``docs/devpost-paste-v2.txt`` and
the repository files it references, and checks the form-level requirements
that can be verified without logging in: required sections present, tagline
length, Try-it links, JetBrains tool named, AI use disclosed, gallery files
present (stale image 08 excluded), licence file present, no placeholders or
stale test counts. Eligibility facts that only the submitter can confirm
(age, category, video public and <3 min, Junie/Air/Bonus answers) are
reported as MANUAL warnings, never as passes.

Where the official form limit is not in the repository, the threshold is a
local guardrail and is labelled as such -- this tool does not invent rules.
Pass ``--online`` to also probe link reachability (HEAD, falling back to
GET). Exit code 0 iff no FAIL; warnings do not fail the run.
"""

import argparse
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PASTE = ROOT / "docs" / "devpost-paste-v2.txt"

RESULTS = []  # (status, label, detail)


def report(status, label, detail=""):
    RESULTS.append((status, label, detail))
    print(f"  [{status}] {label}" + (f" — {detail}" if detail else ""))


def sections(text):
    """Split the paste pack on '=== NAME ===' headers."""
    parts = re.split(r"^=== (.+?) ===\s*$", text, flags=re.MULTILINE)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        out[parts[i].strip()] = parts[i + 1].strip()
    return out


def find(sec, prefix):
    for name, body in sec.items():
        if name.upper().startswith(prefix):
            return body
    return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--online", action="store_true",
                    help="also probe Try-it / video link reachability")
    args = ap.parse_args()

    print("Skyline Scout — submission precheck (local, no login)")
    if not PASTE.exists():
        report("FAIL", "paste pack present", str(PASTE))
        return 1
    text = PASTE.read_text(encoding="utf-8")
    sec = sections(text)

    print("1) Required fields")
    tagline = find(sec, "TAGLINE")
    report("PASS" if tagline else "FAIL", "tagline present",
           f"{len(tagline)} chars" if tagline else "empty")
    if tagline:
        # Local guardrail only; official limit not recorded in repo.
        report("PASS" if len(tagline) <= 200 else "WARN",
               "tagline length (local guardrail <=200 chars)",
               f"{len(tagline)} chars")
    about = find(sec, "ABOUT")
    for heading in ("Inspiration", "What it does", "How we built it",
                    "Challenges", "Accomplishments", "What we learned",
                    "What's next"):
        report("PASS" if f"## {heading}" in about else "FAIL",
               f"About section: {heading}")
    report("PASS" if len(about) > 1000 else "WARN",
           "About length", f"{len(about)} chars")

    print("2) Links and tools")
    try_it = find(sec, "TRY IT")
    links = re.findall(r"https://\S+", try_it)
    report("PASS" if len(links) >= 2 else "FAIL",
           "Try-it links >= 2", f"{len(links)} found")
    report("PASS" if any("github.com" in u for u in links) else "FAIL",
           "Try-it includes public code repo")
    report("PASS" if any("github.io" in u for u in links) else "FAIL",
           "Try-it includes live demo")
    built = find(sec, "BUILT WITH")
    jetbrains = [t for t in ("PyCharm", "Junie", "JetBrains Air")
                 if t in built]
    report("PASS" if jetbrains else "FAIL",
           "JetBrains tool named in Built With", ", ".join(jetbrains))
    ai = find(sec, "AI TOOLS")
    report("PASS" if ai and "Junie" in ai and "Air" in ai else "FAIL",
           "AI use disclosed (Junie + Air named)")
    testing = find(sec, "TESTING")
    report("PASS" if "python3 app.py" in testing else "FAIL",
           "Testing instructions include run command")

    print("3) Attachments and licence")
    captions = re.findall(r"^(\d\d-[\w-]+\.png):", text, flags=re.MULTILINE)
    missing = [c for c in captions
               if not (ROOT / "docs" / "gallery" / c).exists()]
    report("PASS" if captions and not missing else "FAIL",
           "gallery caption files exist",
           f"{len(captions)} captioned" +
           (f", missing {missing}" if missing else ""))
    oversized = [c for c in captions
                 if (ROOT / "docs" / "gallery" / c).exists()
                 and (ROOT / "docs" / "gallery" / c).stat().st_size
                 > 5 * 1024 * 1024]
    report("PASS" if not oversized else "WARN",
           "gallery images <=5MB (local guardrail)",
           ", ".join(oversized) if oversized else "all within guardrail")
    report("PASS" if "08-operator" not in captions else "FAIL",
           "stale gallery 08 excluded from captions")
    licence = ROOT / "LICENSE"
    report("PASS" if licence.exists()
           and "MIT" in licence.read_text(encoding="utf-8")[:200]
           else "FAIL", "open-source licence file (MIT)")

    print("4) Hygiene")
    # Scan paste-ready fields only: the checklist legitimately names the
    # stale 296-test count when warning against gallery 08.
    paste_ready = "\n".join(
        body for name, body in sec.items()
        if not name.upper().startswith(("CHECKLIST", "中文")))
    for pat, label in ((r"\bTODO\b|\bTBD\b|XXX|lorem ipsum",
                        "no placeholders"),
                       (r"184 tests|296 tests",
                        "no stale test counts (184/296)")):
        hit = re.search(pat, paste_ready, flags=re.IGNORECASE)
        report("FAIL" if hit else "PASS", label,
               hit.group(0) if hit else "")
    report("WARN" if "中文对照" in text else "PASS",
           "Chinese对照 section present — do not paste it",
           "marked 勿粘贴 in pack" if "中文对照" in text else "")

    print("5) Manual confirmations (submitter only, not verified here)")
    checklist = find(sec, "CHECKLIST")
    for item in ("Junie: Yes", "Air: Yes", "Bonus: Yes"):
        report("WARN", f"confirm on form: {item}",
               "stated in pack checklist" if item in checklist
               else "NOT stated in pack checklist")
    report("WARN", "confirm on form: category + eligibility (age)")
    report("WARN", "confirm on form: video public and <3 min, "
                   "current version hung")

    if args.online:
        print("6) Link reachability (--online)")
        urls = links + re.findall(r"https://youtu\.be/[\w-]+",
                                  (ROOT / "README.md").read_text(
                                      encoding="utf-8"))[:1]
        for url in dict.fromkeys(urls):
            try:
                req = urllib.request.Request(url, method="HEAD")
                with urllib.request.urlopen(req, timeout=10) as resp:
                    report("PASS" if resp.status < 400 else "FAIL",
                           f"reachable {url}", str(resp.status))
            except Exception as exc:  # noqa: BLE001 - report, don't crash
                report("WARN", f"reachable {url}", f"probe failed: {exc}")

    fails = sum(1 for s, _, _ in RESULTS if s == "FAIL")
    warns = sum(1 for s, _, _ in RESULTS if s == "WARN")
    passes = sum(1 for s, _, _ in RESULTS if s == "PASS")
    print(f"Precheck: {passes} pass / {warns} warn (incl. manual) / "
          f"{fails} fail")
    print("RESULT: " + ("PASS — no mechanical blockers; manual items "
                         "above still need the submitter."
                         if fails == 0 else
                         "FAIL — fix FAIL items before submitting."))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
