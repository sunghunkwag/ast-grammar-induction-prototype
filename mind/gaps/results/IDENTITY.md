# How much of the prediction problem is choosing among repeat values?

Even perfect choice among equally frequent values with two or more previous occurrences has a conservative wire ceiling of **1.257633%**, below the 2% gate.

Hold the Neutral probability of each exact previous count fixed. Within one class of counts at a time, give its entire probability to the true value. Multiple means a previous count of at least two, Singleton exactly one and Unseen zero. Elsewhere leave the distribution untouched. This [explanatory bound](../IDENTITY.md) cannot approve a learner. Gaps itself also changes count probabilities.

Each percentage is a ceiling with free Base fallback. Grant free choice of width per query except in rows fixing the width. Remove destinations from scoring alone. For an incomplete final word allow probability one. Wire limits include the [rounding allowance](../../copula/results/WIRE.md) conditional on the one-unit tolerances.

| Scope | Multiple ideal | Multiple wire | Singleton ideal | Singleton wire | Unseen ideal | Unseen wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 0.839258% | 1.257633% | 0.370434% | 0.972959% | 12.240568% | 12.293041% |
| Omit Speech | 0.944009% | 1.414603% | 0.416670% | 1.092623% | 12.267265% | 12.322771% |
| Omit ECG | 0.940478% | 1.409312% | 0.415111% | 1.090304% | 12.641274% | 12.695744% |
| Omit EEG | 0.942657% | 1.412577% | 0.416073% | 0.983940% | 12.401110% | 12.453674% |
| Omit Weather | 0.939954% | 1.365776% | 0.347492% | 0.930411% | 12.522399% | 12.566440% |
| Omit Microscopy | 0.938205% | 1.405907% | 0.414108% | 1.087669% | 13.247461% | 13.295490% |
| Omit Astronomy | 0.711957% | 1.084911% | 0.387856% | 0.955440% | 12.046452% | 12.102071% |
| Omit Seismogram | 0.287143% | 0.630246% | 0.097882% | 0.627623% | 11.162556% | 11.219593% |
| Omit Satellite | 0.947527% | 1.333289% | 0.418223% | 0.957071% | 11.769937% | 11.822757% |
| Omit Multilingual | 0.895349% | 1.254393% | 0.418038% | 1.027608% | 12.085432% | 12.137703% |
| Width 2 | 0.000000% | 0.059118% | 0.000000% | 0.000000% | 0.000000% | 0.000000% |
| Width 3 | 0.003367% | 0.155724% | 0.000000% | 0.000000% | 0.000000% | 0.000000% |
| Width 4 | 0.266738% | 0.402708% | 0.000000% | 0.021474% | 0.000000% | 0.043792% |
| Width 5 | 0.586234% | 0.702275% | 0.000000% | 0.049110% | 0.000000% | 0.100825% |
| Width 6 | 0.419646% | 0.546439% | 0.166629% | 0.309312% | 0.260100% | 0.416700% |
| Width 7 | 0.070241% | 0.219449% | 0.284183% | 0.419912% | 1.114758% | 1.355184% |
| Width 8 | 0.253024% | 0.597556% | 0.276656% | 0.701814% | 3.386103% | 3.909658% |
| Width 9 | 0.000000% | 0.000000% | 0.000000% | 0.128516% | 5.199716% | 5.660946% |
| Width 10 | 0.000000% | 0.000000% | 0.000000% | 0.033759% | 6.477139% | 6.858382% |
| Width 11 | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 8.392098% | 8.652981% |
| Width 12 | 0.000000% | 0.000000% | 0.000000% | 0.000780% | 8.236969% | 8.507533% |
| Width 13 | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 10.725744% | 10.873651% |
| Width 14 | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 10.854129% | 10.994012% |
| Width 15 | 0.000000% | 0.000037% | 0.000000% | 0.018254% | 11.863585% | 11.939781% |
| Width 16 | 0.000000% | 0.115462% | 0.060168% | 0.382304% | 10.072983% | 10.261687% |
| Width 17 | 0.000000% | 0.139272% | 0.000000% | 0.139272% | 12.237051% | 12.289770% |

## Neutral at support-selected widths

The sums below reuse each query once for every historical panel. Count is the ideal cost of the realized count. Identity is the remaining cost of the true word given that count. Both are in bits. A tie means at least two candidates shared that count. Wide alphabets can make revealing an unseen identity equivalent to supplying almost the entire answer. None of the limits quantifies learnability.

| Home | Class | Complete | Ties | Count | Identity |
| --- | --- | ---: | ---: | ---: | ---: |
| All | Multiple | 5,208 | 2,904 | 17517.0636 | 4306.4438 |
| All | Singleton | 1,736 | 1,736 | 4147.2013 | 6852.9453 |
| All | Unseen | 4,256 | 4,256 | 2660.7604 | 35308.7353 |
| Speech | Multiple | 0 | 0 | 0.0000 | 0.0000 |
| Speech | Singleton | 168 | 168 | 457.9886 | 761.5586 |
| Speech | Unseen | 632 | 632 | 198.1011 | 6704.6857 |
| ECG | Multiple | 144 | 144 | 513.4390 | 331.9600 |
| ECG | Singleton | 160 | 160 | 367.9693 | 589.5036 |
| ECG | Unseen | 496 | 496 | 225.3937 | 3866.9400 |
| EEG | Multiple | 48 | 40 | 237.9338 | 62.1683 |
| EEG | Singleton | 144 | 144 | 337.5437 | 686.2312 |
| EEG | Unseen | 608 | 608 | 228.7988 | 5384.0373 |
| Weather | Multiple | 240 | 64 | 1125.2131 | 181.0180 |
| Weather | Singleton | 160 | 160 | 460.9248 | 710.8834 |
| Weather | Unseen | 400 | 400 | 140.1228 | 3848.1711 |
| Microscopy | Multiple | 1,240 | 656 | 2460.0985 | 328.9874 |
| Microscopy | Singleton | 168 | 168 | 334.2779 | 170.7955 |
| Microscopy | Unseen | 192 | 192 | 262.3685 | 906.4780 |
| Astronomy | Multiple | 1,216 | 936 | 4248.4011 | 1372.3011 |
| Astronomy | Singleton | 168 | 168 | 409.7856 | 508.6023 |
| Astronomy | Unseen | 216 | 216 | 207.1536 | 1234.2474 |
| Seismogram | Multiple | 328 | 120 | 1355.5515 | 383.4513 |
| Seismogram | Singleton | 336 | 336 | 572.8580 | 1957.4469 |
| Seismogram | Unseen | 936 | 936 | 759.4416 | 7361.2946 |
| Satellite | Multiple | 840 | 400 | 3091.9832 | 733.5726 |
| Satellite | Singleton | 232 | 232 | 532.6551 | 980.9284 |
| Satellite | Unseen | 528 | 528 | 474.0041 | 4270.1085 |
| Multilingual | Multiple | 1,152 | 544 | 4484.4434 | 912.9854 |
| Multilingual | Singleton | 200 | 200 | 673.1984 | 486.9955 |
| Multilingual | Unseen | 248 | 248 | 165.3761 | 1732.7727 |

## Realized values with an equal-count competitor

Pooled across the same 72 choices. Show every observed prior count.

| Previous count | Complete | Ties |
| ---: | ---: | ---: |
| 0 | 4,256 | 4,256 |
| 1 | 1,736 | 1,736 |
| 2 | 864 | 824 |
| 3 | 600 | 512 |
| 4 | 456 | 328 |
| 5 | 368 | 200 |
| 6 | 328 | 192 |
| 7 | 304 | 144 |
| 8 | 288 | 144 |
| 9 | 272 | 176 |
| 10 | 240 | 160 |
| 11 | 192 | 96 |
| 12 | 160 | 40 |
| 13 | 160 | 32 |
| 14 | 136 | 32 |
| 15 | 96 | 0 |
| 16 | 96 | 0 |
| 17 | 96 | 0 |
| 18 | 72 | 16 |
| 19 | 64 | 8 |
| 20 | 64 | 0 |
| 21 | 56 | 0 |
| 22 | 40 | 0 |
| 23 | 40 | 0 |
| 24 | 32 | 0 |
| 25 | 24 | 0 |
| 26 | 16 | 0 |
| 27 | 16 | 0 |
| 28 | 16 | 0 |
| 29 | 16 | 0 |
| 30 | 16 | 0 |
| 31 | 8 | 0 |
| 32 | 8 | 0 |
| 33 | 8 | 0 |
| 34 | 8 | 0 |
| 35 | 8 | 0 |
| 36 | 8 | 0 |
| 37 | 8 | 0 |
| 38 | 8 | 0 |
| 39 | 8 | 0 |
| 40 | 8 | 0 |

Exact count replay matched [Neutral and coverage](FACTORS.md) at all 72 selected widths. [All widths](diagnostic.npz) · [Joint cost](diagnostic.json) · [Computation](../identity.py)
