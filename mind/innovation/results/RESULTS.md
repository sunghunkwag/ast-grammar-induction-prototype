# Invertible prediction study

The [protocol](../SCREEN.md) defines one gate. All comparisons here are exploratory. Lower raw bits per byte are better. Positive savings favor the first method. The [study guide](../README.md) explains the candidate sets and controls.

## Cumulative loss after choosing on earlier support

| Choice | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.53775 | 6.05989 | 5.79092 |
| Delayed AdaGrad | 6.36580 | 5.85170 | 5.59413 |
| Original four | 6.36490 | 5.85193 | 5.59454 |
| Untransformed | 6.87525 | 6.25938 | 5.87321 |
| Local filters | 6.46355 | 6.01474 | 5.73971 |
| Transferred filters | 6.76680 | 6.26568 | 5.95252 |
| Shuffled filters | 7.30493 | 6.96716 | 6.68685 |
| Reference | 6.31452 | 5.81881 | 5.53055 |
| Expanded | 6.31452 | 5.81881 | 5.53055 |
| Matched shuffle | 6.31452 | 5.81881 | 5.53055 |
| Fresh reference | 6.49702 | 5.97555 | 5.64726 |
| Fresh expanded | 6.50061 | 5.97820 | 5.64825 |
| Fresh matched shuffle | 6.49702 | 5.97555 | 5.64726 |

## Savings as a percentage of the original charged cost

The point estimate pools all costs. The 95% Student intervals use 16 paired seed percentages or eight means over seeds sharing the same donor panel. Panels share destinations and the same nine kinds. Dropping each destination once gives a descriptive range. None of these intervals quantify uncertainty on completely new kinds. Seed wins count strictly positive differences. No correction for exploratory comparisons is applied.

### Whole-query hindsight

| Comparison | Savings | Seed interval | Panel interval | Drop one home | Seed wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Expanded vs Reference | +0.00059% | [-0.00066, +0.00183] | [-0.00080, +0.00197] | [+0.00000, +0.00066] | 1 |
| Expanded vs Matched shuffle | +0.00059% | [-0.00066, +0.00183] | [-0.00080, +0.00197] | [+0.00000, +0.00066] | 1 |
| Expanded vs Pool | +0.83715% | [+0.77797, +0.89623] | [+0.76926, +0.90494] | [+0.76092, +0.90310] | 16 |
| Expanded vs Delayed AdaGrad | +0.24647% | [+0.19988, +0.29295] | [+0.18802, +0.30481] | [+0.17309, +0.27758] | 16 |
| Expanded vs Original four | +0.24571% | [+0.19886, +0.29246] | [+0.18700, +0.30433] | [+0.17225, +0.27673] | 16 |
| Transferred filters vs Local filters | -0.69741% | [-0.77768, -0.61704] | [-0.82049, -0.57423] | [-0.77909, -0.46024] | 0 |
| Transferred filters vs Shuffled filters | +2.18047% | [+1.81075, +2.55057] | [+1.84166, +2.51965] | [+1.78385, +2.47341] | 16 |
| Transferred filters vs Untransformed | -0.20238% | [-0.27991, -0.12478] | [-0.32033, -0.08436] | [-0.42584, +0.06579] | 0 |
| Local filters vs Untransformed | +0.49503% | [+0.45558, +0.53445] | [+0.45581, +0.53422] | [+0.28513, +0.75834] | 16 |
| Shuffled filters vs Untransformed | -2.38285% | [-2.72240, -2.04360] | [-2.66810, -2.09791] | [-2.68545, -2.16601] | 0 |
| Transferred filters vs Delayed AdaGrad | -1.04008% | [-1.11565, -0.96456] | [-1.10711, -0.97311] | [-1.20871, -0.85270] | 0 |
| Fresh expanded vs Fresh reference | +0.00321% | [-0.00095, +0.00736] | [-0.00131, +0.00773] | [+0.00066, +0.00364] | 4 |
| Fresh expanded vs Fresh matched shuffle | +0.00321% | [-0.00095, +0.00736] | [-0.00131, +0.00773] | [+0.00066, +0.00364] | 4 |

### Frozen on support

| Comparison | Savings | Seed interval | Panel interval | Drop one home | Seed wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Expanded vs Reference | +0.00000% | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Expanded vs Matched shuffle | +0.00000% | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Expanded vs Pool | +0.78155% | [+0.72487, +0.83815] | [+0.72405, +0.83897] | [+0.70549, +0.84004] | 16 |
| Expanded vs Delayed AdaGrad | +0.19087% | [+0.15089, +0.23076] | [+0.14916, +0.23249] | [+0.11767, +0.22636] | 16 |
| Expanded vs Original four | +0.19207% | [+0.15250, +0.23157] | [+0.15018, +0.23389] | [+0.11902, +0.22771] | 16 |
| Transferred filters vs Local filters | -0.63879% | [-0.72285, -0.55467] | [-0.76449, -0.51304] | [-0.73123, -0.39216] | 0 |
| Transferred filters vs Shuffled filters | +2.20423% | [+1.83084, +2.57797] | [+1.86832, +2.54049] | [+1.80836, +2.49970] | 16 |
| Transferred filters vs Untransformed | -0.23805% | [-0.31311, -0.16294] | [-0.35334, -0.12271] | [-0.45873, +0.02919] | 0 |
| Local filters vs Untransformed | +0.40074% | [+0.35743, +0.44404] | [+0.34839, +0.45309] | [+0.18645, +0.65274] | 16 |
| Shuffled filters vs Untransformed | -2.44228% | [-2.79211, -2.09275] | [-2.73890, -2.14596] | [-2.74991, -2.21946] | 0 |
| Transferred filters vs Delayed AdaGrad | -1.07575% | [-1.15369, -0.99788] | [-1.14474, -1.00683] | [-1.24710, -0.88930] | 0 |
| Fresh expanded vs Fresh reference | -0.00298% | [-0.01863, +0.01267] | [-0.02085, +0.01490] | [-0.00708, +0.00374] | 1 |
| Fresh expanded vs Fresh matched shuffle | -0.00298% | [-0.01863, +0.01267] | [-0.02085, +0.01490] | [-0.00708, +0.00374] | 1 |

## Home sensitivity

The final three savings columns use support selection. Changed queries compare decoded predictions of the expanded and reference choices over 16 seeds.

| Destination | Opportunity | Expanded vs reference | Transferred vs local | Transferred vs identity | Changed queries |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.00505% | +0.00000% | -0.08948% | +1.14759% | 0 |
| ECG | +0.00000% | +0.00000% | -0.13786% | +1.59241% | 0 |
| EEG | +0.00000% | +0.00000% | -1.13719% | -0.10789% | 0 |
| Weather | +0.00000% | +0.00000% | +0.12615% | -0.31161% | 0 |
| Microscopy | +0.00000% | +0.00000% | -2.72738% | -0.51191% | 0 |
| Astronomy | +0.00000% | +0.00000% | -0.23038% | -0.34838% | 0 |
| Seismogram | +0.00000% | +0.00000% | -0.49875% | -0.14746% | 0 |
| Satellite | +0.00000% | +0.00000% | -0.39842% | -1.10309% | 0 |
| Multilingual | +0.00000% | +0.00000% | -0.76037% | -2.36961% | 0 |

## What a single count can learn

The [sign analysis](../DIAGNOSTIC.md) compares the probability assigned by one private count with that of a fresh native recipient's delayed readout. Each row is one fixed transformation averaged across all paired queries. The last two columns measure how often sign decisions differ from the corresponding one-lag filter and how many entire query switch sequences match it exactly.

| Source | Lags | Error rate | Count bits/byte | Native bits/byte | Native savings vs identity, bits/byte | Sign changes | Exact matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Identity | 0 | 36.82% | 7.44594 | 5.87321 | +0.00000 | — | — |
| Local | 1 | 25.95% | 6.44233 | 5.73027 | +0.14295 | 0.00% | 144 |
| Local | 4 | 26.31% | 6.45261 | 5.80784 | +0.06538 | 7.88% | 0 |
| Local | 16 | 26.15% | 6.42800 | 5.83505 | +0.03817 | 11.35% | 0 |
| Transferred | 1 | 30.55% | 6.92058 | 6.04475 | -0.17154 | 0.00% | 144 |
| Transferred | 4 | 30.11% | 6.89290 | 6.07345 | -0.20024 | 10.37% | 0 |
| Transferred | 16 | 29.91% | 6.89252 | 6.14658 | -0.27336 | 17.78% | 0 |
| Shuffled | 1 | 42.60% | 7.75461 | 6.97095 | -1.09774 | 0.00% | 144 |
| Shuffled | 4 | 40.26% | 7.65173 | 7.07553 | -1.20232 | 15.64% | 0 |
| Shuffled | 16 | 37.68% | 7.50961 | 6.84593 | -0.97272 | 24.83% | 0 |

## Accumulating foreign observations

Each filter uses all available earlier donor segments through that generation, excluding the destination. One deterministic sequence per depth. Only the private count predicts the error bits here. Each mean weighs three cumulative prefix rates equally. A positive change means the rate decreased. Omission ranges remove one destination at a time.

| Lags | Generation | Error rate | 25 bytes | 100 bytes | 200 bytes | Mean | Improvement | Drop one home | Sign changes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 29.83% | 7.07725 | 6.89116 | 6.83927 | 6.93590 | — | — | — |
| 1 | 2 | 29.83% | 7.07725 | 6.89116 | 6.83927 | 6.93590 | +0.00000 | [+0.00000, +0.00000] | 0.00% |
| 1 | 3 | 29.83% | 7.07725 | 6.89116 | 6.83927 | 6.93590 | +0.00000 | [+0.00000, +0.00000] | 0.00% |
| 1 | 4 | 29.83% | 7.07725 | 6.89116 | 6.83927 | 6.93590 | +0.00000 | [+0.00000, +0.00000] | 0.00% |
| 4 | 1 | 29.81% | 6.95897 | 6.93739 | 6.85439 | 6.91692 | — | — | — |
| 4 | 2 | 30.41% | 6.95700 | 6.95799 | 6.91498 | 6.94332 | -0.02641 | [-0.05863, +0.00792] | 5.35% |
| 4 | 3 | 30.56% | 7.03941 | 6.98809 | 6.93585 | 6.98779 | -0.04446 | [-0.05002, +0.00000] | 0.67% |
| 4 | 4 | 30.44% | 7.05337 | 6.96890 | 6.92136 | 6.98121 | +0.00658 | [-0.00874, +0.01413] | 1.96% |
| 16 | 1 | 29.39% | 7.03317 | 6.96507 | 6.83742 | 6.94522 | — | — | — |
| 16 | 2 | 29.66% | 7.05538 | 6.96339 | 6.86613 | 6.96164 | -0.01642 | [-0.03788, +0.00014] | 3.84% |
| 16 | 3 | 29.42% | 7.06054 | 6.96006 | 6.83197 | 6.95086 | +0.01078 | [+0.00571, +0.01774] | 2.40% |
| 16 | 4 | 29.45% | 7.07598 | 6.94681 | 6.83202 | 6.95160 | -0.00074 | [-0.00740, +0.00674] | 1.56% |

### Per-home prefix means

| Destination | Lags | G1 | G2 | G3 | G4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 1 | 7.34991 | 7.34991 | 7.34991 | 7.34991 |
| Speech | 4 | 7.49407 | 7.63907 | 7.63907 | 7.63907 |
| Speech | 16 | 7.68369 | 7.68171 | 7.66981 | 7.65834 |
| ECG | 1 | 5.45653 | 5.45653 | 5.45653 | 5.45653 |
| ECG | 4 | 5.40363 | 5.17228 | 5.17228 | 5.22611 |
| ECG | 16 | 5.95051 | 5.79519 | 5.77883 | 5.79778 |
| EEG | 1 | 6.59609 | 6.59609 | 6.59609 | 6.59609 |
| EEG | 4 | 6.50518 | 6.80620 | 6.80620 | 6.80620 |
| EEG | 16 | 6.36105 | 6.39855 | 6.40889 | 6.35639 |
| Weather | 1 | 6.72039 | 6.72039 | 6.72039 | 6.72039 |
| Weather | 4 | 6.25893 | 6.17932 | 6.57948 | 6.45038 |
| Weather | 16 | 6.02320 | 6.17205 | 6.12071 | 6.12703 |
| Microscopy | 1 | 5.64884 | 5.64884 | 5.64884 | 5.64884 |
| Microscopy | 4 | 6.02441 | 6.14311 | 6.14311 | 6.14311 |
| Microscopy | 16 | 6.01872 | 6.15704 | 6.15775 | 6.19005 |
| Astronomy | 1 | 7.28439 | 7.28439 | 7.28439 | 7.28439 |
| Astronomy | 4 | 7.17456 | 7.17456 | 7.17456 | 7.17456 |
| Astronomy | 16 | 7.32663 | 7.30665 | 7.35157 | 7.35662 |
| Seismogram | 1 | 8.07377 | 8.07377 | 8.07377 | 8.07377 |
| Seismogram | 4 | 8.06718 | 8.06718 | 8.06718 | 8.06718 |
| Seismogram | 16 | 8.02399 | 8.03267 | 8.04175 | 8.03598 |
| Satellite | 1 | 7.33477 | 7.33477 | 7.33477 | 7.33477 |
| Satellite | 4 | 7.37953 | 7.36346 | 7.36346 | 7.37953 |
| Satellite | 16 | 7.27000 | 7.25063 | 7.21688 | 7.17012 |
| Multilingual | 1 | 7.95838 | 7.95838 | 7.95838 | 7.95838 |
| Multilingual | 4 | 7.94475 | 7.94475 | 7.94475 | 7.94475 |
| Multilingual | 16 | 7.84919 | 7.86023 | 7.81152 | 7.87212 |
