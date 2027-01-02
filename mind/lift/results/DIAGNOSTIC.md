# Where did the lifting model gain or lose?

The second stage passed the [registered test](../SCREEN.md) for lower marginal entropy and lower query cost against both shallow alternatives. Even the best prior over the 108 fixed prediction paths could save at most **0.0000000%** of the charged cost on this sample. These are exploratory diagnostics on the spent queries. Only the [primary screen](RESULTS.md) can decide eligibility.

## Did a second stage reduce dependence?

Each row uses the same segment allocation. For each complete block the coordinate map is a bijection, so empirical joint entropy stays fixed. A drop in the sum of marginal entropies therefore measures lower empirical dependence. The first two columns average complete-block entropies in bits per byte equally over three widths. Each training segment is priced separately. The last column prices all real query bits, including incomplete tails, using the causal mixture of width forecasts.

| Policy | Training entropy | Query entropy | Query loss | Changed fits | Changed forecasts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lift | 5.8292496 | 5.9648874 | 5.2272886 | — | — |
| Identity | 5.9201731 | 6.0614974 | 5.3730145 | 72 | 72 |
| Single | 5.8508546 | 5.9787801 | 5.2586241 | 61 | 54 |
| Shallow | 5.8508546 | 5.9787801 | 5.2586241 | 61 | 54 |
| No update | 5.8292496 | 5.9648874 | 5.2272886 | 0 | 0 |
| Detail | 5.8292496 | 5.9648874 | 5.2272886 | 0 | 0 |

Changes compare programs and query forecast digests across the 72 distinct paired visits. Seeds 9 through 16 reuse the same eight historical panels. Positive differences below favor Lift. The descriptive Student 95% intervals use nine home means and eight panel means. Donor histories overlap across folds. The omission test requires strict savings overall and after dropping each home.

| Control | Measurement | Savings | Home 95% | Panel 95% | Omit one | Pass |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Identity | Training entropy | +0.0909235 | [+0.0786889, +0.1031581] | [+0.0585580, +0.1232890] | [+0.0886034, +0.0945647] | yes |
| Identity | Query entropy | +0.0966100 | [-0.0302285, +0.2234486] | [+0.0920651, +0.1011550] | [+0.0589966, +0.1130121] | yes |
| Identity | Query cost | +0.1457259 | [-0.0833850, +0.3748369] | [+0.1335998, +0.1578520] | [+0.0557292, +0.1683844] | yes |
| Single | Training entropy | +0.0216049 | [+0.0179658, +0.0252440] | [+0.0103936, +0.0328163] | [+0.0210347, +0.0228999] | yes |
| Single | Query entropy | +0.0138927 | [-0.0093998, +0.0371853] | [+0.0081469, +0.0196385] | [+0.0076776, +0.0188633] | yes |
| Single | Query cost | +0.0313355 | [-0.0207299, +0.0834008] | [+0.0175154, +0.0451555] | [+0.0096263, +0.0352541] | yes |
| Shallow | Training entropy | +0.0216049 | [+0.0179658, +0.0252440] | [+0.0103936, +0.0328163] | [+0.0210347, +0.0228999] | yes |
| Shallow | Query entropy | +0.0138927 | [-0.0093998, +0.0371853] | [+0.0081469, +0.0196385] | [+0.0076776, +0.0188633] | yes |
| Shallow | Query cost | +0.0313355 | [-0.0207299, +0.0834008] | [+0.0175154, +0.0451555] | [+0.0096263, +0.0352541] | yes |
| No update | Training entropy | +0.0000000 | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | no |
| No update | Query entropy | +0.0000000 | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | no |
| No update | Query cost | +0.0000000 | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | no |
| Detail | Training entropy | +0.0000000 | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | no |
| Detail | Query entropy | +0.0000000 | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | no |
| Detail | Query cost | +0.0000000 | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | [+0.0000000, +0.0000000] | no |

### What the paired fits selected

Rows give first-stage indices and columns give second-stage indices. Index 0 is the identity. Indices 2, 3 and 5 modify the coarse coordinate. Each of the 72 fits selects one program per width.

| First / second | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 76 | 0 | 0 | 0 | 0 | 0 |
| 1 | 79 | 61 | 0 | 0 | 0 | 0 |
| 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | 0 | 0 | 0 | 0 | 0 | 0 |

Of 216 choices, 61 used a nonidentity second stage. 0 used a coarse update at stage one and 0 at stage two.

## Could another prior or schedule work?

An ideal Bayesian mixture of complete wire paths gives no greater likelihood than the best path after disclosure. This holds for any prior weights. Shadow histories continue unchanged. For the other columns the judge can choose a new best path every 48 or 16 bits. Each outcome code is at least 128. Nearest rounding of the mixture can multiply likelihood by at most 257/256 per tick. The wire column includes that slack. The separate numerical Uniform control has a one-unit tolerance. Its measured price is in the primary report.

The two calculations compare exact products over all 108 fixed paths. The following percentages use whole-bit price floors per query, a further millionth of a bit allowance, free fallback to the best earlier path among 364 and the original denominator. Each omission removes one destination from scoring.

| Omitted | Whole ideal | Whole wire | 48 ticks ideal | 48 ticks wire | 16 ticks ideal | 16 ticks wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.0000000% | 0.0000000% | 0.0000000% | 0.0020613% | 0.2045976% | 0.2646226% |
| Speech | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023338% | 0.2190110% | 0.2699803% |
| ECG | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023118% | 0.2294589% | 0.2967776% |
| EEG | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023157% | 0.1990064% | 0.2495807% |
| Weather | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.1634968% | 0.2139638% |
| Microscopy | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023061% | 0.2288893% | 0.2960410% |
| Astronomy | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023191% | 0.2301835% | 0.2977148% |
| Seismogram | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023378% | 0.1104182% | 0.1614748% |
| Satellite | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023222% | 0.2304892% | 0.2981102% |
| Multilingual | 0.0000000% | 0.0000000% | 0.0000000% | 0.0023141% | 0.2296832% | 0.2970678% |

## What if the judge also knew the best frequency tables?

The [supplementary test](../ESTIMATION.md) gives the judge every answer and free choice of width and program. It drops incomplete tails for free and uses ideal probabilities without clipping. Value and Change use the best independent static histograms of the four coordinates or of their modular increments. Choice lets each coordinate pick either. Soft bound permits every static additive blend of these two histograms, with an independent mixing fraction per coordinate. Soft fit prices the particular grid solution after 32 expectation maximization steps, with the same optimistic flooring. It need not attain the optimum. Joint value permits an entire block histogram and bounds value models only. Its many parameters can memorize individual blocks. None of these ceilings applies to general adaptive prediction.

| Omitted | Value | Change | Choice | Soft bound | Soft fit | Joint value |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.2312642% | 0.4656488% | 0.5406800% | 0.8478983% | 0.8278900% | 4.8581360% |
| Speech | 0.2618332% | 0.3880889% | 0.4730379% | 0.7547936% | 0.7359161% | 4.4777160% |
| ECG | 0.2593657% | 0.4177348% | 0.5018832% | 0.8090332% | 0.7884636% | 5.3664053% |
| EEG | 0.1428000% | 0.3124534% | 0.3855053% | 0.6519656% | 0.6332343% | 5.0690616% |
| Weather | 0.1167556% | 0.4524029% | 0.4636178% | 0.7444656% | 0.7295124% | 4.9372324% |
| Microscopy | 0.2587219% | 0.5209349% | 0.6048744% | 0.9485685% | 0.9261846% | 5.4349381% |
| Astronomy | 0.2601848% | 0.5238803% | 0.6082944% | 0.9315363% | 0.9109017% | 4.9386629% |
| Seismogram | 0.2622815% | 0.5281021% | 0.6131964% | 0.8834916% | 0.8645817% | 4.0436017% |
| Satellite | 0.2605303% | 0.5245761% | 0.6091023% | 0.9551987% | 0.9326584% | 4.5587384% |
| Multilingual | 0.2596193% | 0.5227417% | 0.6069724% | 0.9518586% | 0.9293971% | 4.8820518% |

### Best ideal price in bits per query before flooring

| Home | Width | Value | Change | Choice | Soft bound | Soft fit | Joint value | Soft gap mean | Soft gap max |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 2 | 1546.250425 | 1581.362964 | 1543.402823 | 1520.229606 | 1521.027529 | 1347.696575 | 0.386990 | 1.007465 |
| Speech | 3 | 1558.462076 | 1556.599708 | 1549.581169 | 1518.365739 | 1521.181598 | 934.352564 | 1.028905 | 2.815860 |
| Speech | 4 | 1402.062780 | 1132.766505 | 1132.766505 | 1097.815291 | 1099.835812 | 664.385619 | 5.365581 | 10.470346 |
| ECG | 2 | 1269.347707 | 1555.878333 | 1269.347707 | 1197.395901 | 1200.820277 | 922.867798 | 2.850672 | 4.032918 |
| ECG | 3 | 1384.632184 | 1518.756669 | 1384.632184 | 1333.731856 | 1336.268701 | 858.578126 | 3.006241 | 5.079431 |
| ECG | 4 | 864.028554 | 606.408433 | 606.408433 | 586.011487 | 587.155986 | 618.875844 | 2.022514 | 4.171874 |
| EEG | 2 | 1101.522604 | 1286.932900 | 1016.096175 | 937.084960 | 938.083547 | 854.761336 | 2.156058 | 4.159392 |
| EEG | 3 | 1251.027340 | 1388.319601 | 1251.027340 | 1194.126648 | 1200.423439 | 801.098457 | 6.026734 | 14.410273 |
| EEG | 4 | 731.681510 | 681.831735 | 675.219781 | 633.934390 | 635.138752 | 586.736878 | 1.898336 | 4.881540 |
| Weather | 2 | 1085.548363 | 1512.574900 | 1085.548363 | 1029.676351 | 1034.251658 | 697.843297 | 3.093018 | 7.568494 |
| Weather | 3 | 1069.990817 | 1403.517943 | 1069.990817 | 1034.543057 | 1040.086552 | 735.461620 | 5.270330 | 13.646232 |
| Weather | 4 | 727.991114 | 766.510138 | 727.991114 | 693.658459 | 697.201539 | 531.766248 | 3.492027 | 5.053750 |
| Microscopy | 2 | 1037.031566 | 452.358424 | 452.358424 | 438.288978 | 438.864555 | 874.260506 | 4.329658 | 11.347792 |
| Microscopy | 3 | 1304.722199 | 1531.186267 | 1304.722199 | 1264.852080 | 1273.499857 | 734.868786 | 4.442579 | 9.163512 |
| Microscopy | 4 | 899.522293 | 549.889437 | 535.804273 | 520.151960 | 522.326486 | 533.073490 | 2.551503 | 6.746062 |
| Astronomy | 2 | 970.995908 | 1069.266107 | 970.995908 | 963.904019 | 965.961673 | 836.786560 | 2.315863 | 3.888898 |
| Astronomy | 3 | 1208.463054 | 1537.030843 | 1208.463054 | 1184.408473 | 1187.221805 | 824.197586 | 2.957398 | 6.597244 |
| Astronomy | 4 | 935.826356 | 1055.493765 | 935.826356 | 907.385234 | 908.831381 | 638.385619 | 3.469984 | 5.997253 |
| Seismogram | 2 | 1539.844027 | 1563.929305 | 1532.846594 | 1512.050595 | 1512.372101 | 1274.911065 | 0.161296 | 0.321830 |
| Seismogram | 3 | 1543.393611 | 1558.279355 | 1543.393611 | 1517.484163 | 1520.285275 | 916.352564 | 1.704905 | 3.335211 |
| Seismogram | 4 | 1447.632429 | 1535.619019 | 1447.632429 | 1396.290022 | 1398.259232 | 662.385619 | 3.692337 | 7.308377 |
| Satellite | 2 | 1232.590475 | 1234.978930 | 1206.254578 | 1129.329593 | 1129.415558 | 961.680669 | 0.132265 | 0.393205 |
| Satellite | 3 | 1353.750026 | 1542.125116 | 1353.750026 | 1309.976700 | 1315.530465 | 805.020149 | 6.916346 | 13.638050 |
| Satellite | 4 | 1149.321476 | 1228.302359 | 1148.993166 | 1082.376057 | 1085.107968 | 576.230641 | 2.766903 | 3.728789 |
| Multilingual | 2 | 1026.324660 | 1198.683356 | 1014.377780 | 965.596627 | 969.841808 | 653.383651 | 3.106930 | 8.087866 |
| Multilingual | 3 | 1241.688733 | 1368.463643 | 1241.688733 | 1167.105198 | 1169.202719 | 690.231965 | 4.778873 | 12.590539 |
| Multilingual | 4 | 893.681700 | 1180.355533 | 893.681700 | 872.998595 | 874.090621 | 456.511316 | 2.508876 | 4.667321 |

The gap is the feasible price minus the certified lower price over each of the 36 programs at that width. Across all 972 cases the mean was 3.053079 bits and the maximum was 14.410273 bits. Any open interval includes both fitting and certificate slack. The lower bound uses the arithmetic–geometric mean inequality and exact integer products. The judge recomputed the bin incidence sums and likelihoods from the second implementation. All empirical joint counts were preserved.

## Audit

Two implementations checked the 108 coordinate paths on each of 72 historical segments and nine queries. They verified 1,555,200 query predictions, 3,888 coordinate fits with 124,416 optimization updates and 561,168 coordinate observations for the frequency calculation. Each product solver also considered 108 complete paths, 34 groups of at most 48 bits and 100 groups of 16 bits per home. Private analysis took 24.958 CPU seconds over 25.344 elapsed seconds. The [receipt](diagnostic.json) retains aggregate entropy, price floors and contrasts. Public replay checks fitted choices, comparisons and savings. Recomputing private frequencies and products requires the original observations.
