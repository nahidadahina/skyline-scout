import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CHECKER = Path(__file__).resolve().parent.parent / "tools" / "check_docs.py"


class CheckDocsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "docs").mkdir()
        self.write_json("grid-expanded-summary.json", {
            "totals": {"slices": 2, "unique_series": 1234,
                       "slice_series": 1250, "events_sum_over_slices": 123456,
                       "rounds_sum_over_slices": 2345},
            "slices": [{"map": "Lotus"}, {"map": "Ascent"}],
        })
        self.write_json("grid-validation-expanded.json", {
            "verdict_totals": {"held": 2, "collapsed": 1, "untested": 4},
            "tendencies_tested": 7,
        })
        self.write_json("callout-map.json", {
            "purpose": "Calibration across 3 maps (Lotus, Ascent, Haven).",
            "maps": [{"map": "Lotus"}, {"map": "Ascent"}, {"map": "Haven"}],
        })
        self.write_text("README.md", """**Expanded coverage: 2 team×map slices.**
now runs on 2 slices (1,234 unique series, 123,456 slice-event records summed across slices,
2,345 rounds, 2 maps). Holdout validation over all 7
frozen tendencies: **2 held / 1 collapsed / 4 untested** —
2 of 3 tested tendencies held (66.7%) at ≥50% on unseen series.
Example contrast: irrelevant.
""")
        self.write_text("index.html", """<p id="evidenceLine"><strong>2 team×map slices · 1,234 unique series · 123,456 slice-event records summed across slices · 2,345 rounds</strong>
across 2 maps (Lotus, Ascent).</p>
<h3>All 2 slices</h3>
<p class="meta">The same frozen-tendency test run on every slice (7 tendencies):
<strong>2 held · 1 collapsed · 4 untested</strong> — of the 3 tendencies with holdout
casts, <strong>66.7% held</strong> at ≥50% share.</p>
""")

    def write_json(self, name, value):
        (self.root / "docs" / name).write_text(json.dumps(value), encoding="utf-8")

    def write_text(self, name, value):
        (self.root / name).write_text(value, encoding="utf-8")

    def replace(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def run_checker(self):
        return subprocess.run([sys.executable, str(CHECKER), "--root", str(self.root)],
                              capture_output=True, text=True,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})

    def test_matching_formatted_headlines_and_distinct_map_scopes(self):
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("expected", result.stdout)
        self.assertIn("found", result.stdout)
        self.assertIn("66.7%", result.stdout)
        self.assertIn("callout", result.stdout.lower())

    def test_each_headline_mismatch_fails_even_if_correct_value_appears_elsewhere(self):
        cases = [
            ("README.md", "coverage: 2 team", "coverage: 3 team"),
            ("README.md", "runs on 2 slices", "runs on 3 slices"),
            ("README.md", "1,234 unique series", "1,235 unique series"),
            ("README.md", "123,456 slice-event", "123,457 slice-event"),
            ("README.md", "2,345 rounds", "2,346 rounds"),
            ("README.md", "2 maps", "3 maps"),
            ("README.md", "all 7", "all 8"),
            ("README.md", "2 held /", "3 held /"),
            ("README.md", "1 collapsed", "2 collapsed"),
            ("README.md", "4 untested", "5 untested"),
            ("README.md", "2 of 3 tested", "1 of 3 tested"),
            ("README.md", "of 3 tested", "of 4 tested"),
            ("README.md", "66.7%", "66.8%"),
            ("index.html", "2 team×map slices", "3 team×map slices"),
            ("index.html", "1,234 unique series", "1,235 unique series"),
            ("index.html", "123,456 slice-event", "123,457 slice-event"),
            ("index.html", "2,345 rounds", "2,346 rounds"),
            # index evidence-line map count is corpus scope now and is
            # checked by checks_for_corpus when the corpus JSON exists.
            ("index.html", "All 2 slices", "All 3 slices"),
            ("index.html", "7 tendencies", "8 tendencies"),
            ("index.html", "2 held ·", "3 held ·"),
            ("index.html", "1 collapsed", "2 collapsed"),
            ("index.html", "4 untested", "5 untested"),
            ("index.html", "3 tendencies with", "4 tendencies with"),
            ("index.html", "66.7%", "66.8%"),
        ]
        for name, old, new in cases:
            with self.subTest(name=name, old=old):
                path = self.root / name
                original = path.read_text(encoding="utf-8")
                self.replace(name, old, new)
                result = self.run_checker()
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn("FAIL", result.stdout)
                self.assertIn("expected", result.stdout)
                self.assertIn("found", result.stdout)
                path.write_text(original, encoding="utf-8")

    def test_callout_count_mismatch_fails(self):
        self.replace("docs/callout-map.json", "3 maps", "4 maps")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("callout", result.stdout.lower())
        self.assertIn("FAIL", result.stdout)

    def test_callout_map_list_change_fails(self):
        path = self.root / "docs" / "callout-map.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["maps"].pop()
        self.write_json("callout-map.json", data)
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("callout map count: expected 2, found 3", result.stdout)

    def test_changed_aggregate_values_fail(self):
        cases = [("grid-expanded-summary.json", "totals", "slices"),
                 ("grid-expanded-summary.json", "totals", "unique_series"),
                 ("grid-expanded-summary.json", "totals", "events_sum_over_slices"),
                 ("grid-expanded-summary.json", "totals", "rounds_sum_over_slices"),
                 ("grid-validation-expanded.json", "verdict_totals", "held"),
                 ("grid-validation-expanded.json", "verdict_totals", "collapsed"),
                 ("grid-validation-expanded.json", "verdict_totals", "untested")]
        for name, group, key in cases:
            with self.subTest(name=name, key=key):
                path = self.root / "docs" / name
                original = path.read_text(encoding="utf-8")
                data = json.loads(original)
                data[group][key] += 1
                self.write_json(name, data)
                result = self.run_checker()
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn("FAIL", result.stdout)
                path.write_text(original, encoding="utf-8")

    def test_missing_headline_fails(self):
        self.replace("README.md", "1,234 unique series", "unique series unavailable")
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing", result.stdout.lower())

    def test_unformatted_integers_and_equivalent_percent(self):
        for name in ("README.md", "index.html"):
            for old, new in [("1,234", "1234"), ("123,456", "123456"),
                             ("2,345", "2345"), ("66.7%", "66.70%")]:
                self.replace(name, old, new)
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_zero_tested_is_reported_as_error(self):
        self.write_json("grid-validation-expanded.json", {
            "verdict_totals": {"held": 0, "collapsed": 0, "untested": 7},
        })
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("held rate", result.stdout.lower())

    def test_missing_required_source_fails_cleanly(self):
        (self.root / "docs" / "grid-expanded-summary.json").unlink()
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("grid-expanded-summary.json", result.stderr)


if __name__ == "__main__":
    unittest.main()