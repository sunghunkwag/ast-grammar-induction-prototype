# Reliability of moving pointers

See the [design](../SCREEN.md) for the single gate and the [interpretation](../README.md) for limitations. Lower loss is better. Positive savings favor the first method. The denominator includes original program and step charges for every comparison.

## Cumulative query loss

The choice uses only earlier support, including for the shortest query. Solo uses only the specified copy probability. All other copy groups also allow six combinations with the native delayed forecasts. Full expands Base by Adapt. Null expands Base by Shuffle.

| Method | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.54926 | 5.88136 | 5.73809 |
| Delayed | 6.43923 | 5.69750 | 5.56197 |
| Transfer | 6.52269 | 5.90198 | 5.81751 |
| Cold | 6.99315 | 6.51871 | 6.35389 |
| Fresh0 | 6.94608 | 6.27593 | 6.00126 |
| Fresh14 | 6.84608 | 6.10241 | 5.82989 |
| Neutral | 8.00000 | 8.00000 | 8.00000 |
| Native | 6.43957 | 5.69604 | 5.56139 |
| Exact | 6.49066 | 5.70058 | 5.49687 |
| Solo exact | 7.20242 | 6.59089 | 6.44460 |
| Clean | 6.45375 | 5.65172 | 5.43998 |
| Solo clean | 7.05810 | 6.44905 | 6.31723 |
| Private | 6.41450 | 5.64381 | 5.42483 |
| Solo private | 7.03464 | 6.48694 | 6.30950 |
| Fixed | 6.42482 | 5.68999 | 5.48274 |
| Solo fixed | 7.13232 | 6.76099 | 6.62541 |
| Adapt | 6.38506 | 5.64008 | 5.42207 |
| Solo adapt | 7.03783 | 6.53004 | 6.35204 |
| Shuffle | 6.47883 | 5.67729 | 5.45439 |
| Solo shuffle | 7.75586 | 6.76730 | 6.48088 |
| Local | 6.27872 | 5.59488 | 5.39869 |
| Solo local | 6.88972 | 6.44076 | 6.28334 |
| Restart | 6.45179 | 5.68625 | 5.48938 |
| Solo restart | 7.11684 | 6.56662 | 6.43695 |
| Base | 6.41551 | 5.62738 | 5.42555 |
| Full | 6.36587 | 5.62560 | 5.42041 |
| Null | 6.41332 | 5.62798 | 5.42627 |

## Paired savings in percent

The 95% Student intervals describe variation across the 16 seed differences and across eight paired donor panels. Seeds eight apart share their donor segments. Every panel shares nine homes. The omission range drops each destination once. No adjustment for exploratory comparisons. Changed counts compare full query wire trajectories selected on support, including equal predictions reached through different methods as unchanged. Wins count strictly positive seed differences.

### Support choice

| Comparison | Savings | Seed interval | Panel interval | Omission range | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.01547 | [-0.00240, +0.03335] | [-0.00707, +0.03802] | [+0.00428, +0.02582] | 10 | 82 |
| Full vs Null | +0.01761 | [-0.00099, +0.03620] | [-0.00703, +0.04224] | [+0.00614, +0.02718] | 9 | 83 |
| Base vs Native | +0.40837 | [+0.37727, +0.43941] | [+0.38082, +0.43586] | [+0.23490, +0.46625] | 16 | 97 |
| Full vs Pool | +0.95508 | [+0.92440, +0.98574] | [+0.92260, +0.98753] | [+0.75594, +1.08314] | 16 | 144 |
| Full vs Delayed | +0.42559 | [+0.38654, +0.46457] | [+0.38281, +0.46830] | [+0.23703, +0.49574] | 16 | 100 |
| Adapt vs Exact | +0.22489 | [+0.21571, +0.23406] | [+0.21399, +0.23578] | [+0.16670, +0.26587] | 16 | 144 |
| Adapt vs Clean | +0.05385 | [+0.04467, +0.06303] | [+0.04315, +0.06455] | [+0.02204, +0.07135] | 16 | 144 |
| Adapt vs Private | +0.00829 | [+0.00041, +0.01617] | [-0.00231, +0.01889] | [-0.00381, +0.02083] | 12 | 144 |
| Adapt vs Fixed | +0.18241 | [+0.16822, +0.19658] | [+0.16163, +0.20317] | [+0.11005, +0.20928] | 16 | 144 |
| Adapt vs Shuffle | +0.09717 | [+0.07734, +0.11698] | [+0.07484, +0.11949] | [+0.07095, +0.11133] | 16 | 144 |
| Adapt vs Local | -0.07030 | [-0.07619, -0.06440] | [-0.07933, -0.06126] | [-0.08149, -0.04883] | 0 | 144 |
| Adapt vs Restart | +0.20237 | [+0.19286, +0.21187] | [+0.19305, +0.21168] | [+0.15111, +0.24006] | 16 | 144 |
| Private vs Clean | +0.04556 | [+0.04186, +0.04927] | [+0.04356, +0.04756] | [+0.02585, +0.06656] | 16 | 144 |
| Private vs Exact | +0.21660 | [+0.21182, +0.22138] | [+0.21314, +0.22006] | [+0.17052, +0.24959] | 16 | 144 |
| Solo adapt vs Solo exact | +0.27829 | [+0.25048, +0.30610] | [+0.23313, +0.32345] | [+0.07784, +0.43020] | 16 | 144 |
| Solo adapt vs Solo clean | -0.10464 | [-0.13242, -0.07685] | [-0.14976, -0.05951] | [-0.23629, -0.00886] | 0 | 144 |
| Solo adapt vs Solo private | -0.12788 | [-0.15566, -0.10009] | [-0.17300, -0.08276] | [-0.17870, -0.05193] | 0 | 144 |
| Solo adapt vs Solo fixed | +0.82186 | [+0.77881, +0.86489] | [+0.75195, +0.89175] | [+0.63043, +0.95075] | 16 | 144 |
| Solo adapt vs Solo shuffle | +0.38735 | [+0.32938, +0.44537] | [+0.30541, +0.46935] | [+0.35180, +0.41592] | 16 | 144 |
| Solo adapt vs Solo local | -0.20655 | [-0.23432, -0.17876] | [-0.25166, -0.16143] | [-0.25869, -0.14987] | 0 | 144 |
| Solo adapt vs Solo restart | +0.25527 | [+0.22765, +0.28290] | [+0.21041, +0.30013] | [+0.05869, +0.37971] | 16 | 144 |
| Solo private vs Solo clean | +0.02325 | [+0.02324, +0.02326] | [+0.02324, +0.02326] | [-0.05759, +0.10218] | 16 | 144 |
| Solo private vs Solo exact | +0.40617 | [+0.40597, +0.40637] | [+0.40598, +0.40636] | [+0.25655, +0.49082] | 16 | 144 |

### Hindsight

| Comparison | Savings | Seed interval | Panel interval | Omission range | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.02524 | [+0.02097, +0.02951] | [+0.01854, +0.03194] | [+0.01279, +0.02864] | 16 |
| Full vs Null | +0.02337 | [+0.01945, +0.02729] | [+0.01763, +0.02911] | [+0.01068, +0.02651] | 16 |
| Base vs Native | +0.47324 | [+0.44622, +0.50020] | [+0.44790, +0.49852] | [+0.30403, +0.53685] | 16 |
| Full vs Pool | +1.03537 | [+1.00656, +1.06418] | [+1.00639, +1.06435] | [+0.83996, +1.16028] | 16 |
| Full vs Delayed | +0.50589 | [+0.47640, +0.53531] | [+0.47998, +0.53173] | [+0.32104, +0.57288] | 16 |
| Adapt vs Exact | +0.23304 | [+0.22810, +0.23797] | [+0.22579, +0.24028] | [+0.17132, +0.27511] | 16 |
| Adapt vs Clean | +0.05824 | [+0.05370, +0.06277] | [+0.05152, +0.06495] | [+0.02822, +0.07632] | 16 |
| Adapt vs Private | +0.01637 | [+0.01143, +0.02131] | [+0.00880, +0.02394] | [+0.00279, +0.02989] | 15 |
| Adapt vs Fixed | +0.18471 | [+0.17186, +0.19755] | [+0.16547, +0.20394] | [+0.11338, +0.21187] | 16 |
| Adapt vs Shuffle | +0.10571 | [+0.08689, +0.12453] | [+0.08744, +0.12399] | [+0.07704, +0.12101] | 16 |
| Adapt vs Local | -0.07742 | [-0.08256, -0.07228] | [-0.08522, -0.06962] | [-0.08676, -0.06210] | 0 |
| Adapt vs Restart | +0.20988 | [+0.20532, +0.21443] | [+0.20339, +0.21637] | [+0.15629, +0.24857] | 16 |
| Private vs Clean | +0.04187 | [+0.03878, +0.04495] | [+0.03977, +0.04396] | [+0.02543, +0.06241] | 16 |
| Private vs Exact | +0.21667 | [+0.21342, +0.21991] | [+0.21420, +0.21913] | [+0.16853, +0.24966] | 16 |
| Solo adapt vs Solo exact | +0.27829 | [+0.25048, +0.30610] | [+0.23313, +0.32345] | [+0.07784, +0.43020] | 16 |
| Solo adapt vs Solo clean | -0.10464 | [-0.13242, -0.07685] | [-0.14976, -0.05951] | [-0.23629, -0.00886] | 0 |
| Solo adapt vs Solo private | -0.12788 | [-0.15566, -0.10009] | [-0.17300, -0.08276] | [-0.17870, -0.05193] | 0 |
| Solo adapt vs Solo fixed | +0.82186 | [+0.77881, +0.86489] | [+0.75195, +0.89175] | [+0.63043, +0.95075] | 16 |
| Solo adapt vs Solo shuffle | +0.38735 | [+0.32938, +0.44537] | [+0.30541, +0.46935] | [+0.35180, +0.41592] | 16 |
| Solo adapt vs Solo local | -0.20655 | [-0.23432, -0.17876] | [-0.25166, -0.16143] | [-0.25869, -0.14987] | 0 |
| Solo adapt vs Solo restart | +0.25527 | [+0.22765, +0.28290] | [+0.21041, +0.30013] | [+0.05869, +0.37971] | 16 |
| Solo private vs Solo clean | +0.02325 | [+0.02324, +0.02326] | [+0.02324, +0.02326] | [-0.05759, +0.10218] | 16 |
| Solo private vs Solo exact | +0.40617 | [+0.40597, +0.40637] | [+0.40598, +0.40636] | [+0.25655, +0.49082] | 16 |

## Destination differences

Opportunity uses hindsight. Remaining columns are support choices in percent of the original charge or counts across 16 visits.

| Home | Opportunity | Full vs Base | Adapt vs Private | Solo adapt vs Solo restart | Changed Full vs Base |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.00000 | +0.00000 | -0.05165 | -0.67033 | 0 |
| ECG | +0.02768 | +0.07996 | +0.02579 | +1.91008 | 6 |
| EEG | +0.00000 | -0.00895 | -0.09466 | +0.77806 | 16 |
| Weather | +0.00000 | +0.00000 | +0.04572 | +0.36555 | 0 |
| Microscopy | +0.05139 | +0.00337 | -0.00484 | +0.25777 | 14 |
| Astronomy | +0.00171 | +0.00000 | +0.06697 | -0.09939 | 0 |
| Seismogram | +0.00000 | -0.06147 | -0.07167 | -0.67028 | 14 |
| Satellite | +0.02538 | +0.02905 | +0.06114 | +0.03667 | 16 |
| Multilingual | +0.12333 | +0.10362 | +0.10362 | +0.59285 | 16 |

## Which pointer won?

Each row contains counts across 230,400 query ticks. Carried means the selected pointer was at least one tick old. Error means at least one mismatch in its checked past. Active requires confidence strictly over one half before mixing.

| Group | Carried | With error | Active | Active carried | Active with error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact | 0 | 0 | 203,008 | 0 | 0 |
| Clean | 134,144 | 0 | 214,160 | 131,968 | 0 |
| Private | 192,976 | 83,744 | 229,680 | 192,768 | 83,552 |
| Fixed | 196,400 | 56,716 | 230,152 | 196,392 | 56,708 |
| Adapt | 208,740 | 75,704 | 230,150 | 208,730 | 75,694 |
| Shuffle | 199,611 | 86,756 | 230,217 | 199,605 | 86,750 |
| Local | 207,056 | 82,752 | 230,112 | 207,040 | 82,736 |
| Restart | 0 | 0 | 213,462 | 0 | 0 |

## Adding two donor segments per round

Standalone, deterministic, repeated queries. Each prefix is a mean over nine homes. Adjacent savings and the omission range use the unweighted mean of the three prefixes. Historical work increases each round. No independent replication is implied.

| Method | Round | 25 bytes | 100 bytes | 200 bytes | Mean | Savings | Omission range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Adapt | 1 | 6.988468 | 6.496527 | 6.333783 | 6.606259 | — | — |
| Adapt | 2 | 7.031266 | 6.523730 | 6.353450 | 6.636149 | -0.029889 | [-0.037915, -0.018368] |
| Adapt | 3 | 7.046563 | 6.528166 | 6.355075 | 6.643268 | -0.007119 | [-0.010620, -0.000394] |
| Adapt | 4 | 7.052182 | 6.521186 | 6.350169 | 6.641179 | +0.002089 | [-0.001185, +0.006584] |
| Restart | 1 | 7.113089 | 6.565878 | 6.436970 | 6.705313 | — | — |
| Restart | 2 | 7.114315 | 6.566008 | 6.436808 | 6.705710 | — | — |
| Restart | 3 | 7.114409 | 6.566061 | 6.436793 | 6.705754 | — | — |
| Restart | 4 | 7.115755 | 6.566225 | 6.436783 | 6.706254 | — | — |
| Private | All | 7.034637 | 6.486936 | 6.309502 | 6.610358 | — | — |

| Home | Adapt 1 | Adapt 2 | Adapt 3 | Adapt 4 | Restart 4 | Private |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 8.337084 | 8.431857 | 8.492780 | 8.482635 | 8.041040 | 8.146574 |
| ECG | 5.423218 | 5.448960 | 5.428077 | 5.405547 | 6.154990 | 5.675909 |
| EEG | 6.842585 | 6.808270 | 6.825954 | 6.797671 | 7.056440 | 6.632780 |
| Weather | 5.827668 | 5.802585 | 5.813251 | 5.829327 | 6.169809 | 6.025230 |
| Microscopy | 4.063807 | 4.079520 | 4.070353 | 4.077257 | 4.331603 | 4.283910 |
| Astronomy | 7.711501 | 7.767162 | 7.768281 | 7.744669 | 7.516962 | 7.539727 |
| Seismogram | 8.429689 | 8.448095 | 8.461515 | 8.452852 | 8.114474 | 8.145693 |
| Satellite | 6.560542 | 6.556587 | 6.565767 | 6.599641 | 6.530235 | 6.653871 |
| Multilingual | 6.260241 | 6.382303 | 6.363434 | 6.381013 | 6.440735 | 6.389527 |

[Full receipt](summary.json) · [Archive](paths.npz) · [Generator](../report.py)
