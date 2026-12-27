import pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text()
HERO = HTML.split('<nav class="judge-nav"')[0]
def text(frag):
    return re.sub(r"<[^>]+>", " ", frag)
class HeroGates(unittest.TestCase):
    def test_headline_and_conclusion_word_budget(self):
        h1 = re.search(r"<h1>(.*?)</h1>", HERO, re.S).group(1)
        concl = re.search(r'<p class="conclusion">(.*?)</p>', HERO, re.S).group(1)
        self.assertLessEqual(len(text(h1).split()), 12)
        self.assertLessEqual(len(text(concl).split()), 45)
    def test_workflow_three_steps_in_order(self):
        steps = re.findall(r"<strong>(\d) · ([^<]+)</strong>", HERO)
        self.assertEqual(steps, [("1","Freeze"),("2","Test unseen"),("3","Spend 3 slots")])
    def test_at_most_three_prominent_numbers(self):
        self.assertEqual(HERO.count('<li class="big'), 3)
        for n in ["66.9% vs 40.0%", "282", "107–5"]:
            self.assertIn(n, HERO)
    def test_differentiation_table_shape_and_honesty(self):
        rows = re.findall(r"<tr><td>", HERO)
        self.assertEqual(len(rows), 4)
        self.assertIn("Naive frequency report", HERO)
        self.assertIn("cast origin, not landing spot", HERO)
        self.assertIn("no live coach trial or win promise", HERO)
    def test_primary_cta_and_evidence_one_click(self):
        self.assertIn('class="cta-primary" href="#prep-desk"', HERO)
        self.assertIn('href="docs/prep-budget.md"', HERO)
        self.assertIn('href="#blind-challenge"', HERO)
    def test_no_banned_overclaims_in_visible_hero(self):
        visible = HERO.split('<details class="audit-story">')[0].lower()
        for phrase in ["coach-verified", "landing tendencies", "guarantees", "win-rate promise"]:
            self.assertNotIn(phrase, visible)
if __name__ == "__main__":
    unittest.main()
