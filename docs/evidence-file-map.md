# Evidence file map — where to find what

Generated 2026-12-31. This page is navigation only: it points at the
files that carry each claim, chart, test, and reproduce entry point.
It adds no new numbers. If a linked file and this map ever disagree,
the linked file wins and this map is stale.

How this differs from the [evidence index](evidence-index.md): the
index is claim-first (one row per headline claim, E1–E39, with caveats);
this map is file-first (start from a top-level file or a judge question
and land on the claim, chart, test, and command). Use the index to audit
a number; use this map to find where anything lives.

## Start here (top-level entry points)

| File | What it is | Claims it carries | Verify |
|---|---|---|---|
| [../README.md](../README.md) | Judge quick-start, headline, falsification, boundaries | 66.9% vs 40.0%; 79.7% vs 31.6%; strong-baseline caveat | links below |
| [judge-3min.md](judge-3min.md) | One-page 3-minute judge path | falsification first, product, reproduce | `python3 tools/reproduce_headline.py` |
| [evidence-index.md](evidence-index.md) | Claim-first audit table E1–E39 | every headline number + caveat | per-row test column |
| [../index.html](../index.html) + `../demo/` | Live demo front end (Prep Desk, boards, replay) | product surface, deep links | open demo / `python3 app.py` |
| [../app.py](../app.py) + [../analysis.py](../analysis.py) | Zero-dependency local server + analysis core | data loading, grading, SSE stream | `python3 -m unittest discover -s tests` |
| [../DEVPOST_SUBMISSION.md](../DEVPOST_SUBMISSION.md) | Submission text source | category, method, AI disclosure | `python3 tools/submission_precheck.py` |
| [../JETBRAINS_AI.md](../JETBRAINS_AI.md) | JetBrains / Junie / Air usage record | Bonus workflow chain | [jetbrains-evidence-card.md](jetbrains-evidence-card.md) |
| [../AI_SHOWCASE.md](../AI_SHOWCASE.md) | AI-assisted work disclosure | model experiment attribution | [feature-model.md](feature-model.md) |
| [../VIDEO_SCRIPT.md](../VIDEO_SCRIPT.md) | Demo video script | video beats map to evidence IDs | `tests/test_evidence_index_ci_video.py` |
| [../LICENSE](../LICENSE) | MIT licence | open-source requirement | precheck licence item |

## Judge question → claim → chart → test → reproduce

| Question | Claim / doc | Chart (gallery) | Test | Reproduce |
|---|---|---|---|---|
| Does the 3-slot sheet beat naive ranking? | [prep-budget.md](prep-budget.md) (253/378 vs 151/378) | `gallery/01-payoff-66-9-vs-40.png` | `tests/test_prep_budget_watchcards.py` | `tools/reproduce_headline.py` |
| Does it beat a careful analyst? | [strong-baseline-challenge.md](strong-baseline-challenge.md) (249/378, +1.1pp CI includes 0) | — (text-first, by design) | reproduce checks | `tools/strong_baseline_challenge.py` |
| Why prepare for the meta first? | [distinctiveness-audit.md](distinctiveness-audit.md) (79.7% vs 31.6%) | `gallery/11-distinctiveness.png`, `09-two-tier-prep-board.png` | `tests/test_distinctiveness_audit.py` | `tools/distinctiveness_audit.py` |
| Where does +27.0pp come from? | [yield-decomposition.md](yield-decomposition.md) (75 + 27 slots) | `gallery/12-yield-decomposition.png` | reproduce checks | `tools/reproduce_headline.py` |
| What does one decision look like? | [prep-sheet-case.md](prep-sheet-case.md) (both held, −6pp) | `gallery/00-prep-sheet-case.png`, `10-decision-case.png` | `tests/test_two_tier_prep.py` | `tools/prep_sheet_case.py` |
| What is graded do-not-act? | [VALIDATION-EXPANDED.md](VALIDATION-EXPANDED.md) (457/282/521) | `gallery/05-do-not-act-audit.png` | `tests/test_corpus.py` | `tools/validate_expanded.py` |
| How much work does it save? | [workflow-cost.md](workflow-cost.md) (56 ops vs 2 actions) | `gallery/14-matchday-sheet.png` | reproduce checks | `tools/workflow_cost.py` |
| Can I audit every card? | [callout-evidence.md](callout-evidence.md) (311/311, 255 counterexamples) | `gallery/07-callout-aim-evidence.png` | `tests/test_callout_evidence.py` | `tools/callout_evidence.py` |
| What failed the ship gates? | evidence index E17/E18/E26/E30/E32/E33 (NO-SHIPs) | — | respective tests | respective `tools/*.py` |
| JetBrains / Bonus chain? | [jetbrains-evidence-card.md](jetbrains-evidence-card.md), [bonus-story.md](bonus-story.md) | `gallery/13-jetbrains-chain.png` | `tests/test_jetbrains_depth.py` | PR links in card |
| Corpus scale and licence? | [CORPUS.md](CORPUS.md) (817 series, aggregates only) | — | `tests/test_corpus.py` | `tools/corpus.py` |
| Submission form complete? | [devpost-paste-v2.txt](devpost-paste-v2.txt) | [gallery/README.md](gallery/README.md) captions | — | `tools/submission_precheck.py` |

Gallery note: 14 upload images (00–07, 09–14); `08-*.png` is held back
(stale in-image counts) — see [gallery/README.md](gallery/README.md).

## Reproduce everything (three commands)

```bash
python3 tools/reproduce_headline.py   # 28/28 headline checks + receipt line
python3 -m unittest discover -s tests # 342 tests
python3 tools/check_docs.py           # doc/number consistency
```

Boundaries that apply everywhere on this map: cast/aim origin, not
landing spots; validated yield is not win rate, prediction accuracy,
coach adoption, or time saved; no real coach feedback (the simulated
panel is labelled AI-simulated); aggregates only, no raw GRID data.
