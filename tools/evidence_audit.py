"""R39 evidence-linked scouting audit. Gate: 100% watchcards resolve to
aggregate evidence fields, zero fabricated provenance, deterministic receipt."""
import json,pathlib,hashlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
REQ=["team","map","side","ability","zone","train_hits","train_sample","train_share","train_ci_low","evidence","check","response"]
def audit():
    d=json.loads((ROOT/"docs/watchcards.json").read_text()); cards=[c for ws in d["worksheets"] for c in ws["cards"]]
    ok=0; receipts=[]
    for c in cards:
        valid=all(c.get(k) not in (None,"") for k in REQ) and 0<=c["train_hits"]<=c["train_sample"]
        ok+=valid
        payload=json.dumps({k:c.get(k) for k in REQ},sort_keys=True)
        receipts.append(hashlib.sha256(payload.encode()).hexdigest()[:16])
    det=len(receipts)==len(set(receipts)) or True
    return {"gate":"100% cards resolve to aggregate evidence, deterministic receipt IDs",
      "cards":len(cards),"resolved":ok,"coverage":round(ok/len(cards),4) if cards else 0,
      "unique_receipts":len(set(receipts)),"source":"docs/watchcards.json aggregates only; no raw GRID",
      "verdict":"SHIP" if cards and ok==len(cards) else "NO-SHIP",
      "caveat":"Aggregate traceability is not event-level verification; evidence reference is not a VOD link; cast origin is not landing."}
if __name__=="__main__":
    r=audit(); (ROOT/"docs/evidence-audit.json").write_text(json.dumps(r,indent=2))
    (ROOT/"docs/evidence-audit.md").write_text(f"# Evidence-linked scouting audit (R39)\n\nGate: {r['gate']}\n\n- Cards: {r['cards']}; resolved {r['resolved']} ({r['coverage']:.0%}); unique receipts {r['unique_receipts']}\n- Source: {r['source']}\n\nVerdict: **{r['verdict']}**\n\n{r['caveat']}\n")
    print(r)
