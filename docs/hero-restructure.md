# Round 32 — demo first-screen narrative restructure

Target: competitiveness (8.32 fixed-rubric, prize line 8.6–8.8) via the
equally weighted Design / Idea / Presentation criteria. Judges may only
see text, images and video; the first screen must carry the decision,
the validation method and the three-slot constraint without scrolling
through a dense paragraph. No new analytical functionality.

## Gate-setter (GPT, relay-claimed gpt-6.3-astra)

Picked candidate A (first-screen restructure) over evidence index,
named-competitor table and README-only restructure. Predeclared gates:
headline ≤12 words; conclusion ≤45 words; exactly three workflow steps
(Freeze → Test unseen → Spend 3 slots); ≤3 prominent numbers;
differentiation vs naive frequency (not named rivals) ≤4 rows;
282 / 107–5 / placebo / 817 discoverable in one click; zero unsupported
claims; no overflow at desktop/mobile widths; all tests pass plus new
hero checks. Forecast +0.15–0.25 competitiveness, ~85% gate pass,
~20% reaching 8.6 alone — subjective planning estimates, not measured.

## Narrative audit (Gemini, relay-claimed gemini-4-hydrogen)

Flagged causal/temporal overclaim risk in "already moved / expensive
mistake" phrasing, missing cast-origin + retrospective + no-coach-trial
caveats in the hero, scope jump from 1,260 corpus tendencies to 3 slots
per map, and "preps 158 collapsed" overstating the naive baseline.
Adopted: caveats in the conclusion, "up to 3 survivors — abstain if
weak", "can surface 158 false-strong habits", corpus size in the
differentiation caption. The established tagline "ranked by what
holds" is retained (it is the Devpost tagline); the holdout scope is
stated immediately below it.

## What changed

- Hero conclusion: ~180-word wall → 38 words; the full audit story
  (league baseline 61.8 vs 61.1, model edge, JetBrains build) moved
  into a collapsed `<details>` — one click, not deleted.
- Three-step workflow strip: Freeze 1,260 → Test unseen → Spend
  3 slots (abstain if weak).
- Prominent numbers cut 5 → 3 (66.9 vs 40.0, 282, 107–5); the
  different-callout and corpus cards demoted to the evidence line /
  differentiation caption, still on the first screen.
- Differentiation table vs a naive frequency report (4 rows):
  training-share ranking, false-strong surfacing, forced picks vs
  abstention, no falsification vs blind placebo.
- Primary CTA "Build a prep sheet" + Blind Challenge + evidence link.

Gates are enforced by `tests/test_hero.py` (word budgets, step order,
number cap, table shape, CTA/evidence links, banned overclaims).
