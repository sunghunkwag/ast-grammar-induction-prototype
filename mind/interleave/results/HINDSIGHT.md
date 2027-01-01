# What would answer access alone save?

The [registered diagnostic](../HINDSIGHT.md) **met the 80% criterion** for Private. It requires a positive realized saving and expected savings of at least 80% of it, overall and after dropping each home. Adapt is a sensitivity check. The diagnostic followed the [primary results](RESULTS.md) and cannot qualify any learner.

For each causal forecast q, compute the saving from seeing the answer and taking the better Shared or Split endpoint. Calculate that saving for both possible outcomes on the same observed history. Expected weights them by q and 1−q. Realized uses the disclosed bit. Difference subtracts Expected from Realized. All calculations use the rounded standalone forecasts. The expectation assumes q is the conditional probability at this step. The calculation neither establishes calibration nor rules out learnable structure.

## Cumulative savings

Raw bits per byte. Each row averages nine homes. Adapt uses eight donor panels, each repeated twice on the same homes. The descriptive 95% t intervals summarize variation across those panels. Private has one trajectory per home, so all panel means coincide. Omission ranges drop one home at a time.

| Method | Bytes | Saving | Mean | Panel 95% | Drop one home |
| --- | ---: | --- | ---: | ---: | ---: |
| Private | 25 | Expected | +1.1951811 | [+1.19518, +1.19518] | [+1.1788421, +1.2213660] |
| Private | 25 | Realized | +1.2493530 | [+1.24935, +1.24935] | [+1.2159766, +1.2872826] |
| Private | 25 | Difference | +0.0541719 | [+0.05417, +0.05417] | [+0.0343453, +0.0742694] |
| Private | 100 | Expected | +1.1466709 | [+1.14667, +1.14667] | [+1.1046800, +1.1836033] |
| Private | 100 | Realized | +1.1658233 | [+1.16582, +1.16582] | [+1.1270458, +1.2153125] |
| Private | 100 | Difference | +0.0191524 | [+0.01915, +0.01915] | [+0.0054750, +0.0337980] |
| Private | 200 | Expected | +1.0627905 | [+1.06279, +1.06279] | [+1.0091360, +1.1021437] |
| Private | 200 | Realized | +1.0631504 | [+1.06315, +1.06315] | [+1.0109763, +1.1055541] |
| Private | 200 | Difference | +0.0003599 | [+0.00036, +0.00036] | [-0.0049941, +0.0034984] |
| Adapt | 25 | Expected | +1.2085363 | [+1.19830, +1.21878] | [+1.1926597, +1.2361837] |
| Adapt | 25 | Realized | +1.2208984 | [+1.21786, +1.22394] | [+1.1909990, +1.2586397] |
| Adapt | 25 | Difference | +0.0123621 | [+0.00145, +0.02327] | [-0.0112650, +0.0315742] |
| Adapt | 100 | Expected | +1.1510114 | [+1.14083, +1.16119] | [+1.1104080, +1.1881962] |
| Adapt | 100 | Realized | +1.1585243 | [+1.15722, +1.15983] | [+1.1209292, +1.2086423] |
| Adapt | 100 | Difference | +0.0075130 | [-0.00319, +0.01822] | [-0.0098898, +0.0241579] |
| Adapt | 200 | Expected | +1.0706644 | [+1.06468, +1.07665] | [+1.0169625, +1.1097967] |
| Adapt | 200 | Realized | +1.0566736 | [+1.05568, +1.05767] | [+1.0049242, +1.0988777] |
| Adapt | 200 | Difference | -0.0139908 | [-0.01995, -0.00803] | [-0.0209342, -0.0109190] |

## Full-query sums

The original denominator was 961,429.681310 charged bits across 144 visits including repeats. The comparison uses no fallback, support selection or native blending. The original gate and blended bound have different baselines. Their percentages cannot be reduced by these figures.

| Method | Saving | Total bits | Original charge (%) |
| --- | --- | ---: | ---: |
| Private | Expected | +30608.365709 | +3.1836302 |
| Private | Realized | +30618.731836 | +3.1847084 |
| Private | Difference | +10.366126 | +0.0010782 |
| Adapt | Expected | +30835.134941 | +3.2072169 |
| Adapt | Realized | +30432.200704 | +3.1653070 |
| Adapt | Difference | -402.934237 | -0.0419099 |

## Expected share of realized savings at 200 bytes

A dash denotes a nonpositive realized saving.

| Omitted home | Private | Adapt |
| --- | ---: | ---: |
| None | 99.9661% | 101.3240% |
| Speech | 99.6733% | 101.1118% |
| ECG | 100.0775% | 101.0369% |
| EEG | 99.6915% | 100.9937% |
| Weather | 99.8058% | 101.3953% |
| Microscopy | 99.6812% | 101.0297% |
| Astronomy | 100.4606% | 101.3534% |
| Seismogram | 100.0758% | 101.8302% |
| Satellite | 100.4169% | 102.0132% |
| Multilingual | 99.8180% | 101.1979% |

## Private by destination

Cumulative raw savings in bits per byte.

| Home | Bytes | Expected | Realized | Difference |
| --- | ---: | ---: | ---: | ---: |
| Speech | 25 | +1.2859705 | +1.4192607 | +0.1332901 |
| Speech | 100 | +1.3978030 | +1.4673472 | +0.0695442 |
| Speech | 200 | +1.2892723 | +1.2653859 | -0.0238863 |
| ECG | 25 | +1.0590553 | +0.9524473 | -0.1066080 |
| ECG | 100 | +0.8679222 | +0.7699097 | -0.0980125 |
| ECG | 200 | +0.8486578 | +0.8586443 | +0.0099865 |
| EEG | 25 | +1.1024031 | +1.1079725 | +0.0055694 |
| EEG | 100 | +0.9133787 | +0.9759584 | +0.0625797 |
| EEG | 200 | +0.7479649 | +0.7239206 | -0.0240443 |
| Weather | 25 | +1.2752171 | +1.3351872 | +0.0599701 |
| Weather | 100 | +1.2576695 | +1.3068400 | +0.0491705 |
| Weather | 200 | +1.0221805 | +1.0087967 | -0.0133838 |
| Microscopy | 25 | +0.9857021 | +0.9459164 | -0.0397857 |
| Microscopy | 100 | +0.8512112 | +0.7750987 | -0.0761125 |
| Microscopy | 200 | +0.8155015 | +0.7907536 | -0.0247479 |
| Astronomy | 25 | +1.2100003 | +1.2518046 | +0.0418043 |
| Astronomy | 100 | +0.9546649 | +0.9290174 | -0.0256475 |
| Astronomy | 200 | +0.8517867 | +0.8949792 | +0.0431924 |
| Seismogram | 25 | +1.2686019 | +1.4813868 | +0.2127849 |
| Seismogram | 100 | +1.2865012 | +1.3553337 | +0.0688325 |
| Seismogram | 200 | +1.3374950 | +1.3469677 | +0.0094728 |
| Satellite | 25 | +1.2437867 | +1.2338373 | -0.0099493 |
| Satellite | 100 | +1.3082897 | +1.4368611 | +0.1285714 |
| Satellite | 200 | +1.1602296 | +1.1983627 | +0.0381331 |
| Multilingual | 25 | +1.3258932 | +1.5163646 | +0.1904714 |
| Multilingual | 100 | +1.4825976 | +1.4760435 | -0.0065542 |
| Multilingual | 200 | +1.4920260 | +1.4805430 | -0.0114831 |

## Adapt by destination

Cumulative raw savings in bits per byte.

| Home | Bytes | Expected | Realized | Difference |
| --- | ---: | ---: | ---: | ---: |
| Speech | 25 | +1.2942874 | +1.3945724 | +0.1002850 |
| Speech | 100 | +1.4027117 | +1.4523409 | +0.0496292 |
| Speech | 200 | +1.2923861 | +1.2582146 | -0.0341715 |
| ECG | 25 | +1.0879557 | +0.9466210 | -0.1413347 |
| ECG | 100 | +0.9017690 | +0.7761226 | -0.1256464 |
| ECG | 200 | +0.8834987 | +0.8474066 | -0.0360921 |
| EEG | 25 | +1.1193913 | +1.0744496 | -0.0449417 |
| EEG | 100 | +0.9218379 | +0.9588108 | +0.0369729 |
| EEG | 200 | +0.7576060 | +0.7190410 | -0.0385649 |
| Weather | 25 | +1.3096720 | +1.2976996 | -0.0119723 |
| Weather | 100 | +1.2415679 | +1.2962734 | +0.0547055 |
| Weather | 200 | +1.0075560 | +1.0003750 | -0.0071811 |
| Microscopy | 25 | +0.9873569 | +0.9189678 | -0.0683891 |
| Microscopy | 100 | +0.8535324 | +0.7575806 | -0.0959518 |
| Microscopy | 200 | +0.8182304 | +0.7821804 | -0.0360500 |
| Astronomy | 25 | +1.2498301 | +1.2376178 | -0.0122123 |
| Astronomy | 100 | +1.0016505 | +0.9364569 | -0.0651936 |
| Astronomy | 200 | +0.9060739 | +0.8967322 | -0.0093416 |
| Seismogram | 25 | +1.2568348 | +1.4582135 | +0.2013787 |
| Seismogram | 100 | +1.2627533 | +1.3456715 | +0.0829182 |
| Seismogram | 200 | +1.3206775 | +1.3442158 | +0.0235383 |
| Satellite | 25 | +1.2359491 | +1.1998504 | -0.0360988 |
| Satellite | 100 | +1.2974417 | +1.4441772 | +0.1467355 |
| Satellite | 200 | +1.1496712 | +1.1912276 | +0.0415564 |
| Multilingual | 25 | +1.3355492 | +1.4600931 | +0.1245440 |
| Multilingual | 100 | +1.4758380 | +1.4592852 | -0.0165528 |
| Multilingual | 200 | +1.5002799 | +1.4706695 | -0.0296104 |

## Full-query sums of conditional variances

Units are bits squared. Each entry sums q(1−q) times the squared difference between the two possible savings. Private repeats across all seeds. Adapt column j applies to seeds j and j+8. Shared sequences cannot be counted as independent observations.

| Home | Private | Adapt 1 | Adapt 2 | Adapt 3 | Adapt 4 | Adapt 5 | Adapt 6 | Adapt 7 | Adapt 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 102.210646 | 93.294939 | 98.074306 | 104.055216 | 103.943877 | 98.865929 | 107.336225 | 95.178889 | 105.614711 |
| ECG | 97.909194 | 83.996949 | 85.197569 | 91.125568 | 85.261072 | 84.643416 | 88.787057 | 84.685346 | 85.878651 |
| EEG | 63.695363 | 58.224024 | 59.174997 | 60.818836 | 58.661547 | 60.309777 | 62.575166 | 59.495833 | 62.750371 |
| Weather | 62.870280 | 63.877617 | 69.226730 | 69.111142 | 68.933277 | 67.469097 | 73.227942 | 58.457056 | 75.451439 |
| Microscopy | 68.454392 | 65.959917 | 66.363340 | 69.503173 | 67.889074 | 66.589545 | 70.091344 | 65.123296 | 69.599895 |
| Astronomy | 96.598242 | 83.144744 | 84.564924 | 89.962840 | 86.038353 | 83.444062 | 88.711291 | 82.735103 | 85.451854 |
| Seismogram | 21.279626 | 26.173553 | 27.915338 | 30.503635 | 30.112255 | 28.985585 | 35.052573 | 26.924462 | 31.937499 |
| Satellite | 26.527596 | 26.905566 | 30.595137 | 31.996903 | 30.366514 | 32.110177 | 35.428554 | 29.177610 | 37.195200 |
| Multilingual | 145.127681 | 140.084712 | 138.808557 | 144.288219 | 141.468867 | 141.504746 | 146.658142 | 137.152914 | 146.658234 |

## Replay and cost

The replay checked 4,320 wire digests and 12,960 archived prefix prices. It computed 3,225,600 channel codes, 2,764,800 mode mixture terms, 360,000 switching forecasts and 3,240,000 posterior terms. Independent pricing used 532,800 outputs from 333 trajectories. At each of 129,600 forecast ticks the difference equaled (y−q) times the difference between potential savings within 10⁻¹³ bits. No new training, support pricing or native steps were used.

Measured work including primary verification took 8.832 CPU seconds and 8.875 elapsed seconds. The [receipt](hindsight.json) holds expected savings and conditional variance totals by home, measure, Private then eight Adapt panels, and prefix. The [offline analysis](../hindsight.py) reuses the original archived prices to recover realized savings. Replaying the forecasts themselves requires the original verified home streams.
