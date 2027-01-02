# Does the answer-aware gain require transfer?

Private paths alone gave **2.154869%** charged room with access to every answer. Adding Pulse after Local contributed **0.278576 percentage points**. Normalizing the two maxima for the full menu left **0.000000%**. This [post hoc diagnostic](../ATTRIBUTION.md) cannot qualify a learner.

| Cumulative menu | With answers | Added points | Normalized | Log penalty | Measured penalty |
| --- | ---: | ---: | ---: | ---: | ---: |
| Private | 2.1548691% | — | 0.0000000% | 2.4841923 | 2.4841920 |
| Add Local | 2.9578926% | +0.8030235 | 0.0000000% | 2.8251977 | 2.8251975 |
| Add Pulse | 3.2364687% | +0.2785760 | 0.0000000% | 2.9363555 | 2.9363554 |
| Add interventions | 3.4941312% | +0.2576625 | 0.0000000% | 3.0960906 | 3.0960907 |

Private includes Replay, Fixed, Scratch, Tied, Level and Blend. Local adds the destination's earlier training. Pulse adds the paired foreign fit. The five interventions complete the 13-path menu. Each answer-aware price uses the maximum probability of the observed outcome at each tick. A larger menu can increase this quantity simply by offering more extreme forecasts.

The two outcome maxima usually sum to more than one. Dividing by that sum costs its base-two logarithm in bits before wire rounding. The last two columns compare this penalty and the realized increase in raw bits per byte before fallback. Normalization is one admissible forecast and gives no ceiling on causal mixing.

## Charged savings after each omission

Each pair shows the answer-aware and normalized results in percent with free whole-query fallback to the best of 377 earlier alternatives.

| Omitted | Private | Add Local | Add Pulse | Add interventions |
| --- | ---: | ---: | ---: | ---: |
| None | 2.154869 / 0.000000 | 2.957893 / 0.000000 | 3.236469 / 0.000000 | 3.494131 / 0.000000 |
| Speech | 1.935160 / 0.000000 | 2.804376 / 0.000000 | 3.065873 / 0.000000 | 3.311769 / 0.000000 |
| ECG | 2.311390 / 0.000000 | 3.066977 / 0.000000 | 3.366963 / 0.000000 | 3.647611 / 0.000000 |
| EEG | 2.241744 / 0.000000 | 3.033121 / 0.000000 | 3.286198 / 0.000000 | 3.559728 / 0.000000 |
| Weather | 2.252146 / 0.000000 | 2.984769 / 0.000000 | 3.288173 / 0.000000 | 3.567672 / 0.000000 |
| Microscopy | 2.410124 / 0.000000 | 3.219469 / 0.000000 | 3.525886 / 0.000000 | 3.788617 / 0.000000 |
| Astronomy | 2.056599 / 0.000000 | 2.903473 / 0.000000 | 3.145691 / 0.000000 | 3.372936 / 0.000000 |
| Seismogram | 2.075343 / 0.000000 | 2.964157 / 0.000000 | 3.233237 / 0.000000 | 3.493131 / 0.000000 |
| Satellite | 1.999576 / 0.000000 | 2.676177 / 0.000000 | 2.971467 / 0.000000 | 3.205767 / 0.000000 |
| Multilingual | 2.107204 / 0.000000 | 2.965178 / 0.000000 | 3.240962 / 0.000000 | 3.495897 / 0.000000 |

The [receipt](attribution.json) stores 576 price sums as integer bits plus remainders at 2⁻⁴⁹ precision and 288 log penalties. Two calculations checked 460,800 menu ticks each. The full answer-aware prices match [the earlier bounds](PAIRING.md). Private recomputation needs the corresponding query receipts. This check took 4.762 CPU seconds over 4.785 elapsed seconds.
