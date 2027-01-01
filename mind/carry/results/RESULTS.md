# Transferring a distribution over one-bit state programs

**Hindsight saved 0.047717%** of 957694.36 charged bits. The paired seed interval was [+0.04315, +0.05229] and the paired panel interval [+0.04495, +0.05048] percent. Dropping each home once gave [+0.031358, +0.054125] percent. The expanded class improved 59 of 144 queries for a total of 456.985 bits.

Earlier support chose Adapt in 0 of 144 visits with the full reference and 0 without the native options. Adding Adapt changed 0 query paths relative to Base. The signed saving was +0.000000% of the original charge. At 200 bytes Adapt cost 5.09299 bits per byte, Private 5.09990, Small 5.11109 and XOR 5.72751.

## What did the retrospective search add?

The [registered search](../SCREEN.md) **missed the 2% threshold**. The reference takes the cheapest whole query from Base and the best fixed arithmetic or memoryless control at any width. The expansion adds the best fixed program and width, the best program with online width averaging, Adapt and Frozen. All retain free fallback. Savings were 0.276951% relative to raw pooled loss.

The following prices describe four searches without fallback. Each uses the same 200-byte fragment for choosing and pricing. None enters a support menu. The 16 seeds repeat the same nine query grids.

| Search | Candidates | Raw bits per byte |
| --- | ---: | ---: |
| XOR at one width | 32 | 5.702670 |
| Restricted rule and width | 576 | 5.080664 |
| Full rule and width | 8,192 | 5.041257 |
| Rule with width averaging | 256 | 5.066234 |

Restricting the fixed-width grid to the 18 control programs cost 0.039407 bits per byte. Dropping each home once gave [+0.029540, +0.044333]. Over the repeated queries this is 1134.932 bits or 0.118507% of the original denominator. This raw grid gap cannot determine eligibility because the reference also includes native and online methods.

## Fixed optima by home

Each cell with two numbers gives program / width. Widths range from 2 to 33. The online width mixture selects only the program retrospectively. Ties prefer the smaller program and then the smaller width. The last column shows the extra raw cost of restricting the fixed grid in bits per byte.

| Phase | Home | Control | Full | XOR width | Width mixture rule | Extra cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Support | Speech | 60 / 16 | 60 / 16 | 16 | 60 | 0.000000 |
| Support | ECG | 60 / 16 | 60 / 16 | 16 | 60 | 0.000000 |
| Support | EEG | 60 / 16 | 60 / 16 | 16 | 60 | 0.000000 |
| Support | Weather | 0 / 32 | 0 / 32 | 32 | 191 | 0.000000 |
| Support | Microscopy | 60 / 8 | 60 / 8 | 8 | 131 | 0.000000 |
| Support | Astronomy | 60 / 8 | 52 / 8 | 8 | 52 | 0.038397 |
| Support | Seismogram | 63 / 4 | 74 / 4 | 4 | 74 | 0.017733 |
| Support | Satellite | 60 / 8 | 109 / 8 | 8 | 109 | 0.081628 |
| Support | Multilingual | 0 / 24 | 21 / 4 | 24 | 21 | 0.027193 |
| Query | Speech | 60 / 16 | 190 / 16 | 16 | 190 | 0.010967 |
| Query | ECG | 60 / 16 | 190 / 16 | 16 | 190 | 0.059035 |
| Query | EEG | 60 / 16 | 60 / 16 | 16 | 60 | 0.000000 |
| Query | Weather | 60 / 32 | 60 / 32 | 32 | 60 | 0.000000 |
| Query | Microscopy | 60 / 8 | 60 / 8 | 8 | 60 | 0.000000 |
| Query | Astronomy | 60 / 8 | 158 / 8 | 8 | 158 | 0.042392 |
| Query | Seismogram | 3 / 2 | 105 / 8 | 2 | 105 | 0.026069 |
| Query | Satellite | 60 / 8 | 105 / 8 | 8 | 105 | 0.118348 |
| Query | Multilingual | 0 / 24 | 16 / 24 | 24 | 16 | 0.097855 |

Support chose widths divisible by eight on 8 of nine restricted optima, 7 of nine full optima and 8 of nine XOR optima. The full grid selected 6 distinct programs.
Query chose widths divisible by eight on 8 of nine restricted optima, 9 of nine full optima and 8 of nine XOR optima. The full grid selected 5 distinct programs.

## What the controls measure

At each bit a program transforms the observation by XOR with the preceding word's matching bit and the incoming state. It estimates a private transformed rate at that position and inverts it before predicting. Only after disclosure does it update counts and the state. The state resets at each word boundary. All regular programs average widths 2 through 33 online, starting uniformly, except in the fixed-width diagnostic searches.

XOR uses program 0. Subtraction uses program 178 and addition 232. Memory0 through Memory15 use programs 0, 3, 12, 15, 48, 51, 60, 63, 192, 195, 204, 207, 240, 243, 252, 255, respectively. These updates ignore the incoming state when computing the next state. Small private begins with equal masses on the 16 memoryless programs. Small learns those masses on other homes. Uniform keeps equal masses on all 256 programs. Private updates those masses online.

Adapt starts from an average of historical votes over the full bank, with 1/32 uniform smoothing. Each eligible 128-byte foreign segment gets one vote. Shuffle permutes that prior. Local learns from an equal volume of historical destination data. Frozen holds the foreign weights fixed while the individual programs continue adapting. Hard uses the highest initial foreign mass. Displaced replaces the matching bit with the next cyclic position in the previous completed word and refits the prior. Displaced private uses that bank from a uniform start.

Top4 uses four ranked private lags. Phase estimates separate marginal rates per channel. Shared and Split use ordered channel histories, with counts shared across channels or kept separate, respectively.

## Which rules received the most initial mass?

A rule number encodes its eight transition bits. Each row counts all 144 paired query visits. A maximum uses the first tie. The effective count is the reciprocal of the sum of squared prior masses, averaged over visits. The last columns give mean initial probability assigned to the three controls. The restricted prior has no subtraction or addition program.

| Prior | Distinct vectors | Distinct maxima | Effective rules | XOR | Subtraction | Addition |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Foreign | 72 | 9 | 15.260 | 0.002683 | 0.000553 | 0.000181 |
| Shuffle | 144 | 31 | 15.260 | 0.002812 | 0.006118 | 0.000700 |
| Local | 9 | 9 | 14.052 | 0.002683 | 0.000553 | 0.000181 |
| Displaced | 72 | 12 | 19.121 | 0.003070 | 0.000281 | 0.000234 |
| Restricted | 65 | 2 | 5.777 | 0.082137 | — | — |

The next table lists the highest-mass foreign program for each of the eight eligible segment panels. Seeds eight apart have identical training observations. The four growing histories reuse only earlier foreign segments. All rows use the same query within each home.

| Home | Panels 1 through 8 | Round 1 | Round 2 | Round 3 | Round 4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Speech | 98, 60, 188, 21, 29, 188, 188, 62 | 60 | 60 | 60 | 60 |
| ECG | 250, 60, 250, 21, 60, 62, 60, 62 | 250 | 250 | 60 | 60 |
| EEG | 250, 235, 250, 21, 29, 188, 188, 62 | 250 | 250 | 188 | 188 |
| Weather | 250, 235, 250, 21, 60, 188, 188, 62 | 250 | 250 | 60 | 60 |
| Microscopy | 250, 60, 250, 21, 60, 188, 188, 60 | 250 | 250 | 250 | 60 |
| Astronomy | 250, 60, 250, 21, 60, 188, 188, 62 | 250 | 250 | 60 | 60 |
| Seismogram | 250, 60, 250, 21, 60, 188, 188, 62 | 250 | 250 | 60 | 60 |
| Satellite | 250, 60, 250, 21, 60, 188, 188, 60 | 250 | 250 | 60 | 60 |
| Multilingual | 250, 60, 250, 234, 60, 188, 188, 62 | 250 | 250 | 60 | 60 |

Hard produced the same forecast as an arithmetic or memoryless control on 34 of 144 queries. Among 5,904 feasible query trajectories, 1,330 repeated an earlier forecast in their visit. Across support and query including hindsight, 2,932 of 12,960 were duplicates. Identity here requires a matching digest of all 1,600 wire codes. XOR and Memory0 coincide by design.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Adapt against each control, with no delayed blend. A positive difference favors Adapt. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Private | First 25 | +0.025483 | [+0.01583, +0.03514] | [+0.00980, +0.04116] | [+0.01008, +0.04288] | 16 |
| Private | Next 75 | +0.000743 | [-0.00083, +0.00231] | [-0.00180, +0.00329] | [-0.00453, +0.00480] | 12 |
| Private | Last 100 | +0.006888 | [+0.00553, +0.00825] | [+0.00468, +0.00910] | [+0.00213, +0.00975] | 16 |
| Small | First 25 | +0.009084 | [+0.00103, +0.01713] | [-0.00399, +0.02216] | [-0.00284, +0.01696] | 12 |
| Small | Next 75 | +0.028718 | [+0.02679, +0.03064] | [+0.02559, +0.03185] | [+0.00776, +0.03459] | 16 |
| Small | Last 100 | +0.012382 | [+0.00988, +0.01489] | [+0.00832, +0.01645] | [+0.00337, +0.02040] | 16 |
| Sub | First 25 | +0.568615 | [+0.55896, +0.57827] | [+0.55294, +0.58429] | [+0.43381, +0.63695] | 16 |
| Sub | Next 75 | +0.431463 | [+0.42989, +0.43303] | [+0.42892, +0.43401] | [+0.32791, +0.48488] | 16 |
| Sub | Last 100 | +0.489518 | [+0.48816, +0.49088] | [+0.48731, +0.49173] | [+0.29441, +0.55010] | 16 |
| Displaced | First 25 | +0.776373 | [+0.76541, +0.78733] | [+0.75857, +0.79417] | [+0.58706, +0.88348] | 16 |
| Displaced | Next 75 | +1.035920 | [+1.03200, +1.03984] | [+1.02955, +1.04229] | [+0.83066, +1.16349] | 16 |
| Displaced | Last 100 | +1.031409 | [+1.02737, +1.03545] | [+1.02485, +1.03797] | [+0.87536, +1.15882] | 16 |

## History intervention

Each round adds two 128-byte segments per other home, retaining equal votes and fixed smoothing. The query stays unchanged. Prior movement is the mean sum of absolute weight changes across the nine homes. Changed forecasts count wire differences out of 14,400 predictions. The final four controls have fixed histories.

The mean effective rule counts over rounds one through four were 17.266, 27.559, 31.509, 29.346. These deterministic curves cannot establish sustained transfer across generations.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Prior movement | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 5.942691 | 5.179571 | 5.091994 | 5.404752 | — | — | — | — |
| R2 | 5.948459 | 5.180051 | 5.093152 | 5.407221 | 0.501898 | 8304 | -0.002469 | [-0.003360, -0.001559] |
| R3 | 5.934964 | 5.176107 | 5.092466 | 5.401179 | 0.373646 | 8214 | +0.006041 | [+0.004356, +0.006963] |
| R4 | 5.928798 | 5.175092 | 5.091481 | 5.398457 | 0.216493 | 8100 | +0.002722 | [+0.001648, +0.003250] |
| Private | 5.961271 | 5.185712 | 5.099898 | 5.415627 | — | — | — | — |
| XOR | 6.615614 | 5.802070 | 5.727515 | 6.048400 | — | — | — | — |
| Subtraction | 6.504403 | 5.644535 | 5.570625 | 5.906521 | — | — | — | — |
| Split | 6.531983 | 5.671413 | 5.586362 | 5.929920 | — | — | — | — |

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Private | XOR | Subtraction | Split |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.03173 | +0.00000 | 6.08885 | 6.09123 | 6.08781 | 6.08586 | 6.12062 | 6.68145 | 6.59087 | 6.70459 |
| ECG | 0.18375 | +0.00000 | 3.52472 | 3.53097 | 3.52756 | 3.52525 | 3.56751 | 4.13530 | 4.00095 | 3.98030 |
| EEG | 0.00000 | +0.00000 | 4.43026 | 4.43364 | 4.42535 | 4.42216 | 4.49359 | 6.55222 | 5.99386 | 6.61961 |
| Weather | 0.00000 | +0.00000 | 4.68762 | 4.68924 | 4.69057 | 4.68835 | 4.69180 | 4.68973 | 4.85590 | 4.30357 |
| Microscopy | 0.00000 | +0.00000 | 3.10958 | 3.11933 | 3.10178 | 3.09953 | 3.12836 | 4.77905 | 4.05935 | 4.98027 |
| Astronomy | 0.12599 | +0.00000 | 5.81199 | 5.81778 | 5.81326 | 5.81083 | 5.86796 | 6.24666 | 6.09823 | 6.16510 |
| Seismogram | 0.00000 | +0.00000 | 8.20171 | 8.19919 | 8.19922 | 8.19889 | 8.19479 | 8.22329 | 8.21140 | 8.19527 |
| Satellite | 0.09226 | +0.00000 | 5.40523 | 5.40547 | 5.38594 | 5.38744 | 5.35414 | 5.58849 | 5.58042 | 5.42710 |
| Multilingual | 0.00000 | +0.00000 | 7.38281 | 7.37814 | 7.37912 | 7.36780 | 7.32188 | 7.53941 | 7.76772 | 6.99346 |

## Support-selected forecasts

Rates are cumulative raw losses in bits per byte. Lower is better. Choose the first cheapest trajectory on 200 support bytes and keep its index fixed through every query prefix. Base includes the seven original choices and all first-group controls through Private. Full adds Adapt. Null adds Shuffle. Restricted excludes the six native paths and retains neutral. The retrospective searches are absent from every forward menu.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.521388 | 5.914269 | 5.729370 |
| Delayed | 6.403087 | 5.712528 | 5.528046 |
| Transfer | 6.495781 | 5.983784 | 5.860737 |
| Cold | 6.947476 | 6.499578 | 6.295720 |
| Fresh0 | 6.931428 | 6.297830 | 5.989265 |
| Fresh14 | 6.820449 | 6.107191 | 5.802741 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 6.931246 | 6.047950 | 5.880327 |
| Phase | 6.693524 | 6.186084 | 6.419214 |
| Shared | 6.564326 | 6.010898 | 5.915824 |
| Split | 6.531983 | 5.671413 | 5.586362 |
| Xor | 6.615614 | 5.802070 | 5.727515 |
| Sub | 6.504403 | 5.644535 | 5.570625 |
| Add | 6.807043 | 6.221729 | 6.333900 |
| Memory0 | 6.615614 | 5.802070 | 5.727515 |
| Memory1 | 6.733757 | 6.082977 | 6.261809 |
| Memory2 | 6.418208 | 5.607438 | 5.521892 |
| Memory3 | 6.798408 | 6.250586 | 6.345229 |
| Memory4 | 6.504735 | 5.616568 | 5.528750 |
| Memory5 | 6.881906 | 6.224302 | 6.306021 |
| Memory6 | 5.922385 | 5.247262 | 5.133950 |
| Memory7 | 6.715355 | 6.216991 | 6.330133 |
| Memory8 | 6.715355 | 6.216991 | 6.330133 |
| Memory9 | 5.922385 | 5.247262 | 5.133950 |
| Memory10 | 6.881906 | 6.224302 | 6.306021 |
| Memory11 | 6.504735 | 5.616568 | 5.528750 |
| Memory12 | 6.798408 | 6.250586 | 6.345229 |
| Memory13 | 6.418208 | 5.607438 | 5.521892 |
| Memory14 | 6.733757 | 6.082977 | 6.261809 |
| Memory15 | 6.615614 | 5.802070 | 5.727515 |
| Small private | 5.994328 | 5.208277 | 5.119557 |
| Small | 5.944872 | 5.202593 | 5.111086 |
| Uniform | 6.125982 | 5.548667 | 5.514459 |
| Private | 5.961271 | 5.185712 | 5.099898 |
| Adapt | 5.935788 | 5.178784 | 5.092990 |
| Shuffle | 5.990353 | 5.198770 | 5.108516 |
| Local | 5.904764 | 5.158416 | 5.085522 |
| Frozen | 5.982833 | 5.386144 | 5.323784 |
| Hard | 6.274402 | 5.592936 | 5.550668 |
| Displaced | 6.712160 | 6.149817 | 6.094211 |
| Displaced private | 6.691613 | 6.145717 | 6.090222 |
| Native | 6.404980 | 5.713741 | 5.528962 |
| Base | 5.874302 | 5.075038 | 4.909923 |
| Full | 5.874302 | 5.075038 | 4.909923 |
| Null | 5.875054 | 5.074544 | 4.909071 |
| Restricted base | 5.897293 | 5.079383 | 4.974499 |
| Restricted full | 5.897293 | 5.079383 | 4.974499 |
| Restricted null | 5.898044 | 5.078889 | 4.973648 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | -0.002561 | [-0.00804, +0.00290] | [-0.00863, +0.00350] | [-0.00290, +0.00000] | 0 | 1 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted null | -0.002561 | [-0.00804, +0.00290] | [-0.00863, +0.00350] | [-0.00290, +0.00000] | 0 | 1 |
| Base vs Native | +1.861588 | [+1.77244, +1.95042] | [+1.76629, +1.95657] | [+1.41236, +2.14958] | 16 | 127 |
| Full vs Pool | +2.464261 | [+2.39322, +2.53500] | [+2.37586, +2.55236] | [+2.01248, +2.77460] | 16 | 144 |
| Full vs Delayed | +1.858835 | [+1.77154, +1.94582] | [+1.76455, +1.95281] | [+1.40928, +2.14648] | 16 | 129 |
| Adapt vs Native | +1.311063 | [+1.22318, +1.39865] | [+1.22466, +1.39717] | [+0.80057, +1.95820] | 16 | 144 |
| Null vs Base | +0.002561 | [-0.00290, +0.00804] | [-0.00350, +0.00863] | [+0.00000, +0.00290] | 1 | 1 |
| Restricted null vs Restricted base | +0.002561 | [-0.00290, +0.00804] | [-0.00350, +0.00863] | [+0.00000, +0.00290] | 1 | 1 |
| Sub vs Xor | +0.471803 | [+0.47149, +0.47211] | [+0.47144, +0.47217] | [+0.27659, +0.68771] | 16 | 144 |
| Add vs Xor | -1.823536 | [-1.82474, -1.82234] | [-1.82496, -1.82212] | [-2.06952, -1.28443] | 0 | 144 |
| Small vs Small private | +0.025473 | [+0.02262, +0.02832] | [+0.02084, +0.03010] | [+0.02444, +0.02822] | 16 | 144 |
| Private vs Small private | +0.059117 | [+0.05908, +0.05916] | [+0.05907, +0.05916] | [+0.02949, +0.07397] | 16 | 144 |
| Displaced vs Displaced private | -0.011995 | [-0.01603, -0.00797] | [-0.01854, -0.00546] | [-0.01624, -0.00761] | 0 | 144 |
| Small vs Xor | +1.853738 | [+1.85105, +1.85642] | [+1.84960, +1.85788] | [+1.18615, +2.09772] | 16 | 144 |
| Small vs Sub | +1.381935 | [+1.37926, +1.38461] | [+1.37771, +1.38616] | [+0.90955, +1.56556] | 16 | 144 |
| Small vs Add | +3.677273 | [+3.67425, +3.68030] | [+3.67317, +3.68139] | [+2.82894, +4.16723] | 16 | 144 |
| Adapt vs Top4 | +2.367697 | [+2.36365, +2.37175] | [+2.36136, +2.37404] | [+1.82762, +2.86940] | 16 | 144 |
| Adapt vs Phase | +3.988251 | [+3.98380, +3.99271] | [+3.98164, +3.99487] | [+2.97942, +4.59122] | 16 | 144 |
| Adapt vs Shared | +2.474444 | [+2.47038, +2.47852] | [+2.46809, +2.48080] | [+1.87901, +2.90808] | 16 | 144 |
| Adapt vs Split | +1.483680 | [+1.47975, +1.48762] | [+1.47738, +1.48998] | [+0.70919, +1.93973] | 16 | 144 |
| Adapt vs Xor | +1.908156 | [+1.90418, +1.91214] | [+1.90185, +1.91447] | [+1.25137, +2.15884] | 16 | 144 |
| Adapt vs Sub | +1.436353 | [+1.43242, +1.44028] | [+1.43006, +1.44265] | [+0.97478, +1.62669] | 16 | 144 |
| Adapt vs Add | +3.731692 | [+3.72732, +3.73607] | [+3.72514, +3.73826] | [+2.89252, +4.22836] | 16 | 144 |
| Adapt vs Memory0 | +1.908156 | [+1.90418, +1.91214] | [+1.90185, +1.91447] | [+1.25137, +2.15884] | 16 | 144 |
| Adapt vs Memory1 | +3.514898 | [+3.51059, +3.51922] | [+3.50839, +3.52142] | [+2.72106, +3.98704] | 16 | 144 |
| Adapt vs Memory2 | +1.289802 | [+1.28588, +1.29372] | [+1.28351, +1.29610] | [+0.92793, +1.46040] | 16 | 144 |
| Adapt vs Memory3 | +3.765760 | [+3.76138, +3.77015] | [+3.75920, +3.77233] | [+2.95152, +4.26900] | 16 | 144 |
| Adapt vs Memory4 | +1.310426 | [+1.30650, +1.31435] | [+1.30413, +1.31672] | [+0.87235, +1.48415] | 16 | 144 |
| Adapt vs Memory5 | +3.647852 | [+3.64350, +3.65221] | [+3.64131, +3.65440] | [+2.82343, +4.13410] | 16 | 144 |
| Adapt vs Memory6 | +0.123175 | [+0.11925, +0.12710] | [+0.11681, +0.12954] | [+0.02792, +0.14438] | 16 | 144 |
| Adapt vs Memory7 | +3.720365 | [+3.71600, +3.72474] | [+3.71381, +3.72693] | [+2.89144, +4.21524] | 16 | 144 |
| Adapt vs Memory8 | +3.720365 | [+3.71600, +3.72474] | [+3.71381, +3.72693] | [+2.89144, +4.21524] | 16 | 144 |
| Adapt vs Memory9 | +0.123175 | [+0.11925, +0.12710] | [+0.11681, +0.12954] | [+0.02792, +0.14438] | 16 | 144 |
| Adapt vs Memory10 | +3.647852 | [+3.64350, +3.65221] | [+3.64131, +3.65440] | [+2.82343, +4.13410] | 16 | 144 |
| Adapt vs Memory11 | +1.310426 | [+1.30650, +1.31435] | [+1.30413, +1.31672] | [+0.87235, +1.48415] | 16 | 144 |
| Adapt vs Memory12 | +3.765760 | [+3.76138, +3.77015] | [+3.75920, +3.77233] | [+2.95152, +4.26900] | 16 | 144 |
| Adapt vs Memory13 | +1.289802 | [+1.28588, +1.29372] | [+1.28351, +1.29610] | [+0.92793, +1.46040] | 16 | 144 |
| Adapt vs Memory14 | +3.514898 | [+3.51059, +3.51922] | [+3.50839, +3.52142] | [+2.72106, +3.98704] | 16 | 144 |
| Adapt vs Memory15 | +1.908156 | [+1.90418, +1.91214] | [+1.90185, +1.91447] | [+1.25137, +2.15884] | 16 | 144 |
| Adapt vs Small private | +0.079891 | [+0.07596, +0.08382] | [+0.07352, +0.08626] | [+0.05557, +0.09009] | 16 | 144 |
| Adapt vs Small | +0.054418 | [+0.05136, +0.05748] | [+0.04945, +0.05939] | [+0.03080, +0.06523] | 16 | 144 |
| Adapt vs Uniform | +1.267450 | [+1.26353, +1.27137] | [+1.26116, +1.27375] | [+0.76080, +1.46454] | 16 | 144 |
| Adapt vs Private | +0.020774 | [+0.01684, +0.02470] | [+0.01439, +0.02715] | [+0.01535, +0.03047] | 16 | 144 |
| Adapt vs Shuffle | +0.046691 | [+0.03751, +0.05587] | [+0.03655, +0.05683] | [+0.04132, +0.05405] | 16 | 144 |
| Adapt vs Local | -0.022460 | [-0.02639, -0.01853] | [-0.02885, -0.01607] | [-0.02952, -0.01193] | 0 | 144 |
| Adapt vs Frozen | +0.694048 | [+0.56149, +0.82670] | [+0.47875, +0.90944] | [+0.35032, +0.81824] | 16 | 144 |
| Adapt vs Hard | +1.376337 | [+0.68157, +2.07139] | [+0.24795, +2.50500] | [+0.91423, +1.56010] | 16 | 144 |
| Adapt vs Displaced | +3.010894 | [+3.00532, +3.01648] | [+3.00210, +3.01969] | [+2.46215, +3.41455] | 16 | 144 |
| Adapt vs Displaced private | +2.998898 | [+2.99472, +3.00308] | [+2.99248, +3.00532] | [+2.44617, +3.40103] | 16 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.005726 | [+0.00481, +0.00664] | [+0.00423, +0.00722] | [+0.00161, +0.00649] | 16 |
| Full vs Null | +0.003754 | [+0.00188, +0.00562] | [+0.00123, +0.00628] | [+0.00000, +0.00483] | 13 |
| Restricted full vs Restricted base | +0.005726 | [+0.00481, +0.00664] | [+0.00423, +0.00722] | [+0.00161, +0.00649] | 16 |
| Restricted full vs Restricted null | +0.003667 | [+0.00179, +0.00554] | [+0.00110, +0.00623] | [-0.00010, +0.00483] | 13 |
| Base vs Native | +1.988717 | [+1.91436, +2.06283] | [+1.91465, +2.06254] | [+1.55472, +2.24099] | 16 |
| Full vs Pool | +2.604714 | [+2.54784, +2.66135] | [+2.53870, +2.67049] | [+2.16975, +2.92707] | 16 |
| Full vs Delayed | +1.999288 | [+1.92326, +2.07507] | [+1.92289, +2.07543] | [+1.56656, +2.25146] | 16 |
| Adapt vs Native | +1.303465 | [+1.21920, +1.38744] | [+1.22062, +1.38602] | [+0.79206, +1.95119] | 16 |
| Null vs Base | +0.001972 | [+0.00026, +0.00368] | [-0.00023, +0.00417] | [+0.00121, +0.00224] | 7 |
| Restricted null vs Restricted base | +0.002059 | [+0.00037, +0.00374] | [-0.00013, +0.00424] | [+0.00131, +0.00234] | 8 |
| Sub vs Xor | +0.471803 | [+0.47149, +0.47211] | [+0.47144, +0.47217] | [+0.27659, +0.68771] | 16 |
| Add vs Xor | -1.823536 | [-1.82474, -1.82234] | [-1.82496, -1.82212] | [-2.06952, -1.28443] | 0 |
| Small vs Small private | +0.025473 | [+0.02262, +0.02832] | [+0.02084, +0.03010] | [+0.02444, +0.02822] | 16 |
| Private vs Small private | +0.059117 | [+0.05908, +0.05916] | [+0.05907, +0.05916] | [+0.02949, +0.07397] | 16 |
| Displaced vs Displaced private | -0.011995 | [-0.01603, -0.00797] | [-0.01854, -0.00546] | [-0.01624, -0.00761] | 0 |
| Small vs Xor | +1.853738 | [+1.85105, +1.85642] | [+1.84960, +1.85788] | [+1.18615, +2.09772] | 16 |
| Small vs Sub | +1.381935 | [+1.37926, +1.38461] | [+1.37771, +1.38616] | [+0.90955, +1.56556] | 16 |
| Small vs Add | +3.677273 | [+3.67425, +3.68030] | [+3.67317, +3.68139] | [+2.82894, +4.16723] | 16 |
| Adapt vs Top4 | +2.367697 | [+2.36365, +2.37175] | [+2.36136, +2.37404] | [+1.82762, +2.86940] | 16 |
| Adapt vs Phase | +3.988251 | [+3.98380, +3.99271] | [+3.98164, +3.99487] | [+2.97942, +4.59122] | 16 |
| Adapt vs Shared | +2.474444 | [+2.47038, +2.47852] | [+2.46809, +2.48080] | [+1.87901, +2.90808] | 16 |
| Adapt vs Split | +1.483680 | [+1.47975, +1.48762] | [+1.47738, +1.48998] | [+0.70919, +1.93973] | 16 |
| Adapt vs Xor | +1.908156 | [+1.90418, +1.91214] | [+1.90185, +1.91447] | [+1.25137, +2.15884] | 16 |
| Adapt vs Sub | +1.436353 | [+1.43242, +1.44028] | [+1.43006, +1.44265] | [+0.97478, +1.62669] | 16 |
| Adapt vs Add | +3.731692 | [+3.72732, +3.73607] | [+3.72514, +3.73826] | [+2.89252, +4.22836] | 16 |
| Adapt vs Memory0 | +1.908156 | [+1.90418, +1.91214] | [+1.90185, +1.91447] | [+1.25137, +2.15884] | 16 |
| Adapt vs Memory1 | +3.514898 | [+3.51059, +3.51922] | [+3.50839, +3.52142] | [+2.72106, +3.98704] | 16 |
| Adapt vs Memory2 | +1.289802 | [+1.28588, +1.29372] | [+1.28351, +1.29610] | [+0.92793, +1.46040] | 16 |
| Adapt vs Memory3 | +3.765760 | [+3.76138, +3.77015] | [+3.75920, +3.77233] | [+2.95152, +4.26900] | 16 |
| Adapt vs Memory4 | +1.310426 | [+1.30650, +1.31435] | [+1.30413, +1.31672] | [+0.87235, +1.48415] | 16 |
| Adapt vs Memory5 | +3.647852 | [+3.64350, +3.65221] | [+3.64131, +3.65440] | [+2.82343, +4.13410] | 16 |
| Adapt vs Memory6 | +0.123175 | [+0.11925, +0.12710] | [+0.11681, +0.12954] | [+0.02792, +0.14438] | 16 |
| Adapt vs Memory7 | +3.720365 | [+3.71600, +3.72474] | [+3.71381, +3.72693] | [+2.89144, +4.21524] | 16 |
| Adapt vs Memory8 | +3.720365 | [+3.71600, +3.72474] | [+3.71381, +3.72693] | [+2.89144, +4.21524] | 16 |
| Adapt vs Memory9 | +0.123175 | [+0.11925, +0.12710] | [+0.11681, +0.12954] | [+0.02792, +0.14438] | 16 |
| Adapt vs Memory10 | +3.647852 | [+3.64350, +3.65221] | [+3.64131, +3.65440] | [+2.82343, +4.13410] | 16 |
| Adapt vs Memory11 | +1.310426 | [+1.30650, +1.31435] | [+1.30413, +1.31672] | [+0.87235, +1.48415] | 16 |
| Adapt vs Memory12 | +3.765760 | [+3.76138, +3.77015] | [+3.75920, +3.77233] | [+2.95152, +4.26900] | 16 |
| Adapt vs Memory13 | +1.289802 | [+1.28588, +1.29372] | [+1.28351, +1.29610] | [+0.92793, +1.46040] | 16 |
| Adapt vs Memory14 | +3.514898 | [+3.51059, +3.51922] | [+3.50839, +3.52142] | [+2.72106, +3.98704] | 16 |
| Adapt vs Memory15 | +1.908156 | [+1.90418, +1.91214] | [+1.90185, +1.91447] | [+1.25137, +2.15884] | 16 |
| Adapt vs Small private | +0.079891 | [+0.07596, +0.08382] | [+0.07352, +0.08626] | [+0.05557, +0.09009] | 16 |
| Adapt vs Small | +0.054418 | [+0.05136, +0.05748] | [+0.04945, +0.05939] | [+0.03080, +0.06523] | 16 |
| Adapt vs Uniform | +1.267450 | [+1.26353, +1.27137] | [+1.26116, +1.27375] | [+0.76080, +1.46454] | 16 |
| Adapt vs Private | +0.020774 | [+0.01684, +0.02470] | [+0.01439, +0.02715] | [+0.01535, +0.03047] | 16 |
| Adapt vs Shuffle | +0.046691 | [+0.03751, +0.05587] | [+0.03655, +0.05683] | [+0.04132, +0.05405] | 16 |
| Adapt vs Local | -0.022460 | [-0.02639, -0.01853] | [-0.02885, -0.01607] | [-0.02952, -0.01193] | 0 |
| Adapt vs Frozen | +0.694048 | [+0.56149, +0.82670] | [+0.47875, +0.90944] | [+0.35032, +0.81824] | 16 |
| Adapt vs Hard | +1.376337 | [+0.68157, +2.07139] | [+0.24795, +2.50500] | [+0.91423, +1.56010] | 16 |
| Adapt vs Displaced | +3.010894 | [+3.00532, +3.01648] | [+3.00210, +3.01969] | [+2.46215, +3.41455] | 16 |
| Adapt vs Displaced private | +2.998898 | [+2.99472, +3.00308] | [+2.99248, +3.00532] | [+2.44617, +3.40103] | 16 |

## Physical work and checkpoint checks

Historical fitting, both private fragments, the grid searches, history diagnostics and the native restart took **559.87 CPU seconds** and **183.95 elapsed seconds**. The counts below measure work sizes. One mixture term is one input to a weighted prediction.

* Native execution used 864 visits and compared 460,800 complete packets across both schedules. The seed 16 wake at support byte 81 reproduced all 952 remaining packets and the synchronized state. Native work was 44,369,664 neuron steps including 132,864 restart steps.
* Across 72 historical segments and 18 private fragments, the regular and displaced banks produced 1,679,818,752 individual wire predictions. Width averaging used 1,679,818,752 terms and yielded 52,494,336 rule forecasts. The four retrospective paths required 115,200 independent price checks.
* The top-four control computed 7,372,800 lag forecasts, reindexed 46,006,272 earlier entries and generated 115,200 suffix codes. The channel controls used 6,451,200 codes.
* The comparison computed 612 priors including 36 growing priors, plus 144 permutations. Verification and reporting reconstruct priors again. A full binary64 prior occupies 2,048 bytes. A memoryless prior occupies 128 bytes. A single uncompressed 1,600-tick width grid of 16-bit codes occupies 26,214,400 bytes before reductions and temporary arrays. The stored regular grids and rule costs occupy 1,216,512 bytes before compression.
* Uniform-start private updating used 15,206,400 terms. Frozen uniform averaging used 7,372,800. Learned online mixtures used 479,232,000 terms and frozen foreign mixtures 117,964,800. History mixtures used 14,745,600 terms. The judge priced 17,510,400 external outputs and 57,600 growing-history predictions.
* The original denominator adds 5,504 program bits and 51,200 steps at 1/65,536 bit per step to pooled raw loss per query. Additional fitting, support, search, storage and evaluation costs are waived at this exploratory gate. The repeated home comparison cannot establish matched-compute superiority, retention or transfer to new kinds.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
