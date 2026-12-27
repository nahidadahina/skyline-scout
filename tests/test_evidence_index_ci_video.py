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
        ci=(ROOT/".github/workflows/ci.yml").read_text()
        self.assertIn("python3 -m unittest discover -s tests", ci)
        self.assertIn("python3 tools/check_docs.py", ci)
        self.assertIn("contents: read", ci)
        self.assertNotIn("secrets.", ci)
if __name__=="__main__": unittest.main()
