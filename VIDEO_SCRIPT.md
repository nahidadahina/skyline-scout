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
