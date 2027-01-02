# Can a different mix of donors close the gap to local training?

Choosing a subset on support **missed the registered criterion**. It saved +0.057654 bits per byte against all donors and -0.091170 against Local on the 200-byte query. The [criterion](../SOURCES.md) requires both savings to reach 0.10 overall and after every one-home exclusion.

The signed gap to Local was +0.148824 bits per byte for all donors and +0.065304 for the best whole-query subset in hindsight. Positive gaps favor Local. A choice that requires seeing the query cannot serve as a forecast. This exploratory analysis reuses the same nine destinations and cannot change the implementation decision.

## Paired endpoint effects

Differences are in raw bits per byte. Each interval is a descriptive paired 95% t interval across the nine homes. Shared donors and previously inspected questions limit interpretation. The 16 seeds share these questions. No seed-level replication is implied.

| Query contrast | Mean | Home 95% |
| --- | ---: | ---: |
| All minus support subset | +0.057654 | [+0.008876, +0.106432] |
| Local minus support subset | -0.091170 | [-0.228882, +0.046542] |
| All minus Local | +0.148824 | [-0.020577, +0.318224] |
| Query subset minus Local | +0.065304 | [-0.074255, +0.204864] |

## Exclusions and free fallback

Drop each home from scoring only. All four contrasts use query endpoints. The third and fourth columns of differences measure the remaining gap to Local.

| Omit | All minus support subset | Local minus support subset | All minus Local | Query subset minus Local |
| --- | ---: | ---: | ---: | ---: |
| None | +0.057654 | -0.091170 | +0.148824 | +0.065304 |
| Speech | +0.066592 | -0.096891 | +0.163484 | +0.071839 |
| ECG | +0.057348 | -0.109763 | +0.167111 | +0.080665 |
| EEG | +0.058253 | -0.103634 | +0.161887 | +0.075372 |
| Weather | +0.061713 | -0.101664 | +0.163377 | +0.073229 |
| Microscopy | +0.046978 | -0.035237 | +0.082215 | +0.006139 |
| Astronomy | +0.061854 | -0.099187 | +0.161041 | +0.070984 |
| Seismogram | +0.042882 | -0.085584 | +0.128465 | +0.064003 |
| Satellite | +0.058098 | -0.102186 | +0.160283 | +0.076767 |
| Multilingual | +0.065170 | -0.086380 | +0.151550 | +0.068741 |

Give all 255 paths free fallback to the cheapest whole-query Base path in columns 0–206 for each seed and home. The denominator is pooled raw query bits plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per visit. This retrospective limit waives extra fitting, candidate search, support, inference and storage.

| Omit | Visits | Charge in bits | Base bits | Bits saved | Charged % | Improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 144 | 954,752.669957 | 125,188.656705 | 0.000000000 | 0.00000000000 | 0 |
| Speech | 128 | 844,487.721218 | 107,285.709246 | 0.000000000 | 0.00000000000 | 0 |
| ECG | 128 | 851,574.291611 | 114,972.561024 | 0.000000000 | 0.00000000000 | 0 |
| EEG | 128 | 848,752.037050 | 112,523.231802 | 0.000000000 | 0.00000000000 | 0 |
| Weather | 128 | 852,710.078353 | 113,831.579660 | 0.000000000 | 0.00000000000 | 0 |
| Microscopy | 128 | 853,918.860597 | 119,847.310292 | 0.000000000 | 0.00000000000 | 0 |
| Astronomy | 128 | 848,345.865471 | 110,230.336463 | 0.000000000 | 0.00000000000 | 0 |
| Seismogram | 128 | 841,596.336096 | 102,791.555755 | 0.000000000 | 0.00000000000 | 0 |
| Satellite | 128 | 850,096.240712 | 109,970.807423 | 0.000000000 | 0.00000000000 | 0 |
| Multilingual | 128 | 846,539.928545 | 110,056.161978 | 0.000000000 | 0.00000000000 | 0 |

## Prices across all homes

| Rule | Support 25 | Support 100 | Support 200 | Query 25 | Query 100 | Query 200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Average single | 5.759323 | 5.025211 | 4.950648 | 6.230572 | 5.132158 | 5.034755 |
| Support single | 5.619514 | 4.808562 | 4.739204 | 6.060475 | 4.937599 | 4.849139 |
| Support subset | 5.560633 | 4.780492 | 4.719404 | 6.063518 | 4.917558 | 4.821017 |
| All donors | 5.636871 | 4.854209 | 4.804401 | 6.140098 | 4.982667 | 4.878671 |
| Local | 5.364059 | 4.659153 | 4.668743 | 5.913778 | 4.830510 | 4.729847 |
| Query single | 5.645115 | 4.821205 | 4.760657 | 6.061638 | 4.914328 | 4.824590 |
| Query subset | 5.593178 | 4.808169 | 4.743370 | 6.111972 | 4.903545 | 4.795152 |

Each cell is raw loss per byte averaged equally over homes. Support single and Support subset minimize whole support loss and keep their choices through query. Query single and Query subset choose by whole query loss in hindsight. Every column uses the same choice for a given rule and home. Ties go to the smallest mask. Average single weights each of eight singletons equally.

## Paired differences at all prefixes

Positive savings favor the named rule over Local. Omit Local's zero difference. Intervals use paired home differences. Each range excludes one home at a time.

| Rule | Fragment | Bytes | Savings | Home 95% | Drop one home |
| --- | --- | ---: | ---: | ---: | ---: |
| Average single | Support | 25 | -0.395264 | [-0.790084, -0.000445] | [-0.440352, -0.233892] |
| Average single | Support | 100 | -0.366059 | [-0.668734, -0.063383] | [-0.417359, -0.248729] |
| Average single | Support | 200 | -0.281905 | [-0.518653, -0.045157] | [-0.322560, -0.192707] |
| Average single | Query | 25 | -0.316794 | [-0.570086, -0.063503] | [-0.352531, -0.229539] |
| Average single | Query | 100 | -0.301647 | [-0.487613, -0.115682] | [-0.332674, -0.233797] |
| Average single | Query | 200 | -0.304908 | [-0.500443, -0.109373] | [-0.334998, -0.228860] |
| Support single | Support | 25 | -0.255455 | [-0.521361, +0.010451] | [-0.283286, -0.146866] |
| Support single | Support | 100 | -0.149410 | [-0.354748, +0.055929] | [-0.183613, -0.064775] |
| Support single | Support | 200 | -0.070462 | [-0.221003, +0.080080] | [-0.095191, -0.009773] |
| Support single | Query | 25 | -0.146697 | [-0.330598, +0.037203] | [-0.168723, -0.077340] |
| Support single | Query | 100 | -0.107089 | [-0.235558, +0.021380] | [-0.120828, -0.057087] |
| Support single | Query | 200 | -0.119292 | [-0.255795, +0.017210] | [-0.135271, -0.066875] |
| Support subset | Support | 25 | -0.196575 | [-0.467309, +0.074160] | [-0.224129, -0.080625] |
| Support subset | Support | 100 | -0.121339 | [-0.332868, +0.090189] | [-0.151664, -0.033196] |
| Support subset | Support | 200 | -0.050661 | [-0.205772, +0.104450] | [-0.072929, +0.012502] |
| Support subset | Query | 25 | -0.149740 | [-0.340346, +0.040865] | [-0.172147, -0.080764] |
| Support subset | Query | 100 | -0.087048 | [-0.216457, +0.042361] | [-0.104551, -0.034541] |
| Support subset | Query | 200 | -0.091170 | [-0.228882, +0.046542] | [-0.109763, -0.035237] |
| All donors | Support | 25 | -0.272812 | [-0.599606, +0.053982] | [-0.313190, -0.137702] |
| All donors | Support | 100 | -0.195056 | [-0.441321, +0.051209] | [-0.229371, -0.093578] |
| All donors | Support | 200 | -0.135659 | [-0.325488, +0.054171] | [-0.164133, -0.060444] |
| All donors | Query | 25 | -0.226320 | [-0.427771, -0.024869] | [-0.253661, -0.159962] |
| All donors | Query | 100 | -0.152157 | [-0.288488, -0.015825] | [-0.170051, -0.096687] |
| All donors | Query | 200 | -0.148824 | [-0.318224, +0.020577] | [-0.167111, -0.082215] |
| Query single | Support | 25 | -0.281056 | [-0.540790, -0.021322] | [-0.313075, -0.175667] |
| Query single | Support | 100 | -0.162053 | [-0.363350, +0.039245] | [-0.191745, -0.078998] |
| Query single | Support | 200 | -0.091914 | [-0.239106, +0.055278] | [-0.114173, -0.033908] |
| Query single | Query | 25 | -0.147861 | [-0.333901, +0.038180] | [-0.171578, -0.078649] |
| Query single | Query | 100 | -0.083818 | [-0.209100, +0.041464] | [-0.097108, -0.030907] |
| Query single | Query | 200 | -0.094742 | [-0.227390, +0.037905] | [-0.107653, -0.039257] |
| Query subset | Support | 25 | -0.229119 | [-0.492054, +0.033816] | [-0.255555, -0.117238] |
| Query subset | Support | 100 | -0.149016 | [-0.349699, +0.051667] | [-0.172162, -0.064333] |
| Query subset | Support | 200 | -0.074628 | [-0.222073, +0.072818] | [-0.097655, -0.014460] |
| Query subset | Query | 25 | -0.198194 | [-0.392895, -0.003493] | [-0.227827, -0.135274] |
| Query subset | Query | 100 | -0.073034 | [-0.203395, +0.057326] | [-0.088786, -0.018776] |
| Query subset | Query | 200 | -0.065304 | [-0.204864, +0.074255] | [-0.080665, -0.006139] |

## Mean price by number of donors

| Rule | Support 25 | Support 100 | Support 200 | Query 25 | Query 100 | Query 200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 (8 subsets) | 5.759323 | 5.025211 | 4.950648 | 6.230572 | 5.132158 | 5.034755 |
| 2 (28 subsets) | 5.682409 | 4.923949 | 4.868527 | 6.169314 | 5.042858 | 4.936705 |
| 3 (56 subsets) | 5.661200 | 4.892032 | 4.839610 | 6.153148 | 5.016589 | 4.910724 |
| 4 (70 subsets) | 5.650381 | 4.875752 | 4.824001 | 6.146278 | 5.002573 | 4.896902 |
| 5 (56 subsets) | 5.644353 | 4.866429 | 4.815006 | 6.143131 | 4.994234 | 4.888817 |
| 6 (28 subsets) | 5.640723 | 4.860615 | 4.809634 | 6.141477 | 4.988921 | 4.883720 |
| 7 (8 subsets) | 5.638404 | 4.856779 | 4.806007 | 6.140549 | 4.985334 | 4.880675 |
| 8 (1 subsets) | 5.636871 | 4.854209 | 4.804401 | 6.140098 | 4.982667 | 4.878671 |

Each recipient contributes the mean of all subsets of the stated cardinality. One donor supplies eight earlier 128-byte segments, matching Local's 1,024 bytes. A subset of k donors receives k times that history, up to 8,192 bytes. The smoothing pseudocount also scales by k. Differences across sizes therefore reflect evidence volume as well as donor composition.

## Which donors were chosen?

Each decimal mask uses the column order in the donor table below with the recipient removed. The lowest bit selects the first remaining donor. Mask 255 includes all eight. The final columns count distinct table, support and query digests out of 255 per home.

| Home | Support single | Support subset | Query single | Query subset | Tables | Support paths | Query paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 16 | 144 | 4 | 172 | 255 | 255 | 255 |
| ECG | 8 | 10 | 8 | 10 | 255 | 255 | 255 |
| EEG | 2 | 2 | 2 | 72 | 255 | 255 | 255 |
| Weather | 128 | 137 | 128 | 169 | 255 | 255 | 255 |
| Microscopy | 64 | 64 | 64 | 64 | 255 | 255 | 255 |
| Astronomy | 64 | 65 | 64 | 201 | 255 | 255 | 255 |
| Seismogram | 1 | 97 | 64 | 96 | 255 | 255 | 255 |
| Satellite | 128 | 129 | 64 | 193 | 255 | 255 | 255 |
| Multilingual | 64 | 64 | 64 | 226 | 255 | 255 | 255 |

## Query loss at 200 bytes by home

| Home | Average single | Support single | Support subset | All donors | Local | Query single | Query subset |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 6.047120 | 6.028734 | 6.028325 | 6.014475 | 5.982931 | 6.017650 | 5.995957 |
| ECG | 3.964364 | 3.782754 | 3.714271 | 3.774373 | 3.771850 | 3.782754 | 3.714271 |
| EEG | 4.950817 | 4.782997 | 4.782997 | 4.835861 | 4.791540 | 4.782997 | 4.776301 |
| Weather | 4.112595 | 4.051581 | 4.017479 | 4.042663 | 4.010265 | 4.051581 | 4.012172 |
| Microscopy | 2.915472 | 2.540810 | 2.540810 | 2.683877 | 2.002183 | 2.540810 | 2.540810 |
| Astronomy | 5.025984 | 4.697294 | 4.703061 | 4.727112 | 4.676029 | 4.697294 | 4.695892 |
| Seismogram | 7.799796 | 7.784767 | 7.660142 | 7.835976 | 7.524285 | 7.616620 | 7.600002 |
| Satellite | 5.220415 | 4.977671 | 4.946420 | 5.000526 | 4.943380 | 4.935954 | 4.916984 |
| Multilingual | 5.276233 | 4.995647 | 4.995647 | 4.993176 | 4.866164 | 4.995647 | 4.903975 |

## Effect of adding a donor

Rows are recipients and columns are new donors. A positive entry means lower 200-byte query loss in bits per byte after adding the donor. Average uniformly over sets of a given size that lack this donor, then equally across starting sizes one through seven. Each cell covers 127 additions. The destination cannot donate to itself. There is no empty-set model.

| Recipient | Speech | ECG | EEG | Weather | Microscopy | Astronomy | Seismogram | Satellite | Multilingual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | — | +0.005784 | +0.000033 | +0.012256 | +0.006312 | +0.006640 | +0.008210 | -0.009474 | +0.007549 |
| ECG | -0.013430 | — | +0.045853 | +0.007755 | +0.146279 | +0.002922 | -0.006926 | +0.038973 | -0.004294 |
| EEG | -0.017587 | +0.049837 | — | -0.005426 | +0.065239 | +0.006616 | -0.009366 | +0.047537 | -0.005470 |
| Weather | +0.014077 | +0.015309 | -0.004776 | — | +0.014728 | +0.011873 | +0.009793 | -0.004476 | +0.023393 |
| Microscopy | +0.016157 | -0.009775 | -0.019101 | -0.007196 | — | +0.063534 | +0.027462 | +0.124054 | +0.069545 |
| Astronomy | +0.056582 | +0.014371 | +0.034571 | +0.013861 | +0.045531 | — | +0.025388 | +0.108782 | +0.042481 |
| Seismogram | +0.018152 | -0.052836 | -0.022737 | -0.041414 | -0.012999 | +0.019847 | — | +0.042498 | +0.008141 |
| Satellite | +0.024035 | +0.008351 | +0.001645 | -0.010232 | +0.059675 | +0.039201 | +0.067686 | — | +0.060941 |
| Multilingual | +0.041071 | +0.045403 | -0.016753 | +0.007454 | -0.007657 | +0.087527 | +0.081587 | +0.084863 | — |

Mean effects by starting size average over the other eight recipients. The rightmost interval uses those eight recipient means across starting sizes.

| Donor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Mean | Recipient 95% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Speech | +0.076182 | +0.024973 | +0.010226 | +0.004709 | +0.002513 | +0.001297 | +0.001775 | +0.017382 | [-0.003404, +0.038168] |
| ECG | +0.077869 | +0.007151 | +0.000690 | -0.002405 | -0.004049 | -0.005647 | -0.006721 | +0.009556 | [-0.017342, +0.036453] |
| EEG | +0.079243 | +0.000235 | -0.009075 | -0.012892 | -0.013937 | -0.013734 | -0.013448 | +0.002342 | [-0.018718, +0.023401] |
| Weather | +0.047742 | -0.007404 | -0.010856 | -0.012251 | -0.012307 | -0.012472 | -0.012527 | -0.002868 | [-0.018000, +0.012264] |
| Microscopy | +0.101027 | +0.049419 | +0.036393 | +0.028655 | +0.023746 | +0.020281 | +0.017948 | +0.039639 | [-0.004149, +0.083426] |
| Astronomy | +0.110610 | +0.033911 | +0.021478 | +0.015052 | +0.011373 | +0.008501 | +0.007465 | +0.029770 | [+0.003760, +0.055780] |
| Seismogram | +0.120385 | +0.024370 | +0.012015 | +0.007669 | +0.005650 | +0.004508 | +0.003758 | +0.025479 | [-0.002324, +0.053283] |
| Satellite | +0.167837 | +0.072797 | +0.047689 | +0.033647 | +0.024805 | +0.018297 | +0.013589 | +0.054094 | [+0.013249, +0.094940] |
| Multilingual | +0.101556 | +0.028376 | +0.015844 | +0.010573 | +0.008078 | +0.006377 | +0.006197 | +0.025286 | [+0.000894, +0.049678] |

## Work and evidence

The exhaustive search covers 2,295 fits, 4,590 support and query trajectories, 7,344,000 combined predictions and 117,504,000 width predictions. The donor table uses 9,144 paired additions drawn from those same prices. Baseline and Local prices come from the [earlier screen](RESULTS.md). Each subset is priced once per home and fragment, with no additional native steps or new observations.

The receipt records 59.938 CPU seconds and 21.751 elapsed seconds. The [archive](sources.npz) contains each fitted policy digest, both full forecast digests and all 25, 100 and 200-byte support and query prices. Its first two axes are recipient and integer mask minus one.

[Receipt](sources.json) · [Calculation](../sources.py) · [Report](../source_report.py)
