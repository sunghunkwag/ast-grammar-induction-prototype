# Learning when to add a second cause

**Hindsight saved 0.000000%** of 957530.04 charged bits. The paired seed interval was [+0.00000, +0.00000] and the paired panel interval [+0.00000, +0.00000] percent. Dropping each home once gave [+0.000000, +0.000000] percent. The expanded class improved 0 of 144 queries for a total of 0.000 bits.

Support selected Growth on 0 of 144 visits and on 0 with six native options removed. Shuffle growth was selected 0 and 0 times respectively. Adding Growth changed 0 query paths and saved +0.000000% against Base. Growth used 5.276128 raw bits per byte at 200 bytes, One 5.285126, Threshold 5.220936 and Local growth 5.252228.

## Three retrospective searches

The [registered gate](../SCREEN.md) **missed 2%** using unrounded prices. Starting from Base plus the first search, we add Growth and the second and third searches with free fallback. Total loss was 140451.049 bits before expansion and 140451.049 after. Savings relative to the raw pooled 164841.543 bits were 0.000000%. This optimistic comparison covers the declared birth schedules and rules only.

Fixed chooses a method and width from None, One, Immediate and Threshold. Optimal chooses a width and either no birth or a birth after 8, 16, 32 or 64 complete groups. An unavailable birth uses One. Both searches break ties by the listed order then smallest width. Exhaustive chooses one of 4,096 common rules for the online width mixture, breaking ties by lowest mask. Bit zero controls the lowest residual bin at the first stage. All three searches see the whole fragment. All stay outside support selection.

On queries Fixed cost 5.172180, Optimal 5.188013 and Exhaustive 5.213012 raw bits per byte. Fixed minus Optimal was -0.015833 with seed interval [-0.01583, -0.01583], panel interval [-0.01583, -0.01583] and home omission range [-0.021778, -0.005023]. The two fixed-width menus differ, so their signed difference can disagree with savings after fallback.

Each search runs once per fragment. The table gives winners, raw bits per byte, distinct 32-width decision vectors among all masks and distinct 1,600-code trajectories among those vectors.

| Fragment | Home | Fixed / width | Loss | Optimal / width | Loss | Mask | Loss | Vectors | Paths |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Speech | Threshold / 16 | 4.789270 | 64 / 16 | 4.777330 | 2053 | 4.802331 | 605 | 38 |
| Support | ECG | Threshold / 16 | 3.509776 | 16 / 16 | 3.489452 | 32 | 3.514453 | 433 | 15 |
| Support | EEG | Threshold / 16 | 4.337854 | 8 / 16 | 4.337854 | 564 | 4.362853 | 533 | 123 |
| Support | Weather | One / 32 | 4.079095 | 32 / 32 | 4.074742 | 259 | 4.099740 | 425 | 68 |
| Support | Microscopy | One / 8 | 2.837849 | Never / 8 | 2.837849 | 8 | 2.862848 | 577 | 15 |
| Support | Astronomy | Threshold / 8 | 5.608987 | 16 / 8 | 5.543292 | 20 | 5.568291 | 347 | 54 |
| Support | Seismogram | Immediate / 2 | 7.997831 | Never / 2 | 8.008553 | 132 | 8.033551 | 529 | 93 |
| Support | Satellite | Threshold / 8 | 5.539238 | 8 / 8 | 5.371474 | 6 | 5.396471 | 695 | 44 |
| Support | Multilingual | One / 24 | 7.298995 | Never / 24 | 7.298995 | 1217 | 7.323988 | 849 | 378 |
| Query | Speech | One / 16 | 4.506279 | Never / 16 | 4.506279 | 1 | 4.531280 | 677 | 20 |
| Query | ECG | Threshold / 16 | 3.220295 | 8 / 16 | 3.215404 | 10 | 3.240404 | 531 | 28 |
| Query | EEG | Threshold / 16 | 4.139958 | 8 / 16 | 4.139958 | 6 | 4.164957 | 483 | 170 |
| Query | Weather | One / 32 | 4.329409 | Never / 32 | 4.329409 | 1032 | 4.354406 | 679 | 75 |
| Query | Microscopy | Threshold / 8 | 2.474208 | 16 / 8 | 2.474208 | 33 | 2.499207 | 305 | 15 |
| Query | Astronomy | Threshold / 8 | 5.765620 | 8 / 8 | 5.733900 | 98 | 5.758900 | 591 | 48 |
| Query | Seismogram | None / 2 | 7.946747 | Never / 2 | 8.025131 | 16 | 8.050130 | 569 | 107 |
| Query | Satellite | Threshold / 8 | 6.392966 | 16 / 8 | 6.391379 | 32 | 6.416379 | 589 | 40 |
| Query | Multilingual | None / 24 | 7.774137 | 16 / 24 | 7.876452 | 672 | 7.901447 | 295 | 246 |

## Reading the controls

Each method models changes from the previous group, initially zero. Each latent cause can activate independently and change several positions. The noisy OR combines them with a background process. Every width from 2 to 33 starts fresh on support and query. Online averaging weights widths by earlier wire losses. None uses independent counts. One uses a single cause. Immediate starts with a second alternating pattern. Threshold adds a cause at the first residual score of at least two. The [previous menu](../../span/SCREEN.md) retains earlier controls.

Growth transfers only twelve decisions about when to add a cause. Backward induction on one 128-byte fragment from each other home chooses whether to stop in each residual bin after 8, 16, 32 or 64 groups. Private residuals determine the new pattern. Shuffle growth permutes the decisions. Local growth learns from eight earlier fragments of the destination. At Growth's birth times Random mask freezes a shuffled pattern, Exclusive forbids joint activation and Hard single also uses only the most likely configuration for updates.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Growth against each control. A positive difference favors Growth. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| One | First 25 | +0.002038 | [-0.00023, +0.00430] | [-0.00164, +0.00572] | [+0.00100, +0.00229] | 6 |
| One | Next 75 | +0.005868 | [-0.00497, +0.01671] | [-0.01174, +0.02347] | [+0.00331, +0.00732] | 2 |
| One | Last 100 | +0.013086 | [+0.00047, +0.02570] | [-0.00740, +0.03357] | [+0.00824, +0.01557] | 8 |
| Threshold | First 25 | -0.005047 | [-0.00731, -0.00278] | [-0.00873, -0.00137] | [-0.00736, -0.00270] | 2 |
| Threshold | Next 75 | -0.063834 | [-0.07467, -0.05299] | [-0.08144, -0.04623] | [-0.07445, -0.04524] | 0 |
| Threshold | Last 100 | -0.061246 | [-0.07386, -0.04863] | [-0.08173, -0.04076] | [-0.07354, -0.02760] | 0 |
| Local growth | First 25 | -0.004776 | [-0.00704, -0.00251] | [-0.00846, -0.00109] | [-0.00993, +0.00370] | 2 |
| Local growth | Next 75 | -0.028215 | [-0.03906, -0.01738] | [-0.04582, -0.01061] | [-0.03794, -0.00517] | 2 |
| Local growth | Last 100 | -0.025444 | [-0.03806, -0.01283] | [-0.04593, -0.00496] | [-0.03454, +0.01268] | 2 |
| Random mask | First 25 | +0.005941 | [+0.00027, +0.01161] | [-0.00326, +0.01515] | [+0.00337, +0.00668] | 6 |
| Random mask | Next 75 | +0.010546 | [-0.00343, +0.02453] | [-0.01216, +0.03325] | [+0.00685, +0.01191] | 8 |
| Random mask | Last 100 | +0.021311 | [+0.00158, +0.04104] | [-0.01073, +0.05336] | [+0.01717, +0.02451] | 8 |
| Exclusive | First 25 | -0.000425 | [-0.00082, -0.00003] | [-0.00106, +0.00021] | [-0.00048, -0.00025] | 0 |
| Exclusive | Next 75 | -0.000845 | [-0.00183, +0.00014] | [-0.00245, +0.00076] | [-0.00096, -0.00036] | 0 |
| Exclusive | Last 100 | -0.002702 | [-0.00461, -0.00079] | [-0.00580, +0.00040] | [-0.00329, -0.00011] | 0 |
| Hard single | First 25 | -0.000170 | [-0.00041, +0.00007] | [-0.00055, +0.00021] | [-0.00032, +0.00013] | 2 |
| Hard single | Next 75 | -0.000439 | [-0.00109, +0.00021] | [-0.00149, +0.00061] | [-0.00090, +0.00050] | 2 |
| Hard single | Last 100 | -0.001321 | [-0.00239, -0.00025] | [-0.00306, +0.00042] | [-0.00203, -0.00011] | 0 |

## Excluding speech and satellite together

Across the remaining 112 visits the opportunity was 0.000000% with 0 strict improvements. Support selected Growth 0 times. Full saved +0.000000% against Base and +0.000000% against Null. These percentages use only the remaining homes' charges. Positive window savings in bits per byte favor Growth.

| Control | Charged savings | First 25 | Next 75 | Last 100 |
| --- | ---: | ---: | ---: | ---: |
| One | +0.034542% | +0.001139 | +0.006451 | +0.017786 |
| Threshold | -0.207370% | -0.003091 | -0.070291 | -0.084039 |
| Local growth | -0.082917% | +0.004225 | -0.022089 | -0.039481 |
| Random mask | +0.056134% | +0.005228 | +0.011033 | +0.027647 |
| Exclusive | -0.005535% | -0.000322 | -0.000273 | -0.003385 |
| Hard single | -0.004401% | -0.000193 | -0.000772 | -0.002291 |

## Which decisions changed?

Each fragment and method has 144 rules and 4,608 width decisions. The first five counts give birth frequencies. Distinct gives the number of unique 12-bit rules. Equal rules, changed width decisions and equal wire trajectories compare each method with Growth on the same visit. Equal trajectories require matching digests across all 1,600 predictions.

| Fragment | Method | Never | 8 | 16 | 32 | 64 | Distinct | Equal rules | Changed widths | Equal paths |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Support | Threshold | 784 | 3216 | 416 | 112 | 80 | 1 | 0 | 3790 | 0 |
| Support | Growth | 3666 | 6 | 854 | 12 | 70 | 6 | 144 | 0 | 144 |
| Support | Shuffle growth | 3921 | 287 | 97 | 167 | 136 | 13 | 102 | 1087 | 102 |
| Support | Local growth | 2832 | 320 | 912 | 512 | 32 | 6 | 40 | 2452 | 40 |
| Query | Threshold | 784 | 3216 | 432 | 64 | 112 | 1 | 0 | 3778 | 4 |
| Query | Growth | 3658 | 6 | 874 | 8 | 62 | 6 | 144 | 0 | 144 |
| Query | Shuffle growth | 3924 | 292 | 84 | 168 | 140 | 13 | 102 | 1099 | 102 |
| Query | Local growth | 2784 | 384 | 944 | 496 | 0 | 6 | 40 | 2492 | 40 |

### Do the patterns overlap at birth?

Count positions with proposed probability at least one half for the new cause. Shared positions also have probability at least one half for the first cause just before birth. Identical gives the number of births with exactly equal probability vectors. Repeated visits contribute repeated counts. Overlap alone cannot establish that either latent variable is meaningful.

| Fragment | Method | Births | High positions | Shared | Births with overlap | Identical |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Threshold | 3824 | 41024 | 28864 | 3808 | 0 |
| Support | Growth | 942 | 10074 | 6206 | 908 | 0 |
| Support | Shuffle growth | 687 | 6347 | 4174 | 652 | 0 |
| Support | Local growth | 1776 | 18448 | 11984 | 1696 | 0 |
| Query | Threshold | 3824 | 39920 | 28704 | 3792 | 0 |
| Query | Growth | 950 | 9712 | 6200 | 940 | 0 |
| Query | Shuffle growth | 684 | 6253 | 4170 | 659 | 0 |
| Query | Local growth | 1824 | 17984 | 11968 | 1776 | 0 |

Growth reproduced a Base prediction path on 106 of 144 queries. Among feasible options 2,187 of 8,784 query trajectories and 4,374 of 17,568 support and query trajectories repeated another option within the same visit. Including the three searches, 4,505 of 18,432 repeated. Duplicating a path cannot reduce a minimum.

The [synthetic tests](../../tests/test_causes_bank.py) exchange the two cause labels and require identical wire codes, permuted posterior masses and matching parameter updates after undoing the exchange. The hard update resolves exact ties by the first configuration. A separate intervention changes future observations at birth boundaries and checks the forecast through the first changed bit.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Changed rule bits | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.033280 | 5.606910 | 5.281963 | 5.640718 | — | — | — | — |
| R2 | 6.033451 | 5.605599 | 5.285126 | 5.641392 | 10 | 3367 | -0.000674 | [-0.001471, +0.000701] |
| R3 | 6.033451 | 5.605599 | 5.285126 | 5.641392 | 0 | 0 | +0.000000 | [+0.000000, +0.000000] |
| R4 | 6.033451 | 5.605599 | 5.285126 | 5.641392 | 0 | 0 | +0.000000 | [+0.000000, +0.000000] |
| None | 6.314052 | 5.903764 | 5.614819 | 5.944212 | — | — | — | — |
| One | 6.033451 | 5.605599 | 5.285126 | 5.641392 | — | — | — | — |
| Immediate | 6.102768 | 5.625859 | 5.280749 | 5.669792 | — | — | — | — |
| Threshold | 6.026366 | 5.551551 | 5.220936 | 5.599618 | — | — | — | — |
| Local growth | 6.026638 | 5.578333 | 5.252228 | 5.619066 | — | — | — | — |

Each round adds two earlier 128-byte fragments from each other home. Rule changes count flips out of 108 bits. The adjacent rounds changed 103, 0, 0 birth decisions respectively out of 288 widths. Forecast changes count differing wire codes out of 14,400. The five controls stay fixed. These deterministic rounds revisit the same nine queries.

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | None | One | Immediate | Threshold | Local growth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000 | +0.00000 | 5.05129 | 5.04558 | 5.04558 | 5.04558 | 5.84303 | 5.04558 | 5.08560 | 5.05129 | 5.04558 |
| ECG | 0.00000 | +0.00000 | 3.57212 | 3.57211 | 3.57211 | 3.57211 | 3.93916 | 3.57211 | 3.56782 | 3.47154 | 3.58345 |
| EEG | 0.00000 | +0.00000 | 5.00733 | 5.00733 | 5.00733 | 5.00733 | 6.42295 | 5.00733 | 5.05044 | 4.94645 | 4.98871 |
| Weather | 0.00000 | +0.00000 | 4.81252 | 4.81252 | 4.81252 | 4.81252 | 4.89321 | 4.81252 | 4.85325 | 4.82231 | 4.81252 |
| Microscopy | 0.00000 | +0.00000 | 2.91730 | 2.91730 | 2.91730 | 2.91730 | 3.46333 | 2.91730 | 2.96210 | 2.75724 | 2.75724 |
| Astronomy | 0.00000 | +0.00000 | 5.96063 | 5.96063 | 5.96063 | 5.96063 | 5.90485 | 5.96063 | 6.06585 | 5.94132 | 5.96063 |
| Seismogram | 0.00000 | +0.00000 | 8.27224 | 8.27234 | 8.27234 | 8.27234 | 8.11215 | 8.27234 | 8.23122 | 8.27224 | 8.30785 |
| Satellite | 0.00000 | +0.00000 | 7.02022 | 7.02022 | 7.02022 | 7.02022 | 6.90375 | 7.02022 | 7.04240 | 6.97237 | 6.95112 |
| Multilingual | 0.00000 | +0.00000 | 8.15282 | 8.16449 | 8.16449 | 8.16449 | 8.01547 | 8.16449 | 8.16944 | 8.16181 | 8.16449 |

## Support-selected forecasts

Each row gives cumulative query loss in raw bits per byte. Lower is better. Choose the first cheapest method over 200 support bytes and keep its index through every query prefix. Native contains the original seven choices. Previous contains columns 0 through 50. Base adds None through Threshold. Full adds Growth to Base and Null adds Shuffle growth to Base. Restricted menus remove the first six native options and keep neutral. The three retrospective searches never enter these menus.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.367530 | 6.024073 | 5.723665 |
| Delayed | 6.234917 | 5.831009 | 5.518510 |
| Transfer | 6.352421 | 6.064021 | 5.828575 |
| Cold | 6.829689 | 6.640534 | 6.340275 |
| Fresh0 | 6.786707 | 6.441974 | 6.024609 |
| Fresh14 | 6.673502 | 6.289342 | 5.840673 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 6.918802 | 6.187014 | 5.880483 |
| Phase | 6.550895 | 6.698080 | 6.357908 |
| Shared | 6.437398 | 6.146364 | 5.860276 |
| Split | 6.232277 | 5.769393 | 5.421419 |
| Xor | 6.314052 | 5.903764 | 5.614819 |
| Sub | 6.278709 | 5.770681 | 5.451581 |
| Add | 6.623390 | 6.617591 | 6.275392 |
| Memory0 | 6.314052 | 5.903764 | 5.614819 |
| Memory1 | 6.512120 | 6.607283 | 6.305601 |
| Memory2 | 6.199339 | 5.705418 | 5.405756 |
| Memory3 | 6.638127 | 6.647980 | 6.315622 |
| Memory4 | 6.279467 | 5.728499 | 5.428496 |
| Memory5 | 6.585668 | 6.630303 | 6.298270 |
| Memory6 | 5.937749 | 5.392980 | 5.117777 |
| Memory7 | 6.650913 | 6.600307 | 6.257394 |
| Memory8 | 6.650913 | 6.600307 | 6.257394 |
| Memory9 | 5.937749 | 5.392980 | 5.117777 |
| Memory10 | 6.585668 | 6.630303 | 6.298270 |
| Memory11 | 6.279467 | 5.728499 | 5.428496 |
| Memory12 | 6.638127 | 6.647980 | 6.315622 |
| Memory13 | 6.199339 | 5.705418 | 5.405756 |
| Memory14 | 6.512120 | 6.607283 | 6.305601 |
| Memory15 | 6.314052 | 5.903764 | 5.614819 |
| Small private | 5.933267 | 5.401829 | 5.115686 |
| Small | 5.927710 | 5.392903 | 5.111763 |
| Uniform | 6.029667 | 5.743698 | 5.499353 |
| Private | 5.892294 | 5.389068 | 5.101701 |
| Adapt | 5.886359 | 5.381622 | 5.097237 |
| Marginal | 6.314052 | 5.903764 | 5.614819 |
| Winner | 6.501966 | 5.638996 | 5.212984 |
| Runner | 6.449103 | 5.728572 | 5.394667 |
| Nearest | 6.062635 | 5.436192 | 5.128056 |
| Half | 6.151773 | 5.519030 | 5.215686 |
| Matching | 6.439354 | 5.984431 | 5.641505 |
| Positive | 6.700338 | 5.718492 | 5.253788 |
| Online | 6.132283 | 5.553935 | 5.201643 |
| Graph | 6.120460 | 5.465120 | 5.145652 |
| Static | 6.433345 | 5.746100 | 5.352910 |
| Refit | 6.401160 | 5.706522 | 5.310029 |
| Arrival | 7.153039 | 7.165101 | 7.055706 |
| Reverse | 5.530516 | 5.369123 | 5.123546 |
| Random | 7.162286 | 6.947517 | 6.800097 |
| Independent | 6.476456 | 5.790630 | 5.400576 |
| Span | 6.405125 | 5.748569 | 5.362749 |
| None | 6.314052 | 5.903764 | 5.614819 |
| One | 6.033451 | 5.605599 | 5.285126 |
| Immediate | 6.102768 | 5.625859 | 5.280749 |
| Threshold | 6.026366 | 5.551551 | 5.220936 |
| Growth | 6.031413 | 5.600689 | 5.276128 |
| Shuffle growth | 6.033695 | 5.602666 | 5.280497 |
| Local growth | 6.026638 | 5.578333 | 5.252228 |
| Random mask | 6.037355 | 5.610084 | 5.291481 |
| Exclusive | 6.030989 | 5.599949 | 5.274407 |
| Hard single | 6.031243 | 5.600317 | 5.275281 |
| Native | 6.237179 | 5.831301 | 5.518861 |
| Previous | 5.664654 | 5.225211 | 4.908428 |
| Base | 5.664654 | 5.225211 | 4.908428 |
| Full | 5.664654 | 5.225211 | 4.908428 |
| Null | 5.664654 | 5.225211 | 4.908428 |
| Restricted base | 5.665744 | 5.211268 | 4.908074 |
| Restricted full | 5.665744 | 5.211268 | 4.908074 |
| Restricted null | 5.665744 | 5.211268 | 4.908074 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Null vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted null vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Previous vs Native | +1.836024 | [+1.75439, +1.91739] | [+1.76707, +1.90471] | [+1.46601, +2.07469] | 16 | 121 |
| Full vs Pool | +2.452019 | [+2.38595, +2.51783] | [+2.37846, +2.52531] | [+2.09749, +2.75473] | 16 | 144 |
| Full vs Delayed | +1.834968 | [+1.75159, +1.91807] | [+1.76551, +1.90415] | [+1.46483, +2.07433] | 16 | 123 |
| Growth vs Base | -1.105945 | [-1.13693, -1.07497] | [-1.15379, -1.05811] | [-1.20233, -0.78375] | 0 | 144 |
| One vs None | +0.991632 | [+0.99101, +0.99226] | [+0.99101, +0.99226] | [+0.60044, +1.17207] | 16 | 144 |
| Immediate vs One | +0.013165 | [+0.01316, +0.01317] | [+0.01316, +0.01317] | [-0.00644, +0.02601] | 16 | 144 |
| Threshold vs One | +0.193066 | [+0.19294, +0.19319] | [+0.19294, +0.19319] | [+0.11028, +0.22002] | 16 | 144 |
| Exclusive vs Hard single | +0.002630 | [+0.00060, +0.00466] | [-0.00066, +0.00592] | [+0.00062, +0.00441] | 8 | 42 |
| Base vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Base vs Native | +1.836024 | [+1.75439, +1.91739] | [+1.76707, +1.90471] | [+1.46601, +2.07469] | 16 | 121 |
| Full vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Native | +1.836024 | [+1.75439, +1.91739] | [+1.76707, +1.90471] | [+1.46601, +2.07469] | 16 | 121 |
| Null vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Null vs Native | +1.836024 | [+1.75439, +1.91739] | [+1.76707, +1.90471] | [+1.46601, +2.07469] | 16 | 121 |
| Growth vs Previous | -1.105945 | [-1.13693, -1.07497] | [-1.15379, -1.05811] | [-1.20233, -0.78375] | 0 | 144 |
| Growth vs Native | +0.730079 | [+0.65098, +0.80891] | [+0.66780, +0.79209] | [+0.37655, +1.29094] | 16 | 144 |
| Growth vs Pool | +1.346074 | [+1.27384, +1.41804] | [+1.26035, +1.43153] | [+1.00803, +1.90768] | 16 | 144 |
| Growth vs Delayed | +0.729022 | [+0.64841, +0.80935] | [+0.66726, +0.79051] | [+0.37537, +1.29057] | 16 | 144 |
| Growth vs Transfer | +1.661618 | [+1.57531, +1.74761] | [+1.57756, +1.74536] | [+1.27715, +2.06219] | 16 | 144 |
| Growth vs Cold | +3.200676 | [+3.04329, +3.35801] | [+3.07327, +3.32802] | [+2.63271, +3.96906] | 16 | 144 |
| Growth vs Fresh0 | +2.251235 | [+2.14064, +2.36176] | [+2.17407, +2.32833] | [+1.79678, +2.90307] | 16 | 144 |
| Growth vs Fresh14 | +1.698005 | [+1.58401, +1.81188] | [+1.61602, +1.77987] | [+1.27569, +2.34271] | 16 | 144 |
| Growth vs Neutral | +8.192696 | [+8.16107, +8.22433] | [+8.14177, +8.24363] | [+7.19677, +9.30951] | 16 | 144 |
| Growth vs Top4 | +1.817741 | [+1.78620, +1.84928] | [+1.76654, +1.86893] | [+1.43971, +2.23042] | 16 | 144 |
| Growth vs Phase | +3.253713 | [+3.22220, +3.28522] | [+3.20260, +3.30482] | [+2.16424, +3.95171] | 16 | 144 |
| Growth vs Shared | +1.756966 | [+1.72542, +1.78850] | [+1.70576, +1.80816] | [+1.36349, +2.08084] | 16 | 144 |
| Growth vs Split | +0.436999 | [+0.40541, +0.46858] | [+0.38570, +0.48829] | [+0.01230, +0.95180] | 16 | 144 |
| Growth vs Xor | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 | 144 |
| Growth vs Sub | +0.527718 | [+0.49613, +0.55929] | [+0.47643, +0.57900] | [+0.24572, +0.65240] | 16 | 144 |
| Growth vs Add | +3.005527 | [+2.97401, +3.03704] | [+2.95440, +3.05665] | [+2.12209, +3.43132] | 16 | 144 |
| Growth vs Memory0 | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 | 144 |
| Growth vs Memory1 | +3.096386 | [+3.06487, +3.12790] | [+3.04527, +3.14750] | [+2.25658, +3.53461] | 16 | 144 |
| Growth vs Memory2 | +0.389888 | [+0.35830, +0.42147] | [+0.33859, +0.44118] | [+0.16536, +0.46598] | 16 | 144 |
| Growth vs Memory3 | +3.126526 | [+3.09501, +3.15804] | [+3.07541, +3.17764] | [+2.26287, +3.57423] | 16 | 144 |
| Growth vs Memory4 | +0.458283 | [+0.42669, +0.48986] | [+0.40699, +0.50957] | [+0.19185, +0.57730] | 16 | 144 |
| Growth vs Memory5 | +3.074337 | [+3.04282, +3.10585] | [+3.02322, +3.12545] | [+2.20705, +3.53821] | 16 | 144 |
| Growth vs Memory6 | -0.476277 | [-0.50791, -0.44465] | [-0.52765, -0.42492] | [-0.57652, -0.37261] | 0 | 144 |
| Growth vs Memory7 | +2.951391 | [+2.91987, +2.98291] | [+2.90027, +3.00252] | [+2.07660, +3.36993] | 16 | 144 |
| Growth vs Memory8 | +2.951391 | [+2.91987, +2.98291] | [+2.90027, +3.00252] | [+2.07660, +3.36993] | 16 | 144 |
| Growth vs Memory9 | -0.476277 | [-0.50791, -0.44465] | [-0.52765, -0.42492] | [-0.57652, -0.37261] | 0 | 144 |
| Growth vs Memory10 | +3.074337 | [+3.04282, +3.10585] | [+3.02322, +3.12545] | [+2.20705, +3.53821] | 16 | 144 |
| Growth vs Memory11 | +0.458283 | [+0.42669, +0.48986] | [+0.40699, +0.50957] | [+0.19185, +0.57730] | 16 | 144 |
| Growth vs Memory12 | +3.126526 | [+3.09501, +3.15804] | [+3.07541, +3.17764] | [+2.26287, +3.57423] | 16 | 144 |
| Growth vs Memory13 | +0.389888 | [+0.35830, +0.42147] | [+0.33859, +0.44118] | [+0.16536, +0.46598] | 16 | 144 |
| Growth vs Memory14 | +3.096386 | [+3.06487, +3.12790] | [+3.04527, +3.14750] | [+2.25658, +3.53461] | 16 | 144 |
| Growth vs Memory15 | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 | 144 |
| Growth vs Small private | -0.482568 | [-0.51420, -0.45094] | [-0.53394, -0.43121] | [-0.57190, -0.38525] | 0 | 144 |
| Growth vs Small | -0.494365 | [-0.52649, -0.46225] | [-0.54653, -0.44221] | [-0.58619, -0.39450] | 0 | 144 |
| Growth vs Uniform | +0.671405 | [+0.63983, +0.70298] | [+0.62013, +0.72268] | [+0.35809, +0.87814] | 16 | 144 |
| Growth vs Private | -0.524629 | [-0.55627, -0.49300] | [-0.57601, -0.47327] | [-0.61876, -0.43976] | 0 | 144 |
| Growth vs Adapt | -0.538057 | [-0.56986, -0.50627] | [-0.58970, -0.48643] | [-0.63405, -0.44656] | 0 | 144 |
| Growth vs Marginal | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 | 144 |
| Growth vs Winner | -0.189921 | [-0.22154, -0.15831] | [-0.24127, -0.13858] | [-0.29772, -0.06207] | 0 | 144 |
| Growth vs Runner | +0.356535 | [+0.32494, +0.38812] | [+0.30523, +0.40783] | [+0.28228, +0.42414] | 16 | 144 |
| Growth vs Nearest | -0.445362 | [-0.47700, -0.41374] | [-0.49673, -0.39400] | [-0.53738, -0.33836] | 0 | 144 |
| Growth vs Half | -0.181794 | [-0.21341, -0.15018] | [-0.23314, -0.13046] | [-0.29070, -0.03196] | 0 | 144 |
| Growth vs Matching | +1.098958 | [+1.06740, +1.13051] | [+1.04771, +1.15020] | [+0.67756, +1.27389] | 16 | 144 |
| Growth vs Positive | -0.067191 | [-0.09881, -0.03559] | [-0.11853, -0.01586] | [-0.19348, +0.06389] | 2 | 144 |
| Growth vs Online | -0.224032 | [-0.25565, -0.19242] | [-0.27538, -0.17269] | [-0.29889, -0.11103] | 0 | 144 |
| Growth vs Graph | -0.392438 | [-0.42173, -0.36312] | [-0.44002, -0.34484] | [-0.45479, -0.26746] | 0 | 144 |
| Growth vs Static | +0.230940 | [+0.19934, +0.26253] | [+0.17963, +0.28224] | [+0.04756, +0.39117] | 16 | 144 |
| Growth vs Refit | +0.101966 | [+0.07036, +0.13356] | [+0.05064, +0.15328] | [-0.06150, +0.29802] | 16 | 144 |
| Growth vs Arrival | +5.352506 | [+5.32098, +5.38403] | [+5.30150, +5.40352] | [+4.45229, +6.10410] | 16 | 144 |
| Growth vs Reverse | -0.458926 | [-0.49056, -0.42730] | [-0.51030, -0.40757] | [-0.53566, -0.34428] | 0 | 144 |
| Growth vs Random | +4.583702 | [+4.55219, +4.61522] | [+4.53266, +4.63474] | [+3.86299, +5.23227] | 16 | 144 |
| Growth vs Independent | +0.374309 | [+0.33812, +0.41049] | [+0.31554, +0.43307] | [+0.18874, +0.51132] | 16 | 144 |
| Growth vs Span | +0.260534 | [+0.22401, +0.29705] | [+0.20122, +0.31984] | [+0.07797, +0.42861] | 16 | 144 |
| Growth vs None | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 | 144 |
| Growth vs One | +0.027064 | [-0.00455, +0.05866] | [-0.02427, +0.07838] | [+0.01680, +0.03131] | 8 | 42 |
| Growth vs Immediate | +0.013898 | [-0.01771, +0.04550] | [-0.03743, +0.06522] | [-0.00313, +0.03218] | 6 | 144 |
| Growth vs Threshold | -0.166003 | [-0.19762, -0.13439] | [-0.21735, -0.11467] | [-0.18870, -0.09348] | 0 | 140 |
| Growth vs Shuffle growth | +0.013141 | [-0.00440, +0.03067] | [-0.00478, +0.03105] | [+0.00796, +0.01648] | 7 | 42 |
| Growth vs Local growth | -0.071884 | [-0.10350, -0.04028] | [-0.12322, -0.02056] | [-0.09330, +0.01175] | 2 | 104 |
| Growth vs Random mask | +0.046178 | [-0.00108, +0.09342] | [-0.03056, +0.12290] | [+0.03584, +0.05237] | 8 | 42 |
| Growth vs Exclusive | -0.005176 | [-0.00885, -0.00150] | [-0.01115, +0.00079] | [-0.00604, -0.00142] | 0 | 42 |
| Growth vs Hard single | -0.002546 | [-0.00447, -0.00063] | [-0.00566, +0.00057] | [-0.00414, -0.00079] | 2 | 42 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Null vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted null vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Previous vs Native | +1.926611 | [+1.84620, +2.00676] | [+1.86146, +1.99150] | [+1.56729, +2.17214] | 16 |
| Full vs Pool | +2.547230 | [+2.48450, +2.60970] | [+2.48205, +2.61216] | [+2.20394, +2.85350] | 16 |
| Full vs Delayed | +1.930178 | [+1.84836, +2.01173] | [+1.86447, +1.99562] | [+1.57128, +2.17328] | 16 |
| Growth vs Base | -1.201156 | [-1.23087, -1.17145] | [-1.24865, -1.15367] | [-1.30274, -0.88271] | 0 |
| One vs None | +0.991632 | [+0.99101, +0.99226] | [+0.99101, +0.99226] | [+0.60044, +1.17207] | 16 |
| Immediate vs One | +0.013165 | [+0.01316, +0.01317] | [+0.01316, +0.01317] | [-0.00644, +0.02601] | 16 |
| Threshold vs One | +0.193066 | [+0.19294, +0.19319] | [+0.19294, +0.19319] | [+0.11028, +0.22002] | 16 |
| Exclusive vs Hard single | +0.002630 | [+0.00060, +0.00466] | [-0.00066, +0.00592] | [+0.00062, +0.00441] | 8 |
| Base vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Base vs Native | +1.926611 | [+1.84620, +2.00676] | [+1.86146, +1.99150] | [+1.56729, +2.17214] | 16 |
| Full vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Native | +1.926611 | [+1.84620, +2.00676] | [+1.86146, +1.99150] | [+1.56729, +2.17214] | 16 |
| Null vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Null vs Native | +1.926611 | [+1.84620, +2.00676] | [+1.86146, +1.99150] | [+1.56729, +2.17214] | 16 |
| Growth vs Previous | -1.201156 | [-1.23087, -1.17145] | [-1.24865, -1.15367] | [-1.30274, -0.88271] | 0 |
| Growth vs Native | +0.725455 | [+0.64609, +0.80455] | [+0.66324, +0.78739] | [+0.37138, +1.28943] | 16 |
| Growth vs Pool | +1.346074 | [+1.27384, +1.41804] | [+1.26035, +1.43153] | [+1.00803, +1.90768] | 16 |
| Growth vs Delayed | +0.729022 | [+0.64841, +0.80935] | [+0.66726, +0.79051] | [+0.37537, +1.29057] | 16 |
| Growth vs Transfer | +1.661618 | [+1.57531, +1.74761] | [+1.57756, +1.74536] | [+1.27715, +2.06219] | 16 |
| Growth vs Cold | +3.200676 | [+3.04329, +3.35801] | [+3.07327, +3.32802] | [+2.63271, +3.96906] | 16 |
| Growth vs Fresh0 | +2.251235 | [+2.14064, +2.36176] | [+2.17407, +2.32833] | [+1.79678, +2.90307] | 16 |
| Growth vs Fresh14 | +1.698005 | [+1.58401, +1.81188] | [+1.61602, +1.77987] | [+1.27569, +2.34271] | 16 |
| Growth vs Neutral | +8.192696 | [+8.16107, +8.22433] | [+8.14177, +8.24363] | [+7.19677, +9.30951] | 16 |
| Growth vs Top4 | +1.817741 | [+1.78620, +1.84928] | [+1.76654, +1.86893] | [+1.43971, +2.23042] | 16 |
| Growth vs Phase | +3.253713 | [+3.22220, +3.28522] | [+3.20260, +3.30482] | [+2.16424, +3.95171] | 16 |
| Growth vs Shared | +1.756966 | [+1.72542, +1.78850] | [+1.70576, +1.80816] | [+1.36349, +2.08084] | 16 |
| Growth vs Split | +0.436999 | [+0.40541, +0.46858] | [+0.38570, +0.48829] | [+0.01230, +0.95180] | 16 |
| Growth vs Xor | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 |
| Growth vs Sub | +0.527718 | [+0.49613, +0.55929] | [+0.47643, +0.57900] | [+0.24572, +0.65240] | 16 |
| Growth vs Add | +3.005527 | [+2.97401, +3.03704] | [+2.95440, +3.05665] | [+2.12209, +3.43132] | 16 |
| Growth vs Memory0 | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 |
| Growth vs Memory1 | +3.096386 | [+3.06487, +3.12790] | [+3.04527, +3.14750] | [+2.25658, +3.53461] | 16 |
| Growth vs Memory2 | +0.389888 | [+0.35830, +0.42147] | [+0.33859, +0.44118] | [+0.16536, +0.46598] | 16 |
| Growth vs Memory3 | +3.126526 | [+3.09501, +3.15804] | [+3.07541, +3.17764] | [+2.26287, +3.57423] | 16 |
| Growth vs Memory4 | +0.458283 | [+0.42669, +0.48986] | [+0.40699, +0.50957] | [+0.19185, +0.57730] | 16 |
| Growth vs Memory5 | +3.074337 | [+3.04282, +3.10585] | [+3.02322, +3.12545] | [+2.20705, +3.53821] | 16 |
| Growth vs Memory6 | -0.476277 | [-0.50791, -0.44465] | [-0.52765, -0.42492] | [-0.57652, -0.37261] | 0 |
| Growth vs Memory7 | +2.951391 | [+2.91987, +2.98291] | [+2.90027, +3.00252] | [+2.07660, +3.36993] | 16 |
| Growth vs Memory8 | +2.951391 | [+2.91987, +2.98291] | [+2.90027, +3.00252] | [+2.07660, +3.36993] | 16 |
| Growth vs Memory9 | -0.476277 | [-0.50791, -0.44465] | [-0.52765, -0.42492] | [-0.57652, -0.37261] | 0 |
| Growth vs Memory10 | +3.074337 | [+3.04282, +3.10585] | [+3.02322, +3.12545] | [+2.20705, +3.53821] | 16 |
| Growth vs Memory11 | +0.458283 | [+0.42669, +0.48986] | [+0.40699, +0.50957] | [+0.19185, +0.57730] | 16 |
| Growth vs Memory12 | +3.126526 | [+3.09501, +3.15804] | [+3.07541, +3.17764] | [+2.26287, +3.57423] | 16 |
| Growth vs Memory13 | +0.389888 | [+0.35830, +0.42147] | [+0.33859, +0.44118] | [+0.16536, +0.46598] | 16 |
| Growth vs Memory14 | +3.096386 | [+3.06487, +3.12790] | [+3.04527, +3.14750] | [+2.25658, +3.53461] | 16 |
| Growth vs Memory15 | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 |
| Growth vs Small private | -0.482568 | [-0.51420, -0.45094] | [-0.53394, -0.43121] | [-0.57190, -0.38525] | 0 |
| Growth vs Small | -0.494365 | [-0.52649, -0.46225] | [-0.54653, -0.44221] | [-0.58619, -0.39450] | 0 |
| Growth vs Uniform | +0.671405 | [+0.63983, +0.70298] | [+0.62013, +0.72268] | [+0.35809, +0.87814] | 16 |
| Growth vs Private | -0.524629 | [-0.55627, -0.49300] | [-0.57601, -0.47327] | [-0.61876, -0.43976] | 0 |
| Growth vs Adapt | -0.538057 | [-0.56986, -0.50627] | [-0.58970, -0.48643] | [-0.63405, -0.44656] | 0 |
| Growth vs Marginal | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 |
| Growth vs Winner | -0.189921 | [-0.22154, -0.15831] | [-0.24127, -0.13858] | [-0.29772, -0.06207] | 0 |
| Growth vs Runner | +0.356535 | [+0.32494, +0.38812] | [+0.30523, +0.40783] | [+0.28228, +0.42414] | 16 |
| Growth vs Nearest | -0.445362 | [-0.47700, -0.41374] | [-0.49673, -0.39400] | [-0.53738, -0.33836] | 0 |
| Growth vs Half | -0.181794 | [-0.21341, -0.15018] | [-0.23314, -0.13046] | [-0.29070, -0.03196] | 0 |
| Growth vs Matching | +1.098958 | [+1.06740, +1.13051] | [+1.04771, +1.15020] | [+0.67756, +1.27389] | 16 |
| Growth vs Positive | -0.067191 | [-0.09881, -0.03559] | [-0.11853, -0.01586] | [-0.19348, +0.06389] | 2 |
| Growth vs Online | -0.224032 | [-0.25565, -0.19242] | [-0.27538, -0.17269] | [-0.29889, -0.11103] | 0 |
| Growth vs Graph | -0.392438 | [-0.42173, -0.36312] | [-0.44002, -0.34484] | [-0.45479, -0.26746] | 0 |
| Growth vs Static | +0.230940 | [+0.19934, +0.26253] | [+0.17963, +0.28224] | [+0.04756, +0.39117] | 16 |
| Growth vs Refit | +0.101966 | [+0.07036, +0.13356] | [+0.05064, +0.15328] | [-0.06150, +0.29802] | 16 |
| Growth vs Arrival | +5.352506 | [+5.32098, +5.38403] | [+5.30150, +5.40352] | [+4.45229, +6.10410] | 16 |
| Growth vs Reverse | -0.458926 | [-0.49056, -0.42730] | [-0.51030, -0.40757] | [-0.53566, -0.34428] | 0 |
| Growth vs Random | +4.583702 | [+4.55219, +4.61522] | [+4.53266, +4.63474] | [+3.86299, +5.23227] | 16 |
| Growth vs Independent | +0.374309 | [+0.33812, +0.41049] | [+0.31554, +0.43307] | [+0.18874, +0.51132] | 16 |
| Growth vs Span | +0.260534 | [+0.22401, +0.29705] | [+0.20122, +0.31984] | [+0.07797, +0.42861] | 16 |
| Growth vs None | +1.018695 | [+0.98713, +1.05025] | [+0.96744, +1.06994] | [+0.63077, +1.19781] | 16 |
| Growth vs One | +0.027064 | [-0.00455, +0.05866] | [-0.02427, +0.07838] | [+0.01680, +0.03131] | 8 |
| Growth vs Immediate | +0.013898 | [-0.01771, +0.04550] | [-0.03743, +0.06522] | [-0.00313, +0.03218] | 6 |
| Growth vs Threshold | -0.166003 | [-0.19762, -0.13439] | [-0.21735, -0.11467] | [-0.18870, -0.09348] | 0 |
| Growth vs Shuffle growth | +0.013141 | [-0.00440, +0.03067] | [-0.00478, +0.03105] | [+0.00796, +0.01648] | 7 |
| Growth vs Local growth | -0.071884 | [-0.10350, -0.04028] | [-0.12322, -0.02056] | [-0.09330, +0.01175] | 2 |
| Growth vs Random mask | +0.046178 | [-0.00108, +0.09342] | [-0.03056, +0.12290] | [+0.03584, +0.05237] | 8 |
| Growth vs Exclusive | -0.005176 | [-0.00885, -0.00150] | [-0.01115, +0.00079] | [-0.00604, -0.00142] | 0 |
| Growth vs Hard single | -0.002546 | [-0.00447, -0.00063] | [-0.00566, +0.00057] | [-0.00414, -0.00079] | 2 |

## Work and restart checks

The receipt records **505.25 CPU seconds** and **170.94 elapsed seconds** for preparation, fitting, support, query, searches, history, restart and scoring. The final invocation reused 0 seed checkpoints. Recorded CPU includes those seed measurements. Elapsed time covers the final invocation. Earlier donor training, offline verification, tests and rendering are separate. A mixture term is one input to one forecast.

* The sandbox ran 864 native visits and checked 460,800 packets under two schedules. Waking seed 16 after support byte 81 reproduced the next 952 predictions and synchronized state. The total was 44,369,664 neuron steps including 132,864 restart steps.
* The 72 training segments and 18 recipient fragments used 28,385,280 latent forecasts, 113,541,120 configuration terms, 2,731,968 group updates, 921,600 independent forecasts and 9,918 residual tests. The Gram matrices used 69,625,728 products and the selector compared 1,623,672 position pairs.
* Fitting used 11,796,480 historical wire prices, 324 paired and growing fits and 144 rule permutations. The history summary repeated 36 fits. Private mixtures and their consistency check used 4,608,000 terms, paired methods 88,473,600 and growing histories 1,843,200 with 57,600 history prices.
* Two fixed-width searches priced 8,294,400 predictions. Across fragments 73,728 masks used 9,437,184 width and stage decisions. The 9,712 distinct vectors summed across fragments used 497,254,400 mixture terms and 15,539,200 wire prices. All three searches independently repriced 86,400 winning forecasts. The judge scored 26,265,600 external predictions.
* The [span controls](../../span/results/RESULTS.md) used 549,090,432 likelihood contributions, 144 fits and 34,099,200 mixture terms. Graph controls examined 23,713,488 edges in 31,539,744 padded slots, with 144 fits, 4,608,000 private prices and 22,118,400 mixture terms. Recurrence used 235,929,600 forecasts, 288 fits and 140,544,000 terms. All three reused pinned historical statistics.
* Channel controls produced 6,451,200 forecasts. Ranked controls used 7,372,800 lag forecasts, 46,006,272 reindexed entries and 115,200 suffix predictions.
* One foreign rule carries 12 bits, stored as 12 bytes. Evidence arrays use 1,893,096 bytes before compression. A recipient bank uses 3,891,200 bytes for codes alone. Search also keeps 3,200 bytes per distinct wire path in a fragment before container overhead.
* The denominator charges pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step on each query. It waives extra fitting, support, search, inference, selection and storage. No home result establishes equal-compute transfer, retention or generalization to unseen domains.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
