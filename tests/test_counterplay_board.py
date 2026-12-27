import pathlib, subprocess, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
class CounterplayBoardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index=(ROOT/"index.html").read_text(); cls.js=(ROOT/"demo"/"prep-desk.js").read_text()
    def test_board_surface(self):
        for cid in ("prepBoard","prepBrief"): self.assertIn(f'id="{cid}"',self.index)
        self.assertIn("Counterplay Board",self.index)
        self.assertIn("coach-owned",self.index)
    def test_no_overclaim(self):
        for banned in ("AI-recommended","auto-strategy","tells your team what to run","predicts intent"):
            self.assertNotIn(banned,self.js)
        self.assertIn("manual, coach-owned",self.js)
    def test_board_logic_via_node(self):
        script="""
const {pdBoardHtml,pdBriefText}=require('./demo/prep-desk.js');
const d=require('./docs/watchcards.json');
const sen=d.worksheets.find(w=>w.team==='Sentinels'&&w.map==='Lotus');
const blank=d.worksheets.find(w=>!w.cards.length);
const html=pdBoardHtml(sen,['m','p','x']);
for(const s of ['Observe','Verify','Discuss','Abandon the read if','Monitor','Prepare contingency','Pass','2 of 3 priorities active']) if(!html.includes(s)) throw new Error(s);
const brief=pdBriefText(sen,['m','p','x'],'https://x.test/');
if(!brief.includes('[Monitor]')||!brief.includes('[Prepare contingency]')) throw new Error('decisions');
if(brief.includes('#3 [')) throw new Error('passed not excluded');
if(!brief.includes('not algorithmic')) throw new Error('honesty');
if(!pdBoardHtml(blank,['u','u','u']).includes('honest blank')) throw new Error('blank board');
if(!pdBriefText(blank,['u','u','u'],'').includes('Honest blank')) throw new Error('blank brief');
console.log('ok');"""
        r=subprocess.run(["node","-e",script],cwd=ROOT,capture_output=True,text=True,timeout=30)
        self.assertEqual(r.returncode,0,r.stderr); self.assertIn("ok",r.stdout)
if __name__=="__main__": unittest.main()
