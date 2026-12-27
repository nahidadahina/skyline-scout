# Per-player aim fingerprint validation

> Aim-projected target sector, not a landing spot. Aggregate only; no player names.

GPT predeclared gate: >=5% relative holdout log-loss vs pooled (side, ability), >=65% eligible players positive, >=10 eligible players (>=30 holdout casts), shuffled-player control retains <25% of lift.

- Eligible players: 282 · holdout casts: 137,155
- Pooled log-loss: 1.9093 · player-conditioned: 1.8676 · relative improvement: 2.19%
- Positive players: 172/282 (61.0%)
- Shuffled control improvement: -1.10% · retained share: -0.5023
- **Verdict: NO-SHIP** (honoured as predeclared; no retuning)
