# Sharing evidence between paired contexts

**Hindsight saved 0.062337%** of 957331.21 charged bits. The paired seed interval was [+0.05675, +0.06792] and the paired panel interval [+0.05651, +0.06816] percent. Dropping each home once gave [+0.049972, +0.070705] percent. The expanded class improved 63 of 144 queries for a total of 596.772 bits.

The [gate](../SCREEN.md) adds every permitted fixed table for each setting. Full in the forward comparisons adds only the foreign fit. The oracle columns cannot be selected on support.

## Pooling decisions

Counts are summed over all 144 query visits, 1,600 ticks and eight candidate lags before choosing a trajectory. Both offsets use identical actions. Equal predictions can arise from different strengths.

| Rule | Separate | Quarter | Half | Three quarters | Merged |
| --- | ---: | ---: | ---: | ---: | ---: |
| Private | 985,792 | 169,808 | 165,392 | 153,904 | 368,304 |
| Foreign | 848,704 | 220,828 | 397,330 | 236,360 | 139,978 |
| Shuffled | 917,421 | 332,557 | 330,571 | 165,636 | 97,015 |
| Historical local | 884,288 | 287,616 | 168,576 | 284,672 | 218,048 |

Of 24,048 forward-eligible query forecasts, 2,016 duplicate another trajectory within the same visit. This includes the eight equivalent lag choices for the separate predictor at each offset.

## Lags frozen for the history diagnostic

The first round selects each lag on earlier support. All comparisons in the next two tables are standalone. Changed cells are counted out of 576 per transition and changed forecasts out of 14,400.

Speech 3, ECG 4, EEG 3, Weather 4, Microscopy 1, Astronomy 1, Seismogram 8, Satellite 6, Multilingual 6.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Changed cells | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.665194 | 6.469833 | 6.334373 | 6.489800 | — | — | — | — |
| R2 | 6.668160 | 6.453473 | 6.323297 | 6.481643 | 108 | 2194 | +0.008157 | [+0.003759, +0.009941] |
| R3 | 6.668107 | 6.453835 | 6.323574 | 6.481839 | 55 | 960 | -0.000195 | [-0.000852, +0.000284] |
| R4 | 6.670675 | 6.459576 | 6.327398 | 6.485883 | 62 | 790 | -0.004044 | [-0.005241, -0.000276] |
| Bayesian | 6.687781 | 6.512662 | 6.371682 | 6.524042 | — | — | — | — |
| Private | 6.689462 | 6.439666 | 6.293738 | 6.474288 | — | — | — | — |
| Separate | 6.763009 | 6.603316 | 6.465986 | 6.610770 | — | — | — | — |
| Merged | 6.742003 | 6.605500 | 6.472836 | 6.606780 | — | — | — | — |

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Bayesian | Private | Separate | Merged |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000 | +0.00000 | 8.53419 | 8.51524 | 8.51927 | 8.51374 | 8.67440 | 8.50038 | 8.76205 | 8.75937 |
| ECG | 0.00000 | +0.00000 | 6.44394 | 6.45006 | 6.45138 | 6.45152 | 6.46049 | 6.43874 | 6.53477 | 6.65938 |
| EEG | 0.00694 | +0.00000 | 6.34905 | 6.34693 | 6.34691 | 6.34574 | 6.32909 | 6.30779 | 6.50725 | 6.23870 |
| Weather | 0.01128 | +0.00000 | 5.45048 | 5.45036 | 5.45014 | 5.45132 | 5.44810 | 5.46566 | 5.56709 | 5.41221 |
| Microscopy | 0.16222 | +0.00000 | 4.88122 | 4.87857 | 4.88006 | 4.88014 | 4.82810 | 4.79414 | 4.92353 | 4.95644 |
| Astronomy | 0.06809 | +0.00000 | 6.70013 | 6.68863 | 6.69086 | 6.68850 | 6.73226 | 6.77148 | 6.82087 | 6.82612 |
| Seismogram | 0.00005 | +0.00000 | 8.53208 | 8.48874 | 8.48877 | 8.52296 | 8.67062 | 8.43544 | 8.73872 | 8.74634 |
| Satellite | 0.15721 | +0.00000 | 5.53144 | 5.53550 | 5.53045 | 5.53039 | 5.56298 | 5.54563 | 5.62915 | 5.62572 |
| Multilingual | 0.16176 | +0.00000 | 5.98568 | 5.98077 | 5.97870 | 5.98862 | 6.01032 | 6.00933 | 6.01351 | 6.23672 |

## Support-selected forecasts

Each row gives cumulative query loss in raw bits per byte. Lower is better. Choose on all 200 support bytes and retain the index at each query prefix. Solo excludes the native mixture. Base includes the original choices, all constant strengths, Bayesian and private estimates. Full adds the foreign rule, Null its permutation. Restricted menus use only standalone predictions and neutral half.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.307200 | 5.867186 | 5.716761 |
| Delayed | 6.132537 | 5.633862 | 5.505164 |
| Transfer | 6.206268 | 5.898220 | 5.793921 |
| Cold | 6.980008 | 6.576571 | 6.435656 |
| Fresh0 | 6.891233 | 6.311682 | 6.013778 |
| Fresh14 | 6.744497 | 6.086485 | 5.814803 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Native | 6.137445 | 5.637928 | 5.506452 |
| Separate | 6.235967 | 5.783929 | 5.629921 |
| Solo separate | 6.763009 | 6.603316 | 6.465986 |
| Quarter | 6.214369 | 5.761176 | 5.612721 |
| Solo quarter | 6.707395 | 6.505693 | 6.367173 |
| Half | 6.200998 | 5.750992 | 5.607015 |
| Solo half | 6.700073 | 6.486213 | 6.339613 |
| Threequarter | 6.196414 | 5.752761 | 5.613228 |
| Solo threequarter | 6.674691 | 6.495285 | 6.367083 |
| Merged | 6.201424 | 5.767581 | 5.631722 |
| Solo merged | 6.730402 | 6.588254 | 6.462172 |
| Bayes | 6.208623 | 5.752043 | 5.600036 |
| Solo bayes | 6.685720 | 6.509406 | 6.367234 |
| Private | 6.199717 | 5.737992 | 5.594975 |
| Solo private | 6.708943 | 6.444619 | 6.309409 |
| Adapt | 6.213293 | 5.755355 | 5.605654 |
| Solo adapt | 6.692050 | 6.469235 | 6.340628 |
| Shuffle | 6.225174 | 5.770576 | 5.619447 |
| Solo shuffle | 6.735934 | 6.556587 | 6.418255 |
| Local | 6.203382 | 5.726324 | 5.583045 |
| Solo local | 6.660986 | 6.408080 | 6.285761 |
| Base | 6.073441 | 5.596872 | 5.448321 |
| Full | 6.073441 | 5.596872 | 5.448321 |
| Null | 6.073333 | 5.596785 | 5.448486 |
| Restricted base | 6.556698 | 6.286962 | 6.168324 |
| Restricted full | 6.558608 | 6.287809 | 6.168430 |
| Restricted null | 6.556698 | 6.286962 | 6.168324 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | +0.000496 | [-0.00170, +0.00269] | [-0.00201, +0.00300] | [-0.00047, +0.00103] | 1 | 2 |
| Restricted full vs Restricted base | -0.000317 | [-0.00078, +0.00014] | [-0.00107, +0.00043] | [-0.00036, +0.00000] | 0 | 2 |
| Restricted full vs Restricted null | -0.000317 | [-0.00078, +0.00014] | [-0.00107, +0.00043] | [-0.00036, +0.00000] | 0 | 2 |
| Base vs Native | +0.174879 | [+0.14022, +0.20949] | [+0.13623, +0.21348] | [+0.09102, +0.20492] | 16 | 60 |
| Full vs Pool | +0.807564 | [+0.76338, +0.85171] | [+0.75314, +0.86194] | [+0.73631, +0.89810] | 16 | 144 |
| Full vs Delayed | +0.171005 | [+0.14392, +0.19806] | [+0.14030, +0.20169] | [+0.09089, +0.20092] | 16 | 61 |
| Adapt vs Separate | +0.073004 | [+0.06797, +0.07803] | [+0.06562, +0.08038] | [+0.05191, +0.10160] | 16 | 144 |
| Adapt vs Quarter | +0.021260 | [+0.01620, +0.02632] | [+0.01361, +0.02891] | [+0.00996, +0.03805] | 16 | 144 |
| Adapt vs Half | +0.004096 | [-0.00139, +0.00959] | [-0.00430, +0.01250] | [-0.00350, +0.01042] | 12 | 144 |
| Adapt vs Threequarter | +0.022785 | [+0.01620, +0.02938] | [+0.01266, +0.03292] | [+0.00826, +0.03519] | 14 | 144 |
| Adapt vs Merged | +0.078423 | [+0.07030, +0.08656] | [+0.06595, +0.09091] | [+0.05209, +0.10121] | 16 | 144 |
| Adapt vs Bayes | -0.016899 | [-0.02157, -0.01223] | [-0.02393, -0.00987] | [-0.03700, -0.00229] | 0 | 144 |
| Adapt vs Private | -0.032125 | [-0.03711, -0.02714] | [-0.03910, -0.02515] | [-0.04186, -0.01929] | 0 | 144 |
| Adapt vs Shuffle | +0.041495 | [+0.03092, +0.05206] | [+0.03054, +0.05244] | [+0.02681, +0.06028] | 16 | 144 |
| Adapt vs Local | -0.068017 | [-0.07264, -0.06339] | [-0.07525, -0.06078] | [-0.08056, -0.05394] | 0 | 144 |
| Private vs Separate | +0.105128 | [+0.10108, +0.10917] | [+0.10138, +0.10887] | [+0.08635, +0.12413] | 16 | 144 |
| Private vs Bayes | +0.015226 | [+0.01196, +0.01849] | [+0.01255, +0.01790] | [-0.00446, +0.03297] | 16 | 144 |
| Bayes vs Separate | +0.089903 | [+0.08813, +0.09167] | [+0.08839, +0.09141] | [+0.08057, +0.10744] | 16 | 144 |
| Solo adapt vs Solo separate | +0.377124 | [+0.36807, +0.38618] | [+0.36242, +0.39182] | [+0.29438, +0.45048] | 16 | 144 |
| Solo adapt vs Solo quarter | +0.079857 | [+0.07078, +0.08893] | [+0.06512, +0.09459] | [+0.03990, +0.11881] | 16 | 144 |
| Solo adapt vs Solo half | -0.003054 | [-0.01213, +0.00602] | [-0.01780, +0.01168] | [-0.01908, +0.01135] | 8 | 144 |
| Solo adapt vs Solo threequarter | +0.079586 | [+0.07051, +0.08866] | [+0.06485, +0.09432] | [+0.04096, +0.10601] | 16 | 144 |
| Solo adapt vs Solo merged | +0.365649 | [+0.35659, +0.37470] | [+0.35094, +0.38035] | [+0.27854, +0.42280] | 16 | 144 |
| Solo adapt vs Solo bayes | +0.080040 | [+0.07097, +0.08911] | [+0.06531, +0.09477] | [+0.03186, +0.11101] | 16 | 144 |
| Solo adapt vs Solo private | -0.093917 | [-0.10300, -0.08484] | [-0.10867, -0.07917] | [-0.12414, -0.06703] | 0 | 144 |
| Solo adapt vs Solo shuffle | +0.233530 | [+0.19569, +0.27132] | [+0.20237, +0.26464] | [+0.17793, +0.27745] | 16 | 144 |
| Solo adapt vs Solo local | -0.165060 | [-0.17415, -0.15597] | [-0.17982, -0.15030] | [-0.19011, -0.13509] | 0 | 144 |
| Solo private vs Solo separate | +0.471041 | [+0.47072, +0.47136] | [+0.47068, +0.47141] | [+0.37535, +0.54095] | 16 | 144 |
| Solo private vs Solo bayes | +0.173957 | [+0.17384, +0.17408] | [+0.17382, +0.17409] | [+0.10024, +0.21132] | 16 | 144 |
| Solo bayes vs Solo separate | +0.297084 | [+0.29688, +0.29729] | [+0.29685, +0.29731] | [+0.26252, +0.34730] | 16 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.001858 | [+0.00130, +0.00242] | [+0.00108, +0.00264] | [+0.00008, +0.00211] | 14 |
| Full vs Null | +0.001727 | [+0.00107, +0.00238] | [+0.00092, +0.00253] | [-0.00007, +0.00209] | 13 |
| Restricted full vs Restricted base | +0.000974 | [-0.00001, +0.00196] | [-0.00063, +0.00258] | [+0.00038, +0.00111] | 4 |
| Restricted full vs Restricted null | +0.000974 | [-0.00001, +0.00196] | [-0.00063, +0.00258] | [+0.00038, +0.00111] | 4 |
| Base vs Native | +0.202070 | [+0.18181, +0.22230] | [+0.18293, +0.22117] | [+0.12295, +0.22922] | 16 |
| Full vs Pool | +0.844248 | [+0.79910, +0.88935] | [+0.78779, +0.90066] | [+0.77466, +0.93912] | 16 |
| Full vs Delayed | +0.207689 | [+0.18900, +0.22634] | [+0.19068, +0.22467] | [+0.12924, +0.23506] | 16 |
| Adapt vs Separate | +0.127572 | [+0.12418, +0.13096] | [+0.12229, +0.13285] | [+0.10841, +0.14870] | 16 |
| Adapt vs Quarter | +0.047763 | [+0.04437, +0.05116] | [+0.04232, +0.05320] | [+0.03704, +0.06053] | 16 |
| Adapt vs Half | +0.000027 | [-0.00361, +0.00366] | [-0.00581, +0.00586] | [-0.00423, +0.00471] | 9 |
| Adapt vs Threequarter | -0.017097 | [-0.02103, -0.01317] | [-0.02330, -0.01089] | [-0.02722, -0.00692] | 0 |
| Adapt vs Merged | -0.001839 | [-0.00617, +0.00250] | [-0.00844, +0.00476] | [-0.02695, +0.01531] | 7 |
| Adapt vs Bayes | +0.006327 | [+0.00293, +0.00972] | [+0.00087, +0.01178] | [-0.00825, +0.01523] | 13 |
| Adapt vs Private | -0.059330 | [-0.06295, -0.05571] | [-0.06513, -0.05353] | [-0.07059, -0.05020] | 0 |
| Adapt vs Shuffle | +0.051911 | [+0.04273, +0.06109] | [+0.04231, +0.06151] | [+0.03947, +0.06217] | 16 |
| Adapt vs Local | -0.079610 | [-0.08340, -0.07582] | [-0.08558, -0.07365] | [-0.09250, -0.07169] | 0 |
| Private vs Separate | +0.186902 | [+0.18540, +0.18840] | [+0.18538, +0.18842] | [+0.15861, +0.21133] | 16 |
| Private vs Bayes | +0.065657 | [+0.06444, +0.06688] | [+0.06426, +0.06705] | [+0.04195, +0.07786] | 16 |
| Bayes vs Separate | +0.121245 | [+0.12039, +0.12210] | [+0.12059, +0.12190] | [+0.11292, +0.13346] | 16 |
| Solo adapt vs Solo separate | +0.490544 | [+0.48164, +0.49944] | [+0.47609, +0.50499] | [+0.41003, +0.54635] | 16 |
| Solo adapt vs Solo quarter | +0.140020 | [+0.13107, +0.14896] | [+0.12548, +0.15455] | [+0.09589, +0.17003] | 16 |
| Solo adapt vs Solo half | +0.000798 | [-0.00817, +0.00976] | [-0.01377, +0.01536] | [-0.01950, +0.01168] | 8 |
| Solo adapt vs Solo threequarter | +0.011319 | [+0.00235, +0.02028] | [-0.00325, +0.02588] | [-0.01918, +0.03815] | 10 |
| Solo adapt vs Solo merged | +0.195455 | [+0.18651, +0.20439] | [+0.18093, +0.20997] | [+0.12176, +0.24616] | 16 |
| Solo adapt vs Solo bayes | +0.135351 | [+0.12640, +0.14430] | [+0.12081, +0.14988] | [+0.08483, +0.16165] | 16 |
| Solo adapt vs Solo private | -0.149371 | [-0.15837, -0.14038] | [-0.16398, -0.13477] | [-0.16593, -0.11287] | 0 |
| Solo adapt vs Solo shuffle | +0.240975 | [+0.20925, +0.27269] | [+0.21231, +0.26964] | [+0.19068, +0.26551] | 16 |
| Solo adapt vs Solo local | -0.170768 | [-0.17977, -0.16178] | [-0.18538, -0.15617] | [-0.19393, -0.12935] | 0 |
| Solo private vs Solo separate | +0.639916 | [+0.63948, +0.64035] | [+0.63942, +0.64041] | [+0.53315, +0.70108] | 16 |
| Solo private vs Solo bayes | +0.284722 | [+0.28453, +0.28492] | [+0.28450, +0.28494] | [+0.19770, +0.31870] | 16 |
| Solo bayes vs Solo separate | +0.355194 | [+0.35495, +0.35544] | [+0.35492, +0.35547] | [+0.32059, +0.39351] | 16 |

[Study](../README.md) · [Receipt](summary.json) · [Costs and digests](paths.npz)
