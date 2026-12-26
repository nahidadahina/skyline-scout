# Coach decision simulation — prep-policy audit

What would different prep rules have cost, measured on the
1,260 frozen tendencies (train-only rules, holdout-scored)?
This is a retrospective audit of decision rules, **not coach
feedback** and not evidence about match outcomes. Action
grades are excluded as policy input because they were derived
from holdout — using them would be circular.

| Policy | Prep slots | Tested | Held | Wasted (collapsed) | Precision | Cast share | Held coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| naive_frequency_70 | 870 | 468 | 310 | 158 | 66.2% | 74.0% | 67.8% |
| evidence_bar_70_n12 | 337 | 261 | 230 | 31 | 88.1% | 78.6% | 50.3% |
| evidence_bar_70_n20 | 286 | 239 | 214 | 25 | 89.5% | 79.0% | 46.8% |
| ci_bar_n12 | 420 | 339 | 297 | 42 | 87.6% | 73.2% | 65.0% |
| league_same_evidence | 227 | 227 | 207 | 20 | 91.2% | 80.4% | 45.3% |
| league_diff_evidence | 18 | 18 | 10 | 8 | 55.6% | 55.7% | 2.2% |

## Read

- A naive frequency report (train >= 70%) preps 870 tendencies; 158 of the 468 testable ones collapsed (66.2% precision). At an assumed 30 minutes of prep per tendency that is 79.0 wasted hours across the corpus (sensitivity: 39.5h at 15 min, 158.0h at 60 min — assumptions, not measured coach time).
- Adding a sample bar (>= 12) cuts wasted slots 158 -> 31 and lifts precision to 88.1%, at coverage cost (50.3% of all held habits prepped).
- A CI bar (train Wilson low >= 50%, n >= 12) keeps more coverage (65.0%) at 87.6% precision and 42 wasted slots — the better default when prep time allows.
- League-same-zone habits are the reliable default confirmations; league-different-zone sector bets are rare and unstable (see docs/callout-binning.md for the finer-bin view). Skyline Scout's brief therefore separates the two instead of ranking by frequency alone.

## Caveats

- Wasted = prepped and collapsed on holdout; untested is unknown, not wasted.
- Minutes per prep slot are sensitivity assumptions (15/30/60), not measured coach time.
- Precision trades against coverage: stricter bars prep less and miss held habits.
- League-different-zone bets are rare and unstable at sector granularity; see callout binning.
