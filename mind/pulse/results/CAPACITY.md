# How much could perfect selection recover?

**The full-policy ceiling is below 2%. Omit this family.**
On previously examined queries the judge sees all outcomes and can pick any one of 135 policies fitted without the destination. It takes the cheapest complete trajectory, including the private filter updates under that policy. Only this column and the [Pulse comparison](RESULTS.md) can rule out this family under the [protocol](../SCREEN.md).

The second column lets the judge switch between independently maintained experts every 16 bits. The third does so every bit. Each expert retains its own shadow history. These choices can use the answers. The final column rounds the two outcome maxima back to one probability distribution. These diagnostics give no learner access to answers.

## Charged savings with free fallback

Each visit retains the cheaper of the indicated price and the best complete original path among 377 options. Each omission removes one destination from scoring. The 16 seeds repeat the same nine envelopes.

| Omitted | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| None | 0.00000000% | 0.00000000% | 0.16344032% | 0.00000000% |
| Speech | 0.00000000% | 0.00000000% | 0.18504423% | 0.00000000% |
| ECG | 0.00000000% | 0.00000000% | 0.18330043% | 0.00000000% |
| EEG | 0.00000000% | 0.00000000% | 0.18361016% | 0.00000000% |
| Weather | 0.00000000% | 0.00000000% | 0.18322036% | 0.00000000% |
| Microscopy | 0.00000000% | 0.00000000% | 0.18284544% | 0.00000000% |
| Astronomy | 0.00000000% | 0.00000000% | 0.18387925% | 0.00000000% |
| Seismogram | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Satellite | 0.00000000% | 0.00000000% | 0.18412348% | 0.00000000% |
| Multilingual | 0.00000000% | 0.00000000% | 0.18347964% | 0.00000000% |

## Price floors in bits per query

| Home | Whole | 16 bits | Per bit | Normalized |
|---|---:|---:|---:|---:|
| Speech | 1489.21649679 | 1427.06457146 | 1251.72095158 | 1493.84329719 |
| ECG | 1130.83552707 | 1093.78661159 | 969.36204260 | 1181.23371147 |
| EEG | 1212.72957823 | 1176.34922468 | 1038.79280929 | 1255.30324179 |
| Weather | 1103.70297650 | 1050.20370252 | 926.01630847 | 1141.49527905 |
| Microscopy | 806.73240368 | 792.04728112 | 694.92037722 | 879.55600410 |
| Astronomy | 1320.62281331 | 1229.46868533 | 972.67659318 | 1303.56887159 |
| Seismogram | 1613.35524727 | 1556.10569178 | 1339.29230436 | 1608.89270464 |
| Satellite | 1272.32230668 | 1235.14575728 | 1132.77067142 | 1286.03416528 |
| Multilingual | 1174.86525085 | 1144.32452083 | 1032.96984471 | 1199.34552310 |

The judge adds exact binary64 wire prices as integers in units of 2⁻⁴⁹ bits. It deducts 0.000001 bits per visit for aggregate pricing error and rounds down. Private replay verifies the prices with a second summation. The envelope covers these specific fitted policies on this sample. It does not constrain all possible representations, training objectives or observations.
