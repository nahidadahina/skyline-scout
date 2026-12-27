import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import prep_planner as pp

WS = json.loads((ROOT / "docs/watchcards.json").read_text())["worksheets"]


class PrepPlannerTest(unittest.TestCase):
    def test_census_gates(self):
        cen = pp.census(WS)
        self.assertEqual(cen["teams_3plus_maps"], 19)
        self.assertGreaterEqual(cen["teams_covered_2plus_maps"], 15)
        self.assertEqual(cen["teams_tradeoff_at_15min"],
                         cen["teams_covered_2plus_maps"])

    def test_invariants_exhaustive(self):
        self.assertEqual(pp.invariant_violations(WS), [])

    def test_budget_changes_output(self):
        a = pp.allocate(WS, "Made In Brazil", 15)
        b = pp.allocate(WS, "Made In Brazil", 60)
        self.assertEqual(len(a["scheduled"]), 3)
        self.assertGreater(len(b["scheduled"]), len(a["scheduled"]))
        self.assertGreater(len(a["displaced"]), 0)

    def test_map_diversity_first_round(self):
        plan = pp.allocate(WS, "Made In Brazil", 30)
        maps = [c["map"] for c in plan["scheduled"]]
        self.assertEqual(len(maps), len(set(maps)))  # 6 blocks, 8 maps

    def test_pinned_map_first_and_unused_not_filled(self):
        plan = pp.allocate(WS, "Made In Brazil", 15, pinned="Sunset")
        self.assertEqual(plan["scheduled"][0]["map"], "Sunset")
        blank = pp.allocate(WS, "Made In Brazil", 60, maps=["NoSuchMap"])
        self.assertEqual(blank["scheduled"], [])
        self.assertEqual(blank["unused_blocks"], 12)

    def test_no_holdout_leakage_fields(self):
        for c in pp.eligible_tasks(WS, "Made In Brazil"):
            self.assertNotIn("holdout", " ".join(c.keys()).lower())

    def test_js_parity_and_honesty(self):
        script = """
const {ppAllocate,ppAgendaText,ppHtml}=require('./demo/prep-planner.js');
const d=require('./docs/watchcards.json');
const plan=ppAllocate(d.worksheets,'Made In Brazil',30,null,null);
const fixture=require('./docs/prep-planner.json').example_30min;
const got=plan.scheduled.map(c=>[c.map,c.side,c.ability,c.zone].join('|'));
const want=fixture.scheduled.map(c=>[c.map,c.side,c.ability,c.zone].join('|'));
if(JSON.stringify(got)!==JSON.stringify(want)) throw new Error(got+' vs '+want);
const agenda=ppAgendaText(plan);
for(const s of ['not optimal','not a map-veto','Displaced by the budget','planning assumption'])
  if(!agenda.includes(s)) throw new Error(s);
const html=ppHtml(plan);
for(const s of ['Prepare contingency','left unused','Why this allocation'])
  if(!html.includes(s)) throw new Error(s);
console.log('ok');"""
        r = subprocess.run(["node", "-e", script], cwd=ROOT,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ok", r.stdout)

    def test_surface_in_index(self):
        index = (ROOT / "index.html").read_text()
        for cid in ("ppTeam", "ppMinutes", "ppPin", "ppMaps", "ppBoard"):
            self.assertIn(f'id="{cid}"', index)
        self.assertIn("Map-Pool Prep Planner", index)
        self.assertIn("not a map-veto", index)


if __name__ == "__main__":
    unittest.main()
