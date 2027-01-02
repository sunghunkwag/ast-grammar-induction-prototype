# Can delayed feedback teach a learner which experiences to keep?

**Hindsight saved 0.000002%** of 955916.71 charged bits. The paired seed interval was [+0.00000, +0.00000] and the paired panel interval [+0.00000, +0.00000] percent. Dropping each home once gave [+0.000000, +0.000002] percent. The expanded class improved 13 of 144 queries for a total of 0.019 bits.

Support selected Consolidate 0 times in 144 visits and 0 times with six native choices removed. The shuffled counts were 0 and 0. Full changed 0 query paths and saved +0.000000% against Base.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Flipped mask bits | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.272172 | 5.825236 | 5.455809 | 5.851072 | — | — | — | — |
| R2 | 6.272170 | 5.826264 | 5.457784 | 5.852073 | 4 | 1337 | -0.001000 | [-0.001126, +0.000001] |
| R3 | 6.274827 | 5.823547 | 5.454557 | 5.850977 | 3 | 3470 | +0.001096 | [-0.001541, +0.002859] |
| R4 | 6.275060 | 5.826181 | 5.456314 | 5.852518 | 6 | 3371 | -0.001541 | [-0.002861, +0.001039] |
| Allow (immediate writes) | 6.302962 | 5.805033 | 5.432373 | 5.846789 | — | — | — | — |
| Delayed commit | 6.272172 | 5.825236 | 5.455809 | 5.851072 | — | — | — | — |
| Private commit | 6.302318 | 5.800399 | 5.437164 | 5.846627 | — | — | — | — |
| Local commit | 6.427552 | 5.781909 | 5.435626 | 5.881696 | — | — | — | — |

Each round adds two chronological 128-byte segments from each of eight donors. The three transitions changed 4, 3, 6 of nine masks respectively. Each transition can flip 72 mask bits and change 14,400 forecast codes. Across all widths, the masks changed 501, 547, 921 actual write decisions respectively out of 37,194 eligible validations per transition. Counts include final decisions with no later forecast. These rounds reuse the same queries and differ from the eight-segment fits in the paired comparison.

### Last 100 bytes of the chronological query

The table compares the final fit against both local controls. Positive savings favor R4. Dropping weather removes it as a destination while preserving all historical fits.

| Comparison | Bits saved per byte | Drop one home | Without weather |
| --- | ---: | ---: | ---: |
| R4 vs Private commit | -0.012518 | [-0.027904, +0.005361] | -0.015056 |
| R4 vs Local commit | +0.002895 | [-0.015913, +0.024501] | +0.003257 |

The prefix mean **missed** the requirement of three positive nonshrinking gains. R4 **missed** the requirement to beat both local controls late, including with each destination omitted. The separate order analysis must also pass for a robust curve. No order can change eligibility.

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Allow (immediate writes) | Delayed commit | Private commit | Local commit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000 | +0.00000 | 6.21779 | 6.22681 | 6.22681 | 6.21779 | 6.16015 | 6.21779 | 6.25214 | 6.21779 |
| ECG | 0.00000 | +0.00000 | 4.12244 | 4.12244 | 4.12244 | 4.12244 | 4.05768 | 4.12244 | 4.16051 | 4.12244 |
| EEG | 0.00000 | +0.00000 | 5.15938 | 5.15938 | 5.15938 | 5.15938 | 5.12941 | 5.15938 | 5.20156 | 5.15938 |
| Weather | 0.00000 | +0.00000 | 5.19940 | 5.19939 | 5.19939 | 5.19940 | 5.19940 | 5.19940 | 5.23167 | 5.19940 |
| Microscopy | 0.00000 | +0.00000 | 3.84151 | 3.84151 | 3.81932 | 3.84151 | 3.81668 | 3.84151 | 3.89057 | 3.84151 |
| Astronomy | 0.00000 | +0.00000 | 6.49301 | 6.49301 | 6.49301 | 6.49301 | 6.51558 | 6.49301 | 6.51853 | 6.50140 |
| Seismogram | 0.00002 | +0.00000 | 8.04309 | 8.04309 | 8.04240 | 8.04309 | 8.05114 | 8.04309 | 7.96876 | 7.97863 |
| Satellite | 0.00000 | +0.00000 | 6.82702 | 6.82702 | 6.82702 | 6.82702 | 6.87498 | 6.82702 | 6.78351 | 7.00186 |
| Multilingual | 0.00000 | +0.00000 | 6.75601 | 6.75601 | 6.76902 | 6.76902 | 6.81607 | 6.75601 | 6.61238 | 6.91284 |

## Exhaustive opportunity

The [registered test](../SCREEN.md) **missed 2%** before rounding. Adding Consolidate and the best of 256 consolidation rules with free fallback to the least costly of columns 0–106 moved total query loss from 138167.769 to 138167.751 bits. Using only the 163228.210 raw pooled bits as denominator gives 0.000011% savings. Only the charged result governs eligibility.

Each mask predicts in sequence. Hindsight selects the lowest integer mask among equal minimum costs after seeing the whole fragment. These choices are excluded from support decisions and training. Paths count distinct forecast digests within each fragment. Training sums those counts over eight fragments. Loss is in raw bits per byte.

| Home | Training paths / 2,048 | Support paths / 256 | Best mask | Loss | Query paths / 256 | Best mask | Loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 2048 | 256 | 250 | 5.903898 | 256 | 255 | 5.598621 |
| ECG | 2017 | 249 | 247 | 3.924879 | 256 | 255 | 3.649681 |
| EEG | 1894 | 256 | 247 | 4.272512 | 256 | 127 | 4.505577 |
| Weather | 2048 | 256 | 241 | 4.547492 | 256 | 251 | 4.316926 |
| Microscopy | 2048 | 256 | 117 | 3.406663 | 256 | 251 | 3.425816 |
| Astronomy | 2048 | 256 | 255 | 5.432748 | 256 | 166 | 6.316248 |
| Seismogram | 2048 | 256 | 170 | 7.933072 | 256 | 174 | 7.894441 |
| Satellite | 2024 | 256 | 186 | 5.931470 | 256 | 59 | 5.948351 |
| Multilingual | 2048 | 256 | 0 | 7.276318 | 256 | 4 | 7.035737 |

## How to read the paired comparison

For each width from 2 through 33 the recipient predicts changes in corresponding positions. The active profile and up to two dormant profiles compete with a fresh start. The active profile uses committed counts and its latest pending observation. Dormant profiles use committed counts alone. The common writer assigns a completed group after all its bits have been scored. The selected profile can then validate its previous pending vector. All private counts reset before each fragment.

Consolidate transfers an eight-bit rule fitted on one 128-byte segment per other home. Local commit uses eight earlier segments of the destination. Shuffle credit permutes the rule bits. No credit, No return and No size commit suppress one cue. Invert credit flips the credit flag. Never commit discards every validated vector. Delayed commit accepts all of them. Positive credit accepts only strict improvements. Private commit mixes all 256 write rules using earlier losses.

The immediate-write reference here is Allow (column 91). It reads both dormant profiles and incorporates each assigned group at once. Recent (92) permits only the most recent dormant profile. Private regime (95) mixes the earlier read rules. The older method named Immediate (53) belongs to a separate experiment on overlapping causes.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Consolidate against each control. A positive difference favors Consolidate. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Allow | First 25 | +0.003254 | [-0.01545, +0.02196] | [-0.02712, +0.03363] | [-0.01557, +0.01808] | 10 |
| Allow | Next 75 | -0.036448 | [-0.04285, -0.03004] | [-0.04685, -0.02605] | [-0.04515, -0.02231] | 0 |
| Allow | Last 100 | -0.038803 | [-0.05338, -0.02422] | [-0.06248, -0.01512] | [-0.04418, -0.01990] | 0 |
| Recent | First 25 | +0.028935 | [+0.01023, +0.04764] | [-0.00144, +0.05931] | [-0.02153, +0.04697] | 12 |
| Recent | Next 75 | -0.020496 | [-0.02690, -0.01409] | [-0.03090, -0.01010] | [-0.04875, +0.00201] | 0 |
| Recent | Last 100 | -0.048730 | [-0.06331, -0.03415] | [-0.07241, -0.02505] | [-0.07732, -0.01156] | 0 |
| Private regime | First 25 | +0.000067 | [-0.01864, +0.01877] | [-0.03031, +0.03044] | [-0.03056, +0.02701] | 10 |
| Private regime | Next 75 | -0.135449 | [-0.14185, -0.12904] | [-0.14585, -0.12505] | [-0.15239, -0.09419] | 0 |
| Private regime | Last 100 | -0.196538 | [-0.21112, -0.18196] | [-0.22022, -0.17286] | [-0.22116, -0.12844] | 0 |
| Never commit | First 25 | +0.466190 | [+0.44749, +0.48489] | [+0.43582, +0.49656] | [+0.34770, +0.53886] | 16 |
| Never commit | Next 75 | +0.978567 | [+0.97216, +0.98497] | [+0.96817, +0.98897] | [+0.78222, +1.18534] | 16 |
| Never commit | Last 100 | +1.364342 | [+1.34976, +1.37892] | [+1.34066, +1.38802] | [+1.22631, +1.55629] | 16 |
| Delayed commit | First 25 | -0.027535 | [-0.04624, -0.00883] | [-0.05791, +0.00284] | [-0.03311, -0.01846] | 0 |
| Delayed commit | Next 75 | +0.000752 | [-0.00565, +0.00716] | [-0.00965, +0.01115] | [-0.00330, +0.00301] | 8 |
| Delayed commit | Last 100 | -0.012134 | [-0.02672, +0.00245] | [-0.03582, +0.01155] | [-0.01542, -0.00005] | 6 |
| Positive credit | First 25 | +0.087483 | [+0.06878, +0.10619] | [+0.05711, +0.11786] | [+0.04755, +0.11955] | 16 |
| Positive credit | Next 75 | +0.090345 | [+0.08394, +0.09675] | [+0.07994, +0.10075] | [+0.06888, +0.10408] | 16 |
| Positive credit | Last 100 | +0.012877 | [-0.00171, +0.02746] | [-0.01080, +0.03656] | [+0.00449, +0.02229] | 12 |
| Private commit | First 25 | +0.002611 | [-0.01609, +0.02131] | [-0.02776, +0.03299] | [-0.00509, +0.02053] | 10 |
| Private commit | Next 75 | -0.042412 | [-0.04882, -0.03601] | [-0.05281, -0.03201] | [-0.05333, -0.01740] | 0 |
| Private commit | Last 100 | -0.024587 | [-0.03917, -0.01001] | [-0.04827, -0.00091] | [-0.04239, -0.00805] | 0 |
| Shuffle credit | First 25 | +0.007035 | [-0.01205, +0.02612] | [-0.01844, +0.03251] | [+0.00126, +0.01122] | 6 |
| Shuffle credit | Next 75 | +0.025575 | [+0.00840, +0.04275] | [+0.00385, +0.04730] | [+0.02149, +0.02892] | 12 |
| Shuffle credit | Last 100 | +0.007155 | [-0.00976, +0.02407] | [-0.01483, +0.02915] | [+0.00365, +0.01240] | 6 |
| Local commit | First 25 | +0.127845 | [+0.10914, +0.14655] | [+0.09747, +0.15822] | [+0.03712, +0.15634] | 16 |
| Local commit | Next 75 | -0.108810 | [-0.11521, -0.10241] | [-0.11921, -0.09841] | [-0.12487, -0.03796] | 0 |
| Local commit | Last 100 | -0.009174 | [-0.02376, +0.00541] | [-0.03286, +0.01451] | [-0.03040, +0.01109] | 10 |
| No credit | First 25 | +0.033993 | [+0.00877, +0.05922] | [-0.00697, +0.07496] | [+0.01867, +0.03935] | 8 |
| No credit | Next 75 | +0.025049 | [+0.01157, +0.03853] | [+0.00316, +0.04694] | [+0.01769, +0.03236] | 10 |
| No credit | Last 100 | +0.033101 | [+0.00814, +0.05806] | [-0.00744, +0.07364] | [+0.02300, +0.04271] | 10 |
| No return | First 25 | -0.002755 | [-0.00442, -0.00109] | [-0.00545, -0.00006] | [-0.00374, -0.00055] | 0 |
| No return | Next 75 | -0.000104 | [-0.00250, +0.00229] | [-0.00400, +0.00379] | [-0.00216, +0.00129] | 4 |
| No return | Last 100 | -0.006443 | [-0.01499, +0.00210] | [-0.02032, +0.00744] | [-0.00818, -0.00049] | 4 |
| No size commit | First 25 | +0.025121 | [+0.01050, +0.03975] | [+0.00137, +0.04887] | [+0.01930, +0.02939] | 8 |
| No size commit | Next 75 | +0.083746 | [+0.01734, +0.15015] | [-0.02409, +0.19158] | [+0.05466, +0.09513] | 12 |
| No size commit | Last 100 | +0.068870 | [-0.01221, +0.14995] | [-0.06280, +0.20054] | [+0.04163, +0.07973] | 12 |
| Invert credit | First 25 | +0.009335 | [-0.00839, +0.02706] | [-0.01945, +0.03812] | [-0.00919, +0.02056] | 4 |
| Invert credit | Next 75 | +0.029439 | [+0.01337, +0.04551] | [+0.00334, +0.05554] | [+0.02265, +0.03691] | 12 |
| Invert credit | Last 100 | +0.027511 | [+0.00808, +0.04695] | [-0.00405, +0.05907] | [+0.01687, +0.03459] | 12 |

## Weather sensitivity

The support starts at logical byte 12,425. For weather alone this corresponds to byte 800 of the [reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses the first 1,024 original bytes. This changes the period in a familiar kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.

With that omission, the exhaustive comparison saved 0.019 of 853185.128 charged bits (0.000002%). Full saved +0.000000% against Base and +0.000000% against Null.

Consolidate savings against each control with weather omitted, in raw bits per byte.

| Control | First 25 | Next 75 | Last 100 |
| --- | ---: | ---: | ---: |
| Allow | +0.003661 | -0.041005 | -0.043653 |
| Recent | +0.032522 | -0.023048 | -0.054822 |
| Private regime | +0.000092 | -0.152387 | -0.221105 |
| Never commit | +0.506305 | +0.897694 | +1.308347 |
| Delayed commit | -0.030976 | +0.000846 | -0.013651 |
| Positive credit | +0.091957 | +0.104079 | +0.011701 |
| Private commit | -0.005095 | -0.048222 | -0.028633 |
| Shuffle credit | +0.006160 | +0.027333 | +0.007795 |
| Local commit | +0.143827 | -0.122412 | -0.010321 |
| No credit | +0.032645 | +0.017690 | +0.037799 |
| No return | -0.003098 | -0.000118 | -0.007248 |
| No size commit | +0.025838 | +0.095129 | +0.076435 |
| Invert credit | +0.004830 | +0.022655 | +0.031510 |

## Delayed credit and permanent writes

The original unrestricted writer supplies assignments to every rule. Each complete change group contributes one pending vector. A new or initially empty winner has no earlier vector to validate. Otherwise a stay or a return supplies exactly one validation. Positive means that the earlier vector strictly improved the likelihood of the new group in the routing archive. The table pools the 32 overlapping widths once per fragment.

| Sample | Complete groups | No prior vector | Stays | Positive on stays | Returns | Positive on returns | Evictions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Training | 224,496 | 38,628 | 110,729 | 60.250% | 75,139 | 56.811% | 31,949 |
| Support | 44,100 | 7,185 | 21,017 | 62.492% | 15,898 | 54.988% | 6,348 |
| Query | 44,100 | 6,906 | 21,603 | 63.899% | 15,591 | 56.347% | 6,063 |

### Which pending vectors became permanent?

Repeat each fragment under the 16 paired rules. Each entry counts admissions of earlier vectors. The first four numeric columns distinguish the validating group’s assignment and whether the earlier evidence helped. Acceptance divides admissions by all eligible validations, excluding groups without prior vectors. The same validation may recur across seeds. The private mixture has no single mask.

| Sample | Rule | Other stay | Other return | Positive stay | Positive return | Total | Eligible | Acceptance |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Support | Never commit | 0 | 0 | 0 | 0 | 0 | 590,640 | 0.000% |
| Support | Delayed commit | 126,128 | 114,496 | 210,144 | 139,872 | 590,640 | 590,640 | 100.000% |
| Support | Positive credit | 0 | 0 | 210,144 | 139,872 | 350,016 | 590,640 | 59.260% |
| Support | Consolidate | 118,204 | 85,212 | 208,378 | 137,424 | 549,218 | 590,640 | 92.987% |
| Support | Shuffle credit | 107,416 | 91,435 | 199,776 | 125,699 | 524,326 | 590,640 | 88.773% |
| Support | Local commit | 92,048 | 73,408 | 166,496 | 98,624 | 430,576 | 590,640 | 72.900% |
| Support | No credit | 118,204 | 85,212 | 191,280 | 99,014 | 493,710 | 590,640 | 83.589% |
| Support | No return | 118,204 | 107,276 | 208,378 | 138,810 | 572,668 | 590,640 | 96.957% |
| Support | No size commit | 86,058 | 63,996 | 203,656 | 131,572 | 485,282 | 590,640 | 82.162% |
| Support | Invert credit | 125,466 | 113,202 | 191,280 | 99,014 | 528,962 | 590,640 | 89.557% |
| Query | Never commit | 0 | 0 | 0 | 0 | 0 | 595,104 | 0.000% |
| Query | Delayed commit | 124,784 | 108,896 | 220,864 | 140,560 | 595,104 | 595,104 | 100.000% |
| Query | Positive credit | 0 | 0 | 220,864 | 140,560 | 361,424 | 595,104 | 60.733% |
| Query | Consolidate | 117,494 | 81,684 | 219,098 | 138,332 | 556,608 | 595,104 | 93.531% |
| Query | Shuffle credit | 106,153 | 86,624 | 209,677 | 126,231 | 528,685 | 595,104 | 88.839% |
| Query | Local commit | 89,664 | 68,096 | 176,352 | 100,896 | 435,008 | 595,104 | 73.098% |
| Query | No credit | 117,494 | 81,684 | 201,916 | 101,444 | 502,538 | 595,104 | 84.445% |
| Query | No return | 117,494 | 102,124 | 219,098 | 139,536 | 578,252 | 595,104 | 97.168% |
| Query | No size commit | 86,072 | 60,988 | 213,608 | 132,788 | 493,456 | 595,104 | 82.919% |
| Query | Invert credit | 124,334 | 107,772 | 201,916 | 101,444 | 535,466 | 595,104 | 89.979% |

## Repeated decisions and forecasts

Mask counts span the 144 query visits. Ablations show the effective mask when the corresponding credit, return or size indicator is suppressed, or credit is inverted. The last two columns compare complete forecast digests with Consolidate on the same visit.

| Rule | Distinct masks | Same mask | Same support path | Same query path |
| --- | ---: | ---: | ---: | ---: |
| Allow | — | — | 0 | 0 |
| Recent | — | — | 0 | 0 |
| Private regime | — | — | 0 | 0 |
| Never commit | 1 | 0 | 0 | 0 |
| Delayed commit | 1 | 54 | 54 | 54 |
| Positive credit | 1 | 0 | 0 | 0 |
| Private commit | — | — | 0 | 0 |
| Consolidate | 11 | 144 | 144 | 144 |
| Shuffle credit | 20 | 67 | 67 | 67 |
| Local commit | 4 | 26 | 26 | 26 |
| No credit | 8 | 58 | 58 | 58 |
| No return | 3 | 70 | 70 | 70 |
| No size commit | 7 | 56 | 56 | 56 |
| Invert credit | 11 | 58 | 58 | 58 |

Consolidate reproduced a Base path on 54 of 144 queries. Within visits 4,095 of 16,416 causal query forecasts repeated a path. Across support and query, 8,158 of 32,832 causal forecasts repeated a path. Including hindsight gives 8,238 repeats in 33,120 paths.

Seeds eight places apart use the same historical panel for Consolidate. Decimal masks encode writes in the eight credit, return and size cells, starting with the all-false cell.

| Home | Foreign masks for panels 1–8 | Local | Chronological R1–R4 |
| --- | --- | ---: | --- |
| Speech | 251, 255, 246, 251, 242, 183, 250, 255 | 255 | 255, 251, 251, 255 |
| ECG | 255, 255, 254, 251, 242, 170, 186, 255 | 255 | 255, 251, 251, 255 |
| EEG | 251, 255, 254, 251, 242, 170, 250, 255 | 255 | 255, 251, 251, 255 |
| Weather | 255, 255, 254, 251, 242, 247, 250, 255 | 255 | 255, 251, 251, 255 |
| Microscopy | 255, 255, 254, 251, 242, 247, 250, 255 | 255 | 255, 255, 251, 255 |
| Astronomy | 255, 255, 251, 251, 242, 247, 254, 255 | 187 | 255, 255, 255, 255 |
| Seismogram | 255, 255, 251, 251, 242, 247, 250, 255 | 0 | 255, 255, 251, 255 |
| Satellite | 255, 255, 251, 255, 250, 247, 255, 255 | 162 | 255, 255, 255, 255 |
| Multilingual | 251, 255, 254, 251, 243, 255, 251, 255 | 0 | 255, 255, 251, 251 |

## Support-selected forecasts

Loss is in raw bits per byte. Lower is better. The first least costly method on the full 200 support bytes remains fixed through all query prefixes. Native contains the original seven methods. Previous contains columns 0–102 including the prior regime controls. Base adds controls 103–106. Full adds Consolidate to Base. Null adds Shuffle credit to Base. Restricted menus remove the first six native controls and retain neutral.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.439589 | 6.046748 | 5.667646 |
| Delayed | 6.388037 | 5.854141 | 5.451561 |
| Transfer | 6.437441 | 6.110969 | 5.760251 |
| Cold | 6.846785 | 6.594930 | 6.304876 |
| Fresh0 | 6.834807 | 6.403523 | 5.949215 |
| Fresh14 | 6.723319 | 6.228129 | 5.750679 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 7.036186 | 6.308993 | 5.814638 |
| Phase | 7.015801 | 6.817184 | 6.764022 |
| Shared | 6.501146 | 6.153013 | 5.791034 |
| Split | 6.505576 | 5.823773 | 5.416448 |
| Xor | 6.598122 | 5.831573 | 5.483486 |
| Sub | 6.496890 | 5.887893 | 5.607657 |
| Add | 6.886756 | 6.662812 | 6.560750 |
| Memory0 | 6.598122 | 5.831573 | 5.483486 |
| Memory1 | 6.985300 | 6.627936 | 6.530132 |
| Memory2 | 6.368268 | 5.688537 | 5.355787 |
| Memory3 | 6.905492 | 6.672718 | 6.589172 |
| Memory4 | 6.487101 | 5.715140 | 5.381323 |
| Memory5 | 7.072501 | 6.648139 | 6.547428 |
| Memory6 | 6.087914 | 5.441253 | 5.092541 |
| Memory7 | 6.800179 | 6.637598 | 6.554636 |
| Memory8 | 6.800179 | 6.637598 | 6.554636 |
| Memory9 | 6.087914 | 5.441253 | 5.092541 |
| Memory10 | 7.072501 | 6.648139 | 6.547428 |
| Memory11 | 6.487101 | 5.715140 | 5.381323 |
| Memory12 | 6.905492 | 6.672718 | 6.589172 |
| Memory13 | 6.368268 | 5.688537 | 5.355787 |
| Memory14 | 6.985300 | 6.627936 | 6.530132 |
| Memory15 | 6.598122 | 5.831573 | 5.483486 |
| Small private | 6.092953 | 5.397505 | 5.040937 |
| Small | 6.072317 | 5.394207 | 5.036411 |
| Uniform | 6.075363 | 5.749482 | 5.566019 |
| Private | 6.011985 | 5.390690 | 5.024350 |
| Adapt | 6.038163 | 5.383298 | 5.022422 |
| Marginal | 6.598122 | 5.831573 | 5.483486 |
| Winner | 6.708811 | 5.743015 | 5.192574 |
| Runner | 6.712238 | 5.839500 | 5.348340 |
| Nearest | 6.158862 | 5.451159 | 5.038731 |
| Half | 6.379426 | 5.569593 | 5.164929 |
| Matching | 6.693226 | 5.933074 | 5.508997 |
| Positive | 6.804685 | 5.757570 | 5.198467 |
| Online | 6.274322 | 5.498350 | 5.092111 |
| Graph | 6.262680 | 5.474033 | 5.062323 |
| Static | 6.394527 | 5.682453 | 5.276962 |
| Refit | 6.400704 | 5.665128 | 5.218736 |
| Arrival | 7.014016 | 6.927277 | 6.745520 |
| Reverse | 5.605388 | 5.482175 | 5.231233 |
| Random | 6.755145 | 6.763354 | 6.562380 |
| Independent | 6.420699 | 5.707688 | 5.315557 |
| Span | 6.392021 | 5.688750 | 5.278589 |
| None | 6.598122 | 5.831573 | 5.483486 |
| One | 6.216565 | 5.604208 | 5.218382 |
| Immediate | 6.219883 | 5.614950 | 5.225919 |
| Threshold | 6.233086 | 5.585470 | 5.206137 |
| Growth | 6.216007 | 5.602755 | 5.217493 |
| Shuffle growth | 6.215939 | 5.601630 | 5.217125 |
| Local growth | 6.234312 | 5.607287 | 5.215057 |
| Random mask | 6.217956 | 5.607769 | 5.221119 |
| Exclusive | 6.216178 | 5.601942 | 5.216585 |
| Hard single | 6.215697 | 5.603372 | 5.218108 |
| Mixture growth | 6.218685 | 5.600121 | 5.212165 |
| Local mixture growth | 6.226849 | 5.589923 | 5.205167 |
| Global change | 6.728611 | 6.610290 | 6.423453 |
| Phase change | 6.598122 | 5.831573 | 5.483486 |
| Suffix change | 6.444907 | 6.181517 | 5.969291 |
| Separate | 6.205955 | 5.515557 | 5.076650 |
| Always merge | 6.205955 | 5.522355 | 5.164285 |
| Validation | 6.205955 | 5.490063 | 5.062924 |
| Distance | 6.205955 | 5.496854 | 5.093689 |
| Merge | 6.205955 | 5.503400 | 5.076217 |
| Shuffle merge | 6.205955 | 5.514028 | 5.101176 |
| Local merge | 6.205955 | 5.493036 | 5.060222 |
| Random pairs | 6.205955 | 5.668508 | 5.326373 |
| No validation | 6.205955 | 5.513181 | 5.081293 |
| No distance | 6.205955 | 5.508270 | 5.076064 |
| Fresh pairs | 6.205955 | 5.512341 | 5.081655 |
| Memoryless age | 6.509499 | 5.819617 | 5.478134 |
| All ages | 6.927239 | 6.402615 | 5.817119 |
| First age | 6.682033 | 5.952853 | 5.521223 |
| Flat hazard | 6.736924 | 6.844548 | 6.686002 |
| Falling | 6.554852 | 6.146953 | 5.803957 |
| Rising | 7.631964 | 8.147469 | 8.480968 |
| Private hazard | 6.601585 | 5.855219 | 5.453396 |
| Duration | 6.553976 | 5.857931 | 5.495730 |
| Shuffle cuts | 6.546402 | 5.849119 | 5.492741 |
| Local duration | 6.559582 | 5.845012 | 5.453743 |
| Scrambled | 6.553862 | 5.851062 | 5.498962 |
| Shared counts | 6.693372 | 6.520337 | 6.309570 |
| Short age | 6.537516 | 5.841927 | 5.488144 |
| Deny | 6.438610 | 5.885689 | 5.574109 |
| Allow | 6.302962 | 5.805033 | 5.432373 |
| Recent | 6.328642 | 5.823417 | 5.436601 |
| Restart | 6.740606 | 6.270216 | 5.997613 |
| No archive | 6.540193 | 6.043089 | 5.728635 |
| Private regime | 6.299774 | 5.729985 | 5.315982 |
| Regime | 6.291794 | 5.765039 | 5.390205 |
| Shuffle reads | 6.354279 | 5.840586 | 5.486025 |
| Local regime | 6.286684 | 5.739269 | 5.331865 |
| Swap identity | 6.300824 | 5.836091 | 5.522110 |
| No fit | 6.291832 | 5.764191 | 5.383520 |
| No lag | 6.287810 | 5.790795 | 5.415489 |
| No size | 6.363914 | 5.812835 | 5.464708 |
| Never commit | 6.765897 | 6.682028 | 6.572443 |
| Delayed commit | 6.272172 | 5.825236 | 5.455809 |
| Positive credit | 6.387190 | 5.921185 | 5.516289 |
| Private commit | 6.302318 | 5.800399 | 5.437164 |
| Consolidate | 6.299707 | 5.831555 | 5.465036 |
| Shuffle credit | 6.306742 | 5.852495 | 5.479083 |
| Local commit | 6.427552 | 5.781909 | 5.435626 |
| No credit | 6.333700 | 5.858840 | 5.495229 |
| No return | 6.296952 | 5.830788 | 5.461431 |
| No size commit | 6.324829 | 5.900645 | 5.534016 |
| Invert credit | 6.309042 | 5.855969 | 5.490998 |
| Native | 6.395228 | 5.857183 | 5.452693 |
| Previous | 5.748070 | 5.192443 | 4.819115 |
| Base | 5.748070 | 5.192443 | 4.819115 |
| Full | 5.748070 | 5.192443 | 4.819115 |
| Null | 5.748070 | 5.192443 | 4.819115 |
| Restricted base | 5.799342 | 5.224212 | 4.879394 |
| Restricted full | 5.799342 | 5.224212 | 4.879394 |
| Restricted null | 5.799342 | 5.224212 | 4.879394 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Null vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted null vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Previous vs Native | +1.908854 | [+1.82607, +1.99143] | [+1.85181, +1.96569] | [+1.59334, +2.16873] | 16 | 120 |
| Full vs Pool | +2.556469 | [+2.50998, +2.60282] | [+2.51770, +2.59509] | [+2.27490, +2.89027] | 16 | 144 |
| Full vs Delayed | +1.905444 | [+1.82143, +1.98924] | [+1.84940, +1.96128] | [+1.58953, +2.16623] | 16 | 123 |
| Consolidate vs Base | -1.946041 | [-1.98049, -1.91162] | [-1.99927, -1.89285] | [-2.16346, -1.77639] | 0 | 144 |
| Delayed commit vs Allow | -0.070607 | [-0.07064, -0.07057] | [-0.07064, -0.07058] | [-0.08475, -0.04435] | 0 | 144 |
| Positive credit vs Delayed commit | -0.182215 | [-0.18231, -0.18213] | [-0.18229, -0.18214] | [-0.21494, -0.13941] | 0 | 144 |
| Positive credit vs Allow | -0.252822 | [-0.25295, -0.25270] | [-0.25293, -0.25272] | [-0.29970, -0.20534] | 0 | 144 |
| Private commit vs Positive credit | +0.238388 | [+0.23827, +0.23851] | [+0.23829, +0.23849] | [+0.20723, +0.26828] | 16 | 144 |
| Private commit vs Allow | -0.014434 | [-0.01444, -0.01443] | [-0.01444, -0.01443] | [-0.06374, +0.02798] | 0 | 144 |
| Private commit vs Private regime | -0.365100 | [-0.36528, -0.36492] | [-0.36525, -0.36495] | [-0.46164, -0.21089] | 0 | 144 |
| Local commit vs Private commit | +0.004635 | [+0.00463, +0.00464] | [+0.00463, +0.00464] | [-0.00688, +0.03998] | 16 | 144 |
| Base vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Base vs Native | +1.908854 | [+1.82607, +1.99143] | [+1.85181, +1.96569] | [+1.59334, +2.16873] | 16 | 120 |
| Full vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Native | +1.908854 | [+1.82607, +1.99143] | [+1.85181, +1.96569] | [+1.59334, +2.16873] | 16 | 120 |
| Null vs Previous | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Null vs Native | +1.908854 | [+1.82607, +1.99143] | [+1.85181, +1.96569] | [+1.59334, +2.16873] | 16 | 120 |
| Consolidate vs Previous | -1.946041 | [-1.98049, -1.91162] | [-1.99927, -1.89285] | [-2.16346, -1.77639] | 0 | 144 |
| Consolidate vs Native | -0.037187 | [-0.12956, +0.05494] | [-0.11599, +0.04137] | [-0.33594, +0.37555] | 7 | 144 |
| Consolidate vs Pool | +0.610428 | [+0.54667, +0.67400] | [+0.53326, +0.68742] | [+0.31372, +1.02702] | 16 | 144 |
| Consolidate vs Delayed | -0.040597 | [-0.13360, +0.05215] | [-0.11748, +0.03604] | [-0.33979, +0.37419] | 7 | 144 |
| Consolidate vs Transfer | +0.889429 | [+0.79570, +0.98291] | [+0.77467, +1.00393] | [+0.61584, +1.20231] | 16 | 144 |
| Consolidate vs Cold | +2.530283 | [+2.37923, +2.68131] | [+2.39041, +2.67012] | [+1.95982, +3.10265] | 16 | 144 |
| Consolidate vs Fresh0 | +1.458744 | [+1.36124, +1.55616] | [+1.36766, +1.54974] | [+1.17476, +1.93090] | 16 | 144 |
| Consolidate vs Fresh14 | +0.860591 | [+0.76749, +0.95355] | [+0.78058, +0.94046] | [+0.55038, +1.34061] | 16 | 144 |
| Consolidate vs Neutral | +7.637378 | [+7.60595, +7.66880] | [+7.58661, +7.68814] | [+6.84066, +8.67944] | 16 | 144 |
| Consolidate vs Top4 | +1.053288 | [+1.02143, +1.08512] | [+1.00157, +1.10499] | [+0.71435, +1.33053] | 16 | 144 |
| Consolidate vs Phase | +3.913605 | [+3.88198, +3.94522] | [+3.86231, +3.96488] | [+3.01631, +4.45554] | 16 | 144 |
| Consolidate vs Shared | +0.982171 | [+0.95031, +1.01401] | [+0.93044, +1.03388] | [+0.60998, +1.19342] | 16 | 144 |
| Consolidate vs Split | -0.146386 | [-0.17835, -0.11444] | [-0.19829, -0.09450] | [-0.52649, +0.05532] | 0 | 144 |
| Consolidate vs Xor | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 | 144 |
| Consolidate vs Sub | +0.429692 | [+0.39778, +0.46158] | [+0.37787, +0.48149] | [-0.27841, +0.72632] | 16 | 144 |
| Consolidate vs Add | +3.301185 | [+3.26951, +3.33284] | [+3.24980, +3.35255] | [+2.65782, +3.82038] | 16 | 144 |
| Consolidate vs Memory0 | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 | 144 |
| Consolidate vs Memory1 | +3.208937 | [+3.17726, +3.24060] | [+3.15754, +3.26032] | [+2.56632, +3.77311] | 16 | 144 |
| Consolidate vs Memory2 | -0.329146 | [-0.36113, -0.29718] | [-0.38108, -0.27723] | [-0.53287, -0.12443] | 0 | 144 |
| Consolidate vs Memory3 | +3.386814 | [+3.35515, +3.41847] | [+3.33545, +3.43817] | [+2.75118, +3.92248] | 16 | 144 |
| Consolidate vs Memory4 | -0.252211 | [-0.28419, -0.22025] | [-0.30413, -0.20031] | [-0.39511, -0.04635] | 0 | 144 |
| Consolidate vs Memory5 | +3.261046 | [+3.22937, +3.29271] | [+3.20966, +3.31242] | [+2.61453, +3.79198] | 16 | 144 |
| Consolidate vs Memory6 | -1.122259 | [-1.15433, -1.09021] | [-1.17432, -1.07022] | [-1.36432, -0.89492] | 0 | 144 |
| Consolidate vs Memory7 | +3.282764 | [+3.25109, +3.31442] | [+3.23138, +3.33413] | [+2.65090, +3.78968] | 16 | 144 |
| Consolidate vs Memory8 | +3.282764 | [+3.25109, +3.31442] | [+3.23138, +3.33413] | [+2.65090, +3.78968] | 16 | 144 |
| Consolidate vs Memory9 | -1.122259 | [-1.15433, -1.09021] | [-1.17432, -1.07022] | [-1.36432, -0.89492] | 0 | 144 |
| Consolidate vs Memory10 | +3.261046 | [+3.22937, +3.29271] | [+3.20966, +3.31242] | [+2.61453, +3.79198] | 16 | 144 |
| Consolidate vs Memory11 | -0.252211 | [-0.28419, -0.22025] | [-0.30413, -0.20031] | [-0.39511, -0.04635] | 0 | 144 |
| Consolidate vs Memory12 | +3.386814 | [+3.35515, +3.41847] | [+3.33545, +3.43817] | [+2.75118, +3.92248] | 16 | 144 |
| Consolidate vs Memory13 | -0.329146 | [-0.36113, -0.29718] | [-0.38108, -0.27723] | [-0.53287, -0.12443] | 0 | 144 |
| Consolidate vs Memory14 | +3.208937 | [+3.17726, +3.24060] | [+3.15754, +3.26032] | [+2.56632, +3.77311] | 16 | 144 |
| Consolidate vs Memory15 | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 | 144 |
| Consolidate vs Small private | -1.277730 | [-1.30981, -1.24567] | [-1.32982, -1.22567] | [-1.49148, -1.07438] | 0 | 144 |
| Consolidate vs Small | -1.291368 | [-1.32419, -1.25857] | [-1.34465, -1.23811] | [-1.50636, -1.08605] | 0 | 144 |
| Consolidate vs Uniform | +0.304243 | [+0.27232, +0.33615] | [+0.25241, +0.35606] | [+0.04279, +0.59350] | 16 | 144 |
| Consolidate vs Private | -1.327703 | [-1.35979, -1.29564] | [-1.37980, -1.27563] | [-1.51950, -1.12512] | 0 | 144 |
| Consolidate vs Adapt | -1.333514 | [-1.36371, -1.30334] | [-1.38254, -1.28451] | [-1.53364, -1.12902] | 0 | 144 |
| Consolidate vs Marginal | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 | 144 |
| Consolidate vs Winner | -0.820877 | [-0.85291, -0.78886] | [-0.87289, -0.76888] | [-1.01395, -0.58121] | 0 | 144 |
| Consolidate vs Runner | -0.351584 | [-0.38357, -0.31962] | [-0.40352, -0.29967] | [-0.49755, -0.21647] | 0 | 144 |
| Consolidate vs Nearest | -1.284376 | [-1.31646, -1.25231] | [-1.33646, -1.23231] | [-1.47724, -1.08758] | 0 | 144 |
| Consolidate vs Half | -0.904165 | [-0.93621, -0.87214] | [-0.95619, -0.85216] | [-1.05636, -0.73986] | 0 | 144 |
| Consolidate vs Matching | +0.132446 | [+0.10051, +0.16437] | [+0.08058, +0.18429] | [-0.18723, +0.34548] | 14 | 144 |
| Consolidate vs Positive | -0.803122 | [-0.83516, -0.77111] | [-0.85513, -0.75113] | [-0.98882, -0.56839] | 0 | 144 |
| Consolidate vs Online | -1.123554 | [-1.15562, -1.09151] | [-1.17562, -1.07151] | [-1.29784, -0.97435] | 0 | 144 |
| Consolidate vs Graph | -1.213299 | [-1.25418, -1.17244] | [-1.27968, -1.14695] | [-1.38891, -1.06365] | 0 | 144 |
| Consolidate vs Static | -0.566631 | [-0.59864, -0.53464] | [-0.61861, -0.51468] | [-0.68065, -0.37176] | 0 | 144 |
| Consolidate vs Refit | -0.742057 | [-0.77408, -0.71005] | [-0.79406, -0.69008] | [-0.84888, -0.57325] | 0 | 144 |
| Consolidate vs Arrival | +3.857863 | [+3.82623, +3.88948] | [+3.80656, +3.90915] | [+2.96525, +4.37355] | 16 | 144 |
| Consolidate vs Reverse | -0.704404 | [-0.73643, -0.67240] | [-0.75640, -0.65243] | [-1.48258, -0.48215] | 0 | 144 |
| Consolidate vs Random | +3.306096 | [+3.27442, +3.33775] | [+3.25472, +3.35746] | [+2.67183, +3.74708] | 16 | 144 |
| Consolidate vs Independent | -0.450353 | [-0.48381, -0.41692] | [-0.50467, -0.39605] | [-0.56792, -0.26057] | 0 | 144 |
| Consolidate vs Span | -0.561729 | [-0.59397, -0.52951] | [-0.61408, -0.50940] | [-0.68330, -0.38719] | 0 | 144 |
| Consolidate vs None | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 | 144 |
| Consolidate vs One | -0.743122 | [-0.77515, -0.71112] | [-0.79512, -0.69114] | [-0.87197, -0.58822] | 0 | 144 |
| Consolidate vs Immediate | -0.720414 | [-0.75244, -0.68841] | [-0.77241, -0.66844] | [-0.84119, -0.57983] | 0 | 144 |
| Consolidate vs Threshold | -0.780015 | [-0.81205, -0.74801] | [-0.83202, -0.72803] | [-0.91383, -0.63692] | 0 | 144 |
| Consolidate vs Growth | -0.745801 | [-0.77762, -0.71401] | [-0.79746, -0.69417] | [-0.87501, -0.59136] | 0 | 144 |
| Consolidate vs Shuffle growth | -0.746910 | [-0.77921, -0.71463] | [-0.79911, -0.69474] | [-0.87684, -0.59289] | 0 | 144 |
| Consolidate vs Local growth | -0.753141 | [-0.78517, -0.72113] | [-0.80514, -0.70116] | [-0.88782, -0.60687] | 0 | 144 |
| Consolidate vs Random mask | -0.734877 | [-0.76618, -0.70360] | [-0.78570, -0.68407] | [-0.86261, -0.58052] | 0 | 144 |
| Consolidate vs Exclusive | -0.748535 | [-0.78068, -0.71641] | [-0.80073, -0.69636] | [-0.87811, -0.59434] | 0 | 144 |
| Consolidate vs Hard single | -0.743946 | [-0.77536, -0.71256] | [-0.79495, -0.69297] | [-0.87290, -0.58988] | 0 | 144 |
| Consolidate vs Mixture growth | -0.761854 | [-0.80031, -0.72342] | [-0.82430, -0.69943] | [-0.90025, -0.60197] | 0 | 144 |
| Consolidate vs Local mixture growth | -0.782937 | [-0.81497, -0.75093] | [-0.83494, -0.73095] | [-0.92021, -0.63445] | 0 | 144 |
| Consolidate vs Global change | +2.887533 | [+2.85583, +2.91922] | [+2.83609, +2.93896] | [+2.48050, +3.28081] | 16 | 144 |
| Consolidate vs Phase change | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 | 144 |
| Consolidate vs Suffix change | +1.519227 | [+1.48741, +1.55102] | [+1.46758, +1.57086] | [+1.06456, +1.77354] | 16 | 144 |
| Consolidate vs Separate | -1.170134 | [-1.20221, -1.13809] | [-1.22220, -1.11809] | [-1.36834, -0.97326] | 0 | 144 |
| Consolidate vs Always merge | -0.906105 | [-0.93815, -0.87408] | [-0.95813, -0.85410] | [-1.08176, -0.71908] | 0 | 144 |
| Consolidate vs Validation | -1.211489 | [-1.24356, -1.17944] | [-1.26357, -1.15943] | [-1.40889, -1.01823] | 0 | 144 |
| Consolidate vs Distance | -1.118799 | [-1.15086, -1.08675] | [-1.17086, -1.06676] | [-1.30554, -0.91429] | 0 | 144 |
| Consolidate vs Merge | -1.171439 | [-1.21353, -1.12939] | [-1.23978, -1.10314] | [-1.36616, -0.97527] | 0 | 144 |
| Consolidate vs Shuffle merge | -1.096241 | [-1.14623, -1.04629] | [-1.16887, -1.02365] | [-1.28279, -0.89955] | 0 | 144 |
| Consolidate vs Local merge | -1.219629 | [-1.25171, -1.18757] | [-1.27171, -1.16757] | [-1.41818, -1.02320] | 0 | 144 |
| Consolidate vs Random pairs | -0.417765 | [-0.60154, -0.23415] | [-0.71616, -0.11953] | [-0.58491, -0.22759] | 0 | 144 |
| Consolidate vs No validation | -1.156147 | [-1.19277, -1.11956] | [-1.21560, -1.09673] | [-1.35133, -0.96047] | 0 | 144 |
| Consolidate vs No distance | -1.171900 | [-1.21080, -1.13303] | [-1.23506, -1.10878] | [-1.36954, -0.97744] | 0 | 144 |
| Consolidate vs Fresh pairs | -1.155054 | [-1.18712, -1.12301] | [-1.20712, -1.10301] | [-1.35168, -0.95628] | 0 | 144 |
| Consolidate vs Memoryless age | +0.039462 | [+0.00751, +0.07139] | [-0.01242, +0.09132] | [-0.26301, +0.25107] | 12 | 144 |
| Consolidate vs All ages | +1.060760 | [+1.02891, +1.09260] | [+1.00904, +1.11246] | [+0.75877, +1.31993] | 16 | 144 |
| Consolidate vs First age | +0.169281 | [+0.13734, +0.20120] | [+0.11742, +0.22112] | [-0.15908, +0.38841] | 16 | 144 |
| Consolidate vs Flat hazard | +3.678544 | [+3.64690, +3.71017] | [+3.62722, +3.72985] | [+3.37206, +4.11791] | 16 | 144 |
| Consolidate vs Falling | +1.021106 | [+0.98925, +1.05294] | [+0.96938, +1.07281] | [+0.58167, +1.27050] | 16 | 144 |
| Consolidate vs Rising | +9.086445 | [+9.05506, +9.11782] | [+9.03587, +9.13701] | [+8.07323, +9.91544] | 16 | 144 |
| Consolidate vs Private hazard | -0.035067 | [-0.06702, -0.00313] | [-0.08696, +0.01680] | [-0.33318, +0.18260] | 2 | 144 |
| Consolidate vs Duration | +0.092475 | [+0.04372, +0.14121] | [+0.01330, +0.17163] | [-0.22722, +0.30972] | 14 | 144 |
| Consolidate vs Shuffle cuts | +0.083471 | [+0.03566, +0.13126] | [+0.00768, +0.15924] | [-0.22958, +0.30220] | 14 | 144 |
| Consolidate vs Local duration | -0.034023 | [-0.06598, -0.00209] | [-0.08591, +0.01785] | [-0.34556, +0.16820] | 2 | 144 |
| Consolidate vs Scrambled | +0.102213 | [+0.03932, +0.16510] | [+0.00007, +0.20435] | [-0.20358, +0.32009] | 14 | 144 |
| Consolidate vs Shared counts | +2.544426 | [+2.23446, +2.85434] | [+2.04107, +3.04774] | [+2.22153, +2.89605] | 16 | 144 |
| Consolidate vs Short age | +0.069620 | [+0.02360, +0.11562] | [-0.00511, +0.14433] | [-0.24687, +0.28395] | 12 | 144 |
| Consolidate vs Deny | +0.328617 | [+0.29670, +0.36052] | [+0.27678, +0.38043] | [+0.22400, +0.56581] | 16 | 144 |
| Consolidate vs Allow | -0.098406 | [-0.13037, -0.06646] | [-0.15031, -0.04653] | [-0.11774, -0.05267] | 0 | 144 |
| Consolidate vs Recent | -0.085667 | [-0.11763, -0.05373] | [-0.13757, -0.03379] | [-0.15759, -0.00352] | 0 | 144 |
| Consolidate vs Restart | +1.604557 | [+1.57275, +1.63634] | [+1.55292, +1.65617] | [+1.15819, +1.97802] | 16 | 144 |
| Consolidate vs No archive | +0.794177 | [+0.76230, +0.82604] | [+0.74242, +0.84592] | [+0.55064, +1.00228] | 16 | 144 |
| Consolidate vs Private regime | -0.449072 | [-0.48107, -0.41710] | [-0.50103, -0.39714] | [-0.51782, -0.30247] | 0 | 144 |
| Consolidate vs Regime | -0.225451 | [-0.29085, -0.16007] | [-0.33165, -0.11927] | [-0.26245, -0.16376] | 0 | 144 |
| Consolidate vs Shuffle reads | +0.063237 | [-0.08312, +0.20929] | [-0.11840, +0.24457] | [+0.01207, +0.14586] | 8 | 144 |
| Consolidate vs Local regime | -0.401219 | [-0.43321, -0.36925] | [-0.45317, -0.34929] | [-0.46173, -0.25291] | 0 | 144 |
| Consolidate vs Swap identity | +0.171954 | [+0.10518, +0.23868] | [+0.06352, +0.28034] | [+0.04252, +0.26995] | 12 | 144 |
| Consolidate vs No fit | -0.245593 | [-0.31180, -0.17940] | [-0.35311, -0.13809] | [-0.28521, -0.18681] | 0 | 144 |
| Consolidate vs No lag | -0.149274 | [-0.20642, -0.09216] | [-0.24206, -0.05651] | [-0.17627, -0.13135] | 0 | 144 |
| Consolidate vs No size | -0.000986 | [-0.10685, +0.10483] | [-0.17289, +0.17088] | [-0.06498, +0.12305] | 6 | 144 |
| Consolidate vs Never commit | +3.336413 | [+3.30474, +3.36807] | [+3.28504, +3.38777] | [+2.84478, +3.83910] | 16 | 144 |
| Consolidate vs Delayed commit | -0.027799 | [-0.05975, +0.00414] | [-0.07969, +0.02407] | [-0.03547, -0.00832] | 4 | 90 |
| Consolidate vs Positive credit | +0.154416 | [+0.12248, +0.18633] | [+0.10256, +0.20626] | [+0.11740, +0.18196] | 16 | 144 |
| Consolidate vs Private commit | -0.083972 | [-0.11593, -0.05203] | [-0.13587, -0.03210] | [-0.10114, -0.04778] | 0 | 144 |
| Consolidate vs Shuffle credit | +0.042322 | [+0.00461, +0.08002] | [-0.00275, +0.08737] | [+0.03021, +0.04711] | 10 | 77 |
| Consolidate vs Local commit | -0.088608 | [-0.12057, -0.05667] | [-0.14051, -0.03673] | [-0.10992, -0.04737] | 0 | 118 |
| Consolidate vs No credit | +0.090966 | [+0.03840, +0.14350] | [+0.00561, +0.17629] | [+0.07005, +0.11662] | 12 | 86 |
| Consolidate vs No return | -0.010862 | [-0.02430, +0.00258] | [-0.03269, +0.01097] | [-0.01441, -0.00196] | 4 | 74 |
| Consolidate vs No size commit | +0.207823 | [+0.00857, +0.40725] | [-0.11581, +0.53163] | [+0.13252, +0.23535] | 12 | 88 |
| Consolidate vs Invert credit | +0.078219 | [+0.03552, +0.12090] | [+0.00888, +0.14753] | [+0.05873, +0.09869] | 12 | 86 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Null vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted null vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Previous vs Native | +1.963834 | [+1.88167, +2.04580] | [+1.90905, +2.01841] | [+1.65153, +2.22777] | 16 |
| Full vs Pool | +2.621613 | [+2.57606, +2.66703] | [+2.58454, +2.65855] | [+2.34445, +2.95386] | 16 |
| Full vs Delayed | +1.970589 | [+1.88742, +2.05355] | [+1.91526, +2.02571] | [+1.65908, +2.22982] | 16 |
| Consolidate vs Base | -2.011186 | [-2.04797, -1.97444] | [-2.06845, -1.95396] | [-2.22705, -1.84532] | 0 |
| Delayed commit vs Allow | -0.070607 | [-0.07064, -0.07057] | [-0.07064, -0.07058] | [-0.08475, -0.04435] | 0 |
| Positive credit vs Delayed commit | -0.182215 | [-0.18231, -0.18213] | [-0.18229, -0.18214] | [-0.21494, -0.13941] | 0 |
| Positive credit vs Allow | -0.252822 | [-0.25295, -0.25270] | [-0.25293, -0.25272] | [-0.29970, -0.20534] | 0 |
| Private commit vs Positive credit | +0.238388 | [+0.23827, +0.23851] | [+0.23829, +0.23849] | [+0.20723, +0.26828] | 16 |
| Private commit vs Allow | -0.014434 | [-0.01444, -0.01443] | [-0.01444, -0.01443] | [-0.06374, +0.02798] | 0 |
| Private commit vs Private regime | -0.365100 | [-0.36528, -0.36492] | [-0.36525, -0.36495] | [-0.46164, -0.21089] | 0 |
| Local commit vs Private commit | +0.004635 | [+0.00463, +0.00464] | [+0.00463, +0.00464] | [-0.00688, +0.03998] | 16 |
| Base vs Previous | +0.004948 | [+0.00266, +0.00723] | [+0.00307, +0.00683] | [+0.00000, +0.00559] | 13 |
| Base vs Native | +1.968783 | [+1.88665, +2.05071] | [+1.91373, +2.02363] | [+1.65706, +2.22777] | 16 |
| Full vs Previous | +0.004948 | [+0.00266, +0.00723] | [+0.00307, +0.00683] | [+0.00000, +0.00559] | 13 |
| Full vs Native | +1.968783 | [+1.88665, +2.05071] | [+1.91373, +2.02363] | [+1.65706, +2.22777] | 16 |
| Null vs Previous | +0.004948 | [+0.00266, +0.00723] | [+0.00307, +0.00683] | [+0.00000, +0.00559] | 13 |
| Null vs Native | +1.968783 | [+1.88665, +2.05071] | [+1.91373, +2.02363] | [+1.65706, +2.22777] | 16 |
| Consolidate vs Previous | -2.006237 | [-2.04292, -1.96960] | [-2.06301, -1.94951] | [-2.22705, -1.83974] | 0 |
| Consolidate vs Native | -0.042403 | [-0.13452, +0.04947] | [-0.11948, +0.03442] | [-0.34183, +0.37419] | 7 |
| Consolidate vs Pool | +0.610428 | [+0.54667, +0.67400] | [+0.53326, +0.68742] | [+0.31372, +1.02702] | 16 |
| Consolidate vs Delayed | -0.040597 | [-0.13360, +0.05215] | [-0.11748, +0.03604] | [-0.33979, +0.37419] | 7 |
| Consolidate vs Transfer | +0.889429 | [+0.79570, +0.98291] | [+0.77467, +1.00393] | [+0.61584, +1.20231] | 16 |
| Consolidate vs Cold | +2.530283 | [+2.37923, +2.68131] | [+2.39041, +2.67012] | [+1.95982, +3.10265] | 16 |
| Consolidate vs Fresh0 | +1.458744 | [+1.36124, +1.55616] | [+1.36766, +1.54974] | [+1.17476, +1.93090] | 16 |
| Consolidate vs Fresh14 | +0.860591 | [+0.76749, +0.95355] | [+0.78058, +0.94046] | [+0.55038, +1.34061] | 16 |
| Consolidate vs Neutral | +7.637378 | [+7.60595, +7.66880] | [+7.58661, +7.68814] | [+6.84066, +8.67944] | 16 |
| Consolidate vs Top4 | +1.053288 | [+1.02143, +1.08512] | [+1.00157, +1.10499] | [+0.71435, +1.33053] | 16 |
| Consolidate vs Phase | +3.913605 | [+3.88198, +3.94522] | [+3.86231, +3.96488] | [+3.01631, +4.45554] | 16 |
| Consolidate vs Shared | +0.982171 | [+0.95031, +1.01401] | [+0.93044, +1.03388] | [+0.60998, +1.19342] | 16 |
| Consolidate vs Split | -0.146386 | [-0.17835, -0.11444] | [-0.19829, -0.09450] | [-0.52649, +0.05532] | 0 |
| Consolidate vs Xor | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 |
| Consolidate vs Sub | +0.429692 | [+0.39778, +0.46158] | [+0.37787, +0.48149] | [-0.27841, +0.72632] | 16 |
| Consolidate vs Add | +3.301185 | [+3.26951, +3.33284] | [+3.24980, +3.35255] | [+2.65782, +3.82038] | 16 |
| Consolidate vs Memory0 | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 |
| Consolidate vs Memory1 | +3.208937 | [+3.17726, +3.24060] | [+3.15754, +3.26032] | [+2.56632, +3.77311] | 16 |
| Consolidate vs Memory2 | -0.329146 | [-0.36113, -0.29718] | [-0.38108, -0.27723] | [-0.53287, -0.12443] | 0 |
| Consolidate vs Memory3 | +3.386814 | [+3.35515, +3.41847] | [+3.33545, +3.43817] | [+2.75118, +3.92248] | 16 |
| Consolidate vs Memory4 | -0.252211 | [-0.28419, -0.22025] | [-0.30413, -0.20031] | [-0.39511, -0.04635] | 0 |
| Consolidate vs Memory5 | +3.261046 | [+3.22937, +3.29271] | [+3.20966, +3.31242] | [+2.61453, +3.79198] | 16 |
| Consolidate vs Memory6 | -1.122259 | [-1.15433, -1.09021] | [-1.17432, -1.07022] | [-1.36432, -0.89492] | 0 |
| Consolidate vs Memory7 | +3.282764 | [+3.25109, +3.31442] | [+3.23138, +3.33413] | [+2.65090, +3.78968] | 16 |
| Consolidate vs Memory8 | +3.282764 | [+3.25109, +3.31442] | [+3.23138, +3.33413] | [+2.65090, +3.78968] | 16 |
| Consolidate vs Memory9 | -1.122259 | [-1.15433, -1.09021] | [-1.17432, -1.07022] | [-1.36432, -0.89492] | 0 |
| Consolidate vs Memory10 | +3.261046 | [+3.22937, +3.29271] | [+3.20966, +3.31242] | [+2.61453, +3.79198] | 16 |
| Consolidate vs Memory11 | -0.252211 | [-0.28419, -0.22025] | [-0.30413, -0.20031] | [-0.39511, -0.04635] | 0 |
| Consolidate vs Memory12 | +3.386814 | [+3.35515, +3.41847] | [+3.33545, +3.43817] | [+2.75118, +3.92248] | 16 |
| Consolidate vs Memory13 | -0.329146 | [-0.36113, -0.29718] | [-0.38108, -0.27723] | [-0.53287, -0.12443] | 0 |
| Consolidate vs Memory14 | +3.208937 | [+3.17726, +3.24060] | [+3.15754, +3.26032] | [+2.56632, +3.77311] | 16 |
| Consolidate vs Memory15 | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 |
| Consolidate vs Small private | -1.277730 | [-1.30981, -1.24567] | [-1.32982, -1.22567] | [-1.49148, -1.07438] | 0 |
| Consolidate vs Small | -1.291368 | [-1.32419, -1.25857] | [-1.34465, -1.23811] | [-1.50636, -1.08605] | 0 |
| Consolidate vs Uniform | +0.304243 | [+0.27232, +0.33615] | [+0.25241, +0.35606] | [+0.04279, +0.59350] | 16 |
| Consolidate vs Private | -1.327703 | [-1.35979, -1.29564] | [-1.37980, -1.27563] | [-1.51950, -1.12512] | 0 |
| Consolidate vs Adapt | -1.333514 | [-1.36371, -1.30334] | [-1.38254, -1.28451] | [-1.53364, -1.12902] | 0 |
| Consolidate vs Marginal | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 |
| Consolidate vs Winner | -0.820877 | [-0.85291, -0.78886] | [-0.87289, -0.76888] | [-1.01395, -0.58121] | 0 |
| Consolidate vs Runner | -0.351584 | [-0.38357, -0.31962] | [-0.40352, -0.29967] | [-0.49755, -0.21647] | 0 |
| Consolidate vs Nearest | -1.284376 | [-1.31646, -1.25231] | [-1.33646, -1.23231] | [-1.47724, -1.08758] | 0 |
| Consolidate vs Half | -0.904165 | [-0.93621, -0.87214] | [-0.95619, -0.85216] | [-1.05636, -0.73986] | 0 |
| Consolidate vs Matching | +0.132446 | [+0.10051, +0.16437] | [+0.08058, +0.18429] | [-0.18723, +0.34548] | 14 |
| Consolidate vs Positive | -0.803122 | [-0.83516, -0.77111] | [-0.85513, -0.75113] | [-0.98882, -0.56839] | 0 |
| Consolidate vs Online | -1.123554 | [-1.15562, -1.09151] | [-1.17562, -1.07151] | [-1.29784, -0.97435] | 0 |
| Consolidate vs Graph | -1.213299 | [-1.25418, -1.17244] | [-1.27968, -1.14695] | [-1.38891, -1.06365] | 0 |
| Consolidate vs Static | -0.566631 | [-0.59864, -0.53464] | [-0.61861, -0.51468] | [-0.68065, -0.37176] | 0 |
| Consolidate vs Refit | -0.742057 | [-0.77408, -0.71005] | [-0.79406, -0.69008] | [-0.84888, -0.57325] | 0 |
| Consolidate vs Arrival | +3.857863 | [+3.82623, +3.88948] | [+3.80656, +3.90915] | [+2.96525, +4.37355] | 16 |
| Consolidate vs Reverse | -0.704404 | [-0.73643, -0.67240] | [-0.75640, -0.65243] | [-1.48258, -0.48215] | 0 |
| Consolidate vs Random | +3.306096 | [+3.27442, +3.33775] | [+3.25472, +3.35746] | [+2.67183, +3.74708] | 16 |
| Consolidate vs Independent | -0.450353 | [-0.48381, -0.41692] | [-0.50467, -0.39605] | [-0.56792, -0.26057] | 0 |
| Consolidate vs Span | -0.561729 | [-0.59397, -0.52951] | [-0.61408, -0.50940] | [-0.68330, -0.38719] | 0 |
| Consolidate vs None | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 |
| Consolidate vs One | -0.743122 | [-0.77515, -0.71112] | [-0.79512, -0.69114] | [-0.87197, -0.58822] | 0 |
| Consolidate vs Immediate | -0.720414 | [-0.75244, -0.68841] | [-0.77241, -0.66844] | [-0.84119, -0.57983] | 0 |
| Consolidate vs Threshold | -0.780015 | [-0.81205, -0.74801] | [-0.83202, -0.72803] | [-0.91383, -0.63692] | 0 |
| Consolidate vs Growth | -0.745801 | [-0.77762, -0.71401] | [-0.79746, -0.69417] | [-0.87501, -0.59136] | 0 |
| Consolidate vs Shuffle growth | -0.746910 | [-0.77921, -0.71463] | [-0.79911, -0.69474] | [-0.87684, -0.59289] | 0 |
| Consolidate vs Local growth | -0.753141 | [-0.78517, -0.72113] | [-0.80514, -0.70116] | [-0.88782, -0.60687] | 0 |
| Consolidate vs Random mask | -0.734877 | [-0.76618, -0.70360] | [-0.78570, -0.68407] | [-0.86261, -0.58052] | 0 |
| Consolidate vs Exclusive | -0.748535 | [-0.78068, -0.71641] | [-0.80073, -0.69636] | [-0.87811, -0.59434] | 0 |
| Consolidate vs Hard single | -0.743946 | [-0.77536, -0.71256] | [-0.79495, -0.69297] | [-0.87290, -0.58988] | 0 |
| Consolidate vs Mixture growth | -0.761854 | [-0.80031, -0.72342] | [-0.82430, -0.69943] | [-0.90025, -0.60197] | 0 |
| Consolidate vs Local mixture growth | -0.782937 | [-0.81497, -0.75093] | [-0.83494, -0.73095] | [-0.92021, -0.63445] | 0 |
| Consolidate vs Global change | +2.887533 | [+2.85583, +2.91922] | [+2.83609, +2.93896] | [+2.48050, +3.28081] | 16 |
| Consolidate vs Phase change | +0.055587 | [+0.02364, +0.08751] | [+0.00371, +0.10744] | [-0.23001, +0.26884] | 14 |
| Consolidate vs Suffix change | +1.519227 | [+1.48741, +1.55102] | [+1.46758, +1.57086] | [+1.06456, +1.77354] | 16 |
| Consolidate vs Separate | -1.170134 | [-1.20221, -1.13809] | [-1.22220, -1.11809] | [-1.36834, -0.97326] | 0 |
| Consolidate vs Always merge | -0.906105 | [-0.93815, -0.87408] | [-0.95813, -0.85410] | [-1.08176, -0.71908] | 0 |
| Consolidate vs Validation | -1.211489 | [-1.24356, -1.17944] | [-1.26357, -1.15943] | [-1.40889, -1.01823] | 0 |
| Consolidate vs Distance | -1.118799 | [-1.15086, -1.08675] | [-1.17086, -1.06676] | [-1.30554, -0.91429] | 0 |
| Consolidate vs Merge | -1.171439 | [-1.21353, -1.12939] | [-1.23978, -1.10314] | [-1.36616, -0.97527] | 0 |
| Consolidate vs Shuffle merge | -1.096241 | [-1.14623, -1.04629] | [-1.16887, -1.02365] | [-1.28279, -0.89955] | 0 |
| Consolidate vs Local merge | -1.219629 | [-1.25171, -1.18757] | [-1.27171, -1.16757] | [-1.41818, -1.02320] | 0 |
| Consolidate vs Random pairs | -0.417765 | [-0.60154, -0.23415] | [-0.71616, -0.11953] | [-0.58491, -0.22759] | 0 |
| Consolidate vs No validation | -1.156147 | [-1.19277, -1.11956] | [-1.21560, -1.09673] | [-1.35133, -0.96047] | 0 |
| Consolidate vs No distance | -1.171900 | [-1.21080, -1.13303] | [-1.23506, -1.10878] | [-1.36954, -0.97744] | 0 |
| Consolidate vs Fresh pairs | -1.155054 | [-1.18712, -1.12301] | [-1.20712, -1.10301] | [-1.35168, -0.95628] | 0 |
| Consolidate vs Memoryless age | +0.039462 | [+0.00751, +0.07139] | [-0.01242, +0.09132] | [-0.26301, +0.25107] | 12 |
| Consolidate vs All ages | +1.060760 | [+1.02891, +1.09260] | [+1.00904, +1.11246] | [+0.75877, +1.31993] | 16 |
| Consolidate vs First age | +0.169281 | [+0.13734, +0.20120] | [+0.11742, +0.22112] | [-0.15908, +0.38841] | 16 |
| Consolidate vs Flat hazard | +3.678544 | [+3.64690, +3.71017] | [+3.62722, +3.72985] | [+3.37206, +4.11791] | 16 |
| Consolidate vs Falling | +1.021106 | [+0.98925, +1.05294] | [+0.96938, +1.07281] | [+0.58167, +1.27050] | 16 |
| Consolidate vs Rising | +9.086445 | [+9.05506, +9.11782] | [+9.03587, +9.13701] | [+8.07323, +9.91544] | 16 |
| Consolidate vs Private hazard | -0.035067 | [-0.06702, -0.00313] | [-0.08696, +0.01680] | [-0.33318, +0.18260] | 2 |
| Consolidate vs Duration | +0.092475 | [+0.04372, +0.14121] | [+0.01330, +0.17163] | [-0.22722, +0.30972] | 14 |
| Consolidate vs Shuffle cuts | +0.083471 | [+0.03566, +0.13126] | [+0.00768, +0.15924] | [-0.22958, +0.30220] | 14 |
| Consolidate vs Local duration | -0.034023 | [-0.06598, -0.00209] | [-0.08591, +0.01785] | [-0.34556, +0.16820] | 2 |
| Consolidate vs Scrambled | +0.102213 | [+0.03932, +0.16510] | [+0.00007, +0.20435] | [-0.20358, +0.32009] | 14 |
| Consolidate vs Shared counts | +2.544426 | [+2.23446, +2.85434] | [+2.04107, +3.04774] | [+2.22153, +2.89605] | 16 |
| Consolidate vs Short age | +0.069620 | [+0.02360, +0.11562] | [-0.00511, +0.14433] | [-0.24687, +0.28395] | 12 |
| Consolidate vs Deny | +0.328617 | [+0.29670, +0.36052] | [+0.27678, +0.38043] | [+0.22400, +0.56581] | 16 |
| Consolidate vs Allow | -0.098406 | [-0.13037, -0.06646] | [-0.15031, -0.04653] | [-0.11774, -0.05267] | 0 |
| Consolidate vs Recent | -0.085667 | [-0.11763, -0.05373] | [-0.13757, -0.03379] | [-0.15759, -0.00352] | 0 |
| Consolidate vs Restart | +1.604557 | [+1.57275, +1.63634] | [+1.55292, +1.65617] | [+1.15819, +1.97802] | 16 |
| Consolidate vs No archive | +0.794177 | [+0.76230, +0.82604] | [+0.74242, +0.84592] | [+0.55064, +1.00228] | 16 |
| Consolidate vs Private regime | -0.449072 | [-0.48107, -0.41710] | [-0.50103, -0.39714] | [-0.51782, -0.30247] | 0 |
| Consolidate vs Regime | -0.225451 | [-0.29085, -0.16007] | [-0.33165, -0.11927] | [-0.26245, -0.16376] | 0 |
| Consolidate vs Shuffle reads | +0.063237 | [-0.08312, +0.20929] | [-0.11840, +0.24457] | [+0.01207, +0.14586] | 8 |
| Consolidate vs Local regime | -0.401219 | [-0.43321, -0.36925] | [-0.45317, -0.34929] | [-0.46173, -0.25291] | 0 |
| Consolidate vs Swap identity | +0.171954 | [+0.10518, +0.23868] | [+0.06352, +0.28034] | [+0.04252, +0.26995] | 12 |
| Consolidate vs No fit | -0.245593 | [-0.31180, -0.17940] | [-0.35311, -0.13809] | [-0.28521, -0.18681] | 0 |
| Consolidate vs No lag | -0.149274 | [-0.20642, -0.09216] | [-0.24206, -0.05651] | [-0.17627, -0.13135] | 0 |
| Consolidate vs No size | -0.000986 | [-0.10685, +0.10483] | [-0.17289, +0.17088] | [-0.06498, +0.12305] | 6 |
| Consolidate vs Never commit | +3.336413 | [+3.30474, +3.36807] | [+3.28504, +3.38777] | [+2.84478, +3.83910] | 16 |
| Consolidate vs Delayed commit | -0.027799 | [-0.05975, +0.00414] | [-0.07969, +0.02407] | [-0.03547, -0.00832] | 4 |
| Consolidate vs Positive credit | +0.154416 | [+0.12248, +0.18633] | [+0.10256, +0.20626] | [+0.11740, +0.18196] | 16 |
| Consolidate vs Private commit | -0.083972 | [-0.11593, -0.05203] | [-0.13587, -0.03210] | [-0.10114, -0.04778] | 0 |
| Consolidate vs Shuffle credit | +0.042322 | [+0.00461, +0.08002] | [-0.00275, +0.08737] | [+0.03021, +0.04711] | 10 |
| Consolidate vs Local commit | -0.088608 | [-0.12057, -0.05667] | [-0.14051, -0.03673] | [-0.10992, -0.04737] | 0 |
| Consolidate vs No credit | +0.090966 | [+0.03840, +0.14350] | [+0.00561, +0.17629] | [+0.07005, +0.11662] | 12 |
| Consolidate vs No return | -0.010862 | [-0.02430, +0.00258] | [-0.03269, +0.01097] | [-0.01441, -0.00196] | 4 |
| Consolidate vs No size commit | +0.207823 | [+0.00857, +0.40725] | [-0.11581, +0.53163] | [+0.13252, +0.23535] | 12 |
| Consolidate vs Invert credit | +0.078219 | [+0.03552, +0.12090] | [+0.00888, +0.14753] | [+0.05873, +0.09869] | 12 |

## Computation, memory and restart

The main screen used **726.80 CPU seconds** and **238.17 elapsed seconds**. It included preparation, fitting, search, replay, scoring, the chronological fits and restart. The final invocation reused 0 seed checkpoints. CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. Earlier donor training, the order and groupwise analyses, standalone checks and report generation are outside this receipt.

The sandbox ran 864 visits and compared 460,800 packets under two schedules. Restarting seed 16 after support byte 81 reproduced all 952 remaining predictions and synchronized state. This cost 132,864 of 44,369,664 total neuron steps.

One foreign rule occupies one byte. The historical grid contains 18,432 mask prices and the recipient grid 4,608. Public arrays occupy 3,954,204 bytes before compression, excluding temporary working memory and container overhead.

The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference and storage are waived. This optimistic screen cannot establish retention or generalization at equal computing cost. The following counts include inherited controls. Terms count individual mixture contributions. Some rows are subsets of other rows.

The original 5,504-bit program charge is optimistic. The multipath sandbox worker declares 14,752 program bits. The inherited prices are part of the external prices.

| [Recorded work](../screen.py) | Count |
| --- | ---: |
| Native visits | 864 |
| Compared packets | 460,800 |
| Training segments | 72 |
| Recipient segments | 18 |
| Width ticks | 3,280,896 |
| Bank codes | 843,190,272 |
| Train terms | 603,979,776 |
| Recipient terms | 235,929,600 |
| Train prices | 18,874,368 |
| Grid prices | 7,372,800 |
| Trace prices | 7,372,800 |
| Winner checks | 28,800 |
| Private terms | 7,372,800 |
| Change ticks | 3,230,496 |
| Fits | 324 |
| Permutations | 144 |
| External prices | 49,766,400 |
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
