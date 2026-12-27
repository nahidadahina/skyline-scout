# Replacement audit + fingerprint stress test

Adversarial checks on the fixed-budget headline (K=3 evidence ranking
66.9% vs naive 40.0% validated yield, docs/prep-budget.md), proposed
by an external GPT reviewer in round 14 and implemented here.
Retrospective audit, not coach feedback.

## Where does the K=3 advantage come from?

Evidence ranking swaps 195 of 378
slots versus naive frequency ranking. Scored pairwise on holdout
verdicts: **107 replacement wins, 5 losses, 83 ties**.
The gain is broad, not a few lucky slices: 78 of
126 opponent x map slices improve, 4 get
worse, 44 are unchanged, and the top 10 slices supply
only 21.5% of the gross positive gain.

## Fingerprint stress test: different is not the same as reliable

The tempting product move is to surface what makes an opponent
different from league meta first. We tested it. Among evidence-
qualified reads (train Wilson CI low >= 50%, sample >= 12),
different-zone reads held only 13/26
(50.0% of tested, n=26) versus
league-default reads 266/293
(90.8%, n=293). A fingerprint-first top-3
policy validates 231 reads with 26 collapsed,
worse than the shipped evidence ranking (236 held,
21 collapsed) on the same 311 filled slots.
So watchcards keep evidence-first ranking and label different-zone
reads as investigate-in-VOD, not prep-first. Specificity is a
question, not an answer.

## Caveats

- Replacement pairing within a slice is by rank order; win/loss
  counts are descriptive, not a significance test.
- Different-zone qualified reads are few; this warns against
  specificity-first ranking, it does not prove different-zone habits
  are worthless (the extreme cases in docs/act-cases.md still stand).
- Tendency persistence is not match wins or measured coaching
  benefit. Cast origin only, not landing spot; 3x3 sectors.
