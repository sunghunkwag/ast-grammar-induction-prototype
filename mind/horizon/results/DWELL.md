# How much does free switch timing buy?

This [post hoc calculation](../DWELL.md) gives the judge all answers and allows switches between any of the 135 original foreign forecasts. Each expert keeps its own history. The first and last spans may be short. Only the spacing between switches is constrained. Even 1,600 permits a single change.

With switches at least eight ticks apart the upper bound is **1.4211826%** of the original charge. With spacing 16 it is **0.6170881%**, compared with 0.3894342% when the boundaries are also fixed. The largest tested spacing reaching 2% lies between 5 and 5 ticks. No routing cost is charged. This is an upper limit for choosing one of these issued codes at a time. New codes, mixtures and changes to memory are outside the comparison. Timing chosen with answers is unavailable to a learner.

## Charged savings with free whole-query fallback

Both limits enclose the optimum with answer access. Omission ranges show the upper limits with one destination removed from scoring. The nine queries repeat across all 16 seeds. The last two rows reproduce [fixed envelopes](CAPACITY.md).

| Minimum spacing | Lower % | Upper % | Omit one home % | 2% with answers |
|---|---:|---:|---:|---|
| 1 | 4.584400228 | 4.584400258 | [4.1459117, 5.1006641] | reaches |
| 2 | 3.489491633 | 3.489491663 | [3.1376368, 3.8965032] | reaches |
| 3 | 2.858469260 | 2.858469286 | [2.5518896, 3.1978528] | reaches |
| 4 | 2.425821269 | 2.425821296 | [2.1529057, 2.7138369] | reaches |
| 5 | 2.078241779 | 2.078241806 | [1.8326415, 2.3249896] | reaches |
| 6 | 1.804091882 | 1.804091909 | [1.5736878, 2.0182901] | below |
| 7 | 1.609933278 | 1.609933305 | [1.3980408, 1.8010792] | below |
| 8 | 1.421182592 | 1.421182618 | [1.2256599, 1.5899184] | below |
| 9 | 1.244540338 | 1.244540364 | [1.0576550, 1.3923035] | below |
| 10 | 1.088569040 | 1.088569067 | [0.9128083, 1.2200015] | below |
| 11 | 0.986847216 | 0.986847240 | [0.8273203, 1.1078440] | below |
| 12 | 0.890571085 | 0.890571109 | [0.7419899, 0.9997635] | below |
| 13 | 0.822857518 | 0.822857541 | [0.6858491, 0.9237476] | below |
| 14 | 0.761949924 | 0.761949944 | [0.6345073, 0.8583737] | below |
| 15 | 0.700004013 | 0.700004033 | [0.5793117, 0.7885886] | below |
| 16 | 0.617088084 | 0.617088104 | [0.5055615, 0.6951798] | below |
| 32 | 0.148621686 | 0.148621699 | [0.1075457, 0.1685550] | below |
| 64 | 0.000000000 | 0.000000000 | [0.0000000, 0.0000000] | below |
| 128 | 0.000000000 | 0.000000000 | [0.0000000, 0.0000000] | below |
| 256 | 0.000000000 | 0.000000000 | [0.0000000, 0.0000000] | below |
| 512 | 0.000000000 | 0.000000000 | [0.0000000, 0.0000000] | below |
| 1024 | 0.000000000 | 0.000000000 | [0.0000000, 0.0000000] | below |
| 1600 | 0.000000000 | 0.000000000 | [0.0000000, 0.0000000] | below |
| Fixed 16 | 0.389434208 | 0.389434225 | [0.3060627, 0.4416655] | below |
| Never switch | 0.000000000 | 0.000000000 | [0.0000000, 0.0000000] | below |

## Sensitivity to destination

Largest tested spacing in ticks at which the oracle can still recover 2%. A zero means none. The [receipt](dwell.json) includes the full curves.

| Omitted home | Lower | Upper |
|---|---:|---:|
| None | 5 | 5 |
| Speech | 4 | 4 |
| ECG | 5 | 5 |
| EEG | 4 | 4 |
| Weather | 5 | 5 |
| Microscopy | 6 | 6 |
| Astronomy | 5 | 5 |
| Seismogram | 5 | 5 |
| Satellite | 5 | 5 |
| Multilingual | 5 | 5 |

## Verification

The first calculation tracks the least price of each possible ending trajectory eligible for a switch. The second considers every allowed start using the running minimum of prefix differences. The terminal span is unrestricted. Adjacent uses of one trajectory can always be merged. Both calculations agreed on all 414 integer optima across 23 spacings, nine queries and both directions of rounding. The bounds use units of 2⁻⁴⁰ bit with an additional millionth of a bit per query in each direction. Exact fractions decide the comparisons.

The replay checked 1,944,000 forecasts against the original digests and recomputed the four envelopes. This took 23.380 CPU seconds over 23.768 elapsed seconds including both calculations. Public replay checks the archived prices against the original controls and recomputes every charged interval. Repeating the optimization needs private data.
