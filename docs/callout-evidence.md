# Callout naming + round evidence references (round 29)

Fix for the AI-simulated coach panel's unanimous top issue
(docs/simulated-coach-review.md): 3x3 sectors are not playable
callouts, and watchcards carried no round-level evidence to verify.

## What shipped

- **Main view names callouts.** Every one of the 311 Prep Desk
  watchcards now leads with its modal nearest-anchor callout
  (e.g. "cast from nearest B Main (Sector B2)"), with the callout
  train count/share beside the sector evidence. Callout names and
  anchor positions are the public valorant-api.com callouts
  (docs/callout-anchors.json); GRID supplies cast positions, not
  callout names, so assignment is a nearest-anchor approximation —
  cast origin only, never a landing spot.
- **Neutral schematic, no map image.** The Prep Desk renders an
  original schematic layout from public anchor positions with the
  matchup's watchcard callouts numbered. It is explicitly not a map
  image and not to scale; no copyrighted minimap artwork is used.
- **Representative + counterexample round references.** Each card
  carries a representative train round (modal-callout cast closest
  to the median round-relative cast time) and, where one exists, a
  counterexample (modal other-callout cast, same deterministic
  rule): series, round, round-relative timestamp (event UTC when
  freezetime timing is absent). **These are evidence references,
  not VOD links** — no VOD URL exists in the source data and none
  is fabricated.

## Gate and census (GPT-set, predeclared)

Gate: 311/311 cards with canonical callout + representative round,
counterexample per card, train-only inputs, zero fabricated
references/links, honest schematic/VOD labelling.

Census over the 461 train series behind the 126 slices:
**311/311 callout, 311/311 representative, 255/311 counterexample.**
The remaining 56 cards have no counterexample in train data (every
train cast of that ability fell nearest the modal callout); they
ship an explicit null with reason rather than an invented round —
the one gate item revised after census, disclosed here. Callout
train sample reconciles exactly with the sector card sample on all
311 cards. Median modal-callout share is 70.6% of the card's train
casts (min 26.2%): a sector habit can split across callouts, and
the split is shown (top-3 distribution in the manifest), not hidden.

## Method

`tools/callout_evidence.py` re-scans only each slice's train series
(first ceil(2n/3) chronological, same freeze as the corpus) in the
local GRID starter clone; holdout series never contribute. Output
`docs/callout-evidence.json` carries aggregate callout counts plus
minimal round-reference metadata only — no raw GRID data in repo.
Gemini narrative audit: banned phrasings include "official
minimap", "watch clip", "coach-verified", "exact callout"; UI uses
"nearest <callout>" throughout. This does not close the
no-real-coach-feedback gap and is not coach validation.
