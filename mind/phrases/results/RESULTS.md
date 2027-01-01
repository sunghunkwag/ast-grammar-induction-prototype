# Transferring rules for building private phrases

**Hindsight saved 0.000200%** of 959883.49 charged bits. The paired seed interval was [-0.00009, +0.00049] and the paired panel interval [-0.00011, +0.00051] percent. Dropping each home once gave [+0.000036, +0.000226] percent. The expanded class improved 4 of 144 queries for a total of 1.920 bits.

The [registered search](../SCREEN.md) **missed the 2% implementation threshold**. Its saving relative to raw pooled loss was 0.001148%. The gate adds all 64 fixed masks plus the online and frozen foreign mixtures, each standalone and blended with the delayed forecast. It grants free fallback and chooses a complete trajectory with hindsight. The bound excludes arbitrary changes of mask within a query.

Earlier support chose the foreign addition in 0 of 144 visits with native options and 0 of 144 visits without them. At 200 bytes standalone foreign adaptation used 6.98928 bits per byte, private adaptation 6.99265, and the interpolated suffix control 10.00717.

## Reading the controls

Two, Five and Eight use counts at the indicated suffix depths. Suffix interpolates all available depths up to 24. Never, Immediate, Second and Fourth use masks 0, 63, 60 and 48. They admit no extensions or admit at the first, second or fourth occurrence.

Uniform averages all masks equally. Private starts uniform and updates their weights after every disclosure. Adapt starts from the distribution learned on the other eight homes. Shuffle permutes that distribution. Local fits on the same volume of destination history. Frozen keeps the foreign weights fixed and Hard uses the most probable initial mask. All dictionaries and frequency counts remain private and continue to change.

Prefix removes the previous phrase from the readout. Shadow uses all earlier occurrences matching the same raw suffixes regardless of boundaries. Both retain Adapt's parser decisions and posterior updates. A delayed blend gives the original probability and pooled delayed slot 14 equal weight before wire rounding.

## When does the foreign prior help?

Standalone Adapt savings in raw bits per byte. Each row uses just the indicated query window. Positive values favor Adapt. The three controls share its parser bank. Prefix and Shadow also share the evolving weights. The descriptive 95% intervals use 16 paired seeds and eight paired training panels. Each panel recurs twice on the same nine destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Private | First 25 | +0.025191 | [+0.02252, +0.02786] | [+0.02086, +0.02952] | [+0.02129, +0.02939] | 16 |
| Private | Next 75 | +0.001671 | [+0.00082, +0.00252] | [+0.00029, +0.00305] | [+0.00105, +0.00188] | 14 |
| Private | Last 100 | -0.000825 | [-0.00144, -0.00021] | [-0.00182, +0.00017] | [-0.00263, +0.00134] | 4 |
| Prefix | First 25 | +0.199193 | [+0.19606, +0.20233] | [+0.19410, +0.20428] | [+0.09953, +0.23404] | 16 |
| Prefix | Next 75 | +0.448060 | [+0.44728, +0.44884] | [+0.44679, +0.44933] | [+0.33070, +0.50902] | 16 |
| Prefix | Last 100 | +0.346944 | [+0.34655, +0.34734] | [+0.34630, +0.34759] | [+0.29427, +0.40951] | 16 |
| Shadow | First 25 | -0.246293 | [-0.25213, -0.24046] | [-0.25577, -0.23682] | [-0.30907, -0.17639] | 0 |
| Shadow | Next 75 | -0.306291 | [-0.30895, -0.30363] | [-0.31062, -0.30197] | [-0.35528, -0.15923] | 0 |
| Shadow | Last 100 | -0.377824 | [-0.37802, -0.37762] | [-0.37815, -0.37750] | [-0.42505, -0.19463] | 0 |

## Which phrases reached a later prediction?

Admissions and reused entries are totals across independent query dictionaries. Reuse counts each promoted string once if it later became a nonempty prefix at prediction time. Active ticks count every such prediction. Longest is the mean of the longest completed phrase lengths per query, in bits. Aligned is the percentage of completions at a multiple of eight ticks.

Hard uses the highest initial foreign mass for each paired visit. The four history rounds use the highest mass under each expanded prior. These diagnostics follow one mask at a time. The online mixture itself maintains all 64 parsers.

| Rule | Queries | Admitted | Reused | Reuse | Active ticks | Completed | Longest | Aligned |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Never | 9 | 0 | 0 | — | 0 | 14,400 | 1.00 | 12.50% |
| Immediate | 9 | 1,152 | 983 | 85.33% | 12,268 | 2,123 | 11.11 | 14.51% |
| Second | 9 | 997 | 798 | 80.04% | 12,005 | 2,386 | 10.33 | 14.12% |
| Fourth | 9 | 553 | 488 | 88.25% | 11,570 | 2,823 | 9.11 | 11.94% |
| Hard | 144 | 246 | 246 | 100.00% | 25,324 | 205,060 | 1.82 | 12.47% |
| R1 | 9 | 16 | 16 | 100.00% | 1,917 | 12,482 | 1.89 | 12.49% |
| R2 | 9 | 15 | 15 | 100.00% | 1,351 | 13,048 | 1.78 | 12.39% |
| R3 | 9 | 16 | 16 | 100.00% | 1,917 | 12,482 | 1.89 | 12.49% |
| R4 | 9 | 16 | 16 | 100.00% | 1,917 | 12,482 | 1.89 | 12.49% |

### Rule with the highest initial mass by home

Hard lists the mask for each of the eight distinct training panels in order. The remaining columns use growing histories. Ties take the smaller mask number.

| Home | Hard | R1 | R2 | R3 | R4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Speech | 8, 8, 8, 8, 8, 8, 8, 8 | 8 | 8 | 8 | 8 |
| ECG | 0, 8, 8, 8, 8, 8, 8, 8 | 0 | 8 | 8 | 8 |
| EEG | 8, 8, 8, 8, 8, 8, 8, 8 | 8 | 8 | 8 | 8 |
| Weather | 8, 8, 8, 8, 8, 8, 8, 8 | 8 | 8 | 8 | 8 |
| Microscopy | 8, 0, 0, 0, 8, 8, 0, 8 | 8 | 0 | 8 | 8 |
| Astronomy | 8, 8, 8, 8, 8, 8, 8, 8 | 8 | 8 | 8 | 8 |
| Seismogram | 8, 8, 8, 8, 8, 8, 8, 8 | 8 | 8 | 8 | 8 |
| Satellite | 8, 0, 8, 8, 8, 8, 8, 8 | 8 | 8 | 8 | 8 |
| Multilingual | 8, 8, 8, 8, 8, 8, 8, 8 | 8 | 8 | 8 | 8 |

## Repeated forecasts

The 5,904 forward-eligible query trajectories include 212 duplicates within a visit. Counting both support and query with all search candidates, 33,792 of 48,672 trajectories repeat another path. The exhaustive search repeats the four fixed masks by construction.

Among the 64 standalone masks alone, distinct wire trajectories per query ranged from 9 to 11 with a mean of 10.11 over nine homes. The standalone bank is independent of seed. Identity uses all 1,600 forecast codes. Different instructions can coincide when a cell never affects a later prediction.

## Growing the training history

Each round adds two 128-byte segments per other home, keeping the same evidence divisor and query. Prior movement is the mean sum of absolute changes in mask weights per destination. Changed forecasts count differing wire codes across 14,400 query ticks. The four controls use fixed histories. All eight rows exclude native blending.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Prior movement | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 7.085184 | 7.026920 | 6.987755 | 7.033286 | — | — | — | — |
| R2 | 7.087427 | 7.028292 | 6.989936 | 7.035218 | 0.979494 | 6968 | -0.001932 | [-0.005411, +0.002379] |
| R3 | 7.116962 | 7.040716 | 6.998207 | 7.051962 | 0.539152 | 6490 | -0.016744 | [-0.019662, -0.012623] |
| R4 | 7.138989 | 7.051673 | 7.005699 | 7.065453 | 0.097288 | 6178 | -0.013492 | [-0.015237, -0.009473] |
| Private | 7.128360 | 7.040792 | 6.992645 | 7.053932 | — | — | — | — |
| Suffix | 10.291872 | 10.086086 | 10.007168 | 10.128375 | — | — | — | — |
| Never | 7.096076 | 7.228685 | 7.203310 | 7.176024 | — | — | — | — |
| Immediate | 7.509938 | 7.360248 | 7.210800 | 7.360328 | — | — | — | — |

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Private | Suffix | Never | Immediate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000 | +0.00000 | 8.12399 | 8.09863 | 8.09351 | 8.09316 | 8.16434 | 12.62186 | 8.09311 | 8.60763 |
| ECG | 0.00000 | +0.00000 | 6.94420 | 6.96077 | 6.97751 | 6.99051 | 6.94397 | 8.85740 | 7.51227 | 7.16528 |
| EEG | 0.00000 | +0.00000 | 6.20696 | 6.18106 | 6.17526 | 6.17485 | 6.24665 | 10.20476 | 6.17486 | 6.45026 |
| Weather | 0.00155 | +0.00000 | 5.11189 | 5.08808 | 5.08148 | 5.08101 | 5.15271 | 9.41691 | 5.08097 | 5.37525 |
| Microscopy | 0.00000 | +0.00000 | 7.42042 | 7.45167 | 7.50138 | 7.54702 | 7.41877 | 8.65062 | 7.91276 | 7.93672 |
| Astronomy | 0.00000 | +0.00000 | 7.24974 | 7.23021 | 7.23333 | 7.24095 | 7.28558 | 11.12377 | 7.27111 | 7.38208 |
| Seismogram | 0.00028 | +0.00000 | 8.11300 | 8.11130 | 8.15254 | 8.18878 | 8.13388 | 12.61567 | 8.04236 | 8.47117 |
| Satellite | 0.00000 | +0.00000 | 7.22742 | 7.25687 | 7.27284 | 7.27510 | 7.23480 | 10.26826 | 7.29799 | 7.51614 |
| Multilingual | 0.00000 | +0.00000 | 6.90197 | 6.93838 | 6.97980 | 6.99771 | 6.90468 | 7.39612 | 7.19880 | 7.33843 |

## Support-selected forecasts

Each row gives cumulative query loss in raw bits per byte. Lower is better. Each menu takes the lowest cost path on the preceding 200 support bytes and retains its index at every prefix. Solo excludes the delayed blend. Base includes the seven original options, four suffix predictors, four fixed phrase rules, Uniform and Private. Full adds Adapt. Null adds Shuffle. Restricted menus keep neutral half and standalone external paths only.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.440586 | 5.935043 | 5.805382 |
| Delayed | 6.335976 | 5.740839 | 5.618926 |
| Transfer | 6.407257 | 6.009554 | 5.900086 |
| Cold | 6.860040 | 6.522191 | 6.445099 |
| Fresh0 | 6.840509 | 6.307367 | 6.090108 |
| Fresh14 | 6.749218 | 6.124873 | 5.912139 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Native | 6.337879 | 5.741283 | 5.620040 |
| Two | 6.473884 | 6.112520 | 6.030726 |
| Solo two | 7.011706 | 7.090083 | 7.101674 |
| Five | 6.531319 | 6.009596 | 5.916976 |
| Solo five | 7.219043 | 6.957647 | 6.924508 |
| Eight | 6.426525 | 5.824671 | 5.716766 |
| Solo eight | 6.918066 | 6.507762 | 6.495756 |
| Suffix | 6.346225 | 5.818494 | 5.690545 |
| Solo suffix | 10.291872 | 10.086086 | 10.007168 |
| Never | 6.509344 | 6.171216 | 6.080432 |
| Solo never | 7.096076 | 7.228685 | 7.203310 |
| Immediate | 6.611500 | 6.152945 | 6.008888 |
| Solo immediate | 7.509938 | 7.360248 | 7.210800 |
| Second | 6.542910 | 6.147801 | 6.034542 |
| Solo second | 7.377478 | 7.360096 | 7.277119 |
| Fourth | 6.592923 | 6.146752 | 6.027628 |
| Solo fourth | 7.551378 | 7.365609 | 7.260817 |
| Uniform | 6.485767 | 6.055766 | 5.934512 |
| Solo uniform | 6.953964 | 6.896219 | 6.801393 |
| Private | 6.493993 | 6.067282 | 5.968128 |
| Solo private | 7.128360 | 7.040792 | 6.992645 |
| Adapt | 6.490125 | 6.067590 | 5.968557 |
| Solo adapt | 7.103170 | 7.033241 | 6.989282 |
| Shuffle | 6.494751 | 6.067414 | 5.968096 |
| Solo shuffle | 7.131758 | 7.041987 | 6.993044 |
| Local | 6.485167 | 6.063758 | 5.966598 |
| Solo local | 7.087975 | 7.025174 | 6.986322 |
| Frozen | 6.472793 | 6.054341 | 5.939392 |
| Solo frozen | 6.904483 | 6.875960 | 6.796226 |
| Hard | 6.533612 | 6.158201 | 6.072191 |
| Solo hard | 7.188397 | 7.239603 | 7.220853 |
| Prefix | 6.582841 | 6.221846 | 6.117764 |
| Solo prefix | 7.302363 | 7.419084 | 7.355676 |
| Shadow | 6.385859 | 5.959484 | 5.835764 |
| Solo shadow | 6.856877 | 6.741950 | 6.654725 |
| Base | 6.274836 | 5.681947 | 5.509467 |
| Full | 6.274836 | 5.681947 | 5.509467 |
| Null | 6.274836 | 5.681947 | 5.509467 |
| Restricted base | 6.709893 | 6.270597 | 6.276599 |
| Restricted full | 6.709893 | 6.270597 | 6.276599 |
| Restricted null | 6.709893 | 6.270597 | 6.276599 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Base vs Native | +0.331759 | [+0.30558, +0.35792] | [+0.30515, +0.35835] | [+0.16518, +0.38169] | 16 | 53 |
| Full vs Pool | +0.887852 | [+0.85363, +0.92213] | [+0.85636, +0.91940] | [+0.72324, +0.99254] | 16 | 144 |
| Full vs Delayed | +0.328417 | [+0.29969, +0.35712] | [+0.29609, +0.36072] | [+0.16195, +0.37793] | 16 | 55 |
| Adapt vs Native | -1.045677 | [-1.08675, -1.00473] | [-1.08142, -1.01006] | [-1.18492, -0.82886] | 0 | 144 |
| Adapt vs Two | +0.186532 | [+0.18323, +0.18984] | [+0.18240, +0.19066] | [+0.11329, +0.24828] | 16 | 144 |
| Adapt vs Five | -0.154760 | [-0.16090, -0.14863] | [-0.16187, -0.14766] | [-0.21215, -0.08511] | 0 | 144 |
| Adapt vs Eight | -0.755462 | [-0.76323, -0.74770] | [-0.76282, -0.74811] | [-0.94705, -0.46674] | 0 | 144 |
| Adapt vs Suffix | -0.834136 | [-0.84642, -0.82187] | [-0.84300, -0.82529] | [-1.17039, -0.41693] | 0 | 144 |
| Adapt vs Never | +0.335668 | [+0.33114, +0.34020] | [+0.33011, +0.34123] | [+0.24167, +0.38214] | 16 | 144 |
| Adapt vs Immediate | +0.121009 | [+0.11792, +0.12410] | [+0.11694, +0.12508] | [+0.08766, +0.16067] | 16 | 144 |
| Adapt vs Second | +0.197981 | [+0.19359, +0.20238] | [+0.19221, +0.20376] | [+0.17510, +0.23362] | 16 | 144 |
| Adapt vs Fourth | +0.177236 | [+0.17344, +0.18104] | [+0.17295, +0.18153] | [+0.13932, +0.21489] | 16 | 144 |
| Adapt vs Uniform | -0.102145 | [-0.10635, -0.09794] | [-0.10737, -0.09691] | [-0.13056, -0.06844] | 0 | 144 |
| Adapt vs Private | -0.001287 | [-0.00218, -0.00039] | [-0.00271, +0.00014] | [-0.00240, -0.00033] | 4 | 144 |
| Adapt vs Shuffle | -0.001382 | [-0.00240, -0.00037] | [-0.00274, -0.00003] | [-0.00261, -0.00005] | 4 | 144 |
| Adapt vs Local | -0.005878 | [-0.00666, -0.00509] | [-0.00714, -0.00462] | [-0.00683, -0.00390] | 0 | 144 |
| Adapt vs Frozen | -0.087505 | [-0.09201, -0.08299] | [-0.09343, -0.08157] | [-0.11755, -0.05331] | 0 | 144 |
| Adapt vs Hard | +0.310941 | [+0.29915, +0.32273] | [+0.29236, +0.32952] | [+0.22582, +0.35582] | 16 | 144 |
| Adapt vs Prefix | +0.447676 | [+0.44179, +0.45357] | [+0.44059, +0.45477] | [+0.35404, +0.51021] | 16 | 144 |
| Adapt vs Shadow | -0.398425 | [-0.40210, -0.39475] | [-0.40293, -0.39393] | [-0.46057, -0.27061] | 0 | 144 |
| Solo adapt vs Solo two | +0.337216 | [+0.33583, +0.33861] | [+0.33498, +0.33946] | [+0.17643, +0.47981] | 16 | 144 |
| Solo adapt vs Solo five | -0.194347 | [-0.19567, -0.19302] | [-0.19650, -0.19220] | [-0.34421, -0.06150] | 0 | 144 |
| Solo adapt vs Solo eight | -1.480758 | [-1.48223, -1.47929] | [-1.48286, -1.47866] | [-2.06776, -0.58291] | 0 | 144 |
| Solo adapt vs Solo suffix | +9.054757 | [+9.04910, +9.06044] | [+9.04869, +9.06084] | [+8.49297, +10.38079] | 16 | 144 |
| Solo adapt vs Solo never | +0.642162 | [+0.64071, +0.64362] | [+0.63986, +0.64447] | [+0.44221, +0.73652] | 16 | 144 |
| Solo adapt vs Solo immediate | +0.664633 | [+0.66318, +0.66609] | [+0.66232, +0.66695] | [+0.56487, +0.75078] | 16 | 144 |
| Solo adapt vs Solo second | +0.863615 | [+0.86211, +0.86513] | [+0.86125, +0.86598] | [+0.77921, +0.95132] | 16 | 144 |
| Solo adapt vs Solo fourth | +0.814704 | [+0.81321, +0.81620] | [+0.81236, +0.81705] | [+0.70665, +0.91469] | 16 | 144 |
| Solo adapt vs Solo uniform | -0.563735 | [-0.56506, -0.56241] | [-0.56585, -0.56163] | [-0.67353, -0.48583] | 0 | 144 |
| Solo adapt vs Solo private | +0.010090 | [+0.00875, +0.01143] | [+0.00791, +0.01227] | [+0.00827, +0.01199] | 16 | 144 |
| Solo adapt vs Solo shuffle | +0.011286 | [+0.00935, +0.01322] | [+0.00862, +0.01396] | [+0.00935, +0.01336] | 16 | 144 |
| Solo adapt vs Solo local | -0.008883 | [-0.01022, -0.00754] | [-0.01106, -0.00671] | [-0.01283, -0.00524] | 0 | 144 |
| Solo adapt vs Solo frozen | -0.579239 | [-0.59570, -0.56280] | [-0.60596, -0.55253] | [-0.67299, -0.49928] | 0 | 144 |
| Solo adapt vs Solo hard | +0.694797 | [+0.67221, +0.71737] | [+0.65813, +0.73145] | [+0.50106, +0.79140] | 16 | 144 |
| Solo adapt vs Solo prefix | +1.099314 | [+1.09677, +1.10187] | [+1.09526, +1.10338] | [+0.84947, +1.25442] | 16 | 144 |
| Solo adapt vs Solo shadow | -1.003795 | [-1.00837, -0.99922] | [-1.01118, -0.99640] | [-1.14667, -0.66925] | 0 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000033 | [-0.00002, +0.00008] | [-0.00002, +0.00008] | [+0.00000, +0.00004] | 2 |
| Full vs Null | +0.000023 | [-0.00003, +0.00007] | [-0.00003, +0.00008] | [+0.00000, +0.00003] | 2 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Base vs Native | +0.361275 | [+0.33717, +0.38534] | [+0.33527, +0.38724] | [+0.19898, +0.40926] | 16 |
| Full vs Pool | +0.921045 | [+0.88928, +0.95285] | [+0.89524, +0.94689] | [+0.76064, +1.02859] | 16 |
| Full vs Delayed | +0.361611 | [+0.33717, +0.38601] | [+0.33540, +0.38778] | [+0.19936, +0.40955] | 16 |
| Adapt vs Native | -1.049322 | [-1.09152, -1.00725] | [-1.08948, -1.00929] | [-1.18796, -0.83294] | 0 |
| Adapt vs Two | +0.186532 | [+0.18323, +0.18984] | [+0.18240, +0.19066] | [+0.11329, +0.24828] | 16 |
| Adapt vs Five | -0.154760 | [-0.16090, -0.14863] | [-0.16187, -0.14766] | [-0.21215, -0.08511] | 0 |
| Adapt vs Eight | -0.755462 | [-0.76323, -0.74770] | [-0.76282, -0.74811] | [-0.94705, -0.46674] | 0 |
| Adapt vs Suffix | -0.834136 | [-0.84642, -0.82187] | [-0.84300, -0.82529] | [-1.17039, -0.41693] | 0 |
| Adapt vs Never | +0.335668 | [+0.33114, +0.34020] | [+0.33011, +0.34123] | [+0.24167, +0.38214] | 16 |
| Adapt vs Immediate | +0.121009 | [+0.11792, +0.12410] | [+0.11694, +0.12508] | [+0.08766, +0.16067] | 16 |
| Adapt vs Second | +0.197981 | [+0.19359, +0.20238] | [+0.19221, +0.20376] | [+0.17510, +0.23362] | 16 |
| Adapt vs Fourth | +0.177236 | [+0.17344, +0.18104] | [+0.17295, +0.18153] | [+0.13932, +0.21489] | 16 |
| Adapt vs Uniform | -0.102145 | [-0.10635, -0.09794] | [-0.10737, -0.09691] | [-0.13056, -0.06844] | 0 |
| Adapt vs Private | -0.001287 | [-0.00218, -0.00039] | [-0.00271, +0.00014] | [-0.00240, -0.00033] | 4 |
| Adapt vs Shuffle | -0.001382 | [-0.00240, -0.00037] | [-0.00274, -0.00003] | [-0.00261, -0.00005] | 4 |
| Adapt vs Local | -0.005878 | [-0.00666, -0.00509] | [-0.00714, -0.00462] | [-0.00683, -0.00390] | 0 |
| Adapt vs Frozen | -0.087505 | [-0.09201, -0.08299] | [-0.09343, -0.08157] | [-0.11755, -0.05331] | 0 |
| Adapt vs Hard | +0.310941 | [+0.29915, +0.32273] | [+0.29236, +0.32952] | [+0.22582, +0.35582] | 16 |
| Adapt vs Prefix | +0.447676 | [+0.44179, +0.45357] | [+0.44059, +0.45477] | [+0.35404, +0.51021] | 16 |
| Adapt vs Shadow | -0.398425 | [-0.40210, -0.39475] | [-0.40293, -0.39393] | [-0.46057, -0.27061] | 0 |
| Solo adapt vs Solo two | +0.337216 | [+0.33583, +0.33861] | [+0.33498, +0.33946] | [+0.17643, +0.47981] | 16 |
| Solo adapt vs Solo five | -0.194347 | [-0.19567, -0.19302] | [-0.19650, -0.19220] | [-0.34421, -0.06150] | 0 |
| Solo adapt vs Solo eight | -1.480758 | [-1.48223, -1.47929] | [-1.48286, -1.47866] | [-2.06776, -0.58291] | 0 |
| Solo adapt vs Solo suffix | +9.054757 | [+9.04910, +9.06044] | [+9.04869, +9.06084] | [+8.49297, +10.38079] | 16 |
| Solo adapt vs Solo never | +0.642162 | [+0.64071, +0.64362] | [+0.63986, +0.64447] | [+0.44221, +0.73652] | 16 |
| Solo adapt vs Solo immediate | +0.664633 | [+0.66318, +0.66609] | [+0.66232, +0.66695] | [+0.56487, +0.75078] | 16 |
| Solo adapt vs Solo second | +0.863615 | [+0.86211, +0.86513] | [+0.86125, +0.86598] | [+0.77921, +0.95132] | 16 |
| Solo adapt vs Solo fourth | +0.814704 | [+0.81321, +0.81620] | [+0.81236, +0.81705] | [+0.70665, +0.91469] | 16 |
| Solo adapt vs Solo uniform | -0.563735 | [-0.56506, -0.56241] | [-0.56585, -0.56163] | [-0.67353, -0.48583] | 0 |
| Solo adapt vs Solo private | +0.010090 | [+0.00875, +0.01143] | [+0.00791, +0.01227] | [+0.00827, +0.01199] | 16 |
| Solo adapt vs Solo shuffle | +0.011286 | [+0.00935, +0.01322] | [+0.00862, +0.01396] | [+0.00935, +0.01336] | 16 |
| Solo adapt vs Solo local | -0.008883 | [-0.01022, -0.00754] | [-0.01106, -0.00671] | [-0.01283, -0.00524] | 0 |
| Solo adapt vs Solo frozen | -0.579239 | [-0.59570, -0.56280] | [-0.60596, -0.55253] | [-0.67299, -0.49928] | 0 |
| Solo adapt vs Solo hard | +0.694797 | [+0.67221, +0.71737] | [+0.65813, +0.73145] | [+0.50106, +0.79140] | 16 |
| Solo adapt vs Solo prefix | +1.099314 | [+1.09677, +1.10187] | [+1.09526, +1.10338] | [+0.84947, +1.25442] | 16 |
| Solo adapt vs Solo shadow | -1.003795 | [-1.00837, -0.99922] | [-1.01118, -0.99640] | [-1.14667, -0.66925] | 0 |

## Fitting, search and evaluation work

The screen recorded **370.81 CPU seconds** and **124.24 elapsed seconds**. These measurements include historical fitting, candidate search, both private fragments, the four history rounds and the restart check.

* The native comparison used 864 visits and checked 460,800 complete packets across two schedules. At byte 81 the restart reproduced all 952 subsequent packets and the synchronized final state. Native work totaled 44,369,664 neuron steps including 132,864 restart steps.
* Shared preparation used 72 training segments and 18 private fragments. It evaluated 6,561,792 mask ticks and 102,528 raw ticks for suffix counts. Historical pricing used 4,718,592 standalone mask predictions.
* The comparison used 324 initial distributions including 36 growing priors, plus 144 shuffles. The history summary reconstructs the 36 growing priors again. Each binary64 distribution occupies 512 bytes before any private state. Each private parser may add 128 entries besides the empty string.
* The judge computed 121,651,200 individual posterior weights. It priced 15,667,200 group forecasts, 58,982,400 individual mask forecasts in both modes and 57,600 additional forecasts for growing histories.
* The gate charges the original pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. It waives extra support, fitting, search, dictionary and storage costs. These exploratory home comparisons cannot establish equal-compute superiority, retention or transfer to new kinds.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
