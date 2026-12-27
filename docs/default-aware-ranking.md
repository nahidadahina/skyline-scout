# Default-aware ranking (R44)

GPT predeclared gate (frozen before computing): formula B (train CI low +0.10 league same-zone / -0.10 different-zone / 0 unknown); SHIP requires K=3 yield >=72.0%, opponent-cluster bootstrap (10,000) CI low >=+2.0pp, K=5/K=10 regression <=1.0pp, K=3 waste down >=2.0pp, matched stratification overlap-weighted advantage >=10pp with CI low >0. Verdict: **NO-SHIP**.

- K=3: evidence yield 66.9% (waste 10.3%) -> default-aware 69.0% (waste 9.3%); diff +2.12pp yield, -1.06pp waste.
- K=5: evidence yield 55.6% (waste 14.1%) -> default-aware 57.6% (waste 13.5%); diff +2.06pp yield, -0.64pp waste.
- K=10: evidence yield 36.3% (waste 22.4%) -> default-aware 36.3% (waste 22.4%); diff +0.00pp yield, +0.00pp waste.
- K=3 yield-diff cluster-bootstrap 95% CI: [+0.003, +0.040].
- Matched stratification (train-sample bins): overlap-weighted same-zone advantage +30.83pp, cluster-bootstrap 95% CI [+0.223, +0.393].
- Gate checks: k3_yield_ge_72=FAIL, k3_bootstrap_ci_low_ge_2pp=FAIL, k5_regress_le_1pp=pass, k10_regress_le_1pp=pass, k3_waste_down_ge_2pp=FAIL, stratified_advantage_ge_10pp=pass, stratified_ci_low_gt_0=pass.

This retrospective improvement reuses the holdout that motivated the ranking adjustment and therefore constitutes exploratory evidence, not independent out-of-sample confirmation. Cast-origin zones, not landing spots; retrospective audit, not coach feedback or match-outcome evidence.
