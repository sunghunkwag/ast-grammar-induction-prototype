# Could perfect confidence correction close the gap?

**Omit fixed nondecreasing calibration of these forecasts.** Even with free panel selection, the upper estimate is 0.0024117% of the original charge. The [question](../CALIBRATION.md) followed inspection of the primary results. Every corrected score here uses the answers for fitting and testing. It is deliberately optimistic.

## Whole-query bounds

The oracle can remap every distinct forecast to any probability in [0,1], provided larger codes never receive smaller probabilities and ties stay together. Costs of the original 291 baseline paths remain unchanged. Each visit receives the cheaper of the best complete baseline and the corrected Set trajectory. Free choice also takes the best corrected panel. Omissions exclude one destination from scoring.

| Omit | Paired | Free choice |
| --- | ---: | ---: |
| None | 0.0005006% | 0.0024117% |
| Speech | 0.0005668% | 0.0027304% |
| ECG | 0.0005614% | 0.0027047% |
| EEG | 0.0005624% | 0.0027093% |
| Weather | 0.0000000% | 0.0000000% |
| Microscopy | 0.0005600% | 0.0026980% |
| Astronomy | 0.0005632% | 0.0027132% |
| Seismogram | 0.0005677% | 0.0027351% |
| Satellite | 0.0005639% | 0.0027168% |
| Multilingual | 0.0005620% | 0.0027073% |

## How much ordering information remained?

Loss in bits per byte. Set and its fitted block count average eight panel means. Local and Kernel use one path per home. A block gives a common probability to one or more distinct codes.

| Domain | Set | Corrected | Blocks | Local | Corrected | Blocks | Kernel | Corrected | Blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 7.438540 | 7.008933 | 18.00 | 7.157145 | 6.880915 | 21.00 | 7.295909 | 6.982883 | 19.00 |
| ECG | 4.402790 | 4.179366 | 19.88 | 4.093740 | 3.858831 | 27.00 | 4.282734 | 4.097612 | 18.00 |
| EEG | 4.801282 | 4.553928 | 21.00 | 4.610164 | 4.278194 | 23.00 | 4.726943 | 4.473204 | 23.00 |
| Weather | 4.495298 | 4.024234 | 9.75 | 4.138742 | 3.954518 | 15.00 | 4.278125 | 3.992512 | 10.00 |
| Microscopy | 4.204041 | 3.932248 | 23.12 | 3.746122 | 3.443784 | 24.00 | 3.882315 | 3.701207 | 22.00 |
| Astronomy | 5.146288 | 4.798368 | 16.25 | 4.756298 | 4.627340 | 15.00 | 4.992524 | 4.795364 | 14.00 |
| Seismogram | 8.500416 | 7.936629 | 8.50 | 7.840204 | 7.716684 | 15.00 | 8.000783 | 7.802333 | 17.00 |
| Satellite | 5.736370 | 5.518256 | 21.00 | 5.761900 | 5.554113 | 19.00 | 5.679849 | 5.551759 | 24.00 |
| Multilingual | 5.281361 | 4.971607 | 21.00 | 5.669656 | 5.248517 | 21.00 | 5.005960 | 4.846125 | 22.00 |
| Mean | 5.556265 | 5.213730 | 17.61 | 5.308219 | 5.062544 | 20.00 | 5.349460 | 5.138111 | 18.78 |

Positive savings favor Set. Intervals are descriptive 95% Student intervals on the two axes of variation. These axes share observations.

| Comparison | Saving | Homes | Panels | Omission range |
| --- | ---: | ---: | ---: | ---: |
| Raw vs Local | -0.2480461 | [-0.4808298, -0.0152625] | [-0.2966045, -0.1994878] | [-0.3275887, -0.1965254] |
| Raw vs Kernel | -0.2068049 | [-0.3149516, -0.0986582] | [-0.2553632, -0.1582465] | [-0.2255904, -0.1702014] |
| Both corrected vs Local | -0.1511859 | [-0.3205752, +0.0182035] | [-0.1807543, -0.1216174] | [-0.2046978, -0.1090262] |
| Both corrected vs Kernel | -0.0756189 | [-0.1374200, -0.0138179] | [-0.1051874, -0.0460505] | [-0.0892591, -0.0561912] |

## Why this bounds the fixed trajectories

Sort by issued code, pool ties, then merge adjacent blocks with nonincreasing empirical success rates. The block rate minimizes its binary log loss. An independent [certificate](../calibration_check.py) checks every prefix using integer arithmetic. Within a block every prefix has at least the block rate. A feasible split can only assign the prefix a lower or equal probability than the suffix. The loss derivative therefore cannot favor any such split at the fitted value. Convexity makes the result globally optimal. Pure blocks already have zero loss.

For a block of n bits and u ones the likelihood denominator is nⁿ and the numerator is uᵘ (n−u)ⁿ⁻ᵘ, with empty factors set to one. Multiply exactly before taking logarithms. Use conservative lower price endpoints and exact rational arithmetic for fallback and threshold comparison. Percentages above are rounded for display.

The calculation rebuilt and checked all 90 input paths against primary digests, including 144,000 mixed codes and 2,764,800 width predictions counting two discarded baseline banks. The [receipt](calibration.json) retains only price floors and counts. It took 3.054 CPU seconds and 3.081 elapsed seconds. There were no new native steps or training fragments. Reusing labels favors flexible corrections. Remaining differences can depend on ties, ordering and sample size. The result leaves context-dependent corrections and changed learning dynamics open.
