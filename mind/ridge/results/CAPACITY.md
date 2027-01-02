# Could changing precisions more often reach the threshold?

The replay leaves at most **0.029653%** charged savings with two revisions and **2.350439%** with free per-bit choices under the wire allowance. Both limits grant access to answers.

## Why fixed settings cannot qualify

Uniform starts with equal weights on the 17 regression trajectories at each position. Its ideal likelihood there is at least one seventeenth of any one trajectory's likelihood. For a width of at most 17 positions, a fixed table can therefore save at most 17 log₂17 bits before rounding. The comparison survives the common mixture of widths. Allow one code unit of error on outcomes with codes of at least 512, once inside Uniform and once at the output of each predictor. The [registered bound](../REPLAY.md) is

    17 log₂17 + 4,800 log₂(513/512) + 0.002 < 83.002 bits per visit.

Even dividing by just the fixed charge of 5,504 + 51,200 / 65,536 bits gives less than 1.508%. Base already contains Uniform. This argument closed the fixed family before the replay. All measurements here reuse the spent Partial queries. No answer-dependent choice or exploratory diagnostic can qualify a learner.

## Charged savings with free fallback

Give each query and width its own table. Fixed chooses one setting per position in hindsight. Allow two revisions with a new table after bytes 25 and 100. Free chooses again on every bit. Each choice reads the 17 original private regression trajectories without changing their histories. Allow the cheapest width and fallback to the cheapest of 233 complete Base paths on each visit. Omission removes a destination from scoring only.

| Omit | Fixed ideal | Fixed wire | Two revisions ideal | Two revisions wire | Free ideal | Free wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.007762% | 0.015194% | 0.022288% | 0.029653% | 2.300709% | 2.350439% |
| Speech | 0.008768% | 0.017163% | 0.025176% | 0.033496% | 2.268258% | 2.316565% |
| ECG | 0.008692% | 0.017014% | 0.024957% | 0.033205% | 2.389462% | 2.440771% |
| EEG | 0.008721% | 0.017070% | 0.025039% | 0.033314% | 2.263471% | 2.313731% |
| Weather | 0.008695% | 0.017020% | 0.024966% | 0.033217% | 2.347393% | 2.397599% |
| Microscopy | 0.008677% | 0.016985% | 0.024915% | 0.033148% | 2.571858% | 2.627450% |
| Astronomy | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 2.243284% | 2.292443% |
| Seismogram | 0.008802% | 0.017229% | 0.025273% | 0.033626% | 2.120956% | 2.166979% |
| Satellite | 0.008751% | 0.017129% | 0.025126% | 0.033429% | 2.132437% | 2.180272% |
| Multilingual | 0.008750% | 0.017127% | 0.025124% | 0.033427% | 2.365145% | 2.413942% |

**Fixed** permits at most 0.015194% charged savings overall under the wire allowance. The allowance falls below 2% overall and in all nine omissions.

**Two revisions** permits at most 0.029653% charged savings overall under the wire allowance. The allowance falls below 2% overall and in all nine omissions.

**Free per bit** permits at most 2.350439% charged savings overall under the wire allowance. The overall allowance reaches 2%, leaving the possibility open.

These are upper limits on possible savings for these queries. Even a limit above 2% cannot demonstrate that any causal rule can identify the useful settings. The omissions measure sensitivity to individual homes. The same nine queries recur across seeds.

## Minimum ideal costs by home

Lower bounds on bits per query include all opening bits and incomplete tails. The integer logarithm enclosures round downward in units of 10⁻¹² bits.

| Home | Fixed | Two revisions | Free |
| --- | ---: | ---: | ---: |
| Speech | 1156.551467 | 1145.489256 | 909.524840 |
| ECG | 681.833594 | 668.293760 | 506.775028 |
| EEG | 837.489949 | 825.193368 | 649.570192 |
| Weather | 811.770753 | 793.551892 | 638.758426 |
| Microscopy | 604.162642 | 595.947845 | 453.248242 |
| Astronomy | 970.855752 | 962.156115 | 790.935547 |
| Seismogram | 1552.830260 | 1522.212854 | 1196.595828 |
| Satellite | 1258.668166 | 1240.751425 | 953.338117 |
| Multilingual | 1065.547191 | 1055.394812 | 840.344161 |

## Rounding assumptions

The exact Bayesian mixture likelihood cannot exceed the best member likelihood. The [wire allowance](../../partial/CAPACITY.md) multiplies the lower cost bound by 219/220 and subtracts 0.038 bits per query. The required probability floor of 2⁻¹¹ follows from the minimum code of 512 on the 65,536 grid. The one-unit error tolerance is checked on actual mixtures by exact integer likelihood products. It remains an assumption for hypothetical policies. New feature histories and new forecasts fall outside these limits.

[Calculation](../capacity.py) · [Aggregate costs](diagnostic.npz) · [Replay](EVENTS.md)
