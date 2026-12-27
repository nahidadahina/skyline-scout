import json
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class CalloutEvidenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (ROOT / "docs" / "callout-evidence.json").read_text())
        cls.entries = cls.data["entries"]
        cls.index = (ROOT / "index.html").read_text()
        cls.js = (ROOT / "demo" / "prep-desk.js").read_text()

    def test_coverage_gate(self):
        # GPT gate: 311/311 callout + representative; counterexample
        # 255/311, remaining 56 explicitly null (none exists in train).
        self.assertEqual(self.data["cards_total"], 311)
        self.assertEqual(self.data["cards_with_callout"], 311)
        self.assertEqual(self.data["cards_with_representative"], 311)
        self.assertEqual(self.data["cards_with_counterexample"], 255)
        for e in self.entries:
            self.assertTrue(e["callout"])
            self.assertIsNotNone(e["representative"])
            if e["counterexample"] is None:
                self.assertIn("no train cast",
                              e["counterexample_unavailable_reason"])
                self.assertEqual(e["callout_train_hits"],
                                 e["callout_train_sample"])

    def test_reconciliation_with_sector_cards(self):
        for e in self.entries:
            self.assertEqual(e["callout_train_sample"],
                             e["sector_train_sample"])
            self.assertLessEqual(e["callout_train_hits"],
                                 e["callout_train_sample"])

    def test_no_fabricated_vod_links(self):
        blob = json.dumps(self.data)
        self.assertNotIn("youtube", blob.lower())
        self.assertNotIn("http", blob.lower())
        for e in self.entries:
            for role in ("representative", "counterexample"):
                r = e[role]
                if r:
                    self.assertIn("not a VOD link", r["vod"])
                    self.assertTrue(r["series"] and r["round"])
                    self.assertTrue(
                        r["round_time_s"] is not None or r["event_utc"])

    def test_counterexample_outside_modal_callout(self):
        for e in self.entries:
            if e["counterexample"]:
                self.assertNotEqual(e["counterexample"]["callout"],
                                    e["callout"])
            self.assertEqual(e["representative"]["callout"], e["callout"])

    def test_ui_wording_honest(self):
        self.assertIn("not a map image, not to scale", self.index)
        self.assertIn("evidence references, not VOD links", self.index)
        self.assertIn("nearest ${e.callout}", self.js)
        self.assertIn("not a VOD link", self.js)
        for banned in ("official minimap", "watch clip", "coach-verified"):
            self.assertNotIn(banned, self.js.lower())

    def test_schematic_layout_maps(self):
        layout = self.data["schematic_layout"]
        self.assertEqual(len(layout), 10)
        for anchors in layout.values():
            self.assertGreaterEqual(len(anchors), 15)
            for a in anchors:
                self.assertTrue(0 <= a["u"] <= 1 and 0 <= a["v"] <= 1)

    def test_render_via_node(self):
        script = """
const pd = require('./demo/prep-desk.js');
const d = require('./docs/watchcards.json');
const ev = require('./docs/callout-evidence.json');
pd.setEvidence(ev);
const sen = d.worksheets.find(w => w.team === 'Sentinels' && w.map === 'Lotus');
const html = pd.pdRender(sen);
if (!html.includes('nearest B Main')) throw new Error('callout label');
if (!html.includes('pd-schematic')) throw new Error('schematic');
if (!html.includes('not a VOD link')) throw new Error('vod label');
if (!html.includes('counterexample')) throw new Error('counterexample');
const sheet = pd.pdSheetText(sen, '');
if (!sheet.includes('CALLOUT EVIDENCE')) throw new Error('sheet evidence');
console.log('ok');
"""
        r = subprocess.run(["node", "-e", script], cwd=ROOT,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ok", r.stdout)


if __name__ == "__main__":
    unittest.main()
