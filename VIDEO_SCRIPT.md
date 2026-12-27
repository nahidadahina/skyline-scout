# Demo video v2 script (< 3 minutes, decision-chain cut)

Real-data story: Sentinels on Lotus from official GRID starter data
(14 series, 292 rounds, 5,182 events). Cast positions only (GRID
provides no landing locations); aggregates only per licence.
Narration 282 words at ~145-155 WPM, number sentences slowed.
Rendered dashboard states from the real analysis engine with cursor,
zoom/pan, animated counters, keyword subtitles, 108 BPM synth music.

| Beat | Screen | Narration gist |
|---|---|---|
| Hook | Dashboard, question title | See habits before pistol round? |
| Evidence | Real GRID label, 5,182 events | GRID telemetry -> evidence |
| Filter | Sentinels / Lotus / Defense | 14 real series |
| Tendency 1 | Heatmap + card | poison-cloud Sector B1 119/136, 88%, CI 81-92 |
| Tendency 2 | Tendency bars | razorvine 64% B1, t+2.4s |
| Tendency 3 | Heatmap | toxic-screen B2 145/145 |
| Brief card | Top-3 decisions | Pre-clear B1, expect the wall |
| Honesty | Operator panel | Only 14 engagements: warns, no over-claim |
| Self-scout | Synthetic sample, labelled | Our own tells |
| Switch/import/export | Attack side, CSV, exports | Same engine, strict validation |
| Close | Title | Scout smarter, draft sharper |

Checklist before upload:
- [ ] Public YouTube video, link added to Devpost form
- [ ] Under 3:00 total
- [ ] Real-data licence note visible (cast positions, aggregates)
- [ ] No copyrighted music / third-party logos

## Demo video v3 (144.7s, four-slice + holdout + Junie cut)

`docs/skyline-scout-demo-v3.mp4` — 1920x1080, 24fps, H.264 + AAC.
Narration 348 words over 139.5s of speech = ~150 WPM; keyword
subtitles (2 per beat), animated counters/bars/cursor, visual change
every few seconds, original 108 BPM synth music bed, persistent
"AI-generated narration & visuals" disclosure plus end-card disclosure.

Beats: hook → four GRID slices (Sentinels/Cloud9/G2 Lotus + G2 Ascent,
51 series / 19,912 events) → Ascent shear 146/153 = 95% → poison-cloud
119/136 + toxic-screen 146/146 → holdout method (freeze 10 series) →
poison-cloud 84%→95% holds, boom-bot 76%→25% collapses →
dimensional-drift 57%→0/3 and 71%→0/3 kept visible → cross-team
comparison (pooled baseline, no sample ≠ 0%) → Junie rounds 1-2
(tests 12→16→23) → static demo page (nahidadahina.github.io/skyline-scout,
reachable after GitHub Pages is enabled, not claimed live) → close.
Not uploaded; upload/replace decision is the entrant's.

## Demo video v4 (141.5s, full-corpus + honest-baseline cut)

`docs/skyline-scout-demo-v4.mp4` — 1920x1080, 24fps, H.264 + AAC,
6.8 MB. Narration 342 words over 134.7s of speech = ~152 WPM;
keyword subtitles (2 per beat), animated counters/bars/cursor,
original 108 BPM synth music bed, persistent "AI-generated
narration & visuals" disclosure plus end-card disclosure.
Not uploaded; upload/replace decision is the entrant's.

Beats: hook → full corpus (817/817 series, 1,342,453 casts,
160 teams, 13 maps) → Sentinels poison-cloud 119/136 = 88%
(CI 81-92) → tendency cards / anti-strat evidence bar / Operator
profiler / self-scout → callout calibration 12 of 13 maps,
super-region labels only, mixed sectors unlabelled → freeze
1,260 tendencies across 126 slices → 457 held / 282 collapsed /
521 untested, 61.8% of tested held → league baseline 61.2%
(most habits are league-wide meta, said out loud) → action
grades act 190 / watch 267 / do-not-act 282 / no-evidence 521 →
Junie five rounds (tests 12→16→23→36→43→52) → live demo
nahidadahina.github.io/skyline-scout + offline/CSV/brief → close.
Numbers checked against docs/CORPUS.md, README.md,
DEVPOST_SUBMISSION.md, JETBRAINS_AI.md, docs/callout-calibration.md.
External model (oinkie relay, script only) reviewed the narration;
its fixes applied: "Team Sentinels", CI bounds spoken, "12 of 13
maps", hyphen spoken in the URL.

Narration (verbatim, numbers spelled as spoken):

> Coaches scrub hours of VODs to learn where Sentinel utility lives,
> and when the Operator peeks. Skyline Scout turns telemetry into
> evidence, not impressions. Now it runs on the full GRID starter
> corpus: all eight hundred seventeen of eight hundred seventeen
> valid series, one point three four million utility casts, one
> hundred sixty teams, thirteen maps. The headline habit still
> stands. Team Sentinels cast defensive poison cloud from one
> sector in one hundred nineteen of one hundred thirty-six events:
> eighty-eight percent, ninety-five percent interval, eighty-one
> to ninety-two. Tendency cards quote hits, sample, share, set
> time and round win rate. Anti-strat calls fire only past an
> evidence bar. The Operator profiler tracks timing and angles,
> and self-scout turns the same lens on your own tells. And
> sectors now speak coach. Callout calibration is anchor-verified
> on twelve of the thirteen maps, with super-region labels only
> where a sector is homogeneous. Mixed sectors stay honestly
> unlabelled. Then we froze one thousand two hundred sixty
> tendencies across one hundred twenty-six team-and-map slices,
> and measured them unchanged on unseen series. Four hundred
> fifty-seven held. Two hundred eighty-two collapsed. Five hundred
> twenty-one had no holdout casts. Of the tested tendencies,
> sixty-one point eight percent held. Here is the honest part. A
> league baseline, using other teams' favourite sector, held
> sixty-one point two percent. At sector granularity, most habits
> are league-wide meta, not team secrets. So every tendency earns
> an action grade. Act on one hundred ninety. Watch two hundred
> sixty-seven. Do not act on two hundred eighty-two that
> collapsed. And five hundred twenty-one say: no evidence, no
> guess. JetBrains Junie ran five real rounds on this repo: fixing
> holdout bugs, building cross-team comparison, reviewing the
> corpus and expansion tools, and writing a docs consistency
> checker. Fifty-two tests, all passing. Try it live at
> nahidadahina dot github dot io slash skyline dash scout:
> tendency cards, the full holdout table, collapses included. Or
> run it offline, zero dependencies, import strict CSV, export the
> coach brief. Skyline Scout. Scout smarter. Draft sharper. And
> never plan around a habit that already moved.

## Demo video v5 (121.0s rendered; do-not-act first; supersedes v4 narration)

`docs/skyline-scout-demo-v5.mp4` — 1920x1080, 24fps, H.264 + AAC,
10.3 MB. Narration 289 words over ~117s of speech = ~148 WPM
(BreezeBlue TTS, entrant-chosen voice, tempo-normalised per beat);
keyword subtitle pill per beat, slow zoom, fade transitions,
original 108 BPM synth music bed, persistent "AI-generated
narration & visuals" disclosure, loudness normalised to -16 LUFS.
Not uploaded; upload/replace decision is the entrant's. Script below
is the verbatim narration used.

v4 narration check: no false numbers for its date, but it now
contradicts the rebuilt narrative in three places — it leads with
61.8% vs league before the do-not-act grade, says Junie five rounds /
52 tests (now six CLI rounds + one Air cloud task, 101 tests), and
predates callout-level binning. Do not upload v4 as-is if v5 can be
rendered; v5 script below (~340 words, ~150 WPM, < 3:00). Render
pipeline from v4 was not in the repo; render with the same
slides/cursor/subtitle/music treatment and AI disclosure.

Beats: hook (expensive mistake) → 282 collapsed, 158 looked strong →
full corpus 817/817, 1.34M casts → tendency cards/evidence bar →
callout binning 7 vs 3, stability trade-off stated → league baseline
61.8 vs 61.1 as supporting evidence → action grades → Junie six
rounds + Air PR → live demo → close.

Narration (verbatim, numbers spelled as spoken):

> The expensive scouting mistake is prepping for a habit that already
> moved. Skyline Scout froze one thousand two hundred sixty opponent
> tendencies, then tested them on series it had never seen. Two
> hundred eighty-two collapsed. And one hundred fifty-eight of those
> had looked strong in training, at least seventy percent share:
> exactly what a naive frequency report would build a game plan
> around. We grade those do not act, and keep them out of the brief.
> The audit runs on the full GRID starter corpus: all eight hundred
> seventeen valid series, one point three four million utility casts,
> one hundred sixty teams, thirteen maps. Every tendency card quotes
> hits, sample, share, set time, and a ninety-five percent interval.
> Anti-strat calls fire only past an evidence bar. Then we reran the
> whole audit at callout resolution, nearest real callout instead of
> a coarse sector grid. Finer bins found seven team-specific act
> signals, against three at sector level, on two hundred sixty-eight
> holdout casts. But stability dropped, and we say so: forty-one
> percent held, against a thirty-eight point nine league baseline.
> Callout bins sharpen where a habit differs. Sector bins judge
> whether it survives. At sector level, sixty-one point eight percent
> held, against sixty-one point one for the league baseline. Most
> habits are league meta. That is supporting evidence, not the
> pitch. So every tendency earns a grade. Act. Watch. Do not act. Or
> no evidence, no guess. JetBrains Junie ran six real rounds on this
> repo, plus one Air cloud task merged as a pull request. One
> hundred one tests, all passing. Try it live at nahidadahina dot
> github dot io slash skyline dash scout. Skyline Scout. Scout
> smarter. Draft sharper. And never plan around a habit that already
> moved.

## Demo video v6 (136.7s rendered; decision-sim first; supersedes v5 narration)

`docs/skyline-scout-demo-v6.mp4` — 1920x1080, 24fps, H.264 + AAC,
13.7 MB. Narration 328 words (BreezeBlue TTS, entrant-chosen voice
`voc_rn489h83rcvs`, tempo-normalised per beat to ~148 WPM);
keyword subtitle pill per beat, slow zoom, fade transitions,
original 108 BPM synth music bed, persistent "AI-generated
narration & visuals" disclosure, loudness normalised to -16 LUFS
(measured -15.95). Not uploaded; upload/replace decision is the
entrant's. Script below is the verbatim narration used.

New evidence vs v5: coach decision simulation (wasted prep slots
158 -> 31, precision 66.2% -> 88.1%, docs/coach-decision-sim.md),
per-map prep briefs + stability-vs-sample audit (36% held thin
sample vs 84% at n>=30, docs/prep-briefs.md), feature model
+2.251% log-loss vs league conditional with team-only still ahead
(docs/feature-model.md), 149 tests. Retained: 282 collapsed,
817/817 series / 1.34M casts, callout 7 vs 3, Junie six rounds +
Air PR #1. Cast positions (not landing spots) and aggregates-only
stated on screen and in narration; decision sim framed as a
replayed audit, not live coach feedback. External model (oinkie
relay, script only) reviewed the narration; its fixes applied:
domain named in beat 1, "held-out series", callout beat reordered,
grade beat opener. URL kept spoken (judges may only listen).

Beats: decision sim 158->31 → 282 collapsed / 1,260 frozen →
full corpus + cast/aggregate honesty → per-map prep briefs →
stability audit → callout 7 vs 3 → feature model honest caveat →
four grades → Junie six + Air PR #1 / 149 tests → live demo → close.

Narration (verbatim, numbers spelled as spoken):

> A naive scouting report preps every opponent utility habit above
> seventy percent. Replaying that rule on past habits wasted one
> hundred fifty-eight prep slots on tendencies that collapsed.
> Skyline Scout's evidence bar cuts that waste to thirty-one, and
> precision rises from sixty-six point two to eighty-eight point
> one percent. Our audit froze one thousand two hundred sixty
> tendencies, then checked them on held-out series. Two hundred
> eighty-two collapsed, so we flag those as do not act and keep
> them out of the brief. It runs on the full GRID starter corpus:
> all eight hundred seventeen valid series, one point three four
> million utility casts, one hundred sixty teams, thirteen maps.
> Cast positions only, not landing spots; aggregates only, per
> licence. Every map gets a prep brief: what to prep first, and
> what not to prep despite a strong-looking history. Each card
> quotes hits, sample, share, set time, and a ninety-five percent
> interval. Why the bar works: stability rises with sample.
> Thin-sample tendencies held only thirty-six percent of the time;
> with thirty or more casts, eighty-four percent held. Small
> samples mostly evaporate. When we map utility to the nearest
> real callout instead of a coarse sector grid, finer bins surface
> seven team-specific act signals versus three at sector level.
> Stability dropped, and we say so on the card. A feature model
> adds context: conditioning on team and situation beats the
> league-only baseline by two point two five percent in log loss.
> Honestly, a team-only model still edges out our hierarchical
> one, so we report both. In the end, every tendency earns one of
> four grades. Act. Watch. Do not act. Or no evidence, no guess.
> JetBrains Junie ran six real rounds on this repo, plus one Air
> cloud task merged as pull request number one. One hundred
> forty-nine tests, all passing. Try it live at nahidadahina dot
> github dot io slash skyline dash scout. Skyline Scout. Scout
> smarter. Draft sharper. And never plan around a habit that
> already moved.

## Demo video v7 (142.7s rendered; placebo + replacement cut)

`docs/skyline-scout-demo-v7.mp4` — 1920x1080, 24fps, H.264 + AAC,
4.1 MB. Narration 349 words (BreezeBlue TTS, entrant-chosen voice
`voc_rn489h83rcvs`, tempo-normalised 1.08x), keyword subtitle pill
per beat, fade transitions, synth music bed, persistent
"AI-generated narration & visuals" disclosure, loudness normalised
-16 LUFS. Not uploaded; upload/replace decision is the entrant's.
GPT-led narration (gpt-6.3-astra via relay, numbers verified against
repo; audit in docs/presentation-audit-r16.md). On-screen pills carry
digits (282 / 66.9 vs 40.0 / 107–5 / p=0.0001 / 184). Render
preferred over uploading v6.

Narration (verbatim, numbers spelled as spoken):

> In VALORANT, one expensive scouting mistake is prepping for a habit
> that already moved. If you only have three prep slots for an
> opponent on a map, which reads deserve them?
>
> Skyline Scout gives each read one of four grades: act, watch, do
> not act, or no evidence.
>
> We analyzed all eight hundred seventeen series in the GRID starter
> corpus. That's one million three hundred forty-two thousand four
> hundred fifty-three utility casts across one hundred sixty teams
> and thirteen maps. We report aggregates only. Positions show where
> players cast utility, not where it landed.
>
> We froze one thousand two hundred sixty tendencies across one
> hundred twenty-six opponent and map pairings, then tested them on
> unseen series. Four hundred fifty-seven held. Five hundred
> twenty-one went untested. Two hundred eighty-two collapsed, earning
> a do not act grade. Of those, one hundred fifty-eight had looked
> strong in training.
>
> With three prep slots per matchup, picking by frequency alone gave
> us a validated yield of forty point zero percent. Factoring in
> evidence raised that to sixty-six point nine percent.
>
> We swapped out one hundred ninety-five of three hundred
> seventy-eight prep slots. On unseen series, the replacement read
> held while the original failed one hundred seven times. The reverse
> happened just five times. Those are scouting comparisons from a
> retrospective audit, not match wins or coach feedback.
>
> Could random grades do that? We ran a blind placebo test, shuffling
> verdicts within each matchup ten thousand times. Our net gain was
> one hundred two held reads. The placebo averaged plus zero point
> zero seven. P equals zero point zero zero zero one. A stricter
> opponent swap test was inconclusive by construction.
>
> We also rejected ranking opponent-specific reads first. They held
> fifty percent of the time, compared with ninety point eight percent
> for league defaults.
>
> We built Skyline Scout in PyCharm with six scoped Junie CLI tasks
> and one JetBrains Air cloud task merged as pull request number one.
> All one hundred eighty-four unit tests pass, with zero dependencies.
>
> Try it at nahidadahina dot github dot io slash skyline dash scout.
>
> Every number carries its sample size, its baseline, and its caveat, so a coach can challenge the read before spending scarce preparation time on it. Prep for habits that hold.

## Demo video v8 (141.5s rendered; payoff-first + product-demo cut)

`docs/skyline-scout-demo-v8.mp4` — 1920x1080, 24fps, H.264 + AAC,
4.2 MB. Narration 319 words (BreezeBlue TTS, entrant-chosen voice
`voc_rn489h83rcvs`, tempo-normalised; opening beat 12.3s with the
66.9% vs 40.0% payoff spoken inside the first ~9 seconds and the
retrospective-audit qualifier in the same beat), keyword subtitle
pill per beat carrying digits + qualifiers, dashboard/heatmap
product visuals in the opening and demo beats, fade transitions,
synth music bed, persistent "AI-generated narration & visuals"
disclosure, loudness normalised -16 LUFS. Not uploaded;
upload/replace decision is the entrant's. Render preferred over v7.

Round-18 changes (GPT `gpt-6.3-astra` CRITICAL-qualifier review +
Gemini `gemini-4-carbon` narrative review via oinkie relay, work
content only; numbers verified against repo): payoff moved to the
opening beat with "retrospective audit, not a win-rate promise"
adjacent; new product-demo beat (select opponent/map, three graded
prep slots, tendency card fields, collapsed habits excluded from
exported coach brief); replacement wording "did not hold" (not
"failed", which conflates collapsed/untested); 158 given its >=70%
threshold; specificity-rejection beat moved before the placebo
capstone; placebo stricter-test limitation disclosed beside the
p-value in narration and pill. H1 synced everywhere: "Three prep
slots per opponent, per map — ranked by what holds."

Narration (verbatim, numbers spelled as spoken):

> Three prep slots per map. Frequency alone: forty percent survive
> unseen series. Evidence ranking: sixty-six point nine percent.
> Skyline Scout is a retrospective audit, not a win-rate promise.
>
> Select an opponent and map. Skyline Scout fills three prep slots,
> each with one of four grades: act, watch, do not act, or no
> evidence. Each tendency card pairs hits, sample, share and cast
> timing with a ninety-five percent interval. Collapsed habits stay
> out of the exported coach brief.
>
> It runs on all eight hundred seventeen GRID starter series: one
> point three four million utility casts, one hundred sixty teams,
> thirteen maps. Aggregates only. Positions show where utility was
> cast, not where it landed.
>
> We froze one thousand two hundred sixty tendencies across one
> hundred twenty-six opponent and map pairings, then tested them on
> unseen series. Four hundred fifty-seven held. Five hundred
> twenty-one went untested. Two hundred eighty-two collapsed,
> including one hundred fifty-eight with training shares of at least
> seventy percent.
>
> Evidence ranking swapped one hundred ninety-five of three hundred
> seventy-eight slots. The replacement held while the original did
> not hold one hundred seven times; the reverse happened five
> times. Scouting comparisons, not match wins or coach feedback.
>
> We also rejected ranking opponent-specific reads first. In this
> retrospective audit, they held fifty percent of the time, versus
> ninety point eight percent for league defaults.
>
> Shuffle the verdicts within each matchup ten thousand times, and
> the observed gain of one hundred two held reads almost never
> appears: placebo mean plus zero point zero seven, p equals zero
> point zero zero zero one. A stricter opponent-swap test was
> inconclusive by construction, disclosed beside the p-value.
>
> Built in JetBrains PyCharm with six scoped Junie CLI tasks and one
> JetBrains Air cloud task merged as pull request number one. One
> hundred eighty-four unit tests pass, zero dependencies.
>
> Try it at nahidadahina dot github dot io slash skyline dash
> scout. Every number carries its sample size, its baseline, and its caveat, so a coach can challenge the read before spending scarce preparation time on it. Prep for habits that hold.

## Demo video v9 script (round 33, script only — not rendered, not uploaded)

GPT gate (gpt-6.3-astra via relay, work content only): 350-390 narration
words, hard cap 3:00; must-include hero, Prep Desk, Counterplay, Planner,
Blind Challenge, callout/round evidence, Operator economy, self-scout,
aim, simulated panel, Junie 6 + Air PR #1/PR #2; quantitative beats
66.9 vs 40.0 fixed-budget, 282, 107-5, placebo p=0.0001, 61.8 vs 61.1,
aim -16.45% log-loss. Forbidden: VOD-link claims, landing prediction,
real-coach claims, guaranteed wins. Evidence cross-ref:
[docs/evidence-index.md](docs/evidence-index.md) E3/E7-E15/E19/E21.
Uploaded video remains v8-pro2 (youtu.be/sUrdp_GPAf0); replacing it is
the entrant's decision. Narration 366 words (~2:30-2:45 at
145-155 WPM plus transitions; timed read required before render).

| Beat | Screen | Evidence |
|---|---|---|
| Payoff + caveat | Hero, 66.9 vs 40.0 | E3 |
| Corpus + freeze | 817 series, 282 collapsed, 61.8 vs 61.1 | E1/E2 |
| Prep Desk + callout | 126 matchups, 311 cards, round ref | E7/E11 |
| Counterplay + Planner | Board prompts, minutes, displaced | E8/E9 |
| Blind Challenge | Spend slot, reveal | E10 |
| Aim/Operator/self-scout/simulated | Aim sector, economy, panel disclosure | E12-E15 |
| Swaps + placebo | 107-5, p=0.0001 | E4/E5 |
| JetBrains + index/CI + CTA | Junie/Air, evidence index, demo URL | E19/E21/E22 |

Narration (verbatim):

> Three prep slots per opponent, per map, ranked by what holds. With the same fixed budget, evidence ranking validated sixty six point nine percent of reads, versus forty percent for naive frequency. This is a retrospective audit, not a win rate promise.
> 
> Skyline Scout runs on eight hundred seventeen GRID series and one point three four million utility casts. Positions show where utility was cast, not where it landed. We froze one thousand two hundred sixty tendencies, tested them on unseen series, and found two hundred eighty two collapsed habits to not act on, including one hundred fifty eight that had looked strong in training. Held reads were sixty one point eight percent, against a sixty one point one percent league baseline, so most habits are league meta, and we say so.
> 
> Open the Prep Desk: one hundred twenty six matchups, three hundred eleven watchcards, five honest blanks. Each card names its nearest callout, evidence, and representative round reference, not a VOD link. The Counterplay Board turns cards into observe, verify, discuss, or abandon prompts, with manual coach decisions. The Planner allocates fifteen to sixty analyst minutes and lists displaced tasks instead of hiding trade offs.
> 
> Try the Blind Prep Challenge: spend a slot on training evidence alone, then see whether it held. It is curated and honor system, a calibration drill, not coach validation. Aim projection improves target sector prediction, with sixteen point four five percent lower log loss, but it is not a landing spot. Operator economy and self scout views add context, while an AI simulated coach panel, explicitly not real coach feedback, told us to prioritise callouts and evidence.
> 
> Evidence ranking swapped one hundred ninety five slots, producing one hundred seven wins against five losses in scouting comparisons, and a blind placebo gave p equals zero point zero zero zero one. Built with PyCharm, six Junie tasks, and two JetBrains Air tasks merged as pull requests one and two, with zero dependencies and an evidence index and CI checking every headline claim. Every number carries its sample size, its baseline, and its caveat, so a coach can challenge the read before spending scarce preparation time on it. Prep for habits that hold.
