# Round 47 (2026-12-27) — Unorphan Judge Run + executable cards

GPT r47 advice (docs/gpt-advice-r47.md): fix the last mile, not the
science. Adopted scaled: (1) three action cards upgraded in place to
Read/Response(proposed)/Trigger/Abort/Confidence=Verify-before-commit
(no invented Prepare classification, demo JS untouched); (2) Judge Run
linked from README judge path, evidence-index intro and demo
judge-nav (was orphaned); (3) Why-Verify and No-uplift labels at the
decision point in Judge Run (board/hero/case already carried them).
Bonus defended, no new artifacts. Assertions added inside an existing
test; count stays 342 (no test-count chasing).

- 342 tests OK; check_docs exit 0.
- Pushed 44337e7 (6 text files: README, index, evidence-index,
  judge-run-r46, gpt-advice-r47, one test file). Local files verified
  blob-identical to remote head 585022b before editing.
- Cold eval r47: 8.94 / 8.14 / 8.86, within noise of r46
  8.96 / 8.08 / 8.94. Competitiveness below 8.6-8.8 prize line,
  Bonus above 8.7.
- Freeze: no R48 triggered by fractional score movement. Pending
  entrant unchanged (batched): paste devpost-paste-v2, gallery
  upload, video decision, incognito link check.
