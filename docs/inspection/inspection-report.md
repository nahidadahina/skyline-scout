# Inspection report (local)

## Unit tests
```
test_heatmap_counts_all_events (test_analysis.TestAnalysis.test_heatmap_counts_all_events) ... ok
test_parse_rejects_missing_columns (test_analysis.TestAnalysis.test_parse_rejects_missing_columns) ... ok
test_report_and_anti_strat (test_analysis.TestAnalysis.test_report_and_anti_strat) ... ok
test_wilson_interval_bounds (test_analysis.TestAnalysis.test_wilson_interval_bounds) ... ok
test_zone_tendency_finds_planted_habit (test_analysis.TestAnalysis.test_zone_tendency_finds_planted_habit) ... ok
test_brief_card_top_actions_and_warnings (test_analysis.TestBriefCard.test_brief_card_top_actions_and_warnings) ... ok
test_header_spaces_and_nonfinite_rejected (test_analysis.TestValidationAndPlayers.test_header_spaces_and_nonfinite_rejected) ... ok
test_optional_player_column_and_old_csv_compat (test_analysis.TestValidationAndPlayers.test_optional_player_column_and_old_csv_compat) ... ok
test_self_scout_and_denominator_rounds (test_analysis.TestValidationAndPlayers.test_self_scout_and_denominator_rounds) ... ok
test_validation_names_line_and_field (test_analysis.TestValidationAndPlayers.test_validation_names_line_and_field) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.008s

OK
exit=0
```

## Static check (AST parse, all Python sources)
- analysis.py: parse OK
- app.py: parse OK
- tests/test_analysis.py: parse OK
- tools/generate_sample.py: parse OK

PyCharm GUI inspections: run from the IDE with the committed
.idea/inspectionProfiles; AI Ultimate pass pending licence redemption
(see JETBRAINS_AI.md). No inspection result is claimed beyond the
unit-test run and AST parse recorded above.
