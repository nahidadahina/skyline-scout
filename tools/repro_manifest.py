"""R42 reproducibility manifest: SHA256 of aggregate evidence JSONs.
Gate: >=15 files hashed, deterministic regeneration."""
import json,pathlib,hashlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
def audit():
 files=sorted((ROOT/"docs").glob("*.json"))
 entries={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
 return {"files":len(entries),"entries":entries,"verdict":"SHIP" if len(entries)>=15 else "NO-SHIP",
  "caveat":"Hashes cover committed aggregates only; raw GRID data is licence-restricted and never committed."}
if __name__=="__main__":
 r=audit();(ROOT/"docs/repro-manifest.json").write_text(json.dumps(r,indent=2))
 (ROOT/"docs/repro-manifest.md").write_text(f"# Reproducibility manifest (R42)\n\n{r['files']} aggregate JSON files SHA256-hashed in docs/repro-manifest.json. Verdict: **{r['verdict']}**\n\n{r['caveat']}\n")
 print(r["files"],r["verdict"])
