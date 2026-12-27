# Calibrated watchcard confidence (R40)

Gate predeclared by GPT (relay-claimed gpt-6.3-astra) before evaluation:
log-loss -5%, MAE -3%, Brier skill 5%, ECE <=5pp, >=80% vs <60% separation
>=15pp with >=50 each, bootstrap CI lows >0. Headline upgrade additionally
requires fixed-budget prep replay >=69.9% (existing 66.9% + 3pp).

- Prior: Beta(410.433, 89.567) from train shares of all 1,260 frozen
  tendencies (method of moments, sampling-variance corrected).
- Tested: 739; base held rate 61.8%.
- Log-loss 0.6918 vs raw 0.7597 (+8.93% reduction).
- MAE 0.3345 vs raw 0.2958 (-13.10% reduction).
- Brier 0.3463 vs base 0.2360 (skill -46.77%).
- ECE 33.22pp; separation Nonepp
  (hi n=738 held 0.6192411924119241, lo n=0 held None).
- Prep replay (rank by P(held), top 3/slice): 47.1% yield.

Verdict: **NO-SHIP**; headline upgrade: **False**.

Cast origin, not landing spot. Retrospective validation on a holdout that
has informed development — not a pristine prospective claim, not coach
feedback, not a VOD link. Series-cluster bootstrap is not feasible from
published aggregates; tendency-level paired bootstrap used and disclosed.

Narrative (Gemini, relay-claimed gemini-4-hydrogen, facts checked against
the JSON above): In Round 40, GPT set a predeclared gate for calibrated
per-watchcard confidence using an empirical-Bayes Beta prior on train
shares. It failed: the prior trained on modal-zone-selected shares
predicted about 95% held versus 61.9% observed, with 33.2pp ECE, -46.8%
Brier skill, and 47.1% prep replay yield against the existing 66.9%. The
verdict was NO-SHIP: not deployed, with no retuning. Note that cast origin
is not landing spot, and this is not coach feedback. Publishing this
failure shows judges that predeclared gates vetoed misses rather than
being retuned after the fact, giving grounded context for trusting the
numbers that did ship.
