# Cold evaluation round 47 (2026-12-27)

Fixed rubric (docs/cold-eval-rubric.md), five models (relay-claimed
identities; GPT only gpt-6.3-astra per entrant, lean ~2.6k-char pack,
no prior-round scores), landed-state assumption (Devpost paste/gallery
landed; no presentation-debt deduction). 342 tests. Evidence block
updated with R47: Judge Run linked from README, evidence index and
demo judge-nav (was orphaned in R46); action cards upgraded to
Read/Response(proposed)/Trigger/Abort/Confidence=Verify-before-commit;
Why-Verify (31.6% vs 79.7%) and No-uplift (OUT 59% -> IN 53%, -6pp)
labels at the decision point; no new statistics or Bonus artifacts.

| Model | Completeness | Competitiveness | Bonus |
|---|---:|---:|---:|
| gpt-6.3-astra | 9.4 | 8.4 | 9.1 |
| gemini-helium | 8.9 | 8.1 | 8.8 |
| gemini-4-hydrogen | 8.8 | 8.2 | 8.8 |
| gemini-4-neon | 8.8 | 7.9 | 8.8 |
| gemini-4-carbon | 8.8 | 8.1 | 8.8 |
| **Mean** | **8.94** | **8.14** | **8.86** |

Range: completeness 8.8-9.4, competitiveness 7.9-8.4, bonus 8.8-9.1.
Vs r46 (8.96 / 8.08 / 8.94): all moves inside the <0.3 noise band —
no progress or regression claimed; unorphaning and card format read as
packaging, not new tactical depth. Evaluators still cite no real
coach/user validation, cast-origin not landing spots, aggregate
replay, 61.8% vs 61.1% headline, team-specific 31.6% vs meta-default
79.7%, proposed (unvalidated) responses. Two Gemini evaluators
conflated the shipped aim-projection result (-16.45% log-loss) with
the player-aim NO-SHIP; recorded as evaluator misreading, not a
product change. Competitiveness remains below the 8.6-8.8
conservative prize line; Bonus stays above the 8.7 line. Per GPT r47
freeze contract, no further round is triggered by this fractional
movement.
