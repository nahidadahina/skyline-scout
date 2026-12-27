# Interactive Opponent Prep Desk (round 23)

The headline promise — three prep slots per opponent, per map, ranked by
what holds — is now something a judge can do, not just read. Previously
the 311 watchcards lived only in `docs/watchcards.md`/`.json` and the
live demo showed fixed Sentinels/G2/Cloud9 Lotus cards.

**What shipped** (`index.html` first section, `demo/prep-desk.js`,
`demo/demo.css`; static, aggregates only, no backend):

- Opponent × map selectors over all **126 matchups** (48 teams, 10 maps),
  defaulting to Sentinels on Lotus; deep links
  (`?team=Sentinels&map=Lotus#prep-desk`) restore the exact sheet.
- Up to **3 evidence-qualified watchcards** per matchup (311 total;
  evidence bar: train Wilson CI low ≥ 50%, n ≥ 12 — same bar as
  `docs/watchcards.md`, equal-budget validation in `docs/prep-budget.md`:
  66.9% vs 40.0% naive).
- Each card answers five questions: **Watch** (side, ability, cast
  sector), **Evidence** (train n/N, share, Wilson CI low, league-default
  vs differs-from-league vs no-baseline), **VOD check**, **Prep if
  confirmed**, **Limit** (cast origin only — not the landing spot, not
  intent). No counter is recommended before the VOD check confirms
  recurrence.
- **Honest blanks are a feature:** 5 of 126 matchups fill 0 of 3 slots
  and say so ("No qualified watchcards for this matchup… Leaving this
  sheet blank rather than padding it with low-confidence filler"), with
  a one-click "See an abstention example". Partial sheets label withheld
  slots instead of padding them.
- **Copy prep sheet** (plain text for Discord/Notion/coach docs,
  clipboard with fallback), **Print** (print CSS isolates the sheet to
  one page), **Copy deep link**.

**Design/narrative provenance:** GPT reviewer (relay-claimed
gpt-6.3-astra) led the product design ("Interactive Opponent Prep
Desk": payoff strip above, desk as primary experience, tactical
translation over interactivity); Gemini reviewer (relay-claimed
gemini-4-hydrogen) set narrative placement and honest-blank wording.
One Gemini wording ("watchcards that held in validation") was rejected:
cards are train-qualified, and the 66.9% figure is the ranking policy's
validated yield, not a per-card holdout verdict. Implemented and
verified here; 6 new tests (`tests/test_prep_desk.py`), 219 total.

**Not claimed:** no live feed or backend (precomputed static
watchcards), no per-card holdout verdict, no landing spots, no
win-rate prediction, not an "AI coach". This is a product/presentation
lever, not a new predictive signal — the four NO-SHIP results stand.
