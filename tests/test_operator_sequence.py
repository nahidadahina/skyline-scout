import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
class TestOperatorSequence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/'docs/operator-sequence.json').read_text())
        cls.md=(ROOT/'docs/operator-sequence.md').read_text()
        cls.html=(ROOT/'index.html').read_text()
        cls.js=(ROOT/'demo/aim-operator.js').read_text()
    def test_verdicts_present(self):
        self.assertIn(self.data['operator_economy']['verdict'],('SHIP','NO-SHIP'))
        self.assertIn(self.data['sequence']['verdict'],('SHIP','NO-SHIP'))
    def test_buckets_support(self):
        for b in self.data['operator_economy']['buckets']:
            self.assertGreaterEqual(b['team_rounds'],30)
            self.assertTrue(0<=b['engagement_rate']<=1)
    def test_paths_support(self):
        self.assertEqual(len(self.data['sequence']['paths']),4)
        for p in self.data['sequence']['paths']:
            self.assertGreaterEqual(p['train_rounds'],100)
            self.assertGreaterEqual(p['holdout_rounds'],30)
    def test_honesty_wording(self):
        for text in (self.md,self.js):
            self.assertIn('not purchases',text)
            self.assertIn('not causal',text)
        self.assertIn('not a landing spot',self.html)
        self.assertNotIn('Operator buy rate',self.md)
    def test_gate_consistency(self):
        b=self.data['operator_economy']
        self.assertEqual(b['verdict']=='SHIP', b['economy_known_share']>=0.90 and b['relative_improvement']>=0.005)
        c=self.data['sequence']
        self.assertEqual(c['verdict'],'NO-SHIP')
        self.assertIn('validity_audit',c)
if __name__=='__main__': unittest.main()
