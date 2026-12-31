# Old vs new multi-model review — 2026-12-31

Old = archive snapshot before DeepSeek five-item round.
New = old + local CI one-click + failure examples, 10-step wizard guide,
transfer benchmark, executable falsification template, gallery grouping.
Both scored in one neutral prompt per model (versions A/B, no hint which
is newer), official five-item rubric, assumes batch upload landed.

| Caliber | Version | Completeness | Competitiveness | Bonus |
|---|---|---|---|---|
| DeepSeek Flash | Old (A) | 8.0 | 8.10 | 9.0 |
| DeepSeek Flash | New (B) | 8.7 | 8.46 | 9.0 |
| oinkie-GPT | Old (A) | 9.5 | 9.10 | 9.5 |
| oinkie-GPT | New (B) | 9.8 | 9.20 | 9.5 |
| Muse self | Old | 9.0 | 8.4 | 9.1 |
| Muse self | New | 9.1 | 8.45 | 9.1 |
| Award line | — | — | 8.6–8.8 | ~9.0 |

Five-item detail (JetBrains/Design/Impact/Idea/Presentation):
- DeepSeek A 8.5/8.5/6.5/8.0/9.0 → B 9.0/9.0/6.5/8.5/9.3
- GPT A 9.5/9.0/8.5/9.0/9.5 → B 9.7/9.2/8.5/9.0/9.6

Conclusion: both external models score new above old on completeness
(+0.3 to +0.7) and competitiveness (+0.10 to +0.36), Bonus flat.
Gains come from engineering closure and judge readability; Impact flat
in both (no real coach feedback, no true landing points — unchanged).
Competitiveness gain is within model noise (<0.3 threshold); keep the
new version, it costs nothing and removes failure modes.
