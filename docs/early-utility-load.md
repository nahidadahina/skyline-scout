# Early Utility Load — absorb or contest the opening?

Design credit: external GPT reviewer (relay-claimed `gpt-6.3-astra`) proposed this lever, thresholds and ship gates after its first choice was rejected for sparsity; GPT forecast delta BA +1.3pp and 18% pass chance, stating no direction merits >=30%.

Does an opponent's cross-map early utility expenditure habit predict heavy opening spend (>=6 attacking casts in [0,25)s) on this map, beyond map norms and same-map history? Decision: defensive absorb-vs-contest posture, chosen before the round.

- Train attack rounds: 9552; High rate 0.6559; mean casts/25s 7.531.
- Scored holdout: 3444 rounds / 194 series; coverage 0.839.
- Balanced accuracy 0.5566 vs baseline 0.5637 — delta **-0.713pp** (95% series-cluster CI [-1.715, 0.225]pp); log-loss improvement -0.771%.
- Switch coverage 0.0889, net -9.8pp; slices 59 (0.0847 positive); placebo p=0.4298.
- **Verdict: NO-SHIP** under predeclared gates (holdout_rounds>=1000=True; delta_ba>=2.0pp=False; ci_lower>0.5pp=False; logloss_improvement>=2.5%=False; switch_coverage>=12%=False; switch_net>=12pp=False; slices>=40=True; slice_positive>=60%=False; placebo_p<=0.01=False; coverage>=65%=True).

## Caveats

- Cast count is expenditure intensity, not landing spots, direction, or remaining utility; no win-rate claim.
- Attacking team read from cast side within the half; halves with no casts contribute no rounds, so coverage is of observable attack rounds in eligible slices.
- Challenger differs from baseline only by the cross-map habit term; a pass would show identity carries signal, not that absorb/contest posture wins rounds.
- Bootstrap cohort is series with >=1 scored round; CI covers holdout sampling variation for this frozen rule.
