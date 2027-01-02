# Where did the local fit gain its advantage?

This [post hoc analysis](../ATTRIBUTION.md) uses the same paired home queries. The foreign and Local fits already exist. Starting with the three foreign log parameters, substitute the local values one by one. The attribution averages the effect of each substitution over all six orders. The three contributions sum exactly to the local advantage. The one-at-a-time rows show direct effects with the other two parameters kept at their foreign values.

| Diagnostic | Parameters meeting it |
|---|---|
| Dominant local contribution on full query | Initial variance |
| Foreign contribution favored on full and late queries | None |

Dominance requires more than half the positive local advantage and a larger contribution than either alternative. A foreign contribution requires a negative effect from replacing it with its local counterpart. Every classification must survive each individual destination omission. Signs and comparisons use exact differences of archived prices.

## Bits saved per byte by local substitution

The full-query row overlaps the disjoint windows. The two descriptive 95% Student intervals use paired effects by destination and historical panel. These are dependent interventions on fixed models. They cannot establish which observations caused the parameters to differ.

| Effect | Bytes | Mean | Home 95% | Panel 95% | Drop one home | Positive / 9 |
|---|---|---:|---:|---:|---:|---:|
| All parameters | 1–25 | +0.0922488 | [-0.0585118, +0.2430095] | [+0.0735523, +0.1109454] | [+0.0571823, +0.1311652] | 7 |
| All parameters | 26–100 | +0.0615201 | [-0.0446662, +0.1677064] | [+0.0551159, +0.0679242] | [+0.0208507, +0.0788696] | 5 |
| All parameters | 101–200 | +0.0597011 | [-0.0092353, +0.1286374] | [+0.0562212, +0.0631809] | [+0.0379845, +0.0749254] | 7 |
| All parameters | 1–200 | +0.0644517 | [+0.0032361, +0.1256673] | [+0.0622561, +0.0666473] | [+0.0499403, +0.0770919] | 7 |
| Initial variance | 1–25 | +0.0910893 | [-0.0612347, +0.2434133] | [+0.0721540, +0.1100245] | [+0.0556192, +0.1318323] | 7 |
| Initial variance | 26–100 | +0.0507460 | [-0.0530136, +0.1545056] | [+0.0457634, +0.0557286] | [+0.0090427, +0.0636807] | 4 |
| Initial variance | 101–200 | +0.0392960 | [-0.0067939, +0.0853860] | [+0.0382430, +0.0403491] | [+0.0262621, +0.0520043] | 7 |
| Initial variance | 1–200 | +0.0500639 | [-0.0071739, +0.1073018] | [+0.0487212, +0.0514066] | [+0.0341390, +0.0608314] | 7 |
| Base noise | 1–25 | +0.0011455 | [-0.0034359, +0.0057269] | [+0.0008433, +0.0014477] | [-0.0006669, +0.0020721] | 4 |
| Base noise | 26–100 | +0.0116783 | [-0.0147200, +0.0380767] | [+0.0102414, +0.0131153] | [+0.0008115, +0.0159241] | 6 |
| Base noise | 101–200 | +0.0230013 | [-0.0216395, +0.0676420] | [+0.0200146, +0.0259880] | [+0.0038433, +0.0262758] | 6 |
| Base noise | 1–200 | +0.0160232 | [-0.0162451, +0.0482915] | [+0.0139600, +0.0180864] | [+0.0021426, +0.0183631] | 6 |
| Surprise response | 1–25 | +0.0000141 | [-0.0001649, +0.0001930] | [-0.0000102, +0.0000383] | [-0.0000170, +0.0000873] | 8 |
| Surprise response | 26–100 | -0.0009043 | [-0.0027007, +0.0008922] | [-0.0013199, -0.0004886] | [-0.0012767, -0.0002291] | 3 |
| Surprise response | 101–200 | -0.0025962 | [-0.0096779, +0.0044854] | [-0.0033400, -0.0018525] | [-0.0033840, +0.0004400] | 5 |
| Surprise response | 1–200 | -0.0016355 | [-0.0057946, +0.0025236] | [-0.0021604, -0.0011105] | [-0.0021702, +0.0001341] | 3 |
| Only initial variance | 1–25 | +0.0902884 | [-0.0631097, +0.2436865] | [+0.0711113, +0.1094654] | [+0.0549029, +0.1318158] | 7 |
| Only initial variance | 26–100 | +0.0515792 | [-0.0527486, +0.1559070] | [+0.0467215, +0.0564369] | [+0.0100364, +0.0650842] | 4 |
| Only initial variance | 101–200 | +0.0403492 | [-0.0084933, +0.0891916] | [+0.0389896, +0.0417088] | [+0.0258371, +0.0532350] | 7 |
| Only initial variance | 1–200 | +0.0508028 | [-0.0078205, +0.1094262] | [+0.0495440, +0.0520617] | [+0.0351887, +0.0619559] | 7 |
| Only base noise | 1–25 | +0.0002414 | [-0.0029116, +0.0033944] | [+0.0000232, +0.0004595] | [-0.0007129, +0.0011216] | 4 |
| Only base noise | 26–100 | +0.0129934 | [-0.0151290, +0.0411159] | [+0.0116764, +0.0143105] | [+0.0017583, +0.0179456] | 6 |
| Only base noise | 101–200 | +0.0244166 | [-0.0214633, +0.0702965] | [+0.0206154, +0.0282178] | [+0.0048999, +0.0279608] | 3 |
| Only base noise | 1–200 | +0.0171110 | [-0.0160682, +0.0502903] | [+0.0147223, +0.0194997] | [+0.0030202, +0.0196365] | 5 |
| Only surprise response | 1–25 | -0.0000352 | [-0.0002945, +0.0002241] | [-0.0000642, -0.0000063] | [-0.0000822, +0.0000654] | 6 |
| Only surprise response | 26–100 | -0.0010139 | [-0.0024931, +0.0004653] | [-0.0014359, -0.0005918] | [-0.0013611, -0.0005878] | 2 |
| Only surprise response | 101–200 | -0.0033359 | [-0.0109409, +0.0042691] | [-0.0041267, -0.0025450] | [-0.0038797, -0.0000462] | 4 |
| Only surprise response | 1–200 | -0.0020525 | [-0.0062345, +0.0021295] | [-0.0026041, -0.0015010] | [-0.0024575, -0.0002538] | 2 |

## Full query by destination

| Destination | Total | Initial variance | Base noise | Surprise response |
|---|---:|---:|---:|---:|
| Speech | +0.1805428 | +0.1774637 | +0.0004368 | +0.0026423 |
| ECG | -0.0036791 | -0.0072698 | +0.0037944 | -0.0002037 |
| EEG | +0.0245590 | +0.0281514 | -0.0026963 | -0.0008961 |
| Weather | +0.0179114 | +0.0206195 | -0.0023791 | -0.0003291 |
| Microscopy | +0.0949614 | +0.0922631 | +0.0030033 | -0.0003050 |
| Astronomy | +0.0091422 | +0.0085148 | -0.0000734 | +0.0007009 |
| Seismogram | +0.1704582 | +0.1553458 | +0.0150352 | +0.0000772 |
| Satellite | +0.1228389 | +0.0115628 | +0.1270680 | -0.0157919 |
| Multilingual | -0.0366698 | -0.0360759 | +0.0000198 | -0.0006137 |

Both engines reproduced the member and mixed forecasts. The original hashes and prices matched at masks 0 and 7 for every home and panel. The [archive](attribution.npz) contains only forecast hashes and prefix prices for 576 trajectories. Each engine used 14,745,600 width updates. No additional training or native steps. The [calculation](attribution.json) took 39.608 CPU seconds and 40.070 elapsed seconds. No hybrid can qualify.
