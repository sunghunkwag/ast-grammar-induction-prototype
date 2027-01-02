# What if a predictor cannot know the names of new blocks?

The [empirical joint estimate](DIAGNOSTIC.md) granted advance knowledge of which blocks appeared. This [post hoc analysis](../SYMMETRY.md) gives the judge the true equivalence class of each query. A model treating every sequence in that class equally has probability at most one divided by the class size. Its price is at least the base-two logarithm of that size. Every limit here applies to ideal probabilities under the specified symmetry.

* **Raw labels** allows arbitrary time dependence but treats raw block names as interchangeable. The same bound follows if first appearances are uniform among unseen blocks and repeats are given for free.
* **Order** treats permutations of the observed blocks equally. It can know their exact counts.
* **Raw + order** imposes both symmetries.
* **Tree labels** permits separate relabeling of each next coordinate within each transformed prefix. It requires less symmetry than treating every raw block as interchangeable.
* **Tree + order** also treats all block orders equally. Children with identical unordered count shapes can exchange places without creating a new count table.

## Charged upper limits

The judge takes the cheapest width and representation for each class, ignores partial tails, floors the price once per query, subtracts another millionth of a bit and gets free fallback to the 364 earlier paths. The numbers give percentages of the unchanged charge. No unseen data or fit enters the learner.

| Omitted | Raw labels | Order | Raw + order | Tree labels | Tree + order |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 5.8556638% | 6.3420854% | 0.0000000% | 10.8127219% | 0.6704433% |
| Speech | 6.1262317% | 5.8935316% | 0.0000000% | 10.5058213% | 0.7590640% |
| ECG | 6.4327867% | 6.8118879% | 0.0000000% | 11.2946944% | 0.7519108% |
| EEG | 5.9986337% | 6.5432104% | 0.0000000% | 10.9436817% | 0.7036099% |
| Weather | 5.8386630% | 6.4418963% | 0.0000000% | 10.9339597% | 0.6763748% |
| Microscopy | 6.3601383% | 7.0950755% | 0.0000000% | 11.5886384% | 0.7500445% |
| Astronomy | 5.2505604% | 6.3699513% | 0.0000000% | 10.5461398% | 0.5855720% |
| Seismogram | 5.6325376% | 5.4637325% | 0.0000000% | 10.0914838% | 0.5404122% |
| Satellite | 5.5378683% | 6.0370085% | 0.0000000% | 10.5343085% | 0.6713343% |
| Multilingual | 5.5189634% | 6.4056911% | 0.0000000% | 10.8610599% | 0.5945750% |

## How many blocks appeared only once?

Counts sum separately across nine queries. A singleton is a block seen exactly once within its query. A different reversible map cannot change that count.

| Raw bits | Blocks | Distinct | Singletons | Singleton share |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 1800 | 579 | 335 | 18.611% |
| 12 | 1197 | 801 | 621 | 51.880% |
| 16 | 900 | 653 | 533 | 59.222% |

## Best price in bits before flooring

| Home | Raw bits | Distinct | Singletons | Raw labels | Order | Raw + order | Tree labels | Tree + order | Ties, tree | Ties, tree + order |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 8 | 124 | 77 | 939.72315 | 1146.23005 | 1574.97240 | 286.34286 | 1381.13832 | 18 | 18 |
| Speech | 12 | 131 | 129 | 1568.96847 | 749.32842 | 1594.12394 | 843.42840 | 1491.49053 | 1 | 1 |
| Speech | 16 | 100 | 100 | 1599.89098 | 524.76499 | 1599.89098 | 1006.27596 | 1416.04054 | 9 | 9 |
| ECG | 8 | 76 | 53 | 590.07549 | 801.19811 | 1115.12958 | 217.56843 | 990.08684 | 6 | 6 |
| ECG | 12 | 100 | 78 | 1198.24222 | 707.10440 | 1471.98843 | 591.24666 | 1248.08640 | 9 | 9 |
| ECG | 16 | 79 | 62 | 1263.93215 | 501.01011 | 1443.58114 | 481.97114 | 914.51049 | 9 | 9 |
| EEG | 8 | 62 | 33 | 484.36971 | 750.21880 | 1047.07412 | 151.54888 | 878.01279 | 9 | 9 |
| EEG | 12 | 83 | 59 | 994.79326 | 670.60716 | 1351.33928 | 494.38145 | 1123.30891 | 3 | 3 |
| EEG | 16 | 66 | 43 | 1055.95276 | 483.17840 | 1312.15354 | 352.43668 | 767.37119 | 9 | 9 |
| Weather | 8 | 53 | 31 | 415.64118 | 609.75169 | 876.98726 | 168.54888 | 763.45094 | 6 | 18 |
| Weather | 12 | 67 | 41 | 803.21699 | 625.63588 | 1215.91622 | 420.67707 | 1023.79135 | 3 | 9 |
| Weather | 16 | 52 | 31 | 831.97080 | 446.76621 | 1133.79083 | 490.49811 | 907.43262 | 1 | 1 |
| Microscopy | 8 | 30 | 6 | 237.44855 | 806.50492 | 1019.70673 | 67.18948 | 869.10943 | 9 | 9 |
| Microscopy | 12 | 58 | 24 | 695.41504 | 632.79011 | 1175.75025 | 375.79290 | 997.99805 | 3 | 3 |
| Microscopy | 16 | 53 | 33 | 847.96966 | 447.11413 | 1143.41514 | 329.71693 | 757.07617 | 3 | 3 |
| Astronomy | 8 | 26 | 8 | 206.10442 | 777.80105 | 963.02130 | 56.01955 | 829.82060 | 9 | 9 |
| Astronomy | 12 | 88 | 65 | 1054.64200 | 686.95076 | 1400.02555 | 479.28628 | 1135.31223 | 3 | 3 |
| Astronomy | 16 | 87 | 74 | 1391.91761 | 511.76499 | 1513.97449 | 489.35361 | 920.25647 | 3 | 3 |
| Seismogram | 8 | 119 | 83 | 904.33947 | 1085.48715 | 1488.25152 | 289.51279 | 1321.49016 | 18 | 18 |
| Seismogram | 12 | 122 | 111 | 1461.37417 | 740.32842 | 1577.68704 | 790.14549 | 1446.92633 | 4 | 3 |
| Seismogram | 16 | 99 | 98 | 1583.89316 | 523.76499 | 1596.16637 | 1013.72883 | 1434.45439 | 9 | 9 |
| Satellite | 8 | 64 | 39 | 499.56208 | 852.32963 | 1159.72729 | 186.05865 | 1018.63340 | 6 | 1 |
| Satellite | 12 | 86 | 69 | 1030.70358 | 672.23009 | 1359.21095 | 562.06655 | 1182.86206 | 3 | 3 |
| Satellite | 16 | 68 | 56 | 1087.94984 | 473.23534 | 1302.04080 | 634.19911 | 1061.11090 | 3 | 3 |
| Multilingual | 8 | 25 | 5 | 198.25267 | 599.97165 | 778.14751 | 79.18948 | 677.16113 | 9 | 9 |
| Multilingual | 12 | 66 | 45 | 791.24043 | 585.41981 | 1150.93099 | 423.09854 | 983.76346 | 3 | 3 |
| Multilingual | 16 | 49 | 36 | 783.97411 | 380.85499 | 1011.85060 | 406.12357 | 764.63871 | 9 | 9 |

The first three costs are invariant across all 36 programs per width. For the two tree costs the judge compares every program. The ties count equal exact integer sizes. Models that use numeric distances or additional temporal information can lie outside these classes. A large ceiling can reflect the judge’s information and gives no causal result.

## Verification

Recursive counting and a second implementation agreed on five integer sizes for each of 972 representations. Synthetic tests enumerate all actions on small trees. The analysis took 3.895 CPU seconds over 3.952 elapsed seconds. The [receipt](symmetry.json) contains counts and prices. Computing the class sizes again requires the original observations. Public replay checks prices, ties, the raw label formula and charged comparisons.
