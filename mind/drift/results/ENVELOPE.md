# Selecting among the 135 transferred filters

## What can selection among Gaussian policies recover?

The [registered diagnostic](../SCREEN.md) reuses the 135 foreign policies for each destination, including eight single segments and 127 even subsets. Each policy retains its own private readouts and width mixture. The judge chooses the best policy over a whole query, separately over bytes 1–25, 26–100 and 101–200, or after seeing each bit. All three choices use hindsight. The normalized distribution uses both possible outcomes before disclosure. Its fallback still uses hindsight.

Savings use the cheaper of each complete diagnostic trajectory and the best complete Base trajectory from columns 0–272 per visit. Divide by pooled column-zero query loss plus 5,504.78125 bits per visit. Extra credit is the difference between bit and normalized savings after that fallback, in percentage points. Omissions exclude destinations from scoring and keep the donor histories fixed.

| Omitted | Whole | Three windows | Bit | Normalized | Extra credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| Speech | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| ECG | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| EEG | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| Weather | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| Microscopy | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| Astronomy | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| Seismogram | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| Satellite | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |
| Multilingual | 0.000000% | 0.000000% | 0.000000% | 0.000000% | 0.000000 |

### What costs disappear with access to answers?

Let M₀ and M₁ be the largest available codes for zero and one. Their sum T can exceed 65,536. At the observed outcome the free price equals the normalized price −log₂(M_actual / T) minus the extra log mass log₂(T / 65,536). Only the normalized term prices a proper distribution. The two terms below precede Base fallback. Fallback can absorb part or all of the apparent gain.

Raw costs and extra mass use bits per byte. Whole best and worst keep the same policy across all three windows. Window best and worst may change at both boundaries. Spread counts the fraction of bits where the policies disagree on the final code.

| Destination | Bytes | Whole best | Window best | Bit | Normalized | Extra mass | Whole worst | Window worst | Spread |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 1–200 | 5.356253 | 5.349133 | 5.198647 | 5.372495 | 0.173847 | 5.399953 | 5.406949 | 97.139% |
| All | 1–25 | 5.627456 | 5.610396 | 5.396871 | 5.697815 | 0.300944 | 5.749127 | 5.763442 | 99.000% |
| All | 26–100 | 5.304042 | 5.299221 | 5.114707 | 5.311219 | 0.196512 | 5.343330 | 5.347948 | 99.926% |
| All | 101–200 | 5.327611 | 5.321251 | 5.212047 | 5.337121 | 0.125074 | 5.355127 | 5.362078 | 94.583% |
| Speech | 1–200 | 7.146717 | 7.146717 | 6.970003 | 7.167173 | 0.197170 | 7.254588 | 7.254588 | 99.875% |
| Speech | 1–25 | 7.436582 | 7.436582 | 7.135972 | 7.472985 | 0.337013 | 7.595884 | 7.595884 | 99.000% |
| Speech | 26–100 | 7.740321 | 7.740321 | 7.481132 | 7.774410 | 0.293278 | 7.947587 | 7.947587 | 100.000% |
| Speech | 101–200 | 6.629047 | 6.629047 | 6.545164 | 6.635293 | 0.090129 | 6.649516 | 6.649516 | 100.000% |
| ECG | 1–200 | 3.990132 | 3.969954 | 3.822366 | 4.001588 | 0.179222 | 4.009179 | 4.028349 | 99.875% |
| ECG | 1–25 | 4.007689 | 3.992666 | 3.822741 | 4.192033 | 0.369293 | 4.259298 | 4.259298 | 99.000% |
| ECG | 26–100 | 4.031099 | 4.028808 | 3.841599 | 4.043383 | 0.201784 | 4.044425 | 4.044425 | 100.000% |
| ECG | 101–200 | 3.955018 | 3.920134 | 3.807848 | 3.922631 | 0.114784 | 3.920216 | 3.958555 | 100.000% |
| EEG | 1–200 | 4.509505 | 4.504356 | 4.352368 | 4.547681 | 0.195314 | 4.551760 | 4.556520 | 99.875% |
| EEG | 1–25 | 4.794075 | 4.789305 | 4.530383 | 4.914650 | 0.384267 | 4.950010 | 4.955832 | 99.000% |
| EEG | 26–100 | 4.822879 | 4.810778 | 4.598695 | 4.819443 | 0.220748 | 4.815502 | 4.826026 | 100.000% |
| EEG | 101–200 | 4.203332 | 4.203302 | 4.123118 | 4.252118 | 0.129000 | 4.254391 | 4.254562 | 100.000% |
| Weather | 1–200 | 4.410516 | 4.408978 | 4.246357 | 4.438303 | 0.191946 | 4.443789 | 4.445885 | 99.875% |
| Weather | 1–25 | 5.222444 | 5.222444 | 4.975400 | 5.342118 | 0.366718 | 5.394893 | 5.394893 | 99.000% |
| Weather | 26–100 | 5.014951 | 5.014951 | 4.791076 | 5.040968 | 0.249893 | 5.049159 | 5.049159 | 100.000% |
| Weather | 101–200 | 3.754208 | 3.751132 | 3.655556 | 3.760350 | 0.104794 | 3.751986 | 3.756178 | 100.000% |
| Microscopy | 1–200 | 3.443554 | 3.443554 | 3.347493 | 3.486373 | 0.138879 | 3.505979 | 3.506530 | 93.250% |
| Microscopy | 1–25 | 4.621852 | 4.621852 | 4.443153 | 4.750996 | 0.307843 | 4.795046 | 4.795046 | 99.000% |
| Microscopy | 26–100 | 3.519892 | 3.519892 | 3.408924 | 3.544778 | 0.135854 | 3.561474 | 3.562943 | 100.000% |
| Microscopy | 101–200 | 3.091726 | 3.091726 | 3.027506 | 3.126413 | 0.098907 | 3.142092 | 3.142092 | 86.750% |
| Astronomy | 1–200 | 4.877692 | 4.877085 | 4.807661 | 4.882090 | 0.074429 | 4.888969 | 4.889304 | 86.812% |
| Astronomy | 1–25 | 6.156692 | 6.156692 | 6.007015 | 6.175813 | 0.168798 | 6.204066 | 6.204066 | 99.000% |
| Astronomy | 26–100 | 4.739203 | 4.737583 | 4.668071 | 4.742233 | 0.074162 | 4.741111 | 4.742005 | 100.000% |
| Astronomy | 101–200 | 4.661809 | 4.661809 | 4.612515 | 4.663551 | 0.051036 | 4.671089 | 4.671089 | 73.875% |
| Seismogram | 1–200 | 8.109487 | 8.098611 | 7.797057 | 8.104501 | 0.307443 | 8.144713 | 8.156737 | 99.875% |
| Seismogram | 1–25 | 8.288613 | 8.286268 | 8.037050 | 8.334711 | 0.297661 | 8.459881 | 8.470038 | 99.000% |
| Seismogram | 26–100 | 8.153013 | 8.126532 | 7.770336 | 8.109319 | 0.338982 | 8.130220 | 8.158897 | 100.000% |
| Seismogram | 101–200 | 8.032061 | 8.030755 | 7.757100 | 8.043335 | 0.286235 | 8.076791 | 8.076791 | 100.000% |
| Satellite | 1–200 | 6.027372 | 6.011017 | 5.882672 | 6.033350 | 0.150678 | 6.089969 | 6.104076 | 99.625% |
| Satellite | 1–25 | 3.755044 | 3.624203 | 3.554756 | 3.738643 | 0.183887 | 3.647233 | 3.760087 | 99.000% |
| Satellite | 26–100 | 3.864113 | 3.864113 | 3.749880 | 3.865998 | 0.116118 | 3.898022 | 3.898022 | 99.333% |
| Satellite | 101–200 | 8.217899 | 8.217899 | 8.064244 | 8.232540 | 0.168296 | 8.344613 | 8.344613 | 100.000% |
| Multilingual | 1–200 | 5.691305 | 5.681923 | 5.561850 | 5.691392 | 0.129542 | 5.710631 | 5.720557 | 95.188% |
| Multilingual | 1–25 | 6.364114 | 6.363553 | 6.065368 | 6.358384 | 0.293016 | 6.435836 | 6.435836 | 99.000% |
| Multilingual | 26–100 | 5.850907 | 5.850006 | 5.722650 | 5.860440 | 0.137790 | 5.902466 | 5.902466 | 100.000% |
| Multilingual | 101–200 | 5.403401 | 5.385454 | 5.315370 | 5.397858 | 0.082488 | 5.385454 | 5.405304 | 90.625% |

The judge examines 1,944,000 already mixed codes from 1,215 trajectories over 14,400 query positions. Reusing the same forecasts over 16 seeds adds no independent data. It compares exact integer likelihood products and rounds 48-digit log prices down to conservative binary64 endpoints. The first four savings columns give upper estimates before display rounding. Their difference for extra credit is descriptive. This analysis requires no extra fits or native interactions. The charged comparison waives policy selection, additional inference and storage.

The per-bit result bounds selection among these fixed forecasts. It cannot qualify a learner, show that the choices can be learned in advance or exclude a model that changes its readout history.
