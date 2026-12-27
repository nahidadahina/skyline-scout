# Opening Handoff Cards — what two-step sequence to rehearse

Design credit: external GPT reviewer (relay-claimed `gpt-6.2-sol`) proposed this lever, its thresholds and its ship/no-ship gates; implemented and verified here. GPT's pre-implementation forecast was +2 to +7 extra hits per 100 matched cue rounds on holdout, with zero plausible.

After a specific opening cast X, does a teammate cast Y from sector Z within five seconds more often than after other openings by the **same player, same game, same 3-second clock band**? One card maximum per team x map x side over the 126 eligible slices; train-frozen, holdout scored once. A common follow-up that happens just as often after other openings earns no card.

- Groups considered: 252 (126 slices x 2 sides); cards frozen: 7.
- Holdout matched cue rounds: 30 (coverage 0.9677 of 31 cue rounds), contributing series: 8.
- Cue precision 0.2667 vs clock-matched baseline 0.2083: **5.833 extra hits per 100 matched cue rounds** (95% series-block bootstrap CI [-7.843, 20.635]).
- Stratified placebo: median -1.944/100, p95 14.722/100, p=0.2687. Leave-one-series-out minimum: -1.0/100.
- **Verdict: NO-SHIP** under the predeclared gates (matched_cue_rounds>=100=False; contributing_series>=12=False; estimate>=5_per100=True; ci_lower>0=False; placebo_p<=0.05=False; leave_one_series_out>0=False).

| Team | Map | Side | Cue X | Follow-up Y | Sector | Train P / base / N | Holdout P / base / N |
|---|---|---|---|---|---|---|---|
| VISA KRÜ Blaze | Haven | attack | spycam | fault-line | Sector C3 | 0.3 / 0.0187 / 20 | 0.0 / 0.0 / 7 |
| Akave Esports | Haven | attack | cyber-cage | flashpoint | Sector B3 | 0.4444 / 0.0 / 18 | 0.0 / 0.0 / 4 |
| Leviatan | Haven | attack | spycam | shrouded-step | Sector B3 | 0.2759 / 0.0086 / 29 | 0.0 / 0.0 / 0 |
| Fusion | Haven | attack | cyber-cage | recon-bolt | Sector B3 | 0.4 / 0.2267 / 20 | 0.0 / 0.0 / 0 |
| SK Nebula | Haven | attack | spycam | curveball | Sector C3 | 0.3043 / 0.0 / 23 | 0.0 / 0.05 / 5 |
| Wadadaa | Ascent | attack | shrouded-step | arc-rose | Sector A2 | 0.7143 / 0.4345 / 28 | 0.5714 / 0.4286 / 14 |
| Teevee | Haven | attack | cyber-cage | dark-cover | Sector B3 | 0.3 / 0.0958 / 20 | 0.0 / 0.0 / 0 |

## Caveats

- Association, not causation: a card may capture a rehearsed team plan rather than a response to the opening cast.
- Cast-origin sectors, not landing spots; setup casts before freezetime end are outside the opportunity definition.
- Best-card selection inflates train estimates; only the frozen holdout estimate is reported as evidence.
- CI describes holdout sampling variation for this fixed card portfolio, not retraining or unseen-team variation.
- Comparison windows anchor at each round's own opener (symmetric 5s window, 3s band matched); GPT's suggested exact-time pseudo-cue variant was not used.
