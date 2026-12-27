"""R38 recommendation stability stress test. Gate: median top-3 Jaccard >=0.70
under 200 seeded binomial perturbations of train hits per watchcard worksheet.
Synthetic sensitivity, not distribution shift or calibration."""
import json,pathlib,random,statistics,math
ROOT=pathlib.Path(__file__).resolve().parent.parent
def wilson_low(h,n,z=1.96):
    if n==0: return 0.0
    p=h/n; d=1+z*z/n; c=p+z*z/(2*n); m=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n)); return (c-m)/d
def audit(seed=20261227,rounds=200):
    d=json.loads((ROOT/"docs/grid-corpus-summary.json").read_text()); rng=random.Random(seed); jaccards=[]; contexts=0
    for sl in d["slices"]:
     for side,cards in sl["sides"].items():
        if len(cards)<3: continue
        contexts+=1
        base={id(c) for c in sorted(cards,key=lambda c:-wilson_low(c["train_hits"],c["train_sample"]))[:3]}
        for _ in range(rounds):
            scored=[]
            for c in cards:
                n=c["train_sample"]; p=c["train_hits"]/n if n else 0
                h=sum(1 for _ in range(n) if rng.random()<p)
                scored.append((wilson_low(h,n),id(c)))
            top={i for _,i in sorted(scored,reverse=True)[:3]}
            jaccards.append(len(base&top)/len(base|top))
    med=statistics.median(jaccards) if jaccards else 0
    return {"gate":"median top-3 Jaccard >=0.70, 200 seeded binomial perturbations",
      "contexts":contexts,"perturbations":len(jaccards),"median_jaccard":round(med,4),
      "mean_jaccard":round(statistics.mean(jaccards),4) if jaccards else 0,
      "verdict":"SHIP" if med>=0.70 else "NO-SHIP",
      "caveat":"Synthetic perturbations of aggregate counts measure ranking sensitivity, not real distribution shift, calibration, or coaching value. Cast origin, not landing."}
if __name__=="__main__":
    r=audit(); (ROOT/"docs/stability-stress.json").write_text(json.dumps(r,indent=2))
    (ROOT/"docs/stability-stress.md").write_text(f"# Recommendation stability stress test (R38)\n\nGate: {r['gate']}\n\n- Contexts: {r['contexts']}; perturbations: {r['perturbations']}\n- Median top-3 Jaccard: {r['median_jaccard']}; mean {r['mean_jaccard']}\n\nVerdict: **{r['verdict']}**\n\n{r['caveat']}\n")
    print(r)
