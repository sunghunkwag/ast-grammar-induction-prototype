# Conditional questions about earlier bits

The [gate](../SCREEN.md) compares the best fixed set with the best conditional tree, both with free fallback to the seven original options. All later support comparisons use only feasible choices. Lower raw cost and higher savings are better.

**Opportunity was 0.270370%** with a paired seed interval of [+0.25100, +0.28968] and panel interval of [+0.24867, +0.29202] percent. Hindsight saved 2586.889 bits against 956796.993 charged bits on 68 of 144 queries. Removing fallback gave 0.975078% on the same denominator.

## How much of the tree did recipients use?

A unique program counts a distinct ordered tree encoded by the internal lag indices. Columns count distinct programs across 144 queries, distinct forecasts summed over homes after deduplicating seeds, and means per visit. The largest leaf reports a mean number of ticks. Query losses use 200 bytes. The last two rows use hindsight.

| Rule | Programs | Forecasts | Internal nodes | Occupied leaves | Largest leaf | Bits per byte |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| root | 1 | 9 | 0.000 | 1.000 | 1600.00 | 7.479125 |
| one | 1 | 9 | 1.000 | 2.000 | 986.00 | 7.255776 |
| two | 1 | 9 | 3.000 | 4.000 | 669.78 | 7.162308 |
| three | 1 | 9 | 7.000 | 8.000 | 474.11 | 7.047365 |
| four | 1 | 9 | 15.000 | 16.000 | 347.78 | 6.895025 |
| support_set | 9 | 9 | 12.556 | 13.444 | 428.33 | 5.799974 |
| support_greedy | 9 | 9 | 11.222 | 12.111 | 509.33 | 5.826914 |
| support_tree | 9 | 9 | 14.778 | 15.778 | 377.67 | 5.760605 |
| foreign_set | 5 | 13 | 15.000 | 15.778 | 358.58 | 6.120104 |
| foreign_greedy | 69 | 72 | 14.528 | 15.333 | 361.54 | 6.233151 |
| adapt | 55 | 72 | 14.764 | 15.542 | 360.60 | 6.261868 |
| shuffle | 110 | 144 | 14.764 | 15.486 | 312.60 | 6.881230 |
| local | 9 | 9 | 13.000 | 13.667 | 435.67 | 5.666071 |
| best_set | 9 | 9 | 11.889 | 12.778 | 501.67 | 5.757714 |
| best_tree | 9 | 9 | 14.222 | 15.222 | 378.33 | 5.433772 |

## Adding donor segments

Rounds share destination observations and initial private state. Each round adds two historical segments per source. The mean gives each cumulative prefix equal weight. Changed trees count destinations with a changed program relative to the prior round. Changed ticks count distinct wire predictions from that transition out of 14,400 paired ticks. The omission range drops each destination once.

| Method | 25 bytes | 100 bytes | 200 bytes | Mean | Changed trees | Changed ticks | Savings | Omission range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Round 1 | 6.617545 | 6.400615 | 6.215951 | 6.411370 | — | — | — | — |
| Round 2 | 6.665709 | 6.376123 | 6.184160 | 6.408664 | 5 | 1942 | +0.002706 | [-0.070537, +0.058087] |
| Round 3 | 6.680406 | 6.382292 | 6.184198 | 6.415632 | 8 | 2231 | -0.006968 | [-0.018559, +0.003569] |
| Round 4 | 6.679697 | 6.373038 | 6.179439 | 6.410725 | 5 | 1221 | +0.004907 | [-0.002572, +0.008300] |
| Support tree | 6.358581 | 5.981497 | 5.760605 | 6.033561 | — | — | — | — |
| Historical local | 6.248816 | 5.885160 | 5.666071 | 5.933349 | — | — | — | — |
| Hindsight set | 6.283877 | 5.959519 | 5.757714 | 6.000370 | — | — | — | — |
| Hindsight tree | 5.999401 | 5.693161 | 5.433772 | 5.708778 | — | — | — | — |

## Destination sensitivity

Opportunity and the support-selected Full vs Base comparison use charged percentages. Rounds and controls give mean prefix loss in raw bits per byte.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Support | Local | Best set | Best tree |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000 | +0.00000 | 7.67246 | 7.69263 | 7.69263 | 7.69263 | 7.80860 | 7.69268 | 7.47668 | 7.35265 |
| ECG | 1.06106 | +0.00000 | 5.47454 | 5.91489 | 6.00615 | 6.00615 | 3.94449 | 3.96544 | 4.14477 | 3.68927 |
| EEG | 0.51419 | +0.00000 | 5.96084 | 5.96084 | 5.97605 | 5.91132 | 5.86836 | 5.84564 | 5.94510 | 5.55861 |
| Weather | 0.01173 | +0.00000 | 4.94684 | 4.98023 | 4.94684 | 4.94684 | 4.76815 | 4.88465 | 4.80128 | 4.52004 |
| Microscopy | 0.54310 | +0.00000 | 3.95762 | 3.36896 | 3.45699 | 3.45699 | 2.65853 | 2.69166 | 2.83596 | 2.66768 |
| Astronomy | 0.00148 | +0.00000 | 6.67026 | 6.67026 | 6.68676 | 6.68368 | 6.38860 | 6.42977 | 6.51755 | 6.01511 |
| Seismogram | 0.35097 | +0.00000 | 8.34382 | 8.34382 | 8.33692 | 8.34382 | 8.42408 | 8.22638 | 8.09436 | 8.19159 |
| Satellite | 0.00243 | +0.00000 | 6.71489 | 6.71489 | 6.69266 | 6.71489 | 6.76782 | 6.59103 | 6.71478 | 6.37258 |
| Multilingual | 0.00000 | +0.00000 | 7.96107 | 8.03146 | 7.94569 | 7.94021 | 7.67342 | 7.07290 | 7.47284 | 7.01147 |

## Support-selected forecasts

Each row gives cumulative query loss in raw bits per byte. Lower is better. The 200-byte support determines each menu choice. Base includes native and suffix paths and three support fits. Full adds Adapt, the exact foreign tree. Null adds its lag permutation instead. The support fits can win in-sample on support itself. Restricted menus exclude all three of them.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.381854 | 5.956009 | 5.698212 |
| Delayed | 6.272139 | 5.797754 | 5.528699 |
| Transfer | 6.382977 | 5.983545 | 5.799519 |
| Cold | 6.898281 | 6.625519 | 6.331144 |
| Fresh0 | 6.873091 | 6.396844 | 5.999281 |
| Fresh14 | 6.718697 | 6.224516 | 5.823180 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Root | 7.563517 | 7.539474 | 7.479125 |
| One | 7.347382 | 7.320540 | 7.255776 |
| Two | 7.341773 | 7.295030 | 7.162308 |
| Three | 7.254035 | 7.219464 | 7.047365 |
| Four | 7.186691 | 7.088243 | 6.895025 |
| Support set | 6.364163 | 6.019149 | 5.799974 |
| Support greedy | 6.412229 | 5.998709 | 5.826914 |
| Support tree | 6.358581 | 5.981497 | 5.760605 |
| Foreign set | 6.677946 | 6.332973 | 6.120104 |
| Foreign greedy | 6.815259 | 6.400542 | 6.233151 |
| Adapt | 6.748933 | 6.460632 | 6.261868 |
| Shuffle | 7.320690 | 7.066457 | 6.881230 |
| Local | 6.248816 | 5.885160 | 5.666071 |
| Native | 6.274829 | 5.798983 | 5.528729 |
| Suffix | 7.034188 | 7.026939 | 6.861788 |
| Support | 6.358581 | 5.981497 | 5.760605 |
| Base | 6.150316 | 5.756244 | 5.486623 |
| Full | 6.150316 | 5.756244 | 5.486623 |
| Null | 6.150316 | 5.756244 | 5.486623 |
| Restricted base | 6.274829 | 5.798983 | 5.528729 |
| Restricted full | 6.270651 | 5.796852 | 5.531039 |
| Restricted null | 6.274829 | 5.798983 | 5.528729 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted base | -0.006952 | [-0.03618, +0.02227] | [-0.04023, +0.02632] | [-0.01680, +0.00909] | 1 | 3 |
| Restricted full vs Restricted null | -0.006952 | [-0.03618, +0.02227] | [-0.04023, +0.02632] | [-0.01680, +0.00909] | 1 | 3 |
| Base vs Restricted base | +0.126742 | [+0.07554, +0.17783] | [+0.07320, +0.18017] | [-0.23162, +0.25941] | 15 | 77 |
| Base vs Native | +0.126742 | [+0.07554, +0.17783] | [+0.07320, +0.18017] | [-0.23162, +0.25941] | 15 | 77 |
| Full vs Native | +0.126742 | [+0.07554, +0.17783] | [+0.07320, +0.18017] | [-0.23162, +0.25941] | 15 | 77 |
| Full vs Pool | +0.636892 | [+0.56863, +0.70510] | [+0.55744, +0.71629] | [+0.29967, +0.78613] | 16 | 144 |
| Full vs Delayed | +0.126652 | [+0.07496, +0.17822] | [+0.07147, +0.18172] | [-0.23172, +0.25931] | 15 | 80 |
| Adapt vs Support set | -1.390319 | [-1.51311, -1.26777] | [-1.58965, -1.19122] | [-1.55666, -0.86244] | 0 | 144 |
| Adapt vs Support greedy | -1.309231 | [-1.43200, -1.18670] | [-1.50853, -1.11017] | [-1.48025, -0.73616] | 0 | 144 |
| Adapt vs Support tree | -1.508822 | [-1.63165, -1.38624] | [-1.70821, -1.30967] | [-1.70573, -0.96886] | 0 | 144 |
| Adapt vs Foreign set | -0.426714 | [-0.57486, -0.27841] | [-0.66735, -0.18591] | [-0.48727, -0.17089] | 2 | 144 |
| Adapt vs Foreign greedy | -0.086438 | [-0.16734, -0.00559] | [-0.21781, +0.04488] | [-0.18937, +0.16963] | 6 | 144 |
| Adapt vs Shuffle | +1.864307 | [+1.43802, +2.29011] | [+1.39565, +2.33248] | [+1.31230, +2.12558] | 16 | 144 |
| Adapt vs Local | -1.793374 | [-1.91628, -1.67070] | [-1.99290, -1.59409] | [-2.00666, -1.23344] | 0 | 144 |
| Adapt vs Suffix | +1.805784 | [+1.68393, +1.92741] | [+1.60797, +2.00337] | [+0.86013, +2.20550] | 16 | 144 |
| Adapt vs Four | +1.905830 | [+1.78400, +2.02743] | [+1.70806, +2.10337] | [+0.97186, +2.31838] | 16 | 144 |
| Adapt vs Native | -2.206780 | [-2.37787, -2.03622] | [-2.46089, -1.95320] | [-2.41843, -1.80988] | 0 | 144 |
| Foreign greedy vs Foreign set | -0.340276 | [-0.46682, -0.21352] | [-0.54584, -0.13450] | [-0.53221, -0.11673] | 2 | 144 |
| Support greedy vs Support set | -0.081088 | [-0.08114, -0.08104] | [-0.08114, -0.08103] | [-0.17543, +0.07959] | 0 | 128 |
| Support tree vs Support set | +0.118503 | [+0.11843, +0.11857] | [+0.11842, +0.11859] | [+0.01777, +0.18755] | 16 | 144 |
| Support tree vs Support greedy | +0.199590 | [+0.19947, +0.19971] | [+0.19945, +0.19973] | [+0.07451, +0.27956] | 16 | 144 |
| Foreign set vs Support set | -0.963605 | [-1.15872, -0.76889] | [-1.28034, -0.64727] | [-1.08359, -0.49987] | 0 | 128 |
| Foreign greedy vs Support greedy | -1.222793 | [-1.31805, -1.12772] | [-1.37743, -1.06835] | [-1.35011, -0.90579] | 0 | 144 |
| One vs Root | +0.672292 | [+0.67189, +0.67269] | [+0.67183, +0.67276] | [+0.17627, +0.76714] | 16 | 144 |
| Two vs One | +0.281342 | [+0.28118, +0.28151] | [+0.28115, +0.28154] | [+0.19920, +0.32400] | 16 | 144 |
| Three vs Two | +0.345982 | [+0.34578, +0.34619] | [+0.34574, +0.34622] | [+0.21725, +0.41685] | 16 | 144 |
| Four vs Three | +0.458551 | [+0.45828, +0.45882] | [+0.45823, +0.45887] | [+0.29375, +0.56191] | 16 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted base | +0.012963 | [-0.00655, +0.03243] | [-0.00789, +0.03377] | [+0.00000, +0.01471] | 2 |
| Restricted full vs Restricted null | +0.012951 | [-0.00656, +0.03242] | [-0.00791, +0.03376] | [+0.00000, +0.01470] | 2 |
| Base vs Restricted base | +0.395481 | [+0.35735, +0.43350] | [+0.35672, +0.43414] | [+0.06852, +0.44879] | 16 |
| Base vs Native | +0.395481 | [+0.35735, +0.43350] | [+0.35672, +0.43414] | [+0.06852, +0.44879] | 16 |
| Full vs Native | +0.395481 | [+0.35735, +0.43350] | [+0.35672, +0.43414] | [+0.06852, +0.44879] | 16 |
| Full vs Pool | +0.907520 | [+0.87366, +0.94134] | [+0.86434, +0.95066] | [+0.60192, +1.01976] | 16 |
| Full vs Delayed | +0.397280 | [+0.35878, +0.43568] | [+0.35852, +0.43593] | [+0.07053, +0.45052] | 16 |
| Adapt vs Support set | -1.390319 | [-1.51311, -1.26777] | [-1.58965, -1.19122] | [-1.55666, -0.86244] | 0 |
| Adapt vs Support greedy | -1.309231 | [-1.43200, -1.18670] | [-1.50853, -1.11017] | [-1.48025, -0.73616] | 0 |
| Adapt vs Support tree | -1.508822 | [-1.63165, -1.38624] | [-1.70821, -1.30967] | [-1.70573, -0.96886] | 0 |
| Adapt vs Foreign set | -0.426714 | [-0.57486, -0.27841] | [-0.66735, -0.18591] | [-0.48727, -0.17089] | 2 |
| Adapt vs Foreign greedy | -0.086438 | [-0.16734, -0.00559] | [-0.21781, +0.04488] | [-0.18937, +0.16963] | 6 |
| Adapt vs Shuffle | +1.864307 | [+1.43802, +2.29011] | [+1.39565, +2.33248] | [+1.31230, +2.12558] | 16 |
| Adapt vs Local | -1.793374 | [-1.91628, -1.67070] | [-1.99290, -1.59409] | [-2.00666, -1.23344] | 0 |
| Adapt vs Suffix | +1.793295 | [+1.67143, +1.91492] | [+1.59547, +1.99089] | [+0.84618, +2.19140] | 16 |
| Adapt vs Four | +1.905830 | [+1.78400, +2.02743] | [+1.70806, +2.10337] | [+0.97186, +2.31838] | 16 |
| Adapt vs Native | -2.208668 | [-2.38023, -2.03764] | [-2.46374, -1.95413] | [-2.41895, -1.81200] | 0 |
| Foreign greedy vs Foreign set | -0.340276 | [-0.46682, -0.21352] | [-0.54584, -0.13450] | [-0.53221, -0.11673] | 2 |
| Support greedy vs Support set | -0.081088 | [-0.08114, -0.08104] | [-0.08114, -0.08103] | [-0.17543, +0.07959] | 0 |
| Support tree vs Support set | +0.118503 | [+0.11843, +0.11857] | [+0.11842, +0.11859] | [+0.01777, +0.18755] | 16 |
| Support tree vs Support greedy | +0.199590 | [+0.19947, +0.19971] | [+0.19945, +0.19973] | [+0.07451, +0.27956] | 16 |
| Foreign set vs Support set | -0.963605 | [-1.15872, -0.76889] | [-1.28034, -0.64727] | [-1.08359, -0.49987] | 0 |
| Foreign greedy vs Support greedy | -1.222793 | [-1.31805, -1.12772] | [-1.37743, -1.06835] | [-1.35011, -0.90579] | 0 |
| One vs Root | +0.672292 | [+0.67189, +0.67269] | [+0.67183, +0.67276] | [+0.17627, +0.76714] | 16 |
| Two vs One | +0.281342 | [+0.28118, +0.28151] | [+0.28115, +0.28154] | [+0.19920, +0.32400] | 16 |
| Three vs Two | +0.345982 | [+0.34578, +0.34619] | [+0.34574, +0.34622] | [+0.21725, +0.41685] | 16 |
| Four vs Three | +0.458551 | [+0.45828, +0.45882] | [+0.45823, +0.45887] | [+0.29375, +0.56191] | 16 |

[Study](../README.md) · [Summary](summary.json) · [Evidence](paths.npz)
