# How many switches could the comparison require?

At least one query would need **489 or more changes** within a width for 2% to remain possible under this bound. This grants every answer in advance, the best width and free fallback. It establishes a necessary condition for selecting among these histories. It provides no evidence that a causal predictor knows when or how to switch.

Switching means choosing a different regression setting from the last visit to the same position. The initial choice at each position is free. The cap applies to the total changes across positions within each width and query. Each regression keeps updating, even while unselected. The [protocol](../SWITCHES.md) uses the same spent queries, 233 Base paths and 16 paired seeds. The [wire relaxation](CAPACITY.md) is conditional on one code unit of final rounding error.

## First cap whose ceiling reaches 2%

The preceding column of savings refers to one fewer switch, or to unrestricted selection if the threshold remains unreachable. Coded includes the ideal length of describing a retrospective prescription, with the cap removed.

| Omit | Cap | Preceding | At cap | Coded |
| --- | ---: | ---: | ---: | ---: |
| None | 489 | 1.99964329% | 2.00106185% | 0.00000000% |
| Speech | 506 | 1.99978048% | 2.00105055% | 0.00000000% |
| ECG | 459 | 1.99893561% | 2.00066397% | 0.00000000% |
| EEG | 540 | 1.99888067% | 2.00012311% | 0.00000000% |
| Weather | 476 | 1.99849326% | 2.00004302% | 0.00000000% |
| Microscopy | 371 | 1.99825567% | 2.00072164% | 0.00000000% |
| Astronomy | 541 | 1.99961630% | 2.00078317% | 0.00000000% |
| Seismogram | 576 | 1.99967072% | 2.00053896% | 0.00000000% |
| Satellite | 612 | 1.99947414% | 2.00027291% | 0.00000000% |
| Multilingual | 444 | 1.99982183% | 2.00148141% | 0.00000000% |

## Charged savings ceilings by switch cap

Allowing 34 switches covers two complete revisions even at width 17. A cap of 1,598 allows every possible change at every width.

| Omit | 0 | 1 | 4 | 16 | 34 | 64 | 128 | 256 | 512 | 1024 | 1598 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.01519407% | 0.02604871% | 0.04132385% | 0.11576626% | 0.25140136% | 0.50470808% | 0.93102747% | 1.48194642% | 2.03234239% | 2.33000274% | 2.35043930% |
| Speech | 0.01716312% | 0.02942445% | 0.04667916% | 0.13076883% | 0.28398139% | 0.54003388% | 0.94556925% | 1.47551795% | 2.00857234% | 2.29347990% | 2.31656491% |
| ECG | 0.01701366% | 0.02916822% | 0.04627267% | 0.12963008% | 0.28150844% | 0.52683416% | 0.94852472% | 1.50613150% | 2.08463904% | 2.41788654% | 2.44077052% |
| EEG | 0.01706958% | 0.02926409% | 0.04468691% | 0.08337172% | 0.19642008% | 0.43729030% | 0.85287249% | 1.40539537% | 1.96394557% | 2.29077161% | 2.31373080% |
| Weather | 0.01701998% | 0.02917906% | 0.04628986% | 0.12967824% | 0.24790594% | 0.48873404% | 0.92008045% | 1.48321899% | 2.05236759% | 2.37470650% | 2.39759898% |
| Microscopy | 0.01698476% | 0.02911867% | 0.04619407% | 0.12940987% | 0.28103023% | 0.56419038% | 1.04075357% | 1.65660100% | 2.27186381% | 2.60460487% | 2.62744998% |
| Astronomy | 0.00000000% | 0.00000000% | 0.00174156% | 0.04678425% | 0.17046629% | 0.42246439% | 0.85747187% | 1.41708024% | 1.96543910% | 2.26943487% | 2.29244316% |
| Seismogram | 0.01722938% | 0.02953804% | 0.04685936% | 0.13127364% | 0.28507764% | 0.53617687% | 0.92704794% | 1.43920224% | 1.93713421% | 2.16537627% | 2.16697881% |
| Satellite | 0.01712887% | 0.02936573% | 0.04658601% | 0.13050787% | 0.23295642% | 0.45776009% | 0.86065157% | 1.39383639% | 1.90418227% | 2.15843689% | 2.18027189% |
| Multilingual | 0.01712740% | 0.02936322% | 0.04658202% | 0.13049669% | 0.28339039% | 0.56892859% | 1.02566303% | 1.55896381% | 2.10014114% | 2.39129468% | 2.41394242% |

## Minimum price in bits by home

These lower bounds precede the rounding allowance, charge and Base fallback. Each column is free to use a different width.

| Home | 0 | 1 | 4 | 16 | 34 | 64 | 128 | 256 | 512 | 1024 | 1598 | Coded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 1156.55147 | 1149.30115 | 1141.96460 | 1121.66844 | 1100.81538 | 1073.78740 | 1033.28982 | 984.09240 | 936.86384 | 909.52484 | 909.52484 | 1232.58114 |
| ECG | 681.83359 | 675.14413 | 664.52531 | 640.62095 | 615.06253 | 588.89516 | 558.97553 | 527.11886 | 506.80714 | 506.77503 | 506.77503 | 757.86327 |
| EEG | 837.48995 | 833.58475 | 824.05273 | 799.60915 | 778.54621 | 755.14031 | 721.20705 | 685.64618 | 653.62793 | 649.57019 | 649.57019 | 913.51962 |
| Weather | 811.77075 | 804.95594 | 794.02954 | 768.15755 | 747.03701 | 723.98440 | 699.16693 | 670.17019 | 644.71621 | 638.75843 | 638.75843 | 887.80043 |
| Microscopy | 604.16264 | 599.01272 | 586.48273 | 559.72658 | 541.37997 | 518.87160 | 488.14668 | 461.85502 | 453.24824 | 453.24824 | 453.24824 | 647.49988 |
| Astronomy | 970.85575 | 964.32492 | 956.06515 | 935.34730 | 919.83791 | 902.10358 | 878.07644 | 845.67063 | 807.56761 | 790.93555 | 790.93555 | 1014.19299 |
| Seismogram | 1552.83026 | 1546.71529 | 1532.78005 | 1502.08599 | 1474.95655 | 1441.81925 | 1392.71034 | 1332.98597 | 1266.03004 | 1208.04145 | 1196.59583 | 1617.82126 |
| Satellite | 1258.66817 | 1251.14571 | 1239.76621 | 1209.74940 | 1176.96589 | 1144.53872 | 1103.06201 | 1056.15613 | 997.37573 | 953.98066 | 953.33812 | 1302.00540 |
| Multilingual | 1065.54719 | 1062.51193 | 1055.52957 | 1034.43741 | 1012.20971 | 990.62374 | 953.36110 | 906.54151 | 864.24066 | 840.55191 | 840.34416 | 1108.88442 |

## Interpretation and checks

The description includes the number of changes, initial choices, the subset of visits where changes occur and four bits per new choice. Width and fallback are free. This evaluates one explicit way of sending hindsight choices. A learner can instead derive choices from its own history. The primary tariff remains unchanged.

The [dynamic program](../switch_dp.py) retains 229,176 exact-count minima in trillionths of a bit, rounded down at each forecast. The zero-switch and unrestricted minima match the independent grid exactly. At every width the cap of twice the width matches or improves on two scheduled table revisions. Checks use all 1,600 bits, including incomplete words.

The calculation took 61.351 CPU seconds in 28.378 elapsed seconds. It reused earlier diagnostic evidence and includes public input checks. A separate private audit repeats the calculation using direct regression solves.

[Aggregate prices](switches.npz) · [Receipt](switches.json) · [Analysis](../switches.py)
