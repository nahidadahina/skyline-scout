# Opening Sector Recency — favour the latest pattern?

Design credit: external GPT reviewer (relay-claimed `gpt-6.3-astra`) proposed this lever, its thresholds and ship gates; implemented and verified here. GPT forecast: 3,800–6,500 eligible targets, 160–220 series, 700–1,500 disagreements, lift −1.0 to +2.5pp, 12% pass chance.

Before each round an IGL picks one sector to prioritise for early information. Does the **order** of the opponent's last four opening utility origins (recency votes 4,3,2,1) predict the next opening sector better than equal-weighted frequency of the same four rounds? Pooled over regulation rounds 5–12/17–24 on the chronological holdout; ties broken by frozen training sector frequency.

- Eligible targets: 4969 across 227 holdout series; prediction disagreements: 708.
- Top-1 accuracy: recency **0.5013** vs frequency **0.4999** — lift **0.141pp** (95% whole-series cluster bootstrap CI [-0.749, 1.027]pp).
- Within-half label-permutation placebo: median -2.14pp, p95 -1.43pp, p=0.0005.
- **Verdict: NO-SHIP** under predeclared gates (eligible_targets>=2000=True; distinct_holdout_series>=100=True; disagreements>=500=True; lift>=3.0pp=False; bootstrap_lower>0pp=False; placebo_p<=0.01=True).

## Caveats

- Cast origin is neither landing location nor proof of player presence next round; live observability of the opening sector must be validated before deployment.
- Half permutations also disrupt economy progression; a positive result establishes predictive order dependence, not deliberate repetition.
- Side for a team-game-half is read from that half's earliest qualifying cast (constant within a half); halves with no qualifying cast contribute no targets.
- Bootstrap cohort is series with >=1 eligible target, resampled jointly across slices; CI covers holdout sampling variation for this frozen rule, not retraining.
