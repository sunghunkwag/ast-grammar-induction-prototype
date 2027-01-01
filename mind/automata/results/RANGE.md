# Where the count advantage comes from

The [registered check](../RANGE.md) fixes the common depth from the [paired comparison](WINDOWS.md). The gap is the additional loss of transferred programs over private counts. The clipping penalty is the change in count loss from rounding its extreme forecasts back to the program range. The residual compares programs with clipped counts. Positive residuals favor the clipped counts. All losses are raw bits per byte.

| Window | Gap | Clipping penalty | Residual | Forecasts clipped |
| --- | ---: | ---: | ---: | ---: |
| First 25 | -0.008932 [-0.02295, +0.00509] | -0.007862 [-0.00786, -0.00786] | -0.001071 [-0.01509, +0.01295] | 6.111% |
| Next 75 | +0.195091 [+0.17984, +0.21034] | +0.076344 [+0.07634, +0.07634] | +0.118747 [+0.10350, +0.13400] | 17.778% |
| Last 100 | +0.168935 [+0.15679, +0.18108] | +0.076179 [+0.07618, +0.07618] | +0.092755 [+0.08061, +0.10490] | 29.264% |
| Full 200 | +0.156510 [+0.14410, +0.16892] | +0.065736 [+0.06574, +0.06574] | +0.090774 [+0.07836, +0.10319] | 22.062% |

Intervals are descriptive paired 95% t intervals across eight panels, each used twice. All panels share the same nine homes. The [receipt](range.json) includes all 16 seed means and leave-one-home ranges for every window.

Clipping accounts for 42.001% of the full gap. The registered large-contribution criterion was missed.

The intervention changes only the count predictor’s range. It cannot estimate the effect of changing and retraining the transition model.

## Full query by destination

| Destination | Gap | Penalty | Residual | Clipped (%) |
| --- | ---: | ---: | ---: | ---: |
| Speech | 0.029897 | 0.000000 | 0.029897 | 0.000000 |
| ECG | -0.236440 | 0.021119 | -0.257559 | 26.875000 |
| EEG | 0.263057 | 0.096883 | 0.166174 | 19.125000 |
| Weather | 0.059767 | -0.009345 | 0.069112 | 30.500000 |
| Microscopy | 0.583670 | 0.191277 | 0.392393 | 44.812500 |
| Astronomy | 0.374089 | 0.095812 | 0.278277 | 19.875000 |
| Seismogram | -0.011579 | 0.000000 | -0.011579 | 0.000000 |
| Satellite | 0.098767 | 0.037937 | 0.060830 | 24.062500 |
| Multilingual | 0.247360 | 0.157939 | 0.089421 | 33.312500 |
| Drop one home | [0.10311, 0.20563] | [0.05004, 0.07512] | [0.05307, 0.13432] | [19.21875, 24.82031] |

## Replay work

All 1,728 path comparisons and 5,184 prefix prices matched. Identical paths were computed once per visit and depth. This required 486 paths of 1,600 forecasts each plus 27 clipped count paths. The audit repeated all 216 full foreign fits on 97,008 training rows, with 16 EM updates per fit. It reused the original training row builder, optimizer and wire price table. An independent chronological implementation updated each private posterior by multiplication after the bit arrived. It used 3.558 CPU seconds and 3.562 elapsed seconds including the public screen check. No new native steps or learner decision.
