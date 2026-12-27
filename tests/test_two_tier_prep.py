import json, pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
class TwoTierPrep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT/"index.html").read_text()
        cls.doc = (ROOT/"docs/two-tier-prep-board.md").read_text()
        cls.audit = json.loads((ROOT/"docs/distinctiveness-audit.json").read_text())
        cls.cards = [c for w in json.loads((ROOT/"docs/watchcards.json").read_text())["worksheets"] for c in w["cards"]]
    def test_board_before_workflow(self):
        self.assertLess(self.html.index('id="two-tier"'), self.html.index('class="workflow"'))
    def test_numbers_match_r43(self):
        self.assertEqual((self.audit["league_default"]["held"], self.audit["league_default"]["tested"]), (349,438))
        self.assertEqual((self.audit["team_specific"]["held"], self.audit["team_specific"]["tested"]), (66,209))
        for token in ["79.7% (349/438)", "31.6% (66/209)"]:
            self.assertIn(token, self.html); self.assertIn(token, self.doc)
    def test_cases_real(self):
        meta = [c for c in self.cards if c["team"]=="100 Thieves" and c["map"]=="Bind" and c["zone"]=="Sector A2"]
        spec = [c for c in self.cards if c["team"]=="Gentle Mates (2)" and c["map"]=="Haven" and c["zone"]=="Sector B3"]
        self.assertTrue(meta and meta[0]["league_same_zone"] and (meta[0]["train_hits"],meta[0]["train_sample"])==(66,68))
        self.assertTrue(spec and not spec[0]["league_same_zone"] and (spec[0]["train_hits"],spec[0]["train_sample"])==(238,341))
    def test_actions_and_caveats(self):
        for token in ["Prepare for the meta. Verify the opponent.", "default response first",
                      "verify before spending a prep slot", "not prediction accuracy",
                      "Cast origin, not landing spot"]:
            self.assertIn(token, self.html)
    def test_no_new_claim(self):
        self.assertIn("No new\nmodel or ranking is deployed", self.doc)
        self.assertIn("NO-SHIP", self.doc)
    def test_gallery_poster_exists(self):
        p = ROOT/"docs/gallery/09-two-tier-prep-board.png"
        self.assertTrue(p.exists() and p.stat().st_size > 10000)
if __name__ == "__main__":
    unittest.main()
