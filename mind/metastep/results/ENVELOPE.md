# Limits of selecting optimizer histories

## What can selection among recurrent policies recover?

The [registered diagnostic](../SCREEN.md) reuses the 135 foreign policies for each destination, including eight single segments and 127 even subsets. Each policy retains its own private readouts and width mixture. The judge chooses the best policy over a whole query, separately over bytes 1–25, 26–100 and 101–200, or after seeing each bit. All three choices use hindsight. The normalized distribution uses both possible outcomes before disclosure. Its fallback still uses hindsight.

Savings use the cheaper of each complete diagnostic trajectory and the best complete Base trajectory from columns 0–257 per visit. Divide by pooled column-zero query loss plus 5,504.78125 bits per visit. Extra credit is the difference between bit and normalized savings after that fallback, in percentage points. Omissions exclude destinations from scoring and keep the donor histories fixed.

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
| All | 1–200 | 5.324259 | 5.310306 | 5.000281 | 5.334457 | 0.334176 | 5.367825 | 5.382216 | 97.847% |
| All | 1–25 | 6.475013 | 6.441826 | 6.197668 | 6.493104 | 0.295436 | 6.495316 | 6.530165 | 99.000% |
| All | 26–100 | 5.483121 | 5.478005 | 5.113678 | 5.507080 | 0.393402 | 5.541785 | 5.552607 | 99.648% |
| All | 101–200 | 4.917423 | 4.901652 | 4.615886 | 4.915327 | 0.299441 | 4.955483 | 4.967435 | 96.208% |
| Speech | 1–200 | 6.408354 | 6.407276 | 6.151558 | 6.426802 | 0.275244 | 6.470067 | 6.471656 | 99.875% |
| Speech | 1–25 | 7.560759 | 7.552139 | 7.341247 | 7.555748 | 0.214501 | 7.552139 | 7.564849 | 99.000% |
| Speech | 26–100 | 6.557343 | 6.557343 | 6.306610 | 6.578537 | 0.271927 | 6.612716 | 6.612716 | 100.000% |
| Speech | 101–200 | 6.008511 | 6.008511 | 5.737846 | 6.030764 | 0.292918 | 6.092562 | 6.092562 | 100.000% |
| ECG | 1–200 | 3.844909 | 3.826675 | 3.691792 | 3.861939 | 0.170147 | 3.866183 | 3.884895 | 99.562% |
| ECG | 1–25 | 5.334982 | 5.315191 | 5.230990 | 5.407863 | 0.176873 | 5.414535 | 5.427618 | 99.000% |
| ECG | 26–100 | 3.208637 | 3.208637 | 3.095534 | 3.249797 | 0.154264 | 3.250110 | 3.250110 | 100.000% |
| ECG | 101–200 | 3.949594 | 3.918075 | 3.754187 | 3.934565 | 0.180378 | 3.941150 | 3.975303 | 99.375% |
| EEG | 1–200 | 4.747063 | 4.717370 | 4.212377 | 4.755118 | 0.542741 | 4.775505 | 4.804115 | 99.875% |
| EEG | 1–25 | 5.964934 | 5.828069 | 5.408412 | 5.969795 | 0.561383 | 5.888419 | 6.062077 | 99.000% |
| EEG | 26–100 | 5.385009 | 5.368890 | 4.458110 | 5.399388 | 0.941278 | 5.459072 | 5.459072 | 100.000% |
| EEG | 101–200 | 3.964135 | 3.951055 | 3.729068 | 3.968246 | 0.239178 | 3.984602 | 3.998408 | 100.000% |
| Weather | 1–200 | 4.612147 | 4.595932 | 4.352804 | 4.631199 | 0.278394 | 4.639968 | 4.655860 | 99.875% |
| Weather | 1–25 | 6.146328 | 6.146328 | 5.785222 | 6.211483 | 0.426261 | 6.258684 | 6.258684 | 99.000% |
| Weather | 26–100 | 4.737230 | 4.734299 | 4.476103 | 4.784965 | 0.308862 | 4.783229 | 4.800076 | 100.000% |
| Weather | 101–200 | 4.134790 | 4.104557 | 3.902226 | 4.120802 | 0.218576 | 4.127843 | 4.146992 | 100.000% |
| Microscopy | 1–200 | 3.736977 | 3.731629 | 3.453394 | 3.762703 | 0.309309 | 3.779994 | 3.793236 | 97.688% |
| Microscopy | 1–25 | 5.383632 | 5.374153 | 5.066761 | 5.440077 | 0.373316 | 5.413093 | 5.460790 | 99.000% |
| Microscopy | 26–100 | 3.660343 | 3.655589 | 3.380092 | 3.696857 | 0.316766 | 3.691536 | 3.710947 | 100.000% |
| Microscopy | 101–200 | 3.382789 | 3.378028 | 3.105029 | 3.392743 | 0.287714 | 3.438063 | 3.438063 | 95.625% |
| Astronomy | 1–200 | 5.170382 | 5.162491 | 4.911198 | 5.171170 | 0.259973 | 5.199338 | 5.207038 | 91.062% |
| Astronomy | 1–25 | 5.822487 | 5.759363 | 5.641671 | 5.806197 | 0.164526 | 5.760886 | 5.822487 | 99.000% |
| Astronomy | 26–100 | 5.363944 | 5.363944 | 5.104717 | 5.369370 | 0.264654 | 5.415923 | 5.415923 | 97.833% |
| Astronomy | 101–200 | 4.862183 | 4.862183 | 4.583440 | 4.863764 | 0.280324 | 4.896512 | 4.896512 | 84.000% |
| Seismogram | 1–200 | 8.211605 | 8.210982 | 7.906867 | 8.219344 | 0.312478 | 8.322282 | 8.322893 | 99.875% |
| Seismogram | 1–25 | 7.727975 | 7.722991 | 7.581368 | 7.729001 | 0.147634 | 7.732785 | 7.737676 | 99.000% |
| Seismogram | 26–100 | 8.156979 | 8.156979 | 7.870041 | 8.170069 | 0.300027 | 8.261665 | 8.261665 | 100.000% |
| Seismogram | 101–200 | 8.373481 | 8.373481 | 8.015860 | 8.378887 | 0.363027 | 8.515118 | 8.515118 | 100.000% |
| Satellite | 1–200 | 5.872651 | 5.846882 | 5.413958 | 5.872039 | 0.458081 | 5.913684 | 5.936612 | 99.812% |
| Satellite | 1–25 | 7.716780 | 7.676024 | 7.311216 | 7.671346 | 0.360130 | 7.772356 | 7.772356 | 99.000% |
| Satellite | 26–100 | 7.679400 | 7.679400 | 7.133181 | 7.702315 | 0.569134 | 7.736041 | 7.797181 | 100.000% |
| Satellite | 101–200 | 4.056557 | 4.015208 | 3.650226 | 4.049505 | 0.399279 | 4.082249 | 4.082249 | 99.875% |
| Multilingual | 1–200 | 5.314241 | 5.293519 | 4.908579 | 5.309795 | 0.401216 | 5.343407 | 5.363638 | 93.000% |
| Multilingual | 1–25 | 6.617238 | 6.602178 | 6.412122 | 6.646423 | 0.234301 | 6.664945 | 6.664945 | 99.000% |
| Multilingual | 26–100 | 4.599206 | 4.576966 | 4.198715 | 4.612422 | 0.413706 | 4.665777 | 4.665777 | 99.000% |
| Multilingual | 101–200 | 5.524767 | 5.503769 | 5.065091 | 5.498668 | 0.433577 | 5.521246 | 5.561707 | 87.000% |

The judge examines 1,944,000 already mixed codes from 1,215 trajectories over 14,400 query positions. Reusing the same forecasts over 16 seeds adds no independent data. It compares exact integer likelihood products and rounds 48-digit log prices down to conservative binary64 endpoints. The first four savings columns give upper estimates before display rounding. Their difference for extra credit is descriptive. This analysis requires no extra fits or native interactions. The charged comparison waives policy selection, additional inference and storage.

The per-bit result bounds selection among these fixed forecasts. It cannot qualify a learner, show that the choices can be learned in advance or exclude a model that changes its readout history.
