# Operator economy profile + sequence tendencies (round 31)

GPT-set frozen gates; B economy-known>=90% and holdout log-loss >=0.5% vs side-only; C Brier >=5% vs plant baseline, max error<=10pp, support train>=100/holdout>=30 per path. Operator=damage/kill engagements only, not buy/carry. Sequence descriptive, not causal.

Population: 590 series (394 train / 196 holdout), 21,194 rounds, 42,388 team-rounds.

## B Operator economy — SHIP

Economy known 100.0%; holdout log-loss 0.2548 vs side-only 0.2641 (+3.51% relative). Operator rows are damage/kill engagements only — not purchases, possession, carry or pickup; no engagement does not mean no Operator.

| Side | Economy-diff bucket | Team-rounds | Engagement rounds | Rate |
|---|---|---:|---:|---:|
| attack | advantage | 3,815 | 108 | 2.8% |
| attack | big_advantage | 4,918 | 318 | 6.5% |
| attack | big_deficit | 3,287 | 74 | 2.2% |
| attack | deficit | 3,120 | 46 | 1.5% |
| attack | even | 4,624 | 92 | 2.0% |
| defense | advantage | 3,448 | 362 | 10.5% |
| defense | big_advantage | 3,638 | 855 | 23.5% |
| defense | big_deficit | 4,635 | 397 | 8.6% |
| defense | deficit | 3,634 | 259 | 7.1% |
| defense | even | 4,732 | 391 | 8.3% |
| unknown | advantage | 245 | 0 | 0.0% |
| unknown | big_advantage | 197 | 0 | 0.0% |
| unknown | big_deficit | 831 | 0 | 0.0% |
| unknown | deficit | 754 | 0 | 0.0% |
| unknown | even | 510 | 0 | 0.0% |

## C Sequence tendencies — NO-SHIP (validity audit)

Brier 0.0317 vs plant-stage baseline 0.0339 (+6.47% relative); max path error 5.7pp. Descriptive conditional rates, not causal. **Validity audit failed:** plant rounds show ~99% attack wins, implausible given defuse events in the feed; plant-event capture is inconsistent (missing on many defuse rounds in later series), so the apparent Brier gain is a data-capture artifact. NO-SHIP despite the numeric gate; do not cite as a real tendency.

| Opening duel | Plant | Train rounds | Train attack win | Holdout rounds | Holdout attack win |
|---|---|---:|---:|---:|---:|
| attack | no_plant | 1,434 | 27.5% | 662 | 22.1% |
| attack | plant | 5,160 | 99.8% | 2,597 | 99.7% |
| defense | no_plant | 3,852 | 5.0% | 1,862 | 4.2% |
| defense | plant | 2,775 | 98.0% | 1,422 | 99.4% |
