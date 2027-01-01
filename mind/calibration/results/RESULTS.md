# Reliability and disagreement

Use the [protocol](../SCREEN.md) and [interpretation](../README.md) with these numbers. All data are from the same nine familiar streams. Raw cumulative rates favor lower values. Every support selection is frozen before any query observation.

## Support-selected raw loss in bits per byte

| Options | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.41086 | 6.15929 | 5.78757 |
| Delayed AdaGrad | 6.30753 | 6.01765 | 5.61057 |
| Native | 6.30880 | 6.01825 | 5.61023 |
| Reference | 6.21078 | 5.96042 | 5.56830 |
| Expanded | 6.20119 | 5.96280 | 5.57113 |
| Matched shuffle | 6.21118 | 5.95867 | 5.56804 |
| Fresh reference | 6.30272 | 6.18546 | 5.77421 |
| Fresh expanded | 6.26342 | 6.16402 | 5.75750 |
| Fresh shuffle | 6.30548 | 6.18032 | 5.76602 |
| Confidence only | 6.31358 | 6.03463 | 5.62243 |
| Local | 6.21347 | 5.96333 | 5.56969 |
| Two local | 6.20109 | 5.95945 | 5.57249 |
| Foreign | 6.30309 | 6.02566 | 5.61638 |
| Local and foreign | 6.19890 | 5.97248 | 5.57746 |
| Permuted | 6.30700 | 6.02365 | 5.61636 |
| Local and permuted | 6.23006 | 5.96621 | 5.57283 |

## Savings relative to the charged pool denominator

Positive estimates favor the first procedure. Intervals use Student t on 16 paired seed percentages or eight means of seeds sharing the same foreign training segments. The sensitivity range drops each destination once. These intervals condition on the homes and do not account for repeated exploration.

### Choosing with hindsight

| Pair | Savings | Seed interval | Panel interval | Drop one home | Seed wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Expanded vs Reference | +0.014839% | [+0.00772, +0.02195] | [+0.00506, +0.02461] | [+0.01196, +0.01683] | 16 |
| Expanded vs Matched shuffle | -0.001486% | [-0.01391, +0.01092] | [-0.01527, +0.01228] | [-0.00456, +0.00291] | 8 |
| Expanded vs Pool | +0.728878% | [+0.69351, +0.76421] | [+0.68926, +0.76847] | [+0.66803, +0.79062] | 16 |
| Expanded vs Delayed AdaGrad | +0.197539% | [+0.16057, +0.23444] | [+0.16148, +0.23354] | [+0.16904, +0.21566] | 16 |
| Expanded vs Native | +0.193912% | [+0.15843, +0.22934] | [+0.15844, +0.22933] | [+0.16702, +0.21160] | 16 |
| Fresh expanded vs Fresh reference | +0.077391% | [+0.06106, +0.09372] | [+0.05421, +0.10056] | [+0.06317, +0.08777] | 16 |
| Fresh expanded vs Fresh shuffle | +0.048965% | [+0.02860, +0.06931] | [+0.02309, +0.07483] | [+0.03842, +0.05909] | 14 |
| Local and foreign vs Two local | +0.003802% | [-0.00635, +0.01394] | [-0.00991, +0.01751] | [-0.00253, +0.01057] | 7 |
| Local and foreign vs Local and permuted | -0.000566% | [-0.01880, +0.01764] | [-0.01993, +0.01877] | [-0.00415, +0.00728] | 7 |
| Local and foreign vs Local | -0.001868% | [-0.01326, +0.00951] | [-0.01829, +0.01454] | [-0.00925, +0.00364] | 5 |
| Local and foreign vs Foreign | +0.139148% | [+0.11173, +0.16652] | [+0.11003, +0.16822] | [+0.11421, +0.15575] | 16 |
| Foreign vs Local | -0.141017% | [-0.16602, -0.11598] | [-0.16706, -0.11493] | [-0.16140, -0.11057] | 0 |
| Foreign vs Permuted | -0.005638% | [-0.02138, +0.01009] | [-0.01811, +0.00681] | [-0.01593, -0.00110] | 7 |
| Foreign vs Confidence only | +0.033887% | [+0.02473, +0.04303] | [+0.02483, +0.04292] | [+0.02447, +0.03985] | 16 |
| Local vs Confidence only | +0.174904% | [+0.14491, +0.20485] | [+0.14581, +0.20395] | [+0.14790, +0.19436] | 16 |
| Confidence only vs Native | -0.009799% | [-0.02006, +0.00047] | [-0.01815, -0.00144] | [-0.02944, -0.00153] | 5 |

### Choosing on the earlier support

| Pair | Savings | Seed interval | Panel interval | Drop one home | Seed wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Expanded vs Reference | -0.008496% | [-0.02065, +0.00364] | [-0.02155, +0.00454] | [-0.01122, -0.00275] | 7 |
| Expanded vs Matched shuffle | -0.009270% | [-0.02190, +0.00334] | [-0.01950, +0.00094] | [-0.01233, -0.00345] | 5 |
| Expanded vs Pool | +0.649757% | [+0.60560, +0.69387] | [+0.59851, +0.70096] | [+0.60095, +0.71063] | 16 |
| Expanded vs Delayed AdaGrad | +0.118417% | [+0.07932, +0.15744] | [+0.07626, +0.16050] | [+0.08460, +0.13543] | 15 |
| Expanded vs Native | +0.117376% | [+0.07791, +0.15677] | [+0.07280, +0.16188] | [+0.08476, +0.13426] | 15 |
| Fresh expanded vs Fresh reference | +0.050176% | [+0.03278, +0.06758] | [+0.02826, +0.07209] | [+0.03931, +0.05940] | 15 |
| Fresh expanded vs Fresh shuffle | +0.025578% | [+0.00035, +0.05080] | [-0.00334, +0.05449] | [+0.01713, +0.03350] | 12 |
| Local and foreign vs Two local | -0.014937% | [-0.03191, +0.00202] | [-0.03858, +0.00869] | [-0.02487, -0.00672] | 5 |
| Local and foreign vs Local and permuted | -0.013902% | [-0.03524, +0.00741] | [-0.03713, +0.00930] | [-0.01811, -0.00788] | 5 |
| Local and foreign vs Local | -0.023330% | [-0.03804, -0.00864] | [-0.04178, -0.00489] | [-0.03055, -0.01821] | 5 |
| Local and foreign vs Foreign | +0.116824% | [+0.08436, +0.14924] | [+0.07573, +0.15786] | [+0.08313, +0.13637] | 15 |
| Foreign vs Local | -0.140154% | [-0.16757, -0.11270] | [-0.17424, -0.10603] | [-0.16153, -0.10414] | 0 |
| Foreign vs Permuted | -0.000057% | [-0.01217, +0.01203] | [-0.01207, +0.01194] | [-0.00539, +0.00733] | 7 |
| Foreign vs Confidence only | +0.018177% | [+0.00556, +0.03077] | [+0.00532, +0.03101] | [+0.01346, +0.02356] | 12 |
| Local vs Confidence only | +0.158332% | [+0.12567, +0.19092] | [+0.12631, +0.19029] | [+0.12340, +0.17780] | 16 |
| Confidence only vs Native | -0.036647% | [-0.04987, -0.02341] | [-0.04660, -0.02668] | [-0.05619, -0.02774] | 0 |

## Destinations

The first savings column is the implementation gate in hindsight. The remaining savings use earlier support only. The final count compares complete decoded trajectories chosen from the expanded and reference sets.

| Home | Opportunity | Expanded vs reference | Fresh expanded vs reference | Local and foreign vs two local | Changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.005653% | -0.012961% | +0.030946% | -0.009724% | 6 |
| ECG | +0.033228% | +0.012166% | +0.090554% | -0.011576% | 5 |
| EEG | +0.037508% | +0.013388% | +0.127455% | +0.046133% | 15 |
| Weather | +0.038617% | +0.008466% | +0.043793% | +0.067232% | 1 |
| Microscopy | +0.001242% | -0.021081% | +0.008121% | -0.047846% | 9 |
| Astronomy | +0.008093% | -0.014252% | +0.136468% | -0.007563% | 8 |
| Seismogram | +0.000000% | -0.006575% | -0.018594% | -0.016756% | 3 |
| Satellite | +0.008515% | -0.054184% | +0.038428% | -0.072187% | 12 |
| Multilingual | +0.003393% | +0.000000% | +0.000000% | -0.080288% | 0 |
