# What if the graph can change at every group?

The [post hoc extension](../ADAPTIVE.md) gives the judge every answer and lets it choose a separate graph for each complete group at each width. It retains all private conditional counts across changes. Each graph stays fixed within its group.

The wire upper bound is **1.99811008%** of the original charge. Even this relaxation falls short of 2% on the pooled sample. No new learner is evaluated. These limits do not cover different counts, group alignment, within-group changes or arbitrary mixture updates.

## Upper limits on charged savings

Each visit has free fallback to the best of the original 338 paths. The ideal column ignores both stages of wire rounding. The primary column allows one wire unit of final error from the exact posterior, as checked on the actual paths. The nearest column requires exact nearest rounding and is only a sensitivity calculation. Width priors can vary by query but stay fixed before the likelihood updates.

| Omission | Ideal % | One unit % | Nearest % | One unit below 2% | Nearest below 2% |
|---|---:|---:|---:|---|---|
| None | 1.43947319 | 1.99811008 | 1.77618461 | yes | yes |
| Speech | 1.39624789 | 1.89920534 | 1.69896182 | yes | yes |
| ECG | 1.61438774 | 2.24090621 | 1.99201394 | no | yes |
| EEG | 1.61711563 | 2.24469275 | 1.99537991 | no | yes |
| Weather | 1.58333456 | 2.11754940 | 1.90554132 | no | yes |
| Microscopy | 1.61038055 | 2.23534389 | 1.98706941 | no | yes |
| Astronomy | 1.42075850 | 1.95384616 | 1.74229499 | yes | yes |
| Seismogram | 0.99845895 | 1.50168667 | 1.30209304 | yes | yes |
| Satellite | 1.19018713 | 1.71987393 | 1.50893399 | yes | yes |
| Multilingual | 1.51779247 | 2.06188827 | 1.84593018 | no | yes |

## Price floors in bits

For each width the first number is the ideal lower price and the second allows width rounding. Both round down to whole bits after multiplying every complete group likelihood. The last column includes the primary final rounding correction. Tails are free.

| Home | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Mixed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Speech | 1551 / 1551 | 1519 / 1519 | 1456 / 1456 | 1409 / 1409 | 1286 / 1286 | 1235 / 1235 | 1082 / 1081 | 1013.38867 |
| ECG | 1335 / 1335 | 1483 / 1483 | 1169 / 1168 | 1366 / 1366 | 1190 / 1190 | 1255 / 1255 | 893 / 892 | 836.20117 |
| EEG | 1138 / 1138 | 1154 / 1154 | 1138 / 1138 | 1211 / 1211 | 1157 / 1157 | 1125 / 1125 | 856 / 856 | 802.45117 |
| Weather | 1239 / 1239 | 1183 / 1183 | 1117 / 1117 | 1215 / 1215 | 1159 / 1159 | 1070 / 1070 | 787 / 787 | 737.76367 |
| Microscopy | 1532 / 1532 | 1464 / 1464 | 1241 / 1241 | 1391 / 1391 | 1084 / 1084 | 1169 / 1169 | 366 / 366 | 343.07617 |
| Astronomy | 1545 / 1544 | 1529 / 1529 | 1356 / 1355 | 1369 / 1368 | 1199 / 1199 | 1105 / 1105 | 813 / 813 | 762.13867 |
| Seismogram | 1553 / 1553 | 1526 / 1526 | 1439 / 1439 | 1331 / 1330 | 1250 / 1250 | 1246 / 1246 | 1102 / 1102 | 1033.07617 |
| Satellite | 1566 / 1565 | 1501 / 1501 | 1266 / 1266 | 1368 / 1367 | 1221 / 1220 | 1150 / 1149 | 833 / 832 | 779.95117 |
| Multilingual | 1505 / 1505 | 1433 / 1433 | 990 / 990 | 1260 / 1259 | 1052 / 1052 | 1115 / 1115 | 709 / 709 | 664.63867 |

## Checks

Two optimizers agreed on all 24,723 group maxima and all 126 price floors. The ideal results also agree within the explicit rounding intervals from [the earlier bound](DIAGNOSTIC.md). Every primary lower price was checked against Replay and all 135 foreign paths. The [receipt](adaptive.json) contains aggregate prices and digests. Private observations are required to recompute the maxima. Both calculations together used 2.710 CPU seconds in 2.742 elapsed seconds including input checks.
