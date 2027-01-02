# Limits of selecting learned maps

## What can selection among existing feature maps recover?

The [registered diagnostic](../SCREEN.md) reuses the 135 foreign maps for each destination, including eight single segments and 127 even subsets. Each map retains its own private readouts and width mixture. The judge chooses the best map over a whole query, separately over bytes 1–25, 26–100 and 101–200, or after seeing each bit. All three choices use hindsight. The normalized distribution uses both possible outcomes before disclosure. Its fallback still uses hindsight.

Savings use the cheaper of each complete diagnostic trajectory and the best complete Base trajectory from columns 0–245 per visit. Divide by pooled column-zero query loss plus 5,504.78125 bits per visit. Extra credit is the difference between bit and normalized savings after that fallback, in percentage points. Omissions exclude destinations from scoring and keep the donor histories fixed.

| Omitted | Whole | Three windows | Bit | Normalized | Extra credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0.000000% | 0.000000% | 0.218520% | 0.000000% | 0.218520 |
| Speech | 0.000000% | 0.000000% | 0.247047% | 0.000000% | 0.247047 |
| ECG | 0.000000% | 0.000000% | 0.245095% | 0.000000% | 0.245095 |
| EEG | 0.000000% | 0.000000% | 0.245590% | 0.000000% | 0.245590 |
| Weather | 0.000000% | 0.000000% | 0.245068% | 0.000000% | 0.245068 |
| Microscopy | 0.000000% | 0.000000% | 0.244368% | 0.000000% | 0.244368 |
| Astronomy | 0.000000% | 0.000000% | 0.202265% | 0.000000% | 0.202265 |
| Seismogram | 0.000000% | 0.000000% | 0.148213% | 0.000000% | 0.148213 |
| Satellite | 0.000000% | 0.000000% | 0.142417% | 0.000000% | 0.142417 |
| Multilingual | 0.000000% | 0.000000% | 0.245969% | 0.000000% | 0.245969 |

### What costs disappear with access to answers?

Let M₀ and M₁ be the largest available codes for zero and one. Their sum T can exceed 65,536. At the observed outcome the free price equals the normalized price −log₂(M_actual / T) minus the extra log mass log₂(T / 65,536). Only the normalized term prices a proper distribution. The two terms below precede Base fallback. Fallback can absorb part or all of the apparent gain.

Raw costs and extra mass use bits per byte. Whole best and worst keep the same map across all three windows. Window best and worst may change at both boundaries. Spread counts the fraction of bits where the maps disagree on the final code.

| Destination | Bytes | Whole best | Window best | Bit | Normalized | Extra mass | Whole worst | Window worst | Spread |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 1–200 | 5.500105 | 5.482495 | 4.894360 | 5.561694 | 0.667334 | 5.595478 | 5.616492 | 99.875% |
| All | 1–25 | 6.126276 | 6.095991 | 5.751490 | 6.175361 | 0.423871 | 6.161370 | 6.196093 | 99.000% |
| All | 26–100 | 5.353473 | 5.323198 | 4.794848 | 5.420805 | 0.625956 | 5.447892 | 5.461892 | 100.000% |
| All | 101–200 | 5.453536 | 5.448593 | 4.754712 | 5.513945 | 0.759233 | 5.564694 | 5.587542 | 100.000% |
| Speech | 1–200 | 6.859456 | 6.834803 | 6.289723 | 6.893129 | 0.603406 | 6.943555 | 6.955809 | 99.875% |
| Speech | 1–25 | 6.999398 | 6.955087 | 6.705904 | 7.014846 | 0.308942 | 6.982261 | 7.022462 | 99.000% |
| Speech | 26–100 | 6.601749 | 6.565204 | 6.089410 | 6.659051 | 0.569641 | 6.698577 | 6.717853 | 100.000% |
| Speech | 101–200 | 7.017751 | 7.006932 | 6.335912 | 7.038258 | 0.702346 | 7.117613 | 7.117613 | 100.000% |
| ECG | 1–200 | 4.756456 | 4.739928 | 4.305320 | 4.818092 | 0.512771 | 4.820897 | 4.825682 | 99.875% |
| ECG | 1–25 | 5.542479 | 5.484879 | 5.290258 | 5.632074 | 0.341815 | 5.618086 | 5.619952 | 99.000% |
| ECG | 26–100 | 4.474032 | 4.449156 | 4.057395 | 4.519399 | 0.462004 | 4.540215 | 4.540215 | 100.000% |
| ECG | 101–200 | 4.771769 | 4.771769 | 4.245030 | 4.838615 | 0.593586 | 4.832111 | 4.841215 | 100.000% |
| EEG | 1–200 | 5.233797 | 5.221491 | 4.418227 | 5.372022 | 0.953795 | 5.448537 | 5.459755 | 99.875% |
| EEG | 1–25 | 5.381080 | 5.346362 | 4.868562 | 5.399710 | 0.531148 | 5.417854 | 5.476399 | 99.000% |
| EEG | 26–100 | 5.748761 | 5.727516 | 5.151481 | 5.726656 | 0.575175 | 5.770208 | 5.778138 | 100.000% |
| EEG | 101–200 | 4.810754 | 4.810754 | 3.755703 | 5.099124 | 1.343422 | 5.214956 | 5.216808 | 100.000% |
| Weather | 1–200 | 4.392880 | 4.386777 | 4.022619 | 4.507665 | 0.485046 | 4.553719 | 4.557522 | 99.875% |
| Weather | 1–25 | 6.032613 | 5.983792 | 5.677541 | 6.011981 | 0.334440 | 6.009140 | 6.038179 | 99.000% |
| Weather | 26–100 | 4.448595 | 4.448595 | 4.067377 | 4.642185 | 0.574808 | 4.751041 | 4.751041 | 100.000% |
| Weather | 101–200 | 3.941161 | 3.941161 | 3.575320 | 4.030696 | 0.455376 | 4.041871 | 4.042219 | 100.000% |
| Microscopy | 1–200 | 4.206196 | 4.194740 | 3.634068 | 4.317877 | 0.683809 | 4.303824 | 4.322070 | 99.875% |
| Microscopy | 1–25 | 5.134178 | 5.084399 | 4.274233 | 5.190569 | 0.916336 | 5.230720 | 5.259791 | 99.000% |
| Microscopy | 26–100 | 4.606959 | 4.606959 | 4.082185 | 4.714440 | 0.632255 | 4.676717 | 4.715682 | 100.000% |
| Microscopy | 101–200 | 3.673628 | 3.663162 | 3.137939 | 3.802282 | 0.664344 | 3.792430 | 3.792430 | 100.000% |
| Astronomy | 1–200 | 5.262500 | 5.258741 | 4.831830 | 5.333740 | 0.501911 | 5.344680 | 5.374444 | 99.875% |
| Astronomy | 1–25 | 6.567551 | 6.567551 | 6.270575 | 6.671558 | 0.400982 | 6.630694 | 6.700087 | 99.000% |
| Astronomy | 26–100 | 5.343108 | 5.333082 | 4.901761 | 5.425913 | 0.524153 | 5.399768 | 5.456007 | 100.000% |
| Astronomy | 101–200 | 4.875783 | 4.875783 | 4.419695 | 4.930156 | 0.510461 | 4.981862 | 4.981862 | 100.000% |
| Seismogram | 1–200 | 7.934994 | 7.928827 | 7.252721 | 7.931190 | 0.678469 | 8.000690 | 8.002037 | 99.875% |
| Seismogram | 1–25 | 8.042078 | 8.042078 | 7.792401 | 8.059972 | 0.267571 | 8.079668 | 8.079668 | 99.000% |
| Seismogram | 26–100 | 7.903114 | 7.903114 | 7.218108 | 7.914351 | 0.696243 | 7.976915 | 7.980505 | 100.000% |
| Seismogram | 101–200 | 7.932132 | 7.919799 | 7.143761 | 7.911624 | 0.767864 | 7.998777 | 7.998777 | 100.000% |
| Satellite | 1–200 | 5.376007 | 5.311480 | 4.302571 | 5.389066 | 1.086495 | 5.434481 | 5.534098 | 99.875% |
| Satellite | 1–25 | 4.645421 | 4.645421 | 4.412969 | 4.789014 | 0.376045 | 4.706419 | 4.752705 | 99.000% |
| Satellite | 26–100 | 3.786031 | 3.613961 | 2.752510 | 3.869865 | 1.117356 | 3.884075 | 3.884075 | 100.000% |
| Satellite | 101–200 | 6.751135 | 6.751135 | 5.437517 | 6.678479 | 1.240962 | 6.779301 | 6.966963 | 100.000% |
| Multilingual | 1–200 | 5.478656 | 5.465664 | 4.992166 | 5.492470 | 0.500304 | 5.508917 | 5.517014 | 99.875% |
| Multilingual | 1–25 | 6.791691 | 6.754355 | 6.470964 | 6.808527 | 0.337563 | 6.777486 | 6.815596 | 99.000% |
| Multilingual | 26–100 | 5.268907 | 5.261192 | 4.833407 | 5.315381 | 0.481974 | 5.333515 | 5.333515 | 100.000% |
| Multilingual | 101–200 | 5.307709 | 5.296845 | 4.741535 | 5.296272 | 0.554737 | 5.323327 | 5.329992 | 100.000% |

The judge examines 1,944,000 already mixed codes from 1,215 trajectories over 14,400 query positions. Reusing the same forecasts over 16 seeds adds no independent data. It compares exact integer likelihood products and rounds 48-digit log prices down to conservative binary64 endpoints. The first four savings columns give upper estimates before display rounding. Their difference for extra credit is descriptive. This analysis requires no extra fits or native interactions. The charged comparison waives map selection, additional inference and storage.

The per-bit result bounds selection among these fixed forecasts. It cannot qualify a learner, show that the choices can be learned in advance or exclude a model that changes its readout history.
