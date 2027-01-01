# Transferring a distribution over transition programs

**Hindsight saved 0.000485%** of 954884.24 charged bits. The paired seed interval was [-0.00055, +0.00152] and the paired panel interval [-0.00066, +0.00163] percent. Dropping each home once gave [+0.000000, +0.000549] percent. The expanded class improved 1 of 144 queries for a total of 4.632 bits.

The [registered search](../SCREEN.md) **missed the 2% implementation threshold**. Its retrospective expansion adds the three hindsight fits and the three ordinary foreign fits. The forward comparisons exclude all hindsight fits.

Support selected the foreign addition in 0 of 144 visits with native options and 0 of 144 without them. The foreign prior used 6.33916 bits per byte at 200 bytes. The private refit used 6.50834, the historical local prior 6.26540, and the simple frequency of ones 6.17257. Each method here chose its own depth on earlier support. The [disjoint windows](WINDOWS.md) compare methods at a common depth.

## How much could better fitting recover?

**The numerical upper estimate is 0.002462% of the original charge.** It allows each query to use its own best depth and any fixed distribution over the 513 programs. All keys in that query start with the same distribution. The comparison retains free fallback to Base.

These are averages over the nine queries at each depth, in bits per 200 bytes. Each distinct key costs one neutral first prediction. The unrounded loss includes those first visits. The optimization slack bounds further savings against the unrounded fit. Subtracting that slack and the favorable rounding allowance gives the estimated cost floor.

| Depth | First visits | Unrounded loss | Mean slack | Largest slack | Rounding allowance | Mean floor |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 4.00 | 1432.38412 | 0.000062 | 0.000095 | 0.140884 | 1432.24318 |
| 5 | 31.89 | 1285.10728 | 0.123425 | 0.210262 | 0.140884 | 1284.84297 |
| 8 | 195.78 | 1235.56634 | 2.097590 | 6.734827 | 0.140884 | 1233.32787 |

The judge checked the product of the sequential probabilities against the likelihood of each complete fragment. For the concave log likelihood, the maximum gradient component minus the number of eligible keys gives a tangent bound in nats. The judge converts this to bits and allows half a wire unit of favorable rounding at every tick. The diagnostic uses floating-point arithmetic. Its scope excludes switching depths, key-specific starting priors and refits within the query. Only the registered search determines eligibility.

## Reading the controls

Beta estimates the frequency of ones within a key. Change estimates its frequency of transitions. Uniform starts with equal program weights. Private refits the prior using only disclosed data every 400 ticks, then conditions on the earlier transitions at each key. It reuses that prefix for fitting and conditioning.

Adapt uses the prior learned from the other eight homes. Shuffle permutes rule identities within noise levels. Local trains on 1,024 historical bytes from the destination. Frozen skips posterior updates. Reduced fits five order-independent alternatives. The first visit to each key has no transition.

The 4,896 forward-eligible query trajectories included 0 duplicates within a visit. Including hindsight and both phases, 16 of 10,656 trajectories repeated another forecast in that visit. The same foreign panels occur in seeds eight apart.

## Depth held fixed for the history comparison

The first round chooses a suffix depth for each home using only the preceding support. The four rounds and their four controls retain that depth. Each round adds two earlier segments from each other home. Prior movement is the mean sum of absolute changes in weights per destination. Forecast changes count differing wire codes across 14,400 query ticks. Increasing historical work and repeated destinations limit this comparison.

Speech 2, ECG 8, EEG 5, Weather 5, Microscopy 8, Astronomy 8, Seismogram 2, Satellite 8, Multilingual 8.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Prior movement | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 7.142843 | 6.612370 | 6.335080 | 6.696764 | — | — | — | — |
| R2 | 7.151162 | 6.610864 | 6.334385 | 6.698804 | 0.238856 | 10986 | -0.002039 | [-0.004093, +0.000256] |
| R3 | 7.144581 | 6.609799 | 6.332730 | 6.695703 | 0.134291 | 10393 | +0.003100 | [+0.001058, +0.004297] |
| R4 | 7.143706 | 6.608637 | 6.331837 | 6.694727 | 0.092506 | 10551 | +0.000977 | [+0.000616, +0.001581] |
| Beta | 7.183285 | 6.498773 | 6.210768 | 6.630942 | — | — | — | — |
| Change | 7.630911 | 7.130554 | 6.774092 | 7.178519 | — | — | — | — |
| Uniform | 7.425225 | 6.958297 | 6.624814 | 7.002778 | — | — | — | — |
| Private | 7.425225 | 6.900793 | 6.502401 | 6.942806 | — | — | — | — |

The mean prefix cost increased in round two, then decreased in rounds three and four. The final saving was smaller than the preceding one. These changes fail the sustained improvement pattern.

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Beta | Change | Uniform | Private |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000 | +0.00000 | 7.93112 | 7.95153 | 7.93209 | 7.93594 | 8.06251 | 8.20260 | 8.20082 | 8.22548 |
| ECG | 0.00000 | +0.00000 | 6.32629 | 6.33237 | 6.32913 | 6.32527 | 6.41816 | 6.68144 | 6.72702 | 6.63086 |
| EEG | 0.00000 | +0.00000 | 6.58887 | 6.58427 | 6.59075 | 6.58822 | 6.56317 | 7.68128 | 6.83754 | 6.86480 |
| Weather | 0.00000 | +0.00000 | 5.71533 | 5.71751 | 5.71297 | 5.71077 | 5.68820 | 7.03909 | 6.02792 | 5.98951 |
| Microscopy | 0.00000 | +0.00000 | 4.94441 | 4.95838 | 4.95779 | 4.95516 | 4.36235 | 5.15949 | 5.47498 | 5.30589 |
| Astronomy | 0.00000 | +0.00000 | 7.09428 | 7.07989 | 7.07926 | 7.07726 | 6.93676 | 7.48576 | 7.37900 | 7.22944 |
| Seismogram | 0.00408 | +0.00000 | 8.07149 | 8.06901 | 8.07097 | 8.07434 | 8.10654 | 8.22307 | 8.39834 | 8.40350 |
| Satellite | 0.00000 | +0.00000 | 7.22779 | 7.22508 | 7.22094 | 7.21851 | 7.24783 | 7.43176 | 7.34840 | 7.28608 |
| Multilingual | 0.00000 | +0.00000 | 6.37129 | 6.37118 | 6.36743 | 6.36707 | 6.29297 | 6.70218 | 6.63099 | 6.54971 |

## Support-selected forecasts

Each row gives cumulative query loss in raw bits per byte. Lower is better. Choose on all 200 support bytes and retain the index at every prefix. Base includes the seven original options plus Beta, Change, Uniform and Private. Full adds Adapt. Null adds Shuffle. Restricted versions remove the six native forecasts and retain a neutral half.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.739455 | 5.894405 | 5.631797 |
| Delayed | 6.636844 | 5.713026 | 5.445757 |
| Transfer | 6.692788 | 5.903718 | 5.706897 |
| Cold | 7.218722 | 6.607498 | 6.326507 |
| Fresh0 | 7.159077 | 6.333840 | 5.941980 |
| Fresh14 | 7.063005 | 6.141279 | 5.755616 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Native | 6.640593 | 5.719168 | 5.448100 |
| Beta | 7.286549 | 6.480702 | 6.172570 |
| Change | 7.620315 | 6.955467 | 6.606494 |
| Uniform | 7.494505 | 6.971161 | 6.637864 |
| Private | 7.494505 | 6.903796 | 6.508343 |
| Adapt | 7.153181 | 6.616366 | 6.339164 |
| Shuffle | 7.421185 | 6.912491 | 6.591933 |
| Local | 7.024592 | 6.545383 | 6.265397 |
| Frozen | 7.475103 | 7.110363 | 6.958123 |
| Reduced | 7.345552 | 6.762184 | 6.496857 |
| Base | 6.636944 | 5.717200 | 5.442677 |
| Full | 6.636944 | 5.717200 | 5.442677 |
| Null | 6.636944 | 5.717200 | 5.442677 |
| Restricted base | 7.270367 | 6.534962 | 6.165905 |
| Restricted full | 7.270367 | 6.534962 | 6.165905 |
| Restricted null | 7.270367 | 6.534962 | 6.165905 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Base vs Native | +0.016359 | [-0.00106, +0.03379] | [-0.00076, +0.03350] | [+0.00212, +0.01856] | 4 | 4 |
| Full vs Pool | +0.570400 | [+0.50420, +0.63669] | [+0.49962, +0.64128] | [+0.51643, +0.63632] | 16 | 144 |
| Full vs Delayed | +0.009292 | [-0.01104, +0.02963] | [-0.01342, +0.03201] | [+0.00192, +0.01075] | 6 | 12 |
| Adapt vs Native | -2.687513 | [-2.79390, -2.58153] | [-2.80158, -2.57385] | [-3.02593, -2.32383] | 0 | 144 |
| Change vs Beta | -1.308747 | [-1.30964, -1.30786] | [-1.30967, -1.30783] | [-1.47648, -1.14064] | 0 | 144 |
| Uniform vs Beta | -1.403361 | [-1.40432, -1.40241] | [-1.40435, -1.40238] | [-1.53781, -1.19821] | 0 | 144 |
| Uniform vs Change | -0.094614 | [-0.09468, -0.09455] | [-0.09468, -0.09455] | [-0.22805, -0.01204] | 0 | 144 |
| Private vs Uniform | +0.390644 | [+0.39038, +0.39091] | [+0.39037, +0.39092] | [+0.32739, +0.44903] | 16 | 144 |
| Private vs Change | +0.296030 | [+0.29583, +0.29623] | [+0.29582, +0.29624] | [+0.18408, +0.37717] | 16 | 144 |
| Reduced vs Change | +0.330674 | [+0.31568, +0.34566] | [+0.30633, +0.35501] | [+0.25654, +0.39397] | 16 | 144 |
| Adapt vs Beta | -0.502460 | [-0.52196, -0.48298] | [-0.53411, -0.47082] | [-0.65118, -0.34308] | 0 | 144 |
| Adapt vs Change | +0.806287 | [+0.78691, +0.82565] | [+0.77483, +0.83773] | [+0.68855, +0.89791] | 16 | 144 |
| Adapt vs Uniform | +0.900901 | [+0.88153, +0.92026] | [+0.86946, +0.93233] | [+0.85512, +0.96319] | 16 | 144 |
| Adapt vs Private | +0.510257 | [+0.49086, +0.52964] | [+0.47876, +0.54174] | [+0.46609, +0.52773] | 16 | 144 |
| Adapt vs Shuffle | +0.762370 | [+0.69032, +0.83445] | [+0.69716, +0.82761] | [+0.68790, +0.86518] | 16 | 144 |
| Adapt vs Local | -0.222486 | [-0.24195, -0.20303] | [-0.25409, -0.19089] | [-0.24404, -0.15592] | 0 | 144 |
| Adapt vs Frozen | +1.866825 | [+1.78277, +1.95097] | [+1.73031, +2.00344] | [+1.59858, +2.15602] | 16 | 144 |
| Adapt vs Reduced | +0.475613 | [+0.46401, +0.48721] | [+0.45677, +0.49445] | [+0.29458, +0.55289] | 16 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted base | +0.059237 | [+0.05456, +0.06391] | [+0.05165, +0.06682] | [+0.00000, +0.06722] | 16 |
| Restricted full vs Restricted null | +0.059237 | [+0.05456, +0.06391] | [+0.05165, +0.06682] | [+0.00000, +0.06722] | 16 |
| Base vs Native | +0.075814 | [+0.06345, +0.08816] | [+0.06121, +0.09040] | [+0.00212, +0.08604] | 16 |
| Full vs Pool | +0.640561 | [+0.58608, +0.69511] | [+0.57497, +0.70622] | [+0.56917, +0.71526] | 16 |
| Full vs Delayed | +0.079453 | [+0.06482, +0.09406] | [+0.06369, +0.09519] | [+0.00260, +0.08997] | 16 |
| Adapt vs Native | -2.698219 | [-2.80441, -2.59244] | [-2.81327, -2.58357] | [-3.02661, -2.33582] | 0 |
| Change vs Beta | -1.341727 | [-1.34264, -1.34082] | [-1.34267, -1.34079] | [-1.51340, -1.17762] | 0 |
| Uniform vs Beta | -1.398184 | [-1.39914, -1.39723] | [-1.39917, -1.39720] | [-1.53194, -1.19242] | 0 |
| Uniform vs Change | -0.056457 | [-0.05650, -0.05642] | [-0.05650, -0.05642] | [-0.18526, +0.03062] | 0 |
| Private vs Uniform | +0.369206 | [+0.36896, +0.36946] | [+0.36895, +0.36947] | [+0.30342, +0.42475] | 16 |
| Private vs Change | +0.312749 | [+0.31254, +0.31296] | [+0.31253, +0.31297] | [+0.20283, +0.39610] | 16 |
| Reduced vs Change | +0.329470 | [+0.31448, +0.34446] | [+0.30513, +0.35381] | [+0.25518, +0.39262] | 16 |
| Adapt vs Beta | -0.536644 | [-0.55614, -0.51716] | [-0.56830, -0.50500] | [-0.68945, -0.38130] | 0 |
| Adapt vs Change | +0.805083 | [+0.78571, +0.82445] | [+0.77363, +0.83653] | [+0.68720, +0.89654] | 16 |
| Adapt vs Uniform | +0.861539 | [+0.84217, +0.88090] | [+0.83009, +0.89297] | [+0.81111, +0.91852] | 16 |
| Adapt vs Private | +0.492333 | [+0.47293, +0.51172] | [+0.46083, +0.52382] | [+0.46609, +0.50769] | 16 |
| Adapt vs Shuffle | +0.754527 | [+0.68424, +0.82483] | [+0.68787, +0.82120] | [+0.67913, +0.85627] | 16 |
| Adapt vs Local | -0.230881 | [-0.25035, -0.21143] | [-0.26249, -0.19928] | [-0.25305, -0.16531] | 0 |
| Adapt vs Frozen | +1.846214 | [+1.76155, +1.93096] | [+1.70871, +1.98380] | [+1.57554, +2.14192] | 16 |
| Adapt vs Reduced | +0.475613 | [+0.46401, +0.48721] | [+0.45677, +0.49445] | [+0.29458, +0.55289] | 16 |

## Fitting and evaluation work

Each row in a fit represents a key with at least one transition in an independent fragment. Repeated uses of a key in different fits count again. An expectation-maximization step uses two matrix-vector products over the likelihood table. The final column counts one cell per row, program and iteration. It measures the size of these updates, without counting every arithmetic instruction.

| Prior | Programs | Fits | Key rows | Iterations | Row × program × iteration |
| --- | ---: | ---: | ---: | ---: | ---: |
| Foreign | 513 | 216 | 97,008 | 3,456 | 796,241,664 |
| Reduced | 5 | 216 | 97,008 | 3,456 | 7,760,640 |
| Local | 513 | 27 | 12,126 | 432 | 99,530,208 |
| Private | 513 | 162 | 8,057 | 2,592 | 66,131,856 |
| Hindsight | 513 | 54 | 3,608 | 6,912 | 236,915,712 |
| Growing | 513 | 108 | 242,232 | 1,728 | 1,988,240,256 |
| Total | — | 783 | 460,039 | 18,576 | 3,194,820,336 |

The screen used **281.78 CPU seconds** and **102.23 elapsed seconds**. It included 567 full fits and 216 reduced fits. The history and hindsight diagnostics are included in these totals.

* Native execution used 864 visits and compared 460,800 complete packets under two schedules. The 81-byte restart matched all 952 remaining packets and the synchronized state. Total native work was 44,369,664 neuron steps, including 132,864 restart steps.
* The judge used 72 training segments and 18 support or query fragments. At three depths and including prefix refits, it processed 437,184 bits. The two Beta controls produced 874,368 intermediate predictions. Only 172,800 were needed for the complete recipient trajectories.
* Shared generation produced 4,060,800 mixture forecasts and 345,600 additional growing-history forecasts. After reusing common predictions across seeds, the judge priced 13,824,000 external method outputs in the main comparison. A full prior uses 4,104 bytes at binary64 precision, before private state or search memory.
* For eligibility the denominator charges original pool loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. It waives extra fitting, support, evaluation and storage. The reduced and full controls have unequal costs. This home screen cannot establish a matched-compute advantage or generalization to unseen kinds.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
