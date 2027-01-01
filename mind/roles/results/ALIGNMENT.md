# Excluding eight of the 64 lags

The [registered comparison](../ALIGNMENT.md) follows the [primary study](RESULTS.md). Each exclusion leaves 56 positions. Residue 0 removes positions 8, 16, …, 64. All conditions use exactly the same nine queries and eight historical panels. No support selection, native mixture or new data was involved.

## Equal-size lag removals

The specificity criterion was **met**. The table shows mean excess loss at 200 bytes relative to the unmodified dynamic predictor. Values are raw bits per byte. A positive entry means removal raised the cost.

| Stage | r = 0 | r = 1 | r = 2 | r = 3 | r = 4 | r = 5 | r = 6 | r = 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Positions | +1.088587 | +0.044199 | +0.009037 | +0.000327 | +0.005331 | -0.001097 | -0.007068 | -0.001984 |
| Cells | +1.075288 | +0.044164 | +0.009037 | -0.003356 | +0.005331 | -0.001097 | -0.007068 | -0.001984 |
| Refit | +1.122928 | +0.074205 | -0.000671 | -0.005751 | -0.000295 | +0.003346 | -0.012246 | +0.008501 |

## Paired contrasts

Each contrast subtracts the average excess of residues 1 through 7 from the excess of residue 0. Positive values mean that removing multiples of eight was more damaging. Prefixes are cumulative. Descriptive 95% t intervals use eight panel means, each pairing seeds eight apart. Omission ranges remove one home at a time. All panels share the same nine homes.

| Stage | Bytes | Mean | Panel 95% | Drop one home |
| --- | ---: | ---: | ---: | ---: |
| Positions | 25 | +0.282547 | [+0.20867, +0.35642] | [+0.189602, +0.328871] |
| Positions | 100 | +0.948894 | [+0.89701, +1.00077] | [+0.710971, +1.080750] |
| Positions | 200 | +1.081624 | [+1.05146, +1.11178] | [+0.875698, +1.214284] |
| Cells | 25 | +0.292605 | [+0.22790, +0.35731] | [+0.200514, +0.340187] |
| Cells | 100 | +0.939370 | [+0.88331, +0.99543] | [+0.692763, +1.070035] |
| Cells | 200 | +1.068855 | [+1.02938, +1.10833] | [+0.862347, +1.204641] |
| Refit | 25 | +0.312058 | [+0.25386, +0.37026] | [+0.201739, +0.355543] |
| Refit | 100 | +1.012521 | [+0.94508, +1.07996] | [+0.756619, +1.130602] |
| Refit | 200 | +1.113344 | [+1.06327, +1.16342] | [+0.891423, +1.246784] |

Both Positions and Refit must meet all four strict conditions at 200 bytes. Cells is shown for comparison.

| Stage | Zero uniquely largest | Mean > 0.10 | Panel lower > 0 | All omissions > 0 |
| --- | ---: | ---: | ---: | ---: |
| Positions | Yes | Yes | Yes | Yes |
| Cells | Yes | Yes | Yes | Yes |
| Refit | Yes | Yes | Yes | Yes |

## Decomposition of the final contrast

The first term changes only positions. The next two terms are the additional effects of updating the cell assignments and refitting the table, respectively. A negative term offsets cost. The terms sum to the Refit contrast before rounding.

| Bytes | Positions | Cell update | Table refit | Total |
| ---: | ---: | ---: | ---: | ---: |
| 25 | +0.282547 | +0.010059 | +0.019453 | +0.312058 |
| 100 | +0.948894 | -0.009524 | +0.073150 | +1.012521 |
| 200 | +1.081624 | -0.012768 | +0.044489 | +1.113344 |

## Destination contrasts

| Destination | Positions 25 | Positions 100 | Positions 200 | Cells 25 | Cells 100 | Cells 200 | Refit 25 | Refit 100 | Refit 200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.035423 | +0.668185 | +0.635991 | +0.035423 | +0.668275 | +0.638476 | +0.082358 | +0.648646 | +0.617728 |
| ECG | +0.874721 | +2.852280 | +2.694677 | +0.962017 | +2.912229 | +2.720918 | +1.194615 | +3.059734 | +2.888712 |
| EEG | -0.088046 | -0.105951 | +0.114671 | -0.088046 | -0.105951 | +0.114671 | -0.021523 | +0.304361 | +0.328604 |
| Weather | +0.038111 | +0.277824 | +0.319340 | +0.038111 | +0.275727 | +0.318292 | +0.011331 | +0.244679 | +0.282311 |
| Microscopy | +1.026099 | +2.079053 | +2.729025 | +1.029332 | +2.020012 | +2.695476 | +0.925250 | +2.056527 | +2.741591 |
| Astronomy | -0.074371 | +0.411659 | +0.551271 | -0.074371 | +0.417279 | +0.557863 | -0.035819 | +0.436033 | +0.566705 |
| Seismogram | -0.032071 | -0.011955 | +0.020338 | -0.032071 | -0.018947 | -0.017431 | +0.021047 | +0.067874 | +0.045831 |
| Satellite | +0.350237 | +1.443839 | +1.736013 | +0.350237 | +1.433785 | +1.736533 | +0.274747 | +1.379110 | +1.678392 |
| Multilingual | +0.412814 | +0.925112 | +0.933286 | +0.412814 | +0.851924 | +0.854899 | +0.356519 | +0.915722 | +0.870226 |

## Seed contrasts

| Seed | Positions 25 | Positions 100 | Positions 200 | Cells 25 | Cells 100 | Cells 200 | Refit 25 | Refit 100 | Refit 200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.186316 | +0.874508 | +1.061017 | +0.190287 | +0.870540 | +1.039846 | +0.202551 | +1.045961 | +1.138700 |
| 2 | +0.282756 | +1.063088 | +1.146567 | +0.273391 | +1.051865 | +1.132997 | +0.300782 | +1.163844 | +1.222908 |
| 3 | +0.442761 | +0.995438 | +1.112928 | +0.431824 | +0.954334 | +1.070922 | +0.355802 | +0.939363 | +1.091753 |
| 4 | +0.223393 | +0.937700 | +1.074525 | +0.265427 | +0.923203 | +1.075143 | +0.359464 | +1.032030 | +1.114451 |
| 5 | +0.331096 | +0.927086 | +1.054882 | +0.338633 | +0.918914 | +1.044672 | +0.206141 | +0.944137 | +1.052725 |
| 6 | +0.250051 | +0.904203 | +1.030948 | +0.232825 | +0.840053 | +0.985485 | +0.343334 | +0.919490 | +1.026061 |
| 7 | +0.192647 | +0.902253 | +1.093628 | +0.254151 | +0.965300 | +1.123506 | +0.366588 | +0.995980 | +1.121425 |
| 8 | +0.351351 | +0.986875 | +1.078495 | +0.354304 | +0.990753 | +1.078272 | +0.361804 | +1.059360 | +1.138733 |
| 9 | +0.186316 | +0.874508 | +1.061017 | +0.190287 | +0.870540 | +1.039846 | +0.202551 | +1.045961 | +1.138700 |
| 10 | +0.282756 | +1.063088 | +1.146567 | +0.273391 | +1.051865 | +1.132997 | +0.300782 | +1.163844 | +1.222908 |
| 11 | +0.442761 | +0.995438 | +1.112928 | +0.431824 | +0.954334 | +1.070922 | +0.355802 | +0.939363 | +1.091753 |
| 12 | +0.223393 | +0.937700 | +1.074525 | +0.265427 | +0.923203 | +1.075143 | +0.359464 | +1.032030 | +1.114451 |
| 13 | +0.331096 | +0.927086 | +1.054882 | +0.338633 | +0.918914 | +1.044672 | +0.206141 | +0.944137 | +1.052725 |
| 14 | +0.250051 | +0.904203 | +1.030948 | +0.232825 | +0.840053 | +0.985485 | +0.343334 | +0.919490 | +1.026061 |
| 15 | +0.192647 | +0.902253 | +1.093628 | +0.254151 | +0.965300 | +1.123506 | +0.366588 | +0.995980 | +1.121425 |
| 16 | +0.351351 | +0.986875 | +1.078495 | +0.354304 | +0.990753 | +1.078272 | +0.361804 | +1.059360 | +1.138733 |

These repeated home comparisons measure sensitivity to relative lag positions. They cannot distinguish file encoding from periodicity in the process, test absolute starting alignment, or establish generalization to new kinds.


## Replication and work

We reconstructed the original dynamic and excluded conditions, including exact historical tables, lag orders, evidence cells, fitted actions, all 288 path checks and 864 prefix prices. Each distinct historical panel was evaluated once and reused for its identical paired seed. The same primary count and strength functions were used.

The replay used 44,352 strength scores on 22,265,856 prior pairs, 200,392,704 past entries during reindexing and 50,761,728 mask forecasts. It priced 42,467,328 historical predictions to fit 648 tables. Evaluation priced 2,880,000 predictions across 1,800 paths. No extra native steps were taken. The run took 20.743 CPU seconds and 6.910 elapsed seconds including the primary archive check.

These results describe relative lag spacing. They cannot identify whether a periodicity is due to encoding or the underlying process. This test provides no evidence from new kinds and makes no change to the opportunity gate.

[Receipt](alignment.json) · [Compact paths and digests](alignment.npz) · [Analysis](../contrasts.py)
