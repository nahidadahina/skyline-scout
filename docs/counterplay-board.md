# Counterplay Board (round 24)

The Prep Desk answers "what should we pay attention to?" The Counterplay
Board adds the missing step — "what do we do with that information?" —
without inventing a strategy engine. Each watchcard becomes four blocks:

- **Observe** — the historical cast-origin tendency with its evidence.
- **Verify** — the VOD check that would make it relevant again.
- **Discuss** — a conditional discussion prompt keyed to distinctiveness
  (opponent-specific signal / no league baseline / league-default zone;
  17 / 70 / 224 of 311 cards). League-default cards explicitly say generic
  prep may already cover them; no-baseline cards say gather information
  first. No destination, timing or map geometry is invented.
- **Abandon the read if** — the invalidation condition, stated up front.

The coach then decides per priority: **Monitor / Prepare contingency /
Pass** (default **Undecided**). Decisions are 100% manual and coach-owned,
not algorithmic recommendations; they persist in the deep link
(`?team=…&map=…&d=mpx#prep-desk`) and **Copy team brief** exports only
active priorities (Passed cards excluded, Undecided marked as such).
Honest-blank matchups get no board — nothing to decide on, nothing padded.

**Honest limits:** cast origin only — no landing coordinates, player
intent or downstream outcomes are inferred. This is not an AI coach and
does not generate auto-strategy; every read must be verified in VOD first
before committing to prep. Product/tactical-presentation lever over
existing aggregates; no new predictive signal, the four NO-SHIP results
stand.

**Provenance:** GPT reviewer (relay-claimed gpt-6.3-astra) led the design
("evidence-backed observations, coach-selected responses"); Gemini
reviewer (relay-claimed gemini-4-hydrogen) set narrative placement
(immediately after Opponent Prep Desk, empirical hook stays first) and
the honest-limits wording. Implemented and verified here; 3 new tests
(`tests/test_counterplay_board.py`), 222 total.
