# How far can changing the prior go?

The [secondary test](../PRIOR.md) holds each bank fixed. It grants the best starting distribution for each query, even one chosen after disclosure. Both calculations compare standalone online mixtures against the same paths updated from equal weights. They exclude frozen averages, delayed blending, new paths, changing update rules and selecting a different distribution midstream.

## Bounds before and after final rounding

The ideal column uses exact probabilities for the final mixture. All other limits allow one code unit of error from the exact posterior mean on each tick. The universal column uses only the count floor and assumes the uniform implementation meets the same tolerance and stays in the member range. The replay column uses the observed member forecasts and the actual Private output. It requires no accuracy assumption about Private. Each comparison gives free fallback.

| Bank | Members | Ideal bits per query | Universal integer cap | Mean replay cap in bits with margin |
| --- | ---: | ---: | ---: | ---: |
| Switch | 25 | 4.643856 | 118 | 3.778778 |
| Recurrence | 256 | 8.000000 | 65 | 7.556556 |

Percentages apply the judge margin to both caps before dividing. The original denominator includes the pooled loss and fixed charges. The program column uses only the 5,504 program bits per visit. Omission ranges drop one home and all its charges at a time.

| Bank | Calculation | Original charge | Program only | Omit one home | Excludes 2% on this panel |
| --- | --- | ---: | ---: | ---: | --- |
| Switch | Universal | 1.767383% | 2.143914% | [1.757904, 1.780860]% | Yes |
| Switch | Replay | 0.056597% | 0.068655% | [0.054018, 0.059962]% | Yes |
| Recurrence | Universal | 0.977362% | 1.180977% | [0.972013, 0.985431]% | Yes |
| Recurrence | Replay | 0.113621% | 0.137292% | [0.111089, 0.117507]% | Yes |

## Checks on the nine observed queries in each bank

Point gain is the measured Private loss less the price of the best individual member in hindsight. The signed integer cap bounds any starting distribution before the judge margin. A negative point gain means the mixture beat every individual member. Units are bits per 200 bytes. The two studies use different fragments. Seeds repeat each private trajectory 16 times.

| Home | Switch point gain | Switch cap | Recurrence point gain | Recurrence cap |
| --- | ---: | ---: | ---: | ---: |
| Speech | +4.421904 | 5 | +6.853073 | 8 |
| ECG | +3.847582 | 4 | +7.547328 | 8 |
| EEG | +2.119716 | 3 | +6.999871 | 8 |
| Weather | +2.921444 | 3 | +6.857502 | 7 |
| Microscopy | +4.492253 | 5 | +5.993833 | 7 |
| Astronomy | +1.863321 | 2 | +6.379196 | 7 |
| Seismogram | +3.632851 | 4 | +4.970919 | 6 |
| Satellite | +3.176520 | 4 | +6.995311 | 8 |
| Multilingual | +3.665587 | 4 | +7.998847 | 9 |

## Derivation

For each member j let Pⱼ be the product of its assigned probabilities on a query. With exact Bayesian updates the sequence probability is the sum of πⱼ Pⱼ. This follows by cancellation of consecutive normalizers. Any starting distribution gives at most max Pⱼ. Uniform gives at least max Pⱼ / K for K members, so even hindsight gains at most log₂ K bits before final rounding.

Use probability units of 1/65,536. At tick t the symmetric half-count estimate gives each outcome at least m = floor(32768 / (1 + t)) units for switching. In a recurrence the same position has been visited at most floor(t/2) times, so use that in place of t. Convex averages and rounding to the nearest integer preserve the floor. The replay verifies it on both outcomes for every member.

Let μ and c be the exact posterior mean and emitted code for the observed outcome. If |c−μ| ≤ 1 then c/μ ≤ 1+1/m. For uniform Private, μ/c ≤ 1+1/m when c also respects the floor. The universal ratio is therefore at most K times the product of (1+1/m)². For replay use the actual minimum assigned code among members at each tick for m. Multiply max Pⱼ by the product of (1+1/m) and divide by the recorded Private sequence probability. This uses only one rounding factor. Both integer bit caps use exact products and a ceiling on their base-two logarithm.

All 65,535 wire tariffs agreed within 10⁻¹² bit with a 40-digit decimal calculation. The judge uses binary64 fsum over at most 1,600 terms per trajectory. An additional 0.001 bit per query covers both tariff and summation errors with ample slack. Denominators use exact fractions of the recorded prices.

## Verification and cost

All uniform and eight distinct panel positions per query passed the one-unit check. The check converts binary64 masses to integers with a common denominator. It multiplies by assigned codes after disclosure and compares each emitted code with the exact ratio of successive mass totals. All Private and Adapt digests and three prefix prices matched across 16 seeds. All 225 switching member trajectories matched their archived digests and prefix prices. All 2,304 recurrence member costs matched the exact price grid.

The verification and replay used 143.496 CPU seconds and 43.880 elapsed seconds. The switch replay generated 3,225,600 channel forecasts and 360,000 switching forecasts. The recurrence replay generated 117,964,800 width forecasts. The two banks together used 36,417,600 weighted member terms for the final online predictions and as many integer mass updates across 259,200 output checks. No training, native steps or new observations entered. The [receipt](prior.json) preserves the integer caps. The public audit recomputes the universal bound and checks consistency with archived prices. Exact reconstruction of the replay products requires private inputs.

[Code](../prior.py) · [Synthetic tests](../../tests/test_carry_prior.py) · [Reproduction](../../interleave/REPRODUCE.md)
