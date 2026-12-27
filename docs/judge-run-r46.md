# Judge Run — 90 seconds, three questions (round 46)

One path through already-landed artifacts. No new statistics, no new
ranking, aggregates only. Cast origin is not a landing spot; nothing
here is coach feedback or a VOD link.

**Why swap? When not? Where is the evidence?**

| Time | Open | Answer it gives |
|---|---|---|
| 0-15s | [prep-budget.md](prep-budget.md) | Fixed budget, 3 slots/matchup: evidence ranking 66.9% vs naive frequency 40.0% (+27.0pp, CI [22.0, 32.0]pp), untested in denominator. Selection under budget, not prediction accuracy or win rate. |
| 15-35s | [prep-sheet-case.md](prep-sheet-case.md) | One frozen-rule case (100 Thieves/Haven, slice #14/126): OUT spycam 59% held, IN cyber-cage 53% held, -6pp, no demonstrated uplift. The mechanism is auditable; the single swap is not the proof. |
| 35-55s | [paired-ledger.md](paired-ledger.md) | Full sample, protocol frozen before running: 126 slices, wins/ties/losses 78/44/4, median +1 held slot, total +102 (253 vs 151), missing 0, gate PASS. The aggregate edge is not concentrated in a few matchups. |
| 55-75s | [two-tier-prep-board.md](two-tier-prep-board.md) | When not to act: Prepare the meta default (held 79.7%, 349/438); Verify opponent-specific reads (held 31.6%, 66/209) by human VOD review only — never auto-replace the base list. |
| 75-90s | [evidence-index.md](evidence-index.md) + [jetbrains-evidence-card.md](jetbrains-evidence-card.md) | Every headline claim mapped to source/verification/caveat (E1-E37); JetBrains loop per tool with human check and release decision. |

## Action cards — the three frozen 100 Thieves/Haven slots

Facts are from [prep-sheet-case.md](prep-sheet-case.md) only.
"Practise" is a coach hypothesis to confirm in VOD, not a data claim;
no landing spot, intent or timing beyond the recorded cast is asserted.

### Slot 1 — KEPT: defense relay-bolt, Sector C2 / A Long
- Observe (fact): train 42/56 (75%, Wilson CI low 62%); holdout 13/21 (62%, held).
- Practise (hypothesis): rehearse the default response to this cast-origin callout; confirm in VOD where the utility lands before committing a set play.
- Trigger: recurrence in recent VOD defaults. Abandon: cast origin stops recurring or VOD shows a different destination than assumed.
- Boundary: cast origin sector/callout only; not landing spot or intent.

### Slot 2 — KEPT: attack cyber-cage, Sector B3 / A Garden
- Observe (fact): train 60/81 (74%, CI low 64%); holdout 10/16 (62%, held).
- Practise (hypothesis): drill the timing response around this cast origin; verify destination and follow-up in VOD.
- Trigger: recurrence plus a VOD-confirmed destination. Abandon: either check fails.
- Boundary: same as Slot 1; holdout n=16 is small, treat as supporting read.

### Slot 3 — SWAPPED-IN: defense cyber-cage, Sector A2 / C Site
- Observe (fact): train 98/149 (66%, CI low 58%); holdout 20/38 (53%, held). Swapped-out spycam (Sector A2): train 53/79 (67%, CI low 56%); holdout 17/29 (59%, held). Observed difference -6pp: no demonstrated uplift in this case.
- Practise (hypothesis): Verify only — check in VOD whether this cast still appears in early-round defaults and where it lands; discuss before spending the slot. Do not build a set play on this card alone.
- Trigger: VOD recurrence + confirmed destination + coach discussion. Abandon: any check fails; the honest -6pp stays on the card.
- Boundary: decision audit, not match outcome, VOD review or coach adoption. Representative/counterexample references in the case file are series/round metadata, not VOD links.

## Round-46 gate (predeclared in docs/gpt-advice-r46.md)

Pass requires: every number above traceable to the linked artifact;
zero landing/intent claims; Verify never presented as auto-replace;
key evidence <=2 clicks from this page. Any failure = NO-SHIP, fix or
remove this page rather than rewording around it.
