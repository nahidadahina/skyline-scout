# AI-simulated coach review panel

> **AI-simulated, not real coach feedback.** Four AI models role-played VALORANT coach/analyst personas from a written product summary only. No real coach, analyst, IGL, team or player was consulted; these are not testimonials and not user validation. They are published as a structured self-critique: where would a coach-shaped reviewer use this, and where would they refuse?

Date: 2026-12-27. Models (relay-claimed identity): gpt-6.3-astra, gpt-6.2-sol, gemini-4-hydrogen, gemini-4-neon. Raw structured output: `docs/simulated-coach-review.json`.

## Consensus

- Trust scores: 6, 6, 5.5, 6 / 10 — triage trust, not match-call trust.
- **Would use for:** deciding what to watch first in VOD, capping prep at three reads, making displaced prep tasks visible.
- **Would not use for:** calling counters or veto from cast-origin 3×3 sectors, predicting landing spots, briefing players without VOD verification.
- **Top fix before a real match (all four):** official minimap callouts in the main view plus timestamped VOD evidence links per watchcard (representative cast + counterexample).
- Blind Prep Challenge read as a calibration drill / demo, not proof analysts improve.

## AI-simulated VALORANT opponent preparation analyst — gpt-6.3-astra (AI-simulated)

Trust: **6/10**

> "I would use Skyline Scout to decide what to watch first, but the 61.8% hold rate against a 61.1% league baseline gives me little reason to trust an individual read without checking the footage." — AI-simulated, not a real coach quote.

- **Would use for:** Shortlisting opponent tendencies for VOD review, prioritizing limited analyst time across candidate maps, and documenting which reads warrant discussion with the IGL.
- **Would not use for:** Calling anti-strats directly from cast origins, predicting utility landing locations, making veto decisions, or treating historical tendencies as confirmed next-match behavior.
- **Prep Desk:** Three evidence-qualified watchcards per matchup is a sensible constraint, and the five blank matchups are preferable to manufacturing weak reads. The 3x3 sectors and missing landing data mean I still need VOD confirmation before translating a card into a positioning adjustment or utility response.
- **Planner:** The fixed-budget result of 66.9% versus 40% is the strongest argument for using this tool, especially because displaced tasks make the opportunity cost visible. I would want sensitivity tests across different task durations and stronger allocation baselines before trusting the five-minute blocks to reflect actual analyst workload.
- **Blind Challenge:** Matching same-ability pairs on training evidence makes this a useful exercise in distinguishing convincing historical patterns from durable ones. Three curated, honor-system rounds are a demonstration of the problem, not evidence that analysts improve their judgment by using the product.
- **Top fix:** Add round-level evidence links with match identifiers, timestamps, side, round context, and recognizable map callouts so an analyst can quickly verify representative casts and counterexamples in VOD before promoting a watchcard to Discuss.

## simulated head coach — gpt-6.2-sol (AI-simulated)

Trust: **6/10**

> "I'd use Skyline Scout to decide which clips to pull, not what counter to call." — AI-simulated, not a real coach quote.

- **Would use for:** Prioritizing opponent VOD review and giving the team a short list of utility tendencies to verify before a match.
- **Would not use for:** Calling a veto, scripting a counter off a cast-origin sector alone, or assuming an untested tendency will hold.
- **Prep Desk:** Three watchcards per matchup is a usable cap, and I would rather see an honest blank than fill the briefing with a weak read. I'd keep cards in Observe until VOD confirms where the utility lands and what the opponent does next; a 3×3 cast-origin sector is not a playable callout.
- **Planner:** I'd use the displaced-task list to decide whether verifying another map tendency is worth cutting into our own setup review. The fixed-budget result of 66.9% versus 40% naive makes the ranking worth testing, but five-minute blocks are planning estimates, not measured review times or veto advice.
- **Blind Challenge:** The same-ability pairs are a useful drill for asking what separates a tendency that held from one that collapsed. Three curated, honor-system rounds are a demo, not an independent test of whether a coach can make better reads.
- **Top fix:** Put a timestamped VOD link to a representative cast on each watchcard, when footage is available, so staff can verify the landing, timing, and follow-up before briefing players.

## Simulated IGL — gemini-4-hydrogen (AI-simulated)

Trust: **5.5/10**

> "As an AI-simulated IGL, I would treat Skyline Scout as a disciplined filter for what to verify in VODs rather than a standalone source for match-day calls." — AI-simulated, not a real coach quote.

- **Would use for:** Quick pre-match tendency triage to separate statistically backed opponent habits (Wilson CI low>=50%, n>=12) from noise, and organizing Observe/Verify/Discuss/Abandon checkpoints before VOD review.
- **Would not use for:** Building exact mid-round counter-strats or anti-executes, because cast-origin-only data without landing spots, frame replay, or official minimap callouts cannot show what the utility actually hit or denied.
- **Prep Desk:** Capping matchups at 3 evidence-qualified watchcards with 5 honest blanks is a practical guardrail against over-prepping on thin samples, and the manual Counterplay Board keeps decision-making with the staff. However, reading a 3x3 sector grid instead of official minimap callouts slows down an IGL trying to translate habits into live comms.
- **Planner:** Allocating 15-60 minutes in 5-minute blocks while explicitly listing displaced tasks forces realistic prep trade-offs rather than endless VOD scrubbing. While the fixed-budget 66.9% vs naive 40% lift is promising for triage, 5-minute blocks are still a rough planning assumption and do not account for map veto dynamics or opponent adaptation.
- **Blind Challenge:** Matching held-vs-collapsed pairs on train data is a useful exercise for training an IGL not to overfit to noisy early tendencies. Because it is only 3 curated rounds on an honor-system blind, it works better as a calibration drill than as proof of match-day readiness.
- **Top fix:** Replace 3x3 sectors in the main view with official minimap callouts and link each watchcard to utility landing positions or timestamped VOD frames.

## simulated performance analyst — gemini-4-neon (AI-simulated)

Trust: **6/10**

> "AI-simulated review: Skyline Scout shows solid statistical restraint and useful triage mechanics, but cast-origin-only data, a 3x3 grid, and a narrow 61.8% vs 61.1% overall hold rate over league baseline keep it firmly in pre-VOD screening territory." — AI-simulated, not a real coach quote.

- **Would use for:** Quick first-pass triage on tight turnarounds to surface high-frequency utility cast origins worth flagging for manual VOD verification, and to communicate prep opportunity costs via displaced tasks.
- **Would not use for:** Finalizing anti-strat gameplans, diagnosing site hits or lineups (since landing positions are missing), or briefing players directly from the 3x3 sector view without translating into official callouts and verified replay clips.
- **Prep Desk:** The Wilson CI filter (low >= 50%, n >= 12), five honest blanks, and manual Observe/Verify/Discuss/Abandon workflow show disciplined statistical hygiene that avoids overclaiming on thin samples. However, presenting tendencies on a 3x3 sector grid with cast origin only—and no landing data or frame replay—means every watchcard still requires heavy manual VOD verification before it can inform a match plan.
- **Planner:** Explicitly listing displaced tasks is practical for making time trade-offs transparent when deciding where to spend 15 to 60 minutes of prep. Still, uniform 5-minute blocks ignore how much longer it takes to verify conditional mid-round setups than early-round casts, and allocating strictly from utility watchcards leaves out critical non-utility prep like economy and macro defaults.
- **Blind Challenge:** Pairing same-ability held and collapsed tendencies matched on training data is a smart design for demonstrating why evidence filtering beats naive selection. Because it is limited to three curated, honor-system rounds, it functions as a controlled proof-of-concept rather than proof of lift in live scouting workflows.
- **Top fix:** Replace the 3x3 sector grid in the main view with official minimap callouts and pair each watchcard with direct round/timestamp VOD links (and utility landing locations if available) so analysts can verify impact instead of guessing from cast origin alone.

## What this does not do

It does not close the no-coach-feedback gap. A simulated panel cannot validate usability, comms fit, or match-day value; only a real coach/analyst session can. Scores above are model opinions, not measurements.
