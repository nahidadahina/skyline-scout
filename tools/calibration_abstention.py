"""R40 calibration + R41 abstention frontier.
R40 gate: held rate monotonic non-decreasing across train-share bins 0.5-1.0 (tested only).
R41 gate: some Wilson-CI-low threshold yields held rate >=75% with >=100 tested retained.
Retrospective, reused holdout; not calibration for future patches/rosters."""
import json,pathlib,math
ROOT=pathlib.Path(__file__).resolve().parent.parent
def wilson_low(h,n,z=1.96):
 if n==0:return 0.0
 p=h/n;d=1+z*z/n;return (p+z*z/(2*n)-z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)))/d
def rows():
 d=json.loads((ROOT/"docs/grid-corpus-summary.json").read_text())
 return [t for s in d["slices"] for v in s["sides"].values() for t in v]
def audit():
 r=rows(); bins=[]
 for lo in [0.5,0.6,0.7,0.8,0.9]:
  sel=[t for t in r if lo<=t["train_share"]<lo+0.1 and t["verdict"]!="untested"]
  bins.append({"bin":f"{lo:.1f}-{lo+0.1:.1f}","tested":len(sel),"held_rate":round(sum(t["verdict"]=="held" for t in sel)/len(sel),4) if sel else None})
 mono=all(bins[i]["held_rate"]<=bins[i+1]["held_rate"] for i in range(len(bins)-1))
 frontier=[]
 for th in [0.3,0.4,0.5,0.6,0.7]:
  sel=[t for t in r if wilson_low(t["train_hits"],t["train_sample"])>=th and t["verdict"]!="untested"]
  frontier.append({"ci_low_threshold":th,"tested_retained":len(sel),"held_rate":round(sum(t["verdict"]=="held" for t in sel)/len(sel),4) if sel else None})
 ship41=any(f["held_rate"] and f["held_rate"]>=0.75 and f["tested_retained"]>=100 for f in frontier)
 return {"calibration_bins":bins,"calibration_verdict":"SHIP" if mono else "NO-SHIP",
  "abstention_frontier":frontier,"abstention_verdict":"SHIP" if ship41 else "NO-SHIP",
  "caveat":"Retrospective on reused holdout, tested tendencies only (untested excluded, not failures); not future-patch calibration, not coaching benefit, cast origin not landing."}
if __name__=="__main__":
 r=audit();(ROOT/"docs/calibration-abstention.json").write_text(json.dumps(r,indent=2))
 md=["# Calibration (R40) + abstention frontier (R41)","","Gates: monotonic held rate across train-share bins; a CI-low threshold with >=75% held and >=100 tested retained.",""]
 md+=[f"- Train share {b['bin']}: held {b['held_rate']:.1%} (n={b['tested']})" for b in r["calibration_bins"]]
 md+=[f"- CI-low >={f['ci_low_threshold']}: held {f['held_rate']:.1%} (tested retained {f['tested_retained']})" for f in r["abstention_frontier"]]
 md+=[f"\nVerdicts: calibration **{r['calibration_verdict']}**, abstention **{r['abstention_verdict']}**",r["caveat"]]
 (ROOT/"docs/calibration-abstention.md").write_text("\n".join(md)+"\n");print(r)
