# Learning which dependencies to activate

**Hindsight saved 0.287236%** of 956325.72 charged bits. The paired seed interval was [+0.28253, +0.29193] and the paired panel interval [+0.28186, +0.29260] percent. Dropping each home once gave [+0.241919, +0.324011] percent. The expanded class improved 123 of 144 queries for a total of 2746.913 bits.

Earlier support chose Graph on 16 of 144 visits and on 16 without native paths. The corresponding counts for Shuffle graph were 1 and 1. Adding Graph changed 16 whole forecast paths across 144 queries and saved +0.053274% of the original charge. At 200 bytes Graph cost 5.055339 bits per byte, Online 5.055236, Local graph 5.018091 and Random graph 5.451792.

## How much could a fixed graph rule save?

The [registered decision](../SCREEN.md) **missed the 2% threshold**. Each query starts with the cheapest entire trajectory from Base or a fixed control at its best width. The expansion adds Graph and the best table at any single width, keeping the original choice for free if needed. The resulting saving was 1.678660% of raw pooled loss.

The fixed search compares seven controls at each width. The table search minimizes the exact cost of each of 48 cells independently at each width. This covers all 5⁴⁸ tables because the action cannot alter future proposal counts or ranks. Both searches have access to the whole fragment. Neither can be chosen on support for use on a query.

Without fallback the best fixed control cost 4.974783 bits per byte and the best table cost 4.818166. Fixed loss minus table loss was +0.156617 bits per byte, with range [+0.142202, +0.174531] when dropping one home at a time. The fixed control can use Matching and Positive as well as the five constant actions. The table cannot explicitly choose Matching. The two searches need not order the same way on each fragment.

Widths range from 2 through 33. Ties prefer a smaller width and then the earlier action. Prices are raw bits per byte. All seeds repeat the same 18 private search problems.

| Fragment | Home | Fixed choice | Width | Fixed loss | Table width | Table loss | Fixed minus table |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Speech | Nearest | 16 | 5.395261 | 16 | 5.298489 | +0.096771 |
| Support | ECG | Nearest | 16 | 2.727870 | 16 | 2.651012 | +0.076859 |
| Support | EEG | Nearest | 16 | 4.085345 | 16 | 3.814507 | +0.270839 |
| Support | Weather | Half | 32 | 4.109548 | 32 | 3.780567 | +0.328981 |
| Support | Microscopy | Nearest | 8 | 2.478382 | 8 | 2.428794 | +0.049588 |
| Support | Astronomy | Half | 8 | 5.144146 | 8 | 4.971406 | +0.172740 |
| Support | Seismogram | Marginal | 4 | 8.017463 | 4 | 7.957961 | +0.059502 |
| Support | Satellite | Nearest | 8 | 5.717194 | 8 | 5.615258 | +0.101935 |
| Support | Multilingual | Half | 8 | 7.499974 | 8 | 7.317767 | +0.182207 |
| Query | Speech | Nearest | 16 | 4.900789 | 16 | 4.695437 | +0.205352 |
| Query | ECG | Nearest | 16 | 3.163258 | 16 | 3.095997 | +0.067261 |
| Query | EEG | Nearest | 16 | 3.990932 | 16 | 3.718996 | +0.271936 |
| Query | Weather | Half | 32 | 3.751015 | 32 | 3.571756 | +0.179260 |
| Query | Microscopy | Nearest | 8 | 2.563212 | 8 | 2.549909 | +0.013302 |
| Query | Astronomy | Half | 8 | 5.292431 | 8 | 5.153972 | +0.138459 |
| Query | Seismogram | Runner | 2 | 8.016890 | 6 | 7.923237 | +0.093653 |
| Query | Satellite | Nearest | 8 | 5.707064 | 8 | 5.472468 | +0.234596 |
| Query | Multilingual | Half | 24 | 7.387455 | 24 | 7.181724 | +0.205731 |

The best query width was divisible by eight on 8 of nine fixed choices and 8 of nine table choices. This comparison cannot separate encoding from process dynamics.

## Reading the controls

At each position the recipient predicts whether the bit changed from the preceding group. Each proposed parent is an earlier change bit. Every visit updates all conditional counts after disclosure, even if an edge was inactive. The recipient ranks candidates by earlier savings over the marginal. The leading parent's rank evidence, count support, disagreement with the marginal and proximity select a rule cell. Each graph policy averages widths 2 through 33 using earlier wire losses.

Marginal ignores parents. Winner and Runner use the first two ranks respectively. Nearest uses the preceding tick. Half averages Winner with Marginal. Matching uses the same position in the preceding group. Positive uses Winner only when its earlier advantage is positive. Online updates its table from earlier disclosures across all widths of this fragment, starting empty.

Graph fits a table on eight 128-byte segments, one from each other home. Shuffle graph permutes the table. Local graph fits on eight segments from the destination. Random graph rotates selected parents without changing the cell, action, degree or blend. Earlier [recurrence controls](../../carry/SCREEN.md) occupy columns 0 through 34, including Private and the foreign recurrence mixture Adapt. Marginal at column 35 duplicates XOR at 11. Memory6 uses transition program 60.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Graph against each control, with no delayed blend. A positive difference favors Graph. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Online | First 25 | +0.072696 | [+0.05988, +0.08551] | [+0.05188, +0.09351] | [+0.03265, +0.08371] | 16 |
| Online | Next 75 | +0.042820 | [+0.03423, +0.05141] | [+0.02888, +0.05676] | [+0.02896, +0.05835] | 16 |
| Online | Last 100 | -0.050495 | [-0.06396, -0.03703] | [-0.07236, -0.02863] | [-0.06357, -0.02386] | 0 |
| Positive | First 25 | +0.465030 | [+0.45221, +0.47785] | [+0.44421, +0.48585] | [+0.38694, +0.52433] | 16 |
| Positive | Next 75 | +0.217470 | [+0.20888, +0.22606] | [+0.20352, +0.23141] | [+0.15687, +0.27121] | 16 |
| Positive | Last 100 | -0.019823 | [-0.03328, -0.00636] | [-0.04168, +0.00204] | [-0.04919, +0.00974] | 4 |
| Nearest | First 25 | -0.022512 | [-0.03533, -0.00970] | [-0.04333, -0.00170] | [-0.09090, +0.02949] | 4 |
| Nearest | Next 75 | +0.032491 | [+0.02390, +0.04108] | [+0.01855, +0.04644] | [-0.02238, +0.06274] | 14 |
| Nearest | Last 100 | -0.018570 | [-0.03203, -0.00511] | [-0.04043, +0.00329] | [-0.05480, +0.01052] | 4 |
| Local graph | First 25 | +0.000855 | [-0.01196, +0.01367] | [-0.01996, +0.02167] | [-0.04958, +0.02092] | 10 |
| Local graph | Next 75 | -0.045537 | [-0.05412, -0.03695] | [-0.05948, -0.03159] | [-0.05583, -0.03133] | 0 |
| Local graph | Last 100 | -0.040556 | [-0.05402, -0.02709] | [-0.06242, -0.01869] | [-0.05398, -0.01422] | 0 |
| Random graph | First 25 | +0.240761 | [+0.23556, +0.24596] | [+0.23232, +0.24921] | [+0.19842, +0.29666] | 16 |
| Random graph | Next 75 | +0.385303 | [+0.37812, +0.39248] | [+0.37364, +0.39696] | [+0.29406, +0.42823] | 16 |
| Random graph | Last 100 | +0.443739 | [+0.43259, +0.45489] | [+0.42563, +0.46185] | [+0.32228, +0.50381] | 16 |

## What the graph learned and used

The first table counts actions stored in 144 tables of 48 cells each. Empty cells choose Marginal by the tie rule. The second table counts actions actually invoked for every candidate width, before averaging widths. Each row has 144 × 1,600 × 32 decisions. The repeated seeds share observations.

| Stored rule | Distinct tables | Marginal | Winner | Runner | Nearest | Half |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Graph | 71 | 1,944 | 974 | 678 | 834 | 2,482 |
| Shuffle graph | 142 | 1,944 | 974 | 678 | 834 | 2,482 |
| Local graph | 9 | 2,320 | 880 | 800 | 816 | 2,096 |

| Fragment | Rule | Marginal | Winner | Runner | Nearest | Half |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Online | 3,053,312 | 1,100,576 | 291,168 | 883,392 | 2,044,352 |
| Support | Graph | 2,409,148 | 406,792 | 208,638 | 905,920 | 3,442,302 |
| Support | Shuffle graph | 2,212,548 | 1,047,359 | 530,457 | 745,987 | 2,836,449 |
| Support | Local graph | 2,682,288 | 640,624 | 245,920 | 806,256 | 2,997,712 |
| Query | Online | 2,684,544 | 803,280 | 388,048 | 830,240 | 2,666,688 |
| Query | Graph | 2,371,946 | 356,678 | 228,988 | 1,080,478 | 3,334,710 |
| Query | Shuffle graph | 2,238,851 | 1,050,549 | 544,234 | 717,109 | 2,822,057 |
| Query | Local graph | 2,645,792 | 609,472 | 210,208 | 977,888 | 2,929,440 |

### Changes in active dependencies

Lag one counts every use of the nearest parent, including by rank and through Half. Each row permits 7,292,160 comparisons of consecutive visits to the same node. An addition activates an edge, a removal returns to the marginal and a replacement changes the parent while staying active. These events ignore changes in blend alone.

| Fragment | Rule | Lag one | All changes | Additions | Removals | Replacements |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Online | 1,617,840 | 1,266,336 | 384,432 | 350,896 | 531,008 |
| Support | Graph | 1,830,608 | 1,608,870 | 505,848 | 517,080 | 585,942 |
| Support | Shuffle graph | 1,380,815 | 1,874,143 | 506,412 | 511,929 | 855,802 |
| Support | Local graph | 1,575,808 | 1,138,160 | 201,200 | 210,656 | 726,304 |
| Query | Online | 1,406,784 | 1,645,344 | 509,136 | 454,432 | 681,776 |
| Query | Graph | 1,818,018 | 1,665,396 | 517,070 | 528,092 | 620,234 |
| Query | Shuffle graph | 1,266,793 | 1,888,810 | 516,635 | 522,356 | 849,819 |
| Query | Local graph | 1,611,072 | 1,199,168 | 216,512 | 224,816 | 757,840 |

Graph reproduced a Base path on 0 of 144 queries. A match requires the same digest over 1,600 wire codes. Among 6,768 eligible query trajectories, 1,440 repeated an earlier trajectory within the visit. Across both fragments, 2,880 of 13,536 eligible forecasts repeated. Including both hindsight options the count was 2,880 of 14,112. Marginal, XOR and Memory0 agree by design.

## What happens if four widths are removed?

Each exclusion drops every width with one remainder modulo eight. The 28 survivors start at equal weight. The graph tables and private action choices are held fixed. Rates are cumulative raw losses in bits per byte. Positive changes mean higher loss after removal. Brackets give ranges after dropping each destination once. The final column compares Graph with Online at 200 bytes on the same surviving widths. Positive savings favor Graph. The interval uses the eight training panels.

| Remainder | Removed widths | Online 25 | 100 | 200 | Graph 25 | 100 | 200 | Saving at 200 with panel 95% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | None | 5.861759 | 5.499366 | 5.055236 | 5.789063 | 5.449077 | 5.055339 | -0.000103 [-0.01415, +0.01394] |
| 0 | 8, 16, 24, 32 | 7.381687 | 7.084569 | 6.812095 | 7.343823 | 7.180710 | 6.925599 | -0.113504 [-0.15788, -0.06913] |
| 1 | 9, 17, 25, 33 | 5.857460 | 5.497441 | 5.054273 | 5.781892 | 5.447151 | 5.054376 | -0.000102 [-0.01415, +0.01394] |
| 2 | 2, 10, 18, 26 | 5.857437 | 5.501153 | 5.056393 | 5.783769 | 5.448574 | 5.055231 | +0.001163 [-0.01242, +0.01475] |
| 3 | 3, 11, 19, 27 | 5.854443 | 5.497601 | 5.054332 | 5.784435 | 5.447623 | 5.055276 | -0.000944 [-0.01520, +0.01331] |
| 4 | 4, 12, 20, 28 | 5.905707 | 5.497442 | 5.054272 | 5.854558 | 5.448341 | 5.054389 | -0.000117 [-0.01416, +0.01393] |
| 5 | 5, 13, 21, 29 | 5.854198 | 5.497440 | 5.054273 | 5.781629 | 5.447154 | 5.054376 | -0.000103 [-0.01415, +0.01394] |
| 6 | 6, 14, 22, 30 | 5.854618 | 5.497443 | 5.054274 | 5.781532 | 5.447169 | 5.054378 | -0.000105 [-0.01415, +0.01394] |
| 7 | 7, 15, 23, 31 | 5.854055 | 5.497440 | 5.054273 | 5.781378 | 5.447151 | 5.054376 | -0.000103 [-0.01415, +0.01394] |

| Rule | Removed remainder | Change at 25 | Change at 100 | Change at 200 |
| --- | ---: | ---: | ---: | ---: |
| Online | 0 | +1.519927 [+1.29047, +1.71088] | +1.585202 [+1.40407, +1.78359] | +1.756859 [+1.58638, +1.97659] |
| Online | 1 | -0.004299 [-0.00770, -0.00387] | -0.001925 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |
| Online | 2 | -0.004322 [-0.00771, -0.00390] | +0.001787 [-0.00193, +0.00225] | +0.001157 [-0.00096, +0.00142] |
| Online | 3 | -0.007316 [-0.00771, -0.00727] | -0.001765 [-0.00193, -0.00174] | -0.000904 [-0.00096, -0.00090] |
| Online | 4 | +0.043948 [-0.00770, +0.05041] | -0.001924 [-0.00193, -0.00192] | -0.000964 [-0.00096, -0.00096] |
| Online | 5 | -0.007561 [-0.00771, -0.00754] | -0.001926 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |
| Online | 6 | -0.007141 [-0.00770, -0.00707] | -0.001924 [-0.00193, -0.00192] | -0.000962 [-0.00096, -0.00096] |
| Online | 7 | -0.007704 [-0.00771, -0.00770] | -0.001927 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |
| Graph | 0 | +1.554760 [+1.35405, +1.75007] | +1.731633 [+1.54368, +1.94833] | +1.870260 [+1.69422, +2.10416] |
| Graph | 1 | -0.007170 [-0.00771, -0.00710] | -0.001927 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |
| Graph | 2 | -0.005294 [-0.00770, -0.00499] | -0.000504 [-0.00193, -0.00033] | -0.000108 [-0.00096, -0.00000] |
| Graph | 3 | -0.004628 [-0.00771, -0.00424] | -0.001455 [-0.00193, -0.00140] | -0.000063 [-0.00096, +0.00005] |
| Graph | 4 | +0.065495 [-0.00536, +0.07465] | -0.000737 [-0.00193, -0.00059] | -0.000950 [-0.00096, -0.00095] |
| Graph | 5 | -0.007434 [-0.00771, -0.00740] | -0.001924 [-0.00193, -0.00192] | -0.000963 [-0.00096, -0.00096] |
| Graph | 6 | -0.007530 [-0.00771, -0.00751] | -0.001909 [-0.00193, -0.00191] | -0.000961 [-0.00096, -0.00096] |
| Graph | 7 | -0.007685 [-0.00770, -0.00768] | -0.001926 [-0.00193, -0.00193] | -0.000963 [-0.00096, -0.00096] |

Retained widths can still use some of the same parent lags. The intervention removes whole width models from the final mixture. It leaves the evidence used to fit the rules unchanged.

## Expanding the history

Each round adds two earlier 128-byte fragments from each other home. It keeps the same query. Cell changes count differing actions across nine tables of 48 entries. Forecast changes count differing wire outputs across 14,400 ticks. The final four controls stay fixed. These repeated observations cannot establish sustained transfer across generations.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Changed cells | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 5.824113 | 5.462681 | 5.045028 | 5.443941 | — | — | — | — |
| R2 | 5.836348 | 5.458448 | 5.054964 | 5.449920 | 43 | 4621 | -0.005979 | [-0.010669, -0.001659] |
| R3 | 5.818292 | 5.469723 | 5.062717 | 5.450244 | 20 | 4251 | -0.000324 | [-0.003731, +0.006753] |
| R4 | 5.797875 | 5.445614 | 5.042481 | 5.428657 | 24 | 2609 | +0.021587 | [+0.011718, +0.025160] |
| Online | 5.861759 | 5.499366 | 5.055236 | 5.472121 | — | — | — | — |
| Positive | 6.254093 | 5.728437 | 5.185107 | 5.722546 | — | — | — | — |
| Nearest | 5.766550 | 5.467817 | 5.055424 | 5.429930 | — | — | — | — |
| Private | 5.667089 | 5.382756 | 5.028655 | 5.359500 | — | — | — | — |

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Online | Positive | Nearest | Private |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.35594 | +0.00000 | 5.27935 | 5.28428 | 5.28510 | 5.26987 | 5.26695 | 6.06457 | 5.27450 | 5.19362 |
| ECG | 0.21148 | +0.00000 | 4.06957 | 4.03802 | 4.05720 | 4.00752 | 4.03029 | 4.11576 | 3.92643 | 3.88135 |
| EEG | 0.65246 | +0.00000 | 4.43372 | 4.43668 | 4.43703 | 4.43718 | 4.47630 | 4.73861 | 4.37053 | 4.19248 |
| Weather | 0.31218 | +0.63194 | 4.19331 | 4.19320 | 4.19300 | 4.19299 | 4.21811 | 4.27791 | 4.28657 | 4.28121 |
| Microscopy | 0.04156 | +0.00000 | 3.59278 | 3.63332 | 3.69026 | 3.58972 | 3.80942 | 3.68934 | 3.32673 | 3.42464 |
| Astronomy | 0.35130 | -0.12530 | 5.69513 | 5.69536 | 5.68054 | 5.68753 | 5.65144 | 5.88576 | 5.70296 | 5.56197 |
| Seismogram | 0.03027 | +0.00000 | 8.20324 | 8.21802 | 8.19108 | 8.19109 | 8.20403 | 8.36077 | 8.25296 | 8.18022 |
| Satellite | 0.64085 | +0.00000 | 5.93851 | 5.97204 | 5.95299 | 5.92851 | 5.94983 | 6.38775 | 5.85595 | 5.84973 |
| Multilingual | 0.00000 | +0.00000 | 7.58986 | 7.57835 | 7.56499 | 7.55350 | 7.64273 | 7.98245 | 7.87275 | 7.67028 |

## Support-selected forecasts

Each entry is cumulative raw loss in bits per byte. Lower is better. A menu takes the first cheapest trajectory over all 200 support bytes and keeps that index for every query prefix. Native contains the seven original choices. Previous includes columns 0 through 34. Base extends Previous through Online. Full adds Graph. Null adds Shuffle graph. Restricted menus exclude the first six native options and retain neutral. No retrospective search enters a forward menu.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.350866 | 6.003872 | 5.681848 |
| Delayed | 6.189676 | 5.841146 | 5.478558 |
| Transfer | 6.293083 | 6.059793 | 5.774838 |
| Cold | 6.969175 | 6.689993 | 6.339547 |
| Fresh0 | 6.909176 | 6.442817 | 5.979964 |
| Fresh14 | 6.787570 | 6.296611 | 5.789075 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 6.952840 | 6.254551 | 5.817143 |
| Phase | 6.677784 | 6.743172 | 6.520952 |
| Shared | 6.133754 | 6.041882 | 5.757231 |
| Split | 5.950174 | 5.724635 | 5.383287 |
| Xor | 5.986353 | 5.801702 | 5.484454 |
| Sub | 6.022153 | 5.739271 | 5.397800 |
| Add | 6.350390 | 6.597236 | 6.357065 |
| Memory0 | 5.986353 | 5.801702 | 5.484454 |
| Memory1 | 6.390752 | 6.616269 | 6.358160 |
| Memory2 | 5.972564 | 5.633962 | 5.360907 |
| Memory3 | 6.455673 | 6.668588 | 6.393230 |
| Memory4 | 5.994576 | 5.747413 | 5.380379 |
| Memory5 | 6.538132 | 6.620382 | 6.362253 |
| Memory6 | 5.735230 | 5.439169 | 5.095389 |
| Memory7 | 6.355961 | 6.578044 | 6.330672 |
| Memory8 | 6.355961 | 6.578044 | 6.330672 |
| Memory9 | 5.735230 | 5.439169 | 5.095389 |
| Memory10 | 6.538132 | 6.620382 | 6.362253 |
| Memory11 | 5.994576 | 5.747413 | 5.380379 |
| Memory12 | 6.455673 | 6.668588 | 6.393230 |
| Memory13 | 5.972564 | 5.633962 | 5.360907 |
| Memory14 | 6.390752 | 6.616269 | 6.358160 |
| Memory15 | 5.986353 | 5.801702 | 5.484454 |
| Small private | 5.703416 | 5.399452 | 5.046759 |
| Small | 5.693765 | 5.392067 | 5.040192 |
| Uniform | 5.701502 | 5.637784 | 5.428119 |
| Private | 5.667089 | 5.382756 | 5.028655 |
| Adapt | 5.659480 | 5.370929 | 5.022286 |
| Marginal | 5.986353 | 5.801702 | 5.484454 |
| Winner | 6.167073 | 5.647198 | 5.145671 |
| Runner | 6.181947 | 5.794885 | 5.333794 |
| Nearest | 5.766550 | 5.467817 | 5.055424 |
| Half | 5.808073 | 5.459142 | 5.112127 |
| Matching | 6.126589 | 5.834871 | 5.488055 |
| Positive | 6.254093 | 5.728437 | 5.185107 |
| Online | 5.861759 | 5.499366 | 5.055236 |
| Graph | 5.789063 | 5.449077 | 5.055339 |
| Shuffle graph | 5.921575 | 5.604546 | 5.237164 |
| Local graph | 5.789918 | 5.415138 | 5.018091 |
| Random graph | 6.029824 | 5.798245 | 5.451792 |
| Native | 6.197446 | 5.846552 | 5.480148 |
| Previous | 5.667977 | 5.239679 | 4.875041 |
| Base | 5.667977 | 5.239679 | 4.875041 |
| Full | 5.658169 | 5.234764 | 4.857351 |
| Null | 5.668920 | 5.239841 | 4.875666 |
| Restricted base | 5.687748 | 5.269884 | 4.951446 |
| Restricted full | 5.677940 | 5.264969 | 4.933756 |
| Restricted null | 5.688691 | 5.270046 | 4.952070 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.053274 | [+0.01195, +0.09464] | [-0.01384, +0.12044] | [-0.01580, +0.07595] | 8 | 16 |
| Full vs Null | +0.055155 | [+0.01300, +0.09734] | [-0.01315, +0.12350] | [-0.01370, +0.07595] | 8 | 16 |
| Null vs Base | -0.001881 | [-0.00588, +0.00212] | [-0.00632, +0.00256] | [-0.00213, +0.00000] | 0 | 1 |
| Restricted full vs Restricted base | +0.053274 | [+0.01195, +0.09464] | [-0.01384, +0.12044] | [-0.01580, +0.07595] | 8 | 16 |
| Restricted full vs Restricted null | +0.055155 | [+0.01300, +0.09734] | [-0.01315, +0.12350] | [-0.01370, +0.07595] | 8 | 16 |
| Restricted null vs Restricted base | -0.001881 | [-0.00588, +0.00212] | [-0.00632, +0.00256] | [-0.00213, +0.00000] | 0 | 1 |
| Previous vs Native | +1.822294 | [+1.74923, +1.89512] | [+1.75617, +1.88818] | [+1.39855, +2.06787] | 16 | 98 |
| Full vs Pool | +2.482994 | [+2.41650, +2.54926] | [+2.42255, +2.54322] | [+2.06813, +2.80713] | 16 | 144 |
| Full vs Delayed | +1.870780 | [+1.78998, +1.95137] | [+1.79279, +1.94856] | [+1.45285, +2.12289] | 16 | 99 |
| Graph vs Base | -0.542972 | [-0.57454, -0.51142] | [-0.58687, -0.49909] | [-0.74806, -0.17808] | 0 | 144 |
| Online vs Positive | +0.391110 | [+0.39085, +0.39137] | [+0.39092, +0.39130] | [+0.24245, +0.47759] | 16 | 144 |
| Online vs Marginal | +1.292601 | [+1.29173, +1.29347] | [+1.29197, +1.29323] | [+0.94155, +1.46891] | 16 | 144 |
| Nearest vs Memory6 | +0.120356 | [+0.12028, +0.12044] | [+0.12030, +0.12042] | [-0.02007, +0.17014] | 16 | 144 |
| Base vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Base vs Native | +1.822294 | [+1.74923, +1.89512] | [+1.75617, +1.88818] | [+1.39855, +2.06787] | 16 | 98 |
| Full vs Previous | +0.053274 | [+0.01195, +0.09464] | [-0.01384, +0.12044] | [-0.01580, +0.07595] | 8 | 16 |
| Full vs Native | +1.875568 | [+1.80157, +1.94938] | [+1.80667, +1.94428] | [+1.45821, +2.12832] | 16 | 98 |
| Null vs Previous | -0.001881 | [-0.00588, +0.00212] | [-0.00632, +0.00256] | [-0.00213, +0.00000] | 0 | 1 |
| Null vs Native | +1.820413 | [+1.74874, +1.89186] | [+1.75543, +1.88517] | [+1.39644, +2.06573] | 16 | 98 |
| Graph vs Previous | -0.542972 | [-0.57454, -0.51142] | [-0.58687, -0.49909] | [-0.74806, -0.17808] | 0 | 144 |
| Graph vs Native | +1.279322 | [+1.20465, +1.35374] | [+1.23534, +1.32305] | [+0.88967, +1.87752] | 16 | 144 |
| Graph vs Pool | +1.886748 | [+1.81726, +1.95595] | [+1.82732, +1.94589] | [+1.49958, +2.48510] | 16 | 144 |
| Graph vs Delayed | +1.274535 | [+1.19470, +1.35409] | [+1.22269, +1.32610] | [+0.88430, +1.86853] | 16 | 144 |
| Graph vs Transfer | +2.166791 | [+2.07913, +2.25412] | [+2.07806, +2.25519] | [+1.74804, +2.62926] | 16 | 144 |
| Graph vs Cold | +3.867427 | [+3.73377, +4.00094] | [+3.77760, +3.95710] | [+3.21174, +4.66375] | 16 | 144 |
| Graph vs Fresh0 | +2.784533 | [+2.67341, +2.89555] | [+2.70020, +2.86875] | [+2.30366, +3.46061] | 16 | 144 |
| Graph vs Fresh14 | +2.209666 | [+2.10731, +2.31188] | [+2.13034, +2.28884] | [+1.75050, +2.88569] | 16 | 144 |
| Graph vs Neutral | +8.867924 | [+8.84086, +8.89502] | [+8.82482, +8.91106] | [+8.00064, +10.08732] | 16 | 144 |
| Graph vs Top4 | +2.294194 | [+2.26801, +2.32039] | [+2.25172, +2.33668] | [+1.89556, +2.69705] | 16 | 144 |
| Graph vs Phase | +4.413733 | [+4.38734, +4.44014] | [+4.37108, +4.45640] | [+3.41297, +5.02915] | 16 | 144 |
| Graph vs Shared | +2.113768 | [+2.08760, +2.13995] | [+2.07131, +2.15624] | [+1.67732, +2.48965] | 16 | 144 |
| Graph vs Split | +0.987623 | [+0.96153, +1.01373] | [+0.94525, +1.03000] | [+0.50715, +1.35252] | 16 | 144 |
| Graph vs Xor | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 | 144 |
| Graph vs Sub | +1.031331 | [+1.00523, +1.05744] | [+0.98896, +1.07372] | [+0.83072, +1.17291] | 16 | 144 |
| Graph vs Add | +3.920183 | [+3.89385, +3.94654] | [+3.87758, +3.96281] | [+3.09318, +4.44666] | 16 | 144 |
| Graph vs Memory0 | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 | 144 |
| Graph vs Memory1 | +3.923480 | [+3.89714, +3.94984] | [+3.88088, +3.96610] | [+3.15006, +4.45365] | 16 | 144 |
| Graph vs Memory2 | +0.920226 | [+0.89413, +0.94633] | [+0.87786, +0.96260] | [+0.73153, +1.04236] | 16 | 144 |
| Graph vs Memory3 | +4.029095 | [+4.00275, +4.05546] | [+3.98648, +4.07173] | [+3.22230, +4.57422] | 16 | 144 |
| Graph vs Memory4 | +0.978866 | [+0.95277, +1.00497] | [+0.93650, +1.02125] | [+0.78260, +1.11334] | 16 | 144 |
| Graph vs Memory5 | +3.935805 | [+3.90947, +3.96216] | [+3.89320, +3.97843] | [+3.12404, +4.46403] | 16 | 144 |
| Graph vs Memory6 | +0.120612 | [+0.09456, +0.14667] | [+0.07830, +0.16293] | [-0.12645, +0.23430] | 16 | 144 |
| Graph vs Memory7 | +3.840698 | [+3.81437, +3.86705] | [+3.79810, +3.88331] | [+3.01013, +4.35697] | 16 | 144 |
| Graph vs Memory8 | +3.840698 | [+3.81437, +3.86705] | [+3.79810, +3.88331] | [+3.01013, +4.35697] | 16 | 144 |
| Graph vs Memory9 | +0.120612 | [+0.09456, +0.14667] | [+0.07830, +0.16293] | [-0.12645, +0.23430] | 16 | 144 |
| Graph vs Memory10 | +3.935805 | [+3.90947, +3.96216] | [+3.89320, +3.97843] | [+3.12404, +4.46403] | 16 | 144 |
| Graph vs Memory11 | +0.978866 | [+0.95277, +1.00497] | [+0.93650, +1.02125] | [+0.78260, +1.11334] | 16 | 144 |
| Graph vs Memory12 | +4.029095 | [+4.00275, +4.05546] | [+3.98648, +4.07173] | [+3.22230, +4.57422] | 16 | 144 |
| Graph vs Memory13 | +0.920226 | [+0.89413, +0.94633] | [+0.87786, +0.96260] | [+0.73153, +1.04236] | 16 | 144 |
| Graph vs Memory14 | +3.923480 | [+3.89714, +3.94984] | [+3.88088, +3.96610] | [+3.15006, +4.45365] | 16 | 144 |
| Graph vs Memory15 | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 | 144 |
| Graph vs Small private | -0.025838 | [-0.05188, +0.00021] | [-0.06814, +0.01647] | [-0.14381, +0.06466] | 6 | 144 |
| Graph vs Small | -0.045617 | [-0.07230, -0.01892] | [-0.08896, -0.00226] | [-0.16732, +0.04610] | 6 | 144 |
| Graph vs Uniform | +1.122636 | [+1.09653, +1.14875] | [+1.08026, +1.16503] | [+0.82022, +1.29737] | 16 | 144 |
| Graph vs Private | -0.080359 | [-0.10640, -0.05431] | [-0.12266, -0.03806] | [-0.19551, -0.00202] | 0 | 144 |
| Graph vs Adapt | -0.099540 | [-0.12737, -0.07170] | [-0.14474, -0.05433] | [-0.21538, -0.01694] | 0 | 144 |
| Graph vs Marginal | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 | 144 |
| Graph vs Winner | +0.272039 | [+0.24598, +0.29811] | [+0.22972, +0.31437] | [+0.15887, +0.37541] | 16 | 144 |
| Graph vs Runner | +0.838576 | [+0.81249, +0.86467] | [+0.79622, +0.88095] | [+0.75964, +0.96022] | 16 | 144 |
| Graph vs Nearest | +0.000255 | [-0.02579, +0.02631] | [-0.04205, +0.04256] | [-0.10638, +0.09736] | 6 | 144 |
| Graph vs Half | +0.171020 | [+0.14497, +0.19708] | [+0.12871, +0.21334] | [+0.09915, +0.22024] | 16 | 144 |
| Graph vs Matching | +1.303137 | [+1.27702, +1.32926] | [+1.26074, +1.34554] | [+0.87180, +1.48538] | 16 | 144 |
| Graph vs Positive | +0.390801 | [+0.36474, +0.41687] | [+0.34847, +0.43314] | [+0.24919, +0.49884] | 16 | 144 |
| Graph vs Online | -0.000310 | [-0.02636, +0.02574] | [-0.04261, +0.04200] | [-0.02149, +0.02125] | 6 | 144 |
| Graph vs Shuffle graph | +0.547570 | [+0.42795, +0.66721] | [+0.46974, +0.62542] | [+0.41800, +0.61472] | 16 | 144 |
| Graph vs Local graph | -0.112172 | [-0.13821, -0.08612] | [-0.15447, -0.06987] | [-0.13717, -0.06216] | 0 | 144 |
| Graph vs Random graph | +1.193929 | [+1.17082, +1.21705] | [+1.15641, +1.23145] | [+0.91594, +1.34730] | 16 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Null vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted null vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Previous vs Native | +2.008960 | [+1.92890, +2.08876] | [+1.93616, +2.08150] | [+1.60761, +2.27900] | 16 |
| Full vs Pool | +2.629911 | [+2.56280, +2.69674] | [+2.57509, +2.68444] | [+2.23267, +2.97302] | 16 |
| Full vs Delayed | +2.017697 | [+1.93442, +2.10070] | [+1.94425, +2.09086] | [+1.61739, +2.28878] | 16 |
| Graph vs Base | -0.743163 | [-0.77389, -0.71244] | [-0.78808, -0.69825] | [-0.80471, -0.40285] | 0 |
| Online vs Positive | +0.391110 | [+0.39085, +0.39137] | [+0.39092, +0.39130] | [+0.24245, +0.47759] | 16 |
| Online vs Marginal | +1.292601 | [+1.29173, +1.29347] | [+1.29197, +1.29323] | [+0.94155, +1.46891] | 16 |
| Nearest vs Memory6 | +0.120356 | [+0.12028, +0.12044] | [+0.12030, +0.12042] | [-0.02007, +0.17014] | 16 |
| Base vs Previous | +0.004408 | [+0.00073, +0.00808] | [-0.00082, +0.00963] | [+0.00029, +0.00500] | 11 |
| Base vs Native | +2.013368 | [+1.93295, +2.09353] | [+1.94230, +2.08418] | [+1.61254, +2.28401] | 16 |
| Full vs Previous | +0.004408 | [+0.00073, +0.00808] | [-0.00082, +0.00963] | [+0.00029, +0.00500] | 11 |
| Full vs Native | +2.013368 | [+1.93295, +2.09353] | [+1.94230, +2.08418] | [+1.61254, +2.28401] | 16 |
| Null vs Previous | +0.004408 | [+0.00073, +0.00808] | [-0.00082, +0.00963] | [+0.00029, +0.00500] | 11 |
| Null vs Native | +2.013368 | [+1.93295, +2.09353] | [+1.94230, +2.08418] | [+1.61254, +2.28401] | 16 |
| Graph vs Previous | -0.738754 | [-0.76886, -0.70865] | [-0.78233, -0.69518] | [-0.80443, -0.39788] | 0 |
| Graph vs Native | +1.270205 | [+1.19252, +1.34763] | [+1.21784, +1.32231] | [+0.87946, +1.86828] | 16 |
| Graph vs Pool | +1.886748 | [+1.81726, +1.95595] | [+1.82732, +1.94589] | [+1.49958, +2.48510] | 16 |
| Graph vs Delayed | +1.274535 | [+1.19470, +1.35409] | [+1.22269, +1.32610] | [+0.88430, +1.86853] | 16 |
| Graph vs Transfer | +2.166791 | [+2.07913, +2.25412] | [+2.07806, +2.25519] | [+1.74804, +2.62926] | 16 |
| Graph vs Cold | +3.867427 | [+3.73377, +4.00094] | [+3.77760, +3.95710] | [+3.21174, +4.66375] | 16 |
| Graph vs Fresh0 | +2.784533 | [+2.67341, +2.89555] | [+2.70020, +2.86875] | [+2.30366, +3.46061] | 16 |
| Graph vs Fresh14 | +2.209666 | [+2.10731, +2.31188] | [+2.13034, +2.28884] | [+1.75050, +2.88569] | 16 |
| Graph vs Neutral | +8.867924 | [+8.84086, +8.89502] | [+8.82482, +8.91106] | [+8.00064, +10.08732] | 16 |
| Graph vs Top4 | +2.294194 | [+2.26801, +2.32039] | [+2.25172, +2.33668] | [+1.89556, +2.69705] | 16 |
| Graph vs Phase | +4.413733 | [+4.38734, +4.44014] | [+4.37108, +4.45640] | [+3.41297, +5.02915] | 16 |
| Graph vs Shared | +2.113768 | [+2.08760, +2.13995] | [+2.07131, +2.15624] | [+1.67732, +2.48965] | 16 |
| Graph vs Split | +0.987623 | [+0.96153, +1.01373] | [+0.94525, +1.03000] | [+0.50715, +1.35252] | 16 |
| Graph vs Xor | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 |
| Graph vs Sub | +1.031331 | [+1.00523, +1.05744] | [+0.98896, +1.07372] | [+0.83072, +1.17291] | 16 |
| Graph vs Add | +3.920183 | [+3.89385, +3.94654] | [+3.87758, +3.96281] | [+3.09318, +4.44666] | 16 |
| Graph vs Memory0 | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 |
| Graph vs Memory1 | +3.923480 | [+3.89714, +3.94984] | [+3.88088, +3.96610] | [+3.15006, +4.45365] | 16 |
| Graph vs Memory2 | +0.920226 | [+0.89413, +0.94633] | [+0.87786, +0.96260] | [+0.73153, +1.04236] | 16 |
| Graph vs Memory3 | +4.029095 | [+4.00275, +4.05546] | [+3.98648, +4.07173] | [+3.22230, +4.57422] | 16 |
| Graph vs Memory4 | +0.978866 | [+0.95277, +1.00497] | [+0.93650, +1.02125] | [+0.78260, +1.11334] | 16 |
| Graph vs Memory5 | +3.935805 | [+3.90947, +3.96216] | [+3.89320, +3.97843] | [+3.12404, +4.46403] | 16 |
| Graph vs Memory6 | +0.120612 | [+0.09456, +0.14667] | [+0.07830, +0.16293] | [-0.12645, +0.23430] | 16 |
| Graph vs Memory7 | +3.840698 | [+3.81437, +3.86705] | [+3.79810, +3.88331] | [+3.01013, +4.35697] | 16 |
| Graph vs Memory8 | +3.840698 | [+3.81437, +3.86705] | [+3.79810, +3.88331] | [+3.01013, +4.35697] | 16 |
| Graph vs Memory9 | +0.120612 | [+0.09456, +0.14667] | [+0.07830, +0.16293] | [-0.12645, +0.23430] | 16 |
| Graph vs Memory10 | +3.935805 | [+3.90947, +3.96216] | [+3.89320, +3.97843] | [+3.12404, +4.46403] | 16 |
| Graph vs Memory11 | +0.978866 | [+0.95277, +1.00497] | [+0.93650, +1.02125] | [+0.78260, +1.11334] | 16 |
| Graph vs Memory12 | +4.029095 | [+4.00275, +4.05546] | [+3.98648, +4.07173] | [+3.22230, +4.57422] | 16 |
| Graph vs Memory13 | +0.920226 | [+0.89413, +0.94633] | [+0.87786, +0.96260] | [+0.73153, +1.04236] | 16 |
| Graph vs Memory14 | +3.923480 | [+3.89714, +3.94984] | [+3.88088, +3.96610] | [+3.15006, +4.45365] | 16 |
| Graph vs Memory15 | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 |
| Graph vs Small private | -0.025838 | [-0.05188, +0.00021] | [-0.06814, +0.01647] | [-0.14381, +0.06466] | 6 |
| Graph vs Small | -0.045617 | [-0.07230, -0.01892] | [-0.08896, -0.00226] | [-0.16732, +0.04610] | 6 |
| Graph vs Uniform | +1.122636 | [+1.09653, +1.14875] | [+1.08026, +1.16503] | [+0.82022, +1.29737] | 16 |
| Graph vs Private | -0.080359 | [-0.10640, -0.05431] | [-0.12266, -0.03806] | [-0.19551, -0.00202] | 0 |
| Graph vs Adapt | -0.099540 | [-0.12737, -0.07170] | [-0.14474, -0.05433] | [-0.21538, -0.01694] | 0 |
| Graph vs Marginal | +1.292291 | [+1.26618, +1.31842] | [+1.24990, +1.33469] | [+0.92006, +1.46483] | 16 |
| Graph vs Winner | +0.272039 | [+0.24598, +0.29811] | [+0.22972, +0.31437] | [+0.15887, +0.37541] | 16 |
| Graph vs Runner | +0.838576 | [+0.81249, +0.86467] | [+0.79622, +0.88095] | [+0.75964, +0.96022] | 16 |
| Graph vs Nearest | +0.000255 | [-0.02579, +0.02631] | [-0.04205, +0.04256] | [-0.10638, +0.09736] | 6 |
| Graph vs Half | +0.171020 | [+0.14497, +0.19708] | [+0.12871, +0.21334] | [+0.09915, +0.22024] | 16 |
| Graph vs Matching | +1.303137 | [+1.27702, +1.32926] | [+1.26074, +1.34554] | [+0.87180, +1.48538] | 16 |
| Graph vs Positive | +0.390801 | [+0.36474, +0.41687] | [+0.34847, +0.43314] | [+0.24919, +0.49884] | 16 |
| Graph vs Online | -0.000310 | [-0.02636, +0.02574] | [-0.04261, +0.04200] | [-0.02149, +0.02125] | 6 |
| Graph vs Shuffle graph | +0.547570 | [+0.42795, +0.66721] | [+0.46974, +0.62542] | [+0.41800, +0.61472] | 16 |
| Graph vs Local graph | -0.112172 | [-0.13821, -0.08612] | [-0.15447, -0.06987] | [-0.13717, -0.06216] | 0 |
| Graph vs Random graph | +1.193929 | [+1.17082, +1.21705] | [+1.15641, +1.23145] | [+0.91594, +1.34730] | 16 |

## Work and restart checks

Historical fitting, support, search, query evaluation, history and exclusion diagnostics and the native restart used **306.12 CPU seconds** and **105.06 elapsed seconds**. A mixture term is one member forecast entering a weighted output. The timing covers the run as a whole.

* The sandbox ran 864 native visits. The judge compared 460,800 complete packets across two schedules. Seed 16 resumed after support byte 81 and matched all 952 remaining packets and the synchronized state. Native work totaled 44,369,664 neuron steps including 132,864 restart steps.
* Across 72 historical segments and 18 private fragments the judge evaluated and updated 84,407,184 valid edges. Vectorization processed 112,640,256 slots including discarded padding. The valid ticks produced 3,280,896 marginal forecasts and 16,404,480 action forecasts per layout.
* Historical and private online updates priced 11,796,480 and 4,608,000 action predictions. The run records 468 graph fits and 216 permutations. Constructing the history summary repeats 36 table fits. Offline audits also repeat calculations.
* The two retrospective searches priced 6,451,200 choices, minimizing over 27,648 cells across widths. The independent cell check priced 4,608,000 proposals and the two winning paths required 57,600 predictions for verification.
* The private and fitted graph comparisons used 7,372,800 and 58,982,400 mixture terms. Growing histories used 1,843,200 terms and 57,600 final prices. Width exclusions used 29,030,400 terms and 1,036,800 final prices. The judge also priced 19,353,600 external outputs on paired support and query fragments.
* Recurrence controls used 235,929,600 width predictions yielding 7,372,800 rule forecasts. They used 15,206,400 private and 125,337,600 fitted mixture terms, with 288 prior fits using [archived historical prices](../../carry/results/RESULTS.md). Their original training cost is separate.
* Position controls generated 6,451,200 forecasts. The ranked lag control generated 7,372,800 lag forecasts, reindexed 46,006,272 earlier entries and used 115,200 suffix predictions.
* One stored graph rule occupies 48 bytes. The training totals, width grid, cell prices and optimal indices occupy 1,419,336 bytes before compression. A 1,600-tick graph bank with both layouts, cell IDs, two controls and two parent ranks uses 3,072,000 bytes of int32 outputs before temporary arrays and other state.
* The exploratory gate charges raw pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. It waives additional support, search, fitting, storage and evaluation costs. The repeated home comparison cannot establish matched-compute superiority, retention or unseen transfer.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
