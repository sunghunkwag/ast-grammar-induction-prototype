# How much could perfect band probabilities save?

These ceilings are for ideal, unrounded forecasts. They give the analyst a separate law for each query, width, bit order and conditioning row. Fitting even an arbitrary law this way cannot affect [eligibility](../SCREEN.md). The charged denominator and the free fallback to the original Base paths are unchanged.

| Included homes | Conditional cap | Marginal cap |
| --- | ---: | ---: |
| All | 0.832470% | 0.472502% |
| Omit Speech | 0.718871% | 0.392945% |
| Omit ECG | 0.750811% | 0.383732% |
| Omit EEG | 0.737397% | 0.389917% |
| Omit Weather | 0.933689% | 0.529953% |
| Omit Microscopy | 0.880754% | 0.494151% |
| Omit Astronomy | 0.793950% | 0.461332% |
| Omit Seismogram | 0.944624% | 0.536159% |
| Omit Satellite | 0.793921% | 0.532228% |
| Omit Multilingual | 0.939185% | 0.533072% |

## Best ideal lower bounds in bits per query

The width and arrival order shown minimize the conditional floor. The marginal column separately minimizes the floor without a conditioning row. Uniform is the cost of specifying the exact value within the observed bands at the conditional optimum. High and low identify which end of the integer arrives first.

| Home | Mean Base | Width | First | Uniform | Conditional | Marginal | Conditional cap |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Speech | 831.0309 | 16 | High | 401 | 715.4041 | 757.4146 | 1.735815% |
| ECG | 540.8349 | 16 | High | 139 | 444.3695 | 463.4850 | 1.516154% |
| EEG | 781.7774 | 16 | High | 334 | 676.8971 | 707.0508 | 1.604978% |
| Weather | 801.2054 | 16 | Low | 583 | 921.2128 | 951.5745 | 0.000000% |
| Microscopy | 342.2342 | 8 | High | 6 | 315.7333 | 324.1214 | 0.422128% |
| Astronomy | 1106.3995 | 8 | High | 374 | 1029.5717 | 1068.4440 | 1.132572% |
| Seismogram | 1487.8005 | 4 | Low | 517 | 1546.5554 | 1573.1835 | 0.000000% |
| Satellite | 1098.3519 | 8 | High | 410 | 1022.2365 | 1150.3335 | 1.137447% |
| Multilingual | 1131.1218 | 8 | High | 674 | 1240.6183 | 1389.2546 | 0.000000% |

## Derivation and scope

A complete change in a band of size B costs log₂ B bits plus the negative log probability of the band. For a row of observed event totals nᵢ with sum N, the maximum-likelihood mass is nᵢ/N. The ideal minimum row cost for choosing the band is

    log₂(Nᴺ / ∏ nᵢⁿⁱ)

Zero terms contribute one to the product. Compute the integer ratio exactly and bound the logarithm downward in microbits. Add the fair first group, sum all within-band costs and grant a free unfinished tail. An ideal Bayesian mixture assigns a convex combination of its members’ sequence probabilities, at most the largest member probability. This argument assumes exact mixture updates and real-valued member forecasts. The actual wire paths round after each bit. These bounds do not apply to arbitrary adaptive rows or different within-band laws.

## Independent checks

A scalar chronological implementation replayed all 32 member paths of the eight foreign fits and the fourth pooled round in each home. All 2,592 member hashes and all 81 mixture paths matched. The additional nine full-history marginal mixtures also matched. Copying the partial groups, private counts, contexts and cumulative prices at byte 81 reproduced the remaining 952 forecasts per path and final state. The earlier native wake was checked separately.

Production used 52.29 CPU seconds and 24.64 elapsed seconds. The [archive](diagnostic.npz) contains aggregate event counts, floors and digests. The [private check](../REPRODUCE.md) reruns the scalar forecasts.
