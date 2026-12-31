# Devpost gallery pack

Fourteen gallery PNGs (00-13; 09 is 1600×900, the rest 1500×1000 (3:2) PNGs, each under 5 MB, ready to upload to the
Devpost image gallery (00 first; 08 held back, see note). Suggested order: 00, 10, 11, 12, 01, 09, 13, then 02-07:

0. `00-prep-sheet-case.png` — one prep sheet changed: naive vs Skyline three slots (100 Thieves/Haven, predeclared-rule case, highlighted swap + evidence boundary; docs/prep-sheet-case.md)
1. `01-payoff-66-9-vs-40.png` — fixed-budget payoff chart (66.9% vs 40.0%)
2. `02-prep-desk-sentinels-lotus.png` — Opponent Prep Desk, Sentinels/Lotus slots
3. `03-counterplay-board.png` — Counterplay Board four blocks + manual coach decision
4. `04-prep-planner-30min.png` — Map-Pool Prep Planner, Made In Brazil 30-minute example
5. `05-do-not-act-audit.png` — 457 held / 282 collapsed / 521 no-evidence audit
6. `06-blind-prep-challenge.png` — Blind Prep Challenge, 12 matched pairs, heuristics 50%
7. `07-callout-aim-evidence.png` — 311/311 callout naming + aim projection -16.45% log-loss
8. `08-operator-self-scout-evidence.png` — DO NOT UPLOAD AS-IS: in-image counts (evidence index E1-E22, 296 tests) are stale; regenerate before use
9. `09-two-tier-prep-board.png` — Prepare for the meta / Verify the opponent board (79.7% vs 31.6% descriptive, decision exit; docs/two-tier-prep-board.md)
10. `10-decision-case.png` — one slot changed, both picks held, −6pp, no demonstrated uplift (100 Thieves/Haven; docs/prep-sheet-case.md)
11. `11-distinctiveness.png` — league-default 79.7% (349/438) vs team-specific 31.6% (66/209, rest collapsed or untested); docs/distinctiveness-audit.md
12. `12-yield-decomposition.png` — where the +27.0pp comes from: 75 fewer no-evidence slots + 27 fewer collapsed, Shapley +15.5pp coverage / +11.5pp pick quality (post-hoc; docs/yield-decomposition.md)
14. `14-matchday-sheet.png` — printable one-page matchday sheet (Sentinels/Lotus)
13. `13-jetbrains-chain.png` — Junie 6 tasks / Air PR #1+#2 / PyCharm evidence chain, 342 tests (docs/jetbrains-evidence-card.md)

Honesty note: these are data graphics rendered from the committed
aggregate JSON (committed aggregate JSON/docs) in the live demo's palette — not browser
screenshots and not mock data. Numbers match the repository docs except the held-back 08 image
noted above. Cast origin only, aggregates only, no raw GRID data.

## Groups (presentation order)
- **Decision first:** 00, 10, 14 — the sheet, the swap, the matchday page
- **Evidence:** 01, 11, 12, 05 — payoff, distinctiveness, decomposition, audit
- **Product:** 02, 09, 03, 04, 06, 07 — desk, two-tier board, counterplay, planner, blind challenge, callout/aim
- **JetBrains chain:** 13
- Held back: 08 (stale in-image counts, do not upload)

## Captions (conclusion + denominator, paste-ready)

- `00-prep-sheet-case.png` — One slot changed on 100 Thieves/Haven; both picks held, no demonstrated uplift in this predeclared case (1 of 126 matchups).
- `01-payoff-66-9-vs-40.png` — Same 3 slots, 378 per policy: evidence ranking validated 253/378 (66.9%) vs naive 151/378 (40.0%) on unseen series.
- `02-prep-desk-sentinels-lotus.png` — Sentinels on Lotus: up to 3 surviving reads per map, weak slots left honestly blank (311 watchcards across 126 matchups).
- `03-counterplay-board.png` — Every read exits as Observe / Verify / Discuss / Abandon — team-specific reads never become direct orders (31/378 slots).
- `04-prep-planner-30min.png` — A 30-minute prep budget allocated across maps, with abstention where evidence is thin (5 of 126 matchups blank).
- `05-do-not-act-audit.png` — Of 1,260 frozen tendencies, 457 held, 282 collapsed and 521 stayed untested — collapsed reads are graded do-not-act.
- `06-blind-prep-challenge.png` — Blind matched pairs: heuristics scored 50% where evidence grading separates held from collapsed (12 pairs shown).
- `07-callout-aim-evidence.png` — 311/311 watchcards carry callout names; aim projection improved log-loss 16.45% (cast origin, not landing spot).
- `09-two-tier-prep-board.png` — Prepare for the meta (79.7%, 349/438 held), verify the opponent (31.6%, 66/209 held) — difference is a fragility warning.
- `10-decision-case.png` — The swap that changed nothing: both picks held, −6pp in-case, no demonstrated uplift — disclosed, not hidden.
- `11-distinctiveness.png` — League-default held 349/438 (79.7%); team-specific held 66/209 (31.6%), rest collapsed or untested.
- `12-yield-decomposition.png` — Where +27.0pp comes from: 75 fewer no-evidence slots + 27 fewer collapsed of 378 (post-hoc Shapley +15.5/+11.5pp).
- `13-jetbrains-chain.png` — Junie 6 tasks, Air PR #1+#2 merged, PyCharm evidence chain — 342/342 tests, headline reproduces 28/28.
- `14-matchday-sheet.png` — One printable matchday sheet: Read / Response / Trigger / Abort with counterexample anchors (255/311 cards anchored).
