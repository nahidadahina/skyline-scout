"""Blind Prep Challenge gates (round 27, predeclared by GPT reviewer)."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def mulberry32(seed):
    a = seed & 0xFFFFFFFF

    def rng():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    return rng


def deal(pairs, seed):
    rng = mulberry32(seed)
    idx = list(range(len(pairs)))
    for i in range(len(idx) - 1, 0, -1):
        j = int(rng() * (i + 1))
        idx[i], idx[j] = idx[j], idx[i]
    rounds = []
    for i in idx[:3]:
        cards = list(pairs[i]["cards"])
        if rng() < 0.5:
            cards.reverse()
        rounds.append(cards)
    return rounds


class BlindChallengeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (ROOT / "docs/blind-challenge.json").read_text(encoding="utf-8"))
        cls.pairs = cls.manifest["pairs"]
        corpus = json.loads(
            (ROOT / "docs/grid-corpus-summary.json").read_text(
                encoding="utf-8"))
        cls.corpus_rows = {}
        for sl in corpus["slices"]:
            for side, tendencies in sl["sides"].items():
                for t in tendencies:
                    key = (sl["team"], sl["map"], side, t["ability"],
                           t["zone"])
                    cls.corpus_rows[key] = t

    def test_inventory_gates(self):
        flat = [c for p in self.pairs for c in p["cards"]]
        self.assertGreaterEqual(len(self.pairs), 12)
        self.assertGreaterEqual(len({c["map"] for c in flat}), 3)
        self.assertGreaterEqual(len({c["team"] for c in flat}), 4)
        keys = [(c["team"], c["map"], c["side"], c["ability"], c["zone"])
                for c in flat]
        self.assertEqual(len(set(keys)), len(keys))

    def test_pairing_gates(self):
        for pair in self.pairs:
            verdicts = sorted(c["verdict"] for c in pair["cards"])
            self.assertEqual(verdicts, ["collapsed", "held"])
            a, b = pair["cards"]
            self.assertEqual(a["ability"], b["ability"])
            self.assertLessEqual(
                abs(a["train_share"] - b["train_share"]), 0.08)
            ratio = (max(a["train_sample"], b["train_sample"])
                     / min(a["train_sample"], b["train_sample"]))
            self.assertLessEqual(ratio, 2)
            for c in pair["cards"]:
                self.assertGreaterEqual(c["train_share"], 0.7)
                self.assertGreaterEqual(c["train_sample"], 12)
                self.assertGreaterEqual(c["holdout_sample"], 20)

    def test_anti_triviality(self):
        for key in ("train_share", "train_sample"):
            score = 0.0
            for pair in self.pairs:
                held = next(c for c in pair["cards"]
                            if c["verdict"] == "held")
                collapsed = next(c for c in pair["cards"]
                                 if c["verdict"] == "collapsed")
                if held[key] > collapsed[key]:
                    score += 1
                elif held[key] == collapsed[key]:
                    score += 0.5
            accuracy = score / len(self.pairs)
            self.assertGreaterEqual(accuracy, 0.35, key)
            self.assertLessEqual(accuracy, 0.65, key)

    def test_values_trace_to_corpus(self):
        for pair in self.pairs:
            for c in pair["cards"]:
                key = (c["team"], c["map"], c["side"], c["ability"],
                       c["zone"])
                src = self.corpus_rows[key]
                for field in ("train_hits", "train_sample", "train_share",
                              "holdout_hits", "holdout_sample",
                              "holdout_share", "verdict"):
                    self.assertEqual(c[field], src[field], (key, field))

    def test_seeded_sessions(self):
        held_left = 0
        total = 0
        for seed in range(1000):
            rounds = deal(self.pairs, seed)
            seen = []
            for cards in rounds:
                self.assertEqual(
                    sorted(c["verdict"] for c in cards),
                    ["collapsed", "held"])
                seen.extend((c["team"], c["map"], c["side"],
                             c["ability"], c["zone"]) for c in cards)
                total += 1
                if cards[0]["verdict"] == "held":
                    held_left += 1
            self.assertEqual(len(set(seen)), 6)
        share = held_left / total
        self.assertGreaterEqual(share, 0.45)
        self.assertLessEqual(share, 0.55)

    def test_prepick_render_has_no_outcome_fields(self):
        js = (ROOT / "demo/blind-challenge.js").read_text(encoding="utf-8")
        match = re.search(r"function bcCardHtml.*?\n\}", js, re.DOTALL)
        self.assertIsNotNone(match)
        body = match.group(0)
        self.assertNotIn("holdout", body)
        self.assertNotIn("verdict", body)

    def test_page_wiring(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="blind-challenge"', page)
        self.assertIn('src="demo/blind-challenge.js"', page)
        self.assertIn('href="#blind-challenge"', page)


if __name__ == "__main__":
    unittest.main()
