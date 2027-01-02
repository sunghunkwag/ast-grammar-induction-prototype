# Selecting among 135 transferred set functions

## What can selection among sets of examples recover?

The [registered diagnostic](../SCREEN.md) reuses the 135 foreign policies for each destination, including eight single segments and 127 even subsets. Each policy retains its own private readouts and width mixture. The judge chooses the best policy over a whole query, separately over bytes 1–25, 26–100 and 101–200, or after seeing each bit. All three choices use hindsight. The normalized distribution uses both possible outcomes before disclosure. Its fallback still uses hindsight.

Savings use the cheaper of each complete diagnostic trajectory and the best complete Base trajectory from columns 0–290 per visit. Divide by pooled column-zero query loss plus 5,504.78125 bits per visit. Extra credit is the difference between bit and normalized savings after that fallback, in percentage points. Omissions exclude destinations from scoring and keep the donor histories fixed.

| Omitted | Whole | Three windows | Bit | Normalized | Extra credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0.000000% | 0.000000% | 0.738288% | 0.000000% | 0.738288 |
| Speech | 0.000000% | 0.000000% | 0.835877% | 0.000000% | 0.835877 |
| ECG | 0.000000% | 0.000000% | 0.828000% | 0.000000% | 0.828000 |
| EEG | 0.000000% | 0.000000% | 0.785635% | 0.000000% | 0.785635 |
| Weather | 0.000000% | 0.000000% | 0.769960% | 0.000000% | 0.769960 |
| Microscopy | 0.000000% | 0.000000% | 0.825944% | 0.000000% | 0.825944 |
| Astronomy | 0.000000% | 0.000000% | 0.677593% | 0.000000% | 0.677593 |
| Seismogram | 0.000000% | 0.000000% | 0.485185% | 0.000000% | 0.485185 |
| Satellite | 0.000000% | 0.000000% | 0.604844% | 0.000000% | 0.604844 |
| Multilingual | 0.000000% | 0.000000% | 0.828809% | 0.000000% | 0.828809 |

### What costs disappear with access to answers?

Let M₀ and M₁ be the largest available codes for zero and one. Their sum T can exceed 65,536. At the observed outcome the free price equals the normalized price −log₂(M_actual / T) minus the extra log mass log₂(T / 65,536). Only the normalized term prices a proper distribution. The two terms below precede Base fallback. Fallback can absorb part or all of the apparent gain.

Raw costs and extra mass use bits per byte. Whole best and worst keep the same policy across all three windows. Window best and worst may change at both boundaries. Spread counts the fraction of bits where the policies disagree on the final code.

| Destination | Bytes | Whole best | Window best | Bit | Normalized | Extra mass | Whole worst | Window worst | Spread |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 1–200 | 5.386696 | 5.375930 | 4.423610 | 5.477393 | 1.053783 | 5.755372 | 5.766713 | 89.403% |
| All | 1–25 | 5.483033 | 5.459663 | 4.823396 | 5.609677 | 0.786281 | 5.734686 | 5.804562 | 98.611% |
| All | 26–100 | 5.550864 | 5.545262 | 4.527572 | 5.627442 | 1.099869 | 5.909353 | 5.910708 | 89.481% |
| All | 101–200 | 5.239485 | 5.227997 | 4.245692 | 5.331786 | 1.086094 | 5.645058 | 5.649255 | 87.042% |
| Speech | 1–200 | 7.256516 | 7.254256 | 6.359512 | 7.340825 | 0.981313 | 7.775135 | 7.775135 | 97.375% |
| Speech | 1–25 | 7.079711 | 7.079711 | 6.401680 | 7.122337 | 0.720657 | 7.533537 | 7.533537 | 99.000% |
| Speech | 26–100 | 7.126352 | 7.120326 | 6.197667 | 7.197334 | 0.999667 | 7.443426 | 7.443426 | 98.500% |
| Speech | 101–200 | 7.398340 | 7.398340 | 6.470354 | 7.503066 | 1.032711 | 8.084317 | 8.084317 | 96.125% |
| ECG | 1–200 | 4.230376 | 4.230376 | 3.512193 | 4.330663 | 0.818470 | 4.618206 | 4.640714 | 73.188% |
| ECG | 1–25 | 3.625603 | 3.625603 | 3.258082 | 3.780493 | 0.522411 | 3.691587 | 3.871647 | 99.000% |
| ECG | 26–100 | 4.306796 | 4.306796 | 3.470018 | 4.269335 | 0.799317 | 4.701179 | 4.701179 | 62.333% |
| ECG | 101–200 | 4.324255 | 4.324255 | 3.607352 | 4.514201 | 0.906849 | 4.787631 | 4.787631 | 74.875% |
| EEG | 1–200 | 4.590752 | 4.569346 | 3.850504 | 4.856866 | 1.006362 | 4.957567 | 4.974605 | 99.875% |
| EEG | 1–25 | 5.791214 | 5.791214 | 4.696098 | 6.060247 | 1.364148 | 6.195760 | 6.317817 | 99.000% |
| EEG | 26–100 | 4.610651 | 4.610651 | 3.965576 | 5.025817 | 1.060242 | 5.120342 | 5.120342 | 100.000% |
| EEG | 101–200 | 4.275712 | 4.232901 | 3.552802 | 4.429307 | 0.876506 | 4.525938 | 4.529499 | 100.000% |
| Weather | 1–200 | 4.389013 | 4.389013 | 3.861893 | 4.444001 | 0.582108 | 4.627295 | 4.633122 | 68.250% |
| Weather | 1–25 | 5.177960 | 5.177960 | 4.744114 | 5.286152 | 0.542038 | 5.308049 | 5.354659 | 99.000% |
| Weather | 26–100 | 4.164333 | 4.164333 | 3.665238 | 4.203601 | 0.538363 | 4.349179 | 4.349179 | 67.000% |
| Weather | 101–200 | 4.360287 | 4.360287 | 3.788830 | 4.413763 | 0.624934 | 4.665694 | 4.665694 | 61.500% |
| Microscopy | 1–200 | 3.890354 | 3.890354 | 3.081258 | 4.208723 | 1.127465 | 4.519442 | 4.529609 | 91.375% |
| Microscopy | 1–25 | 4.185610 | 4.185610 | 3.646834 | 4.529535 | 0.882701 | 4.700026 | 4.700026 | 99.000% |
| Microscopy | 26–100 | 3.356867 | 3.356867 | 2.600789 | 3.673580 | 1.072791 | 3.870969 | 3.870969 | 100.000% |
| Microscopy | 101–200 | 4.216655 | 4.216655 | 3.300216 | 4.529878 | 1.229662 | 4.960650 | 4.980985 | 83.000% |
| Astronomy | 1–200 | 5.047128 | 5.035641 | 4.186825 | 5.036079 | 0.849253 | 5.327646 | 5.327646 | 79.750% |
| Astronomy | 1–25 | 5.429272 | 5.410490 | 4.708292 | 5.465548 | 0.757256 | 5.550540 | 5.550540 | 95.500% |
| Astronomy | 26–100 | 4.898931 | 4.893620 | 4.017639 | 4.885960 | 0.868321 | 5.119637 | 5.119637 | 80.833% |
| Astronomy | 101–200 | 5.062741 | 5.048444 | 4.183348 | 5.041300 | 0.857952 | 5.427930 | 5.427930 | 75.000% |
| Seismogram | 1–200 | 8.261832 | 8.255424 | 6.255522 | 8.224605 | 1.969083 | 8.699204 | 8.711456 | 99.875% |
| Seismogram | 1–25 | 8.227704 | 8.176437 | 7.273880 | 8.219160 | 0.945280 | 8.424671 | 8.486097 | 99.000% |
| Seismogram | 26–100 | 8.151032 | 8.151032 | 6.171943 | 8.145061 | 1.973118 | 8.563897 | 8.576092 | 100.000% |
| Seismogram | 101–200 | 8.353465 | 8.353465 | 6.063616 | 8.285624 | 2.222007 | 8.869318 | 8.869318 | 100.000% |
| Satellite | 1–200 | 5.649609 | 5.618043 | 4.709561 | 5.692459 | 0.982898 | 5.889967 | 5.892486 | 96.375% |
| Satellite | 1–25 | 7.925833 | 7.803567 | 6.975054 | 7.907658 | 0.932603 | 8.267934 | 8.267934 | 99.000% |
| Satellite | 26–100 | 6.474050 | 6.474050 | 5.429209 | 6.550082 | 1.120873 | 6.879067 | 6.879067 | 99.167% |
| Satellite | 101–200 | 4.462222 | 4.429656 | 3.603451 | 4.495442 | 0.891991 | 4.553651 | 4.558688 | 93.625% |
| Multilingual | 1–200 | 5.164682 | 5.140915 | 3.995222 | 5.162318 | 1.167096 | 5.383882 | 5.415644 | 98.562% |
| Multilingual | 1–25 | 1.904391 | 1.886379 | 1.706532 | 2.115965 | 0.409433 | 1.940068 | 2.158797 | 99.000% |
| Multilingual | 26–100 | 6.868764 | 6.829686 | 5.230072 | 6.696204 | 1.466133 | 7.136479 | 7.136479 | 97.500% |
| Multilingual | 101–200 | 4.701692 | 4.687971 | 3.641258 | 4.773491 | 1.132233 | 4.930388 | 4.939229 | 99.250% |

The judge examines 1,944,000 already mixed codes from 1,215 trajectories over 14,400 query positions. Reusing the same forecasts over 16 seeds adds no independent data. It compares exact integer likelihood products and rounds 48-digit log prices down to conservative binary64 endpoints. The first four savings columns give upper estimates before display rounding. Their difference for extra credit is descriptive. This analysis requires no extra fits or native interactions. The charged comparison waives policy selection, additional inference and storage.

The per-bit result bounds selection among these fixed forecasts. It cannot qualify a learner, show that the choices can be learned in advance or exclude a model that changes its readout history.
