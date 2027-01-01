# Learning when interleaved sequences can share counts

**Hindsight saved 0.025805%** of 961429.68 charged bits. The paired seed interval was [+0.02464, +0.02697] and the paired panel interval [+0.02431, +0.02729] percent. Dropping each home once gave [+0.019998, +0.029132] percent. The expanded class improved 107 of 144 queries for a total of 248.097 bits.

Earlier support chose Adapt in 60 of 144 visits with the full reference and 88 without native options. Full changed 60 query trajectories relative to Base. The signed saving was +0.003875% of the original charge. Standalone 200-byte losses were 5.30550 bits per byte for Adapt, 5.31198 for Private, 5.87178 for Shared and 5.35551 for Split.

## Two kinds of hindsight

The [registered whole-path search](../SCREEN.md) **missed the 2% threshold**. It adds the online and frozen foreign mixtures and every one of the 25 individual switching paths, each in both modes. Each visit gets a free fallback to Base. The savings were 0.147028% of raw pooled loss.

Choosing the cheaper of Shared and Split after each bit was disclosed saved **2.909449%** of the original charge and improved 144 of 144 queries. The seed interval was [+2.89169, +2.92718] and the panel interval [+2.88586, +2.93300] percent. Dropping each home gave [+2.804014, +3.002982] percent.

The bitwise comparison holds blending mode fixed throughout the query and retains free fallback. It bounds every convex switch between these two rounded endpoint predictions under that restriction. It cannot authorize a learner. Neither this choice nor the individual grid columns entered any support menu.

## What the controls measure

Top4 uses the four highest ranked private lags. Phase estimates separate marginal rates. Shared pools counts for the same ordered context across channels of a spacing. Split conditions on both channel and ordered context. Each spacing from 2 through 33 has depths 1, 2 and 4 in Shared and Split. Each mixture learns from prior disclosures.

Never starts with equal probabilities of the two modes and updates their probabilities with zero transition rates. Half always averages the two endpoints. Private adapts over all 25 switching rules starting uniformly. Adapt uses exactly those rules with a starting distribution learned on the other eight homes. Shuffle permutes that distribution. Local uses an equal volume of destination history.

Frozen keeps the initial foreign weights while individual switch paths continue to learn. Hard uses the most probable initial rule. Scramble learns foreign weights on balanced permutations of channel visits. Random private uses the same scrambled forecasts starting uniformly. A delayed blend averages the rounded code and pooled slot 14, ties up.

Of 5,040 forward-eligible query trajectories, 0 repeated another path within a visit. Across support and query including all diagnostic paths, 2,304 of 25,056 trajectories were duplicates. A match uses the digest of all 1,600 wire codes. The switch grid includes Never and the choice made by Hard.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Adapt against each control, with no delayed blend. A positive difference favors Adapt. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Private | First 25 | +0.028455 | [+0.02658, +0.03033] | [+0.02541, +0.03150] | [+0.02498, +0.03128] | 16 |
| Private | Next 75 | +0.000247 | [-0.00047, +0.00097] | [-0.00092, +0.00142] | [-0.00152, +0.00291] | 6 |
| Private | Last 100 | +0.005655 | [+0.00478, +0.00653] | [+0.00424, +0.00707] | [+0.00278, +0.00728] | 16 |
| Split | First 25 | +0.043957 | [+0.04208, +0.04583] | [+0.04092, +0.04700] | [+0.02092, +0.05446] | 16 |
| Split | Next 75 | +0.099047 | [+0.09833, +0.09977] | [+0.09788, +0.10022] | [+0.04500, +0.11538] | 16 |
| Split | Last 100 | +0.014754 | [+0.01388, +0.01563] | [+0.01334, +0.01617] | [-0.00226, +0.02823] | 16 |
| Shared | First 25 | +0.466332 | [+0.46446, +0.46820] | [+0.46329, +0.46937] | [+0.41214, +0.50740] | 16 |
| Shared | Next 75 | +0.554934 | [+0.55421, +0.55566] | [+0.55376, +0.55611] | [+0.49591, +0.62454] | 16 |
| Shared | Last 100 | +0.599773 | [+0.59890, +0.60064] | [+0.59836, +0.60119] | [+0.52968, +0.63880] | 16 |
| Phase | First 25 | +0.120829 | [+0.11896, +0.12270] | [+0.11779, +0.12387] | [+0.08546, +0.17746] | 16 |
| Phase | Next 75 | +0.676398 | [+0.67568, +0.67712] | [+0.67523, +0.67757] | [+0.46388, +0.78184] | 16 |
| Phase | Last 100 | +0.858163 | [+0.85729, +0.85903] | [+0.85675, +0.85958] | [+0.51740, +0.96541] | 16 |
| Scramble | First 25 | +1.236288 | [+1.23421, +1.23837] | [+1.23291, +1.23966] | [+0.94109, +1.37960] | 16 |
| Scramble | Next 75 | +1.578415 | [+1.57700, +1.57983] | [+1.57612, +1.58071] | [+1.27697, +1.75020] | 16 |
| Scramble | Last 100 | +1.592370 | [+1.59154, +1.59320] | [+1.59103, +1.59371] | [+1.34547, +1.73350] | 16 |

## Equal-size spacing exclusions

Each row omits four spacings and their three depths, leaving 84 paths in the uniform private mixture. All retains all 96. Rates use raw cumulative query bits per byte. A positive change means that removing those spacings increased cost relative to the corresponding complete bank. Brackets give the range of paired changes after dropping each destination in turn. Shared and Split have one deterministic query per home across all seeds.

### Shared

| Remainder | Omitted spacings | 25 bytes | 100 bytes | 200 bytes |
| --- | --- | ---: | ---: | ---: |
| All | None | 6.438547 | 6.014514 | 5.871779 |
| 0 | 8, 16, 24, 32 | 6.534324 | 6.242430 | 6.171687 |
| 1 | 9, 17, 25, 33 | 6.465091 | 6.012624 | 5.870815 |
| 2 | 2, 10, 18, 26 | 6.431366 | 6.012638 | 5.870815 |
| 3 | 3, 11, 19, 27 | 6.433104 | 6.012608 | 5.870815 |
| 4 | 4, 12, 20, 28 | 6.452853 | 6.017439 | 5.877621 |
| 5 | 5, 13, 21, 29 | 6.431496 | 6.012628 | 5.870815 |
| 6 | 6, 14, 22, 30 | 6.433952 | 6.012613 | 5.870815 |
| 7 | 7, 15, 23, 31 | 6.431368 | 6.012612 | 5.870815 |

| Remainder | Change at 25 | Change at 100 | Change at 200 |
| --- | ---: | ---: | ---: |
| 0 | +0.095778 [+0.07901, +0.10869] | +0.227916 [+0.18440, +0.25653] | +0.299909 [+0.26463, +0.33752] |
| 1 | +0.026545 [-0.00689, +0.03083] | -0.001890 [-0.00193, -0.00188] | -0.000964 [-0.00096, -0.00096] |
| 2 | -0.007181 [-0.00762, -0.00711] | -0.001876 [-0.00193, -0.00187] | -0.000963 [-0.00096, -0.00096] |
| 3 | -0.005443 [-0.00719, -0.00516] | -0.001906 [-0.00193, -0.00190] | -0.000964 [-0.00096, -0.00096] |
| 4 | +0.014306 [-0.00409, +0.01705] | +0.002925 [-0.00143, +0.00353] | +0.005842 [-0.00096, +0.00669] |
| 5 | -0.007051 [-0.00765, -0.00697] | -0.001886 [-0.00193, -0.00188] | -0.000963 [-0.00096, -0.00096] |
| 6 | -0.004594 [-0.00766, -0.00420] | -0.001901 [-0.00193, -0.00190] | -0.000964 [-0.00096, -0.00096] |
| 7 | -0.007178 [-0.00768, -0.00711] | -0.001902 [-0.00193, -0.00190] | -0.000964 [-0.00096, -0.00096] |

### Split

| Remainder | Omitted spacings | 25 bytes | 100 bytes | 200 bytes |
| --- | --- | ---: | ---: | ---: |
| All | None | 6.016172 | 5.567005 | 5.355515 |
| 0 | 8, 16, 24, 32 | 6.706766 | 6.277901 | 6.136798 |
| 1 | 9, 17, 25, 33 | 6.008533 | 5.565079 | 5.354552 |
| 2 | 2, 10, 18, 26 | 6.025731 | 5.565164 | 5.354551 |
| 3 | 3, 11, 19, 27 | 6.008469 | 5.565079 | 5.354552 |
| 4 | 4, 12, 20, 28 | 6.009879 | 5.565080 | 5.354552 |
| 5 | 5, 13, 21, 29 | 6.008543 | 5.565080 | 5.354552 |
| 6 | 6, 14, 22, 30 | 6.008488 | 5.565080 | 5.354552 |
| 7 | 7, 15, 23, 31 | 6.008473 | 5.565079 | 5.354551 |

| Remainder | Change at 25 | Change at 100 | Change at 200 |
| --- | ---: | ---: | ---: |
| 0 | +0.690595 [+0.57416, +0.77728] | +0.710896 [+0.64259, +0.79465] | +0.781284 [+0.70244, +0.84714] |
| 1 | -0.007639 [-0.00770, -0.00763] | -0.001926 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |
| 2 | +0.009559 [-0.00646, +0.01172] | -0.001841 [-0.00193, -0.00183] | -0.000963 [-0.00096, -0.00096] |
| 3 | -0.007703 [-0.00770, -0.00770] | -0.001926 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |
| 4 | -0.006292 [-0.00769, -0.00611] | -0.001926 [-0.00193, -0.00192] | -0.000963 [-0.00096, -0.00096] |
| 5 | -0.007629 [-0.00770, -0.00762] | -0.001926 [-0.00193, -0.00192] | -0.000963 [-0.00096, -0.00096] |
| 6 | -0.007684 [-0.00770, -0.00768] | -0.001926 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |
| 7 | -0.007699 [-0.00770, -0.00770] | -0.001926 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |

This intervention removes candidate spacings. Other retained histories can still include observations at distances divisible by a removed spacing. Encoding and periodic structure remain possible explanations.

## History intervention

Each step adds two 128-byte segments per other home. The scale of the average historical loss remains fixed and the query stays unchanged. Prior movement is the mean sum of absolute weight changes over nine homes. Changed forecasts count wire differences out of 14,400 query ticks. All paths here are standalone. The last four controls keep constant history.

The effective numbers of rules in rounds one through four were 4.935, 5.564, 5.150, 4.830. Each is the mean across destinations of the reciprocal of the sum of squared initial weights. These deterministic comparisons cannot establish sustained transfer across generations.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Prior movement | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 5.974391 | 5.481216 | 5.305446 | 5.587018 | — | — | — | — |
| R2 | 5.971812 | 5.480358 | 5.304989 | 5.585720 | 0.231215 | 14026 | +0.001298 | [+0.000696, +0.002094] |
| R3 | 5.971904 | 5.480977 | 5.305058 | 5.585980 | 0.104377 | 13781 | -0.000260 | [-0.000477, -0.000079] |
| R4 | 5.971256 | 5.481048 | 5.304991 | 5.585765 | 0.069589 | 13397 | +0.000214 | [+0.000057, +0.000326] |
| Private | 6.000670 | 5.489029 | 5.311977 | 5.600559 | — | — | — | — |
| Shared | 6.438547 | 6.014514 | 5.871779 | 6.108280 | — | — | — | — |
| Split | 6.016172 | 5.567005 | 5.355515 | 5.646231 | — | — | — | — |
| Phase | 6.093044 | 6.019237 | 6.003335 | 6.038538 | — | — | — | — |

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Private | Shared | Split | Phase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.06322 | +0.02051 | 7.11008 | 7.10495 | 7.10614 | 7.10660 | 7.12286 | 7.66205 | 7.13207 | 7.99084 |
| ECG | 0.01744 | +0.03307 | 3.99130 | 3.98518 | 3.98532 | 3.98600 | 3.99002 | 4.77963 | 3.98768 | 4.32577 |
| EEG | 0.02672 | +0.00016 | 4.24806 | 4.24586 | 4.24438 | 4.24344 | 4.26264 | 4.80162 | 4.26203 | 4.29602 |
| Weather | 0.02192 | +0.00000 | 4.35034 | 4.35299 | 4.35211 | 4.35064 | 4.37036 | 4.74872 | 4.46317 | 4.47394 |
| Microscopy | 0.02948 | +0.00591 | 3.88494 | 3.88241 | 3.88268 | 3.88273 | 3.90089 | 4.36605 | 3.90250 | 5.53841 |
| Astronomy | 0.00000 | +0.00000 | 5.61282 | 5.60778 | 5.60733 | 5.60769 | 5.60966 | 6.39215 | 5.58471 | 5.54721 |
| Seismogram | 0.00153 | -0.03068 | 7.88680 | 7.89187 | 7.89358 | 7.89262 | 7.90529 | 8.07205 | 8.03484 | 8.09596 |
| Satellite | 0.07166 | +0.00000 | 6.16032 | 6.16002 | 6.16160 | 6.16214 | 6.17442 | 6.44794 | 6.34779 | 6.60255 |
| Multilingual | 0.00000 | +0.00812 | 7.03852 | 7.04040 | 7.04067 | 7.04002 | 7.06889 | 7.70430 | 7.10129 | 7.47615 |

## Support-selected forecasts

Each row gives cumulative raw loss in bits per byte. Lower is better. Each menu takes the first cheapest trajectory on all 200 support bytes and keeps it at each query prefix. Solo excludes the delayed blend. Base includes the seven original options, Top4, Phase, Shared, Split, Never, Half and Private. Full adds Adapt. Null adds Shuffle. Restricted retains only standalone external options and neutral half.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.542633 | 5.990379 | 5.859069 |
| Delayed | 6.381047 | 5.770081 | 5.624520 |
| Transfer | 6.496141 | 6.065974 | 5.967399 |
| Cold | 6.974171 | 6.557680 | 6.473301 |
| Fresh0 | 6.957459 | 6.360997 | 6.138981 |
| Fresh14 | 6.833277 | 6.149363 | 5.927383 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Native | 6.382035 | 5.770845 | 5.625608 |
| Top4 | 6.364649 | 5.720297 | 5.576934 |
| Solo top4 | 6.843760 | 6.139739 | 5.955166 |
| Phase | 6.056172 | 5.606836 | 5.517989 |
| Solo phase | 6.093044 | 6.019237 | 6.003335 |
| Shared | 6.284276 | 5.715834 | 5.570782 |
| Solo shared | 6.438547 | 6.014514 | 5.871779 |
| Split | 5.981196 | 5.403945 | 5.250112 |
| Solo split | 6.016172 | 5.567005 | 5.355515 |
| Never | 6.011834 | 5.414457 | 5.268653 |
| Solo never | 6.039891 | 5.540425 | 5.360515 |
| Half | 6.069638 | 5.499302 | 5.348586 |
| Solo half | 6.030606 | 5.572302 | 5.414586 |
| Private | 6.018092 | 5.415433 | 5.257188 |
| Solo private | 6.000670 | 5.489029 | 5.311977 |
| Adapt | 5.998789 | 5.409805 | 5.252619 |
| Solo adapt | 5.972215 | 5.481730 | 5.305500 |
| Shuffle | 6.022721 | 5.418071 | 5.259164 |
| Solo shuffle | 6.010857 | 5.497817 | 5.318189 |
| Local | 5.990935 | 5.406294 | 5.252228 |
| Solo local | 5.962843 | 5.470630 | 5.301551 |
| Frozen | 5.988568 | 5.410532 | 5.253913 |
| Solo frozen | 5.964317 | 5.491629 | 5.308958 |
| Hard | 5.992919 | 5.412111 | 5.252689 |
| Solo hard | 5.980144 | 5.513576 | 5.320760 |
| Scramble | 6.610591 | 6.084708 | 5.944489 |
| Solo scramble | 7.208503 | 6.974613 | 6.848127 |
| Random private | 6.616818 | 6.087273 | 5.945751 |
| Solo random private | 7.220730 | 6.980922 | 6.851652 |
| Base | 6.068605 | 5.456150 | 5.288818 |
| Full | 6.066538 | 5.454495 | 5.287524 |
| Null | 6.068173 | 5.455722 | 5.288403 |
| Restricted base | 6.150273 | 5.561283 | 5.388219 |
| Restricted full | 6.139885 | 5.557765 | 5.383660 |
| Restricted null | 6.151251 | 5.561888 | 5.388513 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.003875 | [-0.00049, +0.00824] | [-0.00254, +0.01028] | [+0.00039, +0.00849] | 12 | 60 |
| Full vs Null | +0.002632 | [-0.00195, +0.00720] | [-0.00388, +0.00914] | [-0.00098, +0.00708] | 12 | 60 |
| Restricted full vs Restricted base | +0.013657 | [+0.01222, +0.01510] | [+0.01132, +0.01599] | [+0.01110, +0.01606] | 16 | 88 |
| Restricted full vs Restricted null | +0.014539 | [+0.01253, +0.01655] | [+0.01139, +0.01768] | [+0.01205, +0.01675] | 16 | 90 |
| Base vs Native | +1.008870 | [+0.91962, +1.09780] | [+0.91673, +1.10070] | [+0.88120, +1.09535] | 16 | 136 |
| Full vs Pool | +1.712084 | [+1.64533, +1.77851] | [+1.64467, +1.77918] | [+1.61783, +1.85949] | 16 | 144 |
| Full vs Delayed | +1.009484 | [+0.92220, +1.09645] | [+0.91807, +1.10058] | [+0.87919, +1.09602] | 16 | 136 |
| Adapt vs Native | +1.117304 | [+1.03279, +1.20150] | [+1.03278, +1.20150] | [+1.00122, +1.20296] | 16 | 144 |
| Null vs Base | +0.001243 | [+0.00006, +0.00242] | [-0.00012, +0.00261] | [+0.00021, +0.00141] | 7 | 15 |
| Restricted null vs Restricted base | -0.000881 | [-0.00207, +0.00031] | [-0.00260, +0.00084] | [-0.00121, +0.00020] | 4 | 20 |
| Split vs Phase | +0.802436 | [+0.77472, +0.83003] | [+0.77379, +0.83096] | [+0.56300, +0.90560] | 16 | 144 |
| Split vs Shared | +0.960578 | [+0.93949, +0.98162] | [+0.93944, +0.98167] | [+0.87334, +1.03570] | 16 | 144 |
| Scramble vs Random private | +0.003780 | [+0.00249, +0.00507] | [+0.00169, +0.00587] | [+0.00301, +0.00591] | 16 | 144 |
| Adapt vs Top4 | +0.971498 | [+0.95048, +0.99246] | [+0.94375, +0.99919] | [+0.87774, +1.04036] | 16 | 144 |
| Adapt vs Phase | +0.794926 | [+0.76803, +0.82171] | [+0.76293, +0.82682] | [+0.55300, +0.90086] | 16 | 144 |
| Adapt vs Shared | +0.953068 | [+0.93330, +0.97280] | [+0.92682, +0.97927] | [+0.84513, +1.02849] | 16 | 144 |
| Adapt vs Split | -0.007510 | [-0.02141, +0.00639] | [-0.02337, +0.00836] | [-0.02820, +0.00529] | 5 | 144 |
| Adapt vs Never | +0.048031 | [+0.03322, +0.06284] | [+0.03049, +0.06557] | [+0.03224, +0.06435] | 15 | 144 |
| Adapt vs Half | +0.287472 | [+0.27499, +0.29995] | [+0.27089, +0.30405] | [+0.26545, +0.32305] | 16 | 144 |
| Adapt vs Private | +0.013687 | [+0.00621, +0.02116] | [+0.00377, +0.02360] | [+0.01084, +0.01629] | 15 | 144 |
| Adapt vs Shuffle | +0.019606 | [+0.00701, +0.03220] | [+0.00307, +0.03614] | [+0.01617, +0.02274] | 14 | 144 |
| Adapt vs Local | -0.001170 | [-0.00497, +0.00263] | [-0.00681, +0.00447] | [-0.00515, +0.00186] | 8 | 144 |
| Adapt vs Frozen | +0.003877 | [-0.00388, +0.01163] | [-0.00821, +0.01596] | [-0.00163, +0.01236] | 9 | 144 |
| Adapt vs Hard | +0.000211 | [-0.01995, +0.02035] | [-0.03204, +0.03244] | [-0.01554, +0.01123] | 7 | 144 |
| Adapt vs Scramble | +2.072522 | [+2.03916, +2.10575] | [+2.03786, +2.10704] | [+1.76127, +2.26865] | 16 | 144 |
| Adapt vs Random private | +2.076302 | [+2.04307, +2.10940] | [+2.04201, +2.11046] | [+1.76552, +2.27456] | 16 | 144 |
| Solo split vs Solo phase | +1.940570 | [+1.93906, +1.94208] | [+1.93901, +1.94214] | [+1.17617, +2.20005] | 16 | 144 |
| Solo split vs Solo shared | +1.546489 | [+1.54529, +1.54770] | [+1.54524, +1.54774] | [+1.38049, +1.71247] | 16 | 144 |
| Solo scramble vs Solo random private | +0.010560 | [+0.00956, +0.01156] | [+0.00894, +0.01218] | [+0.00906, +0.01297] | 16 | 144 |
| Solo adapt vs Solo top4 | +1.946100 | [+1.94435, +1.94785] | [+1.94397, +1.94823] | [+1.85281, +2.07470] | 16 | 144 |
| Solo adapt vs Solo phase | +2.090390 | [+2.08859, +2.09219] | [+2.08830, +2.09249] | [+1.32278, +2.36349] | 16 | 144 |
| Solo adapt vs Solo shared | +1.696309 | [+1.69462, +1.69800] | [+1.69412, +1.69850] | [+1.54361, +1.83841] | 16 | 144 |
| Solo adapt vs Solo split | +0.149821 | [+0.14803, +0.15161] | [+0.14692, +0.15272] | [+0.11142, +0.17209] | 16 | 144 |
| Solo adapt vs Solo never | +0.164800 | [+0.16301, +0.16658] | [+0.16191, +0.16769] | [+0.12642, +0.18708] | 16 | 144 |
| Solo adapt vs Solo half | +0.326770 | [+0.32503, +0.32850] | [+0.32397, +0.32957] | [+0.28208, +0.37252] | 16 | 144 |
| Solo adapt vs Solo private | +0.019401 | [+0.01757, +0.02123] | [+0.01642, +0.02238] | [+0.01753, +0.02250] | 16 | 144 |
| Solo adapt vs Solo shuffle | +0.038010 | [+0.02756, +0.04845] | [+0.02910, +0.04691] | [+0.03357, +0.04318] | 16 | 144 |
| Solo adapt vs Solo local | -0.011831 | [-0.01368, -0.00999] | [-0.01483, -0.00884] | [-0.01531, -0.00842] | 0 | 144 |
| Solo adapt vs Solo frozen | +0.010357 | [+0.00618, +0.01454] | [+0.00357, +0.01715] | [+0.00559, +0.01721] | 14 | 144 |
| Solo adapt vs Solo hard | +0.045712 | [+0.02355, +0.06786] | [+0.00972, +0.08169] | [+0.03443, +0.05271] | 16 | 144 |
| Solo adapt vs Solo scramble | +4.620998 | [+4.61797, +4.62404] | [+4.61897, +4.62304] | [+3.78341, +5.11774] | 16 | 144 |
| Solo adapt vs Solo random private | +4.631558 | [+4.62837, +4.63475] | [+4.62900, +4.63413] | [+3.79356, +5.13071] | 16 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.005333 | [+0.00353, +0.00713] | [+0.00269, +0.00797] | [+0.00333, +0.00605] | 16 |
| Full vs Null | +0.004934 | [+0.00309, +0.00677] | [+0.00222, +0.00764] | [+0.00310, +0.00559] | 16 |
| Restricted full vs Restricted base | +0.014275 | [+0.01269, +0.01585] | [+0.01170, +0.01684] | [+0.01179, +0.01615] | 16 |
| Restricted full vs Restricted null | +0.013164 | [+0.01119, +0.01514] | [+0.01020, +0.01612] | [+0.01084, +0.01489] | 16 |
| Base vs Native | +1.210429 | [+1.12376, +1.29675] | [+1.13017, +1.29035] | [+1.10931, +1.30201] | 16 |
| Full vs Pool | +1.919427 | [+1.84909, +1.98941] | [+1.85479, +1.98372] | [+1.80580, +2.08728] | 16 |
| Full vs Delayed | +1.216827 | [+1.12896, +1.30435] | [+1.13348, +1.29983] | [+1.11385, +1.30898] | 16 |
| Adapt vs Native | +1.172046 | [+1.08237, +1.26137] | [+1.08706, +1.25668] | [+1.06317, +1.26490] | 16 |
| Null vs Base | +0.000399 | [+0.00009, +0.00070] | [+0.00003, +0.00077] | [+0.00024, +0.00045] | 8 |
| Restricted null vs Restricted base | +0.001110 | [-0.00005, +0.00228] | [-0.00032, +0.00254] | [+0.00093, +0.00126] | 8 |
| Split vs Phase | +0.837304 | [+0.82203, +0.85252] | [+0.82463, +0.84992] | [+0.60201, +0.94815] | 16 |
| Split vs Shared | +1.032345 | [+1.01394, +1.05070] | [+1.01354, +1.05111] | [+0.94448, +1.11656] | 16 |
| Scramble vs Random private | +0.003780 | [+0.00249, +0.00507] | [+0.00169, +0.00587] | [+0.00301, +0.00591] | 16 |
| Adapt vs Top4 | +1.030566 | [+1.00288, +1.05816] | [+0.99963, +1.06141] | [+0.94458, +1.10691] | 16 |
| Adapt vs Phase | +0.816656 | [+0.79457, +0.83865] | [+0.79380, +0.83941] | [+0.57663, +0.92982] | 16 |
| Adapt vs Shared | +1.011697 | [+0.98644, +1.03688] | [+0.98387, +1.03944] | [+0.91198, +1.09454] | 16 |
| Adapt vs Split | -0.020648 | [-0.02983, -0.01150] | [-0.03258, -0.00875] | [-0.03250, -0.01014] | 2 |
| Adapt vs Never | +0.036006 | [+0.02698, +0.04499] | [+0.02441, +0.04757] | [+0.01938, +0.05077] | 16 |
| Adapt vs Half | +0.279781 | [+0.27284, +0.28671] | [+0.27017, +0.28939] | [+0.25677, +0.31830] | 16 |
| Adapt vs Private | +0.010830 | [+0.00784, +0.01381] | [+0.00622, +0.01544] | [+0.00882, +0.01401] | 16 |
| Adapt vs Shuffle | +0.015142 | [+0.00713, +0.02314] | [+0.00451, +0.02576] | [+0.01114, +0.01903] | 12 |
| Adapt vs Local | -0.009537 | [-0.01206, -0.00702] | [-0.01354, -0.00553] | [-0.01350, -0.00678] | 0 |
| Adapt vs Frozen | +0.006162 | [-0.00263, +0.01496] | [-0.00802, +0.02034] | [+0.00086, +0.01494] | 10 |
| Adapt vs Hard | +0.008128 | [-0.01428, +0.03052] | [-0.02819, +0.04443] | [-0.00594, +0.01855] | 8 |
| Adapt vs Scramble | +2.131590 | [+2.08899, +2.17401] | [+2.09061, +2.17240] | [+1.80941, +2.33395] | 16 |
| Adapt vs Random private | +2.135370 | [+2.09304, +2.17753] | [+2.09515, +2.17542] | [+1.81367, +2.33986] | 16 |
| Solo split vs Solo phase | +1.940570 | [+1.93906, +1.94208] | [+1.93901, +1.94214] | [+1.17617, +2.20005] | 16 |
| Solo split vs Solo shared | +1.546489 | [+1.54529, +1.54770] | [+1.54524, +1.54774] | [+1.38049, +1.71247] | 16 |
| Solo scramble vs Solo random private | +0.010560 | [+0.00956, +0.01156] | [+0.00894, +0.01218] | [+0.00906, +0.01297] | 16 |
| Solo adapt vs Solo top4 | +1.946100 | [+1.94435, +1.94785] | [+1.94397, +1.94823] | [+1.85281, +2.07470] | 16 |
| Solo adapt vs Solo phase | +2.090390 | [+2.08859, +2.09219] | [+2.08830, +2.09249] | [+1.32278, +2.36349] | 16 |
| Solo adapt vs Solo shared | +1.696309 | [+1.69462, +1.69800] | [+1.69412, +1.69850] | [+1.54361, +1.83841] | 16 |
| Solo adapt vs Solo split | +0.149821 | [+0.14803, +0.15161] | [+0.14692, +0.15272] | [+0.11142, +0.17209] | 16 |
| Solo adapt vs Solo never | +0.164800 | [+0.16301, +0.16658] | [+0.16191, +0.16769] | [+0.12642, +0.18708] | 16 |
| Solo adapt vs Solo half | +0.326770 | [+0.32503, +0.32850] | [+0.32397, +0.32957] | [+0.28208, +0.37252] | 16 |
| Solo adapt vs Solo private | +0.019401 | [+0.01757, +0.02123] | [+0.01642, +0.02238] | [+0.01753, +0.02250] | 16 |
| Solo adapt vs Solo shuffle | +0.038010 | [+0.02756, +0.04845] | [+0.02910, +0.04691] | [+0.03357, +0.04318] | 16 |
| Solo adapt vs Solo local | -0.011831 | [-0.01368, -0.00999] | [-0.01483, -0.00884] | [-0.01531, -0.00842] | 0 |
| Solo adapt vs Solo frozen | +0.010357 | [+0.00618, +0.01454] | [+0.00357, +0.01715] | [+0.00559, +0.01721] | 14 |
| Solo adapt vs Solo hard | +0.045712 | [+0.02355, +0.06786] | [+0.00972, +0.08169] | [+0.03443, +0.05271] | 16 |
| Solo adapt vs Solo scramble | +4.620998 | [+4.61797, +4.62404] | [+4.61897, +4.62304] | [+3.78341, +5.11774] | 16 |
| Solo adapt vs Solo random private | +4.631558 | [+4.62837, +4.63475] | [+4.62900, +4.63413] | [+3.79356, +5.13071] | 16 |

## Physical work and checkpoint checks

The study used **493.33 CPU seconds** and **159.83 elapsed seconds** including historical fitting, both private fragments, candidate search, diagnostics and restart. Counts describe calculation sizes. A mixture term is one input to a weighted forecast.

* The sandbox ran 864 visits. The judge compared 460,800 full packets across two schedules. The seed 16 restart at support byte 81 reproduced all 952 remaining packets and the synchronized state. Native work totaled 44,369,664 neuron steps including 132,864 for the restart.
* The 72 training segments and 18 recipient fragments yielded 45,932,544 channel forecasts across both layouts. Shared and Split used 39,370,752 terms. Phase used 921,600 terms. The switch grid produced 5,126,400 forecasts.
* Preparing the top-four control generated 7,372,800 lag forecasts, reindexed 46,006,272 earlier entries and computed 115,200 suffix predictions.
* Prior fitting priced 3,686,400 historical forecasts. The comparison used 468 fitted priors including 36 for growing histories, plus 144 permutations. History reporting recomputes those 36 priors. Each prior uses 25 binary64 weights, or 200 bytes before private state and workspace.
* Online switching mixtures used 70,560,000 terms including growing histories. Frozen mixtures used 11,520,000. The judge priced 36,864,000 external predictions including the grid and bitwise choices plus 57,600 growing-history predictions. Spacing exclusions used 38,707,200 terms and 460,800 final prices.
* The original denominator adds 5,504 program bits and 51,200 steps at 1/65,536 bit per step to pooled raw loss per query. The optimistic decision waives additional fitting, support, search, storage and evaluation costs. These repeated home comparisons establish no matched-compute superiority, retention or generalization to new kinds.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
