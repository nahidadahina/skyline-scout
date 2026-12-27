# One slot changed. Both picks held. — an auditable decision, not an uplift claim

**OUT spycam — 59% held. IN cyber-cage — 53% held. Observed difference: −6pp. No demonstrated uplift in this case.** This predeclared-rule case is a decision audit: it shows exactly what the ranking changed and what the frozen holdout then said. The flagship proof is the aggregate fixed-budget result (66.9% vs 40.0%, docs/prep-budget.md) and its full-sample paired ledger (docs/paired-ledger.md), not this single swap.

**100 Thieves on Haven** (slice ID `337|Haven`), selected by the rule frozen in `tools/prep_sheet_case.py` before selection: slices sorted by stable opponent x map ID, first slice with a reconstructible K=3 comparison, at least one replacement, holdout sample >= 12 on both sides, and checkable representative/counterexample references. It was slice #14 of 126 in ID order. Held/collapsed outcomes did not filter the choice. The per-slice scan audit up to the selected slice is in the JSON. For this slice the Skyline sheet is also exactly the evidence-ranking K=3 top three (True), so the qualified sheet and the equal-budget policy coincide here.

Figure: `docs/gallery/00-prep-sheet-case.png` (1500x1000, local gallery upload asset; the binary PNG is not carried by the GitHub snapshot push). Aggregate data: `docs/prep-sheet-case.json`.

## Naive frequency sheet (ranked by train share)

- **KEPT** defense relay-bolt cast from Sector C2 / A Long: train 42/56 (75%, Wilson CI low 62%); holdout 13/21 (62%, held).
- **KEPT** attack cyber-cage cast from Sector B3 / A Garden: train 60/81 (74%, Wilson CI low 64%); holdout 10/16 (62%, held).
- **SWAPPED-OUT** defense spycam cast from Sector A2: train 53/79 (67%, Wilson CI low 56%); holdout 17/29 (59%, held).

## Skyline Scout sheet (evidence-qualified, blanks retained)

- **KEPT** attack cyber-cage cast from Sector B3 / A Garden: train 60/81 (74%, Wilson CI low 64%); holdout 10/16 (62%, held).
- **KEPT** defense relay-bolt cast from Sector C2 / A Long: train 42/56 (75%, Wilson CI low 62%); holdout 13/21 (62%, held).
- **SWAPPED-IN** defense cyber-cage cast from Sector A2 / C Site: train 98/149 (66%, Wilson CI low 58%); holdout 20/38 (53%, held).

## The highlighted swap, up close

Out: defense spycam from Sector A2 - train 53/79 (67%) looks worth prepping on share alone, but its Wilson CI low is 56%; it clears the bar but ranks below the swapped-in read on CI low, so it loses the slot under the budget.

In: defense cyber-cage from Sector A2 / C Site - train 98/149 (66%, CI low 58%), evidence-qualified. The decision was made on train fields only; the frozen holdout then scored the swapped-out read 17/29 (59%, held) and the swapped-in read 20/38 (53%, held).

Next check before spending the slot: Verify in VOD whether 100 Thieves still casts cyber-cage from C Site (Sector A2) in early-round defaults, and where the utility lands; cast origin is not the landing spot. Discuss before committing a prep slot.

- Representative: series 2775961, round 2, t+1.4s, C Site (Sector A2) - evidence reference, not a VOD link.
- Counterexample: series 2775958, round 1, 2025-03-24T00:28:02.835Z, A Site (Sector C2) - evidence reference, not a VOD link.

## Evidence boundary

- Frozen-holdout decision comparison, not match outcomes, VOD review, or coach adoption.
- Selection used train fields only; holdout verdicts score the sheet after the fact and did not choose this case.
- Representative/counterexample are evidence references (series/round metadata), not VOD links.
- Cast origin sector/callout, not landing spot or intent.
- One predeclared-rule case illustrates the mechanism; it is not a prevalence estimate. The aggregate K=3 result is 66.9% vs 40.0% (+27.0pp, 95% CI [22.0, 32.0]pp) in docs/prep-budget.md.

Reproduce: `python3 -m tools.prep_sheet_case` (reads only committed aggregate JSON; regenerates the JSON, this page, and the gallery PNG).
