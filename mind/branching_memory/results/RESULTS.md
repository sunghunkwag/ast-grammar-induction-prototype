# Can donors teach when to keep a second history?

**Hindsight saved 0.00000000000%** of 959,760.654879 charged bits. The paired seed interval was [+0.00000000000, +0.00000000000] and the paired panel interval [+0.00000000000, +0.00000000000] percent. Dropping each home once gave [+0.00000000000, +0.00000000000] percent. The expanded class improved 0 of 144 queries for a total of 0.000000000 bits.

Support selected Branch 0 times in 144 visits and 0 times with six native choices removed. The corresponding shuffled counts were 0 and 0. Full changed 0 query paths and saved +0.00000000000% against Base.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Flipped mask bits | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.129867 | 5.647227 | 5.447913 | 5.741669 | — | — | — | — |
| R2 | 6.034068 | 5.602102 | 5.403482 | 5.679884 | 2 | 1590 | +0.061785 | [+0.000000, +0.069508] |
| R3 | 6.026137 | 5.608670 | 5.465393 | 5.700067 | 11 | 8892 | -0.020183 | [-0.023003, -0.006923] |
| R4 | 6.024640 | 5.612435 | 5.466429 | 5.701168 | 6 | 7831 | -0.001102 | [-0.002085, +0.000192] |
| Allow (greedy) | 6.128694 | 5.660215 | 5.500864 | 5.763258 | — | — | — | — |
| Always branch | 6.026319 | 5.616533 | 5.427563 | 5.690138 | — | — | — | — |
| Private branch | 6.033720 | 5.593067 | 5.392666 | 5.673151 | — | — | — | — |
| Local branch | 6.091632 | 5.611631 | 5.439963 | 5.714409 | — | — | — | — |

Each round adds two chronological 128-byte segments from each of eight donors. The three transitions changed 1, 6, 6 of nine masks respectively. Each transition can flip 36 mask bits and change 14,400 forecast codes. These rounds reuse the same queries. The paired comparison uses one segment per donor.

### Last 100 bytes of the chronological query

Positive savings favor R4. Removing weather as a destination preserves its historical observations as a donor for the other homes.

| Comparison | Bits saved per byte | Drop one home | Without weather |
| --- | ---: | ---: | ---: |
| R4 vs Always branch | -0.081830 | [-0.092059, -0.058231] | -0.092059 |
| R4 vs Private branch | -0.128159 | [-0.144662, -0.080726] | -0.126464 |
| R4 vs Local branch | -0.052129 | [-0.076781, -0.024817] | -0.039081 |

The prefix mean **missed** the requirement of three positive nonshrinking gains. R4 **missed** the requirement to beat all three controls late, including with each destination omitted. The separate order analysis must also pass for a robust curve. No order can change eligibility.

## Destination differences

The first two columns give percentages of the original charge. Remaining columns give mean prefix losses in raw bits per byte.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Allow (greedy) | Always branch | Private branch | Local branch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000000000 | +0.00000000000 | 5.660565 | 5.660565 | 5.667817 | 5.661055 | 5.656738 | 5.661055 | 5.657690 | 5.657829 |
| ECG | 0.00000000000 | +0.00000000000 | 3.875674 | 3.875674 | 4.001929 | 4.001929 | 3.982881 | 3.965783 | 3.884875 | 3.965783 |
| EEG | 0.00000000000 | +0.00000000000 | 5.356498 | 5.356498 | 5.356080 | 5.356499 | 5.354521 | 5.356499 | 5.355502 | 5.354517 |
| Weather | 0.00000000000 | +0.00000000000 | 5.117269 | 5.117269 | 5.114886 | 5.120093 | 5.095006 | 5.120093 | 5.095162 | 5.096226 |
| Microscopy | 0.00000000000 | +0.00000000000 | 3.756458 | 3.756458 | 3.805871 | 3.805871 | 3.798297 | 3.744271 | 3.750242 | 3.744271 |
| Astronomy | 0.00000000000 | +0.00000000000 | 6.119278 | 6.119278 | 6.119278 | 6.130732 | 6.207615 | 6.130732 | 6.129854 | 6.138962 |
| Seismogram | 0.00000000000 | +0.00000000000 | 7.994211 | 7.994211 | 7.994211 | 7.988895 | 8.009208 | 7.988895 | 7.996740 | 7.992178 |
| Satellite | 0.00000000000 | +0.00000000000 | 6.140806 | 5.584741 | 5.586263 | 5.586263 | 6.107685 | 5.584741 | 5.558188 | 5.817598 |
| Multilingual | 0.00000000000 | +0.00000000000 | 7.654263 | 7.654263 | 7.654263 | 7.659178 | 7.657367 | 7.659178 | 7.630107 | 7.662314 |

## Exhaustive opportunity

The [registered test](../SCREEN.md) **missed 2%** before rounding. Adding Branch and the best of 16 branching rules with free fallback to the least costly of columns 0–117 moved total query loss from 141,395.346462440 to 141,395.346462440 bits. Using only the 167,072.154879 raw pooled bits as denominator gives 0.00000000000% savings. Only the charged result governs eligibility.

Each mask predicts in sequence. Hindsight selects the lowest integer mask among equal minimum costs after seeing the whole fragment. These choices are excluded from support decisions and training. Paths count distinct forecast digests within each fragment. Training sums those counts over eight fragments. Loss is in raw bits per byte.

| Home | Training paths / 128 | Support paths / 16 | Best mask | Loss | Query paths / 16 | Best mask | Loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 128 | 16 | 1 | 4.895717 | 16 | 7 | 5.583907 |
| ECG | 128 | 16 | 6 | 4.115863 | 16 | 2 | 3.195815 |
| EEG | 128 | 16 | 12 | 4.613897 | 16 | 12 | 4.591234 |
| Weather | 128 | 16 | 8 | 4.723590 | 16 | 4 | 4.114676 |
| Microscopy | 127 | 16 | 3 | 3.013069 | 16 | 10 | 3.202808 |
| Astronomy | 128 | 16 | 9 | 6.018012 | 16 | 11 | 6.176169 |
| Seismogram | 128 | 16 | 12 | 8.001912 | 16 | 1 | 7.951727 |
| Satellite | 126 | 16 | 7 | 6.593644 | 16 | 6 | 6.486701 |
| Multilingual | 128 | 16 | 4 | 7.678417 | 16 | 3 | 7.140718 |

## How to read the paired comparison

For widths 2 through 33 each parent history has up to three profiles. Its active and dormant profiles compete with a fresh start. After each complete change group, merge identical successors and keep the leader. The four-bit rule decides whether to keep the runner as well. A close runner has at least half the leader’s mass. A mature leader has at least four groups before this update. All histories reset per fragment.

Duplicate history fills the second slot with a copy and discards its contribution. It matches the single greedy writer Allow (91). Always branch keeps a runner whenever one exists. Close branch keeps it on close calls. Private branch mixes all 16 paths by their preceding losses. Private commit and Consolidate are the earlier write controls.

Branch transfers a four-bit rule fitted on one 128-byte segment per other home. Local branch uses eight earlier segments of the destination. Shuffle branch permutes the rule bits. No close and No mature set that cue to zero. Invert close and Invert mature complement the indicated cue. The mask index is twice the close indicator plus the maturity indicator, least significant bit first.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Branch against each control. A positive difference favors Branch. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Allow | First 25 | +0.052635 | [+0.02688, +0.07839] | [+0.01081, +0.09446] | [+0.00152, +0.06403] | 12 |
| Allow | Next 75 | +0.036337 | [+0.02774, +0.04493] | [+0.02238, +0.05030] | [+0.01079, +0.04334] | 16 |
| Allow | Last 100 | +0.069411 | [+0.04880, +0.09002] | [+0.03594, +0.10288] | [+0.03077, +0.09026] | 16 |
| Private commit | First 25 | +0.107661 | [+0.08191, +0.13342] | [+0.06584, +0.14949] | [+0.05056, +0.13099] | 16 |
| Private commit | Next 75 | +0.020353 | [+0.01176, +0.02895] | [+0.00639, +0.03431] | [-0.00734, +0.04864] | 16 |
| Private commit | Last 100 | +0.013493 | [-0.00712, +0.03410] | [-0.01998, +0.04696] | [-0.01295, +0.05160] | 10 |
| Consolidate | First 25 | +0.097568 | [+0.06468, +0.13046] | [+0.04415, +0.15098] | [+0.05022, +0.11458] | 16 |
| Consolidate | Next 75 | +0.031147 | [+0.02007, +0.04222] | [+0.01317, +0.04913] | [+0.00163, +0.05943] | 16 |
| Consolidate | Last 100 | +0.060107 | [+0.03744, +0.08277] | [+0.02330, +0.09692] | [+0.03826, +0.07979] | 14 |
| Duplicate history | First 25 | +0.052635 | [+0.02688, +0.07839] | [+0.01081, +0.09446] | [+0.00152, +0.06403] | 12 |
| Duplicate history | Next 75 | +0.036337 | [+0.02774, +0.04493] | [+0.02238, +0.05030] | [+0.01079, +0.04334] | 16 |
| Duplicate history | Last 100 | +0.069411 | [+0.04880, +0.09002] | [+0.03594, +0.10288] | [+0.03077, +0.09026] | 16 |
| Always branch | First 25 | -0.049741 | [-0.07549, -0.02399] | [-0.09156, -0.00792] | [-0.05622, -0.00706] | 0 |
| Always branch | Next 75 | +0.012221 | [+0.00362, +0.02082] | [-0.00174, +0.02618] | [+0.00784, +0.01488] | 12 |
| Always branch | Last 100 | -0.033508 | [-0.05412, -0.01290] | [-0.06698, -0.00004] | [-0.04723, -0.00489] | 6 |
| Close branch | First 25 | -0.042964 | [-0.06872, -0.01721] | [-0.08479, -0.00114] | [-0.05234, +0.00309] | 6 |
| Close branch | Next 75 | +0.008015 | [-0.00058, +0.01661] | [-0.00595, +0.02197] | [-0.00234, +0.01512] | 10 |
| Close branch | Last 100 | +0.038865 | [+0.01826, +0.05947] | [+0.00540, +0.07233] | [+0.01235, +0.05754] | 14 |
| Private branch | First 25 | -0.042339 | [-0.06809, -0.01659] | [-0.08416, -0.00052] | [-0.04836, -0.00237] | 6 |
| Private branch | Next 75 | -0.021535 | [-0.03013, -0.01294] | [-0.03550, -0.00758] | [-0.02563, -0.00889] | 2 |
| Private branch | Last 100 | -0.079837 | [-0.10045, -0.05923] | [-0.11331, -0.04637] | [-0.08998, -0.06590] | 0 |
| Shuffle branch | First 25 | -0.020148 | [-0.05225, +0.01195] | [-0.06183, +0.02153] | [-0.02273, -0.00195] | 3 |
| Shuffle branch | Next 75 | +0.001649 | [-0.00886, +0.01216] | [-0.00913, +0.01243] | [-0.00017, +0.00231] | 7 |
| Shuffle branch | Last 100 | -0.001122 | [-0.02452, +0.02227] | [-0.03439, +0.03215] | [-0.00734, +0.00203] | 5 |
| Local branch | First 25 | +0.015573 | [-0.01018, +0.04133] | [-0.02625, +0.05740] | [-0.00237, +0.01955] | 8 |
| Local branch | Next 75 | -0.016087 | [-0.02468, -0.00749] | [-0.03005, -0.00213] | [-0.02218, +0.00305] | 4 |
| Local branch | Last 100 | -0.003807 | [-0.02442, +0.01680] | [-0.03728, +0.02966] | [-0.01784, +0.00886] | 6 |
| No close | First 25 | -0.010229 | [-0.03949, +0.01904] | [-0.05776, +0.03730] | [-0.01166, -0.00271] | 4 |
| No close | Next 75 | +0.010018 | [-0.00004, +0.02008] | [-0.00632, +0.02636] | [+0.00601, +0.01184] | 12 |
| No close | Last 100 | -0.003209 | [-0.01825, +0.01183] | [-0.02763, +0.02122] | [-0.01240, +0.01536] | 8 |
| No mature | First 25 | +0.002412 | [-0.00493, +0.00976] | [-0.00951, +0.01434] | [-0.00214, +0.00554] | 6 |
| No mature | Next 75 | +0.014324 | [+0.00355, +0.02510] | [-0.00318, +0.03182] | [+0.00495, +0.01670] | 10 |
| No mature | Last 100 | +0.005989 | [-0.02291, +0.03489] | [-0.04095, +0.05293] | [-0.00121, +0.01225] | 8 |
| Invert close | First 25 | -0.007981 | [-0.03702, +0.02106] | [-0.05514, +0.03918] | [-0.00970, +0.00005] | 4 |
| Invert close | Next 75 | +0.009128 | [-0.00166, +0.01992] | [-0.00839, +0.02665] | [+0.00421, +0.01054] | 12 |
| Invert close | Last 100 | -0.011335 | [-0.02646, +0.00379] | [-0.03589, +0.01322] | [-0.01700, -0.00692] | 8 |
| Invert mature | First 25 | -0.024007 | [-0.04521, -0.00280] | [-0.05844, +0.01043] | [-0.02727, -0.00465] | 4 |
| Invert mature | Next 75 | +0.012919 | [+0.00401, +0.02183] | [-0.00155, +0.02739] | [+0.00992, +0.01482] | 12 |
| Invert mature | Last 100 | +0.004117 | [-0.02359, +0.03182] | [-0.04088, +0.04911] | [-0.00753, +0.01163] | 6 |

## Weather sensitivity

The support starts at logical byte 12,825. For weather alone this corresponds to byte 1,200 of the [reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses the first 1,024 original bytes. This changes the period in a familiar kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.

With that omission, the exhaustive comparison saved 0.000000000 of 857,559.036646 charged bits (0.00000000000%). Full saved +0.00000000000% against Base and +0.00000000000% against Null.

Branch savings against each control with weather omitted, in raw bits per byte.

| Control | First 25 | Next 75 | Last 100 |
| --- | ---: | ---: | ---: |
| Allow | +0.059372 | +0.040238 | +0.090257 |
| Private commit | +0.127264 | +0.015937 | +0.026864 |
| Consolidate | +0.105150 | +0.035990 | +0.079790 |
| Duplicate history | +0.059372 | +0.040238 | +0.090257 |
| Always branch | -0.055733 | +0.013357 | -0.045091 |
| Close branch | -0.048548 | +0.008499 | +0.055893 |
| Private branch | -0.047503 | -0.024063 | -0.079497 |
| Shuffle branch | -0.022481 | +0.002064 | -0.004895 |
| Local branch | +0.017220 | -0.018587 | +0.007887 |
| No close | -0.011492 | +0.011024 | -0.003610 |
| No mature | +0.003001 | +0.015875 | +0.006679 |
| Invert close | -0.009060 | +0.010129 | -0.010375 |
| Invert mature | -0.027014 | +0.014771 | +0.002252 |

## What survived the pruning decision?

An update follows a complete change group. A proposed successor can coincide with another, in which case the masses combine. Scheduled proposals include padding. Live proposals exclude it. Distinct counts are local to each update. Merges count live proposals beyond the distinct successors.

The training and recipient bank rows count all 16 masks once per fragment, before any selection. Support and query rows below them count the trajectory actually chosen for each of 144 visits, repeating the fixed and local rules with the same weight as Branch. Each fragment contributes all 32 widths. These are overlapping observations. A private mixture follows all paths and has no single history.

| Sample | Rule | Updates | Scheduled | Live | Distinct | Merges | Leader evictions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Training | Entire bank | 3,591,936 | 26,207,340 | 19,915,815 | 19,808,541 | 107,274 | 492,024 |
| Recipients | Entire bank | 1,411,200 | 10,603,660 | 8,053,070 | 8,013,257 | 39,813 | 201,828 |
| Support | Duplicate history | 705,600 | 5,282,688 | 2,641,344 | 2,636,736 | 4,608 | 107,088 |
| Support | Always branch | 705,600 | 5,362,000 | 5,343,568 | 5,299,728 | 43,840 | 96,976 |
| Support | Close branch | 705,600 | 5,299,856 | 3,553,536 | 3,526,144 | 27,392 | 100,512 |
| Support | Branch | 705,600 | 5,370,188 | 4,544,202 | 4,516,910 | 27,292 | 101,920 |
| Support | Local branch | 705,600 | 5,310,672 | 4,015,856 | 3,991,616 | 24,240 | 100,080 |
| Query | Duplicate history | 705,600 | 5,164,384 | 2,582,192 | 2,577,584 | 4,608 | 103,568 |
| Query | Always branch | 705,600 | 5,374,224 | 5,355,792 | 5,314,000 | 41,792 | 95,312 |
| Query | Close branch | 705,600 | 5,242,576 | 3,541,520 | 3,516,720 | 24,800 | 98,816 |
| Query | Branch | 705,600 | 5,349,838 | 4,536,792 | 4,510,964 | 25,828 | 99,896 |
| Query | Local branch | 705,600 | 5,304,464 | 4,049,344 | 4,023,392 | 25,952 | 99,312 |

### Retained pairs and recoveries

A recovery means the new winner first originated in the previous second parent. Close immature recoveries count those events after a close decision with fewer than four prior groups in the winning profile. Retained pairs include the last complete update even if another complete group never follows. A recovery need not lower coding loss.

| Sample | Rule | No runner | With runner | Close | Close immature | Retained pairs | Recoveries | Close immature recoveries |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Training | Entire bank | 36,864 | 3,555,072 | 971,122 | 562,571 | 1,823,484 | 145,477 | 64,451 |
| Recipients | Entire bank | 9,216 | 1,401,984 | 381,257 | 216,456 | 718,946 | 55,369 | 24,019 |
| Support | Duplicate history | 4,608 | 700,992 | 112,272 | 80,064 | 0 | 0 | 0 |
| Support | Always branch | 4,608 | 700,992 | 295,344 | 142,848 | 700,992 | 59,520 | 26,672 |
| Support | Close branch | 4,608 | 700,992 | 229,408 | 129,488 | 229,408 | 37,168 | 23,440 |
| Support | Branch | 4,608 | 700,992 | 240,860 | 118,856 | 483,320 | 38,276 | 13,352 |
| Support | Local branch | 4,608 | 700,992 | 213,584 | 115,760 | 353,776 | 34,800 | 13,168 |
| Query | Duplicate history | 4,608 | 700,992 | 114,784 | 80,272 | 0 | 0 | 0 |
| Query | Always branch | 4,608 | 700,992 | 292,912 | 139,968 | 700,992 | 60,368 | 27,328 |
| Query | Close branch | 4,608 | 700,992 | 234,896 | 127,152 | 234,896 | 39,744 | 25,008 |
| Query | Branch | 4,608 | 700,992 | 243,516 | 117,756 | 484,140 | 39,056 | 14,028 |
| Query | Local branch | 4,608 | 700,992 | 218,224 | 115,504 | 360,704 | 35,744 | 14,336 |

## Repeated decisions and forecasts

Mask counts span the 144 query visits. Ablations show the effective mask when the corresponding close or maturity indicator is suppressed or inverted. The last two columns compare complete forecast digests with Branch on the same visit.

| Rule | Distinct masks | Same mask | Same support path | Same query path |
| --- | ---: | ---: | ---: | ---: |
| Allow | — | — | 0 | 0 |
| Private commit | — | — | 0 | 0 |
| Consolidate | — | — | 0 | 0 |
| Duplicate history | 1 | 0 | 0 | 0 |
| Always branch | 1 | 36 | 36 | 36 |
| Close branch | 1 | 16 | 16 | 16 |
| Private branch | — | — | 0 | 0 |
| Branch | 11 | 144 | 144 | 144 |
| Shuffle branch | 15 | 68 | 68 | 68 |
| Local branch | 7 | 14 | 14 | 14 |
| No close | 4 | 68 | 68 | 68 |
| No mature | 4 | 54 | 54 | 54 |
| Invert close | 11 | 68 | 68 | 68 |
| Invert mature | 11 | 54 | 54 | 54 |

Branch reproduced a Base path on 52 of 144 queries. Within visits 4,838 of 18,000 causal query forecasts repeated a path. Across support and query, 9,652 of 36,000 causal forecasts repeated a path. Including hindsight gives 9,753 repeats in 36,288 paths.

Seeds eight places apart use the same historical panel for Branch. Decimal masks encode pair retention in the four close and maturity cells, starting with the all-false cell.

| Home | Foreign masks for panels 1–8 | Local | Chronological R1–R4 |
| --- | --- | ---: | --- |
| Speech | 11, 10, 5, 15, 12, 11, 10, 11 | 9 | 11, 11, 13, 15 |
| ECG | 11, 8, 13, 15, 5, 11, 10, 15 | 15 | 11, 11, 13, 13 |
| EEG | 11, 10, 13, 15, 12, 11, 10, 15 | 12 | 11, 11, 13, 15 |
| Weather | 11, 10, 13, 15, 12, 11, 10, 15 | 8 | 11, 11, 13, 15 |
| Microscopy | 11, 10, 13, 15, 12, 9, 10, 15 | 15 | 11, 11, 13, 13 |
| Astronomy | 7, 10, 13, 15, 12, 7, 8, 15 | 13 | 11, 11, 11, 15 |
| Seismogram | 11, 10, 13, 15, 12, 11, 10, 15 | 5 | 11, 11, 11, 15 |
| Satellite | 15, 2, 13, 3, 12, 11, 10, 15 | 11 | 9, 15, 13, 13 |
| Multilingual | 11, 15, 13, 15, 12, 11, 5, 15 | 8 | 11, 11, 11, 15 |

## Support-selected forecasts

Loss is in raw bits per byte. Lower is better. The first least costly method on the full 200 support bytes remains fixed through all query prefixes. Native contains the original seven methods. Previous contains columns 0–113 including the earlier consolidation controls. Base adds controls 114–117. Full adds Branch to Base. Null adds Shuffle branch to Base. Restricted menus remove the first six native controls and retain neutral.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.386199 | 6.016084 | 5.801116 |
| Delayed | 6.217170 | 5.834010 | 5.592380 |
| Transfer | 6.345638 | 6.031201 | 5.846136 |
| Cold | 6.909136 | 6.663495 | 6.450922 |
| Fresh0 | 6.877263 | 6.444743 | 6.108806 |
| Fresh14 | 6.767731 | 6.296167 | 5.913752 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 7.176902 | 6.181657 | 5.860421 |
| Phase | 6.259239 | 6.514933 | 6.629267 |
| Shared | 6.349054 | 6.058752 | 5.828756 |
| Split | 6.026527 | 5.787279 | 5.456848 |
| Xor | 6.359663 | 5.815162 | 5.544478 |
| Sub | 6.369886 | 5.894716 | 5.683918 |
| Add | 6.415007 | 6.319102 | 6.413549 |
| Memory0 | 6.359663 | 5.815162 | 5.544478 |
| Memory1 | 6.427101 | 6.336334 | 6.370807 |
| Memory2 | 6.193209 | 5.650566 | 5.434786 |
| Memory3 | 6.478616 | 6.356964 | 6.459387 |
| Memory4 | 6.270280 | 5.723323 | 5.467807 |
| Memory5 | 6.594980 | 6.385362 | 6.450090 |
| Memory6 | 5.769012 | 5.363903 | 5.144212 |
| Memory7 | 6.391880 | 6.295748 | 6.401649 |
| Memory8 | 6.391880 | 6.295748 | 6.401649 |
| Memory9 | 5.769012 | 5.363903 | 5.144212 |
| Memory10 | 6.594980 | 6.385362 | 6.450090 |
| Memory11 | 6.270280 | 5.723323 | 5.467807 |
| Memory12 | 6.478616 | 6.356964 | 6.459387 |
| Memory13 | 6.193209 | 5.650566 | 5.434786 |
| Memory14 | 6.427101 | 6.336334 | 6.370807 |
| Memory15 | 6.359663 | 5.815162 | 5.544478 |
| Small private | 5.831064 | 5.338449 | 5.106319 |
| Small | 5.777685 | 5.332194 | 5.100596 |
| Uniform | 5.946523 | 5.640718 | 5.563923 |
| Private | 5.828977 | 5.325850 | 5.097529 |
| Adapt | 5.786549 | 5.316045 | 5.092771 |
| Marginal | 6.359663 | 5.815162 | 5.544478 |
| Winner | 6.174742 | 5.576662 | 5.238386 |
| Runner | 6.353198 | 5.754397 | 5.422049 |
| Nearest | 5.781565 | 5.386008 | 5.115003 |
| Half | 6.053962 | 5.448141 | 5.200516 |
| Matching | 6.520217 | 5.891860 | 5.562717 |
| Positive | 6.292860 | 5.610408 | 5.251725 |
| Online | 5.996072 | 5.444117 | 5.180994 |
| Graph | 5.969328 | 5.420474 | 5.153365 |
| Static | 6.319066 | 5.650831 | 5.362162 |
| Refit | 6.315540 | 5.590959 | 5.297820 |
| Arrival | 7.289919 | 7.036790 | 6.913425 |
| Reverse | 5.594079 | 5.437557 | 5.341688 |
| Random | 7.064346 | 6.902944 | 6.770324 |
| Independent | 6.344168 | 5.677650 | 5.400881 |
| Span | 6.304523 | 5.647049 | 5.364993 |
| None | 6.359663 | 5.815162 | 5.544478 |
| One | 5.885229 | 5.521024 | 5.311119 |
| Immediate | 5.983802 | 5.529440 | 5.314501 |
| Threshold | 5.874017 | 5.495698 | 5.294028 |
| Growth | 5.878363 | 5.516784 | 5.305801 |
| Shuffle growth | 5.885291 | 5.518431 | 5.308578 |
| Local growth | 5.901707 | 5.497767 | 5.287366 |
| Random mask | 5.890329 | 5.525202 | 5.315644 |
| Exclusive | 5.877027 | 5.516932 | 5.305802 |
| Hard single | 5.877044 | 5.517149 | 5.308205 |
| Mixture growth | 5.865572 | 5.503834 | 5.295012 |
| Local mixture growth | 5.885562 | 5.506562 | 5.298109 |
| Global change | 6.771807 | 6.670526 | 6.554410 |
| Phase change | 6.359663 | 5.815162 | 5.544478 |
| Suffix change | 6.376136 | 6.198594 | 6.130571 |
| Separate | 5.915628 | 5.442826 | 5.162378 |
| Always merge | 5.915628 | 5.520682 | 5.274960 |
| Validation | 5.915628 | 5.474348 | 5.181465 |
| Distance | 5.915628 | 5.454564 | 5.200145 |
| Merge | 5.915628 | 5.457677 | 5.176872 |
| Shuffle merge | 5.915628 | 5.460638 | 5.195411 |
| Local merge | 5.915628 | 5.450672 | 5.162650 |
| Random pairs | 5.915628 | 5.563453 | 5.375898 |
| No validation | 5.915628 | 5.444781 | 5.169248 |
| No distance | 5.915628 | 5.459278 | 5.172753 |
| Fresh pairs | 5.915628 | 5.437993 | 5.161089 |
| Memoryless age | 6.278107 | 5.782841 | 5.529403 |
| All ages | 7.086872 | 6.392830 | 5.895478 |
| First age | 6.541599 | 5.886191 | 5.561557 |
| Flat hazard | 6.799273 | 6.924438 | 6.858059 |
| Falling | 6.466488 | 6.027726 | 5.785447 |
| Rising | 7.813592 | 8.616990 | 8.604716 |
| Private hazard | 6.416815 | 5.794812 | 5.499145 |
| Duration | 6.343600 | 5.827062 | 5.549045 |
| Shuffle cuts | 6.329622 | 5.818111 | 5.543076 |
| Local duration | 6.337328 | 5.760322 | 5.497882 |
| Scrambled | 6.329277 | 5.816732 | 5.550042 |
| Shared counts | 6.719044 | 6.564377 | 6.417126 |
| Short age | 6.316948 | 5.805852 | 5.540113 |
| Deny | 6.278718 | 5.786342 | 5.615238 |
| Allow | 6.128694 | 5.660215 | 5.500864 |
| Recent | 6.145426 | 5.686734 | 5.481764 |
| Restart | 6.435385 | 6.135026 | 5.951354 |
| No archive | 6.377901 | 5.893140 | 5.646699 |
| Private regime | 6.145464 | 5.627862 | 5.407299 |
| Regime | 6.166079 | 5.647202 | 5.451004 |
| Shuffle reads | 6.197533 | 5.713057 | 5.538991 |
| Local regime | 6.138167 | 5.628570 | 5.420613 |
| Swap identity | 6.151146 | 5.660059 | 5.493450 |
| No fit | 6.166041 | 5.649143 | 5.453150 |
| No lag | 6.144852 | 5.655886 | 5.479016 |
| No size | 6.228643 | 5.716987 | 5.521474 |
| Never commit | 6.735860 | 6.649202 | 6.615735 |
| Delayed commit | 6.142770 | 5.654524 | 5.491354 |
| Positive credit | 6.340387 | 5.758466 | 5.550623 |
| Private commit | 6.183721 | 5.661983 | 5.473789 |
| Consolidate | 6.173627 | 5.667555 | 5.499882 |
| Shuffle credit | 6.192009 | 5.686885 | 5.511186 |
| Local commit | 6.189611 | 5.652815 | 5.488228 |
| No credit | 6.219177 | 5.696865 | 5.521617 |
| No return | 6.166420 | 5.666223 | 5.497967 |
| No size commit | 6.221349 | 5.732748 | 5.568287 |
| Invert credit | 6.202707 | 5.686182 | 5.514292 |
| Duplicate history | 6.128694 | 5.660215 | 5.500864 |
| Always branch | 6.026319 | 5.616533 | 5.427563 |
| Close branch | 6.033095 | 5.615073 | 5.463020 |
| Private branch | 6.033720 | 5.593067 | 5.392666 |
| Branch | 6.076059 | 5.619803 | 5.445952 |
| Shuffle branch | 6.055911 | 5.616003 | 5.443491 |
| Local branch | 6.091632 | 5.611631 | 5.439963 |
| No close | 6.065831 | 5.624760 | 5.446826 |
| No mature | 6.078472 | 5.631149 | 5.454620 |
| Invert close | 6.068078 | 5.624654 | 5.442710 |
| Invert mature | 6.052052 | 5.623490 | 5.449855 |
| Native | 6.221737 | 5.835646 | 5.593732 |
| Previous | 5.525213 | 5.172548 | 4.976273 |
| Base | 5.525213 | 5.172548 | 4.976273 |
| Full | 5.525213 | 5.172548 | 4.976273 |
| Null | 5.525213 | 5.172548 | 4.976273 |
| Restricted base | 5.529991 | 5.172921 | 4.973082 |
| Restricted full | 5.529991 | 5.172921 | 4.973082 |
| Restricted null | 5.529991 | 5.172921 | 4.973082 |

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
| Previous vs Native | +1.85283959301 | [+1.75816177337, +1.94725348066] | [+1.79187564008, +1.91353961395] | [+1.51999084596, +2.17008606653] | 16 | 141 |
| Full vs Pool | +2.47514841014 | [+2.40320817719, +2.54684891944] | [+2.40869467861, +2.54136241802] | [+2.16373561531, +2.81077445589] | 16 | 144 |
| Full vs Delayed | +1.84878235661 | [+1.75704693464, +1.94025973328] | [+1.78973281940, +1.90757384852] | [+1.51545904727, +2.16550436777] | 16 | 141 |
| Branch vs Base | -1.40939068283 | [-1.44810833833, -1.37061026773] | [-1.46206580713, -1.35665279894] | [-1.57257561377, -1.20515321866] | 0 | 144 |
| Duplicate history vs Allow | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Always branch vs Duplicate history | +0.21995594984 | [+0.21983642582, +0.22007590435] | [+0.21985420782, +0.22005812235] | [+0.11355539795, +0.27506656492] | 16 | 144 |
| Close branch vs Always branch | -0.10639595666 | [-0.10645398043, -0.10633814111] | [-0.10644537902, -0.10634674253] | [-0.14797278288, -0.03797456838] | 0 | 144 |
| Close branch vs Duplicate history | +0.11355999318 | [+0.11349828471, +0.11362192392] | [+0.11350746529, +0.11361274334] | [+0.06603939634, +0.13981869416] | 16 | 144 |
| Private branch vs Always branch | +0.10471869569 | [+0.10466179157, +0.10477580476] | [+0.10467025739, +0.10476733894] | [+0.05379628476, +0.12243809573] | 16 | 144 |
| Private branch vs Duplicate history | +0.32467464553 | [+0.32449821739, +0.32485170911] | [+0.32452446521, +0.32482546129] | [+0.23599349368, +0.36786147862] | 16 | 144 |
| Private branch vs Private commit | +0.24342869463 | [+0.24329641552, +0.24356145016] | [+0.24331609513, +0.24354177054] | [+0.17011570300, +0.36027513414] | 16 | 144 |
| Local branch vs Private branch | -0.14192606449 | [-0.14200346486, -0.14184894189] | [-0.14199199106, -0.14186041569] | [-0.16284563052, -0.09540278745] | 0 | 144 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Base vs Native | +1.85283959301 | [+1.75816177337, +1.94725348066] | [+1.79187564008, +1.91353961395] | [+1.51999084596, +2.17008606653] | 16 | 141 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Full vs Native | +1.85283959301 | [+1.75816177337, +1.94725348066] | [+1.79187564008, +1.91353961395] | [+1.51999084596, +2.17008606653] | 16 | 141 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Null vs Native | +1.85283959301 | [+1.75816177337, +1.94725348066] | [+1.79187564008, +1.91353961395] | [+1.51999084596, +2.17008606653] | 16 | 141 |
| Branch vs Previous | -1.40939068283 | [-1.44810833833, -1.37061026773] | [-1.46206580713, -1.35665279894] | [-1.57257561377, -1.20515321866] | 0 | 144 |
| Branch vs Native | +0.44344891018 | [+0.36323563052, +0.52346101744] | [+0.38649600916, +0.50020063880] | [+0.21830719394, +0.77843385273] | 16 | 144 |
| Branch vs Pool | +1.06575772731 | [+1.00512094332, +1.12621754724] | [+1.00147580104, +1.12986268952] | [+0.83125539275, +1.36212259679] | 16 | 144 |
| Branch vs Delayed | +0.43939167378 | [+0.36276577946, +0.51582228239] | [+0.38686649820, +0.49172156365] | [+0.21372916125, +0.77385215397] | 16 | 144 |
| Branch vs Transfer | +1.20085111225 | [+1.12545625139, +1.27602821628] | [+1.13174837415, +1.26973609353] | [+0.98502936183, +1.48728800502] | 16 | 144 |
| Branch vs Cold | +3.01566043603 | [+2.84907688044, +3.18214738201] | [+2.86098415602, +3.17024010643] | [+2.57198119398, +3.43666727402] | 16 | 144 |
| Branch vs Fresh0 | +1.98905498553 | [+1.87599676979, +2.10202923078] | [+1.90878546604, +2.06924053452] | [+1.72407118815, +2.33412732148] | 16 | 144 |
| Branch vs Fresh14 | +1.40374910204 | [+1.29625211822, +1.51114684936] | [+1.33581280798, +1.47158615960] | [+1.13729047642, +1.79038390620] | 16 | 144 |
| Branch vs Neutral | +7.66405333350 | [+7.62774147496, +7.70039685698] | [+7.60535542516, +7.72278290678] | [+6.79570772308, +8.67248238877] | 16 | 144 |
| Branch vs Top4 | +1.24371552837 | [+1.20808214134, +1.27936801477] | [+1.18584873039, +1.30160142572] | [+0.99615684380, +1.45851441694] | 16 | 144 |
| Branch vs Phase | +3.55082753913 | [+3.51498804287, +3.58669065013] | [+3.49267822515, +3.60900046785] | [+2.54636819214, +4.04439818421] | 16 | 144 |
| Branch vs Shared | +1.14869706855 | [+1.11307124718, +1.18434180333] | [+1.09084151228, +1.20657153823] | [+0.82056333349, +1.36208808114] | 16 | 144 |
| Branch vs Split | +0.03269512478 | [-0.00284734705, +0.06825432584] | [-0.02503074476, +0.09043772355] | [-0.32990116343, +0.22890842129] | 8 | 144 |
| Branch vs Xor | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 | 144 |
| Branch vs Sub | +0.71407503166 | [+0.67848287912, +0.74968524697] | [+0.65627049645, +0.77189762965] | [-0.07726249617, +0.95413550939] | 16 | 144 |
| Branch vs Add | +2.90351308194 | [+2.86773574011, +2.93931277162] | [+2.84544488090, +2.96160363083] | [+2.13143613641, +3.33855043685] | 16 | 144 |
| Branch vs Memory0 | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 | 144 |
| Branch vs Memory1 | +2.77525468612 | [+2.73948926061, +2.81104220845] | [+2.71720238634, +2.83332908272] | [+2.01004817045, +3.22958512523] | 16 | 144 |
| Branch vs Memory2 | -0.03350670394 | [-0.06904455137, +0.00204774315] | [-0.09122501674, +0.02422820852] | [-0.22392557318, +0.13858079699] | 6 | 144 |
| Branch vs Memory3 | +3.04106104243 | [+3.00527077438, +3.07687392753] | [+2.98297572572, +3.09916897619] | [+2.28436856959, +3.48034521629] | 16 | 144 |
| Branch vs Memory4 | +0.06557841450 | [+0.03003363232, +0.10113999025] | [+0.00784878574, +0.12332483684] | [-0.10421729541, +0.23196680034] | 14 | 144 |
| Branch vs Memory5 | +3.01316372845 | [+2.97737609435, +3.04897392499] | [+2.95508188836, +3.07126813098] | [+2.25142001922, +3.46742661203] | 16 | 144 |
| Branch vs Memory6 | -0.90544835999 | [-0.94092865748, -0.86995316938] | [-0.96306857419, -0.84781325267] | [-1.06502283459, -0.64226633304] | 0 | 144 |
| Branch vs Memory7 | +2.86780428663 | [+2.83203027574, +2.90360057549] | [+2.80974051838, +2.92589033285] | [+2.09807350234, +3.27052669119] | 16 | 144 |
| Branch vs Memory8 | +2.86780428663 | [+2.83203027574, +2.90360057549] | [+2.80974051838, +2.92589033285] | [+2.09807350234, +3.27052669119] | 16 | 144 |
| Branch vs Memory9 | -0.90544835999 | [-0.94092865748, -0.86995316938] | [-0.96306857419, -0.84781325267] | [-1.06502283459, -0.64226633304] | 0 | 144 |
| Branch vs Memory10 | +3.01316372845 | [+2.97737609435, +3.04897392499] | [+2.95508188836, +3.07126813098] | [+2.25142001922, +3.46742661203] | 16 | 144 |
| Branch vs Memory11 | +0.06557841450 | [+0.03003363232, +0.10113999025] | [+0.00784878574, +0.12332483684] | [-0.10421729541, +0.23196680034] | 14 | 144 |
| Branch vs Memory12 | +3.04106104243 | [+3.00527077438, +3.07687392753] | [+2.98297572572, +3.09916897619] | [+2.28436856959, +3.48034521629] | 16 | 144 |
| Branch vs Memory13 | -0.03350670394 | [-0.06904455137, +0.00204774315] | [-0.09122501674, +0.02422820852] | [-0.22392557318, +0.13858079699] | 6 | 144 |
| Branch vs Memory14 | +2.77525468612 | [+2.73948926061, +2.81104220845] | [+2.71720238634, +2.83332908272] | [+2.01004817045, +3.22958512523] | 16 | 144 |
| Branch vs Memory15 | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 | 144 |
| Branch vs Small private | -1.01915350144 | [-1.05462675510, -0.98366557717] | [-1.07676111958, -0.96153121270] | [-1.19024790840, -0.77485822262] | 0 | 144 |
| Branch vs Small | -1.03632819060 | [-1.07212404242, -1.00051382169] | [-1.09446075410, -0.97817711002] | [-1.21228804313, -0.79047263427] | 0 | 144 |
| Branch vs Uniform | +0.35400103597 | [+0.31843561013, +0.38958381988] | [+0.29623827306, +0.41178115695] | [+0.07229795924, +0.59309109442] | 16 | 144 |
| Branch vs Private | -1.04553156900 | [-1.08100320382, -1.01004531521] | [-1.10313627152, -0.98791224751] | [-1.21374396609, -0.80955929815] | 0 | 144 |
| Branch vs Adapt | -1.05980743738 | [-1.09482483281, -1.02477130370] | [-1.11667549716, -1.00292063935] | [-1.23713148017, -0.81915486643] | 0 | 144 |
| Branch vs Marginal | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 | 144 |
| Branch vs Winner | -0.62285428250 | [-0.65835254727, -0.58734057151] | [-0.68050599849, -0.56518712030] | [-0.77433457007, -0.34229979137] | 0 | 144 |
| Branch vs Runner | -0.07172932895 | [-0.10726452278, -0.03617761028] | [-0.12944328573, -0.01399884733] | [-0.17371793790, +0.04520743966] | 2 | 144 |
| Branch vs Nearest | -0.99309484339 | [-1.02856970193, -0.95760526325] | [-1.05070534425, -0.93546962093] | [-1.17564621477, -0.73164646714] | 0 | 144 |
| Branch vs Half | -0.73649197675 | [-0.77198293744, -0.70098579225] | [-0.79413099146, -0.67883773824] | [-0.88087623008, -0.57366540127] | 0 | 144 |
| Branch vs Matching | +0.35038006529 | [+0.31481490284, +0.38596257873] | [+0.29261772016, +0.40815976140] | [+0.03266087575, +0.52294670396] | 16 | 144 |
| Branch vs Positive | -0.58282733399 | [-0.61832819680, -0.54731094662] | [-0.64048353457, -0.52515560885] | [-0.73011930783, -0.30227440698] | 0 | 144 |
| Branch vs Online | -0.79507431397 | [-0.83056155078, -0.75957196800] | [-0.85270679862, -0.73742672017] | [-0.94548537197, -0.60166810479] | 0 | 144 |
| Branch vs Graph | -0.87798278437 | [-0.92414251942, -0.83183123282] | [-0.95294010148, -0.80303365076] | [-1.03821146043, -0.69948584259] | 0 | 144 |
| Branch vs Static | -0.25143320643 | [-0.28695608489, -0.21589415483] | [-0.30912675175, -0.19372348797] | [-0.35772717616, -0.05001158831] | 0 | 144 |
| Branch vs Refit | -0.44450726259 | [-0.48001720477, -0.40898152514] | [-0.50217900368, -0.38681972623] | [-0.54490410736, -0.23759868639] | 0 | 144 |
| Branch vs Arrival | +4.40351415665 | [+4.36758768007, +4.43946591681] | [+4.34525581207, +4.46179778481] | [+3.32379647178, +4.96035614819] | 16 | 144 |
| Branch vs Reverse | -0.31287190858 | [-0.34839063734, -0.27733712692] | [-0.37055850136, -0.25516926290] | [-1.10998942193, -0.05370253466] | 0 | 144 |
| Branch vs Random | +3.97410544112 | [+3.93822349085, +4.01001183455] | [+3.91590231331, +4.03233301209] | [+3.13832139242, +4.46849107518] | 16 | 144 |
| Branch vs Independent | -0.13524834731 | [-0.17303826144, -0.09744086585] | [-0.19662421547, -0.07385491181] | [-0.23539976191, +0.04261437815] | 0 | 144 |
| Branch vs Span | -0.24293924867 | [-0.28105990564, -0.20479969548] | [-0.30485246421, -0.18100713690] | [-0.33872075354, -0.07691005936] | 0 | 144 |
| Branch vs None | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 | 144 |
| Branch vs One | -0.40459995207 | [-0.44011254301, -0.36907148777] | [-0.46227618928, -0.34690784150] | [-0.51630208776, -0.23643337558] | 0 | 144 |
| Branch vs Immediate | -0.39445417606 | [-0.42996744249, -0.35892501641] | [-0.45213155722, -0.33676090168] | [-0.51754612058, -0.22879000118] | 0 | 144 |
| Branch vs Threshold | -0.45588771246 | [-0.49139690169, -0.42036275023] | [-0.51355817241, -0.39820147951] | [-0.56639376496, -0.30177159405] | 0 | 144 |
| Branch vs Growth | -0.42055882775 | [-0.44416786481, -0.39694224972] | [-0.45890073881, -0.38220937571] | [-0.52638688790, -0.25659400076] | 0 | 144 |
| Branch vs Shuffle growth | -0.41222722234 | [-0.44238014909, -0.38206746079] | [-0.46051618523, -0.36393142465] | [-0.51775318407, -0.24612021420] | 0 | 144 |
| Branch vs Local growth | -0.47587870228 | [-0.51138657144, -0.44035509925] | [-0.53354691286, -0.41819475783] | [-0.59353024824, -0.32410086763] | 0 | 144 |
| Branch vs Random mask | -0.39102183175 | [-0.43514591395, -0.34687637524] | [-0.46268496632, -0.31933732287] | [-0.50262377083, -0.22362153206] | 0 | 144 |
| Branch vs Exclusive | -0.42055667552 | [-0.44423793639, -0.39686795307] | [-0.45901585595, -0.38209003352] | [-0.52633436762, -0.25627617834] | 0 | 144 |
| Branch vs Hard single | -0.41334477798 | [-0.44187632228, -0.38480198382] | [-0.45968219270, -0.36699611340] | [-0.52087513655, -0.24759535990] | 0 | 144 |
| Branch vs Mixture growth | -0.45293304360 | [-0.49234794962, -0.41352226437] | [-0.51694034415, -0.38892986985] | [-0.57081849923, -0.29483740419] | 0 | 144 |
| Branch vs Local mixture growth | -0.44363978217 | [-0.47914978179, -0.40811398559] | [-0.50131162094, -0.38595214644] | [-0.55676228689, -0.28809101039] | 0 | 144 |
| Branch vs Global change | +3.32620095419 | [+3.29038340652, +3.36204167697] | [+3.26807994990, +3.38434513359] | [+2.88850595262, +3.74630713599] | 16 | 144 |
| Branch vs Phase change | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 | 144 |
| Branch vs Suffix change | +2.05436888031 | [+2.01866796696, +2.09009047961] | [+1.99640490284, +2.11235354372] | [+1.61231453349, +2.29412220462] | 16 | 144 |
| Branch vs Separate | -0.85093681975 | [-0.88642053189, -0.81543810778] | [-0.90856308873, -0.79329555094] | [-1.02086417147, -0.59653734057] | 0 | 144 |
| Branch vs Always merge | -0.51310613117 | [-0.54861155084, -0.47758505049] | [-0.57077015668, -0.45542644465] | [-0.70084709345, -0.28518558095] | 0 | 144 |
| Branch vs Validation | -0.79366154284 | [-0.82914886913, -0.75815910464] | [-0.85129418483, -0.73601378894] | [-0.95484364826, -0.54112595195] | 0 | 144 |
| Branch vs Distance | -0.73760486477 | [-0.77309575446, -0.70209875346] | [-0.79524375531, -0.67995075260] | [-0.91236753788, -0.48152045650] | 0 | 144 |
| Branch vs Merge | -0.80744192854 | [-0.84036412579, -0.77452130891] | [-0.86090332571, -0.75398210898] | [-0.97242663538, -0.55362526278] | 0 | 144 |
| Branch vs Shuffle merge | -0.75181208748 | [-0.78453921111, -0.71907775363] | [-0.80100958587, -0.70260737887] | [-0.90817239555, -0.50166401377] | 0 | 144 |
| Branch vs Local merge | -0.85011827560 | [-0.88560203920, -0.81461951058] | [-0.90774463558, -0.79247691420] | [-1.01890606177, -0.60418625277] | 0 | 144 |
| Branch vs Random pairs | -0.21021639999 | [-0.35358383667, -0.06686447615] | [-0.44303893148, +0.02259061866] | [-0.29533004281, +0.03892820190] | 4 | 144 |
| Branch vs No validation | -0.83031996547 | [-0.86653462670, -0.79410120045] | [-0.88913022811, -0.77150559904] | [-0.99789900779, -0.57787866218] | 0 | 144 |
| Branch vs No distance | -0.81980216135 | [-0.85582960531, -0.78376601991] | [-0.87830968038, -0.76128594484] | [-0.98542634024, -0.56954445881] | 0 | 144 |
| Branch vs Fresh pairs | -0.85480419869 | [-0.89028766777, -0.81930573736] | [-0.91243003776, -0.79716336736] | [-1.02544483731, -0.59800997166] | 0 | 144 |
| Branch vs Memoryless age | +0.25041279430 | [+0.21485486107, +0.28598788286] | [+0.19266196505, +0.30818077887] | [-0.04612661076, +0.37346842869] | 16 | 144 |
| Branch vs All ages | +1.34891215354 | [+1.31327030481, +1.38457330752] | [+1.29103287316, +1.40681073917] | [+0.99599609852, +1.55855562599] | 16 | 144 |
| Branch vs First age | +0.34689968739 | [+0.31133477799, +0.38248194095] | [+0.28913774377, +0.40467897517] | [+0.01248297740, +0.47524091569] | 16 | 144 |
| Branch vs Flat hazard | +4.23737710296 | [+4.20146802724, +4.27331113711] | [+4.17914019597, +4.29563896838] | [+3.91811654736, +4.70536133786] | 16 | 144 |
| Branch vs Falling | +1.01873681000 | [+0.98312121752, +1.05437106155] | [+0.96089657874, +1.07659570033] | [+0.68082296936, +1.26900264034] | 16 | 144 |
| Branch vs Rising | +9.47865279270 | [+9.44209092210, +9.51524987969] | [+9.41969491395, +9.53764588784] | [+8.28620299900, +10.25413820915] | 16 | 144 |
| Branch vs Private hazard | +0.15961661101 | [+0.12406517292, +0.19518502672] | [+0.10187621097, +0.21737398867] | [-0.16121596948, +0.29001304175] | 16 | 144 |
| Branch vs Duration | +0.30935478215 | [+0.23971184569, +0.37900712095] | [+0.19625253002, +0.42246643662] | [-0.00263011492, +0.43624223413] | 16 | 144 |
| Branch vs Shuffle cuts | +0.29144261553 | [+0.22886315740, +0.35403831040] | [+0.19147300003, +0.39142846777] | [-0.01269069940, +0.42218299029] | 16 | 144 |
| Branch vs Local duration | +0.15582719937 | [+0.12027603089, +0.19139533805] | [+0.09808723397, +0.21358413497] | [-0.15236695708, +0.26139691382] | 16 | 144 |
| Branch vs Scrambled | +0.31234579974 | [+0.22321692527, +0.40150220934] | [+0.16759288748, +0.45712624714] | [+0.01019074983, +0.43178285843] | 16 | 144 |
| Branch vs Shared counts | +2.91424818901 | [+2.58189245877, +3.24660842803] | [+2.37450900391, +3.45399188290] | [+2.58810253697, +3.28725383268] | 16 | 144 |
| Branch vs Short age | +0.28255250749 | [+0.23011784200, +0.33499640786] | [+0.19739639541, +0.36771785445] | [-0.03007616375, +0.40525018597] | 16 | 144 |
| Branch vs Deny | +0.50798301527 | [+0.47240628965, +0.54357740033] | [+0.45020244410, +0.56578124587] | [+0.32259350179, +0.62032659068] | 16 | 144 |
| Branch vs Allow | +0.16477522507 | [+0.12922341977, +0.20034401809] | [+0.10703423326, +0.22253320460] | [+0.11238372999, +0.20191870297] | 16 | 144 |
| Branch vs Recent | +0.10746258434 | [+0.07191484659, +0.14302719763] | [+0.04972816191, +0.16521388232] | [+0.00596261745, +0.13777631152] | 16 | 144 |
| Branch vs Restart | +1.51658129997 | [+1.48092577863, +1.55225645472] | [+1.45868204512, +1.57450018823] | [+1.16341347531, +1.74361039947] | 16 | 144 |
| Branch vs No archive | +0.60238979186 | [+0.56680604251, +0.63799138542] | [+0.54459826157, +0.66019916636] | [+0.39442891783, +0.72410045501] | 16 | 144 |
| Branch vs Private regime | -0.11598949271 | [-0.15152162874, -0.08044091846] | [-0.17369841177, -0.05826413543] | [-0.19167633275, -0.04497105284] | 0 | 144 |
| Branch vs Regime | +0.01515727952 | [-0.05263712924, +0.08299053798] | [-0.09495235711, +0.12530576585] | [-0.04812938616, +0.04710740454] | 6 | 144 |
| Branch vs Shuffle reads | +0.27918628011 | [+0.16606001408, +0.39207508429] | [+0.16131311723, +0.39682198114] | [+0.18869353114, +0.33070306384] | 13 | 144 |
| Branch vs Local regime | -0.07603888202 | [-0.11157377741, -0.04048747022] | [-0.13375234798, -0.01830889965] | [-0.13878837013, +0.00530498292] | 2 | 144 |
| Branch vs Swap identity | +0.14252799690 | [+0.09953144968, +0.18554126138] | [+0.07269684326, +0.21237586781] | [+0.07322733608, +0.18547347309] | 16 | 144 |
| Branch vs No fit | +0.02159676426 | [-0.04404682064, +0.08727287009] | [-0.08501797900, +0.12824402845] | [-0.04134388951, +0.05289109155] | 6 | 144 |
| Branch vs No lag | +0.09921625319 | [+0.05105829876, +0.14740759864] | [+0.02099777799, +0.17746811941] | [+0.04435411580, +0.12946928570] | 12 | 144 |
| Branch vs No size | +0.22661988509 | [+0.09951575092, +0.35368476555] | [+0.02021625590, +0.43298426058] | [+0.13208986227, +0.30685340025] | 12 | 144 |
| Branch vs Never commit | +3.51022381917 | [+3.47438832023, +3.54608285339] | [+3.45207963525, +3.56839153837] | [+2.98409209372, +4.06509412425] | 16 | 144 |
| Branch vs Delayed commit | +0.13623819231 | [+0.10068841569, +0.17180490081] | [+0.07850047296, +0.19399284354] | [+0.08671844120, +0.17594608008] | 16 | 144 |
| Branch vs Positive credit | +0.31408994935 | [+0.27852742069, +0.34966975795] | [+0.25633178874, +0.37186538991] | [+0.26579601432, +0.38311241879] | 16 | 144 |
| Branch vs Private commit | +0.08352927417 | [+0.04798322704, +0.11909215000] | [+0.02579759167, +0.14127778538] | [+0.03748369386, +0.17909961409] | 16 | 144 |
| Branch vs Consolidate | +0.16182847355 | [+0.11999339064, +0.20368465524] | [+0.09388222048, +0.22979582540] | [+0.11456395934, +0.20494366166] | 16 | 144 |
| Branch vs Shuffle credit | +0.19574972616 | [+0.14704565471, +0.24450485595] | [+0.12293784423, +0.26861266643] | [+0.14987158406, +0.24783976566] | 16 | 144 |
| Branch vs Local commit | +0.12685888701 | [+0.09130977569, +0.16242491183] | [+0.06912224259, +0.18461244494] | [+0.07772718287, +0.22895810939] | 16 | 144 |
| Branch vs No credit | +0.22704895968 | [+0.17758812965, +0.27653661223] | [+0.14671691879, +0.30740782309] | [+0.18296244980, +0.29647622636] | 16 | 144 |
| Branch vs No return | +0.15608258135 | [+0.11554781774, +0.19663974712] | [+0.09024762077, +0.22193994409] | [+0.10896343724, +0.20015154558] | 16 | 144 |
| Branch vs No size commit | +0.36709538566 | [+0.13246979307, +0.60178927124] | [-0.01395544275, +0.74821450706] | [+0.25996560443, +0.43735326730] | 16 | 144 |
| Branch vs Invert credit | +0.20507039948 | [+0.16240085918, +0.24777101002] | [+0.13576597284, +0.27440589636] | [+0.16280514764, +0.27337502762] | 16 | 144 |
| Branch vs Duplicate history | +0.16477522507 | [+0.12922341977, +0.20034401809] | [+0.10703423326, +0.22253320460] | [+0.11238372999, +0.20191870297] | 16 | 144 |
| Branch vs Always branch | -0.05518072477 | [-0.09071706601, -0.01962782629] | [-0.11289656688, +0.00255167457] | [-0.08052751876, -0.00117166796] | 6 | 108 |
| Branch vs Close branch | +0.05121523189 | [+0.01567145994, +0.08677576930] | [-0.00651275441, +0.10895998365] | [+0.02117827193, +0.07739126900] | 12 | 128 |
| Branch vs Private branch | -0.15989942046 | [-0.19542853876, -0.12435394987] | [-0.21760334843, -0.10217914020] | [-0.18117552005, -0.12360976369] | 0 | 144 |
| Branch vs Shuffle branch | -0.00738543547 | [-0.04757870108, +0.03282156852] | [-0.05666896639, +0.04191183383] | [-0.01909326954, +0.00442890491] | 5 | 76 |
| Branch vs Local branch | -0.01797335597 | [-0.05351228523, +0.01758220334] | [-0.07569344049, +0.03976335860] | [-0.03892101606, +0.00142079912] | 6 | 130 |
| Branch vs No close | +0.00262256928 | [-0.03322483960, +0.03849088909] | [-0.05559980567, +0.06086585516] | [-0.01035215524, +0.02887936791] | 8 | 76 |
| Branch vs No mature | +0.02600854944 | [-0.02515594497, +0.07712562167] | [-0.05706732040, +0.10903699710] | [+0.01480352373, +0.03800525676] | 8 | 90 |
| Branch vs Invert close | -0.00972866826 | [-0.03202306449, +0.01256515587] | [-0.04593438735, +0.02647647873] | [-0.01878424133, -0.00423611512] | 8 | 76 |
| Branch vs Invert mature | +0.01170934627 | [-0.02911379419, +0.05250658666] | [-0.05457897471, +0.07797176718] | [-0.00882695052, +0.02710860127] | 6 | 90 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted null vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Previous vs Native | +2.04817968461 | [+1.96169064286, +2.13443451313] | [+1.97923322615, +2.11689192984] | [+1.72966117396, +2.31293949820] | 16 |
| Full vs Pool | +2.67533455203 | [+2.61345113600, +2.73700089701] | [+2.61854246172, +2.73190957129] | [+2.37881882099, +2.97792342546] | 16 |
| Full vs Delayed | +2.04896849849 | [+1.96226021333, +2.13544139097] | [+1.98067044231, +2.11703116199] | [+1.73054225295, +2.31383027883] | 16 |
| Branch vs Base | -1.60957682472 | [-1.64497589296, -1.57413764949] | [-1.66559808345, -1.55351545900] | [-1.73972458334, -1.42023642434] | 0 |
| Duplicate history vs Allow | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Always branch vs Duplicate history | +0.21995594984 | [+0.21983642582, +0.22007590435] | [+0.21985420782, +0.22005812235] | [+0.11355539795, +0.27506656492] | 16 |
| Close branch vs Always branch | -0.10639595666 | [-0.10645398043, -0.10633814111] | [-0.10644537902, -0.10634674253] | [-0.14797278288, -0.03797456838] | 0 |
| Close branch vs Duplicate history | +0.11355999318 | [+0.11349828471, +0.11362192392] | [+0.11350746529, +0.11361274334] | [+0.06603939634, +0.13981869416] | 16 |
| Private branch vs Always branch | +0.10471869569 | [+0.10466179157, +0.10477580476] | [+0.10467025739, +0.10476733894] | [+0.05379628476, +0.12243809573] | 16 |
| Private branch vs Duplicate history | +0.32467464553 | [+0.32449821739, +0.32485170911] | [+0.32452446521, +0.32482546129] | [+0.23599349368, +0.36786147862] | 16 |
| Private branch vs Private commit | +0.24342869463 | [+0.24329641552, +0.24356145016] | [+0.24331609513, +0.24354177054] | [+0.17011570300, +0.36027513414] | 16 |
| Local branch vs Private branch | -0.14192606449 | [-0.14200346486, -0.14184894189] | [-0.14199199106, -0.14186041569] | [-0.16284563052, -0.09540278745] | 0 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Base vs Native | +2.04817968461 | [+1.96169064286, +2.13443451313] | [+1.97923322615, +2.11689192984] | [+1.72966117396, +2.31293949820] | 16 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Native | +2.04817968461 | [+1.96169064286, +2.13443451313] | [+1.97923322615, +2.11689192984] | [+1.72966117396, +2.31293949820] | 16 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Native | +2.04817968461 | [+1.96169064286, +2.13443451313] | [+1.97923322615, +2.11689192984] | [+1.72966117396, +2.31293949820] | 16 |
| Branch vs Previous | -1.60957682472 | [-1.64497589296, -1.57413764949] | [-1.66559808345, -1.55351545900] | [-1.73972458334, -1.42023642434] | 0 |
| Branch vs Native | +0.43860285989 | [+0.36235146973, +0.51466014380] | [+0.38585665919, +0.49115495434] | [+0.21283909339, +0.77296137334] | 16 |
| Branch vs Pool | +1.06575772731 | [+1.00512094332, +1.12621754724] | [+1.00147580104, +1.12986268952] | [+0.83125539275, +1.36212259679] | 16 |
| Branch vs Delayed | +0.43939167378 | [+0.36276577946, +0.51582228239] | [+0.38686649820, +0.49172156365] | [+0.21372916125, +0.77385215397] | 16 |
| Branch vs Transfer | +1.20085111225 | [+1.12545625139, +1.27602821628] | [+1.13174837415, +1.26973609353] | [+0.98502936183, +1.48728800502] | 16 |
| Branch vs Cold | +3.01566043603 | [+2.84907688044, +3.18214738201] | [+2.86098415602, +3.17024010643] | [+2.57198119398, +3.43666727402] | 16 |
| Branch vs Fresh0 | +1.98905498553 | [+1.87599676979, +2.10202923078] | [+1.90878546604, +2.06924053452] | [+1.72407118815, +2.33412732148] | 16 |
| Branch vs Fresh14 | +1.40374910204 | [+1.29625211822, +1.51114684936] | [+1.33581280798, +1.47158615960] | [+1.13729047642, +1.79038390620] | 16 |
| Branch vs Neutral | +7.66405333350 | [+7.62774147496, +7.70039685698] | [+7.60535542516, +7.72278290678] | [+6.79570772308, +8.67248238877] | 16 |
| Branch vs Top4 | +1.24371552837 | [+1.20808214134, +1.27936801477] | [+1.18584873039, +1.30160142572] | [+0.99615684380, +1.45851441694] | 16 |
| Branch vs Phase | +3.55082753913 | [+3.51498804287, +3.58669065013] | [+3.49267822515, +3.60900046785] | [+2.54636819214, +4.04439818421] | 16 |
| Branch vs Shared | +1.14869706855 | [+1.11307124718, +1.18434180333] | [+1.09084151228, +1.20657153823] | [+0.82056333349, +1.36208808114] | 16 |
| Branch vs Split | +0.03269512478 | [-0.00284734705, +0.06825432584] | [-0.02503074476, +0.09043772355] | [-0.32990116343, +0.22890842129] | 8 |
| Branch vs Xor | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 |
| Branch vs Sub | +0.71407503166 | [+0.67848287912, +0.74968524697] | [+0.65627049645, +0.77189762965] | [-0.07726249617, +0.95413550939] | 16 |
| Branch vs Add | +2.90351308194 | [+2.86773574011, +2.93931277162] | [+2.84544488090, +2.96160363083] | [+2.13143613641, +3.33855043685] | 16 |
| Branch vs Memory0 | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 |
| Branch vs Memory1 | +2.77525468612 | [+2.73948926061, +2.81104220845] | [+2.71720238634, +2.83332908272] | [+2.01004817045, +3.22958512523] | 16 |
| Branch vs Memory2 | -0.03350670394 | [-0.06904455137, +0.00204774315] | [-0.09122501674, +0.02422820852] | [-0.22392557318, +0.13858079699] | 6 |
| Branch vs Memory3 | +3.04106104243 | [+3.00527077438, +3.07687392753] | [+2.98297572572, +3.09916897619] | [+2.28436856959, +3.48034521629] | 16 |
| Branch vs Memory4 | +0.06557841450 | [+0.03003363232, +0.10113999025] | [+0.00784878574, +0.12332483684] | [-0.10421729541, +0.23196680034] | 14 |
| Branch vs Memory5 | +3.01316372845 | [+2.97737609435, +3.04897392499] | [+2.95508188836, +3.07126813098] | [+2.25142001922, +3.46742661203] | 16 |
| Branch vs Memory6 | -0.90544835999 | [-0.94092865748, -0.86995316938] | [-0.96306857419, -0.84781325267] | [-1.06502283459, -0.64226633304] | 0 |
| Branch vs Memory7 | +2.86780428663 | [+2.83203027574, +2.90360057549] | [+2.80974051838, +2.92589033285] | [+2.09807350234, +3.27052669119] | 16 |
| Branch vs Memory8 | +2.86780428663 | [+2.83203027574, +2.90360057549] | [+2.80974051838, +2.92589033285] | [+2.09807350234, +3.27052669119] | 16 |
| Branch vs Memory9 | -0.90544835999 | [-0.94092865748, -0.86995316938] | [-0.96306857419, -0.84781325267] | [-1.06502283459, -0.64226633304] | 0 |
| Branch vs Memory10 | +3.01316372845 | [+2.97737609435, +3.04897392499] | [+2.95508188836, +3.07126813098] | [+2.25142001922, +3.46742661203] | 16 |
| Branch vs Memory11 | +0.06557841450 | [+0.03003363232, +0.10113999025] | [+0.00784878574, +0.12332483684] | [-0.10421729541, +0.23196680034] | 14 |
| Branch vs Memory12 | +3.04106104243 | [+3.00527077438, +3.07687392753] | [+2.98297572572, +3.09916897619] | [+2.28436856959, +3.48034521629] | 16 |
| Branch vs Memory13 | -0.03350670394 | [-0.06904455137, +0.00204774315] | [-0.09122501674, +0.02422820852] | [-0.22392557318, +0.13858079699] | 6 |
| Branch vs Memory14 | +2.77525468612 | [+2.73948926061, +2.81104220845] | [+2.71720238634, +2.83332908272] | [+2.01004817045, +3.22958512523] | 16 |
| Branch vs Memory15 | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 |
| Branch vs Small private | -1.01915350144 | [-1.05462675510, -0.98366557717] | [-1.07676111958, -0.96153121270] | [-1.19024790840, -0.77485822262] | 0 |
| Branch vs Small | -1.03632819060 | [-1.07212404242, -1.00051382169] | [-1.09446075410, -0.97817711002] | [-1.21228804313, -0.79047263427] | 0 |
| Branch vs Uniform | +0.35400103597 | [+0.31843561013, +0.38958381988] | [+0.29623827306, +0.41178115695] | [+0.07229795924, +0.59309109442] | 16 |
| Branch vs Private | -1.04553156900 | [-1.08100320382, -1.01004531521] | [-1.10313627152, -0.98791224751] | [-1.21374396609, -0.80955929815] | 0 |
| Branch vs Adapt | -1.05980743738 | [-1.09482483281, -1.02477130370] | [-1.11667549716, -1.00292063935] | [-1.23713148017, -0.81915486643] | 0 |
| Branch vs Marginal | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 |
| Branch vs Winner | -0.62285428250 | [-0.65835254727, -0.58734057151] | [-0.68050599849, -0.56518712030] | [-0.77433457007, -0.34229979137] | 0 |
| Branch vs Runner | -0.07172932895 | [-0.10726452278, -0.03617761028] | [-0.12944328573, -0.01399884733] | [-0.17371793790, +0.04520743966] | 2 |
| Branch vs Nearest | -0.99309484339 | [-1.02856970193, -0.95760526325] | [-1.05070534425, -0.93546962093] | [-1.17564621477, -0.73164646714] | 0 |
| Branch vs Half | -0.73649197675 | [-0.77198293744, -0.70098579225] | [-0.79413099146, -0.67883773824] | [-0.88087623008, -0.57366540127] | 0 |
| Branch vs Matching | +0.35038006529 | [+0.31481490284, +0.38596257873] | [+0.29261772016, +0.40815976140] | [+0.03266087575, +0.52294670396] | 16 |
| Branch vs Positive | -0.58282733399 | [-0.61832819680, -0.54731094662] | [-0.64048353457, -0.52515560885] | [-0.73011930783, -0.30227440698] | 0 |
| Branch vs Online | -0.79507431397 | [-0.83056155078, -0.75957196800] | [-0.85270679862, -0.73742672017] | [-0.94548537197, -0.60166810479] | 0 |
| Branch vs Graph | -0.87798278437 | [-0.92414251942, -0.83183123282] | [-0.95294010148, -0.80303365076] | [-1.03821146043, -0.69948584259] | 0 |
| Branch vs Static | -0.25143320643 | [-0.28695608489, -0.21589415483] | [-0.30912675175, -0.19372348797] | [-0.35772717616, -0.05001158831] | 0 |
| Branch vs Refit | -0.44450726259 | [-0.48001720477, -0.40898152514] | [-0.50217900368, -0.38681972623] | [-0.54490410736, -0.23759868639] | 0 |
| Branch vs Arrival | +4.40351415665 | [+4.36758768007, +4.43946591681] | [+4.34525581207, +4.46179778481] | [+3.32379647178, +4.96035614819] | 16 |
| Branch vs Reverse | -0.31287190858 | [-0.34839063734, -0.27733712692] | [-0.37055850136, -0.25516926290] | [-1.10998942193, -0.05370253466] | 0 |
| Branch vs Random | +3.97410544112 | [+3.93822349085, +4.01001183455] | [+3.91590231331, +4.03233301209] | [+3.13832139242, +4.46849107518] | 16 |
| Branch vs Independent | -0.13524834731 | [-0.17303826144, -0.09744086585] | [-0.19662421547, -0.07385491181] | [-0.23539976191, +0.04261437815] | 0 |
| Branch vs Span | -0.24293924867 | [-0.28105990564, -0.20479969548] | [-0.30485246421, -0.18100713690] | [-0.33872075354, -0.07691005936] | 0 |
| Branch vs None | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 |
| Branch vs One | -0.40459995207 | [-0.44011254301, -0.36907148777] | [-0.46227618928, -0.34690784150] | [-0.51630208776, -0.23643337558] | 0 |
| Branch vs Immediate | -0.39445417606 | [-0.42996744249, -0.35892501641] | [-0.45213155722, -0.33676090168] | [-0.51754612058, -0.22879000118] | 0 |
| Branch vs Threshold | -0.45588771246 | [-0.49139690169, -0.42036275023] | [-0.51355817241, -0.39820147951] | [-0.56639376496, -0.30177159405] | 0 |
| Branch vs Growth | -0.42055882775 | [-0.44416786481, -0.39694224972] | [-0.45890073881, -0.38220937571] | [-0.52638688790, -0.25659400076] | 0 |
| Branch vs Shuffle growth | -0.41222722234 | [-0.44238014909, -0.38206746079] | [-0.46051618523, -0.36393142465] | [-0.51775318407, -0.24612021420] | 0 |
| Branch vs Local growth | -0.47587870228 | [-0.51138657144, -0.44035509925] | [-0.53354691286, -0.41819475783] | [-0.59353024824, -0.32410086763] | 0 |
| Branch vs Random mask | -0.39102183175 | [-0.43514591395, -0.34687637524] | [-0.46268496632, -0.31933732287] | [-0.50262377083, -0.22362153206] | 0 |
| Branch vs Exclusive | -0.42055667552 | [-0.44423793639, -0.39686795307] | [-0.45901585595, -0.38209003352] | [-0.52633436762, -0.25627617834] | 0 |
| Branch vs Hard single | -0.41334477798 | [-0.44187632228, -0.38480198382] | [-0.45968219270, -0.36699611340] | [-0.52087513655, -0.24759535990] | 0 |
| Branch vs Mixture growth | -0.45293304360 | [-0.49234794962, -0.41352226437] | [-0.51694034415, -0.38892986985] | [-0.57081849923, -0.29483740419] | 0 |
| Branch vs Local mixture growth | -0.44363978217 | [-0.47914978179, -0.40811398559] | [-0.50131162094, -0.38595214644] | [-0.55676228689, -0.28809101039] | 0 |
| Branch vs Global change | +3.32620095419 | [+3.29038340652, +3.36204167697] | [+3.26807994990, +3.38434513359] | [+2.88850595262, +3.74630713599] | 16 |
| Branch vs Phase change | +0.29564882401 | [+0.26008762962, +0.33122726226] | [+0.23789278804, +0.35342210384] | [+0.01873650130, +0.41687673611] | 16 |
| Branch vs Suffix change | +2.05436888031 | [+2.01866796696, +2.09009047961] | [+1.99640490284, +2.11235354372] | [+1.61231453349, +2.29412220462] | 16 |
| Branch vs Separate | -0.85093681975 | [-0.88642053189, -0.81543810778] | [-0.90856308873, -0.79329555094] | [-1.02086417147, -0.59653734057] | 0 |
| Branch vs Always merge | -0.51310613117 | [-0.54861155084, -0.47758505049] | [-0.57077015668, -0.45542644465] | [-0.70084709345, -0.28518558095] | 0 |
| Branch vs Validation | -0.79366154284 | [-0.82914886913, -0.75815910464] | [-0.85129418483, -0.73601378894] | [-0.95484364826, -0.54112595195] | 0 |
| Branch vs Distance | -0.73760486477 | [-0.77309575446, -0.70209875346] | [-0.79524375531, -0.67995075260] | [-0.91236753788, -0.48152045650] | 0 |
| Branch vs Merge | -0.80744192854 | [-0.84036412579, -0.77452130891] | [-0.86090332571, -0.75398210898] | [-0.97242663538, -0.55362526278] | 0 |
| Branch vs Shuffle merge | -0.75181208748 | [-0.78453921111, -0.71907775363] | [-0.80100958587, -0.70260737887] | [-0.90817239555, -0.50166401377] | 0 |
| Branch vs Local merge | -0.85011827560 | [-0.88560203920, -0.81461951058] | [-0.90774463558, -0.79247691420] | [-1.01890606177, -0.60418625277] | 0 |
| Branch vs Random pairs | -0.21021639999 | [-0.35358383667, -0.06686447615] | [-0.44303893148, +0.02259061866] | [-0.29533004281, +0.03892820190] | 4 |
| Branch vs No validation | -0.83031996547 | [-0.86653462670, -0.79410120045] | [-0.88913022811, -0.77150559904] | [-0.99789900779, -0.57787866218] | 0 |
| Branch vs No distance | -0.81980216135 | [-0.85582960531, -0.78376601991] | [-0.87830968038, -0.76128594484] | [-0.98542634024, -0.56954445881] | 0 |
| Branch vs Fresh pairs | -0.85480419869 | [-0.89028766777, -0.81930573736] | [-0.91243003776, -0.79716336736] | [-1.02544483731, -0.59800997166] | 0 |
| Branch vs Memoryless age | +0.25041279430 | [+0.21485486107, +0.28598788286] | [+0.19266196505, +0.30818077887] | [-0.04612661076, +0.37346842869] | 16 |
| Branch vs All ages | +1.34891215354 | [+1.31327030481, +1.38457330752] | [+1.29103287316, +1.40681073917] | [+0.99599609852, +1.55855562599] | 16 |
| Branch vs First age | +0.34689968739 | [+0.31133477799, +0.38248194095] | [+0.28913774377, +0.40467897517] | [+0.01248297740, +0.47524091569] | 16 |
| Branch vs Flat hazard | +4.23737710296 | [+4.20146802724, +4.27331113711] | [+4.17914019597, +4.29563896838] | [+3.91811654736, +4.70536133786] | 16 |
| Branch vs Falling | +1.01873681000 | [+0.98312121752, +1.05437106155] | [+0.96089657874, +1.07659570033] | [+0.68082296936, +1.26900264034] | 16 |
| Branch vs Rising | +9.47865279270 | [+9.44209092210, +9.51524987969] | [+9.41969491395, +9.53764588784] | [+8.28620299900, +10.25413820915] | 16 |
| Branch vs Private hazard | +0.15961661101 | [+0.12406517292, +0.19518502672] | [+0.10187621097, +0.21737398867] | [-0.16121596948, +0.29001304175] | 16 |
| Branch vs Duration | +0.30935478215 | [+0.23971184569, +0.37900712095] | [+0.19625253002, +0.42246643662] | [-0.00263011492, +0.43624223413] | 16 |
| Branch vs Shuffle cuts | +0.29144261553 | [+0.22886315740, +0.35403831040] | [+0.19147300003, +0.39142846777] | [-0.01269069940, +0.42218299029] | 16 |
| Branch vs Local duration | +0.15582719937 | [+0.12027603089, +0.19139533805] | [+0.09808723397, +0.21358413497] | [-0.15236695708, +0.26139691382] | 16 |
| Branch vs Scrambled | +0.31234579974 | [+0.22321692527, +0.40150220934] | [+0.16759288748, +0.45712624714] | [+0.01019074983, +0.43178285843] | 16 |
| Branch vs Shared counts | +2.91424818901 | [+2.58189245877, +3.24660842803] | [+2.37450900391, +3.45399188290] | [+2.58810253697, +3.28725383268] | 16 |
| Branch vs Short age | +0.28255250749 | [+0.23011784200, +0.33499640786] | [+0.19739639541, +0.36771785445] | [-0.03007616375, +0.40525018597] | 16 |
| Branch vs Deny | +0.50798301527 | [+0.47240628965, +0.54357740033] | [+0.45020244410, +0.56578124587] | [+0.32259350179, +0.62032659068] | 16 |
| Branch vs Allow | +0.16477522507 | [+0.12922341977, +0.20034401809] | [+0.10703423326, +0.22253320460] | [+0.11238372999, +0.20191870297] | 16 |
| Branch vs Recent | +0.10746258434 | [+0.07191484659, +0.14302719763] | [+0.04972816191, +0.16521388232] | [+0.00596261745, +0.13777631152] | 16 |
| Branch vs Restart | +1.51658129997 | [+1.48092577863, +1.55225645472] | [+1.45868204512, +1.57450018823] | [+1.16341347531, +1.74361039947] | 16 |
| Branch vs No archive | +0.60238979186 | [+0.56680604251, +0.63799138542] | [+0.54459826157, +0.66019916636] | [+0.39442891783, +0.72410045501] | 16 |
| Branch vs Private regime | -0.11598949271 | [-0.15152162874, -0.08044091846] | [-0.17369841177, -0.05826413543] | [-0.19167633275, -0.04497105284] | 0 |
| Branch vs Regime | +0.01515727952 | [-0.05263712924, +0.08299053798] | [-0.09495235711, +0.12530576585] | [-0.04812938616, +0.04710740454] | 6 |
| Branch vs Shuffle reads | +0.27918628011 | [+0.16606001408, +0.39207508429] | [+0.16131311723, +0.39682198114] | [+0.18869353114, +0.33070306384] | 13 |
| Branch vs Local regime | -0.07603888202 | [-0.11157377741, -0.04048747022] | [-0.13375234798, -0.01830889965] | [-0.13878837013, +0.00530498292] | 2 |
| Branch vs Swap identity | +0.14252799690 | [+0.09953144968, +0.18554126138] | [+0.07269684326, +0.21237586781] | [+0.07322733608, +0.18547347309] | 16 |
| Branch vs No fit | +0.02159676426 | [-0.04404682064, +0.08727287009] | [-0.08501797900, +0.12824402845] | [-0.04134388951, +0.05289109155] | 6 |
| Branch vs No lag | +0.09921625319 | [+0.05105829876, +0.14740759864] | [+0.02099777799, +0.17746811941] | [+0.04435411580, +0.12946928570] | 12 |
| Branch vs No size | +0.22661988509 | [+0.09951575092, +0.35368476555] | [+0.02021625590, +0.43298426058] | [+0.13208986227, +0.30685340025] | 12 |
| Branch vs Never commit | +3.51022381917 | [+3.47438832023, +3.54608285339] | [+3.45207963525, +3.56839153837] | [+2.98409209372, +4.06509412425] | 16 |
| Branch vs Delayed commit | +0.13623819231 | [+0.10068841569, +0.17180490081] | [+0.07850047296, +0.19399284354] | [+0.08671844120, +0.17594608008] | 16 |
| Branch vs Positive credit | +0.31408994935 | [+0.27852742069, +0.34966975795] | [+0.25633178874, +0.37186538991] | [+0.26579601432, +0.38311241879] | 16 |
| Branch vs Private commit | +0.08352927417 | [+0.04798322704, +0.11909215000] | [+0.02579759167, +0.14127778538] | [+0.03748369386, +0.17909961409] | 16 |
| Branch vs Consolidate | +0.16182847355 | [+0.11999339064, +0.20368465524] | [+0.09388222048, +0.22979582540] | [+0.11456395934, +0.20494366166] | 16 |
| Branch vs Shuffle credit | +0.19574972616 | [+0.14704565471, +0.24450485595] | [+0.12293784423, +0.26861266643] | [+0.14987158406, +0.24783976566] | 16 |
| Branch vs Local commit | +0.12685888701 | [+0.09130977569, +0.16242491183] | [+0.06912224259, +0.18461244494] | [+0.07772718287, +0.22895810939] | 16 |
| Branch vs No credit | +0.22704895968 | [+0.17758812965, +0.27653661223] | [+0.14671691879, +0.30740782309] | [+0.18296244980, +0.29647622636] | 16 |
| Branch vs No return | +0.15608258135 | [+0.11554781774, +0.19663974712] | [+0.09024762077, +0.22193994409] | [+0.10896343724, +0.20015154558] | 16 |
| Branch vs No size commit | +0.36709538566 | [+0.13246979307, +0.60178927124] | [-0.01395544275, +0.74821450706] | [+0.25996560443, +0.43735326730] | 16 |
| Branch vs Invert credit | +0.20507039948 | [+0.16240085918, +0.24777101002] | [+0.13576597284, +0.27440589636] | [+0.16280514764, +0.27337502762] | 16 |
| Branch vs Duplicate history | +0.16477522507 | [+0.12922341977, +0.20034401809] | [+0.10703423326, +0.22253320460] | [+0.11238372999, +0.20191870297] | 16 |
| Branch vs Always branch | -0.05518072477 | [-0.09071706601, -0.01962782629] | [-0.11289656688, +0.00255167457] | [-0.08052751876, -0.00117166796] | 6 |
| Branch vs Close branch | +0.05121523189 | [+0.01567145994, +0.08677576930] | [-0.00651275441, +0.10895998365] | [+0.02117827193, +0.07739126900] | 12 |
| Branch vs Private branch | -0.15989942046 | [-0.19542853876, -0.12435394987] | [-0.21760334843, -0.10217914020] | [-0.18117552005, -0.12360976369] | 0 |
| Branch vs Shuffle branch | -0.00738543547 | [-0.04757870108, +0.03282156852] | [-0.05666896639, +0.04191183383] | [-0.01909326954, +0.00442890491] | 5 |
| Branch vs Local branch | -0.01797335597 | [-0.05351228523, +0.01758220334] | [-0.07569344049, +0.03976335860] | [-0.03892101606, +0.00142079912] | 6 |
| Branch vs No close | +0.00262256928 | [-0.03322483960, +0.03849088909] | [-0.05559980567, +0.06086585516] | [-0.01035215524, +0.02887936791] | 8 |
| Branch vs No mature | +0.02600854944 | [-0.02515594497, +0.07712562167] | [-0.05706732040, +0.10903699710] | [+0.01480352373, +0.03800525676] | 8 |
| Branch vs Invert close | -0.00972866826 | [-0.03202306449, +0.01256515587] | [-0.04593438735, +0.02647647873] | [-0.01878424133, -0.00423611512] | 8 |
| Branch vs Invert mature | +0.01170934627 | [-0.02911379419, +0.05250658666] | [-0.05457897471, +0.07797176718] | [-0.00882695052, +0.02710860127] | 6 |

## Computation, memory and restart

The main screen used **736.40 CPU seconds** and **228.33 elapsed seconds**. It included preparation, fitting, search, replay, scoring, the chronological fits and restart. The final invocation reused 0 seed checkpoints. CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. Earlier donor training, the order and groupwise analyses, standalone checks and report generation are outside this receipt.

The sandbox ran 864 visits and compared 460,800 packets under two schedules. Restarting seed 16 after support byte 81 reproduced all 952 remaining predictions and synchronized state. This cost 132,864 of 44,369,664 total neuron steps.

One foreign rule carries four bits in one unsigned byte. The historical grid contains 1,152 mask prices and the recipient grid 288. Public arrays occupy 9,555,228 bytes before compression, excluding temporary working memory and container overhead.

The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference and storage are waived. This optimistic screen cannot establish retention or generalization at equal computing cost. The following counts include inherited controls. Terms count individual mixture contributions. Some rows are subsets of other rows.

The original 5,504-bit program charge is optimistic. The multipath sandbox worker declares 14,752 program bits. The inherited prices are part of the external prices.

| [Recorded work](../screen.py) | Count |
| --- | ---: |
| Native visits | 864 |
| Compared packets | 460,800 |
| Training segments | 72 |
| Recipient segments | 18 |
| Width ticks | 3,280,896 |
| Bank codes | 52,494,336 |
| Train terms | 37,748,736 |
| Recipient terms | 14,745,600 |
| Train prices | 1,179,648 |
| Grid prices | 460,800 |
| Trace prices | 460,800 |
| Winner checks | 28,800 |
| Private terms | 460,800 |
| Change ticks | 3,230,496 |
| Scheduled parent ticks | 103,375,872 |
| Greedy check ticks | 2,359,296 |
| Fit prices | 59,904 |
| Fits | 324 |
| Permutations | 144 |
| External prices | 54,835,200 |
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
