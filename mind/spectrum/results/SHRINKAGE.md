# What did splitting the movement history change?

The [post hoc hypothesis](../SHRINKAGE.md) **passed**. At equal total prior mass it predicts a cost from the long sign and a saving from the short sign in the final 100 bytes, including after each single destination omission.

The short split goes from no signs to the eight-group sign. The long split adds the 32-group sign to the eight-group sign. The comparison first triples the coarse prior from two to six hits and the equivalent exposure. It then lets each sign have its own factor with two prior hits. Thus the second step holds total prior mass fixed. The two steps sum to the original contrast. All recipients use the original private base masses and online width mixing.

Positive entries are raw bits saved per byte by each step. Intervals describe paired variation across eight donor panels. The nine queries recur in every panel. The last column omits one destination at a time.

## Long split

| Window | Step | Savings | Panel 95% | Drop one home |
| --- | --- | ---: | ---: | ---: |
| First 25 | Increase prior | -0.000175 | [-0.002139, +0.001789] | [-0.002481, +0.004816] |
| First 25 | Split signs | -0.001053 | [-0.004905, +0.002799] | [-0.005151, +0.002058] |
| First 25 | Combined | -0.001228 | [-0.004258, +0.001803] | [-0.001911, -0.000334] |
| Next 75 | Increase prior | +0.001571 | [-0.000476, +0.003619] | [-0.000809, +0.003881] |
| Next 75 | Split signs | -0.025506 | [-0.031212, -0.019801] | [-0.032289, -0.017230] |
| Next 75 | Combined | -0.023935 | [-0.028905, -0.018965] | [-0.028409, -0.015706] |
| Last 100 | Increase prior | -0.004032 | [-0.008659, +0.000596] | [-0.006125, +0.000412] |
| Last 100 | Split signs | -0.021674 | [-0.029018, -0.014330] | [-0.030027, -0.014778] |
| Last 100 | Combined | -0.025705 | [-0.032111, -0.019300] | [-0.029615, -0.020124] |
| Whole query | Increase prior | -0.001448 | [-0.003487, +0.000591] | [-0.003676, +0.001274] |
| Whole query | Split signs | -0.020533 | [-0.024729, -0.016338] | [-0.025779, -0.014076] |
| Whole query | Combined | -0.021982 | [-0.025853, -0.018111] | [-0.025081, -0.016239] |

### Last 100 bytes

| Home | Increase prior | Split signs | Combined |
| --- | ---: | ---: | ---: |
| Speech | +0.007602 | -0.008247 | -0.000646 |
| ECG | +0.008121 | -0.009917 | -0.001796 |
| EEG | -0.039576 | +0.045150 | +0.005574 |
| Weather | +0.005765 | -0.001367 | +0.004399 |
| Microscopy | -0.003392 | -0.053422 | -0.056813 |
| Astronomy | +0.012718 | -0.063885 | -0.051166 |
| Seismogram | -0.000562 | -0.000948 | -0.001510 |
| Satellite | -0.033441 | -0.025588 | -0.059029 |
| Multilingual | +0.006482 | -0.076841 | -0.070360 |

| Panel | Increase prior | Split signs | Combined |
| --- | ---: | ---: | ---: |
| 1 | +0.003125 | -0.029446 | -0.026321 |
| 2 | -0.005211 | -0.029989 | -0.035201 |
| 3 | -0.008888 | -0.020708 | -0.029596 |
| 4 | -0.004954 | -0.031074 | -0.036028 |
| 5 | -0.007945 | -0.007251 | -0.015196 |
| 6 | +0.005351 | -0.025562 | -0.020211 |
| 7 | -0.009867 | -0.015105 | -0.024972 |
| 8 | -0.003863 | -0.014255 | -0.018118 |

## Short split

| Window | Step | Savings | Panel 95% | Drop one home |
| --- | --- | ---: | ---: | ---: |
| First 25 | Increase prior | -0.002520 | [-0.003578, -0.001462] | [-0.004230, +0.000130] |
| First 25 | Split signs | -0.001786 | [-0.006133, +0.002562] | [-0.010511, +0.003577] |
| First 25 | Combined | -0.004306 | [-0.008905, +0.000293] | [-0.010381, +0.001792] |
| Next 75 | Increase prior | +0.001024 | [-0.000143, +0.002191] | [+0.000049, +0.002350] |
| Next 75 | Split signs | +0.001680 | [-0.007229, +0.010589] | [-0.011156, +0.009233] |
| Next 75 | Combined | +0.002703 | [-0.007043, +0.012450] | [-0.009728, +0.009746] |
| Last 100 | Increase prior | -0.002212 | [-0.005147, +0.000724] | [-0.003373, +0.000375] |
| Last 100 | Split signs | +0.071976 | [+0.062525, +0.081427] | [+0.035341, +0.088341] |
| Last 100 | Combined | +0.069764 | [+0.060823, +0.078705] | [+0.032149, +0.085797] |
| Whole query | Increase prior | -0.001037 | [-0.002709, +0.000635] | [-0.001922, +0.000117] |
| Whole query | Split signs | +0.036395 | [+0.031253, +0.041536] | [+0.014558, +0.046913] |
| Whole query | Combined | +0.035358 | [+0.029655, +0.041061] | [+0.013554, +0.045932] |

### Last 100 bytes

| Home | Increase prior | Split signs | Combined |
| --- | ---: | ---: | ---: |
| Speech | +0.007077 | -0.000766 | +0.006311 |
| ECG | +0.002812 | -0.019788 | -0.016976 |
| EEG | -0.022905 | +0.146237 | +0.123332 |
| Weather | +0.002866 | -0.006829 | -0.003963 |
| Microscopy | +0.005628 | +0.365057 | +0.370686 |
| Astronomy | -0.004043 | -0.026299 | -0.030342 |
| Seismogram | +0.000447 | -0.058942 | -0.058495 |
| Satellite | -0.008389 | +0.295169 | +0.286780 |
| Multilingual | -0.003397 | -0.046055 | -0.049453 |

| Panel | Increase prior | Split signs | Combined |
| --- | ---: | ---: | ---: |
| 1 | +0.001176 | +0.055092 | +0.056268 |
| 2 | -0.002424 | +0.074226 | +0.071802 |
| 3 | -0.003365 | +0.085214 | +0.081849 |
| 4 | -0.001191 | +0.080414 | +0.079223 |
| 5 | -0.001776 | +0.085153 | +0.083376 |
| 6 | +0.002955 | +0.059582 | +0.062537 |
| 7 | -0.008555 | +0.068394 | +0.059839 |
| 8 | -0.004513 | +0.067733 | +0.063220 |

The intermediate estimate ties the three detailed rates before clipping and rounding using their smoothed exposures. Splitting can also affect clipping and rounding. This order of attribution is one possible decomposition. It cannot authorize implementation or count as an independent replication.

The calculation took 13.37 CPU seconds in 13.43 elapsed seconds including a public primary audit. It verified 216 existing query paths and priced 144 tied interventions. Each of the 360 paths uses 16 widths and 1,600 bits. [Prices](shrinkage.npz) · [Receipt](shrinkage.json) · [Code](../shrinkage.py)
