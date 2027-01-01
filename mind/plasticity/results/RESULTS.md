# Do transferred learning rates help?

**The [registered screen](../SCREEN.md) saved 0.03220% of the original charge and missed the 2% threshold.** The external judge saved 308.59 bits on 958,225.61 charged bits. The expanded search improved 99 of 144 queries with hindsight. The decision applies to these fixed choices on nine familiar homes.

## Query losses after selection on earlier support

Each entry is cumulative raw loss in bits per byte. Lower is better. The choice minimizes loss on a separate 200-byte support from the same home and stays fixed for the query. All private coefficients start at zero.

The reference includes seven baselines, uniform rates and rates estimated online. The expanded search adds foreign rates learned from eight other homes. The shuffled search adds their permutation. Historical local uses 1,024 earlier bytes from the destination. Fresh restricts the baselines to a new local worker and a neutral forecast. Neutral uses only a starting probability of one half.

Freeze and reset reuse the foreign choice. After 25 bytes, freeze stops coefficient updates and reset restores uniform multipliers while retaining the coefficients.

| Choice | 25 bytes | 100 bytes | 200 bytes |
| --- | --- | --- | --- |
| Pool | 6.41485 | 5.83914 | 5.74782 |
| Delayed AdaGrad | 6.26253 | 5.66821 | 5.58906 |
| Fresh delayed AdaGrad | 6.74183 | 6.01869 | 5.82990 |
| Neutral | 8.00000 | 8.00000 | 8.00000 |
| Seven baselines | 6.26549 | 5.66878 | 5.58877 |
| Reference | 6.20108 | 5.63773 | 5.54283 |
| Expanded | 6.16114 | 5.62271 | 5.53178 |
| Shuffled search | 6.20069 | 5.63793 | 5.54280 |
| Uniform | 6.20312 | 5.63918 | 5.54693 |
| Online | 6.20144 | 5.63288 | 5.54096 |
| Foreign | 6.14713 | 5.62518 | 5.53287 |
| Shuffled | 6.20744 | 5.64860 | 5.55714 |
| Historical local | 6.09915 | 5.58952 | 5.51085 |
| Fresh · Reference | 6.42619 | 5.79307 | 5.67146 |
| Fresh · Expanded | 6.25524 | 5.72910 | 5.62821 |
| Fresh · Shuffled search | 6.42783 | 5.79415 | 5.67247 |
| Fresh · Uniform | 6.43834 | 5.81418 | 5.68585 |
| Fresh · Online | 6.45109 | 5.79530 | 5.67242 |
| Fresh · Foreign | 6.22657 | 5.72510 | 5.62754 |
| Fresh · Shuffled | 6.47909 | 5.85404 | 5.71592 |
| Fresh · Historical local | 6.17259 | 5.67227 | 5.59459 |
| Neutral · Reference | 6.50367 | 5.89569 | 5.82379 |
| Neutral · Expanded | 6.27120 | 5.80971 | 5.75163 |
| Neutral · Shuffled search | 6.50316 | 5.89536 | 5.82347 |
| Neutral · Uniform | 6.52607 | 6.00193 | 5.90765 |
| Neutral · Online | 6.50367 | 5.87960 | 5.80919 |
| Neutral · Foreign | 6.22992 | 5.81531 | 5.75865 |
| Neutral · Shuffled | 6.60689 | 6.08274 | 5.97520 |
| Neutral · Historical local | 6.14747 | 5.71752 | 5.69309 |
| Freeze | 6.14713 | 5.64468 | 5.59661 |
| Reset | 6.14713 | 5.64532 | 5.55277 |

## Savings at 200 bytes

Positive savings favor the first choice. Percentages divide pooled savings by the original pool loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit each per query. The screen gives fitting, search and new parameters for free.

Intervals are two-sided 95% Student intervals on paired seed percentages or on eight means over seeds sharing donor segments. The omission range drops each destination once. Wins count positive seed differences out of 16. Changed counts query trajectories with at least one different prediction out of 144. These exploratory comparisons share data and have no multiplicity adjustment.

### Whole-query hindsight

| Comparison | Saving | Seed interval | Panel interval | Drop one home | Wins |
| --- | --- | --- | --- | --- | --- |
| Expanded vs Reference | +0.03220% | [+0.02265, +0.04174] | [+0.02050, +0.04389] | [+0.02669, +0.03619] | 16 |
| Expanded vs Shuffled search | +0.02869% | [+0.01872, +0.03864] | [+0.01802, +0.03934] | [+0.02305, +0.03283] | 16 |
| Expanded vs Delayed AdaGrad | +0.20359% | [+0.16099, +0.24608] | [+0.15971, +0.24736] | [+0.16656, +0.22231] | 16 |
| Expanded vs Pool | +0.68076% | [+0.64387, +0.71759] | [+0.63182, +0.72964] | [+0.61814, +0.74114] | 16 |
| Reference vs Seven baselines | +0.16472% | [+0.13393, +0.19543] | [+0.13384, +0.19552] | [+0.12782, +0.18135] | 16 |
| Foreign vs Uniform | +0.04739% | [+0.03249, +0.06226] | [+0.03073, +0.06402] | [+0.04111, +0.05580] | 16 |
| Foreign vs Online | +0.03038% | [+0.02033, +0.04040] | [+0.01779, +0.04294] | [+0.02326, +0.03631] | 16 |
| Foreign vs Shuffled | +0.07914% | [+0.05503, +0.10319] | [+0.05480, +0.10342] | [+0.06585, +0.08793] | 16 |
| Foreign vs Historical local | -0.06809% | [-0.07570, -0.06047] | [-0.07597, -0.06020] | [-0.07627, -0.04778] | 0 |
| Foreign vs Delayed AdaGrad | +0.19787% | [+0.15495, +0.24069] | [+0.15356, +0.24207] | [+0.16122, +0.21670] | 16 |
| Historical local vs Online | +0.09847% | [+0.08493, +0.11197] | [+0.08179, +0.11511] | [+0.08051, +0.11258] | 16 |
| Fresh · Expanded vs Fresh · Reference | +0.10780% | [+0.09945, +0.11614] | [+0.09721, +0.11837] | [+0.09765, +0.11542] | 16 |
| Fresh · Expanded vs Fresh · Shuffled search | +0.10627% | [+0.09738, +0.11514] | [+0.09553, +0.11699] | [+0.09594, +0.11369] | 16 |
| Fresh · Foreign vs Fresh · Uniform | +0.18461% | [+0.16537, +0.20384] | [+0.16844, +0.20077] | [+0.14669, +0.19396] | 16 |
| Fresh · Foreign vs Fresh · Online | +0.11465% | [+0.10637, +0.12292] | [+0.10488, +0.12441] | [+0.10532, +0.12344] | 16 |
| Fresh · Foreign vs Fresh · Shuffled | +0.26238% | [+0.22697, +0.29774] | [+0.22794, +0.29677] | [+0.22910, +0.27822] | 16 |
| Fresh · Foreign vs Fresh · Historical local | -0.09877% | [-0.11087, -0.08668] | [-0.11672, -0.08083] | [-0.11740, -0.07822] | 0 |
| Neutral · Expanded vs Neutral · Reference | +0.16269% | [+0.15019, +0.17516] | [+0.14241, +0.18295] | [+0.13824, +0.17418] | 16 |
| Neutral · Expanded vs Neutral · Shuffled search | +0.16169% | [+0.14922, +0.17414] | [+0.14152, +0.18184] | [+0.13712, +0.17307] | 16 |
| Neutral · Foreign vs Neutral · Uniform | +0.44171% | [+0.42426, +0.45914] | [+0.41338, +0.47003] | [+0.38869, +0.47945] | 16 |
| Neutral · Foreign vs Neutral · Online | +0.16163% | [+0.14413, +0.17912] | [+0.13321, +0.19003] | [+0.13706, +0.18210] | 16 |
| Neutral · Foreign vs Neutral · Shuffled | +0.65546% | [+0.58281, +0.72807] | [+0.55477, +0.75611] | [+0.59542, +0.71336] | 16 |
| Neutral · Foreign vs Neutral · Historical local | -0.16983% | [-0.18740, -0.15228] | [-0.19836, -0.14132] | [-0.19796, -0.12068] | 0 |

### Selection on support

| Comparison | Saving | Seed interval | Panel interval | Drop one home | Wins | Changed |
| --- | --- | --- | --- | --- | --- | --- |
| Expanded vs Reference | +0.03322% | [+0.02254, +0.04387] | [+0.02365, +0.04277] | [+0.02775, +0.03822] | 16 | 89 |
| Expanded vs Shuffled search | +0.03313% | [+0.02141, +0.04484] | [+0.02300, +0.04325] | [+0.02745, +0.03773] | 15 | 101 |
| Expanded vs Delayed AdaGrad | +0.17216% | [+0.13306, +0.21115] | [+0.13142, +0.21280] | [+0.13540, +0.18813] | 16 | 141 |
| Expanded vs Pool | +0.64932% | [+0.61106, +0.68753] | [+0.60171, +0.69689] | [+0.59041, +0.70895] | 16 | 144 |
| Reference vs Seven baselines | +0.13810% | [+0.10731, +0.16880] | [+0.10276, +0.17335] | [+0.10919, +0.15502] | 16 | 136 |
| Foreign vs Uniform | +0.04226% | [+0.02709, +0.05740] | [+0.02755, +0.05694] | [+0.03557, +0.05154] | 16 | 144 |
| Foreign vs Online | +0.02433% | [+0.00959, +0.03908] | [+0.00500, +0.04366] | [+0.01803, +0.02926] | 14 | 144 |
| Foreign vs Shuffled | +0.07296% | [+0.04137, +0.10448] | [+0.04259, +0.10327] | [+0.05889, +0.08280] | 16 | 144 |
| Foreign vs Historical local | -0.06618% | [-0.07823, -0.05410] | [-0.08355, -0.04878] | [-0.07562, -0.04512] | 0 | 144 |
| Foreign vs Delayed AdaGrad | +0.16887% | [+0.13194, +0.20572] | [+0.13638, +0.20128] | [+0.13171, +0.18443] | 16 | 144 |
| Historical local vs Online | +0.09051% | [+0.07737, +0.10363] | [+0.07539, +0.10560] | [+0.07134, +0.10488] | 16 | 144 |
| Fresh · Expanded vs Fresh · Reference | +0.12999% | [+0.11124, +0.14872] | [+0.10888, +0.15107] | [+0.10882, +0.14200] | 16 | 123 |
| Fresh · Expanded vs Fresh · Shuffled search | +0.13300% | [+0.11515, +0.15084] | [+0.11226, +0.15372] | [+0.11223, +0.14552] | 16 | 124 |
| Fresh · Foreign vs Fresh · Uniform | +0.17526% | [+0.15190, +0.19862] | [+0.15187, +0.19865] | [+0.13744, +0.19038] | 16 | 144 |
| Fresh · Foreign vs Fresh · Online | +0.13490% | [+0.11220, +0.15757] | [+0.10716, +0.16261] | [+0.11438, +0.14943] | 16 | 144 |
| Fresh · Foreign vs Fresh · Shuffled | +0.26563% | [+0.22069, +0.31053] | [+0.22851, +0.30272] | [+0.23455, +0.28915] | 16 | 144 |
| Fresh · Foreign vs Fresh · Historical local | -0.09904% | [-0.11416, -0.08393] | [-0.11852, -0.07957] | [-0.11815, -0.08389] | 0 | 144 |
| Neutral · Expanded vs Neutral · Reference | +0.21688% | [+0.20625, +0.22749] | [+0.19963, +0.23412] | [+0.17165, +0.23908] | 16 | 118 |
| Neutral · Expanded vs Neutral · Shuffled search | +0.21592% | [+0.20525, +0.22657] | [+0.19867, +0.23315] | [+0.17087, +0.23799] | 16 | 119 |
| Neutral · Foreign vs Neutral · Uniform | +0.44781% | [+0.42092, +0.47467] | [+0.40415, +0.49144] | [+0.37876, +0.49905] | 16 | 144 |
| Neutral · Foreign vs Neutral · Online | +0.15189% | [+0.12494, +0.17880] | [+0.10814, +0.19561] | [+0.11422, +0.19275] | 16 | 144 |
| Neutral · Foreign vs Neutral · Shuffled | +0.65083% | [+0.56905, +0.73258] | [+0.53529, +0.76634] | [+0.58163, +0.71104] | 16 | 144 |
| Neutral · Foreign vs Neutral · Historical local | -0.19704% | [-0.22406, -0.17007] | [-0.24090, -0.15322] | [-0.22909, -0.12961] | 0 | 144 |
| Foreign vs Freeze | +0.19158% | [+0.14652, +0.23653] | [+0.13201, +0.25104] | [+0.06129, +0.21746] | 16 | 144 |
| Foreign vs Reset | +0.05983% | [+0.04774, +0.07189] | [+0.04396, +0.07567] | [+0.02593, +0.06729] | 16 | 144 |

## Variation by home

Opportunity is the hindsight gain of expanding the reference. The other columns use support choices. Foreign selections count queries out of 16 where the expanded search chose a foreign path.

| Home | Opportunity | Expanded vs reference | Foreign vs online | Foreign vs historical local | Foreign vs freeze | Foreign vs reset | Foreign selections |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Speech | +0.06212% | +0.05232% | +0.05449% | -0.01342% | +0.01833% | +0.00982% | 15 |
| ECG | +0.02129% | +0.04255% | +0.04418% | -0.00464% | +0.06715% | +0.01953% | 11 |
| EEG | +0.00000% | -0.00263% | -0.01545% | +0.01011% | +0.11124% | +0.02382% | 1 |
| Weather | +0.05257% | +0.05075% | +0.04080% | -0.10539% | +0.02902% | +0.03646% | 5 |
| Microscopy | +0.02813% | +0.00811% | +0.01594% | -0.08423% | +0.14360% | +0.06788% | 8 |
| Astronomy | +0.01091% | +0.00101% | +0.00210% | -0.01341% | -0.01413% | +0.00263% | 1 |
| Seismogram | +0.07325% | +0.07311% | +0.07128% | -0.13982% | +0.11381% | +0.04865% | 16 |
| Satellite | +0.01667% | -0.00761% | -0.00796% | -0.00570% | +0.02259% | -0.00095% | 16 |
| Multilingual text | +0.02007% | +0.07683% | +0.00926% | -0.23418% | +1.23106% | +0.33028% | 16 |

## Increasing the donor history

The [history check](../HISTORY.md) starts from a neutral forecast. Each round adds 256 earlier bytes from each of eight other homes. The fixed procedure holds the round-one rate and schedule chosen on each destination’s support. The separate procedure lets each round and control choose its own settings on that support. All nine homes kept the same transfer settings through all four rounds, so the transfer rows apply to both procedures.

Each mean weights the three cumulative bits-per-byte rates equally. The second round had the lowest mean. The move to round three raised the cost even when any one home was omitted. Neither procedure met the positive, nonshrinking gain criterion.

| Setting | 25 bytes | 100 bytes | 200 bytes | Mean |
| --- | --- | --- | --- | --- |
| Round 1 | 6.252792 | 5.833773 | 5.767966 | 5.951510 |
| Round 2 | 6.239651 | 5.828683 | 5.765101 | 5.944478 |
| Round 3 | 6.241667 | 5.828495 | 5.765095 | 5.945086 |
| Round 4 | 6.239834 | 5.828515 | 5.765462 | 5.944603 |
| Uniform · fixed | 6.574775 | 6.020259 | 5.918165 | 6.171066 |
| Online · fixed | 6.574775 | 5.934713 | 5.833847 | 6.114445 |
| Uniform · own | 6.526071 | 6.001930 | 5.907648 | 6.145217 |
| Online · own | 6.503675 | 5.879596 | 5.809192 | 6.064154 |

### Changes in mean cost

A positive number means the later round saved bits per byte. For controls, savings equal control cost minus round-four cost. Movement is the mean sum of absolute changes across the 64 multipliers. The omission range leaves one home out.

| Comparison | Savings | Drop one home | Movement |
| --- | --- | --- | --- |
| Round 1 to 2 | +0.007032 | [+0.003786, +0.010541] | 6.08122 |
| Round 2 to 3 | -0.000607 | [-0.001034, -0.000197] | 2.25219 |
| Round 3 to 4 | +0.000482 | [-0.000036, +0.000987] | 1.76859 |
| Round 4 vs Uniform · fixed | +0.226463 | [+0.202680, +0.251875] | — |
| Round 4 vs Online · fixed | +0.169842 | [+0.152216, +0.188154] | — |
| Round 4 vs Uniform · own | +0.200613 | [+0.173598, +0.231514] | — |
| Round 4 vs Online · own | +0.119551 | [+0.095638, +0.138593] | — |

### Mean cost by home

| Home | R1 | R2 | R3 | R4 | Uniform fixed | Online fixed | Uniform own | Online own |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Speech | 7.67360 | 7.67333 | 7.67533 | 7.67538 | 7.85104 | 7.79832 | 7.84676 | 7.84526 |
| ECG | 5.04087 | 5.03276 | 5.03482 | 5.03336 | 5.44724 | 5.29122 | 5.44724 | 5.29122 |
| EEG | 5.48697 | 5.50801 | 5.50891 | 5.51246 | 5.64931 | 5.65016 | 5.64931 | 5.65016 |
| Weather | 4.75575 | 4.76333 | 4.76242 | 4.76383 | 4.84075 | 4.82315 | 4.84075 | 4.82315 |
| Microscopy | 6.00605 | 5.97305 | 5.97694 | 5.97604 | 6.34399 | 6.25188 | 6.34399 | 5.96579 |
| Astronomy | 5.99762 | 5.98733 | 5.98897 | 5.98842 | 6.17019 | 6.16910 | 5.94182 | 5.95563 |
| Seismogram | 7.91720 | 7.91724 | 7.91781 | 7.91948 | 7.94264 | 7.94282 | 7.94264 | 7.94282 |
| Satellite | 5.79542 | 5.77546 | 5.77359 | 5.76896 | 6.01420 | 5.92901 | 6.01420 | 5.92901 |
| Multilingual text | 4.89010 | 4.86979 | 4.86699 | 4.86350 | 5.28023 | 5.17435 | 5.28023 | 5.17435 |

## Scope and work

The original worker had earlier exposure to all nine homes. Each foreign fit excludes its destination. Repeated donor panels share destinations and data sources. The history check has one deterministic sequence per home, reuses the same query and increases historical work across rounds. Neither study establishes transfer to unseen kinds or sustained gains under matched compute.

The screen used 44,369,664 native steps including restart checks, 288 fits over 2,064,384 rows, and 77,414,400 external predictions. It evaluated 5,031,936,000 coordinates with 4,402,944,000 enabled updates. The sum of distinct trajectories within fragments was 50,400. Execution took 351.45 CPU seconds and 118.04 elapsed seconds.

The history check used 516,096 covariance rows, 2,995,200 predictions and 194,688,000 coordinate updates. It checked 4,608 archived paths and took 3.14 CPU seconds and 3.16 elapsed seconds.

[Study guide](../README.md) · [Screen results](summary.json) · [Path costs and digests](paths.npz) · [History results](history.json) · [Table generator](../report.py)
