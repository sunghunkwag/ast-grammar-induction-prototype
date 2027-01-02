# How far could perfect program editing go?

**The depth-three upper estimate is below 2%. Omit this family.** The judge granted advance knowledge of the complete query and free independent schedules for all 16 widths. The primary ceiling saved at most 0.000000 bits out of 959,601.435919 charged bits across 144 visits, or 0.00000000% before allowing for additional search or training. Display values are rounded. This [registered calculation](../SCREEN.md) reuses the nine previously examined [Set queries](../../setread/SCREEN.md). It cannot qualify a learner.

## Upper estimates of charged savings

Each visit receives the cheaper of the grammar price floor and the lowest complete query cost among the original 299 paths. The denominator includes the original column-zero loss plus 5,504 + 51,200 / 65,536 bits per visit. Each omission removes that destination’s prices from both totals. Repeating the same nine floors across 16 seeds provides no independent replication.

| Omitted | Root | Depth ≤1 | Depth ≤2 | Depth ≤3 | Free blocks |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01512904% |
| Speech | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01712883% |
| ECG | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01696741% |
| EEG | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01699608% |
| Weather | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% |
| Microscopy | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01692530% |
| Astronomy | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01702099% |
| Seismogram | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01715816% |
| Satellite | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01704360% |
| Multilingual | 0.00000000% | 0.00000000% | 0.00000000% | 0.00000000% | 0.01698400% |

## Lower bounds on complete query cost

All values use bits for 200 bytes. The reference averages the cheapest original path for each seed. Fallback is applied separately for each seed before summing savings.

| Destination | Reference | Root | Depth ≤1 | Depth ≤2 | Depth ≤3 | Free blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 1205.690945 | 1607.294999 | 1446.224812 | 1399.631593 | 1387.311841 | 1334.932589 |
| ECG | 661.881471 | 1098.394411 | 895.937866 | 833.757270 | 816.381865 | 766.115733 |
| EEG | 793.464593 | 1515.724234 | 1137.191814 | 1002.177625 | 946.899362 | 871.676366 |
| Weather | 803.236291 | 832.146779 | 825.519050 | 823.073578 | 820.931460 | 794.162635 |
| Microscopy | 339.268227 | 1403.621720 | 1018.381608 | 852.003699 | 804.163716 | 684.761125 |
| Astronomy | 918.938672 | 1010.506128 | 970.344441 | 959.855206 | 956.167160 | 925.074676 |
| Seismogram | 1437.315784 | 1596.051916 | 1579.708313 | 1572.984506 | 1571.507913 | 1520.766251 |
| Satellite | 1062.694663 | 1349.032871 | 1283.017535 | 1229.557233 | 1209.383413 | 1163.307303 |
| Multilingual | 761.448984 | 1100.480267 | 1053.699410 | 1019.615484 | 994.312241 | 957.895129 |

## Why the bound holds

Each width has 585 programs. The judge prices every block under every program using counts from the entire disclosed prefix. Promotion timing therefore cannot change a program’s forecasts. There are twelve 128-bit blocks and one 64-bit tail. Start at root. Each boundary permits staying or adding one of eight children, even without proposal or validation. For k edits there are C(12,k) × 8ᵏ schedules. Through depth three the cumulative counts per width are 1, 97, 4,321, 116,961. These count instructions including aliases. Free blocks may instead use any program on every block including the first. Only depth three under extension controls the capacity decision.

Use exact products of integer outcome codes. For each node the best prefix product equals its current block product times the larger preceding product at that node or its parent, with zero for unreachable states. A backward recursion independently checks each depth cap by starting at the last block and considering staying or moving to each child. For free blocks take the product of the largest block products.

The exact Bayesian mixture likelihood telescopes to the mean of the sixteen width likelihoods, even when edits depend on observations. Let S be the sum of maximum width products. The ideal mixed cost is at least log₂(16 × 65536¹⁶⁰⁰ / S). With mixture error bounded by one code and outcome codes at least 512, the emitted likelihood can grow by a factor of at most 513/512 per bit. Subtract 1,600 log₂(513/512) and 0.002 bits, then clamp at zero. Conservative price floors and exact rational arithmetic protect the threshold comparison.

Across nine queries this prices 134,784,000 program ticks in 1,095,120 block products. No chosen schedules or answers enter the learner. This sample-specific result leaves different edit clocks, history updates, grammars and width rules open.
