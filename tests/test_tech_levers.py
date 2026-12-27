import json, subprocess, threading, unittest, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

class TestFrameReplay(unittest.TestCase):
    def test_node_interpolation_and_fps(self):
        script = """
const m=require('./demo/frame-replay.js');
const bins=[{sectors:{'Sector B1':100}},{sectors:{'Sector B1':100}},{sectors:{}}];
const d0=m.densityAt(bins,0,2), d1=m.densityAt(bins,1,2), d2=m.densityAt(bins,2,2), d4=m.densityAt(bins,4,2);
const times=Array.from({length:121},(_,i)=>i*16.7);
console.log(JSON.stringify({d0:d0[1],d1:d1[1],d2:d2[1],d4:d4[1],stats:m.frameStats(times)}));
"""
        out = subprocess.run(["node", "-e", script], cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 0, out.stderr)
        r = json.loads(out.stdout)
        self.assertEqual((r["d0"], r["d2"], r["d4"]), (0, 100, 200))
        self.assertTrue(0 < r["d1"] < 100)
        self.assertGreaterEqual(r["stats"]["fps"], 58)
        self.assertLessEqual(r["stats"]["p95"], 20)
    def test_labels(self):
        html = (ROOT / "index.html").read_text()
        self.assertIn("Interpolated aggregate — not a real round", html)
        self.assertIn("frameCanvas", html)

class TestStream(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
    def fetch(self, path, headers=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", headers=headers or {})
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.headers.get_content_type(), r.read().decode()
    def seqs(self, body):
        return [json.loads(l[6:])["seq"] for l in body.splitlines()
                if l.startswith("data: ") and '"seq"' in l]
    def test_stream_1000_and_resume_no_dup(self):
        ctype, body = self.fetch("/api/stream?cursor=0&limit=1000&interval_ms=0")
        self.assertEqual(ctype, "text/event-stream")
        seqs = self.seqs(body)
        self.assertEqual(seqs, list(range(1, 1001)))
        # 10 forced reconnects via cursor: union has no dup/gap
        seen = []
        cursor = 0
        for _ in range(10):
            _, b = self.fetch(f"/api/stream?cursor={cursor}&limit=100&interval_ms=0")
            s = self.seqs(b); seen += s; cursor = s[-1]
        self.assertEqual(seen, list(range(1, 1001)))
        self.assertEqual(len(set(seen)), 1000)
    def test_last_event_id_and_bad_params(self):
        _, body = self.fetch("/api/stream?limit=3&interval_ms=0", {"Last-Event-ID": "41"})
        self.assertEqual(self.seqs(body), [42, 43, 44])
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.fetch("/api/stream?cursor=-1")
        self.assertEqual(cm.exception.code, 400)

class TestAimSweepDoc(unittest.TestCase):
    def test_sweep_artifact_if_present(self):
        p = ROOT / "docs" / "aim-sweep.json"
        if not p.exists():
            self.skipTest("aim sweep not yet generated")
        d = json.loads(p.read_text())
        self.assertEqual(d["frozen_distance"], 2000)
        self.assertEqual([c["distance_units"] for c in d["curve"]], list(range(0, 6001, 500)))
        frozen = d["frozen_row"]
        self.assertAlmostEqual(frozen["relative_log_loss_improvement"], 0.1645, delta=0.01)
        self.assertGreater(d["plateau_1000_3000_min_relative_improvement"], 0.05)

if __name__ == "__main__":
    unittest.main()
