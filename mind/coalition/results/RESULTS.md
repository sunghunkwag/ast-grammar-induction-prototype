# Source sharing results

See the [study](../README.md) for definitions. All percentages use the original charged denominator. Positive savings favor the first procedure. The omission range drops each destination once from the final aggregate. The paired 95% Student intervals describe seed variation conditional on these nine streams. Seed variation in a comparison of two deterministic retrieval paths comes only from the native charge denominator. The omission range gives a more informative sensitivity check in that case.

## Hindsight

| Comparison | Savings | Seed interval | Omission range |
| --- | ---: | ---: | ---: |
| Additional subsets vs reference | +0.09530% | [+0.09108, +0.09952] | [+0.06873, +0.10802] |
| Additional subsets vs matched shuffle | +0.09530% | [+0.09108, +0.09952] | [+0.06873, +0.10802] |
| Matched shuffle vs reference | +0.00000% | [+0.00000, +0.00000] | [+0.00000, +0.00000] |
| Additional subsets vs pool | +1.33459% | [+1.27142, +1.39749] | [+1.23264, +1.47467] |
| Additional subsets vs delayed AdaGrad | +0.75117% | [+0.65984, +0.84220] | [+0.67906, +0.82735] |
| Eight foreign vs all nine sources | -0.09609% | [-0.09615, -0.09602] | [-0.10960, -0.07063] |
| Eight foreign vs destination alone | -0.42245% | [-0.42272, -0.42218] | [-0.55380, -0.27073] |
| Retrieval alone, subsets vs reference | +0.10381% | [+0.10375, +0.10388] | [+0.07826, +0.11766] |

## Earlier support only

| Comparison | Savings | Seed interval | Omission range |
| --- | ---: | ---: | ---: |
| Additional subsets vs reference | +0.09213% | [+0.07480, +0.10945] | [+0.01941, +0.11210] |
| Additional subsets vs matched shuffle | +0.09213% | [+0.07480, +0.10945] | [+0.01941, +0.11210] |
| Additional subsets vs native selection | +0.57622% | [+0.48328, +0.66884] | [+0.48763, +0.64622] |
| Additional subsets vs pool | +1.15964% | [+1.08837, +1.23063] | [+1.04217, +1.28016] |
| Additional subsets vs delayed AdaGrad | +0.57622% | [+0.48328, +0.66884] | [+0.48763, +0.64622] |
| Retrieval alone, subsets vs reference | +0.15682% | [+0.15672, +0.15692] | [+0.09329, +0.18994] |
| Eight foreign vs all nine sources | -0.09609% | [-0.09615, -0.09602] | [-0.10960, -0.07063] |
| Eight foreign vs destination alone | -0.41980% | [-0.42007, -0.41953] | [-0.55191, -0.26773] |
| Eight foreign vs private metric | +0.12265% | [+0.12257, +0.12273] | [+0.02832, +0.21555] |
| Eight foreign vs uniform metric | +1.37098% | [+1.37011, +1.37186] | [+1.29567, +1.53676] |
| Eight foreign vs pool | +0.57668% | [+0.51299, +0.64011] | [+0.45693, +0.70036] |
| Eight foreign vs delayed AdaGrad | -0.00673% | [-0.09883, +0.08505] | [-0.07977, +0.10470] |

## Per-home comparisons

The first column is the gate in hindsight. The remaining columns use only the earlier support, with a separate choice for every home. The retrieval-only comparison removes the native paths from both sides.

| Home | Opportunity | Subsets vs reference | Retrieval only, subsets vs reference | Eight foreign vs nine |
| --- | ---: | ---: | ---: | ---: |
| Speech | +0.00000% | +0.00000% | +0.00000% | -0.09718% |
| ECG | +0.04488% | +0.00000% | +0.00000% | -0.10461% |
| EEG | +0.00000% | +0.00000% | +0.00000% | -0.30515% |
| Weather | +0.31627% | +0.69682% | +0.68513% | +0.01631% |
| Microscopy | +0.06225% | +0.05990% | +0.13691% | -0.19510% |
| Astronomy | +0.00000% | -0.06639% | -0.10607% | +0.00822% |
| Seismogram | +0.00000% | +0.00000% | +0.00000% | -0.02958% |
| Satellite | +0.15079% | +0.03299% | +0.08014% | -0.08812% |
| Multilingual | +0.28857% | +0.12940% | +0.62967% | -0.08206% |

## Private retrieval without the native readout

Raw bits per byte at the 200-byte endpoint. Lower is better. Each column uses an earlier support to choose its kernel. Only the two searches can also change their membership choice, including the choice of uniform or private retrieval. Each home has only one distinct retrieval result per column across all seeds.

| Home | Private | Uniform | Destination | All nine | Eight foreign | Reference search | Full search |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 7.20910 | 7.77156 | 6.85615 | 7.37368 | 7.40750 | 7.02365 | 7.02365 |
| ECG | 4.35027 | 4.86748 | 4.03018 | 4.19103 | 4.22461 | 3.89142 | 3.89142 |
| EEG | 4.87620 | 5.53333 | 4.65163 | 4.98580 | 5.08560 | 4.53604 | 4.53604 |
| Weather | 4.48922 | 4.98969 | 4.39258 | 4.35875 | 4.35347 | 4.38600 | 4.16441 |
| Microscopy | 4.20621 | 4.63682 | 3.94090 | 4.02969 | 4.09107 | 3.82856 | 3.78549 |
| Astronomy | 5.96591 | 6.24402 | 5.88415 | 5.67492 | 5.67215 | 5.63540 | 5.67116 |
| Seismogram | 7.85092 | 7.93913 | 7.80927 | 7.88310 | 7.89359 | 7.85092 | 7.85092 |
| Satellite | 6.80867 | 7.23678 | 6.64150 | 6.68448 | 6.71479 | 6.71479 | 6.68723 |
| Multilingual | 6.46050 | 6.75941 | 6.37626 | 6.37651 | 6.40467 | 6.39227 | 6.17624 |
| All | 5.80189 | 6.21980 | 5.62029 | 5.72866 | 5.76083 | 5.58434 | 5.53184 |

## Work

| Item | Count |
| --- | ---: |
| Native steps including restart | 29,624,064 |
| Distinct distance schedules summed across destinations | 4,545 |
| Distinct retrieval trajectories summed across fragments | 290,190 |
| Eligible historical pairs | 11,627,928,000 |
| Distances including vectorized padding | 13,075,056,000 |
| Weighted histogram terms | 59,804,928,000 |
| Retrieval forecasts | 465,408,000 |
| CPU seconds | 1074.89 |
| Elapsed seconds | 291.24 |
