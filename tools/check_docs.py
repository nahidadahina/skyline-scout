#!/usr/bin/env python3
"""Check published expanded-coverage headlines against aggregate JSON.

Run from any directory: python3 tools/check_docs.py [--root REPO_ROOT].
Checks are declared independently of the runner so additional aggregate/report
families can be added without changing how results are compared or printed.
"""
import argparse
import html
import json
import re
import sys
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
NUMBER = r"(?<![\d.,])(?P<value>\d[\d,]*(?:\.\d+)?)"


@dataclass(frozen=True)
class Check:
    source: str
    label: str
    text: str
    pattern: str
    expected: object
    percent: bool = False


def plain_text(text):
    text = re.sub(r"<[^>]*>", " ", text)
    text = html.unescape(text).replace("*", "").replace("`", "")
    return " ".join(text.split())


def section(text, pattern):
    match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
    return plain_text(match.group(0)) if match else ""


def load_json(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def checks_for_expanded(root):
    summary = load_json(root, "docs/grid-expanded-summary.json")
    validation = load_json(root, "docs/grid-validation-expanded.json")
    callouts = load_json(root, "docs/callout-map.json")
    readme = plain_text((root / "README.md").read_text(encoding="utf-8"))
    readme = section(readme, r"Expanded coverage:.*?(?=Example contrast:|$)")
    page = (root / "index.html").read_text(encoding="utf-8")
    evidence = section(page, r"<p\b(?=[^>]*\bid=['\"]evidenceLine['\"])[^>]*>.*?</p\s*>")
    results = section(page, r"<h3\b[^>]*>\s*All\b.*?</p\s*>")

    totals = summary["totals"]
    verdicts = validation["verdict_totals"]
    held, collapsed, untested = (verdicts[key] for key in
                                 ("held", "collapsed", "untested"))
    tested = held + collapsed
    rate = (Decimal(100 * held) / Decimal(tested)).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP) if tested else None
    maps = len({row["map"] for row in summary["slices"]})

    checks = []

    def add(source, text, label, pattern, expected, percent=False):
        checks.append(Check(source, label, text, pattern, expected, percent))

    for source, text in (("README.md", readme), ("index.html", evidence)):
        add(source, text, "coverage slices",
            NUMBER + r"(?: team×map slices|-slice deep dive)",
            totals["slices"])
        add(source, text, "unique series", NUMBER + r" unique series", totals["unique_series"])
        add(source, text, "slice events", NUMBER + r" slice-event records", totals["events_sum_over_slices"])
        add(source, text, "slice rounds", NUMBER + r" rounds", totals["rounds_sum_over_slices"])
    add("README.md", readme, "coverage maps", NUMBER + r" maps\b", maps)

    add("README.md", readme, "repeated coverage slices", r"runs on " + NUMBER + r" slices", totals["slices"])
    add("index.html", results, "validation slices", r"All " + NUMBER + r" slices", totals["slices"])
    add("README.md", readme, "frozen tendencies", r"all " + NUMBER + r" frozen tendencies", held + collapsed + untested)
    add("index.html", results, "frozen tendencies", r"\(" + NUMBER + r" tendencies\)", held + collapsed + untested)

    for source, text in (("README.md", readme), ("index.html", results)):
        for label, value in (("held", held), ("collapsed", collapsed), ("untested", untested)):
            add(source, text, label, NUMBER + r" " + label + r"\b", value)

    add("README.md", readme, "held among tested", NUMBER + r" of [\d,]+ tested", held)
    add("README.md", readme, "tested tendencies", r"[\d,]+ of " + NUMBER + r" tested", tested)
    add("index.html", results, "tested tendencies", NUMBER + r" tendencies with holdout", tested)
    add("README.md", readme, "held rate", NUMBER + r"%\)", rate, True)
    add("index.html", results, "held rate", NUMBER + r"% held", rate, True)
    add("docs/callout-map.json", callouts["purpose"], "callout map count",
        NUMBER + r" maps\b", len(callouts["maps"]))
    return checks


def checks_for_corpus(root):
    """Corpus-scale headlines vs docs/grid-corpus-summary.json."""
    path = root / "docs/grid-corpus-summary.json"
    if not path.exists():
        return []
    corpus = load_json(root, "docs/grid-corpus-summary.json")
    readme = plain_text((root / "README.md").read_text(encoding="utf-8"))
    readme = section(readme, r"Full corpus:.*?(?=Expanded coverage:|$)")
    page = (root / "index.html").read_text(encoding="utf-8")
    evidence = section(page, r"<p\b(?=[^>]*\bid=['\"]evidenceLine['\"])[^>]*>.*?</p\s*>")
    results = section(page, r"<h3\b[^>]*>\s*Corpus scale:.*?</p\s*>")
    t, v, b = corpus["totals"], corpus["verdict_totals"], corpus["baselines"]
    checks = []

    def add(source, text, label, pattern, expected, percent=False):
        checks.append(Check(source, label, text, pattern, expected, percent))

    for source, text in (("README.md", readme), ("index.html", evidence)):
        add(source, text, "corpus series", NUMBER + r"(?: of [\d,]+ valid| valid GRID series| valid series)",
            t["series_parsed"])
        add(source, text, "corpus casts", NUMBER + r" utility casts",
            t["utility_casts"])
        add(source, text, "corpus teams", NUMBER + r" teams", t["teams"])
        add(source, text, "corpus maps", NUMBER + r" maps\b",
            len(t["maps"]))
    for source, text in (("README.md", readme), ("index.html", results)):
        add(source, text, "corpus slices", NUMBER + r" slices",
            t["slices_with_holdout"])
        add(source, text, "corpus tendencies",
            NUMBER + r"(?: frozen tendencies| tendencies)",
            t["tendencies_frozen"])
        for label in ("held", "collapsed", "untested"):
            add(source, text, "corpus " + label,
                NUMBER + r" " + label + r"\b", v[label])
        add(source, text, "corpus held rate", NUMBER + r"%",
            Decimal(str(round(b["held_rate"] * 100, 1))), True)
    return checks


def run_checks(checks):
    ok = True
    for check in checks:
        match = re.search(check.pattern, check.text, re.IGNORECASE)
        found = match.group("value") if match else None
        number = Decimal(found.replace(",", "")) if found is not None else None
        passed = check.expected is not None and number == check.expected
        suffix = "%" if check.percent else ""
        expected = f"{check.expected}{suffix}" if check.expected is not None else "undefined (no tested tendencies)"
        actual = f"{found}{suffix}" if found is not None else "missing"
        print(f"{'OK' if passed else 'FAIL'} {check.source}: {check.label}: "
              f"expected {expected}, found {actual}")
        ok &= passed
    return ok


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="repository or fixture root")
    args = parser.parse_args(argv)
    try:
        checks = checks_for_expanded(args.root) + checks_for_corpus(args.root)
        return 0 if run_checks(checks) else 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR loading documentation inputs: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())