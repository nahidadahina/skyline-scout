import json
import pathlib
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class PrepDeskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = (ROOT / "index.html").read_text()
        cls.js = (ROOT / "demo" / "prep-desk.js").read_text()
        cls.css = (ROOT / "demo" / "demo.css").read_text()
        cls.data = json.loads((ROOT / "docs" / "watchcards.json").read_text())

    def test_section_is_first_judge_stop(self):
        self.assertIn('id="prep-desk"', self.index)
        self.assertLess(self.index.index('id="prep-desk"'),
                        self.index.index('id="tendencies"'))
        self.assertIn('href="#prep-desk">1 · Build a prep sheet', self.index)
        self.assertIn('src="demo/prep-desk.js"', self.index)

    def test_controls_present(self):
        for cid in ("prepTeam", "prepMap", "prepCopy", "prepPrint",
                    "prepShare", "prepBlankExample", "prepSheet"):
            self.assertIn(f'id="{cid}"', self.index)

    def test_data_contract(self):
        w = self.data["worksheets"]
        self.assertEqual(len(w), 126)
        self.assertEqual(sum(len(x["cards"]) for x in w), 311)
        self.assertEqual(sum(1 for x in w if not x["cards"]), 5)
        sen = [x for x in w if x["team"] == "Sentinels" and x["map"] == "Lotus"]
        self.assertEqual(len(sen[0]["cards"]), 3)

    def test_no_overclaim_wording(self):
        for banned in ("landing spot is", "AI coach", "auto-strategy",
                       "win-rate promise", "real-time"):
            self.assertNotIn(banned, self.js)
        self.assertIn("cast origin only", self.js.lower())
        self.assertIn("honest blank", self.index)

    def test_print_css_scoped(self):
        self.assertIn("@media print", self.css)
        self.assertIn("#prep-desk", self.css)

    def test_sheet_text_via_node(self):
        script = """
const {pdSheetText, pdRender} = require('./demo/prep-desk.js');
const d = require('./docs/watchcards.json');
const sen = d.worksheets.find(w => w.team === 'Sentinels' && w.map === 'Lotus');
const blank = d.worksheets.find(w => !w.cards.length);
const sheet = pdSheetText(sen, 'https://x.test/?team=Sentinels&map=Lotus#prep-desk');
if (!sheet.includes('Filled: 3 of 3')) throw new Error('filled');
if (!sheet.includes('VOD CHECK')) throw new Error('vod');
if (!sheet.includes('not the landing spot')) throw new Error('limit');
const b = pdSheetText(blank, '');
if (!b.includes('0 of 3 slots filled')) throw new Error('blank');
if (!b.includes('withheld')) throw new Error('withheld');
if (!pdRender(blank).includes('No qualified watchcards')) throw new Error('render blank');
console.log('ok');
"""
        r = subprocess.run(["node", "-e", script], cwd=ROOT,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ok", r.stdout)


if __name__ == "__main__":
    unittest.main()
