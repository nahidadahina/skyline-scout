# Narrative final check — R16 (Gemini review + local audit)

Scope: README.md, DEVPOST_SUBMISSION.md, AI_SHOWCASE.md, index.html hero.
External review: oinkie relay, `gemini-4-carbon`, one call, work-content
summary only (no private info). Relay model identity is the operator's
claim; treat as a second opinion. Two Gemini slips corrected locally
below (61.8% vs 61.1% direction; "107 of 195" phrasing). No other files
changed; Devpost/YouTube untouched.

## Paste-ready: the 3 sentences to front-load (final unified edit)

Put these first in Devpost "What it does" (and mirror sentence 1+3 in the
index hero / README opening). Honest, no new claims, granularity labelled:

> **Skyline Scout audits all 817 GRID series (1,342,453 utility casts)
> to separate durable opponent habits from league defaults — and to flag
> the habits a coach should not prep for. Frozen on training series and
> tested on unseen ones, 282 of 1,260 tendencies collapsed, including
> 158 that had looked strong (≥70% share); the genuinely different
> signals are rare — 7 at callout level, 3 at sector level — while 173
> act-grade habits are default confirmations generic prep already
> covers. That filter pays under a fixed prep budget: with the same 3
> slots per matchup, evidence-aware ranking validated 66.9% of reads
> versus 40.0% for naive frequency (+27.0pp, 95% CI [22.0, 32.0]pp),
> and its 195 slot swaps produced 107 wins against 5 losses on unseen
> series (blind placebo p=0.0001).**

One JetBrains line directly under it (Bonus judges scan for this; it is
currently invisible on the index hero and buried in Devpost "How we
built it"):

> Built with PyCharm, six scoped Junie CLI tasks and one JetBrains Air
> cloud task merged as PR #1; zero dependencies, 184 unit tests.

## 1) First screen, 30 seconds: what a judge retains

Gemini, bluntly: *"data is big (817 / 1.34M casts); many strong habits
collapse (282 / 158); the conclusion is conservative — different signals
are rare (7), the team model only slightly beats league (2.25%). First
impression: a falsification report, not a tool that wins matches."*
Local audit agrees. The hero proves the problem (282 do-not-act) but
never proves the payoff of listening to the tool.

Missing from the first screen, in order of damage:

1. **Decision payoff** — prep budget 66.9% vs 40.0% (+27.0pp) and
   replacement 107 wins / 5 losses / placebo p=0.0001. These are the
   strongest "so what" numbers in the project and they sit at
   index.html ~line 194 (below the fold), README paragraph 4, and the
   tail of one giant Devpost bullet that also contains watchcards.
2. **JetBrains fit** — Junie six tasks + Air PR #1 + 184 tests: absent
   from the hero; AI_SHOWCASE's 30-second evidence table does this well
   but a judge may never open it.
3. **Coach workflow in one glance** — hero is all audit, no "prep these
   3, skip those" moment (watchcards / brief exist, unnamed up top).

## 2) Numbers that clash, confuse, or are buried

**True contradiction — fix before final paste:**
- AI_SHOWCASE.md:79-80 says "**only 4** are different-zone signals
  (team zone 93.1% vs league zone 0.0% of 101 holdout casts)".
  README / Devpost / index all say **3** different-sector, same 101
  casts, and 173+3+14=190 only works with 3. Change 4 → 3.

**Not contradictions, but read as such on first contact:**
- **7 vs 3**: 7 different-callout (268 casts) vs 3 different-sector
  (101 casts) is a granularity change. The hero big-number card says
  "sector grid: only 3" in small print; a skimming judge sees two
  competing headline counts. Label both every time (done in the
  paste-ready sentences above).
- **Two 158s are the same 158** (verified in
  docs/coach-decision-sim.md:21): the ≥70%-share collapsed habits are
  exactly the naive report's 158 wasted prep slots (66.2% precision →
  31 slots / 88.1% with the evidence bar). Current copy never says
  "the same 158", so it looks like a copy-paste error. Say it — it
  turns a suspected error into the through-line of the whole story.
- **+2.25% "lower" log-loss**: plus sign + "lower" fights intuition,
  and 2.251% is small enough that a hero card undersells. Gemini:
  demote from big numbers to methodology. Keep the honest framing
  (adopted external experiment, caveats) where it lives now.
- **61.8% held vs 61.1% league**: team is *higher* by 0.7pp (Gemini
  initially read it backwards — which is itself the finding: judges
  will too). It is supporting evidence, already labelled as such in
  README; keep it out of headline position everywhere.
- **act 190 (sector) vs act 117 (callout)**, watch 267, no-evidence
  521 = untested 521, do-not-act 282 = collapsed 282: two binning
  systems and renamed duplicates. Fine in docs, noise in a hero.
- **Video/test staleness**: public v3, v6 rendered pending upload,
  v6 narration says 149 tests, suite is 184; README still says "v5
  ready", Devpost "Try it" still says v5 pending. Whichever video
  ships, one line somewhere will disagree with it — align README,
  Devpost Try-it, and the queued-edit header in the same paste.

**Buried too deep (promote):** 66.9% vs 40.0%; 107–5 replacement;
placebo p=0.0001; coach-sim 158→31 wasted slots / 66.2%→88.1%;
Junie×6 + Air PR #1; 184 tests; zero dependencies.
**Over-promoted (demote):** +2.25% card; 173 card (merge into the
7-vs-173 rarity sentence); ablation negative results in README's
opening paragraph (good honesty, wrong altitude — move below the
judge path); conditional-deviation caveat bullet in Devpost
What-it-does (methodology, not pitch).

Suggested hero big numbers after swap: **282** do-not-act (158 looked
strong) · **66.9% vs 40.0%** prep validated · **107–5** slot swaps
(placebo p=0.0001) · **7** different-callout signals (173 defaults) ·
**817/817** series, 1,342,453 casts.

## 3) Tagline vs headline consistency

Tagline: "Spot what breaks from league meta — and know when not to
act." Hero repeats it (with a leading question); Twitter title says
something else ("scouting tendencies with evidence, not impressions")
— pick one voice; the tagline is the stronger one.

The tension Gemini flagged is real: the front half promises
meta-breaking finds, the big numbers then prove they are rare
(7 callout / 3 sector vs 173 defaults). That is not a flaw if framed
as rarity ("the genuinely different signals are rare — here they
are"); it reads as self-refutation only while the hero leads with
173 and +2.25%. The back half ("know when not to act") is proven as
a warning (282) but not as a payoff until 66.9% vs 40.0% and 107–5
move up. With the 3 paste-ready sentences in front, tagline and
headline finally make the same claim: rare deviations, expensive
collapses, measurable prep gain.

README note: the opening is one wall paragraph containing the audit,
the feature model, and ablation negatives before the 30-second judge
path. Split it: 3 paste-ready sentences first, judge path second,
everything else below. Devpost note: split the prep-budget /
watchcards / replacement / placebo mega-bullet into two bullets and
move it to position 2, right after do-not-act.

## Gemini raw verdict (condensed, corrected)

- 30s retention: big data + collapses + conservatism; missing decision
  payoff, coach workflow, JetBrains evidence.
- Clashes: 3 vs 4 vs 7; video v3/v5/v6 + 149 vs 184 tests; two 158s;
  "+2.25% lower"; 61.8 vs 61.1 (direction corrected above); act
  190 vs 117. Buried aces: +27pp prep, 107–5 + p=0.0001, 66.2→88.1%.
- Tagline: front half undercut by own numbers unless rarity-framed;
  back half lacks payoff proof on first screen.
- Its draft headlines were adopted with fixes: "will collapse" →
  past-tense holdout result; "winning 107 of 195 replacements" →
  "195 swaps produced 107 wins against 5 losses" (the rest are
  neither); granularity labels added to 7/3.
- Demote from first screen: 61.8 vs 61.1, adopted-experiment framing,
  +2.25% card → methodology; replace with +27pp and 107–5 cards.
