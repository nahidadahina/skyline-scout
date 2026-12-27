# Presentation-debt audit — round 16 (GPT-led)

Lead auditor: external GPT reviewer via oinkie relay, model
`gpt-6.3-astra` (strongest listed; only project content sent).
Three calls: (1) full audit — relay truncated the reply mid-table at
rank 13, so (2) narration script and (3) final-copy checklist were
re-requested as short standalone calls. Muse verified every number
against the repo (grep + full test run) before adopting; corrections
are recorded in §4. No other files were changed by this round;
Devpost/YouTube untouched; final copy still lands in ONE unified
edit by the entrant.

## 0. Executive verdict (GPT, adopted)

> The biggest submission risk is that the public presentation
> substantially undersells the finished project. The evidence has
> progressed beyond the story told by the public video, and
> inconsistent version references and test counts could undermine
> confidence in an otherwise unusually rigorous entry.
>
> Strongest narrative: **Skyline Scout identifies which apparently
> convincing scouting reads should not consume scarce preparation
> time — and demonstrates the value of that distinction on unseen
> series.** Lead with the expensive mistake, prove the decision
> value, demonstrate the falsification test, then establish
> technical credibility.

## 1. Presentation-debt cleanup, ranked by judge impact (GPT)

Severity: 🔴 credibility risk (could read as misleading/inconsistent),
🟠 material debt (undersells), 🟡 editorial.

| # | Sev | Where | Problem → exact fix | Destination |
|---|---|---|---|---|
| 1 | 🔴 | Public YouTube v3 + Devpost video link | Judges see an older project without the strongest decision evidence, current framing, or complete JetBrains contribution → produce/upload v7 (§2 script), verify playback, swap Devpost URL to published v7. Do not promote v6 as final cut. | Video + unified edit |
| 2 | 🔴 | Devpost, README, video opening | Leading with raw tendency accuracy (61.8% vs 61.1%) obscures the contribution → lead: "282 scouting tendencies collapsed on unseen series. 158 had looked strong in training. Skyline Scout identifies which reads should not consume a prep slot." Follow immediately with fixed-budget results. | Repo + video + unified edit |
| 3 | 🔴 | Decision-sim / backtest copy | Retrospective validation could be mistaken for coach feedback, prospective deployment, or improved match outcomes → "These are retrospective audits on unseen series, not coach feedback or evidence of improved match outcomes." Keep adjacent to decision-value claims. | Repo + video + unified edit |
| 4 | 🔴 | Map visuals, replay, demo copy | Cast locations could be mistaken for landing spots; aggregate replay for an actual round → "Positions represent utility casts, not landing spots; GRID provides no landing locations. The replay is aggregate-derived, not a real round." | Repo + video + unified edit |
| 5 | 🔴 | README + DEVPOST references to VIDEO_SCRIPT.md | Both reference a v7 script that does not yet exist in that file — directly checkable inconsistency → insert approved v7 narration (§2) into VIDEO_SCRIPT.md before retaining references; verify links resolve. | Repo |
| 6 | 🔴 | v6 narration (149 tests); JETBRAINS_AI (was 170) | Conflicting test counts vs actual 184 → "184 unit tests, all passing" everywhere; re-record narration rather than overlay-only correction. | Repo + video |
| 7 | 🟠 | Video v3/v6, evidence summary | Neither cut carries fixed-budget + replacement + placebo → evidence sequence: 66.9% vs 40.0% validated yield → 107 wins vs 5 losses → placebo p=0.0001, with stricter-test limitation stated. | Video + repo + unified edit |
| 8 | 🔴 | Placebo claims | Within-matchup placebo could be over-read as broader proof → "10,000 within-matchup holdout-verdict shuffles: observed gain +102 held selections, placebo mean +0.07, maximum +32, p=0.0001. A stricter opponent-swap test was inconclusive by construction." | Repo + video + unified edit |
| 9 | 🔴 | Ranking explanation | Calling opponent-specificity the winning mechanism contradicts the rejected experiment → "We tested and rejected specificity-first ranking: opponent-specific reads held 50% of the time versus 90.8% for league-default reads." Call the shipped approach evidence-aware ranking. | Repo + unified edit |
| 10 | 🟠 | JetBrains contribution, public v3 | Earlier presentation understates completed workflow → "Built in PyCharm with six scoped Junie CLI tasks and one JetBrains Air cloud task, delivered through merged PR #1." Do not imply all tasks were cloud tasks. | Repo + video + unified edit |
| 11 | 🟠 | README:123 "v5 ready" | Obsolete → before publication "Public demo: v3. Latest local render: v6."; after v7, "Watch the final demo (v7): [link]." | Repo |
| 12 | 🟠 | DEVPOST:227 "v5 pending" | Exposes unfinished production status → remove production-status language from final submission; "Watch the demo" linked to published v7. | Unified edit |
| 13 | 🟡 | AI_SHOWCASE:68 "v5 cut" | Refers to superseded cut → update to final cut. (GPT reply truncated here; ranks 14+ not received — see §4.) | Repo |

## 2. Video v7 narration script (GPT verbatim, verified)

349 words ≈ 144s at 145 WPM (≤150s budget). Includes all required
beats: 282 do-not-act, placebo p=0.0001, replacement 107 vs 5,
prep 66.9 vs 40.0, 184 tests, Junie six + Air PR #1, cast-not-landing,
not-coach-feedback. Numbers spelled as spoken.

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
> Prep for habits that hold.

Render notes (Muse): on-screen pills should carry the digits
(282 / 66.9 vs 40.0 / 107–5 / p=0.0001 / 184) since spoken numbers
are hard to retain; keep the AI-narration disclosure from v6.

## 3. Final-copy verification checklist (GPT, sign-corrected §4)

| Check | Required final copy / verification |
|---|---|
| Cross-artifact consistency | Reconcile every figure below wherever cited across Devpost, README, AI_SHOWCASE, JETBRAINS_AI, VIDEO_SCRIPT, final video. |
| Lead: decision value | Lead with K=3 prep-budget result, then wasted-slot reduction and replacement outcomes; position as evidence-based scouting prioritization. |
| Prep budget | K=3: 66.9% vs 40.0% (+27.0pp, CI [22.0, 32.0]pp). Preserve reported delta; do not recompute from rounded percentages (66.9−40.0=26.9). |
| Decision simulation | Naive 158 wasted slots, 66.2% precision; evidence bar 31, 88.1%. Label immediately: retrospective audit, not coach feedback. |
| Replacement | 195/378 swaps; 107 wins, 5 losses; 78/126 improve, 4 worsen. Specificity-first rejected: 50% vs 90.8%. |
| Placebo | 10,000 shuffles; +102 vs mean +0.07; p=0.0001. Disclose inconclusive opponent-swap alongside. |
| Dataset | 817/817 series; 1,342,453 casts; 160 teams; 13 maps. |
| Evidence breakdown | 1,260 tendencies; 126 slices; 457 held; 282 collapsed/do-not-act (158 looked strong); 521 untested. |
| Grades | Act 190; watch 267; do-not-act 282; no-evidence 521. Keep grades distinct from validation outcomes. |
| Supporting only | 61.8% held vs 61.1% league baseline — never the headline. |
| Feature model | 2.251% **lower** relative log-loss, CI [1.984, 2.535]; disclose team-only still ahead, adjacent. |
| Granularity | Callout 7 vs sector 3; stability trade-off stays beside the comparison. |
| Data limitations | Cast positions not landing spots; aggregates only; replay aggregate-derived, not a real round — adjacent to visuals/claims. |
| JetBrains | Junie six CLI tasks + one Air cloud task, PR #1. |
| Tests | 184 everywhere; remove stale 149-test narration (v6). |
| Devpost form | Air = Yes. Live demo: https://nahidadahina.github.io/skyline-scout |
| Video swap | Upload final v7; replace public v3 URL; do not upload v4/v5. Verify playback, narration, captions, figures. |
| Publish gate | One unified Devpost edit; verify rendered copy, caveat placement, demo link, v7 embed. |

## 4. Muse verification & adoption record

Numbers checked against repo (grep) and a live test run — all match:

- 184 tests: `python3 -m unittest discover -s tests` → Ran 184, OK.
  README:368, DEVPOST:105, AI_SHOWCASE:113, JETBRAINS_AI:69 all say 184.
- 282 do-not-act / 457 / 521 / 1,260 / 126 / grades 190-267-282-521:
  README:9,213; DEVPOST:9-11,49,152-157. ✔
- Placebo p=0.0001, +102 vs +0.07, p99 +21, max +32, 10,000 shuffles:
  docs/blind-placebo.md:18-22; README:53; DEVPOST:91. ✔
- Replacement 107 wins / 5 losses / 83 ties, 195/378 swaps, 78/126
  improve, 4 worsen, 50% vs 90.8%: docs/replacement-audit.md:10-16,24-27;
  README:51. ✔ (GPT script omits the 83 ties — acceptable narration
  compression; keep ties in written copy.)
- Prep budget 66.9 vs 40.0, +27.0pp, CI [22.0,32.0]:
  docs/prep-budget.md:8,17; README:44. ✔
- Junie six + Air PR #1: README:54-55,336-343; DEVPOST:12-13,188. ✔
- Cast-not-landing / not-coach-feedback caveats present in README:35,153,
  docs/prep-budget.md:3,27, docs/replacement-audit.md:6,42,
  docs/blind-placebo.md:29. ✔
- Script word count independently counted: 349 words ≈144s @145WPM. ✔

Corrections to GPT (adopted with changes):

1. **Stale points 11–13 + JETBRAINS 170 already fixed** by parallel
   rounds before this audit ran: README:123 now says v6 (136.7s) ready
   + v7 script reference; DEVPOST:224 now v6 pending upload;
   AI_SHOWCASE:68 now v6 cut; JETBRAINS_AI:69 now 184 tests. GPT
   audited them as handed over; no action remains on those four lines.
2. **Rank 5 is real and still open**: README:123 and DEVPOST header
   reference a v7 script in VIDEO_SCRIPT.md, but that file ends at v6
   (no v7 section). This audit supplies the script (§2) but per task
   scope did not edit VIDEO_SCRIPT.md — inserting it there (or dropping
   the references) is the one remaining repo fix, and should happen
   before the unified edit so judges never hit the dangling reference.
3. **v6 fallback**: GPT said "do not use stale v6" absolutely. If v7
   cannot be rendered/uploaded in time, uploading v6 (136.7s, only
   flaw = says 149 tests, predates placebo/replacement) still beats
   leaving public v3, per DEVPOST header guidance. v7 > v6 > v3;
   never v4/v5.
4. **Feature-model sign**: GPT checklist wrote "+2.251% log-loss";
   repo value is 2.251% *lower* relative log-loss (README:20-23).
   Fixed in §3.
5. **Script wording**: "net gain was one hundred two" → repo term is
   observed held-count gain +102 (docs/blind-placebo.md:18). Meaning
   identical; prefer "observed gain" if re-recording allows a tweak.
   Script also omits decision-sim 158→31 — deliberate and endorsed:
   158 already appears as collapsed-but-looked-strong, and reusing it
   for wasted slots would confuse listeners. Written copy keeps both,
   labelled.
6. **Truncation**: GPT call 1 was cut at rank 13 by the relay; ranks
   14+ (likely editorial: captions, thumbnail, tagline) were not
   received and were not re-requested — top-13 covers all credibility
   items. Script and checklist came from complete follow-up calls.
