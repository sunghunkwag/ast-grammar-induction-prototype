# Later home experience did not improve the isolated distance

**Generation one had the lowest cost.** Across nine home queries the mean of the 25, 100 and 200 byte rates rose by 0.02800 bits per byte from the first generation to the fourth. With a fixed retrieval procedure, two small later gains did not recover the initial loss. The [prospective check](HISTORY.md) cannot change the [opportunity decision](README.md).

## Intervention

The external judge changed only the learned weights on 64 lag positions. It kept the private observations, order, distance calculation and kernel unchanged. Every forecast used a neutral pseudo-observation probability of one half. The private episode memory started empty in every fragment. This removes the native readout and its own generational changes from this comparison. The source vectors still include the destination's much earlier training history.

The choice of kernel was made from the other eight supports at generation one. Index 12 won for all nine destinations. This gives distance scale 8 and prior mass 0.25. Repeating the selection in each generation gave the same choices. All 32 neutral generation-four kernel losses on both fragments matched the original screen for every seed and home to within 10⁻⁷ bits.

| Source generation | 25 bytes | 100 bytes | 200 bytes | Mean | Improvement from previous |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 6.54674 | 6.00673 | 5.50909 | 6.02085 | |
| 2 | 6.57722 | 6.03941 | 5.54912 | 6.05525 | −0.03440 |
| 3 | 6.57267 | 6.03702 | 5.54277 | 6.05082 | +0.00443 |
| 4 | 6.57128 | 6.03471 | 5.54058 | 6.04886 | +0.00196 |

Values are raw bits per byte, lower is better. At 200 bytes the same kernel required 6.02000 with a uniform distance and 5.58286 with the private distance. Borrowing useful weights helped on that comparison. The first-generation weights already helped more than the final weights.

## What the 16 seeds represent

There was exactly **one distinct pooled vector in each generation** across all sixteen native runs. This follows from the raw lag correlations in [the generator](../fusion/generate.c). Each home contributes a running average of its squared lag correlations, normalized by the largest correlation of each visit. The base prediction enters the separate residual estimate. The pooled raw calculation has no seed input. Once the native readout was removed, every seed reproduced one identical sequence of four learning curves. A seed confidence interval on this sequence would be misleading.

| Relative mass moved between generations | 1 to 2 | 2 to 3 | 3 to 4 |
| --- | ---: | ---: | ---: |
| Total variation before quantization | 5.97% | 2.90% | 1.70% |
| Total variation after quantization | 5.86% | 2.34% | 0.78% |
| Integer distance units moved out of 256 | 15 | 6 | 2 |

The learned weights changed less at each pass even before rounding. A shrinking change is consistent with averaging. It does not establish that no useful knowledge remains. Quantization reduced the final change further.

| Destination | G1 | G2 | G3 | G4 |
| --- | ---: | ---: | ---: | ---: |
| Speech | 7.66036 | 7.67122 | 7.67013 | 7.67009 |
| ECG | 5.12342 | 5.19303 | 5.17902 | 5.17620 |
| EEG | 4.62380 | 4.70705 | 4.69109 | 4.69221 |
| Weather | 4.54068 | 4.58977 | 4.57824 | 4.57150 |
| Microscopy | 4.42835 | 4.53110 | 4.51754 | 4.51354 |
| Astronomy | 5.87339 | 5.84554 | 5.85748 | 5.85536 |
| Seismogram | 8.00897 | 8.00851 | 8.00633 | 8.00464 |
| Satellite | 6.86965 | 6.87583 | 6.87581 | 6.87351 |
| Multilingual | 7.05905 | 7.07518 | 7.08172 | 7.08267 |

The rows are equal-weight means of the three cumulative prefix rates. Removing each destination once from the aggregate gave adjacent improvement ranges [−0.04218, −0.02585], [+0.00299, +0.00648] and [+0.00136, +0.00234]. These are sensitivity ranges on fixed data. None of these omissions reversed the first loss. No newcomer, retention or replication result follows from this intervention.

## Reproduction and additional work

The [script](history.py) reused identical inputs once per unique metric. Four metrics on 18 fragments gave 72 evaluations. It priced 3,686,400 forecasts, with 92,102,400 eligible historical pairs, 103,564,800 pair distances including block padding, and 473,702,400 kernel terms. The check took 4.88 CPU seconds and 4.90 elapsed seconds, with no extra native training or recipient steps.

From `mind` using the [screen setup](README.md), run the following commands.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m unittest discover -s tests -p test_history.py
python3 -m neighborhood.history
```

With the [receipt](results/history.json) present, this checks the [cumulative losses](results/history.npz), prior digests and both selection procedures offline. The archive axes are unique metric in lexicographic order, home, support or query, prefix, and neutral kernel. In a separate checkout with the input streams available, move both history files out of the results folder before invoking the command to repeat the computation. For a full repeat of the main screen, move both history files before remeasurement since its summary binds timings.

The next [source exclusion experiment](../coalition/SCREEN.md) tests whether pooling loses useful specialization and separates selection among foreign contributors from reusing a destination's own prior.
