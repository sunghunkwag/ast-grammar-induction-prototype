# Can better dependence tables close the gap?

Allow an analyst to choose a different fixed doubly stochastic table for every query and representation after seeing the answers. Preserve the exact private distribution, preceding rank shares and partial groups. For this idealized analysis only, the analyst can also pick the best width and order for the whole query. The floor on loss gives an upper bound on savings for any ideal Bayesian mixture of the representations. These bounds exclude wire rounding and within-query changes to the dependence table. They cannot change [eligibility](../SCREEN.md).

The witness is feasible with hindsight. Both columns give free fallback to the original Base trajectory on every visit and use the original charged denominator.

| Included homes | Witness savings | Cap on savings |
| --- | ---: | ---: |
| All | 0.121600% | 0.143605% |
| Omit Speech | 0.136807% | 0.161564% |
| Omit ECG | 0.136527% | 0.161233% |
| Omit EEG | 0.136588% | 0.161305% |
| Omit Weather | 0.136418% | 0.161104% |
| Omit Microscopy | 0.136026% | 0.160641% |
| Omit Astronomy | 0.127443% | 0.140436% |
| Omit Seismogram | 0.137937% | 0.162899% |
| Omit Satellite | 0.136834% | 0.160346% |
| Omit Multilingual | 0.009438% | 0.022496% |

## Ideal losses in bits per 200-byte query

The width and order shown have the lowest certified floor. The witness column uses the lowest feasible loss across the same representations. High and low identify which end of the integer arrives first.

| Home | Mean Base | Width | First | Floor | Witness | Cap |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| Speech | 815.9927 | 4 | High | 1325.98804 | 1334.57019 | 0.000000% |
| ECG | 694.4756 | 8 | High | 1069.76635 | 1071.87223 | 0.000000% |
| EEG | 782.7406 | 8 | High | 1150.88941 | 1153.90256 | 0.000000% |
| Weather | 834.1422 | 8 | High | 888.38494 | 889.58913 | 0.000000% |
| Microscopy | 361.7395 | 8 | High | 636.39942 | 639.40727 | 0.000000% |
| Astronomy | 974.2747 | 8 | High | 963.01618 | 969.27235 | 0.168858% |
| Seismogram | 1441.9545 | 4 | Low | 1520.81372 | 1529.07286 | 0.000000% |
| Satellite | 1052.0617 | 8 | High | 1051.39750 | 1055.42079 | 0.009975% |
| Multilingual | 1044.4451 | 8 | Low | 970.47982 | 976.72022 | 1.086389% |

## Certificate

Let H be the outer product of the previous integer rank vector and the current observed group’s mass in each bin. For an unfinished group sum all compatible completions. The ideal group probability under table W is the inner product of H and W divided by 256 times one bin’s capacity. Conditional prefix probabilities telescope because the recipient distribution and preceding rank stay fixed during each group.

At a positive witness U the gradient G of the total natural log likelihood is the sum of H divided by its inner product with U. Concavity bounds any improvement by max ⟨G,W⟩ minus the number of groups. Doubly stochastic matrices are convex combinations of permutations, so the maximum is a linear assignment. The certificate rounds every gradient entry upward in units of 2⁻²⁴, solves the assignment by exact integer subset search and rounds the loss floor downward to microbits. Witness likelihoods use exact integer products and outward 48-digit decimal log bounds. The 128-step conditional gradient search only affects tightness. Ideal mixture likelihood cannot exceed that of its best member.

## Independent replay

The scalar implementation verified all 2,592 individual query digests for eight historical foreign fits and the final pooled fit at 32 representations in each home. All 81 mixture paths and their prefix charges matched. Copying state after bit 648 reproduced all remaining 952 forecasts and the final state. A separate native restart checked the first support fragment.

Production took 47.83 CPU seconds and 27.12 elapsed seconds. The [archive](diagnostic.npz) publishes prices, gaps and digests. The [private audit](../REPRODUCE.md) recomputes the per-group certificates.
