"""R37 counterfactual prep optimizer audit. Gate pre-declared by GPT review:
evidence policy beats naive by >=10% relative validated yield at >=2 of 3
budgets (K=3,5,10; K=10 coincides by construction), no budget regresses >5%.
Retrospective proxy utility, not match outcomes. Aggregates only."""
import json, pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
def audit():
    d=json.loads((ROOT/"docs/prep-budget.json").read_text())
    rows=[]
    for k in sorted(d["budgets"],key=int):
        v=d["budgets"][k]; n=v["naive"]["validated_yield"]; e=v["evidence"]["validated_yield"]
        rel=(e-n)/n if n else 0.0
        rows.append({"budget":int(k),"naive_yield":round(n,4),"evidence_yield":round(e,4),
          "relative_gain_pct":round(rel*100,1),"gain_pp":round((e-n)*100,2),
          "marginal_held_per_slot_evidence":round(v["evidence"]["held"]/v["evidence"]["allocated_slots"],4),
          "opportunity_cost_waste_naive":v["naive"]["collapsed"],"opportunity_cost_waste_evidence":v["evidence"]["collapsed"]})
    wins=sum(1 for r in rows if r["relative_gain_pct"]>=10)
    ship=wins>=2 and all(r["relative_gain_pct"]>=-5 for r in rows)
    return {"gate":"evidence >=+10% relative yield at >=2/3 budgets, none regress >5%",
      "rows":rows,"budgets_won":wins,"verdict":"SHIP" if ship else "NO-SHIP",
      "caveat":"Retrospective proxy utility on reused holdout; not match-outcome or coaching benefit. K=10 selects all candidates so policies coincide."}
if __name__=="__main__":
    r=audit(); (ROOT/"docs/counterfactual-prep.json").write_text(json.dumps(r,indent=2))
    md=["# Counterfactual prep optimizer (R37)","","Gate: "+r["gate"],""]
    for x in r["rows"]: md.append(f"- K={x['budget']}: evidence {x['evidence_yield']:.1%} vs naive {x['naive_yield']:.1%} ({x['relative_gain_pct']:+.1f}% relative, {x['gain_pp']:+.2f}pp); collapsed waste {x['opportunity_cost_waste_evidence']} vs {x['opportunity_cost_waste_naive']}")
    md+=["",f"Verdict: **{r['verdict']}** ({r['budgets_won']}/3 budgets).",r["caveat"]]
    (ROOT/"docs/counterfactual-prep.md").write_text("\n".join(md)+"\n"); print(r["verdict"],rows if False else r["rows"])
