# Judge path — three minutes, one page

**Claim:** Skyline Scout compresses support-gating discipline into an
auditable 3-slot prep sheet. It does not claim to out-pick a careful
analyst; it claims to make the careful thing the default, with receipts.

## Minute 1 — the falsification first
- Naive frequency ranking: 151/378 validated (40.0%).
- Simple support gate (train n >= 12, then share): 249/378 (65.9%).
- Scout (Wilson CI-low ranking): 253/378 (66.9%).
- Paired difference vs strong baseline: +1.1pp, 95% CI [-1.3, +3.4]pp
  (126 slices, bootstrap 10,000). Incremental yield over a support-aware
  analyst is **not demonstrated**; support gating captures 96% of the
  +27.0pp gap over naive ranking.
  ([strong-baseline-challenge.md](strong-baseline-challenge.md))

## Minute 2 — what the product adds around the ranking
- 311 watchcards, 255 with counterexample round anchors, honest blanks
  instead of filled slots; team-specific reads labelled verify-first
  (held 31.6%, 66/209, vs league-default 79.7%, 349/438).
- Same deliverable, counted operations: manual median 56 vs Scout 2
  user actions per matchup (operation counts under a stated convention,
  not measured human time; [workflow-cost.md](workflow-cost.md)).
- Live sheet: https://nahidadahina.github.io/skyline-scout/?team=Gentle%20Mates%20(2)&map=Haven#prep-desk

## Minute 3 — reproduce and boundaries
- `python3 tools/reproduce_headline.py` — 28/28 checks from frozen
  aggregates ([reproduce-headline.md](reproduce-headline.md)).
- Boundaries: cast/aim origin, not landing spots; validated yield is
  not win rate, prediction accuracy, coach adoption, or time saved;
  no real coach feedback (AI-simulated panel is labelled as such);
  reused holdout, retrospective audit.
- Gallery (14 images, conclusion captions with denominators) is the
  visual appendix, deliberately after this page, not before it.
