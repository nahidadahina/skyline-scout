# Recommendation stability stress test (R38)

Gate: median top-3 Jaccard >=0.70, 200 seeded binomial perturbations

- Contexts: 252; perturbations: 50400
- Median top-3 Jaccard: 1.0; mean 0.7598

Verdict: **SHIP**

Synthetic perturbations of aggregate counts measure ranking sensitivity, not real distribution shift, calibration, or coaching value. Cast origin, not landing.
