# Can short pieces of earlier changes help predict new values?

**The transferred context rule saved 0.00000000000%** of 958,284.510161 charged bits with free fallback and **missed the 2% threshold**. The paired seed interval was [+0.00000000000, +0.00000000000] and the paired panel interval [+0.00000000000, +0.00000000000] percent. Dropping each destination once gave [+0.00000000000, +0.00000000000] percent. It improved 0 of 144 queries for a total of 0.000000000 bits.

Support selected Partial 0 times in 144 visits and 0 times with six native choices removed. Displaced was selected 0 and 0 times in the corresponding Null menus. Full changed 0 query paths and saved +0.00000000000% against Base.

![Chronological loss and paired adaptation intervals](curve.png)

## What the screen measures

Adding the historical foreign fit with free fallback to the cheapest whole query path among columns 0–219 moved loss from 131,321.474906542 to 131,321.474906542 bits. Dividing by the pooled raw loss of 165,596.010161 bits gives 0.00000000000% savings. Reaching the gate required 133.095071 saved bits per visit on average. Only the unrounded charged result governs eligibility. The fallback needs hindsight. All 229 individual paths predict causally. The only forward menu selection uses preceding support.

Each candidate width from 2 to 17 bits treats the first word as uniform. Later words are predicted by their bitwise changes from the preceding word. At each bit, Position counts earlier changes at that position. Long uses the longest suffix of the current change prefix that matched an earlier change at the same position. It falls back to Position if no suffix matches. Both estimates add half a count for each outcome. The counts update after a complete change. All 16 widths mix by past loss. Each support and query fragment starts fresh.

Partial learns the weight on Long in sixteenths, from zero to one. Its 36 cases per width depend on matched depth, previous observations of that context and the absolute difference between the two forecasts. Each case picks the least costly weight on historical segments after a quadratic penalty for departing from Half, the even blend. A tie goes to the smaller weight. The raw prediction complements the rounded change probability when the preceding word has a one in this position.

Each paired foreign fit uses one 128-byte segment from each of eight other homes. Local uses eight earlier segments of the destination. Online starts empty and updates its policy after each complete change. No depth, No count and No disagreement pool action prices over the indicated feature before fitting.

Displaced uses the next bit position of the previous word as an anchor, wrapping at the end. Raw uses a zero anchor. Short limits the suffix to two bits. Exact requires a match on the entire prefix or falls back to Position. Each uses the original transferred weights with its own private contexts.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Partial against each control. A positive difference favors Partial. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Analogy | First 25 | -0.112776 | [-0.12218, -0.10337] | [-0.12805, -0.09750] | [-0.15266, -0.05310] | 0 |
| Analogy | Next 75 | -0.146657 | [-0.15807, -0.13525] | [-0.16518, -0.12813] | [-0.21919, -0.04425] | 0 |
| Analogy | Last 100 | -0.128706 | [-0.13718, -0.12024] | [-0.14246, -0.11495] | [-0.25403, +0.00584] | 0 |
| Gaps | First 25 | -0.132713 | [-0.14594, -0.11948] | [-0.15420, -0.11123] | [-0.17879, -0.07300] | 0 |
| Gaps | Next 75 | -0.041881 | [-0.05012, -0.03364] | [-0.05526, -0.02850] | [-0.12038, +0.02685] | 0 |
| Gaps | Last 100 | -0.029123 | [-0.04072, -0.01752] | [-0.04796, -0.01028] | [-0.13863, +0.07674] | 0 |
| Neutral gaps | First 25 | -0.157461 | [-0.16312, -0.15180] | [-0.16665, -0.14828] | [-0.20218, -0.10084] | 0 |
| Neutral gaps | Next 75 | -0.070664 | [-0.07792, -0.06341] | [-0.08245, -0.05888] | [-0.16149, +0.01618] | 0 |
| Neutral gaps | Last 100 | -0.058373 | [-0.06319, -0.05356] | [-0.06619, -0.05055] | [-0.19708, +0.07239] | 0 |
| Nearest | First 25 | -0.081289 | [-0.08694, -0.07563] | [-0.09047, -0.07210] | [-0.16811, +0.04730] | 0 |
| Nearest | Next 75 | -0.112789 | [-0.12005, -0.10553] | [-0.12457, -0.10100] | [-0.16353, -0.00123] | 0 |
| Nearest | Last 100 | -0.115359 | [-0.12017, -0.11054] | [-0.12318, -0.10754] | [-0.16392, -0.08402] | 0 |
| Position partial | First 25 | +0.027158 | [+0.02150, +0.03281] | [+0.01797, +0.03634] | [+0.00579, +0.06044] | 16 |
| Position partial | Next 75 | +0.351272 | [+0.34402, +0.35853] | [+0.33949, +0.36306] | [+0.23678, +0.39794] | 16 |
| Position partial | Last 100 | +0.543074 | [+0.53826, +0.54789] | [+0.53525, +0.55089] | [+0.42419, +0.62007] | 16 |
| Online partial | First 25 | -0.001148 | [-0.00680, +0.00451] | [-0.01033, +0.00804] | [-0.00775, +0.00652] | 4 |
| Online partial | Next 75 | -0.081224 | [-0.08848, -0.07397] | [-0.09301, -0.06944] | [-0.09734, -0.01719] | 0 |
| Online partial | Last 100 | -0.109147 | [-0.11396, -0.10433] | [-0.11697, -0.10133] | [-0.12638, -0.08345] | 0 |
| Local partial | First 25 | -0.003041 | [-0.00870, +0.00261] | [-0.01223, +0.00614] | [-0.01656, +0.01134] | 4 |
| Local partial | Next 75 | -0.042220 | [-0.04948, -0.03496] | [-0.05400, -0.03044] | [-0.05465, -0.02010] | 0 |
| Local partial | Last 100 | +0.010595 | [+0.00578, +0.01541] | [+0.00277, +0.01842] | [-0.02675, +0.05218] | 14 |
| Half partial | First 25 | +0.024725 | [+0.01907, +0.03038] | [+0.01554, +0.03391] | [-0.00582, +0.03317] | 16 |
| Half partial | Next 75 | +0.099668 | [+0.09241, +0.10692] | [+0.08788, +0.11145] | [+0.04202, +0.12107] | 16 |
| Half partial | Last 100 | +0.114309 | [+0.10949, +0.11912] | [+0.10649, +0.12213] | [+0.05433, +0.13235] | 16 |
| Displaced partial | First 25 | +0.662135 | [+0.65667, +0.66760] | [+0.65325, +0.67102] | [+0.55063, +0.74317] | 16 |
| Displaced partial | Next 75 | +0.754072 | [+0.74686, +0.76128] | [+0.74236, +0.76578] | [+0.62021, +0.84559] | 16 |
| Displaced partial | Last 100 | +0.886103 | [+0.87831, +0.89390] | [+0.87344, +0.89876] | [+0.75314, +0.99968] | 16 |
| No depth partial | First 25 | -0.009361 | [-0.01389, -0.00483] | [-0.01671, -0.00201] | [-0.01339, -0.00249] | 2 |
| No depth partial | Next 75 | -0.012745 | [-0.01977, -0.00572] | [-0.02416, -0.00133] | [-0.01736, -0.00058] | 4 |
| No depth partial | Last 100 | -0.017014 | [-0.02266, -0.01136] | [-0.02619, -0.00784] | [-0.02159, -0.00925] | 0 |
| No count partial | First 25 | +0.008628 | [+0.00009, +0.01717] | [-0.00524, +0.02250] | [+0.00269, +0.01728] | 12 |
| No count partial | Next 75 | +0.078587 | [+0.07327, +0.08390] | [+0.06996, +0.08722] | [+0.02644, +0.08875] | 16 |
| No count partial | Last 100 | +0.079589 | [+0.07512, +0.08406] | [+0.07233, +0.08684] | [+0.02373, +0.09538] | 16 |
| No disagreement | First 25 | +0.007606 | [+0.00379, +0.01143] | [+0.00140, +0.01381] | [-0.00077, +0.01472] | 16 |
| No disagreement | Next 75 | +0.040741 | [+0.03325, +0.04823] | [+0.02858, +0.05290] | [+0.01796, +0.05268] | 16 |
| No disagreement | Last 100 | +0.026525 | [+0.01868, +0.03437] | [+0.01378, +0.03927] | [+0.00904, +0.03553] | 16 |
| Short partial | First 25 | -0.010387 | [-0.01793, -0.00284] | [-0.02264, +0.00186] | [-0.01918, +0.00214] | 2 |
| Short partial | Next 75 | +0.056653 | [+0.04274, +0.07056] | [+0.03406, +0.07924] | [+0.02241, +0.07295] | 16 |
| Short partial | Last 100 | +0.054987 | [+0.03836, +0.07161] | [+0.02798, +0.08199] | [+0.02877, +0.06569] | 16 |
| Exact partial | First 25 | -0.006514 | [-0.00821, -0.00482] | [-0.00926, -0.00376] | [-0.02915, +0.01059] | 0 |
| Exact partial | Next 75 | +0.007807 | [+0.00517, +0.01045] | [+0.00352, +0.01209] | [+0.00254, +0.01819] | 16 |
| Exact partial | Last 100 | -0.006877 | [-0.00858, -0.00518] | [-0.00964, -0.00411] | [-0.01166, -0.00241] | 0 |
| Raw partial | First 25 | +0.125254 | [+0.11597, +0.13454] | [+0.11018, +0.14033] | [-0.10988, +0.23136] | 16 |
| Raw partial | Next 75 | +0.312129 | [+0.29965, +0.32461] | [+0.29186, +0.33239] | [-0.00483, +0.48913] | 16 |
| Raw partial | Last 100 | +0.257330 | [+0.22708, +0.28757] | [+0.20821, +0.30645] | [+0.02701, +0.45331] | 16 |
| Long partial | First 25 | +0.213649 | [+0.20799, +0.21930] | [+0.20446, +0.22283] | [+0.16582, +0.25495] | 16 |
| Long partial | Next 75 | +0.170563 | [+0.16331, +0.17782] | [+0.15878, +0.18235] | [-0.01582, +0.28397] | 16 |
| Long partial | Last 100 | +0.172292 | [+0.16748, +0.17711] | [+0.16447, +0.18011] | [-0.01164, +0.23418] | 16 |

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Changed weights | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.218313 | 5.503062 | 5.233866 | 5.651747 | — | — | — | — |
| R2 | 6.205322 | 5.497583 | 5.229674 | 5.644193 | 2684 | 7501 | +0.007554 | [+0.004259, +0.010414] |
| R3 | 6.206023 | 5.498052 | 5.229569 | 5.644548 | 1828 | 6564 | -0.000355 | [-0.002132, +0.002038] |
| R4 | 6.208408 | 5.499999 | 5.229960 | 5.646122 | 1505 | 6022 | -0.001574 | [-0.002451, +0.000353] |
| Position | 6.238210 | 5.781772 | 5.649652 | 5.889878 | — | — | — | — |
| Online | 6.209905 | 5.450323 | 5.157817 | 5.606015 | — | — | — | — |
| Local | 6.208011 | 5.479103 | 5.232078 | 5.639730 | — | — | — | — |
| Half | 6.235778 | 5.592461 | 5.340614 | 5.722951 | — | — | — | — |

Each round adds two chronological 128-byte segments from each of eight donors. The three transitions changed 9, 9, 9 of nine tables respectively. Each transition compares 5,184 quantized weights and 14,400 forecast codes. All rounds reuse the same queries. R4 pools eight times the historical observations of the local fit, with a proportionately larger penalty. Only the paired foreign fit with one segment per donor matches the local fit's historical volume.

### Last 100 bytes of the chronological query

Positive savings favor R4. Removing weather as a destination preserves its historical observations as a donor for the other homes.

| Comparison | Bits saved per byte | Drop one home | Without weather |
| --- | ---: | ---: | ---: |
| R4 vs Online | -0.094611 | [-0.112154, -0.068077] | -0.105120 |
| R4 vs Local | +0.025131 | [-0.014804, +0.067560] | +0.022202 |
| R4 vs Half | +0.128845 | [+0.069853, +0.148078] | +0.069853 |
| R4 vs No disagreement | +0.026338 | [+0.009977, +0.034443] | +0.009977 |

No disagreement uses the same 64 historical segments as R4 in this comparison. For the paired version, each foreign fit pools the three disagreement bins over its own eight segments.

### Does the penalty explain the learning curve?

Both fits receive exactly the same segments. In the registered fit, doubling the history doubles the penalty on departures from an even blend. The constant-penalty control holds u at one. Thus the penalty for always choosing either endpoint remains one bit per cell in all four rounds of this control. The third column counts matching query digests across nine destinations. Loss is the mean prefix rate in bits per byte. Savings favor the scaled penalty.

| Round | Segments | Same paths | Scaled loss | Constant loss | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 16 | 0 | 5.651747 | 5.649069 | -0.002678 | [-0.003336, +0.000318] |
| R2 | 32 | 0 | 5.644193 | 5.641332 | -0.002861 | [-0.004178, -0.000356] |
| R3 | 48 | 0 | 5.644548 | 5.641556 | -0.002993 | [-0.004598, -0.001221] |
| R4 | 64 | 0 | 5.646122 | 5.641624 | -0.004498 | [-0.006013, -0.001906] |

Adjacent savings compare each new round with its predecessor on the same queries. Positive differences favor scaling the penalty. All figures use raw bits per byte.

| Objective | Transition | Scaled gain | Constant gain | Difference | Drop one home |
| --- | --- | ---: | ---: | ---: | ---: |
| Prefix mean | R1 → R2 | +0.007554 | +0.007737 | -0.000183 | [-0.001043, +0.001174] |
| Prefix mean | R2 → R3 | -0.000355 | -0.000224 | -0.000131 | [-0.000865, +0.001222] |
| Prefix mean | R3 → R4 | -0.001574 | -0.000068 | -0.001506 | [-0.002284, -0.000667] |
| 200 bytes | R1 → R2 | +0.004192 | +0.004986 | -0.000794 | [-0.001983, +0.000812] |
| 200 bytes | R2 → R3 | +0.000105 | -0.001290 | +0.001395 | [-0.000665, +0.002682] |
| 200 bytes | R3 → R4 | -0.000391 | +0.001036 | -0.001427 | [-0.002186, +0.000459] |
| Last 100 | R1 → R2 | +0.002905 | +0.003310 | -0.000404 | [-0.002351, +0.001661] |
| Last 100 | R2 → R3 | +0.000679 | -0.002924 | +0.003604 | [-0.000474, +0.005102] |
| Last 100 | R3 → R4 | +0.001164 | +0.002979 | -0.001815 | [-0.002759, +0.001279] |

The [order analysis](ORDER.md) checks three positive nonshrinking gains, robustness across 2,520 schedules and lower late loss than all four controls with every single omission. These diagnostics cannot qualify a method for implementation.

## Destination differences

The first two columns give percentages of the original charge. Remaining columns give mean prefix losses in raw bits per byte.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Position | Online | Local | Half |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000000000 | +0.00000000000 | 6.401699 | 6.376409 | 6.365633 | 6.366000 | 6.721409 | 6.354380 | 6.416755 | 6.433444 |
| ECG | 0.00000000000 | +0.00000000000 | 3.716165 | 3.729594 | 3.726709 | 3.721521 | 3.968738 | 3.734214 | 3.774142 | 3.733833 |
| EEG | 0.00000000000 | +0.00000000000 | 5.712443 | 5.713124 | 5.709567 | 5.726561 | 6.526726 | 5.499582 | 5.848332 | 5.876207 |
| Weather | 0.00000000000 | +0.00000000000 | 5.132225 | 5.098309 | 5.117808 | 5.113837 | 5.021658 | 5.141177 | 5.097189 | 5.555232 |
| Microscopy | 0.00000000000 | +0.00000000000 | 2.970709 | 2.957914 | 2.973954 | 2.976222 | 3.524551 | 2.888977 | 2.787563 | 2.996660 |
| Astronomy | 0.00000000000 | +0.00000000000 | 5.540434 | 5.532149 | 5.518286 | 5.523496 | 5.508148 | 5.476307 | 5.469961 | 5.517374 |
| Seismogram | 0.00000000000 | +0.00000000000 | 8.167306 | 8.161002 | 8.160414 | 8.157641 | 8.153524 | 8.174562 | 8.151885 | 8.168115 |
| Satellite | 0.00000000000 | +0.00000000000 | 6.909166 | 6.924487 | 6.920045 | 6.914606 | 7.179575 | 6.871939 | 6.856186 | 6.898959 |
| Multilingual | 0.00000000000 | +0.00000000000 | 6.315577 | 6.304749 | 6.308517 | 6.315218 | 6.404570 | 6.312996 | 6.355561 | 6.326731 |

### Drop each destination from scoring

Training histories stay fixed. All three columns give percentages of the original charge. The final two columns use the decision locked on support.

| Omitted | Opportunity | Full vs Base | Full vs Null |
| --- | ---: | ---: | ---: |
| Speech | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| ECG | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| EEG | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Weather | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Microscopy | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Astronomy | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Seismogram | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Satellite | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Multilingual | 0.00000000000 | +0.00000000000 | +0.00000000000 |

## Weather sensitivity

The support and query start at logical bytes 16,425 and 16,625. For weather alone these correspond to bytes 4,800 and 5,000 of the [reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses the first 1,024 original bytes. This changes the period in a familiar kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.

With that omission, free fallback saved 0.000000000 of 855,479.019829 charged bits (0.00000000000%). Full saved +0.00000000000% against Base and +0.00000000000% against Null.

Partial savings against each control with weather omitted, in raw bits per byte.

| Control | First 25 | Next 75 | Last 100 |
| --- | ---: | ---: | ---: |
| Analogy | -0.080583 | -0.120132 | -0.067556 |
| Gaps | -0.095388 | -0.009900 | +0.028606 |
| Neutral gaps | -0.123545 | -0.034319 | +0.008087 |
| Nearest | -0.056620 | -0.118300 | -0.087455 |
| Position partial | +0.060445 | +0.388225 | +0.620070 |
| Online partial | -0.003987 | -0.095248 | -0.120641 |
| Local partial | +0.003346 | -0.044989 | +0.006682 |
| Half partial | -0.005821 | +0.042017 | +0.054333 |
| Displaced partial | +0.703261 | +0.826724 | +0.956758 |
| No depth partial | -0.002488 | -0.015253 | -0.021586 |
| No count partial | +0.008543 | +0.088358 | +0.088918 |
| No disagreement | -0.000770 | +0.017956 | +0.009037 |
| Short partial | -0.011195 | +0.054110 | +0.064776 |
| Exact partial | +0.010594 | +0.004525 | -0.002415 |
| Raw partial | +0.218651 | +0.402789 | +0.354610 |
| Long partial | +0.165824 | -0.015821 | -0.011644 |

## Repeated decisions and forecasts

Compare each method with Partial on the same visit. Equal paths share the full forecast digest. Changed codes count individual disagreements out of 230,400 ticks for support and query separately.

| Rule | Equal support paths | Equal query paths | Changed support codes | Changed query codes |
| --- | ---: | ---: | ---: | ---: |
| Position partial | 0 | 0 | 168,618 | 170,164 |
| Online partial | 0 | 0 | 164,772 | 167,380 |
| Local partial | 0 | 0 | 160,212 | 160,232 |
| Half partial | 0 | 0 | 176,660 | 177,744 |
| Partial | 144 | 144 | 0 | 0 |
| Displaced partial | 0 | 0 | 195,892 | 197,592 |
| No depth partial | 0 | 0 | 146,250 | 145,792 |
| No count partial | 0 | 0 | 147,796 | 146,808 |
| No disagreement | 0 | 0 | 165,706 | 167,226 |
| Short partial | 0 | 0 | 145,024 | 149,926 |
| Exact partial | 0 | 0 | 62,824 | 59,550 |
| Raw partial | 0 | 0 | 197,220 | 197,306 |
| Long partial | 0 | 0 | 178,620 | 177,758 |

Partial reproduced a Base path on 0 of 144 queries. Within visits, 5,414 of 32,976 query forecasts repeated a path. Across support and query, 10,811 of 65,952 forecasts repeated a path.

Seeds eight places apart use the same historical panel. Table digests cover the 576 quantized weights. The counts below compare the eight foreign panels with one another and with Local. Each panel contributes one comparison with Local.

| Home | Unique tables | Unique query paths | Local table matches | Local query path matches |
| --- | ---: | ---: | ---: | ---: |
| Speech | 8 | 8 | 0 | 0 |
| ECG | 8 | 8 | 0 | 0 |
| EEG | 8 | 8 | 0 | 0 |
| Weather | 8 | 8 | 0 | 0 |
| Microscopy | 8 | 8 | 0 | 0 |
| Astronomy | 8 | 8 | 0 | 0 |
| Seismogram | 8 | 8 | 0 | 0 |
| Satellite | 8 | 8 | 0 | 0 |
| Multilingual | 8 | 8 | 0 | 0 |

## Support-selected forecasts

Loss is in raw bits per byte. Lower is better. The first least costly method on the full 200 support bytes remains fixed through all query prefixes. Native contains the original seven methods. Previous contains columns 0–215 including all whole-word transformation controls. Base adds controls 216–219. Full adds Partial to Base. Null adds Displaced to Base. Restricted menus remove the first six native controls and retain the uniform native prediction.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.546621 | 5.940841 | 5.749861 |
| Delayed | 6.412074 | 5.793125 | 5.525894 |
| Transfer | 6.467189 | 6.007565 | 5.850104 |
| Cold | 7.123999 | 6.569515 | 6.355437 |
| Fresh0 | 7.049368 | 6.328708 | 6.028877 |
| Fresh14 | 6.947183 | 6.169324 | 5.814318 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 7.173224 | 6.264789 | 5.950896 |
| Phase | 6.594603 | 6.508090 | 6.329720 |
| Shared | 6.504132 | 6.109724 | 5.920797 |
| Split | 6.287238 | 5.758937 | 5.523782 |
| Xor | 6.342814 | 5.820250 | 5.641039 |
| Sub | 6.632281 | 5.965528 | 5.735870 |
| Add | 6.734544 | 6.473147 | 6.402526 |
| Memory0 | 6.342814 | 5.820250 | 5.641039 |
| Memory1 | 6.721781 | 6.459088 | 6.267464 |
| Memory2 | 6.148173 | 5.715988 | 5.503866 |
| Memory3 | 6.702682 | 6.457624 | 6.358729 |
| Memory4 | 6.430280 | 5.780130 | 5.511365 |
| Memory5 | 6.818255 | 6.502349 | 6.377668 |
| Memory6 | 6.083778 | 5.410466 | 5.215889 |
| Memory7 | 6.633934 | 6.433000 | 6.375015 |
| Memory8 | 6.633934 | 6.433000 | 6.375015 |
| Memory9 | 6.083778 | 5.410466 | 5.215889 |
| Memory10 | 6.818255 | 6.502349 | 6.377668 |
| Memory11 | 6.430280 | 5.780130 | 5.511365 |
| Memory12 | 6.702682 | 6.457624 | 6.358729 |
| Memory13 | 6.148173 | 5.715988 | 5.503866 |
| Memory14 | 6.721781 | 6.459088 | 6.267464 |
| Memory15 | 6.342814 | 5.820250 | 5.641039 |
| Small private | 5.999061 | 5.347843 | 5.106447 |
| Small | 5.977917 | 5.337838 | 5.104089 |
| Uniform | 6.115996 | 5.747056 | 5.617921 |
| Private | 5.975225 | 5.327875 | 5.089491 |
| Adapt | 5.963260 | 5.318395 | 5.081827 |
| Marginal | 6.342814 | 5.820250 | 5.641039 |
| Winner | 6.632969 | 5.620704 | 5.268347 |
| Runner | 6.614002 | 5.721262 | 5.423144 |
| Nearest | 6.129764 | 5.406615 | 5.132857 |
| Half | 6.188707 | 5.533959 | 5.257854 |
| Matching | 6.539062 | 5.871650 | 5.647445 |
| Positive | 6.790752 | 5.660367 | 5.285513 |
| Online | 6.169621 | 5.474082 | 5.183057 |
| Graph | 6.110932 | 5.434947 | 5.172830 |
| Static | 6.319658 | 5.611294 | 5.335730 |
| Refit | 6.295720 | 5.597592 | 5.288203 |
| Arrival | 7.208674 | 6.832810 | 6.791454 |
| Reverse | 5.790233 | 5.490333 | 5.345382 |
| Random | 7.234860 | 6.733376 | 6.723205 |
| Independent | 6.348263 | 5.646628 | 5.368260 |
| Span | 6.315872 | 5.612252 | 5.331991 |
| None | 6.342814 | 5.820250 | 5.641039 |
| One | 6.176016 | 5.531202 | 5.265673 |
| Immediate | 6.201159 | 5.533904 | 5.261982 |
| Threshold | 6.181132 | 5.501163 | 5.244172 |
| Growth | 6.179007 | 5.535555 | 5.268021 |
| Shuffle growth | 6.176943 | 5.531537 | 5.266237 |
| Local growth | 6.167175 | 5.515761 | 5.237415 |
| Random mask | 6.175013 | 5.536796 | 5.270666 |
| Exclusive | 6.178447 | 5.534810 | 5.267474 |
| Hard single | 6.178636 | 5.534442 | 5.269132 |
| Mixture growth | 6.182791 | 5.534889 | 5.265201 |
| Local mixture growth | 6.188106 | 5.510367 | 5.244121 |
| Global change | 6.712868 | 6.529730 | 6.589465 |
| Phase change | 6.342814 | 5.820250 | 5.641039 |
| Suffix change | 6.541104 | 6.166234 | 6.102388 |
| Separate | 6.136958 | 5.501064 | 5.203971 |
| Always merge | 6.136958 | 5.556567 | 5.300016 |
| Validation | 6.136958 | 5.493591 | 5.196647 |
| Distance | 6.136958 | 5.514395 | 5.214451 |
| Merge | 6.136958 | 5.502986 | 5.205871 |
| Shuffle merge | 6.136958 | 5.512117 | 5.227596 |
| Local merge | 6.136958 | 5.502377 | 5.197557 |
| Random pairs | 6.136958 | 5.650060 | 5.488381 |
| No validation | 6.136958 | 5.505714 | 5.208563 |
| No distance | 6.136958 | 5.505078 | 5.208036 |
| Fresh pairs | 6.136958 | 5.489462 | 5.204208 |
| Memoryless age | 6.272934 | 5.791771 | 5.640547 |
| All ages | 7.052371 | 6.284651 | 5.983689 |
| First age | 6.554123 | 5.881568 | 5.662320 |
| Flat hazard | 6.836482 | 6.809542 | 6.871515 |
| Falling | 6.419546 | 6.021545 | 5.817282 |
| Rising | 7.867060 | 8.212502 | 8.482962 |
| Private hazard | 6.334967 | 5.820442 | 5.586272 |
| Duration | 6.323634 | 5.814485 | 5.655852 |
| Shuffle cuts | 6.294052 | 5.814543 | 5.650630 |
| Local duration | 6.378390 | 5.798036 | 5.585574 |
| Scrambled | 6.323597 | 5.814808 | 5.658214 |
| Shared counts | 6.662423 | 6.430285 | 6.457012 |
| Short age | 6.312131 | 5.804222 | 5.649651 |
| Deny | 6.391886 | 5.854603 | 5.603129 |
| Allow | 6.267410 | 5.691926 | 5.444938 |
| Recent | 6.269231 | 5.678230 | 5.411690 |
| Restart | 6.577396 | 6.247009 | 6.126975 |
| No archive | 6.432177 | 5.960586 | 5.679142 |
| Private regime | 6.285628 | 5.618404 | 5.376278 |
| Regime | 6.289423 | 5.664231 | 5.415618 |
| Shuffle reads | 6.325454 | 5.759459 | 5.513820 |
| Local regime | 6.287233 | 5.640817 | 5.421170 |
| Swap identity | 6.288140 | 5.671625 | 5.455863 |
| No fit | 6.290739 | 5.665135 | 5.413573 |
| No lag | 6.282388 | 5.681689 | 5.432231 |
| No size | 6.330905 | 5.767170 | 5.507864 |
| Never commit | 6.859936 | 6.655381 | 6.631124 |
| Delayed commit | 6.282457 | 5.697713 | 5.454981 |
| Positive credit | 6.409455 | 5.819280 | 5.517031 |
| Private commit | 6.359741 | 5.686233 | 5.435674 |
| Consolidate | 6.309482 | 5.717520 | 5.465530 |
| Shuffle credit | 6.332597 | 5.729029 | 5.476362 |
| Local commit | 6.398498 | 5.734943 | 5.513943 |
| No credit | 6.394249 | 5.734660 | 5.481981 |
| No return | 6.307419 | 5.714133 | 5.463707 |
| No size commit | 6.341601 | 5.787840 | 5.532079 |
| Invert credit | 6.365746 | 5.715972 | 5.471296 |
| Duplicate history | 6.267410 | 5.691926 | 5.444938 |
| Always branch | 6.224560 | 5.681975 | 5.414291 |
| Close branch | 6.248048 | 5.698997 | 5.456345 |
| Private branch | 6.226933 | 5.638169 | 5.375149 |
| Branch | 6.237838 | 5.681033 | 5.438473 |
| Shuffle branch | 6.243349 | 5.690063 | 5.441831 |
| Local branch | 6.242835 | 5.668705 | 5.451106 |
| No close | 6.236456 | 5.685943 | 5.430613 |
| No mature | 6.239796 | 5.695162 | 5.433070 |
| Invert close | 6.229832 | 5.689907 | 5.426323 |
| Invert mature | 6.243998 | 5.701112 | 5.442140 |
| Residual base | 6.217411 | 5.666993 | 5.464023 |
| Online matrix | 6.150147 | 5.547039 | 5.312705 |
| Local matrix | 6.010003 | 5.438534 | 5.228890 |
| Retrieval64 | 6.575863 | 6.189897 | 5.989389 |
| Influence | 6.118829 | 5.564622 | 5.334720 |
| Shuffle matrix | 6.173562 | 5.621653 | 5.427116 |
| Diag matrix | 6.142738 | 5.600692 | 5.389696 |
| Nonnegative | 6.112816 | 5.553057 | 5.345875 |
| Transpose matrix | 6.126723 | 5.579025 | 5.347677 |
| Offdiag matrix | 6.182904 | 5.617748 | 5.393888 |
| Erased trace | 6.217411 | 5.666993 | 5.464023 |
| Short trace | 6.190479 | 5.639036 | 5.433817 |
| Flat delta | 5.882481 | 5.769996 | 5.653887 |
| Online delta | 5.733334 | 5.358721 | 5.109470 |
| Local delta | 5.715462 | 5.507189 | 5.321018 |
| Marginal delta | 6.528793 | 6.313798 | 6.311791 |
| Displacement | 5.976807 | 5.786469 | 5.645309 |
| Shuffle delta | 6.470604 | 6.322920 | 6.296054 |
| Unsigned delta | 5.933991 | 5.741110 | 5.606279 |
| High delta | 6.153304 | 5.985208 | 5.868288 |
| Low delta | 7.068218 | 6.850192 | 6.853021 |
| Zero delta | 6.179511 | 6.019348 | 5.974369 |
| Independence | 6.606287 | 6.192673 | 5.995794 |
| Online rank | 6.514823 | 5.945475 | 5.705527 |
| Local rank | 6.353954 | 5.923018 | 5.693487 |
| Fixed rank | 7.703963 | 7.600684 | 7.575279 |
| Copula | 6.617153 | 6.191967 | 6.000722 |
| Shuffle rank | 6.603597 | 6.190419 | 6.000211 |
| Transpose rank | 6.613454 | 6.186416 | 5.996530 |
| High rank | 6.686513 | 6.231706 | 6.034965 |
| Low rank | 6.608322 | 6.208478 | 6.022804 |
| Fixed independence | 8.000000 | 8.000000 | 8.000000 |
| Prefix | 6.169748 | 5.745319 | 5.535176 |
| Online event | 6.142883 | 5.438005 | 5.216234 |
| Local event | 5.981848 | 5.325698 | 5.145872 |
| Recency | 6.213673 | 5.839209 | 5.674373 |
| Novelty | 6.219008 | 5.654125 | 5.453921 |
| Shuffle event | 6.361388 | 5.833371 | 5.612765 |
| Private novelty | 6.280440 | 5.628578 | 5.405087 |
| Private returns | 6.090093 | 5.489306 | 5.283183 |
| Flat event | 6.727157 | 6.110934 | 5.895193 |
| Fair event | 6.209928 | 5.713626 | 5.563439 |
| Direct graph | 6.273941 | 5.693812 | 5.425442 |
| Online graph | 6.292606 | 5.332784 | 4.980817 |
| Local graph | 5.999176 | 5.209450 | 4.894533 |
| Uniform graph | 6.478563 | 5.616623 | 5.310635 |
| Links | 6.155974 | 5.395400 | 5.089569 |
| Rewired | 6.155060 | 5.622051 | 5.410137 |
| No bits | 6.441175 | 5.848258 | 5.503135 |
| No frequency | 6.217408 | 5.528009 | 5.177737 |
| No direct | 6.152570 | 5.436373 | 5.188005 |
| No reverse | 6.126724 | 5.401058 | 5.108645 |
| No peers | 6.152224 | 5.400236 | 5.097362 |
| Shuffle graph | 6.438512 | 5.593316 | 5.276445 |
| Empirical spectrum | 6.888410 | 6.385593 | 6.179336 |
| Online spectrum | 6.048727 | 5.340044 | 5.054001 |
| Local spectrum | 5.975536 | 5.253549 | 5.005980 |
| Neutral spectrum | 6.053592 | 5.419165 | 5.167625 |
| Spectrum | 6.031376 | 5.333971 | 5.100398 |
| Shuffle spectrum | 6.054525 | 5.411402 | 5.160615 |
| No movement | 6.028195 | 5.336812 | 5.105372 |
| No population | 6.046157 | 5.335763 | 5.103769 |
| No long | 6.032081 | 5.330284 | 5.097301 |
| No direct spectrum | 6.031302 | 5.355045 | 5.139584 |
| No bits spectrum | 6.871071 | 6.108210 | 5.744735 |
| Good turing | 6.603320 | 6.091176 | 5.832937 |
| Recency gaps | 8.963921 | 7.508154 | 7.176334 |
| Online gaps | 6.060979 | 5.429576 | 5.220292 |
| Local gaps | 6.039037 | 5.362145 | 5.157068 |
| Neutral gaps | 6.053592 | 5.419165 | 5.167625 |
| Gaps | 6.078340 | 5.446940 | 5.196137 |
| Rotated gaps | 6.073000 | 5.428448 | 5.191727 |
| No relative | 6.065901 | 5.460512 | 5.230184 |
| No spread | 6.079063 | 5.419484 | 5.185930 |
| No age gaps | 6.060023 | 5.382635 | 5.121340 |
| No direct gaps | 6.079333 | 5.502181 | 5.248656 |
| No bits gaps | 6.863244 | 6.272919 | 5.957163 |
| Frequency gaps | 6.936171 | 6.432144 | 6.219277 |
| Uniform analogy | 6.198204 | 5.594272 | 5.295607 |
| Online analogy | 6.078680 | 5.294426 | 4.991307 |
| Local analogy | 5.963454 | 5.183874 | 4.942174 |
| Copy analogy | 6.145730 | 5.470807 | 5.247253 |
| Analogy | 6.098277 | 5.373342 | 5.109546 |
| Displaced analogy | 6.041046 | 5.384264 | 5.121745 |
| No match | 6.085917 | 5.351967 | 5.098079 |
| No votes | 6.079660 | 5.372335 | 5.110220 |
| No support | 6.093465 | 5.371949 | 5.108539 |
| Xor analogy | 6.110483 | 5.480143 | 5.239014 |
| Add analogy | 6.059312 | 5.406838 | 5.143568 |
| Rotated analogy | 6.076124 | 5.370400 | 5.113799 |
| Bits analogy | 6.169748 | 5.745319 | 5.535176 |
| Position partial | 6.238210 | 5.781772 | 5.649652 |
| Online partial | 6.209905 | 5.450323 | 5.157817 |
| Local partial | 6.208011 | 5.479103 | 5.232078 |
| Half partial | 6.235778 | 5.592461 | 5.340614 |
| Partial | 6.211052 | 5.511528 | 5.242993 |
| Displaced partial | 6.873187 | 6.242616 | 6.051588 |
| No depth partial | 6.201692 | 5.499630 | 5.228537 |
| No count partial | 6.219681 | 5.572626 | 5.313336 |
| No disagreement | 6.218658 | 5.543986 | 5.272484 |
| Short partial | 6.200666 | 5.551422 | 5.290433 |
| Exact partial | 6.204538 | 5.515755 | 5.241668 |
| Raw partial | 6.336306 | 5.776939 | 5.504363 |
| Long partial | 6.424701 | 5.692863 | 5.419806 |
| Native | 6.414037 | 5.797225 | 5.529333 |
| Previous | 5.474387 | 4.887277 | 4.594078 |
| Base | 5.474387 | 4.887277 | 4.594078 |
| Full | 5.474387 | 4.887277 | 4.594078 |
| Null | 5.474387 | 4.887277 | 4.594078 |
| Restricted base | 5.474387 | 4.887277 | 4.594078 |
| Restricted full | 5.474387 | 4.887277 | 4.594078 |
| Restricted null | 5.474387 | 4.887277 | 4.594078 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Full vs Null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Null vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted full vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted full vs Restricted null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted null vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Previous vs Native | +2.81078736611 | [+2.72642793922, +2.89493402050] | [+2.72004104105, +2.90132091867] | [+2.32839763053, +3.13933753657] | 16 | 144 |
| Full vs Pool | +3.47355771104 | [+3.42045679692, +3.52648154232] | [+3.40387994049, +3.54305839875] | [+3.01338038084, +3.81694774772] | 16 | 144 |
| Full vs Delayed | +2.80045193831 | [+2.71456941880, +2.88610455838] | [+2.70925822662, +2.89141575056] | [+2.31684412240, +3.12768600059] | 16 | 144 |
| Partial vs Base | -1.95023021820 | [-1.96626666453, -1.93418870248] | [-1.97625443785, -1.92420092916] | [-2.10608172251, -1.72297142672] | 0 | 144 |
| Online partial vs Half partial | +0.54937182680 | [+0.54909051665, +0.54965409175] | [+0.54901707213, +0.54972753627] | [+0.41515096370, +0.62397745226] | 16 | 144 |
| Local partial vs Online partial | -0.22318071506 | [-0.22329538438, -0.22306643363] | [-0.22332522101, -0.22303659700] | [-0.27411072719, -0.07070856222] | 0 | 144 |
| Position partial vs Half partial | -0.92877301605 | [-0.92925021574, -0.92829743056] | [-0.92937438173, -0.92817326457] | [-1.25977269023, -0.64937161753] | 0 | 144 |
| Position partial vs Local partial | -1.25496412779 | [-1.25560892311, -1.25432151358] | [-1.25577669700, -1.25415373969] | [-1.42527656855, -0.98377594358] | 0 | 144 |
| No disagreement vs Half partial | +0.20475432281 | [+0.18853481790, +0.22098304541] | [+0.17841133913, +0.23110652418] | [+0.09288461230, +0.24519102765] | 16 | 144 |
| Displaced partial vs No disagreement | -2.34149654446 | [-2.36324474724, -2.31974646266] | [-2.37679460801, -2.30619660189] | [-2.65258500704, -1.93328978489] | 0 | 144 |
| Short partial vs Exact partial | -0.14655708606 | [-0.18349485161, -0.10955353166] | [-0.20656416275, -0.08648422052] | [-0.18558998047, -0.07851789282] | 0 | 144 |
| Raw partial vs Long partial | -0.25412531770 | [-0.31174769031, -0.19648754025] | [-0.34770826717, -0.16052696339] | [-1.03751890428, +0.70079564334] | 0 | 144 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Base vs Native | +2.81078736611 | [+2.72642793922, +2.89493402050] | [+2.72004104105, +2.90132091867] | [+2.32839763053, +3.13933753657] | 16 | 144 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Full vs Native | +2.81078736611 | [+2.72642793922, +2.89493402050] | [+2.72004104105, +2.90132091867] | [+2.32839763053, +3.13933753657] | 16 | 144 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Null vs Native | +2.81078736611 | [+2.72642793922, +2.89493402050] | [+2.72004104105, +2.90132091867] | [+2.32839763053, +3.13933753657] | 16 | 144 |
| Partial vs Previous | -1.95023021820 | [-1.96626666453, -1.93418870248] | [-1.97625443785, -1.92420092916] | [-2.10608172251, -1.72297142672] | 0 | 144 |
| Partial vs Native | +0.86055714791 | [+0.78124437085, +0.93966222186] | [+0.78385511847, +0.93705147424] | [+0.48049864438, +1.15783258932] | 16 | 144 |
| Partial vs Pool | +1.52332749284 | [+1.47091487573, +1.57556809650] | [+1.45581312216, +1.59066985007] | [+1.16548139469, +1.83544280047] | 16 | 144 |
| Partial vs Delayed | +0.85022172011 | [+0.76840701322, +0.93181159695] | [+0.77067377330, +0.92954483687] | [+0.46894513625, +1.14618105335] | 16 | 144 |
| Partial vs Transfer | +1.82459274669 | [+1.74845849373, +1.90053279185] | [+1.73830063778, +1.91069064780] | [+1.44428339199, +2.14237590558] | 16 | 144 |
| Partial vs Cold | +3.34330650858 | [+3.21229478128, +3.47443127336] | [+3.21683749963, +3.46988855501] | [+2.62354018199, +3.82456783503] | 16 | 144 |
| Partial vs Fresh0 | +2.36187244375 | [+2.26352385440, +2.46025768423] | [+2.28586015730, +2.43792138132] | [+1.87988280594, +2.74068611936] | 16 | 144 |
| Partial vs Fresh14 | +1.71704272438 | [+1.62401445581, +1.81003764132] | [+1.65720806711, +1.77684403002] | [+1.24131958970, +2.06508347172] | 16 | 144 |
| Partial vs Neutral | +8.28582747605 | [+8.27254894182, +8.29911954802] | [+8.26470143925, +8.30696705059] | [+7.24990704492, +9.41862202219] | 16 | 144 |
| Partial vs Top4 | +2.12751121067 | [+2.11481394408, +2.14021131195] | [+2.10692012994, +2.14810512610] | [+1.84240901251, +2.41529134244] | 16 | 144 |
| Partial vs Phase | +3.26601586310 | [+3.25326793917, +3.27876860044] | [+3.24538263794, +3.28665390167] | [+1.95313455033, +3.82404496440] | 16 | 144 |
| Partial vs Shared | +2.03705244131 | [+2.02435805672, +2.04974950338] | [+2.01646358423, +2.05764397586] | [+1.74639401434, +2.38883871943] | 16 | 144 |
| Partial vs Split | +0.84387456483 | [+0.83120235058, +0.85654738285] | [+0.82329949485, +0.86445023859] | [+0.51444667316, +1.13471643145] | 16 | 144 |
| Partial vs Xor | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 | 144 |
| Partial vs Sub | +1.48127689684 | [+1.46859650804, +1.49395899720] | [+1.46069805869, +1.50185744655] | [+0.88946139764, +1.69006741455] | 16 | 144 |
| Partial vs Add | +3.48482582292 | [+3.47206512568, +3.49759171385] | [+3.46418150095, +3.50547533858] | [+2.47861118710, +3.95165687944] | 16 | 144 |
| Partial vs Memory0 | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 | 144 |
| Partial vs Memory1 | +3.07891575590 | [+3.06617798042, +3.09165801960] | [+3.05829125455, +3.09954474547] | [+2.04925596359, +3.48748093894] | 16 | 144 |
| Partial vs Memory2 | +0.78402083088 | [+0.77134895131, +0.79669321019] | [+0.76344569075, +0.80459647076] | [+0.67948995987, +0.88334231050] | 16 | 144 |
| Partial vs Memory3 | +3.35319971199 | [+3.34044681536, +3.36595757355] | [+3.33256218085, +3.37384220806] | [+2.33213422191, +3.81142591700] | 16 | 144 |
| Partial vs Memory4 | +0.80655648273 | [+0.79388448588, +0.81922901849] | [+0.78598137755, +0.82713212682] | [+0.68317324237, +0.92496202537] | 16 | 144 |
| Partial vs Memory5 | +3.41011833553 | [+3.39736210894, +3.42287962596] | [+3.38947791063, +3.43076382428] | [+2.39684468721, +3.86162716669] | 16 | 144 |
| Partial vs Memory6 | -0.08145831064 | [-0.09413366383, -0.06878396189] | [-0.10204260046, -0.06087502526] | [-0.39052661130, +0.19055959420] | 0 | 144 |
| Partial vs Memory7 | +3.40214417184 | [+3.38938841574, +3.41490497792] | [+3.38150415628, +3.42278923739] | [+2.39266336914, +3.85790683620] | 16 | 144 |
| Partial vs Memory8 | +3.40214417184 | [+3.38938841574, +3.41490497792] | [+3.38150415628, +3.42278923739] | [+2.39266336914, +3.85790683620] | 16 | 144 |
| Partial vs Memory9 | -0.08145831064 | [-0.09413366383, -0.06878396189] | [-0.10204260046, -0.06087502526] | [-0.39052661130, +0.19055959420] | 0 | 144 |
| Partial vs Memory10 | +3.41011833553 | [+3.39736210894, +3.42287962596] | [+3.38947791063, +3.43076382428] | [+2.39684468721, +3.86162716669] | 16 | 144 |
| Partial vs Memory11 | +0.80655648273 | [+0.79388448588, +0.81922901849] | [+0.78598137755, +0.82713212682] | [+0.68317324237, +0.92496202537] | 16 | 144 |
| Partial vs Memory12 | +3.35319971199 | [+3.34044681536, +3.36595757355] | [+3.33256218085, +3.37384220806] | [+2.33213422191, +3.81142591700] | 16 | 144 |
| Partial vs Memory13 | +0.78402083088 | [+0.77134895131, +0.79669321019] | [+0.76344569075, +0.80459647076] | [+0.67948995987, +0.88334231050] | 16 | 144 |
| Partial vs Memory14 | +3.07891575590 | [+3.06617798042, +3.09165801960] | [+3.05829125455, +3.09954474547] | [+2.04925596359, +3.48748093894] | 16 | 144 |
| Partial vs Memory15 | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 | 144 |
| Partial vs Small private | -0.41037111428 | [-0.42305186367, -0.39769194098] | [-0.43096286933, -0.38978093533] | [-0.59088056562, -0.18458015710] | 0 | 144 |
| Partial vs Small | -0.41745744900 | [-0.42876926559, -0.40614829096] | [-0.43582553168, -0.39909202487] | [-0.60382603652, -0.18877559381] | 0 | 144 |
| Partial vs Uniform | +1.12679674685 | [+1.11412194422, +1.13947264495] | [+1.10622102311, +1.14737356606] | [+0.86079355060, +1.30175957093] | 16 | 144 |
| Partial vs Private | -0.46133126611 | [-0.47401305220, -0.44865114468] | [-0.48192437409, -0.44073982279] | [-0.60326169070, -0.24933261857] | 0 | 144 |
| Partial vs Adapt | -0.48436502909 | [-0.49486528381, -0.47386646406] | [-0.50141484016, -0.46731690771] | [-0.63167662115, -0.26798670656] | 0 | 144 |
| Partial vs Marginal | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 | 144 |
| Partial vs Winner | +0.07619771249 | [+0.06352415028, +0.08887054426] | [+0.05561622261, +0.09677847193] | [-0.09782814897, +0.33386711954] | 16 | 144 |
| Partial vs Runner | +0.54142041762 | [+0.52874913296, +0.55409178038] | [+0.52084424765, +0.56199666570] | [+0.43069648207, +0.78329592861] | 16 | 144 |
| Partial vs Nearest | -0.33100056073 | [-0.34367980264, -0.31832275696] | [-0.35159031345, -0.31041224615] | [-0.48529196896, -0.11383920725] | 0 | 144 |
| Partial vs Half | +0.04466336689 | [+0.03198948771, +0.05733646082] | [+0.02408135733, +0.06524459120] | [-0.05243273498, +0.20866522482] | 16 | 144 |
| Partial vs Matching | +1.21552739711 | [+1.20285144063, +1.22820460328] | [+1.19495113331, +1.23610491060] | [+0.90670910289, +1.54628235923] | 16 | 144 |
| Partial vs Positive | +0.12778924949 | [+0.11511616135, +0.14046169686] | [+0.10720856628, +0.14836929193] | [-0.03903326351, +0.35475300260] | 16 | 144 |
| Partial vs Online | -0.18013002916 | [-0.19280676564, -0.16745446862] | [-0.20071632806, -0.15954490620] | [-0.30803012871, +0.03994658945] | 0 | 144 |
| Partial vs Graph | -0.21086487083 | [-0.24020778927, -0.18150141017] | [-0.25852376415, -0.16318543529] | [-0.31501302934, -0.06317992116] | 0 | 144 |
| Partial vs Static | +0.27870795045 | [+0.26603593190, +0.29137959052] | [+0.25812931664, +0.29928620578] | [+0.21963709624, +0.37115511687] | 16 | 144 |
| Partial vs Refit | +0.13587218799 | [+0.12319916912, +0.14854458013] | [+0.11529162626, +0.15645212299] | [+0.07880231918, +0.21436741060] | 16 | 144 |
| Partial vs Arrival | +4.65370047597 | [+4.64085514902, +4.66655302809] | [+4.63298061024, +4.67442756687] | [+3.72446087611, +5.28044721158] | 16 | 144 |
| Partial vs Reverse | +0.30771812193 | [+0.29504625480, +0.32038966100] | [+0.28713982905, +0.32829608674] | [-0.35550373937, +0.49712848661] | 16 | 144 |
| Partial vs Random | +4.44858457601 | [+4.43575608505, +4.46141993566] | [+4.42787994192, +4.46929607879] | [+3.77093562449, +5.04733948809] | 16 | 144 |
| Partial vs Independent | +0.37647360261 | [+0.36321166886, +0.38974017096] | [+0.35493576837, +0.39801607144] | [+0.32030580178, +0.47794589154] | 16 | 144 |
| Partial vs Span | +0.26747084194 | [+0.25528923829, +0.27965787717] | [+0.24768680467, +0.28726031078] | [+0.22219217487, +0.35572624318] | 16 | 144 |
| Partial vs None | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 | 144 |
| Partial vs One | +0.06816251826 | [+0.05548887724, +0.08083541487] | [+0.04758089788, +0.08874339423] | [-0.03365417155, +0.27273001013] | 16 | 144 |
| Partial vs Immediate | +0.05706896080 | [+0.04439520878, +0.06974194914] | [+0.03648715810, +0.07764999983] | [-0.04168025676, +0.25382108030] | 16 | 144 |
| Partial vs Threshold | +0.00354405927 | [-0.00913026422, +0.01621752605] | [-0.01703865824, +0.02412592007] | [-0.10604801591, +0.22181000798] | 10 | 144 |
| Partial vs Growth | +0.07521950630 | [+0.05978928496, +0.09064407437] | [+0.05016275559, +0.10027060374] | [-0.02146949311, +0.27998673892] | 16 | 144 |
| Partial vs Shuffle growth | +0.06985721271 | [+0.05370412440, +0.08600546551] | [+0.04799542610, +0.09171416381] | [-0.03160367876, +0.27565288972] | 16 | 144 |
| Partial vs Local growth | -0.01676457393 | [-0.02943912981, -0.00409091006] | [-0.03734765376, +0.00381761389] | [-0.12026903173, +0.19899453222] | 4 | 144 |
| Partial vs Random mask | +0.08316691121 | [+0.06319080922, +0.10314523041] | [+0.05072522782, +0.11561081180] | [-0.01893968981, +0.28901493448] | 16 | 144 |
| Partial vs Exclusive | +0.07357589329 | [+0.05869691161, +0.08844896547] | [+0.04941443117, +0.09773144592] | [-0.02301719808, +0.27829317853] | 16 | 144 |
| Partial vs Hard single | +0.07855749681 | [+0.06095559405, +0.09616158261] | [+0.04997150408, +0.10714567259] | [-0.02507979148, +0.28407181130] | 16 | 144 |
| Partial vs Mixture growth | +0.06674471264 | [+0.04617424191, +0.08734709703] | [+0.03332850115, +0.10019283779] | [-0.03352935770, +0.28075119548] | 16 | 144 |
| Partial vs Local mixture growth | +0.00339114926 | [-0.00928317595, +0.01606461749] | [-0.01719157095, +0.02397301249] | [-0.09754948281, +0.19996330977] | 10 | 144 |
| Partial vs Global change | +4.04664779471 | [+4.03384985283, +4.05945190671] | [+4.02597057452, +4.06733118502] | [+3.80474832352, +4.60475962267] | 16 | 144 |
| Partial vs Phase change | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 | 144 |
| Partial vs Suffix change | +2.58279906002 | [+2.57008472788, +2.59551701815] | [+2.56219427040, +2.60340747564] | [+2.31951446168, +2.92972706714] | 16 | 144 |
| Partial vs Separate | -0.11727700065 | [-0.12995283264, -0.10460223536] | [-0.13786199694, -0.09669307106] | [-0.28675660348, +0.08795552347] | 0 | 144 |
| Partial vs Always merge | +0.17137574326 | [+0.15870301258, +0.18404790891] | [+0.15079569943, +0.19195522206] | [+0.01091905162, +0.35716618273] | 16 | 144 |
| Partial vs Validation | -0.13928754611 | [-0.15196368552, -0.12661251165] | [-0.15987298944, -0.11870320773] | [-0.31061359579, +0.06523704787] | 0 | 144 |
| Partial vs Distance | -0.08577812622 | [-0.09845353575, -0.07310372865] | [-0.10636249987, -0.06519476453] | [-0.27554828768, +0.10460139025] | 0 | 144 |
| Partial vs Merge | -0.11156497130 | [-0.12676334596, -0.09638366159] | [-0.13624160110, -0.08690540645] | [-0.28273736281, +0.08864357920] | 0 | 144 |
| Partial vs Shuffle merge | -0.04627243282 | [-0.08249617929, -0.01002325221] | [-0.08875323116, -0.00376620035] | [-0.21512105664, +0.14828470855] | 4 | 144 |
| Partial vs Local merge | -0.13655203789 | [-0.14922813854, -0.12387703743] | [-0.15713742512, -0.11596775085] | [-0.31692351056, +0.06124073530] | 0 | 144 |
| Partial vs Random pairs | +0.73748201729 | [+0.55494265572, +0.91971640894] | [+0.44113512853, +1.03352393613] | [+0.56733702156, +0.88015003550] | 16 | 144 |
| Partial vs No validation | -0.10347606062 | [-0.11701929588, -0.08995130481] | [-0.12546432251, -0.08150627819] | [-0.27304910635, +0.09576857087] | 0 | 144 |
| Partial vs No distance | -0.10505854531 | [-0.12950404297, -0.08065027914] | [-0.14474614196, -0.06540818015] | [-0.27357448343, +0.09812706121] | 0 | 144 |
| Partial vs Fresh pairs | -0.11656245263 | [-0.12923827481, -0.10388769591] | [-0.13714743458, -0.09597853615] | [-0.27987568028, +0.10615603129] | 0 | 144 |
| Partial vs Memoryless age | +1.19479619880 | [+1.18212052653, +1.20747308473] | [+1.17422007550, +1.21537353575] | [+0.87767344191, +1.40100087364] | 16 | 144 |
| Partial vs All ages | +2.22606563310 | [+2.21336503446, +2.23876923772] | [+2.20547194091, +2.24666233127] | [+1.91701833384, +2.48647859325] | 16 | 144 |
| Partial vs First age | +1.26023210382 | [+1.24755550415, +1.27291003088] | [+1.23965550733, +1.28081002770] | [+0.93412123190, +1.53486237330] | 16 | 144 |
| Partial vs Flat hazard | +4.89431286237 | [+4.88144671828, +4.90718664980] | [+4.87357406274, +4.91505930534] | [+4.64908749240, +5.27821390210] | 16 | 144 |
| Partial vs Falling | +1.72595154320 | [+1.71326578008, +1.73863944311] | [+1.70536906673, +1.74653615646] | [+1.35429201457, +1.94548343554] | 16 | 144 |
| Partial vs Rising | +9.73730813124 | [+9.72378848995, +9.75084383290] | [+9.71594966146, +9.75868266140] | [+8.62543108941, +10.63196791290] | 16 | 144 |
| Partial vs Private hazard | +1.03167904881 | [+1.01900530172, +1.04435372606] | [+1.01110372635, +1.05225530143] | [+0.74925897494, +1.26575107030] | 16 | 144 |
| Partial vs Duration | +1.24079415011 | [+1.19975722395, +1.28182669003] | [+1.17415488443, +1.30742902954] | [+0.91743160735, +1.43688114986] | 16 | 144 |
| Partial vs Shuffle cuts | +1.22509940182 | [+1.19447635356, +1.25570719319] | [+1.17704326446, +1.27314028230] | [+0.90332472072, +1.42004843762] | 16 | 144 |
| Partial vs Local duration | +1.02958134493 | [+1.01690761901, +1.04225599738] | [+1.00900602925, +1.05015758713] | [+0.69206491496, +1.27649361805] | 16 | 144 |
| Partial vs Scrambled | +1.24789402293 | [+1.19209463727, +1.30369285287] | [+1.15727864962, +1.33850884052] | [+0.92193624416, +1.44615291695] | 16 | 144 |
| Partial vs Shared counts | +3.64857544640 | [+3.32123703219, +3.97594663159] | [+3.11697459140, +4.18020907238] | [+3.45632724718, +4.16485303489] | 16 | 144 |
| Partial vs Short age | +1.22215668954 | [+1.19096272887, +1.25334840385] | [+1.17150256922, +1.27280856351] | [+0.89951838442, +1.43164935696] | 16 | 144 |
| Partial vs Deny | +1.08234167481 | [+1.06966738887, +1.09501697896] | [+1.06176616150, +1.10291820633] | [+0.90709116872, +1.32078165189] | 16 | 144 |
| Partial vs Allow | +0.60691902737 | [+0.59424770251, +0.61959054417] | [+0.58634325329, +0.62749499339] | [+0.34443656368, +0.77441179037] | 16 | 144 |
| Partial vs Recent | +0.50699812220 | [+0.49432682296, +0.51966943972] | [+0.48642170923, +0.52757455346] | [+0.32102579900, +0.66215620280] | 16 | 144 |
| Partial vs Restart | +2.65669247372 | [+2.64397496968, +2.66941373218] | [+2.63608506339, +2.67730363846] | [+2.35986835724, +3.03857844554] | 16 | 144 |
| Partial vs No archive | +1.31078837011 | [+1.29811099313, +1.32346716234] | [+1.29021134845, +1.33136680701] | [+1.02928955697, +1.57969938506] | 16 | 144 |
| Partial vs Private regime | +0.40056988287 | [+0.38789838293, +0.41324121613] | [+0.37999256629, +0.42114703277] | [+0.26033442980, +0.54336239325] | 16 | 144 |
| Partial vs Regime | +0.51880342388 | [+0.47737736289, +0.56022085963] | [+0.45153110556, +0.58606711696] | [+0.37014481172, +0.66123141703] | 16 | 144 |
| Partial vs Shuffle reads | +0.81393472283 | [+0.69640184800, +0.93117873414] | [+0.67557739289, +0.95200318925] | [+0.60378191383, +0.97897792385] | 16 | 144 |
| Partial vs Local regime | +0.53548898208 | [+0.52281769666, +0.54816033529] | [+0.51491277195, +0.55606526000] | [+0.36901043092, +0.69891958078] | 16 | 144 |
| Partial vs Swap identity | +0.63975464309 | [+0.56848361844, +0.71095987329] | [+0.52403212198, +0.75541136974] | [+0.43467903876, +0.79711259972] | 16 | 144 |
| Partial vs No fit | +0.51265537437 | [+0.47553343102, +0.54976138714] | [+0.45237523047, +0.57291958769] | [+0.36327218614, +0.65432444803] | 16 | 144 |
| Partial vs No lag | +0.56873128428 | [+0.53319343968, +0.60428279865] | [+0.51101453919, +0.62646169914] | [+0.33826324910, +0.73148160929] | 16 | 144 |
| Partial vs No size | +0.79603572880 | [+0.69109939238, +0.90079822564] | [+0.62567491371, +0.96622270431] | [+0.65348363784, +0.97067177802] | 16 | 144 |
| Partial vs Never commit | +4.17184894191 | [+4.15904183195, +4.18466243959] | [+4.15116352855, +4.19254074299] | [+3.49125955495, +4.86902278653] | 16 | 144 |
| Partial vs Delayed commit | +0.63710145453 | [+0.62443008117, +0.64977307229] | [+0.61652583355, +0.65767731991] | [+0.37523106855, +0.80439299805] | 16 | 144 |
| Partial vs Positive credit | +0.82358434822 | [+0.81091225576, +0.83625700919] | [+0.80300926261, +0.84416000234] | [+0.52094882326, +0.99756947727] | 16 | 144 |
| Partial vs Private commit | +0.57907695509 | [+0.56640565821, +0.59174839553] | [+0.55850102338, +0.59965303036] | [+0.30449686826, +0.78812146513] | 16 | 144 |
| Partial vs Consolidate | +0.66880533263 | [+0.65144234000, +0.68618058480] | [+0.64060650925, +0.69701641555] | [+0.40747886044, +0.82148890411] | 16 | 144 |
| Partial vs Shuffle credit | +0.70136026069 | [+0.67102961355, +0.73168830976] | [+0.65762586132, +0.74509206198] | [+0.43737412473, +0.85699263470] | 16 | 144 |
| Partial vs Local commit | +0.81430421342 | [+0.80163217381, +0.82697680541] | [+0.79372911788, +0.83487986134] | [+0.44202171746, +1.06172058942] | 16 | 144 |
| Partial vs No credit | +0.71824814657 | [+0.68557300049, +0.75095313362] | [+0.66517621330, +0.77134992081] | [+0.44853411703, +0.89226091848] | 16 | 144 |
| Partial vs No return | +0.66332791226 | [+0.64601429991, +0.68065750545] | [+0.63520803198, +0.69146377339] | [+0.40140855308, +0.82018727284] | 16 | 144 |
| Partial vs No size commit | +0.86881062607 | [+0.65155402597, +1.08620366342] | [+0.51594589013, +1.22181179926] | [+0.61072454353, +1.04338357627] | 16 | 144 |
| Partial vs Invert credit | +0.68613399602 | [+0.66692654004, +0.70536067980] | [+0.65493747171, +0.71734974813] | [+0.41814116428, +0.85276897164] | 16 | 144 |
| Partial vs Duplicate history | +0.60691902737 | [+0.59424770251, +0.61959054417] | [+0.58634325329, +0.62749499339] | [+0.34443656368, +0.77441179037] | 16 | 144 |
| Partial vs Always branch | +0.51481441188 | [+0.50214311811, +0.52748573751] | [+0.49423805619, +0.53539079943] | [+0.35038299597, +0.66972623191] | 16 | 144 |
| Partial vs Close branch | +0.64120145081 | [+0.62853006940, +0.65387308374] | [+0.62062584919, +0.66177730395] | [+0.46390139832, +0.81251482426] | 16 | 144 |
| Partial vs Private branch | +0.39717628153 | [+0.38450477132, +0.40984761915] | [+0.37659893235, +0.41775345813] | [+0.21580869661, +0.53840308648] | 16 | 144 |
| Partial vs Branch | +0.58749076807 | [+0.55213358728, +0.62288149291] | [+0.53006154825, +0.64495353195] | [+0.39589483342, +0.75199507962] | 16 | 144 |
| Partial vs Shuffle branch | +0.59758273021 | [+0.57011367032, +0.62509084260] | [+0.56018768338, +0.63501682954] | [+0.40890443769, +0.76331079708] | 16 | 144 |
| Partial vs Local branch | +0.62545624192 | [+0.61278488952, +0.63812781849] | [+0.60488056407, +0.64603214394] | [+0.47406450278, +0.79482606954] | 16 | 144 |
| Partial vs No close | +0.56386836037 | [+0.52600747955, +0.60178921396] | [+0.50236466533, +0.62543202817] | [+0.35453696001, +0.72527751826] | 16 | 144 |
| Partial vs No mature | +0.57125127935 | [+0.54318398991, +0.59932336553] | [+0.52566983981, +0.61683751564] | [+0.37520762814, +0.73376315536] | 16 | 144 |
| Partial vs Invert close | +0.55097355212 | [+0.51695415924, +0.58500928186] | [+0.49572218806, +0.60624125304] | [+0.36973389561, +0.71098950762] | 16 | 144 |
| Partial vs Invert mature | +0.59851103102 | [+0.54338955460, +0.65363280249] | [+0.50899466741, +0.68802768968] | [+0.40622506006, +0.76426522457] | 16 | 144 |
| Partial vs Residual base | +0.66427799945 | [+0.65160656623, +0.67694972430] | [+0.64370250047, +0.68485379005] | [+0.31211135962, +1.04376796565] | 16 | 144 |
| Partial vs Online matrix | +0.20950996534 | [+0.19683751506, +0.22218191687] | [+0.18893044928, +0.23008898265] | [-0.11998301494, +0.53262821852] | 16 | 144 |
| Partial vs Local matrix | -0.04238493378 | [-0.05505979503, -0.02971100907] | [-0.06296848264, -0.02180232146] | [-0.33185990427, +0.24976096011] | 0 | 144 |
| Partial vs Retrieval64 | +2.24319797599 | [+2.23049677769, +2.25590221005] | [+2.22260380975, +2.26379517799] | [+1.96178861606, +2.62814142393] | 16 | 144 |
| Partial vs Influence | +0.27567447065 | [+0.24781294641, +0.30357055346] | [+0.23041700840, +0.32096649147] | [-0.03424057539, +0.60445757623] | 16 | 144 |
| Partial vs Shuffle matrix | +0.55335682308 | [+0.52522281970, +0.58152640891] | [+0.51655857203, +0.59019065659] | [+0.23742452816, +0.90724613460] | 16 | 144 |
| Partial vs Diag matrix | +0.44089554803 | [+0.42575096728, +0.45603905465] | [+0.41630224150, +0.46548778044] | [+0.13280766590, +0.79730814925] | 16 | 144 |
| Partial vs Nonnegative | +0.30919931540 | [+0.28772051250, +0.33070005452] | [+0.27431140351, +0.34410916350] | [-0.00637784770, +0.64148276557] | 16 | 144 |
| Partial vs Transpose matrix | +0.31461472638 | [+0.29136698660, +0.33788069988] | [+0.27685526255, +0.35239242394] | [+0.00696411129, +0.64288495476] | 16 | 144 |
| Partial vs Offdiag matrix | +0.45349459158 | [+0.43061597034, +0.47641332197] | [+0.41632808312, +0.49070120919] | [+0.14614604005, +0.79958193461] | 16 | 144 |
| Partial vs Erased trace | +0.66427799945 | [+0.65160656623, +0.67694972430] | [+0.64370250047, +0.68485379005] | [+0.31211135962, +1.04376796565] | 16 | 144 |
| Partial vs Short trace | +0.57349750252 | [+0.56264480680, +0.58435574905] | [+0.55587357193, +0.59112698392] | [+0.22953771127, +0.94220744380] | 16 | 144 |
| Partial vs Flat delta | +1.23488920598 | [+1.22221297603, +1.24756671929] | [+1.21431280308, +1.25546689223] | [+0.82753131429, +1.51432014880] | 16 | 144 |
| Partial vs Online delta | -0.40128675693 | [-0.41396732717, -0.38860774700] | [-0.42187827633, -0.38069679784] | [-0.69531997454, -0.21265613897] | 0 | 144 |
| Partial vs Local delta | +0.23449483680 | [+0.22182255387, +0.24716666441] | [+0.21391565050, +0.25507356777] | [-0.37852555234, +0.59430652175] | 16 | 144 |
| Partial vs Marginal delta | +3.21213460310 | [+3.13267858203, +3.29163693637] | [+3.08309546439, +3.34122005401] | [+2.75002379269, +3.65569254480] | 16 | 144 |
| Partial vs Displacement | +1.20910977248 | [+1.14254493476, +1.27565024290] | [+1.10101870428, +1.31717647337] | [+0.87346018584, +1.48169954361] | 16 | 144 |
| Partial vs Shuffle delta | +3.16483756578 | [+2.90066939503, +3.42915242947] | [+2.83066954588, +3.49915227861] | [+2.71543999085, +3.57560521765] | 16 | 144 |
| Partial vs Unsigned delta | +1.09180938513 | [+1.03688937258, +1.14670361761] | [+1.00262977611, +1.18096321407] | [+0.76821611856, +1.36564536798] | 16 | 144 |
| Partial vs High delta | +1.87924187075 | [+1.80075873968, +1.95765011709] | [+1.75181344049, +2.00659541628] | [+1.17244531544, +2.23904823146] | 16 | 144 |
| Partial vs Low delta | +4.83873100013 | [+4.81061688264, +4.86684885624] | [+4.79314350981, +4.88432222906] | [+4.10743291403, +5.49012825915] | 16 | 144 |
| Partial vs Zero delta | +2.19805499354 | [+2.05998078331, +2.33618670978] | [+1.97380836617, +2.42235912692] | [+1.72441471050, +2.42482425133] | 16 | 144 |
| Partial vs Independence | +2.26244465186 | [+2.24974277267, +2.27514960026] | [+2.24184994597, +2.28304242696] | [+1.74542418003, +2.98483955011] | 16 | 144 |
| Partial vs Online rank | +1.39008663736 | [+1.37740793443, +1.40276689335] | [+1.36950884424, +1.41066598354] | [+0.99380445857, +1.98537349564] | 16 | 144 |
| Partial vs Local rank | +1.35390235844 | [+1.34122427672, +1.36658193035] | [+1.33332493319, +1.37448127387] | [+0.92745473920, +1.95670002470] | 16 | 144 |
| Partial vs Fixed rank | +7.00938279447 | [+6.92640675935, +7.09234440079] | [+6.87468467446, +7.14406648568] | [+5.89723700858, +7.96844320956] | 16 | 144 |
| Partial vs Copula | +2.27725529220 | [+2.24314480074, +2.31133385036] | [+2.22188320301, +2.33259544809] | [+1.77161627984, +2.99278043951] | 16 | 144 |
| Partial vs Shuffle rank | +2.27572162331 | [+2.24490308526, +2.30649291069] | [+2.23387590704, +2.31752008891] | [+1.76789559908, +2.99143187606] | 16 | 144 |
| Partial vs Transpose rank | +2.26465726885 | [+2.23506500973, +2.29422838562] | [+2.21662111312, +2.31267228224] | [+1.75753795189, +2.98204066328] | 16 | 144 |
| Partial vs High rank | +2.38017074677 | [+2.35682067105, +2.40349753710] | [+2.34227857161, +2.41803963654] | [+1.85190579504, +3.10443132261] | 16 | 144 |
| Partial vs Low rank | +2.34362159445 | [+2.32553079311, +2.36171415524] | [+2.31426769314, +2.37297725521] | [+1.83704577253, +3.06617819521] | 16 | 144 |
| Partial vs Fixed independence | +8.28582747605 | [+8.27254894182, +8.29911954802] | [+8.26470143925, +8.30696705059] | [+7.24990704492, +9.41862202219] | 16 | 144 |
| Partial vs Prefix | +0.87811801780 | [+0.86544557863, +0.89079112026] | [+0.85754295521, +0.89869374368] | [+0.64930953590, +0.99796202390] | 16 | 144 |
| Partial vs Online event | -0.08042055685 | [-0.09309589658, -0.06774621977] | [-0.10100482660, -0.05983728975] | [-0.31870671911, +0.22667372953] | 0 | 144 |
| Partial vs Local event | -0.29188454800 | [-0.30456309502, -0.27920737115] | [-0.31247336092, -0.27129710525] | [-0.54696830449, -0.01227628112] | 0 | 144 |
| Partial vs Recency | +1.29645686071 | [+1.28377970947, +1.30913540231] | [+1.27587996486, +1.31703514692] | [+0.95510620857, +1.55371663927] | 16 | 144 |
| Partial vs Novelty | +0.63391593061 | [+0.59215495858, +0.67573385355] | [+0.56607958639, +0.70180922574] | [+0.23841057649, +0.94050653990] | 16 | 144 |
| Partial vs Shuffle event | +1.11130076841 | [+1.05781007670, +1.16489304636] | [+1.04334983220, +1.17935329087] | [+0.73403584940, +1.39285451855] | 16 | 144 |
| Partial vs Private novelty | +0.48715171657 | [+0.46515419263, +0.50918119432] | [+0.45141891144, +0.52291647551] | [+0.09123429071, +0.76572056814] | 16 | 144 |
| Partial vs Private returns | +0.12078430596 | [+0.08801930306, +0.15357298743] | [+0.06756688005, +0.17402541044] | [-0.12738679479, +0.46282695835] | 16 | 144 |
| Partial vs Flat event | +1.96010371256 | [+1.88530130331, +2.03496397292] | [+1.83861155328, +2.08165372296] | [+1.51459134733, +2.43298542976] | 16 | 144 |
| Partial vs Fair event | +0.96305997453 | [+0.95038687237, +0.97573388761] | [+0.94248482742, +0.98363593256] | [+0.59750694381, +1.25672205787] | 16 | 144 |
| Partial vs Direct graph | +0.54832805144 | [+0.53565676674, +0.56099942624] | [+0.52775192733, +0.56890426566] | [+0.24415032740, +0.71933721485] | 16 | 144 |
| Partial vs Online graph | -0.78793583118 | [-0.80062553811, -0.77524835653] | [-0.80853885949, -0.76733503515] | [-0.98854743887, -0.42735574047] | 0 | 144 |
| Partial vs Local graph | -1.04725239919 | [-1.05994996618, -1.03455751517] | [-1.06786484197, -1.02664263938] | [-1.24380410492, -0.70199502524] | 0 | 144 |
| Partial vs Uniform graph | +0.20328836286 | [+0.19061586890, +0.21596034726] | [+0.18270876271, +0.22386745345] | [-0.20447882601, +0.68580759450] | 16 | 144 |
| Partial vs Links | -0.46109499444 | [-0.46992135602, -0.45227527745] | [-0.47542478538, -0.44677184808] | [-0.61832379503, -0.09763433154] | 0 | 144 |
| Partial vs Rewired | +0.50232999067 | [+0.47468592705, +0.52999100228] | [+0.45743171560, +0.54724521374] | [+0.16605657872, +0.89654513543] | 16 | 144 |
| Partial vs No bits | +0.78182328097 | [+0.75586818667, +0.80778886244] | [+0.73967124511, +0.82398580400] | [+0.49087760767, +1.15666357291] | 16 | 144 |
| Partial vs No frequency | -0.19611721321 | [-0.20226076948, -0.18997619748] | [-0.20609294659, -0.18614402037] | [-0.32893542167, +0.10465169578] | 0 | 144 |
| Partial vs No direct | -0.16525884296 | [-0.18472289291, -0.14578543136] | [-0.19687107406, -0.13363725021] | [-0.38583317846, +0.21444686468] | 0 | 144 |
| Partial vs No reverse | -0.40376626223 | [-0.41406473304, -0.39347918858] | [-0.42048595833, -0.38705796329] | [-0.61172118011, -0.00209182999] | 0 | 144 |
| Partial vs No peers | -0.43767411354 | [-0.44750635678, -0.42784631888] | [-0.45363850901, -0.42171416664] | [-0.59186741327, -0.06704019419] | 0 | 144 |
| Partial vs Shuffle graph | +0.10053434961 | [-0.00018435908, +0.20118963221] | [-0.01375173718, +0.21475701030] | [-0.23983288851, +0.51817435159] | 13 | 144 |
| Partial vs Empirical spectrum | +2.81405786979 | [+2.80133323734, +2.82678653015] | [+2.79344451046, +2.83467525704] | [+2.20458068219, +3.54854073949] | 16 | 144 |
| Partial vs Online spectrum | -0.56799088891 | [-0.58067501891, -0.55530860894] | [-0.58858699895, -0.54739662890] | [-0.79479564400, -0.20808043234] | 0 | 144 |
| Partial vs Local spectrum | -0.71231169463 | [-0.72499937113, -0.69962611899] | [-0.73291223371, -0.69171325641] | [-0.91044011340, -0.34045192780] | 0 | 144 |
| Partial vs Neutral spectrum | -0.22650899560 | [-0.23918645203, -0.21383279571] | [-0.24709630707, -0.20592294066] | [-0.51533001570, +0.07992269157] | 0 | 144 |
| Partial vs Spectrum | -0.42855005885 | [-0.44697092349, -0.41011864918] | [-0.45846778496, -0.39862178771] | [-0.64426555762, -0.09256186968] | 0 | 144 |
| Partial vs Shuffle spectrum | -0.24757711111 | [-0.30625483252, -0.18892627906] | [-0.30913721547, -0.18604389611] | [-0.51717276124, +0.07158194520] | 0 | 144 |
| Partial vs No movement | -0.41360358463 | [-0.43269588019, -0.39449412112] | [-0.44461387004, -0.38257613127] | [-0.65745514783, -0.03561434769] | 0 | 144 |
| Partial vs No population | -0.41842115208 | [-0.43965204236, -0.39718430174] | [-0.45290105198, -0.38393529212] | [-0.64604123176, -0.07202146855] | 0 | 144 |
| Partial vs No long | -0.43785734350 | [-0.45683459401, -0.41887962742] | [-0.46867552280, -0.40703869862] | [-0.65460612557, -0.09562378238] | 0 | 144 |
| Partial vs No direct spectrum | -0.31078113895 | [-0.32782253467, -0.29373028292] | [-0.33845866073, -0.28309415686] | [-0.49711621389, +0.01524437758] | 0 | 144 |
| Partial vs No bits spectrum | +1.50792095374 | [+1.49104363730, +1.52478613339] | [+1.48052759586, +1.53530217482] | [+0.99630345257, +1.92741630770] | 16 | 144 |
| Partial vs Good turing | +1.77300155222 | [+1.76031461362, +1.78569070938] | [+1.75241823681, +1.79358708620] | [+1.15466683514, +2.33978680853] | 16 | 144 |
| Partial vs Recency gaps | +5.81040591513 | [+5.79745006581, +5.82337099995] | [+5.78958454914, +5.83123651662] | [+5.30380857814, +6.31968108701] | 16 | 144 |
| Partial vs Online gaps | -0.06822505010 | [-0.08090023313, -0.05555084850] | [-0.08880908550, -0.04764199614] | [-0.34798054703, +0.19596724898] | 0 | 144 |
| Partial vs Local gaps | -0.25823700095 | [-0.27091497560, -0.24556033799] | [-0.27882503028, -0.23765028331] | [-0.52705762260, +0.03582610801] | 0 | 144 |
| Partial vs Neutral gaps | -0.22650899560 | [-0.23918645203, -0.21383279571] | [-0.24709630707, -0.20592294066] | [-0.51533001570, +0.07992269157] | 0 | 144 |
| Partial vs Gaps | -0.14082006407 | [-0.15275122975, -0.12890348988] | [-0.16019150987, -0.12146320976] | [-0.33663968535, +0.10785522302] | 0 | 144 |
| Partial vs Rotated gaps | -0.15407415561 | [-0.16733021372, -0.14080758802] | [-0.17560502824, -0.13253277350] | [-0.35330218197, +0.09310643381] | 0 | 144 |
| Partial vs No relative | -0.03849471426 | [-0.04691736764, -0.03007519551] | [-0.05217204249, -0.02482052066] | [-0.30449741233, +0.25519084488] | 0 | 144 |
| Partial vs No spread | -0.17149435388 | [-0.20044573594, -0.14257569647] | [-0.21850083776, -0.12452059465] | [-0.35676114861, +0.08376874145] | 0 | 144 |
| Partial vs No age gaps | -0.36561228239 | [-0.38583067896, -0.34538470818] | [-0.39844901507, -0.33276637207] | [-0.50304657699, -0.17498538512] | 0 | 144 |
| Partial vs No direct gaps | +0.01701976270 | [+0.00519404244, +0.02883110462] | [-0.00218061029, +0.03620575734] | [-0.13522428783, +0.23700624279] | 14 | 144 |
| Partial vs No bits gaps | +2.14634465331 | [+2.13055519201, +2.16214322610] | [+2.12072444745, +2.17197397066] | [+1.61467885494, +2.58331040807] | 16 | 144 |
| Partial vs Frequency gaps | +2.93409367207 | [+2.92136326095, +2.94682831971] | [+2.91347543855, +2.95471614212] | [+2.32127412495, +3.68085727583] | 16 | 144 |
| Partial vs Uniform analogy | +0.15812365164 | [+0.14545081645, +0.17079589877] | [+0.13754341750, +0.17870329773] | [-0.03642973743, +0.32850521373] | 16 | 144 |
| Partial vs Online analogy | -0.75640969686 | [-0.76909854297, -0.74372302825] | [-0.77701167339, -0.73580989783] | [-0.96362599629, -0.44899298965] | 0 | 144 |
| Partial vs Local analogy | -0.90407386768 | [-0.91676692306, -0.89138324644] | [-0.92468094419, -0.88346922531] | [-1.12858357213, -0.58105867130] | 0 | 144 |
| Partial vs Copy analogy | +0.01280312947 | [+0.00012890909, +0.02547650923] | [-0.00777942563, +0.03338484395] | [-0.22924238082, +0.49165805438] | 12 | 144 |
| Partial vs Analogy | -0.40105640816 | [-0.41702528485, -0.38510487756] | [-0.42698345842, -0.37514670399] | [-0.64779338649, -0.06968735810] | 0 | 144 |
| Partial vs Displaced analogy | -0.36439473169 | [-0.38414137839, -0.34467144305] | [-0.39645531522, -0.33235750622] | [-0.60817191833, -0.04094560074] | 0 | 144 |
| Partial vs No match | -0.43552085562 | [-0.44991276945, -0.42114579026] | [-0.45888680278, -0.41217175693] | [-0.67698833846, -0.11084802538] | 0 | 144 |
| Partial vs No votes | -0.39903322910 | [-0.41312302045, -0.38494796784] | [-0.42191261287, -0.37615837542] | [-0.65378713330, -0.03316670243] | 0 | 144 |
| Partial vs No support | -0.40408277307 | [-0.42495088006, -0.38323205277] | [-0.43796632782, -0.37021660501] | [-0.64717006741, -0.07983999775] | 0 | 144 |
| Partial vs Xor analogy | -0.01195982879 | [-0.05637879552, +0.03247984657] | [-0.08410229785, +0.06020334889] | [-0.18603463487, +0.32884624182] | 8 | 144 |
| Partial vs Add analogy | -0.29880934941 | [-0.32160994395, -0.27598983011] | [-0.33584286704, -0.26175690702] | [-0.55163827539, +0.02208109943] | 0 | 144 |
| Partial vs Rotated analogy | -0.38827706415 | [-0.40431976951, -0.37225379270] | [-0.41432343438, -0.36225012783] | [-0.62966315692, -0.07243437572] | 0 | 144 |
| Partial vs Bits analogy | +0.87811801780 | [+0.86544557863, +0.89079112026] | [+0.85754295521, +0.89869374368] | [+0.64930953590, +0.99796202390] | 16 | 144 |
| Partial vs Position partial | +1.22215948892 | [+1.20948343965, +1.23483679942] | [+1.20158317833, +1.24273706073] | [+0.91028966729, +1.38808702876] | 16 | 144 |
| Partial vs Online partial | -0.25598535393 | [-0.26866329111, -0.24330872452] | [-0.27657333164, -0.23539868399] | [-0.29752885758, -0.15641006184] | 0 | 144 |
| Partial vs Local partial | -0.03280463887 | [-0.04547938433, -0.02013081329] | [-0.05338801078, -0.01222218684] | [-0.09134944425, +0.05963568606] | 0 | 144 |
| Partial vs Half partial | +0.29338647287 | [+0.28071453312, +0.30605805965] | [+0.27280801370, +0.31396457907] | [+0.12626751582, +0.33462425205] | 16 | 144 |
| Partial vs Displaced partial | +2.43012869451 | [+2.41298703632, +2.44725890303] | [+2.40232343785, +2.45792250150] | [+2.02463172483, +2.75283391550] | 16 | 144 |
| Partial vs No depth partial | -0.04344676436 | [-0.05864941842, -0.02825961752] | [-0.06813089080, -0.01877814514] | [-0.05379170331, -0.01728093944] | 0 | 144 |
| Partial vs No count partial | +0.21140765626 | [+0.20314095118, +0.21966115285] | [+0.19798716185, +0.22481494218] | [+0.06637236115, +0.24548295209] | 16 | 144 |
| Partial vs No disagreement | +0.08863215006 | [+0.07248947481, +0.10476525465] | [+0.06241960726, +0.11483512220] | [+0.03338290352, +0.11446269114] | 16 | 144 |
| Partial vs Short partial | +0.14257461861 | [+0.10275557433, +0.18232126315] | [+0.07793147835, +0.20714535914] | [+0.07699524348, +0.17663785080] | 16 | 144 |
| Partial vs Exact partial | -0.00398246745 | [-0.00847188561, +0.00050033984] | [-0.01127117851, +0.00329963274] | [-0.01962488744, +0.00542761996] | 4 | 144 |
| Partial vs Raw partial | +0.78551402431 | [+0.73458723734, +0.83642546712] | [+0.70281509329, +0.86819761117] | [-0.00610156154, +1.32198956128] | 16 | 144 |
| Partial vs Long partial | +0.53138870662 | [+0.51871742025, +0.54406005365] | [+0.51081246831, +0.55196500559] | [+0.02685120566, +0.71717701413] | 16 | 144 |

### Cheapest whole path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted null vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Previous vs Native | +2.90012166641 | [+2.81995192707, +2.98007607443] | [+2.82116115123, +2.97886685027] | [+2.42826041177, +3.22214927273] | 16 |
| Full vs Pool | +3.57665545996 | [+3.52649690040, +3.62664439248] | [+3.51293923829, +3.64020205459] | [+3.12862869993, +3.91527556314] | 16 |
| Full vs Delayed | +2.90354968724 | [+2.82130294399, +2.98557398683] | [+2.82160628246, +2.98527064836] | [+2.43209244149, +3.22601381601] | 16 |
| Partial vs Base | -2.05332796712 | [-2.06663165089, -2.04002666976] | [-2.07490514686, -2.03175317379] | [-2.21484257242, -1.83608653812] | 0 |
| Online partial vs Half partial | +0.54937182680 | [+0.54909051665, +0.54965409175] | [+0.54901707213, +0.54972753627] | [+0.41515096370, +0.62397745226] | 16 |
| Local partial vs Online partial | -0.22318071506 | [-0.22329538438, -0.22306643363] | [-0.22332522101, -0.22303659700] | [-0.27411072719, -0.07070856222] | 0 |
| Position partial vs Half partial | -0.92877301605 | [-0.92925021574, -0.92829743056] | [-0.92937438173, -0.92817326457] | [-1.25977269023, -0.64937161753] | 0 |
| Position partial vs Local partial | -1.25496412779 | [-1.25560892311, -1.25432151358] | [-1.25577669700, -1.25415373969] | [-1.42527656855, -0.98377594358] | 0 |
| No disagreement vs Half partial | +0.20475432281 | [+0.18853481790, +0.22098304541] | [+0.17841133913, +0.23110652418] | [+0.09288461230, +0.24519102765] | 16 |
| Displaced partial vs No disagreement | -2.34149654446 | [-2.36324474724, -2.31974646266] | [-2.37679460801, -2.30619660189] | [-2.65258500704, -1.93328978489] | 0 |
| Short partial vs Exact partial | -0.14655708606 | [-0.18349485161, -0.10955353166] | [-0.20656416275, -0.08648422052] | [-0.18558998047, -0.07851789282] | 0 |
| Raw partial vs Long partial | -0.25412531770 | [-0.31174769031, -0.19648754025] | [-0.34770826717, -0.16052696339] | [-1.03751890428, +0.70079564334] | 0 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Base vs Native | +2.90012166641 | [+2.81995192707, +2.98007607443] | [+2.82116115123, +2.97886685027] | [+2.42826041177, +3.22214927273] | 16 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Native | +2.90012166641 | [+2.81995192707, +2.98007607443] | [+2.82116115123, +2.97886685027] | [+2.42826041177, +3.22214927273] | 16 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Native | +2.90012166641 | [+2.81995192707, +2.98007607443] | [+2.82116115123, +2.97886685027] | [+2.42826041177, +3.22214927273] | 16 |
| Partial vs Previous | -2.05332796712 | [-2.06663165089, -2.04002666976] | [-2.07490514686, -2.03175317379] | [-2.21484257242, -1.83608653812] | 0 |
| Partial vs Native | +0.84679369929 | [+0.76708893789, +0.92628074295] | [+0.77036090300, +0.92300877785] | [+0.46511310653, +1.14231651007] | 16 |
| Partial vs Pool | +1.52332749284 | [+1.47091487573, +1.57556809650] | [+1.45581312216, +1.59066985007] | [+1.16548139469, +1.83544280047] | 16 |
| Partial vs Delayed | +0.85022172011 | [+0.76840701322, +0.93181159695] | [+0.77067377330, +0.92954483687] | [+0.46894513625, +1.14618105335] | 16 |
| Partial vs Transfer | +1.82459274669 | [+1.74845849373, +1.90053279185] | [+1.73830063778, +1.91069064780] | [+1.44428339199, +2.14237590558] | 16 |
| Partial vs Cold | +3.34330650858 | [+3.21229478128, +3.47443127336] | [+3.21683749963, +3.46988855501] | [+2.62354018199, +3.82456783503] | 16 |
| Partial vs Fresh0 | +2.36187244375 | [+2.26352385440, +2.46025768423] | [+2.28586015730, +2.43792138132] | [+1.87988280594, +2.74068611936] | 16 |
| Partial vs Fresh14 | +1.71704272438 | [+1.62401445581, +1.81003764132] | [+1.65720806711, +1.77684403002] | [+1.24131958970, +2.06508347172] | 16 |
| Partial vs Neutral | +8.28582747605 | [+8.27254894182, +8.29911954802] | [+8.26470143925, +8.30696705059] | [+7.24990704492, +9.41862202219] | 16 |
| Partial vs Top4 | +2.12751121067 | [+2.11481394408, +2.14021131195] | [+2.10692012994, +2.14810512610] | [+1.84240901251, +2.41529134244] | 16 |
| Partial vs Phase | +3.26601586310 | [+3.25326793917, +3.27876860044] | [+3.24538263794, +3.28665390167] | [+1.95313455033, +3.82404496440] | 16 |
| Partial vs Shared | +2.03705244131 | [+2.02435805672, +2.04974950338] | [+2.01646358423, +2.05764397586] | [+1.74639401434, +2.38883871943] | 16 |
| Partial vs Split | +0.84387456483 | [+0.83120235058, +0.85654738285] | [+0.82329949485, +0.86445023859] | [+0.51444667316, +1.13471643145] | 16 |
| Partial vs Xor | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 |
| Partial vs Sub | +1.48127689684 | [+1.46859650804, +1.49395899720] | [+1.46069805869, +1.50185744655] | [+0.88946139764, +1.69006741455] | 16 |
| Partial vs Add | +3.48482582292 | [+3.47206512568, +3.49759171385] | [+3.46418150095, +3.50547533858] | [+2.47861118710, +3.95165687944] | 16 |
| Partial vs Memory0 | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 |
| Partial vs Memory1 | +3.07891575590 | [+3.06617798042, +3.09165801960] | [+3.05829125455, +3.09954474547] | [+2.04925596359, +3.48748093894] | 16 |
| Partial vs Memory2 | +0.78402083088 | [+0.77134895131, +0.79669321019] | [+0.76344569075, +0.80459647076] | [+0.67948995987, +0.88334231050] | 16 |
| Partial vs Memory3 | +3.35319971199 | [+3.34044681536, +3.36595757355] | [+3.33256218085, +3.37384220806] | [+2.33213422191, +3.81142591700] | 16 |
| Partial vs Memory4 | +0.80655648273 | [+0.79388448588, +0.81922901849] | [+0.78598137755, +0.82713212682] | [+0.68317324237, +0.92496202537] | 16 |
| Partial vs Memory5 | +3.41011833553 | [+3.39736210894, +3.42287962596] | [+3.38947791063, +3.43076382428] | [+2.39684468721, +3.86162716669] | 16 |
| Partial vs Memory6 | -0.08145831064 | [-0.09413366383, -0.06878396189] | [-0.10204260046, -0.06087502526] | [-0.39052661130, +0.19055959420] | 0 |
| Partial vs Memory7 | +3.40214417184 | [+3.38938841574, +3.41490497792] | [+3.38150415628, +3.42278923739] | [+2.39266336914, +3.85790683620] | 16 |
| Partial vs Memory8 | +3.40214417184 | [+3.38938841574, +3.41490497792] | [+3.38150415628, +3.42278923739] | [+2.39266336914, +3.85790683620] | 16 |
| Partial vs Memory9 | -0.08145831064 | [-0.09413366383, -0.06878396189] | [-0.10204260046, -0.06087502526] | [-0.39052661130, +0.19055959420] | 0 |
| Partial vs Memory10 | +3.41011833553 | [+3.39736210894, +3.42287962596] | [+3.38947791063, +3.43076382428] | [+2.39684468721, +3.86162716669] | 16 |
| Partial vs Memory11 | +0.80655648273 | [+0.79388448588, +0.81922901849] | [+0.78598137755, +0.82713212682] | [+0.68317324237, +0.92496202537] | 16 |
| Partial vs Memory12 | +3.35319971199 | [+3.34044681536, +3.36595757355] | [+3.33256218085, +3.37384220806] | [+2.33213422191, +3.81142591700] | 16 |
| Partial vs Memory13 | +0.78402083088 | [+0.77134895131, +0.79669321019] | [+0.76344569075, +0.80459647076] | [+0.67948995987, +0.88334231050] | 16 |
| Partial vs Memory14 | +3.07891575590 | [+3.06617798042, +3.09165801960] | [+3.05829125455, +3.09954474547] | [+2.04925596359, +3.48748093894] | 16 |
| Partial vs Memory15 | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 |
| Partial vs Small private | -0.41037111428 | [-0.42305186367, -0.39769194098] | [-0.43096286933, -0.38978093533] | [-0.59088056562, -0.18458015710] | 0 |
| Partial vs Small | -0.41745744900 | [-0.42876926559, -0.40614829096] | [-0.43582553168, -0.39909202487] | [-0.60382603652, -0.18877559381] | 0 |
| Partial vs Uniform | +1.12679674685 | [+1.11412194422, +1.13947264495] | [+1.10622102311, +1.14737356606] | [+0.86079355060, +1.30175957093] | 16 |
| Partial vs Private | -0.46133126611 | [-0.47401305220, -0.44865114468] | [-0.48192437409, -0.44073982279] | [-0.60326169070, -0.24933261857] | 0 |
| Partial vs Adapt | -0.48436502909 | [-0.49486528381, -0.47386646406] | [-0.50141484016, -0.46731690771] | [-0.63167662115, -0.26798670656] | 0 |
| Partial vs Marginal | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 |
| Partial vs Winner | +0.07619771249 | [+0.06352415028, +0.08887054426] | [+0.05561622261, +0.09677847193] | [-0.09782814897, +0.33386711954] | 16 |
| Partial vs Runner | +0.54142041762 | [+0.52874913296, +0.55409178038] | [+0.52084424765, +0.56199666570] | [+0.43069648207, +0.78329592861] | 16 |
| Partial vs Nearest | -0.33100056073 | [-0.34367980264, -0.31832275696] | [-0.35159031345, -0.31041224615] | [-0.48529196896, -0.11383920725] | 0 |
| Partial vs Half | +0.04466336689 | [+0.03198948771, +0.05733646082] | [+0.02408135733, +0.06524459120] | [-0.05243273498, +0.20866522482] | 16 |
| Partial vs Matching | +1.21552739711 | [+1.20285144063, +1.22820460328] | [+1.19495113331, +1.23610491060] | [+0.90670910289, +1.54628235923] | 16 |
| Partial vs Positive | +0.12778924949 | [+0.11511616135, +0.14046169686] | [+0.10720856628, +0.14836929193] | [-0.03903326351, +0.35475300260] | 16 |
| Partial vs Online | -0.18013002916 | [-0.19280676564, -0.16745446862] | [-0.20071632806, -0.15954490620] | [-0.30803012871, +0.03994658945] | 0 |
| Partial vs Graph | -0.21086487083 | [-0.24020778927, -0.18150141017] | [-0.25852376415, -0.16318543529] | [-0.31501302934, -0.06317992116] | 0 |
| Partial vs Static | +0.27870795045 | [+0.26603593190, +0.29137959052] | [+0.25812931664, +0.29928620578] | [+0.21963709624, +0.37115511687] | 16 |
| Partial vs Refit | +0.13587218799 | [+0.12319916912, +0.14854458013] | [+0.11529162626, +0.15645212299] | [+0.07880231918, +0.21436741060] | 16 |
| Partial vs Arrival | +4.65370047597 | [+4.64085514902, +4.66655302809] | [+4.63298061024, +4.67442756687] | [+3.72446087611, +5.28044721158] | 16 |
| Partial vs Reverse | +0.30771812193 | [+0.29504625480, +0.32038966100] | [+0.28713982905, +0.32829608674] | [-0.35550373937, +0.49712848661] | 16 |
| Partial vs Random | +4.44858457601 | [+4.43575608505, +4.46141993566] | [+4.42787994192, +4.46929607879] | [+3.77093562449, +5.04733948809] | 16 |
| Partial vs Independent | +0.37647360261 | [+0.36321166886, +0.38974017096] | [+0.35493576837, +0.39801607144] | [+0.32030580178, +0.47794589154] | 16 |
| Partial vs Span | +0.26747084194 | [+0.25528923829, +0.27965787717] | [+0.24768680467, +0.28726031078] | [+0.22219217487, +0.35572624318] | 16 |
| Partial vs None | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 |
| Partial vs One | +0.06816251826 | [+0.05548887724, +0.08083541487] | [+0.04758089788, +0.08874339423] | [-0.03365417155, +0.27273001013] | 16 |
| Partial vs Immediate | +0.05706896080 | [+0.04439520878, +0.06974194914] | [+0.03648715810, +0.07764999983] | [-0.04168025676, +0.25382108030] | 16 |
| Partial vs Threshold | +0.00354405927 | [-0.00913026422, +0.01621752605] | [-0.01703865824, +0.02412592007] | [-0.10604801591, +0.22181000798] | 10 |
| Partial vs Growth | +0.07521950630 | [+0.05978928496, +0.09064407437] | [+0.05016275559, +0.10027060374] | [-0.02146949311, +0.27998673892] | 16 |
| Partial vs Shuffle growth | +0.06985721271 | [+0.05370412440, +0.08600546551] | [+0.04799542610, +0.09171416381] | [-0.03160367876, +0.27565288972] | 16 |
| Partial vs Local growth | -0.01676457393 | [-0.02943912981, -0.00409091006] | [-0.03734765376, +0.00381761389] | [-0.12026903173, +0.19899453222] | 4 |
| Partial vs Random mask | +0.08316691121 | [+0.06319080922, +0.10314523041] | [+0.05072522782, +0.11561081180] | [-0.01893968981, +0.28901493448] | 16 |
| Partial vs Exclusive | +0.07357589329 | [+0.05869691161, +0.08844896547] | [+0.04941443117, +0.09773144592] | [-0.02301719808, +0.27829317853] | 16 |
| Partial vs Hard single | +0.07855749681 | [+0.06095559405, +0.09616158261] | [+0.04997150408, +0.10714567259] | [-0.02507979148, +0.28407181130] | 16 |
| Partial vs Mixture growth | +0.06674471264 | [+0.04617424191, +0.08734709703] | [+0.03332850115, +0.10019283779] | [-0.03352935770, +0.28075119548] | 16 |
| Partial vs Local mixture growth | +0.00339114926 | [-0.00928317595, +0.01606461749] | [-0.01719157095, +0.02397301249] | [-0.09754948281, +0.19996330977] | 10 |
| Partial vs Global change | +4.04664779471 | [+4.03384985283, +4.05945190671] | [+4.02597057452, +4.06733118502] | [+3.80474832352, +4.60475962267] | 16 |
| Partial vs Phase change | +1.19627546677 | [+1.18359977452, +1.20895237526] | [+1.17569933374, +1.21685281604] | [+0.89481558943, +1.43355141998] | 16 |
| Partial vs Suffix change | +2.58279906002 | [+2.57008472788, +2.59551701815] | [+2.56219427040, +2.60340747564] | [+2.31951446168, +2.92972706714] | 16 |
| Partial vs Separate | -0.11727700065 | [-0.12995283264, -0.10460223536] | [-0.13786199694, -0.09669307106] | [-0.28675660348, +0.08795552347] | 0 |
| Partial vs Always merge | +0.17137574326 | [+0.15870301258, +0.18404790891] | [+0.15079569943, +0.19195522206] | [+0.01091905162, +0.35716618273] | 16 |
| Partial vs Validation | -0.13928754611 | [-0.15196368552, -0.12661251165] | [-0.15987298944, -0.11870320773] | [-0.31061359579, +0.06523704787] | 0 |
| Partial vs Distance | -0.08577812622 | [-0.09845353575, -0.07310372865] | [-0.10636249987, -0.06519476453] | [-0.27554828768, +0.10460139025] | 0 |
| Partial vs Merge | -0.11156497130 | [-0.12676334596, -0.09638366159] | [-0.13624160110, -0.08690540645] | [-0.28273736281, +0.08864357920] | 0 |
| Partial vs Shuffle merge | -0.04627243282 | [-0.08249617929, -0.01002325221] | [-0.08875323116, -0.00376620035] | [-0.21512105664, +0.14828470855] | 4 |
| Partial vs Local merge | -0.13655203789 | [-0.14922813854, -0.12387703743] | [-0.15713742512, -0.11596775085] | [-0.31692351056, +0.06124073530] | 0 |
| Partial vs Random pairs | +0.73748201729 | [+0.55494265572, +0.91971640894] | [+0.44113512853, +1.03352393613] | [+0.56733702156, +0.88015003550] | 16 |
| Partial vs No validation | -0.10347606062 | [-0.11701929588, -0.08995130481] | [-0.12546432251, -0.08150627819] | [-0.27304910635, +0.09576857087] | 0 |
| Partial vs No distance | -0.10505854531 | [-0.12950404297, -0.08065027914] | [-0.14474614196, -0.06540818015] | [-0.27357448343, +0.09812706121] | 0 |
| Partial vs Fresh pairs | -0.11656245263 | [-0.12923827481, -0.10388769591] | [-0.13714743458, -0.09597853615] | [-0.27987568028, +0.10615603129] | 0 |
| Partial vs Memoryless age | +1.19479619880 | [+1.18212052653, +1.20747308473] | [+1.17422007550, +1.21537353575] | [+0.87767344191, +1.40100087364] | 16 |
| Partial vs All ages | +2.22606563310 | [+2.21336503446, +2.23876923772] | [+2.20547194091, +2.24666233127] | [+1.91701833384, +2.48647859325] | 16 |
| Partial vs First age | +1.26023210382 | [+1.24755550415, +1.27291003088] | [+1.23965550733, +1.28081002770] | [+0.93412123190, +1.53486237330] | 16 |
| Partial vs Flat hazard | +4.89431286237 | [+4.88144671828, +4.90718664980] | [+4.87357406274, +4.91505930534] | [+4.64908749240, +5.27821390210] | 16 |
| Partial vs Falling | +1.72595154320 | [+1.71326578008, +1.73863944311] | [+1.70536906673, +1.74653615646] | [+1.35429201457, +1.94548343554] | 16 |
| Partial vs Rising | +9.73730813124 | [+9.72378848995, +9.75084383290] | [+9.71594966146, +9.75868266140] | [+8.62543108941, +10.63196791290] | 16 |
| Partial vs Private hazard | +1.03167904881 | [+1.01900530172, +1.04435372606] | [+1.01110372635, +1.05225530143] | [+0.74925897494, +1.26575107030] | 16 |
| Partial vs Duration | +1.24079415011 | [+1.19975722395, +1.28182669003] | [+1.17415488443, +1.30742902954] | [+0.91743160735, +1.43688114986] | 16 |
| Partial vs Shuffle cuts | +1.22509940182 | [+1.19447635356, +1.25570719319] | [+1.17704326446, +1.27314028230] | [+0.90332472072, +1.42004843762] | 16 |
| Partial vs Local duration | +1.02958134493 | [+1.01690761901, +1.04225599738] | [+1.00900602925, +1.05015758713] | [+0.69206491496, +1.27649361805] | 16 |
| Partial vs Scrambled | +1.24789402293 | [+1.19209463727, +1.30369285287] | [+1.15727864962, +1.33850884052] | [+0.92193624416, +1.44615291695] | 16 |
| Partial vs Shared counts | +3.64857544640 | [+3.32123703219, +3.97594663159] | [+3.11697459140, +4.18020907238] | [+3.45632724718, +4.16485303489] | 16 |
| Partial vs Short age | +1.22215668954 | [+1.19096272887, +1.25334840385] | [+1.17150256922, +1.27280856351] | [+0.89951838442, +1.43164935696] | 16 |
| Partial vs Deny | +1.08234167481 | [+1.06966738887, +1.09501697896] | [+1.06176616150, +1.10291820633] | [+0.90709116872, +1.32078165189] | 16 |
| Partial vs Allow | +0.60691902737 | [+0.59424770251, +0.61959054417] | [+0.58634325329, +0.62749499339] | [+0.34443656368, +0.77441179037] | 16 |
| Partial vs Recent | +0.50699812220 | [+0.49432682296, +0.51966943972] | [+0.48642170923, +0.52757455346] | [+0.32102579900, +0.66215620280] | 16 |
| Partial vs Restart | +2.65669247372 | [+2.64397496968, +2.66941373218] | [+2.63608506339, +2.67730363846] | [+2.35986835724, +3.03857844554] | 16 |
| Partial vs No archive | +1.31078837011 | [+1.29811099313, +1.32346716234] | [+1.29021134845, +1.33136680701] | [+1.02928955697, +1.57969938506] | 16 |
| Partial vs Private regime | +0.40056988287 | [+0.38789838293, +0.41324121613] | [+0.37999256629, +0.42114703277] | [+0.26033442980, +0.54336239325] | 16 |
| Partial vs Regime | +0.51880342388 | [+0.47737736289, +0.56022085963] | [+0.45153110556, +0.58606711696] | [+0.37014481172, +0.66123141703] | 16 |
| Partial vs Shuffle reads | +0.81393472283 | [+0.69640184800, +0.93117873414] | [+0.67557739289, +0.95200318925] | [+0.60378191383, +0.97897792385] | 16 |
| Partial vs Local regime | +0.53548898208 | [+0.52281769666, +0.54816033529] | [+0.51491277195, +0.55606526000] | [+0.36901043092, +0.69891958078] | 16 |
| Partial vs Swap identity | +0.63975464309 | [+0.56848361844, +0.71095987329] | [+0.52403212198, +0.75541136974] | [+0.43467903876, +0.79711259972] | 16 |
| Partial vs No fit | +0.51265537437 | [+0.47553343102, +0.54976138714] | [+0.45237523047, +0.57291958769] | [+0.36327218614, +0.65432444803] | 16 |
| Partial vs No lag | +0.56873128428 | [+0.53319343968, +0.60428279865] | [+0.51101453919, +0.62646169914] | [+0.33826324910, +0.73148160929] | 16 |
| Partial vs No size | +0.79603572880 | [+0.69109939238, +0.90079822564] | [+0.62567491371, +0.96622270431] | [+0.65348363784, +0.97067177802] | 16 |
| Partial vs Never commit | +4.17184894191 | [+4.15904183195, +4.18466243959] | [+4.15116352855, +4.19254074299] | [+3.49125955495, +4.86902278653] | 16 |
| Partial vs Delayed commit | +0.63710145453 | [+0.62443008117, +0.64977307229] | [+0.61652583355, +0.65767731991] | [+0.37523106855, +0.80439299805] | 16 |
| Partial vs Positive credit | +0.82358434822 | [+0.81091225576, +0.83625700919] | [+0.80300926261, +0.84416000234] | [+0.52094882326, +0.99756947727] | 16 |
| Partial vs Private commit | +0.57907695509 | [+0.56640565821, +0.59174839553] | [+0.55850102338, +0.59965303036] | [+0.30449686826, +0.78812146513] | 16 |
| Partial vs Consolidate | +0.66880533263 | [+0.65144234000, +0.68618058480] | [+0.64060650925, +0.69701641555] | [+0.40747886044, +0.82148890411] | 16 |
| Partial vs Shuffle credit | +0.70136026069 | [+0.67102961355, +0.73168830976] | [+0.65762586132, +0.74509206198] | [+0.43737412473, +0.85699263470] | 16 |
| Partial vs Local commit | +0.81430421342 | [+0.80163217381, +0.82697680541] | [+0.79372911788, +0.83487986134] | [+0.44202171746, +1.06172058942] | 16 |
| Partial vs No credit | +0.71824814657 | [+0.68557300049, +0.75095313362] | [+0.66517621330, +0.77134992081] | [+0.44853411703, +0.89226091848] | 16 |
| Partial vs No return | +0.66332791226 | [+0.64601429991, +0.68065750545] | [+0.63520803198, +0.69146377339] | [+0.40140855308, +0.82018727284] | 16 |
| Partial vs No size commit | +0.86881062607 | [+0.65155402597, +1.08620366342] | [+0.51594589013, +1.22181179926] | [+0.61072454353, +1.04338357627] | 16 |
| Partial vs Invert credit | +0.68613399602 | [+0.66692654004, +0.70536067980] | [+0.65493747171, +0.71734974813] | [+0.41814116428, +0.85276897164] | 16 |
| Partial vs Duplicate history | +0.60691902737 | [+0.59424770251, +0.61959054417] | [+0.58634325329, +0.62749499339] | [+0.34443656368, +0.77441179037] | 16 |
| Partial vs Always branch | +0.51481441188 | [+0.50214311811, +0.52748573751] | [+0.49423805619, +0.53539079943] | [+0.35038299597, +0.66972623191] | 16 |
| Partial vs Close branch | +0.64120145081 | [+0.62853006940, +0.65387308374] | [+0.62062584919, +0.66177730395] | [+0.46390139832, +0.81251482426] | 16 |
| Partial vs Private branch | +0.39717628153 | [+0.38450477132, +0.40984761915] | [+0.37659893235, +0.41775345813] | [+0.21580869661, +0.53840308648] | 16 |
| Partial vs Branch | +0.58749076807 | [+0.55213358728, +0.62288149291] | [+0.53006154825, +0.64495353195] | [+0.39589483342, +0.75199507962] | 16 |
| Partial vs Shuffle branch | +0.59758273021 | [+0.57011367032, +0.62509084260] | [+0.56018768338, +0.63501682954] | [+0.40890443769, +0.76331079708] | 16 |
| Partial vs Local branch | +0.62545624192 | [+0.61278488952, +0.63812781849] | [+0.60488056407, +0.64603214394] | [+0.47406450278, +0.79482606954] | 16 |
| Partial vs No close | +0.56386836037 | [+0.52600747955, +0.60178921396] | [+0.50236466533, +0.62543202817] | [+0.35453696001, +0.72527751826] | 16 |
| Partial vs No mature | +0.57125127935 | [+0.54318398991, +0.59932336553] | [+0.52566983981, +0.61683751564] | [+0.37520762814, +0.73376315536] | 16 |
| Partial vs Invert close | +0.55097355212 | [+0.51695415924, +0.58500928186] | [+0.49572218806, +0.60624125304] | [+0.36973389561, +0.71098950762] | 16 |
| Partial vs Invert mature | +0.59851103102 | [+0.54338955460, +0.65363280249] | [+0.50899466741, +0.68802768968] | [+0.40622506006, +0.76426522457] | 16 |
| Partial vs Residual base | +0.66427799945 | [+0.65160656623, +0.67694972430] | [+0.64370250047, +0.68485379005] | [+0.31211135962, +1.04376796565] | 16 |
| Partial vs Online matrix | +0.20950996534 | [+0.19683751506, +0.22218191687] | [+0.18893044928, +0.23008898265] | [-0.11998301494, +0.53262821852] | 16 |
| Partial vs Local matrix | -0.04238493378 | [-0.05505979503, -0.02971100907] | [-0.06296848264, -0.02180232146] | [-0.33185990427, +0.24976096011] | 0 |
| Partial vs Retrieval64 | +2.24319797599 | [+2.23049677769, +2.25590221005] | [+2.22260380975, +2.26379517799] | [+1.96178861606, +2.62814142393] | 16 |
| Partial vs Influence | +0.27567447065 | [+0.24781294641, +0.30357055346] | [+0.23041700840, +0.32096649147] | [-0.03424057539, +0.60445757623] | 16 |
| Partial vs Shuffle matrix | +0.55335682308 | [+0.52522281970, +0.58152640891] | [+0.51655857203, +0.59019065659] | [+0.23742452816, +0.90724613460] | 16 |
| Partial vs Diag matrix | +0.44089554803 | [+0.42575096728, +0.45603905465] | [+0.41630224150, +0.46548778044] | [+0.13280766590, +0.79730814925] | 16 |
| Partial vs Nonnegative | +0.30919931540 | [+0.28772051250, +0.33070005452] | [+0.27431140351, +0.34410916350] | [-0.00637784770, +0.64148276557] | 16 |
| Partial vs Transpose matrix | +0.31461472638 | [+0.29136698660, +0.33788069988] | [+0.27685526255, +0.35239242394] | [+0.00696411129, +0.64288495476] | 16 |
| Partial vs Offdiag matrix | +0.45349459158 | [+0.43061597034, +0.47641332197] | [+0.41632808312, +0.49070120919] | [+0.14614604005, +0.79958193461] | 16 |
| Partial vs Erased trace | +0.66427799945 | [+0.65160656623, +0.67694972430] | [+0.64370250047, +0.68485379005] | [+0.31211135962, +1.04376796565] | 16 |
| Partial vs Short trace | +0.57349750252 | [+0.56264480680, +0.58435574905] | [+0.55587357193, +0.59112698392] | [+0.22953771127, +0.94220744380] | 16 |
| Partial vs Flat delta | +1.23488920598 | [+1.22221297603, +1.24756671929] | [+1.21431280308, +1.25546689223] | [+0.82753131429, +1.51432014880] | 16 |
| Partial vs Online delta | -0.40128675693 | [-0.41396732717, -0.38860774700] | [-0.42187827633, -0.38069679784] | [-0.69531997454, -0.21265613897] | 0 |
| Partial vs Local delta | +0.23449483680 | [+0.22182255387, +0.24716666441] | [+0.21391565050, +0.25507356777] | [-0.37852555234, +0.59430652175] | 16 |
| Partial vs Marginal delta | +3.21213460310 | [+3.13267858203, +3.29163693637] | [+3.08309546439, +3.34122005401] | [+2.75002379269, +3.65569254480] | 16 |
| Partial vs Displacement | +1.20910977248 | [+1.14254493476, +1.27565024290] | [+1.10101870428, +1.31717647337] | [+0.87346018584, +1.48169954361] | 16 |
| Partial vs Shuffle delta | +3.16483756578 | [+2.90066939503, +3.42915242947] | [+2.83066954588, +3.49915227861] | [+2.71543999085, +3.57560521765] | 16 |
| Partial vs Unsigned delta | +1.09180938513 | [+1.03688937258, +1.14670361761] | [+1.00262977611, +1.18096321407] | [+0.76821611856, +1.36564536798] | 16 |
| Partial vs High delta | +1.87924187075 | [+1.80075873968, +1.95765011709] | [+1.75181344049, +2.00659541628] | [+1.17244531544, +2.23904823146] | 16 |
| Partial vs Low delta | +4.83873100013 | [+4.81061688264, +4.86684885624] | [+4.79314350981, +4.88432222906] | [+4.10743291403, +5.49012825915] | 16 |
| Partial vs Zero delta | +2.19805499354 | [+2.05998078331, +2.33618670978] | [+1.97380836617, +2.42235912692] | [+1.72441471050, +2.42482425133] | 16 |
| Partial vs Independence | +2.26244465186 | [+2.24974277267, +2.27514960026] | [+2.24184994597, +2.28304242696] | [+1.74542418003, +2.98483955011] | 16 |
| Partial vs Online rank | +1.39008663736 | [+1.37740793443, +1.40276689335] | [+1.36950884424, +1.41066598354] | [+0.99380445857, +1.98537349564] | 16 |
| Partial vs Local rank | +1.35390235844 | [+1.34122427672, +1.36658193035] | [+1.33332493319, +1.37448127387] | [+0.92745473920, +1.95670002470] | 16 |
| Partial vs Fixed rank | +7.00938279447 | [+6.92640675935, +7.09234440079] | [+6.87468467446, +7.14406648568] | [+5.89723700858, +7.96844320956] | 16 |
| Partial vs Copula | +2.27725529220 | [+2.24314480074, +2.31133385036] | [+2.22188320301, +2.33259544809] | [+1.77161627984, +2.99278043951] | 16 |
| Partial vs Shuffle rank | +2.27572162331 | [+2.24490308526, +2.30649291069] | [+2.23387590704, +2.31752008891] | [+1.76789559908, +2.99143187606] | 16 |
| Partial vs Transpose rank | +2.26465726885 | [+2.23506500973, +2.29422838562] | [+2.21662111312, +2.31267228224] | [+1.75753795189, +2.98204066328] | 16 |
| Partial vs High rank | +2.38017074677 | [+2.35682067105, +2.40349753710] | [+2.34227857161, +2.41803963654] | [+1.85190579504, +3.10443132261] | 16 |
| Partial vs Low rank | +2.34362159445 | [+2.32553079311, +2.36171415524] | [+2.31426769314, +2.37297725521] | [+1.83704577253, +3.06617819521] | 16 |
| Partial vs Fixed independence | +8.28582747605 | [+8.27254894182, +8.29911954802] | [+8.26470143925, +8.30696705059] | [+7.24990704492, +9.41862202219] | 16 |
| Partial vs Prefix | +0.87811801780 | [+0.86544557863, +0.89079112026] | [+0.85754295521, +0.89869374368] | [+0.64930953590, +0.99796202390] | 16 |
| Partial vs Online event | -0.08042055685 | [-0.09309589658, -0.06774621977] | [-0.10100482660, -0.05983728975] | [-0.31870671911, +0.22667372953] | 0 |
| Partial vs Local event | -0.29188454800 | [-0.30456309502, -0.27920737115] | [-0.31247336092, -0.27129710525] | [-0.54696830449, -0.01227628112] | 0 |
| Partial vs Recency | +1.29645686071 | [+1.28377970947, +1.30913540231] | [+1.27587996486, +1.31703514692] | [+0.95510620857, +1.55371663927] | 16 |
| Partial vs Novelty | +0.63391593061 | [+0.59215495858, +0.67573385355] | [+0.56607958639, +0.70180922574] | [+0.23841057649, +0.94050653990] | 16 |
| Partial vs Shuffle event | +1.11130076841 | [+1.05781007670, +1.16489304636] | [+1.04334983220, +1.17935329087] | [+0.73403584940, +1.39285451855] | 16 |
| Partial vs Private novelty | +0.48715171657 | [+0.46515419263, +0.50918119432] | [+0.45141891144, +0.52291647551] | [+0.09123429071, +0.76572056814] | 16 |
| Partial vs Private returns | +0.12078430596 | [+0.08801930306, +0.15357298743] | [+0.06756688005, +0.17402541044] | [-0.12738679479, +0.46282695835] | 16 |
| Partial vs Flat event | +1.96010371256 | [+1.88530130331, +2.03496397292] | [+1.83861155328, +2.08165372296] | [+1.51459134733, +2.43298542976] | 16 |
| Partial vs Fair event | +0.96305997453 | [+0.95038687237, +0.97573388761] | [+0.94248482742, +0.98363593256] | [+0.59750694381, +1.25672205787] | 16 |
| Partial vs Direct graph | +0.54832805144 | [+0.53565676674, +0.56099942624] | [+0.52775192733, +0.56890426566] | [+0.24415032740, +0.71933721485] | 16 |
| Partial vs Online graph | -0.78793583118 | [-0.80062553811, -0.77524835653] | [-0.80853885949, -0.76733503515] | [-0.98854743887, -0.42735574047] | 0 |
| Partial vs Local graph | -1.04725239919 | [-1.05994996618, -1.03455751517] | [-1.06786484197, -1.02664263938] | [-1.24380410492, -0.70199502524] | 0 |
| Partial vs Uniform graph | +0.20328836286 | [+0.19061586890, +0.21596034726] | [+0.18270876271, +0.22386745345] | [-0.20447882601, +0.68580759450] | 16 |
| Partial vs Links | -0.46109499444 | [-0.46992135602, -0.45227527745] | [-0.47542478538, -0.44677184808] | [-0.61832379503, -0.09763433154] | 0 |
| Partial vs Rewired | +0.50232999067 | [+0.47468592705, +0.52999100228] | [+0.45743171560, +0.54724521374] | [+0.16605657872, +0.89654513543] | 16 |
| Partial vs No bits | +0.78182328097 | [+0.75586818667, +0.80778886244] | [+0.73967124511, +0.82398580400] | [+0.49087760767, +1.15666357291] | 16 |
| Partial vs No frequency | -0.19611721321 | [-0.20226076948, -0.18997619748] | [-0.20609294659, -0.18614402037] | [-0.32893542167, +0.10465169578] | 0 |
| Partial vs No direct | -0.16525884296 | [-0.18472289291, -0.14578543136] | [-0.19687107406, -0.13363725021] | [-0.38583317846, +0.21444686468] | 0 |
| Partial vs No reverse | -0.40376626223 | [-0.41406473304, -0.39347918858] | [-0.42048595833, -0.38705796329] | [-0.61172118011, -0.00209182999] | 0 |
| Partial vs No peers | -0.43767411354 | [-0.44750635678, -0.42784631888] | [-0.45363850901, -0.42171416664] | [-0.59186741327, -0.06704019419] | 0 |
| Partial vs Shuffle graph | +0.10053434961 | [-0.00018435908, +0.20118963221] | [-0.01375173718, +0.21475701030] | [-0.23983288851, +0.51817435159] | 13 |
| Partial vs Empirical spectrum | +2.81405786979 | [+2.80133323734, +2.82678653015] | [+2.79344451046, +2.83467525704] | [+2.20458068219, +3.54854073949] | 16 |
| Partial vs Online spectrum | -0.56799088891 | [-0.58067501891, -0.55530860894] | [-0.58858699895, -0.54739662890] | [-0.79479564400, -0.20808043234] | 0 |
| Partial vs Local spectrum | -0.71231169463 | [-0.72499937113, -0.69962611899] | [-0.73291223371, -0.69171325641] | [-0.91044011340, -0.34045192780] | 0 |
| Partial vs Neutral spectrum | -0.22650899560 | [-0.23918645203, -0.21383279571] | [-0.24709630707, -0.20592294066] | [-0.51533001570, +0.07992269157] | 0 |
| Partial vs Spectrum | -0.42855005885 | [-0.44697092349, -0.41011864918] | [-0.45846778496, -0.39862178771] | [-0.64426555762, -0.09256186968] | 0 |
| Partial vs Shuffle spectrum | -0.24757711111 | [-0.30625483252, -0.18892627906] | [-0.30913721547, -0.18604389611] | [-0.51717276124, +0.07158194520] | 0 |
| Partial vs No movement | -0.41360358463 | [-0.43269588019, -0.39449412112] | [-0.44461387004, -0.38257613127] | [-0.65745514783, -0.03561434769] | 0 |
| Partial vs No population | -0.41842115208 | [-0.43965204236, -0.39718430174] | [-0.45290105198, -0.38393529212] | [-0.64604123176, -0.07202146855] | 0 |
| Partial vs No long | -0.43785734350 | [-0.45683459401, -0.41887962742] | [-0.46867552280, -0.40703869862] | [-0.65460612557, -0.09562378238] | 0 |
| Partial vs No direct spectrum | -0.31078113895 | [-0.32782253467, -0.29373028292] | [-0.33845866073, -0.28309415686] | [-0.49711621389, +0.01524437758] | 0 |
| Partial vs No bits spectrum | +1.50792095374 | [+1.49104363730, +1.52478613339] | [+1.48052759586, +1.53530217482] | [+0.99630345257, +1.92741630770] | 16 |
| Partial vs Good turing | +1.77300155222 | [+1.76031461362, +1.78569070938] | [+1.75241823681, +1.79358708620] | [+1.15466683514, +2.33978680853] | 16 |
| Partial vs Recency gaps | +5.81040591513 | [+5.79745006581, +5.82337099995] | [+5.78958454914, +5.83123651662] | [+5.30380857814, +6.31968108701] | 16 |
| Partial vs Online gaps | -0.06822505010 | [-0.08090023313, -0.05555084850] | [-0.08880908550, -0.04764199614] | [-0.34798054703, +0.19596724898] | 0 |
| Partial vs Local gaps | -0.25823700095 | [-0.27091497560, -0.24556033799] | [-0.27882503028, -0.23765028331] | [-0.52705762260, +0.03582610801] | 0 |
| Partial vs Neutral gaps | -0.22650899560 | [-0.23918645203, -0.21383279571] | [-0.24709630707, -0.20592294066] | [-0.51533001570, +0.07992269157] | 0 |
| Partial vs Gaps | -0.14082006407 | [-0.15275122975, -0.12890348988] | [-0.16019150987, -0.12146320976] | [-0.33663968535, +0.10785522302] | 0 |
| Partial vs Rotated gaps | -0.15407415561 | [-0.16733021372, -0.14080758802] | [-0.17560502824, -0.13253277350] | [-0.35330218197, +0.09310643381] | 0 |
| Partial vs No relative | -0.03849471426 | [-0.04691736764, -0.03007519551] | [-0.05217204249, -0.02482052066] | [-0.30449741233, +0.25519084488] | 0 |
| Partial vs No spread | -0.17149435388 | [-0.20044573594, -0.14257569647] | [-0.21850083776, -0.12452059465] | [-0.35676114861, +0.08376874145] | 0 |
| Partial vs No age gaps | -0.36561228239 | [-0.38583067896, -0.34538470818] | [-0.39844901507, -0.33276637207] | [-0.50304657699, -0.17498538512] | 0 |
| Partial vs No direct gaps | +0.01701976270 | [+0.00519404244, +0.02883110462] | [-0.00218061029, +0.03620575734] | [-0.13522428783, +0.23700624279] | 14 |
| Partial vs No bits gaps | +2.14634465331 | [+2.13055519201, +2.16214322610] | [+2.12072444745, +2.17197397066] | [+1.61467885494, +2.58331040807] | 16 |
| Partial vs Frequency gaps | +2.93409367207 | [+2.92136326095, +2.94682831971] | [+2.91347543855, +2.95471614212] | [+2.32127412495, +3.68085727583] | 16 |
| Partial vs Uniform analogy | +0.15812365164 | [+0.14545081645, +0.17079589877] | [+0.13754341750, +0.17870329773] | [-0.03642973743, +0.32850521373] | 16 |
| Partial vs Online analogy | -0.75640969686 | [-0.76909854297, -0.74372302825] | [-0.77701167339, -0.73580989783] | [-0.96362599629, -0.44899298965] | 0 |
| Partial vs Local analogy | -0.90407386768 | [-0.91676692306, -0.89138324644] | [-0.92468094419, -0.88346922531] | [-1.12858357213, -0.58105867130] | 0 |
| Partial vs Copy analogy | +0.01280312947 | [+0.00012890909, +0.02547650923] | [-0.00777942563, +0.03338484395] | [-0.22924238082, +0.49165805438] | 12 |
| Partial vs Analogy | -0.40105640816 | [-0.41702528485, -0.38510487756] | [-0.42698345842, -0.37514670399] | [-0.64779338649, -0.06968735810] | 0 |
| Partial vs Displaced analogy | -0.36439473169 | [-0.38414137839, -0.34467144305] | [-0.39645531522, -0.33235750622] | [-0.60817191833, -0.04094560074] | 0 |
| Partial vs No match | -0.43552085562 | [-0.44991276945, -0.42114579026] | [-0.45888680278, -0.41217175693] | [-0.67698833846, -0.11084802538] | 0 |
| Partial vs No votes | -0.39903322910 | [-0.41312302045, -0.38494796784] | [-0.42191261287, -0.37615837542] | [-0.65378713330, -0.03316670243] | 0 |
| Partial vs No support | -0.40408277307 | [-0.42495088006, -0.38323205277] | [-0.43796632782, -0.37021660501] | [-0.64717006741, -0.07983999775] | 0 |
| Partial vs Xor analogy | -0.01195982879 | [-0.05637879552, +0.03247984657] | [-0.08410229785, +0.06020334889] | [-0.18603463487, +0.32884624182] | 8 |
| Partial vs Add analogy | -0.29880934941 | [-0.32160994395, -0.27598983011] | [-0.33584286704, -0.26175690702] | [-0.55163827539, +0.02208109943] | 0 |
| Partial vs Rotated analogy | -0.38827706415 | [-0.40431976951, -0.37225379270] | [-0.41432343438, -0.36225012783] | [-0.62966315692, -0.07243437572] | 0 |
| Partial vs Bits analogy | +0.87811801780 | [+0.86544557863, +0.89079112026] | [+0.85754295521, +0.89869374368] | [+0.64930953590, +0.99796202390] | 16 |
| Partial vs Position partial | +1.22215948892 | [+1.20948343965, +1.23483679942] | [+1.20158317833, +1.24273706073] | [+0.91028966729, +1.38808702876] | 16 |
| Partial vs Online partial | -0.25598535393 | [-0.26866329111, -0.24330872452] | [-0.27657333164, -0.23539868399] | [-0.29752885758, -0.15641006184] | 0 |
| Partial vs Local partial | -0.03280463887 | [-0.04547938433, -0.02013081329] | [-0.05338801078, -0.01222218684] | [-0.09134944425, +0.05963568606] | 0 |
| Partial vs Half partial | +0.29338647287 | [+0.28071453312, +0.30605805965] | [+0.27280801370, +0.31396457907] | [+0.12626751582, +0.33462425205] | 16 |
| Partial vs Displaced partial | +2.43012869451 | [+2.41298703632, +2.44725890303] | [+2.40232343785, +2.45792250150] | [+2.02463172483, +2.75283391550] | 16 |
| Partial vs No depth partial | -0.04344676436 | [-0.05864941842, -0.02825961752] | [-0.06813089080, -0.01877814514] | [-0.05379170331, -0.01728093944] | 0 |
| Partial vs No count partial | +0.21140765626 | [+0.20314095118, +0.21966115285] | [+0.19798716185, +0.22481494218] | [+0.06637236115, +0.24548295209] | 16 |
| Partial vs No disagreement | +0.08863215006 | [+0.07248947481, +0.10476525465] | [+0.06241960726, +0.11483512220] | [+0.03338290352, +0.11446269114] | 16 |
| Partial vs Short partial | +0.14257461861 | [+0.10275557433, +0.18232126315] | [+0.07793147835, +0.20714535914] | [+0.07699524348, +0.17663785080] | 16 |
| Partial vs Exact partial | -0.00398246745 | [-0.00847188561, +0.00050033984] | [-0.01127117851, +0.00329963274] | [-0.01962488744, +0.00542761996] | 4 |
| Partial vs Raw partial | +0.78551402431 | [+0.73458723734, +0.83642546712] | [+0.70281509329, +0.86819761117] | [-0.00610156154, +1.32198956128] | 16 |
| Partial vs Long partial | +0.53138870662 | [+0.51871742025, +0.54406005365] | [+0.51081246831, +0.55196500559] | [+0.02685120566, +0.71717701413] | 16 |

## Computation, memory and restart

The main screen used **687.71 CPU seconds** and **217.66 elapsed seconds**. It included preparation, fitting, replay, scoring, the order subset fits and restart. The final invocation reused 0 seed checkpoints. CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. Earlier donor training, the order tabulation, independent checks and report generation are outside this receipt.

The sandbox ran 864 visits and compared 460,800 packets under two schedules. Restarting seed 16 after support byte 81 reproduced all 952 remaining predictions and synchronized state. This cost 132,864 of 44,369,664 total neuron steps.

One set of foreign tables occupies 576 bytes. The archive contains 1,224 table digests, counting repeated fits. Public arrays occupy 11,876,328 bytes before compression, excluding temporary working memory and container overhead.

Training scored 1,165,320 historical change bits across all widths, or 19,810,440 action prices. Each of the 72 historical segments contributes 16 widths × 36 cells × 17 accumulated action prices. Training excludes the first word and incomplete changes. Every query price includes the initial word and partial tail.

The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference and storage are waived. This optimistic screen cannot establish retention or generalization at equal computing cost. The following counts include inherited controls. Terms count individual mixture contributions. Some rows are subsets of other rows.

The original 5,504-bit program charge is optimistic. The multipath sandbox worker declares 14,752 program bits. The Python judge prices the inherited controls separately.

| [Recorded work](../screen.py) | Count |
| --- | ---: |
| Training suffix updates | 6,103,440 |
| Recipient suffix updates | 7,191,396 |
| Training action prices | 19,810,440 |
| Online action prices | 7,774,236 |
| Recipient segments | 18 |
| Training segments | 72 |
| Native visits | 864 |
| Compared packets | 460,800 |
| External prices | 102,297,600 |
| Training width ticks | 1,179,648 |
| Training events | 1,165,320 |
| Fits | 1,260 |
| Ablation projections | 225 |
| Actions per cell | 17 |
| Aggregated tables | 41,256 |
| Primary laws | 72 |
| Local laws | 9 |
| Grid prices | 2,030,400 |
| Prefix width ticks | 460,800 |
| Grid terms | 32,486,400 |
| Intervention terms | 95,846,400 |
| Support audit terms | 1,843,200 |
| Transfer bytes per fit | 576 |
| Training count bytes | 5,640,192 |
| Analogy panel fits | 81 |
| Analogy removals | 216 |
| Analogy prefix ticks | 460,800 |
| Analogy intervention terms | 95,846,400 |
| Analogy recipient votes | 52,935,984 |
| Gaps panel fits | 81 |
| Gaps removals | 216 |
| Gaps prefix ticks | 460,800 |
| Gaps intervention terms | 88,473,600 |
| Spectrum panel fits | 81 |
| Spectrum removals | 216 |
| Spectrum prefix ticks | 460,800 |
| Spectrum intervention terms | 88,473,600 |
| Links panel fits | 81 |
| Links prefix ticks | 460,800 |
| Links intervention terms | 88,473,600 |
| Novelty fits | 81 |
| Novelty prefix ticks | 460,800 |
| Novelty intervention terms | 73,728,000 |
| Copula fits | 81 |
| Copula prefix ticks | 1,843,200 |
| Copula fixed terms | 1,843,200 |
| Copula intervention terms | 88,473,600 |
| Copula neutral codes | 460,800 |
| Displacement fits | 81 |
| Displacement prefix ticks | 921,600 |
| Displacement fixed terms | 1,843,200 |
| Displacement intervention terms | 103,219,200 |
| Influence base terms | 3,715,200 |
| Influence design entries | 7,372,800 |
| Influence online steps | 28,800 |
| Influence dot products | 3,715,200 |
| Influence retrieval | 1,805,760 |
| Branch width ticks | 921,600 |
| Branch bank codes | 14,745,600 |
| Branch terms | 14,745,600 |
| Branch scheduled parent ticks | 29,168,640 |
| Branch private terms | 460,800 |
| Branch fits | 288 |
| Branch permutations | 144 |
| Branch fit prices | 36,864 |
| Consolidation width ticks | 921,600 |
| Consolidation bank codes | 236,851,200 |
| Consolidation terms | 235,929,600 |
| Consolidation private terms | 7,372,800 |
| Consolidation fits | 288 |
| Consolidation permutations | 144 |
| Consolidation fit prices | 589,824 |
| Regime width ticks | 921,600 |
| Regime bank codes | 5,529,600 |
| Regime terms | 235,929,600 |
| Regime fixed terms | 2,764,800 |
| Regime private terms | 7,372,800 |
| Regime identity terms | 14,745,600 |
| Regime fits | 288 |
| Regime permutations | 144 |
| Regime fit prices | 589,824 |
| Age width ticks | 921,600 |
| Age areas | 41,472,000 |
| Age pooled ticks | 921,600 |
| Age terms | 235,929,600 |
| Age fixed terms | 2,764,800 |
| Age private terms | 7,372,800 |
| Age ablation terms | 44,236,800 |
| Age fits | 288 |
| Age permutations | 144 |
| Age fit prices | 589,824 |
| Merge width ticks | 921,600 |
| Merge bank codes | 4,608,000 |
| Merge private terms | 7,372,800 |
| Merge fitted terms | 88,473,600 |
| Merge fits | 288 |
| Merge permutations | 144 |
| Merge fit prices | 589,824 |
| Merge fresh ticks | 774,144 |
| Merge fresh max prices | 774,144 |
| Cause codes | 16,588,800 |
| Cause configurations | 66,355,200 |
| Cause background codes | 921,600 |
| Cause updates | 1,597,968 |
| Cause decisions | 2,142 |
| Cause gram products | 18,271,872 |
| Cause pairs | 364,536 |
| Cause private terms | 3,686,400 |
| Cause fitted terms | 117,964,800 |
| Cause fits | 288 |
| Cause permutations | 144 |
| Cause mask reads | 432 |
| Cause schedule checks | 186,624 |
| Inherited prices | 32,256,000 |
| Span likelihood terms | 549,090,432 |
| Span terms | 34,099,200 |
| Span fits | 144 |
| Recurrence bank | 235,929,600 |
| Recurrence terms | 140,544,000 |
| Recurrence fits | 288 |
| Channel codes | 6,451,200 |
| Top bank terms | 7,372,800 |
| Top reindexed | 46,006,272 |
| Top suffix codes | 115,200 |
| Graph edges | 23,713,488 |
| Graph padded | 31,539,744 |
| Graph fits | 144 |
| Graph private prices | 4,608,000 |
| Graph terms | 22,118,400 |

[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)
