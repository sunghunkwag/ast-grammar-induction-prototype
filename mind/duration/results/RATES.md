# How much of the decline survives randomizing the order of changes?

Preserving individual change counts reproduces **78.24%** of the observed age contrast in conditional expectation. The [secondary criterion](../RATES.md) was **missed**. The question arose after inspection of the main study. It does not affect the opportunity gate.

## Conditional contrasts

The contrast subtracts the change rate at age nine or older from the rate at age one. The position control preserves the number of changes at each position. The width control preserves only the overall count for that width and destination. Each column reports percentage points except the fraction reproduced, shown as a percent.

| Omitted | Observed | Position | Width | Observed − position | Position − width | Reproduced | Passed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| None | +33.917 | +26.535 | +12.485 | +7.382 | +14.050 | 78.24% | No |
| Speech | +35.265 | +27.861 | +13.409 | +7.405 | +14.452 | 79.00% | No |
| ECG | +32.580 | +25.377 | +12.040 | +7.203 | +13.337 | 77.89% | No |
| EEG | +35.232 | +28.003 | +13.240 | +7.229 | +14.764 | 79.48% | No |
| Weather | +34.416 | +27.361 | +12.793 | +7.055 | +14.567 | 79.50% | No |
| Microscopy | +32.588 | +23.991 | +10.184 | +8.597 | +13.807 | 73.62% | No |
| Astronomy | +33.585 | +25.804 | +12.912 | +7.782 | +12.891 | 76.83% | No |
| Seismogram | +34.211 | +26.116 | +11.922 | +8.095 | +14.194 | 76.34% | No |
| Satellite | +33.768 | +26.968 | +12.843 | +6.800 | +14.126 | 79.86% | No |
| Multilingual | +33.529 | +26.868 | +12.621 | +6.662 | +14.246 | 80.13% | No |

Passing requires a positive observed decline, reproduction of at least 75% of that decline, and a difference between the two controls of at least half of the decline, overall and after every single omission.

## Contributions to the pooled rates

Each cell gives changes divided by exposures as a percentage. Control rates divide expected counts summed over positions, widths and homes. Expected exposures and changes can be fractional.

| Age | Observed | Position | Width | Observed exposures | Position expected | Width expected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 50.439% | 44.477% | 43.481% | 194,432.00 | 194,403.34 | 194,403.36 |
| 2 | 41.736% | 43.334% | 42.596% | 95,335.00 | 106,772.36 | 108,683.77 |
| 3 | 40.384% | 42.099% | 41.626% | 54,962.00 | 59,842.41 | 61,702.08 |
| 4 | 33.499% | 40.751% | 40.571% | 32,347.00 | 34,266.03 | 35,615.34 |
| 5–8 | 31.157% | 37.644% | 38.298% | 51,745.00 | 44,282.28 | 45,860.40 |
| 9–16 | 22.809% | 26.235% | 31.891% | 17,392.00 | 10,079.78 | 8,738.12 |
| 17–32 | 7.983% | 6.907% | 20.953% | 5,186.00 | 3,134.66 | 723.61 |
| 33–64 | 2.031% | 1.905% | 14.206% | 3,052.00 | 2,044.78 | 33.10 |
| 65+ | 0.611% | 0.591% | 13.307% | 1,309.00 | 934.37 | 0.2163 |

## Calculation and limits

A transition at age at least k+1 needs k preceding nonchanges in its own position. A position of length L transitions has max(0,L−k) eligible sites. Among N slots with C changes, the chance of k specified nonchanges is choose(N−C,k) divided by choose(N,k). Conditional on those nonchanges, the chance of a change at the current slot is C/(N−k). Use the position or the whole width as the population. Subtract successive cumulative expectations to form the age bins. Arithmetic retains exact fractions until reporting. A final unobserved visit contributes nothing.

The controls condition on complete counts that a causal learner cannot know. Widths reuse the same observations and a rearrangement at one width need not agree with another. This comparison cannot establish a cause, independence of successive changes, generalization or a training gain.

The diagnostic took 11.20 CPU seconds and 11.21 elapsed seconds including private receipt checks, 455,760 chronological revisits and two exact calculations at each of 5,040 positions. No additional native steps. The receipt keeps sorted lengths and change totals with no raw bit values or order.

[Receipt](rates.json) · [Calculation](../rates.py) · [Exhaustive tests](../../tests/test_duration_rates.py)
