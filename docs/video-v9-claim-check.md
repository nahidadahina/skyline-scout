# Video v9 claim check vs post-strong-baseline narrative (2026-12-31)

Scope: v9 narration verbatim in `VIDEO_SCRIPT.md` (366 words) and the
rendered file `docs/skyline-scout-demo-v9.mp4` (141.0s). No re-record,
no re-edit; inconsistencies are handled by a guide line under the video.

## Claims checked

| Narration claim | Verdict |
|---|---|
| "evidence ranking validated 66.9% of reads, versus 40.0% for naive frequency. This is a retrospective audit, not a win rate promise." | OK as far as it goes — baseline is named (naive frequency), caveat spoken. But it predates the strong-baseline challenge: a support-gated rule reaches 65.9%, so the video alone overstates the algorithm edge. Guide line required (below). |
| No "+27pp" spoken, no "beats analysts/coaches" claim | OK — nothing to retract. |
| "817 GRID series, 1.34M utility casts; cast, not landed" | OK, matches corpus + licence labelling. |
| "282 collapsed, 158 looked strong; 61.8% vs 61.1% league baseline, most habits are league meta, and we say so" | OK, consistent with new narrative. |
| "126 matchups, 311 watchcards, five honest blanks; representative round reference, not a VOD link" | OK (255/311 counterexample anchors not mentioned — omission, not error). |
| "Planner allocates 15 to 60 analyst minutes" | OK — planner budget input, not a time-saved claim. |
| "Blind Challenge curated/honor system, not coach validation; aim not a landing spot; AI-simulated panel not real coach feedback" | OK, disclosures intact. |
| "107 wins against 5 losses in scouting comparisons, placebo p=0.0001" | OK as labelled (swap audit, not match wins). |
| "evidence index and CI checking every headline claim" | **Overstated**: CI workflow is a template; live path was blocked (403 workflow permission), not green (evidence index E22). The index checks claims; CI does not currently run on push. Guide line covers the strong-baseline gap; if a description line is editable, add "CI template in repo, not yet live" — do not re-record for this alone. |
| Test count | Not spoken in v9 — no stale number. (v8-pro2 screen showed "184 tests"; another reason to prefer v9.) |

## Guide line (paste under video / first description line)

> Note: the video predates our predeclared strong-baseline challenge —
> 66.9% vs 40.0% is versus naive frequency ranking; a simple
> support-gated rule already reaches 65.9% (see About /
> docs/strong-baseline-challenge.md). CI is a repo template, not yet live.

中文对照：视频早于我们预声明的强基线挑战——66.9% vs 40.0% 是相对朴素
频率排序；简单支持度门槛规则已达 65.9%（见 About 与强基线文档）。
CI 是仓库模板，尚未上线。

## Decision

Keep v9 (do not fall back to v8-pro2: stale 184-test screen, missing
Prep Desk/Counterplay/Planner/Blind/aim beats). Add the guide line at
攒批 time. No narration claim requires retraction; the two gaps
(strong baseline, CI liveness) are disclosed in text beside the video,
consistent with the headline-narrowing everywhere else.
