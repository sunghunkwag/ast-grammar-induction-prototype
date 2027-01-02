# How much could better fitting save?

This diagnostic grants a different real matrix to each complete query, even with knowledge of its answers. It keeps the private baseline, error trace, features and radius six fixed. The witness is an achievable hindsight fit on the output grid. The cap bounds the savings of any fixed matrix with these inputs. Both can fall back to the reference for free. Only the original historical fit counts for [eligibility](../SCREEN.md).

## Savings as a fraction of the original charged total

Base gives the cheapest of the 129 preceding paths on each query. The bare baseline uses only the private phase mixture. Both denominators retain the pool and original charges.

| Included homes | Witness vs Base | Cap vs Base | Witness vs bare | Cap vs bare |
| --- | ---: | ---: | ---: | ---: |
| All | 0.311389% | 0.314466% | 1.109773% | 1.118976% |
| Omit Speech | 0.351535% | 0.355009% | 1.090550% | 1.099406% |
| Omit ECG | 0.348287% | 0.351729% | 1.147563% | 1.157344% |
| Omit EEG | 0.350188% | 0.353648% | 0.989476% | 0.997478% |
| Omit Weather | 0.277039% | 0.279871% | 1.152155% | 1.161853% |
| Omit Microscopy | 0.348437% | 0.351881% | 1.162350% | 1.172015% |
| Omit Astronomy | 0.299965% | 0.302539% | 1.138970% | 1.148454% |
| Omit Seismogram | 0.232736% | 0.234892% | 1.138970% | 1.148079% |
| Omit Satellite | 0.349586% | 0.353041% | 1.037093% | 1.045568% |
| Omit Multilingual | 0.243592% | 0.246438% | 1.130677% | 1.140432% |

## Bits per 200-byte query

The final column uses all 16 seed-specific Base prices in that home. The prefix replay recomputed all 129 private count paths from scratch and applied each of the 136 matrices with integer dot products. All prefix charges, path hashes, copied states after 81 bytes and subsequent forecasts matched.

| Home | Mean Base | Bare | Witness | Ideal floor | Rounding allowance | Priced floor | Cap vs Base |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 989.37208 | 1184.04960 | 1098.52027 | 1098.50245 | 0.78953 | 1097.71192 | 0.000000% |
| ECG | 517.35097 | 649.36688 | 599.52095 | 599.51007 | 0.26127 | 599.24780 | 0.000000% |
| EEG | 800.01667 | 1091.91403 | 955.12630 | 955.10685 | 1.22147 | 953.88437 | 0.000000% |
| Weather | 794.73208 | 805.19578 | 756.53305 | 756.52244 | 0.31596 | 756.20548 | 0.600846% |
| Microscopy | 502.02124 | 677.75275 | 635.50524 | 635.49675 | 0.32738 | 635.16838 | 0.000000% |
| Astronomy | 1107.93081 | 1140.36660 | 1080.89785 | 1080.88520 | 0.45917 | 1080.42503 | 0.407714% |
| Seismogram | 1465.07161 | 1465.07161 | 1401.80162 | 1401.78594 | 0.68423 | 1401.10071 | 0.903533% |
| Satellite | 952.68078 | 1067.85525 | 957.20108 | 957.18160 | 0.96386 | 956.21674 | 0.000000% |
| Multilingual | 1068.67395 | 1075.68499 | 1011.92441 | 1011.91106 | 0.31509 | 1011.59496 | 0.846984% |

## Certificate

Let p be the baseline, D the exact feature design, y the disclosed bits and q any vector of probabilities. Bernoulli entropy H in nats gives the lower bound

    [sum(H(q) + (q − y) logit(p)) − 6 ‖Dᵀ(q − y)‖₂] / ln(2)

This follows by lower bounding each softplus with its affine support at q, then minimizing the linear term on the radius-six ball. We used 256 accelerated projected gradient steps per home to find a good q. Convergence is unnecessary for validity. The packed witness is a separate feasible point. The calculation uses 28 fractional bits for q, exact integer products and outward bounds at 50 decimal digits.

For assigned baseline code a, the reciprocal of the assigned ideal probability is at most r = 1 + (65536 − a) exp(6 ‖Dᵢ‖₂) / a. Subtract the sum of log₂(1 + r / 65536) for up to one code of rounding per forecast, then 0.001 bit for the entire wire tariff. All 65,535 tariff entries were checked within 10⁻¹² bit. Floors round down to microbits. The bound excludes changing the trace, changing features and online changes to the matrix.

Diagnostic production used 35.52 CPU seconds in 20.46 elapsed seconds. The public [archive](diagnostic.npz) contains aggregate prices, bounds, squared norms and digests. Recomputing the per-bit proof requires the private observations.
