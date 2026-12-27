# Opponent Utility Clock — when is the window?

Design credit: external GPT reviewer (relay-claimed `gpt-6.3-astra`) proposed this lever, its thresholds and ship gates; implemented and verified here. GPT forecast: 35–100 evaluated clocks, holdout lift +7 to +13pp, ~55–65% pass chance.

Watchcards say **what** to anticipate; the Utility Clock says **when** to rehearse the response. Does an opponent-specific 6-second timing window capture more opening casts (first cast per team/round/ability within 30s, by cast-origin sector) than an equally sized league-standard window?

- Clocks frozen: 119; evaluated (≥5 holdout obs): 83 across 37 opponents, 1025 holdout observations.
- Holdout coverage (macro): personalized **0.7576** vs league **0.7515** — lift **0.61pp** (95% series-cluster bootstrap CI [-0.92, 2.36]pp); 0.0723 of clocks beat league.
- **Verdict: NO-SHIP** under predeclared gates (evaluated_clocks>=25=True; distinct_opponents>=8=True; holdout_obs>=250=True; lift>=8pp=False; ci_lower>0=False; clocks_beating_league>=55%=False).

| Team | Map | Side | Ability | Sector | Window (s) | League window | Train cov / league | Holdout cov / league (n) |
|---|---|---|---|---|---|---|---|---|
| VISA KRÜ Blaze | Split | attack | shrouded-step | Sector A2 | 0–6 | 0–6 | 1.0 / 0.8182 | 0.9429 / 0.9429 (35) |
| Leviatan | Lotus | attack | dark-cover | Sector A2 | 0–6 | 0–6 | 0.9683 / 0.8143 | 1.0 / 1.0 (28) |
| GIANTX (2) | Haven | attack | nanoswarm | Sector B3 | 0–6 | 0–6 | 0.9459 / 0.6804 | 1.0 / 1.0 (26) |
| SK Nebula | Lotus | defense | haunt | Sector B3 | 0–6 | 0–6 | 0.9844 / 0.8152 | 0.9231 / 0.9231 (26) |
| SK Nebula | Haven | defense | dark-cover | Sector B2 | 0–6 | 0–6 | 0.878 / 0.7032 | 0.88 / 0.88 (25) |
| Akave Esports | Split | defense | dark-cover | Sector A2 | 0–6 | 0–6 | 0.963 / 0.7844 | 0.9583 / 0.9583 (24) |
| Wadadaa | Ascent | attack | shrouded-step | Sector C2 | 0–6 | 0–6 | 0.92 / 0.6931 | 0.9565 / 0.9565 (23) |
| :3 | Ascent | attack | recon-bolt | Sector A2 | 0–6 | 0–6 | 0.881 / 0.7121 | 0.8261 / 0.8261 (23) |
| Wadadaa | Ascent | attack | arc-rose | Sector A2 | 0–6 | 1–7 | 0.8545 / 0.5782 | 0.8182 / 0.6818 (22) |
| Kiri Magenta | Haven | attack | trapwire | Sector B3 | 0–6 | 0–6 | 0.8095 / 0.6257 | 0.85 / 0.85 (20) |
| Fusion | Haven | attack | owl-drone | Sector B3 | 0–6 | 19–25 | 0.64 / 0.3217 | 0.2105 / 0.2632 (19) |
| 100 Thieves GC | Ascent | attack | cyber-cage | Sector A2 | 0–6 | 0–6 | 0.96 / 0.726 | 0.9474 / 0.9474 (19) |
| :3 | Ascent | attack | dark-cover | Sector A2 | 0–6 | 0–6 | 0.8333 / 0.6757 | 0.7368 / 0.7368 (19) |
| VISA KRÜ Blaze | Lotus | defense | stealth-drone | Sector B2 | 7–13 | 5–11 | 0.5 / 0.2944 | 0.2941 / 0.2353 (17) |
| University War | Haven | defense | shock-bolt | Sector C2 | 0–6 | 1–7 | 0.9583 / 0.6874 | 0.9412 / 0.9412 (17) |
| Nos Sweat Blossom | Lotus | defense | haunt | Sector B3 | 0–6 | 0–6 | 0.975 / 0.8233 | 0.6471 / 0.6471 (17) |
| Cloud9 | Haven | defense | dark-cover | Sector A2 | 0–6 | 0–6 | 0.9091 / 0.6578 | 0.7647 / 0.7647 (17) |
| Leviatan | Lotus | defense | shrouded-step | Sector B3 | 0–6 | 1–7 | 0.8837 / 0.7243 | 0.6875 / 0.6875 (16) |
| University War | Haven | defense | dark-cover | Sector B2 | 0–6 | 0–6 | 0.9672 / 0.6935 | 0.75 / 0.75 (16) |
| Team Liquid Visa | Haven | defense | dark-cover | Sector A2 | 0–6 | 0–6 | 0.8571 / 0.6543 | 0.3333 / 0.3333 (15) |
| Made In Brazil | Split | defense | prowler | Sector C2 | 0–6 | 0–6 | 0.6818 / 0.4198 | 0.6667 / 0.6667 (15) |
| HellGuardians Esports | Haven | defense | fault-line | Sector B2 | 0–6 | 0–6 | 0.9487 / 0.5788 | 0.7333 / 0.7333 (15) |
| Wadadaa | Ascent | attack | owl-drone | Sector B2 | 0–6 | 1–7 | 0.55 / 0.3085 | 0.0667 / 0.0667 (15) |
| Ninetails | Haven | defense | dark-cover | Sector A2 | 0–6 | 0–6 | 0.8636 / 0.659 | 0.8 / 0.8 (15) |
| University War | Haven | defense | dark-cover | Sector C2 | 0–6 | 0–6 | 0.9706 / 0.8127 | 0.9286 / 0.9286 (14) |
| Wadadaa | Sunset | defense | prowler | Sector B3 | 0–6 | 0–6 | 0.8966 / 0.5738 | 0.9286 / 0.9286 (14) |
| Polar Squad Esports | Haven | defense | dark-cover | Sector A2 | 0–6 | 0–6 | 0.8667 / 0.6569 | 0.8571 / 0.8571 (14) |
| Gentle Mates (2) | Haven | defense | shock-bolt | Sector C2 | 1–7 | 1–7 | 0.8788 / 0.6877 | 1.0 / 1.0 (14) |
| VISA KRÜ Blaze | Icebox | defense | alarmbot | Sector B2 | 0–6 | 0–6 | 0.9048 / 0.75 | 0.9231 / 0.9231 (13) |
| KRÜ Esports | Haven | defense | dark-cover | Sector B2 | 0–6 | 0–6 | 0.8696 / 0.7066 | 1.0 / 1.0 (13) |
| Team Liquid Visa | Haven | attack | recon-bolt | Sector A3 | 2–8 | 2–8 | 0.7812 / 0.5884 | 0.7692 / 0.7692 (13) |
| University War | Haven | attack | dark-cover | Sector A3 | 0–6 | 0–6 | 1.0 / 0.799 | 0.7692 / 0.7692 (13) |
| Polar Squad Esports | Ascent | attack | recon-bolt | Sector A2 | 0–6 | 0–6 | 0.9231 / 0.7196 | 0.7692 / 0.7692 (13) |
| Barça eSports | Haven | defense | shock-bolt | Sector C2 | 0–6 | 1–7 | 0.9688 / 0.6837 | 1.0 / 1.0 (13) |
| 100 Thieves | Haven | defense | relay-bolt | Sector C2 | 0–6 | 0–6 | 0.9737 / 0.658 | 1.0 / 1.0 (12) |
| Ghost Gaming | Lotus | defense | prowler | Sector B2 | 1–7 | 2–8 | 0.875 / 0.3889 | 0.75 / 0.8333 (12) |
| Wadadaa | Lotus | attack | prowler | Sector A1 | 3–9 | 1–7 | 0.8182 / 0.6645 | 0.3333 / 0.75 (12) |
| 100 Thieves GC | Ascent | attack | dark-cover | Sector C2 | 0–6 | 0–6 | 0.8519 / 0.6821 | 0.5 / 0.5 (12) |
| :3 | Ascent | attack | dark-cover | Sector C2 | 0–6 | 0–6 | 0.8542 / 0.67 | 0.6667 / 0.6667 (12) |
| Stray Cats (2) | Haven | attack | trapwire | Sector B3 | 0–6 | 0–6 | 0.8529 / 0.6202 | 0.5 / 0.5 (12) |

## Caveats

- Timing conditional on the opening cast occurring from that sector; not occurrence probability, landing spot, visibility or safe entry.
- Cast-origin sectors, not landing spots; setup casts before freezetime end excluded.
- Best-window selection inflates train coverage; only frozen holdout lift is evidence.
- League pool is other eligible teams' train-period casts on the same map; chronological splits differ per slice.
