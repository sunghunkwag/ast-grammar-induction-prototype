# Do single-fragment updates work better at home?

The [local-specificity hypothesis](../ALIGNMENT.md) **passed**. This secondary comparison was registered during the main run before opening prices. It uses only the original 1,024 historical bytes per home. No query observations entered this comparison.

## One historical step ahead

Train on one 128-byte fragment and evaluate on the next in each destination. Positive savings mean lower loss than the private baseline. Positive slope means a sufficiently small positive multiple of that update helps in the ideal unrounded model. Overshoots have positive slope and strictly higher ideal loss at the fitted scale. Grid wins count actual wire improvements.

| Method | Tests | Positive slopes | Overshoots | Grid wins | Mean slope | Ideal savings | Grid savings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Local | 63 | 58 | 7 | 51 | +0.145324 | +0.101169 | +0.101168 |
| Foreign | 504 | 339 | 117 | 222 | +0.028126 | -0.003041 | -0.003041 |
| Local shuffled | 63 | 42 | 13 | 29 | +0.016262 | -0.009401 | -0.009400 |
| Foreign shuffled | 504 | 261 | 121 | 140 | +0.001761 | -0.023153 | -0.023153 |
| Pooled foreign | 63 | 61 | 8 | 53 | +0.140399 | +0.093139 | +0.093139 |

Prices and derivatives use bits per byte. Foreign means average losses of separate equal-volume fits. Pooled foreign has eight times the training data. The three registered contrasts must all be positive in aggregate and with any destination omitted.

| Omitted | Local saving | Local minus foreign | Positive slope rate gap |
| --- | ---: | ---: | ---: |
| None | +0.101168 | +0.104209 | +24.80% |
| Speech | +0.106955 | +0.109105 | +25.22% |
| ECG | +0.104921 | +0.109172 | +25.22% |
| EEG | +0.099931 | +0.106507 | +25.00% |
| Weather | +0.096298 | +0.099179 | +22.99% |
| Microscopy | +0.091238 | +0.095675 | +23.44% |
| Astronomy | +0.106259 | +0.108215 | +23.88% |
| Seismogram | +0.119076 | +0.118819 | +28.57% |
| Satellite | +0.102375 | +0.105927 | +25.00% |
| Multilingual | +0.083457 | +0.085284 | +23.88% |

## Savings by source and destination

Rows train the single matrix. Columns receive it one fragment later. Bold cells stay within home.

| Source | Speech | ECG | EEG | Weather | Microscopy | Astronomy | Seismogram | Satellite | Multilingual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | **+0.0549** | +0.0041 | +0.0782 | -0.0418 | -0.0030 | -0.0270 | -0.0268 | -0.0397 | +0.0086 |
| ECG | -0.0048 | **+0.0711** | +0.0910 | +0.0310 | +0.0308 | -0.0041 | -0.0219 | -0.0289 | -0.0146 |
| EEG | +0.0367 | +0.0410 | **+0.1111** | +0.0087 | +0.0281 | -0.0285 | -0.0449 | +0.0192 | +0.0027 |
| Weather | +0.0173 | +0.0227 | +0.0617 | **+0.1401** | -0.0043 | +0.0014 | -0.0298 | -0.0085 | -0.0149 |
| Microscopy | +0.0059 | +0.0211 | +0.0415 | +0.0224 | **+0.1806** | -0.0004 | -0.0113 | +0.1209 | -0.0387 |
| Astronomy | -0.0247 | +0.0005 | -0.0959 | -0.0290 | -0.0052 | **+0.0604** | -0.0303 | +0.0394 | +0.0017 |
| Seismogram | -0.0517 | -0.0296 | -0.0697 | -0.0067 | -0.0147 | -0.0440 | **-0.0421** | -0.1109 | -0.0555 |
| Satellite | -0.0125 | -0.0003 | +0.0647 | +0.0081 | +0.0539 | +0.0287 | -0.0401 | **+0.0915** | +0.0085 |
| Multilingual | -0.0476 | -0.0064 | +0.0304 | -0.0273 | -0.0206 | -0.0199 | -0.0304 | +0.0169 | **+0.2429** |

## Increasing the distance

Each row includes all forward pairs at a fixed separation in units of 128 bytes. These overlapping observations are descriptive.

| Distance | Pairs per home | Local | Foreign | Pooled foreign | Local minus foreign | Slope rate gap |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 7 | +0.101168 | -0.003041 | +0.093139 | +0.104209 | +24.80% |
| 2 | 6 | +0.119261 | -0.001985 | +0.085444 | +0.121246 | +27.31% |
| 3 | 5 | +0.090950 | +0.001527 | +0.097792 | +0.089423 | +35.00% |
| 4 | 4 | +0.111880 | -0.000175 | +0.103144 | +0.112055 | +22.92% |
| 5 | 3 | +0.093603 | -0.001465 | +0.089749 | +0.095068 | +18.52% |
| 6 | 2 | +0.159697 | +0.006377 | +0.118623 | +0.153320 | +28.47% |
| 7 | 1 | +0.086193 | +0.001741 | +0.122454 | +0.084451 | +27.78% |

The useful direction is the sign of the integer inner product of the historical matrix with the next fragment’s negative loss gradient at zero. The real-valued logistic loss is convex on each ray. These explanatory derivatives require the answers and never affect a forecast. Ordered axis shuffling uses one fixed permutation for all comparisons.

Production used 4.91 CPU seconds and 4.95 elapsed seconds. It included 63 single-source solves, 252 forward comparisons of 20 forecasts each and 5,160,960 priced codes. The pooled matrices came from the primary fit archive.
