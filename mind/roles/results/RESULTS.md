# Transferring rules over predictive lag ranks

**Hindsight saved 0.131228%** of 955862.45 charged bits. The paired seed interval was [+0.12478, +0.13766] and the paired panel interval [+0.12231, +0.14013] percent. Dropping each home once gave [+0.108155, +0.147853] percent. The expanded class improved 103 of 144 queries for a total of 1254.355 bits.

The [registered cell search](../SCREEN.md) **missed the 2% implementation threshold**. The saving relative to raw pooled loss was 0.768722%.

Earlier support selected the foreign addition in 5 of 144 visits with native options and 10 of 144 without them. With the complete reference this changed 5 query paths and saved -0.002704% of the original charge. At 200 bytes standalone Adapt used 5.86169 raw bits per byte, Private 6.25242, Absolute 6.03382 and Anchored 6.07635.

## Three retrospective bounds

Each row gives free fallback to the same best whole-query Base path. Each added strategy can use one blending mode throughout the query. All masks index the six dynamically reassigned lags. A fixed mask can therefore refer to different physical lags from one block to the next.

| Rule | Queries improved | Charged savings | Seed 95% | Panel 95% | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed | 30 | 0.020766% | [+0.01714, +0.02438] | [+0.01657, +0.02496] | [+0.00413, +0.02356] |
| Cell | 103 | 0.131228% | [+0.12478, +0.13766] | [+0.12231, +0.14013] | [+0.10816, +0.14785] |
| Block | 112 | 0.322470% | [+0.31553, +0.32941] | [+0.31225, +0.33268] | [+0.29403, +0.36332] |

Fixed selects one of 64 masks for the whole query. Cell selects one mask for each occupied evidence cell and alone determines eligibility. Block can choose after observing each block. It bounds any policy using these masks at the same boundaries and one blending mode. Its scope excludes changes within a block and other predictors. All six retrospective paths were independently repriced. None entered support selection. Intervals and omission ranges here are percentages of the original charge.

## Reading the controls

Two, Five and Eight use counts at fixed suffix depths. Suffix interpolates available depths through 24. Top0 through Top6 keep the first k currently ranked lags. Top0 is unconditional. Private fits a dynamic mask per cell from earlier completed blocks of this fragment.

Adapt learns masks on the other eight homes, then lets the recipient reassign ranks every 128 bits. Absolute fixes lags 1, 2, 4, 8, 16 and 32. Anchored locks the ranking once 128 bits have arrived. Excluded removes multiples of eight before ranking. Each of these four banks fits its own foreign table and rebuilds private counts at each boundary.

Shuffle permutes Adapt's cell actions. Local fits the same rule on an equal volume of earlier destination data. Global fits a single foreign mask across cells. A delayed blend averages the rounded standalone and pooled delayed wire codes with ties up.

Of 6,480 forward-eligible query paths, 6,296 were distinct within their visit and 184 repeated another forecast. Across both phases and all options including hindsight, 14,071 were distinct and 617 repeated. Identity requires all 1,600 wire codes to match.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Adapt against each control, with no delayed blend. A positive difference favors Adapt. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Private | First 25 | +0.382545 | [+0.34560, +0.41949] | [+0.32255, +0.44254] | [+0.18978, +0.54045] | 16 |
| Private | Next 75 | +0.884908 | [+0.83554, +0.93427] | [+0.80474, +0.96507] | [+0.75351, +1.02831] | 16 |
| Private | Last 100 | +0.022146 | [+0.00177, +0.04252] | [-0.01095, +0.05524] | [+0.00221, +0.03894] | 10 |
| Anchored | First 25 | -0.010390 | [-0.04104, +0.02026] | [-0.06016, +0.03938] | [-0.02286, +0.00189] | 8 |
| Anchored | Next 75 | +0.178082 | [+0.14227, +0.21390] | [+0.11992, +0.23624] | [+0.13643, +0.21542] | 16 |
| Anchored | Last 100 | +0.298361 | [+0.27380, +0.32292] | [+0.25847, +0.33825] | [+0.25353, +0.32837] | 16 |
| Absolute | First 25 | -0.271450 | [-0.31814, -0.22476] | [-0.34727, -0.19563] | [-0.34391, -0.21738] | 0 |
| Absolute | Next 75 | +0.144803 | [+0.09341, +0.19619] | [+0.06135, +0.22826] | [+0.10378, +0.18960] | 14 |
| Absolute | Last 100 | +0.303530 | [+0.27437, +0.33269] | [+0.25617, +0.35089] | [+0.26784, +0.33661] | 16 |
| Excluded | First 25 | +0.324041 | [+0.29178, +0.35630] | [+0.27165, +0.37643] | [+0.21017, +0.37762] | 16 |
| Excluded | Next 75 | +1.244867 | [+1.18541, +1.30433] | [+1.14830, +1.34143] | [+0.94027, +1.39140] | 16 |
| Excluded | Last 100 | +1.231196 | [+1.20293, +1.25946] | [+1.18529, +1.27710] | [+0.95673, +1.38189] | 16 |

## How often did the selected lags change?

Each row uses nine fragments once. Each fragment has 13 blocks and 12 transitions. Changed orders include any change among the first six lags. Changed sets ignore permutations. Position changes count each reassigned rank separately. The last two columns count candidates before applying any mask.

| Phase | Bank | Changed orders / 108 | Changed sets / 108 | Position changes / 648 | Multiples of 8 / 702 | Blocks with one or more / 117 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Dynamic | 91 | 75 | 306 | 399 | 108 |
| Support | Absolute | 0 | 0 | 0 | 351 | 117 |
| Support | Anchored | 9 | 9 | 50 | 276 | 108 |
| Support | Excluded | 102 | 80 | 448 | 0 | 0 |
| Query | Dynamic | 100 | 63 | 360 | 419 | 106 |
| Query | Absolute | 0 | 0 | 0 | 351 | 117 |
| Query | Anchored | 9 | 9 | 52 | 240 | 96 |
| Query | Excluded | 106 | 81 | 437 | 0 | 0 |

## Evidence cell occupancy

Each phase has 117 blocks across the nine homes. Absolute and Anchored use Dynamic cells. Excluded recomputes its cells. The last two columns count visits to an empty training cell across all 1,872 paired query blocks for each bank. An empty cell defaults to mask zero. An occupied cell can also prefer zero.

| Cell | Dynamic support | Dynamic query | Excluded support | Excluded query | Dynamic untrained | Excluded untrained |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | 9 | 9 | 9 | 9 | 0 | 0 |
| 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 | 0 | 0 | 1 | 0 | 0 | 0 |
| 5 | 0 | 0 | 0 | 2 | 0 | 32 |
| 6 | 5 | 8 | 13 | 15 | 0 | 0 |
| 7 | 9 | 2 | 21 | 10 | 32 | 28 |
| 8 | 3 | 1 | 0 | 0 | 4 | 0 |
| 9 | 0 | 7 | 0 | 2 | 56 | 20 |
| 10 | 13 | 10 | 12 | 10 | 0 | 0 |
| 11 | 7 | 6 | 34 | 39 | 0 | 0 |
| 12 | 0 | 1 | 0 | 0 | 14 | 0 |
| 13 | 1 | 0 | 0 | 0 | 0 | 0 |
| 14 | 6 | 7 | 1 | 2 | 0 | 12 |
| 15 | 64 | 66 | 26 | 28 | 0 | 0 |
| Total | 117 | 117 | 117 | 117 | 106 | 92 |

## Mask widths used on the query

Each row counts 1,872 mask decisions across 144 queries. The last block contains 64 ticks and counts once. Width is the number of selected positions. The final column counts blocks where at least one selected lag is a multiple of eight. The first seven Top rows use fixed widths. The last six rows are hindsight diagnostics.

| Rule | 0 | 1 | 2 | 3 | 4 | 5 | 6 | Mean width | Blocks selecting a multiple of 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Top0 | 1872 | 0 | 0 | 0 | 0 | 0 | 0 | 0.000 | 0 |
| Top1 | 0 | 1872 | 0 | 0 | 0 | 0 | 0 | 1.000 | 1408 |
| Top2 | 0 | 0 | 1872 | 0 | 0 | 0 | 0 | 2.000 | 1568 |
| Top3 | 0 | 0 | 0 | 1872 | 0 | 0 | 0 | 3.000 | 1648 |
| Top4 | 0 | 0 | 0 | 0 | 1872 | 0 | 0 | 4.000 | 1680 |
| Top5 | 0 | 0 | 0 | 0 | 0 | 1872 | 0 | 5.000 | 1696 |
| Top6 | 0 | 0 | 0 | 0 | 0 | 0 | 1872 | 6.000 | 1696 |
| Private | 672 | 32 | 32 | 176 | 464 | 368 | 128 | 2.718 | 1168 |
| Absolute | 106 | 14 | 80 | 212 | 530 | 616 | 314 | 4.217 | 1754 |
| Anchored | 110 | 60 | 74 | 186 | 668 | 608 | 166 | 3.993 | 1342 |
| Adapt | 110 | 66 | 62 | 192 | 598 | 752 | 92 | 3.990 | 1542 |
| Shuffle | 757 | 26 | 79 | 302 | 296 | 346 | 66 | 2.350 | 950 |
| Local | 112 | 64 | 48 | 224 | 816 | 576 | 32 | 3.829 | 1600 |
| Excluded | 110 | 76 | 126 | 244 | 734 | 446 | 136 | 3.762 | 0 |
| Global | 0 | 0 | 0 | 52 | 1326 | 494 | 0 | 4.236 | 1676 |
| Fixed solo | 0 | 208 | 0 | 0 | 624 | 832 | 208 | 4.333 | 1664 |
| Fixed blend | 0 | 208 | 0 | 0 | 390 | 858 | 416 | 4.569 | 1664 |
| Cell solo | 80 | 128 | 112 | 144 | 480 | 688 | 240 | 4.051 | 1664 |
| Cell blend | 4 | 123 | 50 | 144 | 312 | 999 | 240 | 4.454 | 1696 |
| Block solo | 64 | 80 | 144 | 304 | 672 | 512 | 96 | 3.795 | 1616 |
| Block blend | 36 | 51 | 62 | 395 | 580 | 572 | 176 | 4.058 | 1636 |

## Expanding the historical sample

Each round adds two 128-byte historical segments per other home with the same private query. Changed cells count differences across nine tables of 16 entries. Changed forecasts count differing wire codes across 14,400 ticks. All rows use standalone paths. The four controls keep their history fixed. This descriptive comparison cannot establish the development wall.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Changed cells | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 7.059066 | 6.129245 | 5.803986 | 6.330766 | — | — | — | — |
| R2 | 7.047834 | 6.133084 | 5.805233 | 6.328717 | 52 | 3512 | +0.002049 | [-0.022370, +0.043501] |
| R3 | 6.956811 | 6.059988 | 5.771824 | 6.262874 | 65 | 4227 | +0.065843 | [+0.020513, +0.081136] |
| R4 | 6.989435 | 6.059689 | 5.775464 | 6.274863 | 29 | 4206 | -0.011988 | [-0.025819, +0.009377] |
| Private | 7.407985 | 6.956496 | 6.252420 | 6.872300 | — | — | — | — |
| Top1 | 6.906079 | 6.471281 | 6.303303 | 6.560221 | — | — | — | — |
| Top3 | 6.962770 | 6.117160 | 5.891906 | 6.323945 | — | — | — | — |
| Top6 | 6.958185 | 6.152378 | 5.849920 | 6.320161 | — | — | — | — |

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Private | Top1 | Top3 | Top6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.30545 | +0.00000 | 8.23714 | 8.03973 | 8.07228 | 8.25519 | 7.81772 | 8.00375 | 8.24128 | 8.43032 |
| ECG | 0.09371 | +0.00000 | 4.04535 | 4.37492 | 4.32967 | 4.36502 | 6.05192 | 5.16074 | 4.58176 | 4.02972 |
| EEG | 0.12997 | +0.00000 | 5.54621 | 5.53966 | 5.50447 | 5.50447 | 7.13211 | 6.30908 | 5.62972 | 5.74572 |
| Weather | 0.16511 | -0.00995 | 5.15564 | 5.25687 | 5.21048 | 5.12643 | 5.39673 | 5.36002 | 5.11470 | 5.14664 |
| Microscopy | 0.00000 | +0.00000 | 5.99938 | 6.17377 | 5.74529 | 5.64663 | 7.01281 | 5.78047 | 5.68565 | 5.39914 |
| Astronomy | 0.28331 | +0.00000 | 6.75506 | 6.59989 | 6.65640 | 6.65640 | 6.92255 | 7.01369 | 6.55169 | 6.60381 |
| Seismogram | 0.15241 | -0.01373 | 8.29137 | 8.24155 | 8.24155 | 8.23137 | 7.81780 | 7.95435 | 8.21272 | 8.59729 |
| Satellite | 0.03302 | +0.00000 | 6.33836 | 6.20324 | 6.21750 | 6.21750 | 6.78142 | 6.82099 | 6.42393 | 6.41691 |
| Multilingual | 0.00000 | +0.00000 | 6.60838 | 6.52881 | 6.38823 | 6.47075 | 6.91765 | 6.63889 | 6.47406 | 6.51190 |

## Support-selected forecasts

The lowest-loss path on the 200 support bytes remains fixed at each query prefix. Lower raw bits per byte are better. Solo excludes the delayed blend. Base includes the seven original options, four suffix controls, Top0 through Top6, Private, Absolute and Anchored. Full adds Adapt. Null adds Shuffle. Restricted menus retain neutral half and standalone external paths only.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.477108 | 5.835483 | 5.665762 |
| Delayed | 6.378904 | 5.636464 | 5.470536 |
| Transfer | 6.406692 | 5.891210 | 5.771166 |
| Cold | 6.967007 | 6.477040 | 6.295650 |
| Fresh0 | 6.906589 | 6.250479 | 5.957921 |
| Fresh14 | 6.809275 | 6.032982 | 5.765725 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Native | 6.389514 | 5.639263 | 5.471032 |
| Two | 6.641382 | 6.092047 | 5.938569 |
| Solo two | 7.276396 | 7.198500 | 7.085005 |
| Five | 6.619817 | 5.927787 | 5.785991 |
| Solo five | 7.361606 | 6.967124 | 6.822771 |
| Eight | 6.519747 | 5.797224 | 5.572446 |
| Solo eight | 7.102410 | 6.588948 | 6.306680 |
| Suffix | 6.469093 | 5.803008 | 5.540459 |
| Solo suffix | 10.091735 | 9.936777 | 9.554577 |
| Top0 | 6.705018 | 6.196084 | 6.066478 |
| Solo top0 | 7.407985 | 7.447876 | 7.393346 |
| Top1 | 6.495078 | 5.812196 | 5.648303 |
| Solo top1 | 6.906079 | 6.471281 | 6.303303 |
| Top2 | 6.525044 | 5.726901 | 5.545127 |
| Solo top2 | 7.033305 | 6.296932 | 6.071118 |
| Top3 | 6.456723 | 5.633361 | 5.456458 |
| Solo top3 | 6.962770 | 6.117160 | 5.891906 |
| Top4 | 6.399586 | 5.552309 | 5.384834 |
| Solo top4 | 6.944784 | 6.007592 | 5.772428 |
| Top5 | 6.476067 | 5.596425 | 5.390866 |
| Solo top5 | 7.076341 | 6.142905 | 5.822789 |
| Top6 | 6.426071 | 5.579851 | 5.379482 |
| Solo top6 | 6.958185 | 6.152378 | 5.849920 |
| Private | 6.705018 | 6.000396 | 5.607407 |
| Solo private | 7.407985 | 6.956496 | 6.252420 |
| Absolute | 6.354107 | 5.692859 | 5.516284 |
| Solo absolute | 6.753989 | 6.237919 | 6.033823 |
| Anchored | 6.484699 | 5.718581 | 5.522430 |
| Solo anchored | 7.015050 | 6.328143 | 6.076351 |
| Adapt | 6.488450 | 5.654326 | 5.431912 |
| Solo adapt | 7.025439 | 6.197179 | 5.861688 |
| Shuffle | 6.545861 | 5.859147 | 5.697508 |
| Solo shuffle | 7.151377 | 6.689075 | 6.508463 |
| Local | 6.412431 | 5.588235 | 5.402870 |
| Solo local | 6.839324 | 6.022109 | 5.785342 |
| Excluded | 6.624436 | 6.016627 | 5.833454 |
| Solo excluded | 7.349481 | 7.211840 | 6.984617 |
| Global | 6.428397 | 5.579577 | 5.399096 |
| Solo global | 6.993420 | 6.077574 | 5.813322 |
| Base | 6.294638 | 5.467134 | 5.256396 |
| Full | 6.295241 | 5.468703 | 5.257293 |
| Null | 6.297377 | 5.468635 | 5.256729 |
| Restricted base | 6.807928 | 5.917850 | 5.650289 |
| Restricted full | 6.797015 | 5.917710 | 5.648124 |
| Restricted null | 6.805690 | 5.918932 | 5.650386 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | -0.002704 | [-0.00549, +0.00008] | [-0.00651, +0.00111] | [-0.00306, -0.00122] | 0 | 5 |
| Full vs Null | -0.001700 | [-0.00390, +0.00050] | [-0.00390, +0.00050] | [-0.00229, -0.00070] | 2 | 8 |
| Restricted full vs Restricted base | +0.006522 | [-0.00142, +0.01447] | [-0.00637, +0.01943] | [-0.00080, +0.00930] | 6 | 10 |
| Restricted full vs Restricted null | +0.006817 | [-0.00108, +0.01472] | [-0.00598, +0.01963] | [+0.00248, +0.00963] | 6 | 12 |
| Base vs Native | +0.646695 | [+0.60127, +0.69201] | [+0.60900, +0.68428] | [+0.47817, +0.72560] | 16 | 138 |
| Full vs Pool | +1.230712 | [+1.19300, +1.26832] | [+1.17805, +1.28326] | [+1.07795, +1.38991] | 16 | 144 |
| Full vs Delayed | +0.642498 | [+0.59517, +0.68970] | [+0.60412, +0.68075] | [+0.47346, +0.72390] | 16 | 138 |
| Adapt vs Native | +0.117867 | [+0.05908, +0.17651] | [+0.05013, +0.18545] | [+0.04888, +0.18280] | 14 | 144 |
| Absolute vs Anchored | +0.018518 | [-0.00499, +0.04202] | [-0.01608, +0.05312] | [-0.01160, +0.05056] | 10 | 144 |
| Solo absolute vs Solo anchored | +0.128135 | [+0.08678, +0.16952] | [+0.06097, +0.19534] | [+0.06162, +0.26685] | 14 | 144 |
| Adapt vs Two | +1.526551 | [+1.48438, +1.56867] | [+1.46021, +1.59284] | [+1.27360, +1.74411] | 16 | 144 |
| Adapt vs Five | +1.066835 | [+1.02350, +1.11011] | [+0.99911, +1.13450] | [+0.89319, +1.20335] | 16 | 144 |
| Adapt vs Eight | +0.423428 | [+0.38052, +0.46629] | [+0.35652, +0.49029] | [+0.22808, +0.60131] | 16 | 144 |
| Adapt vs Suffix | +0.327050 | [+0.28168, +0.37237] | [+0.25938, +0.39466] | [+0.01897, +0.64510] | 16 | 144 |
| Adapt vs Top0 | +1.911939 | [+1.86805, +1.95578] | [+1.84266, +1.98116] | [+1.56790, +2.18224] | 16 | 144 |
| Adapt vs Top1 | +0.651982 | [+0.60835, +0.69557] | [+0.58294, +0.72099] | [+0.57970, +0.76674] | 16 | 144 |
| Adapt vs Top2 | +0.341116 | [+0.29906, +0.38314] | [+0.27455, +0.40765] | [+0.26811, +0.40827] | 16 | 144 |
| Adapt vs Top3 | +0.073955 | [+0.03596, +0.11193] | [+0.01278, +0.13510] | [+0.02757, +0.13721] | 12 | 144 |
| Adapt vs Top4 | -0.141845 | [-0.18141, -0.10229] | [-0.20549, -0.07821] | [-0.16765, -0.08445] | 0 | 144 |
| Adapt vs Top5 | -0.123670 | [-0.16288, -0.08447] | [-0.18666, -0.06068] | [-0.15562, -0.06741] | 1 | 144 |
| Adapt vs Top6 | -0.157970 | [-0.19616, -0.11979] | [-0.21931, -0.09664] | [-0.19745, -0.09137] | 0 | 144 |
| Adapt vs Private | +0.528765 | [+0.49056, +0.56694] | [+0.46699, +0.59052] | [+0.44648, +0.62566] | 16 | 144 |
| Adapt vs Absolute | +0.254212 | [+0.20430, +0.30406] | [+0.17624, +0.33212] | [+0.22693, +0.29307] | 16 | 144 |
| Adapt vs Anchored | +0.272730 | [+0.22695, +0.31845] | [+0.19924, +0.34615] | [+0.22345, +0.30840] | 16 | 144 |
| Adapt vs Shuffle | +0.800237 | [+0.46689, +1.13377] | [+0.59824, +1.00243] | [+0.65467, +0.91519] | 16 | 144 |
| Adapt vs Local | -0.087503 | [-0.12752, -0.04750] | [-0.15207, -0.02295] | [-0.12240, -0.05226] | 2 | 144 |
| Adapt vs Excluded | +1.209839 | [+1.15401, +1.26559] | [+1.12047, +1.29913] | [+0.97295, +1.36727] | 16 | 144 |
| Adapt vs Global | -0.098875 | [-0.11791, -0.07983] | [-0.12845, -0.06929] | [-0.11960, -0.03712] | 0 | 144 |
| Solo adapt vs Solo two | +3.685835 | [+3.61243, +3.75919] | [+3.56667, +3.80495] | [+2.92704, +4.24240] | 16 | 144 |
| Solo adapt vs Solo five | +2.895728 | [+2.82225, +2.96916] | [+2.77643, +3.01498] | [+2.37331, +3.24482] | 16 | 144 |
| Solo adapt vs Solo eight | +1.340755 | [+1.26712, +1.41434] | [+1.22119, +1.46027] | [+0.82920, +1.85517] | 16 | 144 |
| Solo adapt vs Solo suffix | +11.126620 | [+11.05380, +11.19941] | [+11.00865, +11.24456] | [+10.63829, +11.83062] | 16 | 144 |
| Solo adapt vs Solo top0 | +4.614863 | [+4.54154, +4.68814] | [+4.49586, +4.73383] | [+3.66536, +5.30353] | 16 | 144 |
| Solo adapt vs Solo top1 | +1.330578 | [+1.25694, +1.40417] | [+1.21101, +1.45010] | [+1.16144, +1.58873] | 16 | 144 |
| Solo adapt vs Solo top2 | +0.631009 | [+0.55730, +0.70467] | [+0.51132, +0.75065] | [+0.48948, +0.78154] | 16 | 144 |
| Solo adapt vs Solo top3 | +0.091045 | [+0.01727, +0.16476] | [-0.02874, +0.21078] | [+0.00888, +0.23641] | 12 | 144 |
| Solo adapt vs Solo top4 | -0.268938 | [-0.34275, -0.19518] | [-0.38879, -0.14914] | [-0.33616, -0.13017] | 0 | 144 |
| Solo adapt vs Solo top5 | -0.117203 | [-0.19100, -0.04346] | [-0.23703, +0.00257] | [-0.23765, +0.02663] | 2 | 144 |
| Solo adapt vs Solo top6 | -0.035456 | [-0.10924, +0.03827] | [-0.15527, +0.08430] | [-0.18922, +0.14526] | 6 | 144 |
| Solo adapt vs Solo private | +1.177268 | [+1.10361, +1.25087] | [+1.05767, +1.29681] | [+0.95457, +1.42152] | 16 | 144 |
| Solo adapt vs Solo absolute | +0.518640 | [+0.42777, +0.60938] | [+0.37111, +0.66604] | [+0.44653, +0.61740] | 16 | 144 |
| Solo adapt vs Solo anchored | +0.646775 | [+0.57270, +0.72076] | [+0.52650, +0.76695] | [+0.54225, +0.74089] | 16 | 144 |
| Solo adapt vs Solo shuffle | +1.948722 | [+1.09967, +2.79830] | [+1.45288, +2.44509] | [+1.54910, +2.23283] | 16 | 144 |
| Solo adapt vs Solo local | -0.230029 | [-0.30383, -0.15628] | [-0.34987, -0.11024] | [-0.31453, -0.15006] | 2 | 144 |
| Solo adapt vs Solo excluded | +3.383368 | [+3.28227, +3.48438] | [+3.21924, +3.54741] | [+2.69905, +3.82060] | 16 | 144 |
| Solo adapt vs Solo global | -0.145727 | [-0.19585, -0.09560] | [-0.22712, -0.06433] | [-0.22147, +0.00845] | 2 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.002146 | [+0.00041, +0.00388] | [-0.00053, +0.00482] | [+0.00046, +0.00243] | 6 |
| Full vs Null | +0.001829 | [+0.00026, +0.00339] | [-0.00032, +0.00397] | [+0.00046, +0.00207] | 6 |
| Restricted full vs Restricted base | +0.031455 | [+0.01788, +0.04503] | [+0.00942, +0.05349] | [+0.02099, +0.03569] | 14 |
| Restricted full vs Restricted null | +0.024701 | [+0.00921, +0.04020] | [+0.00267, +0.04674] | [+0.01704, +0.02802] | 13 |
| Base vs Native | +0.732975 | [+0.68820, +0.77762] | [+0.69896, +0.76686] | [+0.57484, +0.82487] | 16 |
| Full vs Pool | +1.326100 | [+1.28678, +1.36530] | [+1.27346, +1.37862] | [+1.18483, +1.49574] | 16 |
| Full vs Delayed | +0.737887 | [+0.69149, +0.78415] | [+0.70352, +0.77212] | [+0.58034, +0.82972] | 16 |
| Adapt vs Native | +0.113609 | [+0.05415, +0.17291] | [+0.04532, +0.18174] | [+0.04410, +0.17848] | 14 |
| Absolute vs Anchored | +0.018518 | [-0.00499, +0.04202] | [-0.01608, +0.05312] | [-0.01160, +0.05056] | 10 |
| Solo absolute vs Solo anchored | +0.128135 | [+0.08678, +0.16952] | [+0.06097, +0.19534] | [+0.06162, +0.26685] | 14 |
| Adapt vs Two | +1.526551 | [+1.48438, +1.56867] | [+1.46021, +1.59284] | [+1.27360, +1.74411] | 16 |
| Adapt vs Five | +1.066835 | [+1.02350, +1.11011] | [+0.99911, +1.13450] | [+0.89319, +1.20335] | 16 |
| Adapt vs Eight | +0.423428 | [+0.38052, +0.46629] | [+0.35652, +0.49029] | [+0.22808, +0.60131] | 16 |
| Adapt vs Suffix | +0.327050 | [+0.28168, +0.37237] | [+0.25938, +0.39466] | [+0.01897, +0.64510] | 16 |
| Adapt vs Top0 | +1.911939 | [+1.86805, +1.95578] | [+1.84266, +1.98116] | [+1.56790, +2.18224] | 16 |
| Adapt vs Top1 | +0.651982 | [+0.60835, +0.69557] | [+0.58294, +0.72099] | [+0.57970, +0.76674] | 16 |
| Adapt vs Top2 | +0.341116 | [+0.29906, +0.38314] | [+0.27455, +0.40765] | [+0.26811, +0.40827] | 16 |
| Adapt vs Top3 | +0.073955 | [+0.03596, +0.11193] | [+0.01278, +0.13510] | [+0.02757, +0.13721] | 12 |
| Adapt vs Top4 | -0.141845 | [-0.18141, -0.10229] | [-0.20549, -0.07821] | [-0.16765, -0.08445] | 0 |
| Adapt vs Top5 | -0.123670 | [-0.16288, -0.08447] | [-0.18666, -0.06068] | [-0.15562, -0.06741] | 1 |
| Adapt vs Top6 | -0.157970 | [-0.19616, -0.11979] | [-0.21931, -0.09664] | [-0.19745, -0.09137] | 0 |
| Adapt vs Private | +0.528765 | [+0.49056, +0.56694] | [+0.46699, +0.59052] | [+0.44648, +0.62566] | 16 |
| Adapt vs Absolute | +0.254212 | [+0.20430, +0.30406] | [+0.17624, +0.33212] | [+0.22693, +0.29307] | 16 |
| Adapt vs Anchored | +0.272730 | [+0.22695, +0.31845] | [+0.19924, +0.34615] | [+0.22345, +0.30840] | 16 |
| Adapt vs Shuffle | +0.800237 | [+0.46689, +1.13377] | [+0.59824, +1.00243] | [+0.65467, +0.91519] | 16 |
| Adapt vs Local | -0.087503 | [-0.12752, -0.04750] | [-0.15207, -0.02295] | [-0.12240, -0.05226] | 2 |
| Adapt vs Excluded | +1.209839 | [+1.15401, +1.26559] | [+1.12047, +1.29913] | [+0.97295, +1.36727] | 16 |
| Adapt vs Global | -0.098875 | [-0.11791, -0.07983] | [-0.12845, -0.06929] | [-0.11960, -0.03712] | 0 |
| Solo adapt vs Solo two | +3.685835 | [+3.61243, +3.75919] | [+3.56667, +3.80495] | [+2.92704, +4.24240] | 16 |
| Solo adapt vs Solo five | +2.895728 | [+2.82225, +2.96916] | [+2.77643, +3.01498] | [+2.37331, +3.24482] | 16 |
| Solo adapt vs Solo eight | +1.340755 | [+1.26712, +1.41434] | [+1.22119, +1.46027] | [+0.82920, +1.85517] | 16 |
| Solo adapt vs Solo suffix | +11.126620 | [+11.05380, +11.19941] | [+11.00865, +11.24456] | [+10.63829, +11.83062] | 16 |
| Solo adapt vs Solo top0 | +4.614863 | [+4.54154, +4.68814] | [+4.49586, +4.73383] | [+3.66536, +5.30353] | 16 |
| Solo adapt vs Solo top1 | +1.330578 | [+1.25694, +1.40417] | [+1.21101, +1.45010] | [+1.16144, +1.58873] | 16 |
| Solo adapt vs Solo top2 | +0.631009 | [+0.55730, +0.70467] | [+0.51132, +0.75065] | [+0.48948, +0.78154] | 16 |
| Solo adapt vs Solo top3 | +0.091045 | [+0.01727, +0.16476] | [-0.02874, +0.21078] | [+0.00888, +0.23641] | 12 |
| Solo adapt vs Solo top4 | -0.268938 | [-0.34275, -0.19518] | [-0.38879, -0.14914] | [-0.33616, -0.13017] | 0 |
| Solo adapt vs Solo top5 | -0.117203 | [-0.19100, -0.04346] | [-0.23703, +0.00257] | [-0.23765, +0.02663] | 2 |
| Solo adapt vs Solo top6 | -0.035456 | [-0.10924, +0.03827] | [-0.15527, +0.08430] | [-0.18922, +0.14526] | 6 |
| Solo adapt vs Solo private | +1.177268 | [+1.10361, +1.25087] | [+1.05767, +1.29681] | [+0.95457, +1.42152] | 16 |
| Solo adapt vs Solo absolute | +0.518640 | [+0.42777, +0.60938] | [+0.37111, +0.66604] | [+0.44653, +0.61740] | 16 |
| Solo adapt vs Solo anchored | +0.646775 | [+0.57270, +0.72076] | [+0.52650, +0.76695] | [+0.54225, +0.74089] | 16 |
| Solo adapt vs Solo shuffle | +1.948722 | [+1.09967, +2.79830] | [+1.45288, +2.44509] | [+1.54910, +2.23283] | 16 |
| Solo adapt vs Solo local | -0.230029 | [-0.30383, -0.15628] | [-0.34987, -0.11024] | [-0.31453, -0.15006] | 2 |
| Solo adapt vs Solo excluded | +3.383368 | [+3.28227, +3.48438] | [+3.21924, +3.54741] | [+2.69905, +3.82060] | 16 |
| Solo adapt vs Solo global | -0.145727 | [-0.19585, -0.09560] | [-0.22712, -0.06433] | [-0.22147, +0.00845] | 2 |

## Work and restart checks

The screen recorded **334.84 CPU seconds** and **115.38 elapsed seconds**. These measurements include fitting, boundary reindexing, retrospective search, evaluation, history comparisons and restart.

* Native execution used 864 visits and compared 460,800 packets under two schedules. The restart after byte 81 matched all 952 subsequent packets and the synchronized state. Total native work was 44,369,664 neuron steps including 132,864 restart steps.
* Shared preparation processed 72 historical segments and 18 private fragments. It computed 51,840 lag strengths over 28,016,640 earlier lag and outcome pairs. Rebuilding counts involved 112,066,560 past entries across the four banks. They produced 26,247,168 forecasts alongside 410,112 suffix predictions.
* Historical fitting priced 18,874,368 predictions, with 864 rule fits and 144 permutations. Private learning priced 1,843,200 predictions. The growing histories used 36 rule fits and 57,600 predictions. The report reconstructs those history rules again to count changes.
* The six retrospective paths used 58,982,400 candidate prices and 2,764,800 independent replay prices. The final judge priced 20,275,200 external path outputs, including the six retrospective paths.
* The denominator charges pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. The optimistic gate waives the extra fitting, storage, search and evaluation costs. Each table has 16 six-bit masks. The archive uses a byte per mask. Equal candidate counts across banks do not establish equal total execution cost, retention or transfer to unseen kinds.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
