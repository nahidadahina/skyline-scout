import re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
class EvidenceIndexCiVideoTests(unittest.TestCase):
    def test_evidence_index_links_exist(self):
        text=(ROOT/"docs/evidence-index.md").read_text()
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if target.startswith("http"): continue
            self.assertTrue((ROOT/"docs"/target).resolve().exists(), target)
        for eid in [f"E{i}" for i in range(1,23)]:
            self.assertIn(f"| {eid} |", text)
    def test_video_v9_gates(self):
        text=(ROOT/"VIDEO_SCRIPT.md").read_text()
        v9=text.split("Demo video v9",1)[1]
        narration=v9.split("Narration (verbatim):",1)[1]
        words=len(re.findall(r"[A-Za-z0-9']+", narration.replace(">"," ")))
        self.assertTrue(350<=words<=390, words)
        for beat in ["Prep Desk","Counterplay","Planner","Blind Prep Challenge","callout","Operator economy","self scout","simulated coach","Junie","Air"]:
            self.assertIn(beat, v9)
        for forbidden in ["guaranteed win","real coach feedback told","landing spot prediction"]:
            self.assertNotIn(forbidden, narration.lower())
        self.assertIn("not a VOD link", v9)
        self.assertIn("not real coach feedback", v9)
        self.assertIn("not a landing spot", v9)
    def test_ci_workflow(self):
        ci=(ROOT/"docs/ci-workflow.yml").read_text()
        self.assertIn("python3 -m unittest discover -s tests", ci)
        self.assertIn("python3 tools/check_docs.py", ci)
        self.assertIn("contents: read", ci)
        self.assertNotIn("secrets.", ci)
    def test_r46_traceability_consistency(self):
        ev=(ROOT/"docs/evidence-index.md").read_text()
        self.assertIn("E37 Paired ledger", ev); self.assertIn("E30b", ev)
        self.assertEqual(ev.count("- E30 "),1)
        for f in ["README.md","index.html","docs/devpost-paste-v2.txt"]:
            txt=(ROOT/f).read_text()
            for n in ["78","44","paired"]:
                self.assertIn(n, txt, f)
        for f in ["docs/devpost-paste-v2.txt","docs/evidence-index.md","docs/jetbrains-evidence-card.md","docs/bonus-story.md"]:
            self.assertNotIn("335", (ROOT/f).read_text(), f)
        gal=(ROOT/"docs/gallery/README.md").read_text()
        self.assertIn("09-two-tier-prep-board.png", gal)
        self.assertTrue((ROOT/"docs/gallery/09-two-tier-prep-board.png").exists())
        self.assertTrue((ROOT/"docs/paired-ledger.json").exists())
        paste=(ROOT/"docs/devpost-paste-v2.txt").read_text()
        self.assertIn("09-two-tier-prep-board.png", paste)
        self.assertIn("no demonstrated uplift", paste)
        # R47: Judge Run unorphaned + executable cards (same test, count unchanged)
        self.assertIn("docs/judge-run-r46.md", (ROOT/"README.md").read_text())
        self.assertIn("(judge-run-r46.md)", ev)
        self.assertIn("docs/judge-run-r46.md", (ROOT/"index.html").read_text())
        jr=(ROOT/"docs/judge-run-r46.md").read_text()
        for label in ["Read (fact)","Response (proposed)","Trigger:","Abort:","Confidence: Verify before commit","Why Verify?","No uplift: OUT spycam 59%"]:
            self.assertIn(label, jr, label)
        self.assertEqual(jr.count("- Confidence: Verify before commit"),3)
        for bad in ["landing spot is","will land","guaranteed"]:
            self.assertNotIn(bad, jr.lower())
if __name__=="__main__": unittest.main()
