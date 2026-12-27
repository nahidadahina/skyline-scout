# Aim projection distance sensitivity sweep

Validation, not tuning: **2000 units stays frozen** whatever the curve shows. Same slices, holdout and models as [aim-spike.md](aim-spike.md). Aim target sector, **not a landing spot**.

| Distance | Aim log-loss | Baseline log-loss | Relative improvement | Aim top-1 | Target differs |
|---:|---:|---:|---:|---:|---:|
| 0 | 1.6345 | 1.6345 | 0.00% | 36.71% | 0.0% |
| 500 | 1.6215 | 1.6517 | 1.83% | 36.40% | 12.3% |
| 1000 | 1.6121 | 1.7343 | 7.04% | 36.79% | 25.6% |
| 1500 | 1.6294 | 1.8465 | 11.75% | 36.81% | 36.3% |
| 2000 **(frozen)** | 1.6680 | 1.9963 | 16.45% | 35.39% | 46.3% |
| 2500 | 1.7348 | 2.2297 | 22.20% | 32.99% | 57.4% |
| 3000 | 1.7971 | 2.4999 | 28.12% | 31.15% | 68.1% |
| 3500 | 1.8367 | 2.7893 | 34.15% | 29.21% | 78.7% |
| 4000 | 1.8663 | 3.0789 | 39.38% | 28.17% | 86.1% |
| 4500 | 1.8810 | 3.3168 | 43.29% | 27.73% | 89.7% |
| 5000 | 1.8876 | 3.5558 | 46.92% | 27.71% | 91.3% |
| 5500 | 1.8780 | 3.7653 | 50.12% | 28.51% | 92.2% |
| 6000 | 1.8559 | 3.9286 | 52.76% | 29.25% | 92.8% |

**Interpretation (important):** relative improvement is **not comparable across distances** — the label itself moves, so the cast-sector baseline degrades mechanically as distance grows; 52.76% at 6000 units is label drift, not better prediction. The comparable columns are aim log-loss (minimum near 1000 units: 1.6121) and aim top-1 (peak near 1500: 36.81%). Frozen 2000 (1.6680, 35.39%) sits inside the useful plateau and every distance 1000-3000 keeps relative improvement >= 7.04%, so the shipped result is not a knife-edge artifact — and 2000 stays frozen, not retuned to 1000/1500.
