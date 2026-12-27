# Cold evaluation round 25 (fixed rubric)

Protocol: docs/cold-eval-rubric.md verbatim; evidence block updated for
round 25 (230 tests, Opponent Map-Pool Prep Planner). Same five models as
rounds 21-24. Moves <0.3 are noise per the rubric.

| Model (relay-claimed) | Completeness | Competitiveness | Bonus |
|---|---|---|---|
| gpt-6.3-astra | 9.2 | 8.4 | 8.9 |
| gpt-6.2-sol | 8.7 | 8.2 | 8.8 |
| gpt-6.2-astra | 9.3 | 8.4 | 8.9 |
| gemini-4-hydrogen | 9.1 | 8.2 | 8.9 |
| gemini-4-neon | 8.8 | 7.8 | 8.7 |
| **Mean** | **9.02** | **8.20** | **8.84** |

Round 24 baseline: 8.98 / 8.22 / 8.80. Deltas +0.04 / -0.02 / +0.04 —
inside the noise band. The Prep Planner did not move competitiveness
despite GPT's 45% forecast of a >=0.20 gain; evaluators credit the
workflow completeness but still rate tactical output thinner than first
tier. Three consecutive rounds (23-25) now sit within noise of each
other: 9.02/8.24/8.84, 8.98/8.22/8.80, 9.02/8.20/8.84.

Top drags (consensus, unchanged): no coach/user feedback; cast-origin
not landing spots; aggregate replay; 61.8 vs 61.1 headline; thinner
tactical output than first tier.

Read: competitiveness 8.20 vs conservative prize line 8.6-8.8
(gap ~0.4-0.6); bonus 8.84 vs 8.7 line (above, within noise).
Diminishing returns confirmed by GPT, Gemini and the score series:
stop adding surfaces; remaining gap is structural (practitioner
validation, data fidelity), not panel count.
