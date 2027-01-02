# Would two revisions suffice?

With free fallback the fixed grid permits **at most 0.000000%** charged savings under the rounding assumption. Two revisions stayed below 2% overall and under all nine omissions. Only the primary causal fit can qualify for implementation.

Allow separate hindsight actions for each query, width and context cell. Fixed chooses once. Two revisions also allows replacements after bytes 25 and 100. Free chooses anew for each bit. All three use the original private histories and identical 17 possible actions. The comparator is the cheapest of 220 complete Base trajectories on each visit. Omission removes a destination only from scoring.

| Omit | Fixed ideal | Fixed wire | Two revisions ideal | Two revisions wire | Free ideal | Free wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.278390% | 1.332767% |
| Speech | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.132457% | 1.185927% |
| ECG | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.331135% | 1.387254% |
| EEG | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.242016% | 1.296918% |
| Weather | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.379907% | 1.434510% |
| Microscopy | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.429054% | 1.489840% |
| Astronomy | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.275279% | 1.328838% |
| Seismogram | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.145584% | 1.196040% |
| Satellite | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.135670% | 1.188036% |
| Multilingual | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 1.431171% | 1.484214% |

## Minimum ideal costs by home

Lower limits on bits per query from the best width after seeing all outcomes. The window and action sums include the entire first word and any incomplete tail.

| Home | Fixed | Two revisions | Free |
| --- | ---: | ---: | ---: |
| Speech | 1114.613490 | 1103.835403 | 919.601042 |
| ECG | 679.400498 | 671.034091 | 552.999944 |
| EEG | 868.424306 | 856.053047 | 717.306304 |
| Weather | 877.539918 | 870.939132 | 733.763523 |
| Microscopy | 461.435832 | 460.056075 | 395.522171 |
| Astronomy | 997.565916 | 992.335948 | 888.268581 |
| Seismogram | 1605.272405 | 1598.648520 | 1293.722734 |
| Satellite | 1276.760036 | 1265.073735 | 1036.075845 |
| Multilingual | 1197.984133 | 1183.201159 | 956.399432 |

## Assumptions

A Bayesian mixture with exact final outputs cannot beat the best member in likelihood. The wire column requires final output within one unit of the exact posterior mean on the 65,536 grid. The check passed on all 129,600 paired and final chronological query decisions. For unobserved policies this remains an assumption. The [derivation](../CAPACITY.md) uses the KT count limit and a uniform allowance of 0.038 bits per query after multiplying each ideal cost by 219/220. No bound here applies to changing the context histories or adding new candidate forecasts.

[Calculation](../capacity.py) · [Aggregate costs](diagnostic.npz) · [Replay](EVENTS.md)
