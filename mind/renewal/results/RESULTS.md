# Timing a reset

The [only gate](../SCREEN.md) adds the three unrestricted schedule optima to the reference. All comparisons marked Full use the adaptive foreign rule. No hindsight schedule is available to the forward menus.

**Opportunity was 0.018965%** with a paired seed interval of [+0.01600, +0.02193] and a panel interval of [+0.01652, +0.02141] percent. Hindsight reduced the reference by 181.111 bits on a denominator of 954955.646 charged bits. 23 of 144 queries improved.

## Query resets and optimal costs

The three unrestricted optima have separate schedules. For every other row, one schedule produces all three forecasts. Counts are averages per 99 opportunities. Each loss is at 200 bytes, in bits per byte.

| Schedule | Resets | Solo | With pooled delayed | With fresh delayed |
| --- | ---: | ---: | ---: | ---: |
| Never | 0.00 | 6.382430 | 5.669620 | 5.851668 |
| Every | 99.00 | 7.496799 | 6.098496 | 6.291583 |
| Four | 24.00 | 7.002527 | 5.931703 | 6.117709 |
| Sixteen | 6.00 | 6.625896 | 5.784237 | 5.968082 |
| Constant | 11.00 | 6.699499 | 5.812897 | 5.998699 |
| Private | 11.56 | 6.421445 | 5.690631 | 5.875332 |
| Adapt | 0.96 | 6.364653 | 5.663942 | 5.847670 |
| Fixed | 1.12 | 6.372847 | 5.668622 | 5.851425 |
| Shuffle | 5.85 | 6.469008 | 5.712948 | 5.897420 |
| Local | 1.67 | 6.353550 | 5.659636 | 5.843787 |
| Hindsight | 10.11 / 11.00 / 11.20 | 6.233375 | 5.600546 | 5.783887 |

## Extra training segments from other homes

Adaptive standalone predictions only, with the identical query each round. Mean is the equally weighted average across prefix rates. The final three controls use constant history. Changed counts are differences in reset decisions relative to the preceding round out of 891. The last column drops each home once.

| Rule | 25 | 100 | 200 | Mean | Resets | Changed | Savings | Omission range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Round 1 | 6.607611 | 6.371136 | 6.365146 | 6.447964 | 6 | — | — | — |
| Round 2 | 6.607611 | 6.371136 | 6.364142 | 6.447629 | 5 | 1 | +0.000335 | [+0.000000, +0.000377] |
| Round 3 | 6.607611 | 6.371136 | 6.364142 | 6.447629 | 5 | 0 | +0.000000 | [+0.000000, +0.000000] |
| Round 4 | 6.607611 | 6.336715 | 6.336418 | 6.426914 | 7 | 2 | +0.020715 | [+0.000000, +0.023304] |
| Private | 6.690292 | 6.454347 | 6.421445 | 6.522028 | 104 | — | — | — |
| Never | 6.614701 | 6.399400 | 6.382430 | 6.465511 | 0 | — | — | — |
| Hindsight | 6.493502 | 6.268904 | 6.233375 | 6.331927 | 91 | — | — | — |

## By destination

First two columns are charged savings in percent. Subsequent columns give standalone prefix means in bits per byte.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Private | Never | Hindsight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00013 | +0.00000 | 7.95401 | 7.95100 | 7.95100 | 7.95100 | 8.05987 | 7.99983 | 7.80614 |
| ECG | 0.00000 | +0.00000 | 6.10537 | 6.10537 | 6.10537 | 6.10537 | 6.10537 | 6.10537 | 6.08118 |
| EEG | 0.00000 | -0.02175 | 5.92622 | 5.92622 | 5.92622 | 5.92622 | 6.01462 | 6.03833 | 5.79184 |
| Weather | 0.00000 | +0.00000 | 5.08388 | 5.08388 | 5.08388 | 5.08388 | 5.21253 | 5.08388 | 5.08388 |
| Microscopy | 0.00000 | +0.00000 | 5.88117 | 5.88117 | 5.88117 | 5.88117 | 6.16042 | 5.88117 | 5.65127 |
| Astronomy | 0.00000 | +0.00000 | 6.62460 | 6.62460 | 6.62460 | 6.62460 | 6.75116 | 6.62460 | 6.62460 |
| Seismogram | 0.14454 | +0.00000 | 8.16880 | 8.16880 | 8.16880 | 8.16880 | 8.18808 | 8.16880 | 7.99079 |
| Satellite | 0.00363 | +0.00000 | 5.91523 | 5.91523 | 5.91523 | 5.72879 | 5.83380 | 5.91523 | 5.61272 |
| Multilingual | 0.01220 | +0.00000 | 6.37239 | 6.37239 | 6.37239 | 6.37239 | 6.37239 | 6.37239 | 6.34491 |

## Support-selected forecasts

Each row gives cumulative query loss in raw bits per byte. Lower is better. A choice uses the entire preceding 200-byte support. It stays fixed through all query prefixes. Solo paths exclude the two native mixtures. Base is the reference. Full adds the foreign rule and Null adds its shuffled control.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.308486 | 5.764430 | 5.634276 |
| Delayed | 6.107244 | 5.573238 | 5.451904 |
| Transfer | 6.261912 | 5.809448 | 5.743168 |
| Cold | 6.857120 | 6.385359 | 6.249153 |
| Fresh0 | 6.836480 | 6.161176 | 5.912097 |
| Fresh14 | 6.646606 | 5.964077 | 5.726139 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Native | 6.111549 | 5.574733 | 5.452094 |
| Never | 6.255241 | 5.772074 | 5.669812 |
| Solo never | 6.614701 | 6.399400 | 6.382430 |
| Every | 6.618698 | 6.186420 | 6.098904 |
| Solo every | 7.489026 | 7.481107 | 7.496799 |
| Four | 6.421599 | 6.013593 | 5.931988 |
| Solo four | 7.002737 | 6.993356 | 7.002527 |
| Sixteen | 6.255241 | 5.853579 | 5.784485 |
| Solo sixteen | 6.614701 | 6.586771 | 6.625896 |
| Constant | 6.344320 | 5.887465 | 5.813195 |
| Solo constant | 6.825854 | 6.670871 | 6.699499 |
| Private | 6.290379 | 5.796393 | 5.690782 |
| Solo private | 6.690292 | 6.454347 | 6.421445 |
| Adapt | 6.257309 | 5.757426 | 5.664152 |
| Solo adapt | 6.619219 | 6.362935 | 6.364653 |
| Fixed | 6.257309 | 5.758854 | 5.668832 |
| Solo fixed | 6.619219 | 6.367545 | 6.372847 |
| Shuffle | 6.316469 | 5.813570 | 5.713142 |
| Solo shuffle | 6.748740 | 6.489087 | 6.469008 |
| Local | 6.264352 | 5.748893 | 5.659835 |
| Solo local | 6.633315 | 6.341048 | 6.353550 |
| Base | 6.111696 | 5.574306 | 5.451866 |
| Full | 6.111705 | 5.574983 | 5.452653 |
| Null | 6.111696 | 5.574306 | 5.451866 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | -0.002373 | [-0.00742, +0.00268] | [-0.00798, +0.00324] | [-0.00269, +0.00000] | 0 | 1 |
| Full vs Null | -0.002373 | [-0.00742, +0.00268] | [-0.00798, +0.00324] | [-0.00269, +0.00000] | 0 | 1 |
| Base vs Native | +0.000687 | [-0.00078, +0.00215] | [-0.00094, +0.00231] | [+0.00000, +0.00078] | 1 | 1 |
| Full vs Pool | +0.547747 | [+0.49663, +0.59889] | [+0.50047, +0.59505] | [+0.47492, +0.60841] | 16 | 144 |
| Full vs Delayed | -0.002260 | [-0.00799, +0.00347] | [-0.00869, +0.00417] | [-0.00369, +0.00013] | 1 | 7 |
| Adapt vs Never | +0.017070 | [+0.00157, +0.03258] | [-0.00799, +0.04213] | [-0.00251, +0.03218] | 13 | 56 |
| Adapt vs Every | +1.311146 | [+1.29619, +1.32610] | [+1.28704, +1.33526] | [+1.23503, +1.48232] | 16 | 144 |
| Adapt vs Four | +0.807753 | [+0.79336, +0.82215] | [+0.78461, +0.83090] | [+0.71194, +0.90995] | 16 | 144 |
| Adapt vs Sixteen | +0.362905 | [+0.34726, +0.37855] | [+0.33759, +0.38822] | [+0.29732, +0.40634] | 16 | 144 |
| Adapt vs Constant | +0.449490 | [+0.41117, +0.48782] | [+0.41060, +0.48839] | [+0.39246, +0.50664] | 16 | 144 |
| Adapt vs Private | +0.080312 | [+0.06532, +0.09530] | [+0.05602, +0.10461] | [+0.03355, +0.10347] | 16 | 118 |
| Adapt vs Fixed | +0.014114 | [+0.00655, +0.02168] | [+0.00185, +0.02638] | [+0.00549, +0.01603] | 10 | 28 |
| Adapt vs Shuffle | +0.147746 | [+0.10370, +0.19184] | [+0.08504, +0.21050] | [+0.13107, +0.16107] | 16 | 118 |
| Adapt vs Local | -0.013019 | [-0.02852, +0.00248] | [-0.03816, +0.01212] | [-0.02452, -0.00148] | 4 | 68 |
| Private vs Never | -0.063243 | [-0.06552, -0.06096] | [-0.06529, -0.06119] | [-0.10598, -0.00138] | 0 | 112 |
| Private vs Constant | +0.369178 | [+0.33134, +0.40704] | [+0.33233, +0.40605] | [+0.30955, +0.43167] | 16 | 144 |
| Solo adapt vs Solo never | +0.053613 | [+0.02261, +0.08462] | [+0.00326, +0.10397] | [+0.00296, +0.08649] | 14 | 56 |
| Solo adapt vs Solo every | +3.414378 | [+3.38317, +3.44561] | [+3.36374, +3.46503] | [+3.18649, +3.84622] | 16 | 144 |
| Solo adapt vs Solo four | +1.923728 | [+1.89263, +1.95484] | [+1.87324, +1.97423] | [+1.71504, +2.16215] | 16 | 144 |
| Solo adapt vs Solo sixteen | +0.787870 | [+0.75684, +0.81891] | [+0.73747, +0.83828] | [+0.63936, +0.88083] | 16 | 144 |
| Solo adapt vs Solo constant | +1.009844 | [+0.91971, +1.10005] | [+0.92989, +1.08987] | [+0.87609, +1.13748] | 16 | 144 |
| Solo adapt vs Solo private | +0.171275 | [+0.14027, +0.20229] | [+0.12092, +0.22164] | [+0.06751, +0.23472] | 16 | 118 |
| Solo adapt vs Solo fixed | +0.024712 | [+0.01065, +0.03878] | [+0.00187, +0.04755] | [+0.01162, +0.02804] | 10 | 28 |
| Solo adapt vs Solo shuffle | +0.314718 | [+0.21770, +0.41185] | [+0.17855, +0.45100] | [+0.27937, +0.34325] | 16 | 118 |
| Solo adapt vs Solo local | -0.033486 | [-0.06448, -0.00248] | [-0.08383, +0.01687] | [-0.05790, -0.01093] | 4 | 68 |
| Solo private vs Solo never | -0.117662 | [-0.11774, -0.11758] | [-0.11776, -0.11756] | [-0.23176, +0.01898] | 0 | 112 |
| Solo private vs Solo constant | +0.838569 | [+0.74839, +0.92880] | [+0.75842, +0.91878] | [+0.69781, +0.97688] | 16 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Base vs Native | +0.001010 | [-0.00057, +0.00258] | [-0.00068, +0.00270] | [+0.00036, +0.00115] | 2 |
| Full vs Pool | +0.555052 | [+0.50722, +0.60291] | [+0.50996, +0.60017] | [+0.48240, +0.61479] | 16 |
| Full vs Delayed | +0.005045 | [+0.00049, +0.00959] | [+0.00084, +0.00924] | [+0.00274, +0.00572] | 8 |
| Adapt vs Never | +0.017124 | [+0.00168, +0.03258] | [-0.00784, +0.04209] | [-0.00245, +0.03224] | 13 |
| Adapt vs Every | +1.311291 | [+1.29578, +1.32680] | [+1.28626, +1.33632] | [+1.23519, +1.48194] | 16 |
| Adapt vs Four | +0.808275 | [+0.79351, +0.82304] | [+0.78455, +0.83200] | [+0.71235, +0.91054] | 16 |
| Adapt vs Sixteen | +0.363273 | [+0.34763, +0.37892] | [+0.33796, +0.38859] | [+0.29759, +0.40637] | 16 |
| Adapt vs Constant | +0.449437 | [+0.41090, +0.48799] | [+0.41040, +0.48849] | [+0.39240, +0.50658] | 16 |
| Adapt vs Private | +0.080959 | [+0.06597, +0.09595] | [+0.05665, +0.10526] | [+0.03428, +0.10420] | 16 |
| Adapt vs Fixed | +0.014114 | [+0.00655, +0.02168] | [+0.00185, +0.02638] | [+0.00549, +0.01603] | 10 |
| Adapt vs Shuffle | +0.147921 | [+0.10386, +0.19203] | [+0.08526, +0.21064] | [+0.13111, +0.16127] | 16 |
| Adapt vs Local | -0.012891 | [-0.02828, +0.00250] | [-0.03785, +0.01207] | [-0.02438, -0.00134] | 4 |
| Private vs Never | -0.063835 | [-0.06613, -0.06153] | [-0.06580, -0.06186] | [-0.10665, -0.00204] | 0 |
| Private vs Constant | +0.368478 | [+0.33026, +0.40671] | [+0.33144, +0.40554] | [+0.30876, +0.43087] | 16 |
| Solo adapt vs Solo never | +0.053613 | [+0.02261, +0.08462] | [+0.00326, +0.10397] | [+0.00296, +0.08649] | 14 |
| Solo adapt vs Solo every | +3.414378 | [+3.38317, +3.44561] | [+3.36374, +3.46503] | [+3.18649, +3.84622] | 16 |
| Solo adapt vs Solo four | +1.923728 | [+1.89263, +1.95484] | [+1.87324, +1.97423] | [+1.71504, +2.16215] | 16 |
| Solo adapt vs Solo sixteen | +0.787870 | [+0.75684, +0.81891] | [+0.73747, +0.83828] | [+0.63936, +0.88083] | 16 |
| Solo adapt vs Solo constant | +1.009844 | [+0.91971, +1.10005] | [+0.92989, +1.08987] | [+0.87609, +1.13748] | 16 |
| Solo adapt vs Solo private | +0.171275 | [+0.14027, +0.20229] | [+0.12092, +0.22164] | [+0.06751, +0.23472] | 16 |
| Solo adapt vs Solo fixed | +0.024712 | [+0.01065, +0.03878] | [+0.00187, +0.04755] | [+0.01162, +0.02804] | 10 |
| Solo adapt vs Solo shuffle | +0.314718 | [+0.21770, +0.41185] | [+0.17855, +0.45100] | [+0.27937, +0.34325] | 16 |
| Solo adapt vs Solo local | -0.033486 | [-0.06448, -0.00248] | [-0.08383, +0.01687] | [-0.05790, -0.01093] | 4 |
| Solo private vs Solo never | -0.117662 | [-0.11774, -0.11758] | [-0.11776, -0.11756] | [-0.23176, +0.01898] | 0 |
| Solo private vs Solo constant | +0.838569 | [+0.74839, +0.92880] | [+0.75842, +0.91878] | [+0.69781, +0.97688] | 16 |

[Study](../README.md) · [Summary](summary.json) · [Evidence](paths.npz)
