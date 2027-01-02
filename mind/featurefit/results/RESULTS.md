# Can other domains teach a learner how to update its predictions?

**The transferred feature map saved 0.00000000000%** of 959,383.373674 charged bits with free fallback and **missed the 2% threshold**. The paired seed interval was [+0.00000000000, +0.00000000000] and the paired panel interval [+0.00000000000, +0.00000000000] percent. Dropping each destination once gave [+0.00000000000, +0.00000000000] percent. It improved 0 of 144 queries for a total of 0.000000000 bits.

Support selected Feature 0 times in 144 visits and 0 times with six native choices removed. Displaced was selected 0 and 0 times in the corresponding Null menus. Full changed 0 query paths and saved +0.00000000000% against Base.

![Chronological loss and paired adaptation intervals](curve.png)

## What the screen measures

Adding the historical foreign fit with free fallback to the cheapest whole query path among columns 0–245 moved loss from 129,917.383828849 to 129,917.383828849 bits. Dividing by the pooled raw loss of 166,694.873674 bits gives 0.00000000000% savings. Reaching the gate required 133.247691 saved bits per visit on average. Only unrounded charged savings govern eligibility. The fallback requires hindsight. All 255 individual paths predict causally. The forward selection uses only the preceding support fragment.

A recipient keeps one private readout per position at each width from 2 to 17 bits. The inputs are a constant, the corresponding bit of each of the previous four words, four nearby bits in the latest complete word and up to three preceding bits in the current word. Missing inputs are zero. A 12 by 12 matrix transforms the inputs. The readout uses a constant and the hyperbolic tangent of each output to predict the next bit. After disclosure, prediction error updates the readout. The 16 widths mix by past loss, starting fresh for each fragment.

Each historical segment trains its own matrix from the same random initialization. Eight Adam steps minimize prediction loss, differentiating through the readout updates from the first bit. The shared map averages quantized matrices from one 128-byte segment per donor across eight other homes. Only the matrix travels. Local averages the recipient's eight historical matrices. Detached repeats training with the same data and updates, treating the readouts as constants when computing gradients.

Raw feeds the inputs directly to the readout alongside a constant. Random uses the initial map. Replay and Online each start from that initialization. Every 256 bits they train from scratch on the observed prefix and rebuild the readout on that prefix. Replay uses eight steps at each boundary and Online uses one.

Displaced shifts the earlier words by one position with wraparound. No prefix removes the three current word inputs. No past removes all earlier words. Linear removes the hyperbolic tangent. No update keeps readouts at zero. Permuted reverses the order of all eleven nonconstant inputs.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Feature against each control. A positive difference favors Feature. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Ridge | First 25 | -0.687710 | [-0.71344, -0.66198] | [-0.72950, -0.64592] | [-0.79683, -0.56775] | 0 |
| Ridge | Next 75 | -0.361885 | [-0.37504, -0.34873] | [-0.38325, -0.34052] | [-0.42440, -0.32870] | 0 |
| Ridge | Last 100 | -0.122288 | [-0.14659, -0.09799] | [-0.16175, -0.08283] | [-0.22969, -0.06959] | 0 |
| Uniform ridge | First 25 | -0.615201 | [-0.62096, -0.60945] | [-0.62455, -0.60586] | [-0.72806, -0.49492] | 0 |
| Uniform ridge | Next 75 | -0.476972 | [-0.48741, -0.46654] | [-0.49392, -0.46002] | [-0.54956, -0.43151] | 0 |
| Uniform ridge | Last 100 | -0.230152 | [-0.24442, -0.21588] | [-0.25332, -0.20698] | [-0.37157, -0.13841] | 0 |
| Shared ridge | First 25 | -0.712725 | [-0.74213, -0.68332] | [-0.76048, -0.66497] | [-0.81345, -0.58647] | 0 |
| Shared ridge | Next 75 | -0.454701 | [-0.46865, -0.44075] | [-0.47735, -0.43205] | [-0.53056, -0.38537] | 0 |
| Shared ridge | Last 100 | -0.156791 | [-0.17879, -0.13479] | [-0.19252, -0.12106] | [-0.29908, -0.06354] | 0 |
| Partial | First 25 | -0.377976 | [-0.38546, -0.37049] | [-0.39013, -0.36583] | [-0.46890, -0.25114] | 0 |
| Partial | Next 75 | -0.493907 | [-0.50528, -0.48254] | [-0.51237, -0.47544] | [-0.62447, -0.36228] | 0 |
| Partial | Last 100 | -0.207066 | [-0.22301, -0.19112] | [-0.23296, -0.18117] | [-0.30890, -0.06455] | 0 |
| Raw feature | First 25 | -0.529581 | [-0.53533, -0.52383] | [-0.53893, -0.52024] | [-0.63453, -0.42217] | 0 |
| Raw feature | Next 75 | -0.138342 | [-0.14878, -0.12791] | [-0.15529, -0.12139] | [-0.24152, -0.08364] | 0 |
| Raw feature | Last 100 | +0.192784 | [+0.17852, +0.20705] | [+0.16961, +0.21596] | [+0.11143, +0.27876] | 16 |
| Random feature | First 25 | -0.145868 | [-0.15162, -0.14011] | [-0.15521, -0.13652] | [-0.18402, -0.10479] | 0 |
| Random feature | Next 75 | -0.072775 | [-0.08321, -0.06234] | [-0.08972, -0.05583] | [-0.09379, -0.03705] | 0 |
| Random feature | Last 100 | -0.000307 | [-0.01457, +0.01396] | [-0.02348, +0.02286] | [-0.01989, +0.02897] | 6 |
| Local feature | First 25 | -0.206358 | [-0.21211, -0.20060] | [-0.21570, -0.19701] | [-0.24835, -0.13044] | 0 |
| Local feature | Next 75 | -0.116739 | [-0.12718, -0.10630] | [-0.13369, -0.09979] | [-0.14454, -0.05595] | 0 |
| Local feature | Last 100 | -0.059050 | [-0.07332, -0.04478] | [-0.08222, -0.03588] | [-0.09371, +0.01994] | 0 |
| Replay feature | First 25 | -0.145868 | [-0.15162, -0.14011] | [-0.15521, -0.13652] | [-0.18402, -0.10479] | 0 |
| Replay feature | Next 75 | -0.134137 | [-0.14457, -0.12370] | [-0.15109, -0.11719] | [-0.16820, -0.07964] | 0 |
| Replay feature | Last 100 | -0.085463 | [-0.09973, -0.07119] | [-0.10863, -0.06229] | [-0.13202, +0.00438] | 0 |
| Displaced feature | First 25 | -0.027112 | [-0.03138, -0.02284] | [-0.03404, -0.02018] | [-0.03385, -0.01903] | 0 |
| Displaced feature | Next 75 | +0.001042 | [-0.00639, +0.00847] | [-0.01102, +0.01311] | [-0.00966, +0.01719] | 6 |
| Displaced feature | Last 100 | -0.031668 | [-0.03645, -0.02689] | [-0.03943, -0.02390] | [-0.04985, -0.01352] | 0 |
| Detached feature | First 25 | -0.003906 | [-0.02432, +0.01650] | [-0.03705, +0.02924] | [-0.01441, -0.00042] | 10 |
| Detached feature | Next 75 | +0.023111 | [+0.00498, +0.04124] | [-0.00633, +0.05255] | [+0.01868, +0.02786] | 12 |
| Detached feature | Last 100 | +0.007761 | [-0.01218, +0.02770] | [-0.02462, +0.04014] | [+0.00499, +0.01060] | 10 |
| No prefix feature | First 25 | +0.156428 | [+0.13697, +0.17589] | [+0.12482, +0.18803] | [+0.13344, +0.17958] | 16 |
| No prefix feature | Next 75 | +0.195030 | [+0.17569, +0.21437] | [+0.16362, +0.22644] | [+0.15177, +0.21886] | 16 |
| No prefix feature | Last 100 | +0.285757 | [+0.27562, +0.29589] | [+0.26930, +0.30222] | [+0.15055, +0.32532] | 16 |
| No past feature | First 25 | +0.280225 | [+0.25588, +0.30457] | [+0.24068, +0.31977] | [+0.21329, +0.31726] | 16 |
| No past feature | Next 75 | +0.227287 | [+0.21061, +0.24397] | [+0.20020, +0.25437] | [+0.18269, +0.26856] | 16 |
| No past feature | Last 100 | +0.189282 | [+0.17562, +0.20295] | [+0.16709, +0.21147] | [+0.07682, +0.27134] | 16 |
| Linear feature | First 25 | -0.149987 | [-0.15391, -0.14607] | [-0.15635, -0.14362] | [-0.17851, -0.12054] | 0 |
| Linear feature | Next 75 | -0.051472 | [-0.06463, -0.03832] | [-0.07283, -0.03011] | [-0.08216, -0.03016] | 0 |
| Linear feature | Last 100 | -0.008487 | [-0.01506, -0.00191] | [-0.01917, +0.00219] | [-0.04388, +0.04483] | 4 |
| No update feature | First 25 | +1.853034 | [+1.84728, +1.85879] | [+1.84369, +1.86238] | [+1.67067, +2.09232] | 16 |
| No update feature | Next 75 | +2.606987 | [+2.59655, +2.61742] | [+2.59004, +2.62394] | [+2.40152, +2.92639] | 16 |
| No update feature | Last 100 | +2.481632 | [+2.46736, +2.49590] | [+2.45846, +2.50480] | [+2.25877, +2.78602] | 16 |
| Permuted feature | First 25 | +0.071984 | [+0.06235, +0.08162] | [+0.05634, +0.08763] | [+0.04718, +0.09118] | 16 |
| Permuted feature | Next 75 | +0.097097 | [+0.08481, +0.10938] | [+0.07715, +0.11705] | [+0.08191, +0.11054] | 16 |
| Permuted feature | Last 100 | +0.072557 | [+0.06348, +0.08163] | [+0.05782, +0.08729] | [+0.02213, +0.10023] | 16 |
| Online feature | First 25 | -0.145868 | [-0.15162, -0.14011] | [-0.15521, -0.13652] | [-0.18402, -0.10479] | 0 |
| Online feature | Next 75 | -0.085279 | [-0.09572, -0.07484] | [-0.10223, -0.06833] | [-0.10802, -0.04430] | 0 |
| Online feature | Last 100 | -0.061229 | [-0.07550, -0.04696] | [-0.08440, -0.03806] | [-0.08243, -0.01257] | 0 |

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Changed weights | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.147569 | 5.569150 | 5.530554 | 5.749091 | — | — | — | — |
| R2 | 6.158944 | 5.589322 | 5.553455 | 5.767241 | 1289 | 14372 | -0.018150 | [-0.021002, -0.016258] |
| R3 | 6.158619 | 5.589618 | 5.552575 | 5.766938 | 1282 | 14351 | +0.000303 | [-0.000811, +0.001048] |
| R4 | 6.163205 | 5.589966 | 5.555374 | 5.769515 | 1275 | 14345 | -0.002577 | [-0.003565, -0.001611] |
| Raw | 5.617385 | 5.345350 | 5.528251 | 5.496995 | — | — | — | — |
| Random | 6.001098 | 5.490453 | 5.504257 | 5.665269 | — | — | — | — |
| Local | 5.940608 | 5.442357 | 5.450838 | 5.611268 | — | — | — | — |
| Replay | 6.001098 | 5.444432 | 5.438668 | 5.628066 | — | — | — | — |
| Online | 6.001098 | 5.481075 | 5.469107 | 5.650426 | — | — | — | — |

Each round adds two chronological 128-byte segments from each of eight donors. The three transitions changed 9, 9, 9 of nine maps respectively. Each transition compares 1,296 matrix entries and 14,400 forecast codes. All rounds reuse the same queries. R4 pools eight times the historical observations of the local fit. Only the paired foreign fit with one segment per donor matches the local fit's historical volume.

### Last 100 bytes of the chronological query

Positive savings favor R4. Removing weather as a destination preserves its historical observations as a donor for the other homes.

| Comparison | Bits saved per byte | Drop one home | Without weather |
| --- | ---: | ---: | ---: |
| R4 vs Random | -0.002721 | [-0.023385, +0.026500] | -0.011021 |
| R4 vs Local | -0.061464 | [-0.096264, +0.022527] | -0.078038 |
| R4 vs Replay | -0.087877 | [-0.137581, +0.006961] | -0.112671 |
| R4 vs Online | -0.063643 | [-0.087997, -0.009987] | -0.083723 |
| R4 vs Detached | +0.018005 | [+0.014421, +0.019953] | +0.015020 |

Detached uses the same 64 historical segments as R4 in this comparison. The paired version of Detached uses the same eight segments as its matching Feature map.

The [order analysis](ORDER.md) checks three positive nonshrinking gains, robustness across 2,520 schedules and lower late loss than all five controls with every single omission. These diagnostics cannot qualify a method for implementation.

## Destination differences

The first two columns give percentages of the original charge. Remaining columns give mean prefix losses in raw bits per byte.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Raw | Random | Local | Replay | Online |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000000000 | +0.00000000000 | 6.843660 | 6.870064 | 6.875722 | 6.881412 | 6.718161 | 6.777739 | 6.997738 | 6.884621 | 6.779377 |
| ECG | 0.00000000000 | +0.00000000000 | 5.037794 | 5.056810 | 5.047592 | 5.051710 | 4.244108 | 4.739898 | 4.621672 | 4.679925 | 4.722675 |
| EEG | 0.00000000000 | +0.00000000000 | 5.438184 | 5.468329 | 5.472137 | 5.482448 | 5.186753 | 5.459343 | 5.050312 | 5.089299 | 5.373663 |
| Weather | 0.00000000000 | +0.00000000000 | 5.160873 | 5.156209 | 5.150905 | 5.155915 | 4.785905 | 5.092937 | 5.098752 | 5.124185 | 5.078019 |
| Microscopy | 0.00000000000 | +0.00000000000 | 4.745538 | 4.769882 | 4.769399 | 4.764072 | 3.917482 | 4.534181 | 4.295580 | 4.499636 | 4.520549 |
| Astronomy | 0.00000000000 | +0.00000000000 | 5.860997 | 5.883684 | 5.885471 | 5.894493 | 5.937110 | 5.871664 | 5.951733 | 5.812942 | 5.865665 |
| Seismogram | 0.00000000000 | +0.00000000000 | 7.979991 | 7.993211 | 7.997997 | 7.996034 | 8.541230 | 8.083624 | 7.936205 | 7.983325 | 8.064448 |
| Satellite | 0.00000000000 | +0.00000000000 | 4.691594 | 4.724883 | 4.717018 | 4.715740 | 4.116022 | 4.564080 | 4.467049 | 4.648886 | 4.583182 |
| Multilingual | 0.00000000000 | +0.00000000000 | 5.983185 | 5.982094 | 5.986197 | 5.983811 | 6.026185 | 5.863958 | 6.082368 | 5.929775 | 5.866260 |

### Drop each destination from scoring

Training histories stay fixed. All three columns give percentages of the original charge. The final two columns use the decision locked on support.

| Omitted | Opportunity | Full vs Base | Full vs Null |
| --- | ---: | ---: | ---: |
| Speech | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| ECG | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| EEG | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Weather | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Microscopy | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Astronomy | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Seismogram | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Satellite | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Multilingual | 0.00000000000 | +0.00000000000 | +0.00000000000 |

## Weather sensitivity

The support and query start at logical bytes 16,825 and 17,025. For weather alone these correspond to bytes 5,200 and 5,400 of the [verified 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses the first 1,024 original bytes. This changes the period in a familiar kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.

With that omission, free fallback saved 0.000000000 of 855,451.426729 charged bits (0.00000000000%). Full saved +0.00000000000% against Base and +0.00000000000% against Null.

Feature savings against each control with weather omitted, in raw bits per byte.

| Control | First 25 | Next 75 | Last 100 |
| --- | ---: | ---: | ---: |
| Ridge | -0.694121 | -0.336544 | -0.124974 |
| Uniform ridge | -0.651329 | -0.474575 | -0.251903 |
| Shared ridge | -0.753765 | -0.457995 | -0.170765 |
| Partial | -0.347116 | -0.487689 | -0.264890 |
| Raw feature | -0.533261 | -0.100266 | +0.188287 |
| Random feature | -0.184016 | -0.037052 | -0.008793 |
| Local feature | -0.220572 | -0.126530 | -0.075810 |
| Replay feature | -0.184016 | -0.113900 | -0.110444 |
| Displaced feature | -0.028169 | -0.009661 | -0.035758 |
| Detached feature | -0.001852 | +0.018678 | +0.004993 |
| No prefix feature | +0.172943 | +0.210237 | +0.312949 |
| No past feature | +0.288472 | +0.207630 | +0.190921 |
| Linear feature | -0.167664 | -0.038150 | -0.011681 |
| No update feature | +1.836364 | +2.506778 | +2.290682 |
| Permuted feature | +0.071869 | +0.110542 | +0.069610 |
| Online feature | -0.184016 | -0.044295 | -0.081496 |

## Repeated decisions and forecasts

Compare each method with Feature on the same visit. Equal paths share the full forecast digest. Changed codes count individual disagreements out of 230,400 ticks for support and query separately.

| Rule | Equal support paths | Equal query paths | Changed support codes | Changed query codes |
| --- | ---: | ---: | ---: | ---: |
| Raw feature | 0 | 0 | 230,100 | 230,106 |
| Random feature | 0 | 0 | 230,090 | 230,086 |
| Local feature | 0 | 0 | 230,060 | 230,066 |
| Replay feature | 0 | 0 | 230,058 | 230,078 |
| Feature | 144 | 144 | 0 | 0 |
| Displaced feature | 0 | 0 | 221,996 | 225,806 |
| Detached feature | 0 | 0 | 230,006 | 229,992 |
| No prefix feature | 0 | 0 | 216,806 | 216,976 |
| No past feature | 0 | 0 | 230,082 | 230,086 |
| Linear feature | 0 | 0 | 230,030 | 230,048 |
| No update feature | 0 | 0 | 230,098 | 230,108 |
| Permuted feature | 0 | 0 | 230,050 | 230,020 |
| Online feature | 0 | 0 | 230,078 | 230,076 |

Feature reproduced a Base path on 0 of 144 queries. Within visits, 5,536 of 36,720 query forecasts repeated a path. Across support and query, 11,173 of 73,440 forecasts repeated a path.

Seeds eight places apart use the same historical panel. Map digests cover all 144 quantized matrix entries. The counts below compare the eight foreign panels with one another and with Local. Each panel contributes one comparison with Local.

| Home | Unique maps | Unique query paths | Local map matches | Local query path matches |
| --- | ---: | ---: | ---: | ---: |
| Speech | 8 | 8 | 0 | 0 |
| ECG | 8 | 8 | 0 | 0 |
| EEG | 8 | 8 | 0 | 0 |
| Weather | 8 | 8 | 0 | 0 |
| Microscopy | 8 | 8 | 0 | 0 |
| Astronomy | 8 | 8 | 0 | 0 |
| Seismogram | 8 | 8 | 0 | 0 |
| Satellite | 8 | 8 | 0 | 0 |
| Multilingual | 8 | 8 | 0 | 0 |

## Support-selected forecasts

Loss is in raw bits per byte. Lower is better. The first least costly method on the full 200 support bytes remains fixed through all query prefixes. Native contains the original seven methods. Previous contains columns 0–241 including all Ridge controls. Base adds controls 242–245. Full adds Feature to Base. Null adds Displaced to Base. Restricted menus remove the first six native controls and retain the uniform native prediction.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.093330 | 5.736275 | 5.788016 |
| Delayed | 5.937656 | 5.520559 | 5.593556 |
| Transfer | 6.073891 | 5.792277 | 5.853564 |
| Cold | 6.611732 | 6.408813 | 6.535452 |
| Fresh0 | 6.616877 | 6.149924 | 6.095213 |
| Fresh14 | 6.419174 | 5.925208 | 5.902360 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 6.335108 | 5.909131 | 5.894704 |
| Phase | 6.045764 | 6.215108 | 6.433682 |
| Shared | 5.894240 | 5.831077 | 5.863095 |
| Split | 5.626393 | 5.407884 | 5.510976 |
| Xor | 5.900517 | 5.421274 | 5.598009 |
| Sub | 6.117107 | 5.710632 | 5.814628 |
| Add | 6.201998 | 6.159922 | 6.399895 |
| Memory0 | 5.900517 | 5.421274 | 5.598009 |
| Memory1 | 6.186788 | 6.063138 | 6.330061 |
| Memory2 | 5.809018 | 5.364589 | 5.507140 |
| Memory3 | 6.234463 | 6.161227 | 6.383349 |
| Memory4 | 5.931107 | 5.424226 | 5.528074 |
| Memory5 | 6.309114 | 6.153762 | 6.383254 |
| Memory6 | 5.608146 | 5.039894 | 5.210306 |
| Memory7 | 6.226545 | 6.148052 | 6.373449 |
| Memory8 | 6.226545 | 6.148052 | 6.373449 |
| Memory9 | 5.608146 | 5.039894 | 5.210306 |
| Memory10 | 6.309114 | 6.153762 | 6.383254 |
| Memory11 | 5.931107 | 5.424226 | 5.528074 |
| Memory12 | 6.234463 | 6.161227 | 6.383349 |
| Memory13 | 5.809018 | 5.364589 | 5.507140 |
| Memory14 | 6.186788 | 6.063138 | 6.330061 |
| Memory15 | 5.900517 | 5.421274 | 5.598009 |
| Small private | 5.534929 | 4.909879 | 5.090955 |
| Small | 5.491223 | 4.897510 | 5.083712 |
| Uniform | 5.623457 | 5.371530 | 5.568887 |
| Private | 5.485933 | 4.860010 | 5.060515 |
| Adapt | 5.464708 | 4.846352 | 5.052476 |
| Marginal | 5.900517 | 5.421274 | 5.598009 |
| Winner | 6.122035 | 5.210439 | 5.248748 |
| Runner | 5.971253 | 5.335844 | 5.398014 |
| Nearest | 5.668576 | 4.950718 | 5.109236 |
| Half | 5.807506 | 5.126283 | 5.224324 |
| Matching | 5.976808 | 5.498967 | 5.621820 |
| Positive | 6.251370 | 5.254095 | 5.274039 |
| Online | 5.788833 | 5.114358 | 5.174289 |
| Graph | 5.760252 | 5.014201 | 5.154386 |
| Static | 5.806205 | 5.236645 | 5.320198 |
| Refit | 5.786045 | 5.224081 | 5.295528 |
| Arrival | 6.803674 | 6.651776 | 6.806308 |
| Reverse | 5.324816 | 5.195548 | 5.410613 |
| Random | 6.620925 | 6.586144 | 6.733911 |
| Independent | 5.841155 | 5.270491 | 5.340702 |
| Span | 5.792460 | 5.255657 | 5.318382 |
| None | 5.900517 | 5.421274 | 5.598009 |
| One | 5.525681 | 5.152283 | 5.268887 |
| Immediate | 5.568178 | 5.145688 | 5.256404 |
| Threshold | 5.555110 | 5.144746 | 5.240729 |
| Growth | 5.527247 | 5.153194 | 5.267770 |
| Shuffle growth | 5.528454 | 5.153078 | 5.267565 |
| Local growth | 5.539662 | 5.129672 | 5.233493 |
| Random mask | 5.528391 | 5.159691 | 5.274052 |
| Exclusive | 5.527310 | 5.152551 | 5.267253 |
| Hard single | 5.527765 | 5.156816 | 5.274321 |
| Mixture growth | 5.529649 | 5.146867 | 5.254910 |
| Local mixture growth | 5.540274 | 5.145676 | 5.251938 |
| Global change | 6.239610 | 6.309019 | 6.533608 |
| Phase change | 5.900517 | 5.421274 | 5.598009 |
| Suffix change | 5.965970 | 5.873542 | 6.113311 |
| Separate | 5.780507 | 5.069372 | 5.183486 |
| Always merge | 5.780507 | 5.128575 | 5.243907 |
| Validation | 5.780507 | 5.065218 | 5.181311 |
| Distance | 5.780507 | 5.093712 | 5.195624 |
| Merge | 5.780507 | 5.071367 | 5.183218 |
| Shuffle merge | 5.780507 | 5.088379 | 5.203062 |
| Local merge | 5.780507 | 5.069311 | 5.177652 |
| Random pairs | 5.780507 | 5.234871 | 5.438907 |
| No validation | 5.780507 | 5.077002 | 5.187662 |
| No distance | 5.780507 | 5.075210 | 5.185726 |
| Fresh pairs | 5.780507 | 5.065610 | 5.174911 |
| Memoryless age | 5.880449 | 5.420914 | 5.602694 |
| All ages | 6.504483 | 6.012374 | 5.910268 |
| First age | 6.112774 | 5.523851 | 5.638220 |
| Flat hazard | 6.462553 | 6.567440 | 6.780410 |
| Falling | 5.960194 | 5.742926 | 5.872830 |
| Rising | 7.715252 | 8.337102 | 8.499024 |
| Private hazard | 6.018027 | 5.480878 | 5.573549 |
| Duration | 5.948769 | 5.446760 | 5.613363 |
| Shuffle cuts | 5.940742 | 5.443962 | 5.611004 |
| Local duration | 6.012773 | 5.457165 | 5.567968 |
| Scrambled | 5.938221 | 5.441887 | 5.611877 |
| Shared counts | 6.232357 | 6.217091 | 6.425727 |
| Short age | 5.911767 | 5.434705 | 5.607568 |
| Deny | 5.899978 | 5.646254 | 5.775203 |
| Allow | 5.811829 | 5.326234 | 5.405390 |
| Recent | 5.848287 | 5.360719 | 5.441617 |
| Restart | 6.035052 | 6.174204 | 6.370382 |
| No archive | 5.921391 | 5.632834 | 5.759970 |
| Private regime | 5.807780 | 5.298200 | 5.342948 |
| Regime | 5.804182 | 5.333958 | 5.399518 |
| Shuffle reads | 5.837517 | 5.452396 | 5.545033 |
| Local regime | 5.785126 | 5.323229 | 5.383245 |
| Swap identity | 5.788748 | 5.399595 | 5.535437 |
| No fit | 5.802685 | 5.343955 | 5.408991 |
| No lag | 5.807590 | 5.318788 | 5.388422 |
| No size | 5.845939 | 5.483744 | 5.585700 |
| Never commit | 6.542647 | 6.646371 | 6.735578 |
| Delayed commit | 5.827146 | 5.352562 | 5.418465 |
| Positive credit | 5.902144 | 5.432582 | 5.477867 |
| Private commit | 5.870150 | 5.332297 | 5.392877 |
| Consolidate | 5.835964 | 5.371122 | 5.427974 |
| Shuffle credit | 5.857038 | 5.383635 | 5.442681 |
| Local commit | 5.834643 | 5.409528 | 5.474977 |
| No credit | 5.892945 | 5.415642 | 5.459864 |
| No return | 5.836847 | 5.367696 | 5.425693 |
| No size commit | 5.872021 | 5.428121 | 5.495642 |
| Invert credit | 5.889869 | 5.396156 | 5.444025 |
| Duplicate history | 5.811829 | 5.326234 | 5.405390 |
| Always branch | 5.800534 | 5.279054 | 5.360759 |
| Close branch | 5.840390 | 5.301837 | 5.370765 |
| Private branch | 5.803902 | 5.245713 | 5.296573 |
| Branch | 5.810473 | 5.311212 | 5.397209 |
| Shuffle branch | 5.808704 | 5.312930 | 5.394524 |
| Local branch | 5.798961 | 5.303462 | 5.365307 |
| No close | 5.803251 | 5.300581 | 5.385167 |
| No mature | 5.815262 | 5.310634 | 5.394785 |
| Invert close | 5.807196 | 5.306303 | 5.389066 |
| Invert mature | 5.817137 | 5.299937 | 5.371836 |
| Residual base | 5.522946 | 5.338089 | 5.447028 |
| Online matrix | 5.503821 | 5.299123 | 5.368848 |
| Local matrix | 5.362114 | 5.203173 | 5.300384 |
| Retrieval64 | 5.937596 | 5.993726 | 6.226657 |
| Influence | 5.441701 | 5.280521 | 5.389450 |
| Shuffle matrix | 5.513408 | 5.325806 | 5.430758 |
| Diag matrix | 5.480412 | 5.296794 | 5.398907 |
| Nonnegative | 5.463093 | 5.289224 | 5.388901 |
| Transpose matrix | 5.458028 | 5.291031 | 5.393818 |
| Offdiag matrix | 5.475994 | 5.315703 | 5.430542 |
| Erased trace | 5.522946 | 5.338089 | 5.447028 |
| Short trace | 5.499130 | 5.312676 | 5.425972 |
| Flat delta | 5.682247 | 5.508887 | 5.634998 |
| Online delta | 5.396522 | 4.942454 | 5.040509 |
| Local delta | 5.165541 | 5.010789 | 5.255452 |
| Marginal delta | 6.284643 | 6.243753 | 6.341279 |
| Displacement | 5.532634 | 5.469933 | 5.624434 |
| Shuffle delta | 6.112780 | 6.127825 | 6.262296 |
| Unsigned delta | 5.506408 | 5.433759 | 5.578656 |
| High delta | 5.693403 | 5.720018 | 5.873441 |
| Low delta | 6.749318 | 6.860257 | 6.944626 |
| Zero delta | 5.762200 | 5.718377 | 5.919051 |
| Independence | 5.980091 | 5.899542 | 6.199508 |
| Online rank | 5.793622 | 5.603261 | 5.827280 |
| Local rank | 5.663856 | 5.506684 | 5.814406 |
| Fixed rank | 7.609109 | 7.540705 | 7.551602 |
| Copula | 5.987900 | 5.906231 | 6.197756 |
| Shuffle rank | 5.975034 | 5.892465 | 6.195586 |
| Transpose rank | 6.000232 | 5.906442 | 6.196136 |
| High rank | 6.032467 | 5.966685 | 6.242709 |
| Low rank | 5.996478 | 5.933600 | 6.232924 |
| Fixed independence | 8.000000 | 8.000000 | 8.000000 |
| Prefix | 5.747651 | 5.349103 | 5.526347 |
| Online event | 5.655878 | 5.124913 | 5.235601 |
| Local event | 5.359082 | 4.979903 | 5.163400 |
| Recency | 5.820327 | 5.609796 | 5.735035 |
| Novelty | 5.588916 | 5.303222 | 5.426207 |
| Shuffle event | 5.830216 | 5.533531 | 5.655580 |
| Private novelty | 5.622413 | 5.278677 | 5.394485 |
| Private returns | 5.620122 | 5.166836 | 5.284542 |
| Flat event | 6.036833 | 5.877230 | 6.013722 |
| Fair event | 5.694789 | 5.497825 | 5.655668 |
| Direct graph | 5.773580 | 5.258200 | 5.419042 |
| Online graph | 5.571796 | 4.937589 | 5.015089 |
| Local graph | 5.355282 | 4.813263 | 4.928350 |
| Uniform graph | 5.765248 | 5.262803 | 5.380544 |
| Links | 5.577467 | 4.985580 | 5.092447 |
| Rewired | 5.699642 | 5.219957 | 5.368617 |
| No bits | 5.640156 | 5.500375 | 5.634148 |
| No frequency | 5.663647 | 5.065824 | 5.168880 |
| No direct | 5.580751 | 5.053730 | 5.186708 |
| No reverse | 5.546580 | 4.991011 | 5.108176 |
| No peers | 5.580304 | 4.996080 | 5.102486 |
| Shuffle graph | 5.741724 | 5.221059 | 5.340124 |
| Empirical spectrum | 6.246939 | 6.130187 | 6.399526 |
| Online spectrum | 5.566568 | 4.960397 | 5.061977 |
| Local spectrum | 5.466633 | 4.896341 | 5.039795 |
| Neutral spectrum | 5.596764 | 5.053142 | 5.194877 |
| Spectrum | 5.483602 | 4.961177 | 5.114063 |
| Shuffle spectrum | 5.567677 | 5.033494 | 5.183426 |
| No movement | 5.502084 | 4.983315 | 5.160955 |
| No population | 5.503516 | 4.967805 | 5.119779 |
| No long | 5.483668 | 4.958251 | 5.111093 |
| No direct spectrum | 5.494935 | 4.989537 | 5.141939 |
| No bits spectrum | 6.251869 | 5.839823 | 5.881906 |
| Good turing | 5.940977 | 5.758621 | 5.976134 |
| Recency gaps | 8.223712 | 7.488781 | 7.528245 |
| Online gaps | 5.598832 | 5.077237 | 5.217227 |
| Local gaps | 5.557340 | 5.023106 | 5.176612 |
| Neutral gaps | 5.596764 | 5.053142 | 5.194877 |
| Gaps | 5.555001 | 5.082704 | 5.235542 |
| Rotated gaps | 5.550511 | 5.086849 | 5.224905 |
| No relative | 5.623975 | 5.096394 | 5.250011 |
| No spread | 5.556722 | 5.058233 | 5.211241 |
| No age gaps | 5.530819 | 5.063647 | 5.143607 |
| No direct gaps | 5.568900 | 5.134559 | 5.277577 |
| No bits gaps | 6.266410 | 6.032972 | 6.085265 |
| Frequency gaps | 6.312390 | 6.173166 | 6.436126 |
| Uniform analogy | 5.639099 | 5.127268 | 5.285017 |
| Online analogy | 5.584108 | 4.958277 | 5.037094 |
| Local analogy | 5.431373 | 4.842770 | 4.971412 |
| Copy analogy | 5.619295 | 5.126239 | 5.297964 |
| Analogy | 5.584909 | 5.011167 | 5.125164 |
| Displaced analogy | 5.613956 | 5.050979 | 5.178210 |
| No match | 5.592298 | 5.002250 | 5.116880 |
| No votes | 5.609940 | 5.003450 | 5.138956 |
| No support | 5.601131 | 5.025046 | 5.133960 |
| Xor analogy | 5.680945 | 5.116361 | 5.266225 |
| Add analogy | 5.608248 | 5.044479 | 5.181701 |
| Rotated analogy | 5.595570 | 5.016596 | 5.135535 |
| Bits analogy | 5.747651 | 5.349103 | 5.526347 |
| Position partial | 5.840611 | 5.410916 | 5.597695 |
| Online partial | 5.779475 | 5.038990 | 5.127677 |
| Local partial | 5.767330 | 5.059629 | 5.201867 |
| Half partial | 5.788484 | 5.191027 | 5.303430 |
| Partial | 5.768990 | 5.116577 | 5.213940 |
| Displaced partial | 6.277509 | 6.087838 | 6.217331 |
| No depth partial | 5.749971 | 5.104810 | 5.196929 |
| No count partial | 5.776278 | 5.141083 | 5.253984 |
| No disagreement | 5.773929 | 5.166580 | 5.252551 |
| Short partial | 5.746269 | 5.114805 | 5.233156 |
| Exact partial | 5.756883 | 5.128097 | 5.224563 |
| Raw partial | 5.780708 | 5.519197 | 5.687373 |
| Long partial | 5.924298 | 5.270494 | 5.421595 |
| Isotropic ridge | 5.581684 | 5.213247 | 5.299305 |
| Online ridge | 5.571108 | 5.114643 | 5.210639 |
| Local ridge | 5.433930 | 5.112608 | 5.257342 |
| Uniform ridge | 5.531765 | 5.069972 | 5.179094 |
| Ridge | 5.459256 | 5.138160 | 5.267120 |
| Displaced ridge | 5.556633 | 5.303755 | 5.528620 |
| Diagonal ridge | 5.914033 | 5.420823 | 5.438833 |
| No prefix ridge | 5.949168 | 5.582701 | 5.648574 |
| No past ridge | 5.678433 | 5.476064 | 5.701404 |
| No products ridge | 5.473523 | 5.188799 | 5.299732 |
| Shared ridge | 5.434241 | 5.062294 | 5.211936 |
| No second ridge | 5.437889 | 5.121421 | 5.258127 |
| No shrinkage ridge | 5.555247 | 5.279680 | 5.394698 |
| Raw feature | 5.617385 | 5.345350 | 5.528251 |
| Random feature | 6.001098 | 5.490453 | 5.504257 |
| Local feature | 5.940608 | 5.442357 | 5.450838 |
| Replay feature | 6.001098 | 5.444432 | 5.438668 |
| Feature | 6.146966 | 5.581501 | 5.549935 |
| Displaced feature | 6.119854 | 5.575505 | 5.531103 |
| Detached feature | 6.143060 | 5.597858 | 5.561993 |
| No prefix feature | 6.303394 | 5.766881 | 5.785503 |
| No past feature | 6.427191 | 5.822023 | 5.764837 |
| Linear feature | 5.996979 | 5.505401 | 5.507641 |
| No update feature | 8.000000 | 8.000000 | 8.000000 |
| Permuted feature | 6.218950 | 5.672320 | 5.631623 |
| Online feature | 6.001098 | 5.481075 | 5.469107 |
| Native | 5.939427 | 5.521823 | 5.594718 |
| Previous | 5.034521 | 4.448036 | 4.558799 |
| Base | 5.034521 | 4.448036 | 4.558799 |
| Full | 5.034521 | 4.448036 | 4.558799 |
| Null | 5.034521 | 4.448036 | 4.558799 |
| Restricted base | 5.034521 | 4.448036 | 4.558799 |
| Restricted full | 5.034521 | 4.448036 | 4.558799 |
| Restricted null | 5.034521 | 4.448036 | 4.558799 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Full vs Null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Null vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted full vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted full vs Restricted null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted null vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Previous vs Native | +3.10975538833 | [+3.03006405496, +3.18928929279] | [+3.03520652526, +3.18414682249] | [+2.65567859508, +3.40795851469] | 16 | 144 |
| Full vs Pool | +3.69002366581 | [+3.63806872494, +3.74181941669] | [+3.63585044825, +3.74403769338] | [+3.25662160421, +4.06023085984] | 16 | 144 |
| Full vs Delayed | +3.10626857513 | [+3.02786190563, +3.18452037323] | [+3.03132870704, +3.18105357181] | [+2.65177933845, +3.40795851469] | 16 | 144 |
| Feature vs Base | -2.97531928173 | [-3.01557599444, -2.93510183412] | [-3.04055758636, -2.91012024220] | [-3.24068476247, -2.42832317195] | 0 | 144 |
| Online feature vs Replay feature | -0.09137391540 | [-0.09142203016, -0.09132596742] | [-0.09142112638, -0.09132687120] | [-0.16043401239, +0.04810068189] | 0 | 144 |
| Local feature vs Random feature | +0.16036049519 | [+0.16027634686, +0.16044493621] | [+0.16027793299, +0.16044335008] | [-0.04488535135, +0.27549465715] | 16 | 144 |
| Detached feature vs Random feature | -0.17331974412 | [-0.22343263875, -0.12319933816] | [-0.25470489548, -0.09192708143] | [-0.23631290004, -0.11491683092] | 0 | 144 |
| Raw feature vs Random feature | -0.07202715389 | [-0.07206508123, -0.07198935802] | [-0.07206436881, -0.07199007045] | [-0.24070417437, +0.14659855675] | 0 | 144 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Base vs Native | +3.10975538833 | [+3.03006405496, +3.18928929279] | [+3.03520652526, +3.18414682249] | [+2.65567859508, +3.40795851469] | 16 | 144 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Full vs Native | +3.10975538833 | [+3.03006405496, +3.18928929279] | [+3.03520652526, +3.18414682249] | [+2.65567859508, +3.40795851469] | 16 | 144 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Null vs Native | +3.10975538833 | [+3.03006405496, +3.18928929279] | [+3.03520652526, +3.18414682249] | [+2.65567859508, +3.40795851469] | 16 | 144 |
| Feature vs Previous | -2.97531928173 | [-3.01557599444, -2.93510183412] | [-3.04055758636, -2.91012024220] | [-3.24068476247, -2.42832317195] | 0 | 144 |
| Feature vs Native | +0.13443610660 | [+0.05244821871, +0.21622730048] | [+0.05656059829, +0.21211492090] | [-0.02609694689, +0.24719730966] | 14 | 144 |
| Feature vs Pool | +0.71470438408 | [+0.64860217634, +0.78060813674] | [+0.63133991008, +0.79787040299] | [+0.48775782126, +0.83893309089] | 16 | 144 |
| Feature vs Delayed | +0.13094929340 | [+0.05021571747, +0.21148873283] | [+0.05266969969, +0.20903475061] | [-0.03002507377, +0.24328161179] | 14 | 144 |
| Feature vs Transfer | +0.91147452533 | [+0.82935615408, +0.99335313257] | [+0.80786368183, +1.01484560482] | [+0.72987902750, +1.03746764593] | 16 | 144 |
| Feature vs Cold | +2.95845136332 | [+2.76206518192, +3.15474942549] | [+2.75408227399, +3.16273233343] | [+2.54725084091, +3.34479712878] | 16 | 144 |
| Feature vs Fresh0 | +1.63688698214 | [+1.52477296537, +1.74895818130] | [+1.51389216495, +1.75983898172] | [+1.36511537792, +1.85813371096] | 16 | 144 |
| Feature vs Fresh14 | +1.05795542692 | [+0.94435438420, +1.17147075489] | [+0.93316565635, +1.18265948274] | [+0.83561045841, +1.21071247337] | 16 | 144 |
| Feature vs Neutral | +7.35492018036 | [+7.32186788700, +7.38796866272] | [+7.30148200804, +7.40835454168] | [+6.83214647685, +8.32843016747] | 16 | 144 |
| Feature vs Top4 | +1.03497420294 | [+1.00164114851, +1.06829191095] | [+0.98085150586, +1.08908155359] | [+0.84674520005, +1.21369540175] | 16 | 144 |
| Feature vs Phase | +2.65294664472 | [+2.61971687238, +2.68616402383] | [+2.59901714160, +2.70686375461] | [+1.98023424721, +3.12147749839] | 16 | 144 |
| Feature vs Shared | +0.94008340589 | [+0.90674363013, +0.97340766203] | [+0.88594900006, +0.99420229210] | [+0.66707235766, +1.16748405324] | 16 | 144 |
| Feature vs Split | -0.11695084935 | [-0.15037044354, -0.08354870413] | [-0.17121850123, -0.06270064644] | [-0.54623212739, +0.12001585321] | 0 | 144 |
| Feature vs Xor | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 | 144 |
| Feature vs Sub | +0.79459001976 | [+0.76123979602, +0.82792445832] | [+0.74043758015, +0.84872667419] | [-0.07633095737, +1.31179641534] | 16 | 144 |
| Feature vs Add | +2.55152107516 | [+2.51828545874, +2.58474411321] | [+2.49757982062, +2.60544975133] | [+2.14879328006, +2.86740373770] | 16 | 144 |
| Feature vs Memory0 | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 | 144 |
| Feature vs Memory1 | +2.34188386784 | [+2.30863590440, +2.37511887029] | [+2.28791817146, +2.39583660322] | [+1.92698931348, +2.63953288660] | 16 | 144 |
| Feature vs Memory2 | -0.12846701153 | [-0.16188752518, -0.09506396786] | [-0.18273614349, -0.07421534956] | [-0.56098578337, +0.28597815426] | 0 | 144 |
| Feature vs Memory3 | +2.50184983899 | [+2.46861132971, +2.53507567924] | [+2.44790281183, +2.55578419712] | [+2.09913948171, +2.80157297851] | 16 | 144 |
| Feature vs Memory4 | -0.06562482801 | [-0.09904033730, -0.03222667399] | [-0.11988589081, -0.01138112049] | [-0.49620842159, +0.34771824989] | 2 | 144 |
| Feature vs Memory5 | +2.50156573837 | [+2.46832721249, +2.53479159472] | [+2.44761867817, +2.55550012904] | [+2.08872213733, +2.80533904149] | 16 | 144 |
| Feature vs Memory6 | -1.01954218056 | [-1.05303708240, -0.98606637514] | [-1.07392768186, -0.96517577567] | [-1.66543751932, -0.49896926092] | 0 | 144 |
| Feature vs Memory7 | +2.47213059642 | [+2.43889034659, +2.50535812298] | [+2.41818010987, +2.52606835970] | [+2.07934829305, +2.77396427472] | 16 | 144 |
| Feature vs Memory8 | +2.47213059642 | [+2.43889034659, +2.50535812298] | [+2.41818010987, +2.52606835970] | [+2.07934829305, +2.77396427472] | 16 | 144 |
| Feature vs Memory9 | -1.01954218056 | [-1.05303708240, -0.98606637514] | [-1.07392768186, -0.96517577567] | [-1.66543751932, -0.49896926092] | 0 | 144 |
| Feature vs Memory10 | +2.50156573837 | [+2.46832721249, +2.53479159472] | [+2.44761867817, +2.55550012904] | [+2.08872213733, +2.80533904149] | 16 | 144 |
| Feature vs Memory11 | -0.06562482801 | [-0.09904033730, -0.03222667399] | [-0.11988589081, -0.01138112049] | [-0.49620842159, +0.34771824989] | 2 | 144 |
| Feature vs Memory12 | +2.50184983899 | [+2.46861132971, +2.53507567924] | [+2.44790281183, +2.55578419712] | [+2.09913948171, +2.80157297851] | 16 | 144 |
| Feature vs Memory13 | -0.12846701153 | [-0.16188752518, -0.09506396786] | [-0.18273614349, -0.07421534956] | [-0.56098578337, +0.28597815426] | 0 | 144 |
| Feature vs Memory14 | +2.34188386784 | [+2.30863590440, +2.37511887029] | [+2.28791817146, +2.39583660322] | [+1.92698931348, +2.63953288660] | 16 | 144 |
| Feature vs Memory15 | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 | 144 |
| Feature vs Small private | -1.37782386187 | [-1.41135047320, -1.34431700091] | [-1.43225717753, -1.32341029658] | [-1.80818542201, -0.90522752604] | 0 | 144 |
| Feature vs Small | -1.39956642425 | [-1.43207139656, -1.36707770253] | [-1.45234116994, -1.34680792914] | [-1.83216907088, -0.92596651914] | 0 | 144 |
| Feature vs Uniform | +0.05689283534 | [+0.02348699074, +0.09028154829] | [+0.00264745195, +0.11112108708] | [-0.28003979094, +0.39414633970] | 12 | 144 |
| Feature vs Private | -1.46920394659 | [-1.50273881009, -1.43568900025] | [-1.52364955112, -1.41477825922] | [-1.91161136088, -1.01301104339] | 0 | 144 |
| Feature vs Adapt | -1.49333547484 | [-1.52597293697, -1.46072001166] | [-1.54632246691, -1.44037048172] | [-1.93888018084, -1.03346634161] | 0 | 144 |
| Feature vs Marginal | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 | 144 |
| Feature vs Winner | -0.90414114601 | [-0.93762605369, -0.87067512411] | [-0.95851137142, -0.84978980637] | [-1.34286008181, -0.39477564027] | 0 | 144 |
| Feature vs Runner | -0.45605561843 | [-0.48950273577, -0.42262656901] | [-0.51036710804, -0.40176219673] | [-0.79335443173, -0.11056092060] | 0 | 144 |
| Feature vs Nearest | -1.32294521453 | [-1.35646690212, -1.28944317714] | [-1.37737116837, -1.26853891089] | [-1.77911440919, -0.83911733427] | 0 | 144 |
| Feature vs Half | -0.97745986663 | [-1.01095111159, -0.94398764128] | [-1.03183979035, -0.92309896252] | [-1.34678433541, -0.56887217117] | 0 | 144 |
| Feature vs Matching | +0.21579413641 | [+0.18240064560, +0.24917078559] | [+0.16156898563, +0.27000244556] | [-0.19136393724, +0.49249609692] | 16 | 144 |
| Feature vs Positive | -0.82821982845 | [-0.86169821943, -0.79476018468] | [-0.88258003723, -0.77387836688] | [-1.25290765964, -0.33758411705] | 0 | 144 |
| Feature vs Online | -1.12766099707 | [-1.16116535943, -1.09417592847] | [-1.18206086556, -1.07328042234] | [-1.52424608757, -0.70671010477] | 0 | 144 |
| Feature vs Graph | -1.18740781481 | [-1.23316747376, -1.14159983399] | [-1.26173212757, -1.11303518019] | [-1.61676262442, -0.75859050027] | 0 | 144 |
| Feature vs Static | -0.68965292912 | [-0.72311954575, -0.65620480678] | [-0.74399492422, -0.63532942831] | [-1.07918704569, -0.25777923741] | 0 | 144 |
| Feature vs Refit | -0.76371016281 | [-0.79718305304, -0.73025590205] | [-0.81806188129, -0.70937707379] | [-1.16008640397, -0.32948365197] | 0 | 144 |
| Feature vs Arrival | +3.77154153193 | [+3.73837059300, +3.80470211933] | [+3.71773842543, +3.82533428690] | [+3.10943967748, +4.28857584579] | 16 | 144 |
| Feature vs Reverse | -0.41823461628 | [-0.45167861792, -0.38480861352] | [-0.47254119041, -0.36394604104] | [-1.30458782800, +0.09587915156] | 0 | 144 |
| Feature vs Random | +3.55421316723 | [+3.52103160552, +3.58738398073] | [+3.50038596470, +3.60802962154] | [+3.09945468937, +4.20979633114] | 16 | 144 |
| Feature vs Independent | -0.62810006142 | [-0.66344504816, -0.59277258808] | [-0.68549322303, -0.57072441321] | [-1.03126519163, -0.20739874563] | 0 | 144 |
| Feature vs Span | -0.69510549655 | [-0.73124137756, -0.65898649979] | [-0.75378297103, -0.63644490633] | [-1.09812254582, -0.28294227293] | 0 | 144 |
| Feature vs None | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 | 144 |
| Feature vs One | -0.84368534471 | [-0.87716505941, -0.81022440544] | [-0.89804759178, -0.78934187307] | [-1.22626062013, -0.45145596066] | 0 | 144 |
| Feature vs Immediate | -0.88115818023 | [-0.91464111028, -0.84769409401] | [-0.93552537061, -0.82680983367] | [-1.26713368218, -0.49953871604] | 0 | 144 |
| Feature vs Threshold | -0.92821367380 | [-0.96170065741, -0.89474561989] | [-0.98258708071, -0.87385919659] | [-1.32120979141, -0.50283054409] | 0 | 144 |
| Feature vs Growth | -0.84703836512 | [-0.87773856796, -0.81636173942] | [-0.89688497505, -0.79721533233] | [-1.23003504512, -0.44690864170] | 0 | 144 |
| Feature vs Shuffle growth | -0.84765412765 | [-0.87913803932, -0.81619546103] | [-0.89813174450, -0.79720175585] | [-1.23009395738, -0.45333627830] | 0 | 144 |
| Feature vs Local growth | -0.94993612872 | [-0.98342498961, -0.91646623720] | [-1.00431240883, -0.89557881798] | [-1.34585831566, -0.52712247531] | 0 | 144 |
| Feature vs Random mask | -0.82818084913 | [-0.86687452731, -0.78949909518] | [-0.89101305096, -0.76536057153] | [-1.20880856946, -0.44037286054] | 0 | 144 |
| Feature vs Exclusive | -0.84858874544 | [-0.87955303556, -0.81764876435] | [-0.89886402044, -0.79833777947] | [-1.23178001816, -0.44783042997] | 0 | 144 |
| Feature vs Hard single | -0.82737235273 | [-0.87242893576, -0.78232451493] | [-0.90053915991, -0.75421429078] | [-1.20789854818, -0.43346302511] | 0 | 144 |
| Feature vs Mixture growth | -0.88564363990 | [-0.92791543651, -0.84337006602] | [-0.95429097993, -0.81699452260] | [-1.27338095130, -0.47949230038] | 0 | 144 |
| Feature vs Local mixture growth | -0.89456566386 | [-0.92804974708, -0.86110044895] | [-0.94893462449, -0.84021557154] | [-1.28353056779, -0.43975344672] | 0 | 144 |
| Feature vs Global change | +2.95291716382 | [+2.91970418044, +2.98611830148] | [+2.89902213360, +3.00680034832] | [+2.62940416820, +3.32727896451] | 16 | 144 |
| Feature vs Phase change | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 | 144 |
| Feature vs Suffix change | +1.69121563533 | [+1.65792705388, +1.72449006816] | [+1.63717276823, +1.74524435380] | [+1.26017568509, +2.10154764430] | 16 | 144 |
| Feature vs Separate | -1.10005194353 | [-1.13355388114, -1.06656924928] | [-1.15444813816, -1.04567499227] | [-1.56445277159, -0.61038020075] | 0 | 144 |
| Feature vs Always merge | -0.91867452489 | [-0.95216068533, -0.88520727676] | [-0.97304667077, -0.86432129132] | [-1.41820931097, -0.43878586339] | 0 | 144 |
| Feature vs Validation | -1.10658238806 | [-1.14008489865, -1.07309913275] | [-1.16097945136, -1.05220458004] | [-1.58134905057, -0.62017272108] | 0 | 144 |
| Feature vs Distance | -1.06361387133 | [-1.09711261816, -1.03013430135] | [-1.11800522257, -1.00924169694] | [-1.54220127480, -0.57906245772] | 0 | 144 |
| Feature vs Merge | -1.10085737601 | [-1.14778643895, -1.05395244812] | [-1.17705902086, -1.02467986622] | [-1.56786619924, -0.61451651023] | 0 | 144 |
| Feature vs Shuffle merge | -1.04128760409 | [-1.08726540404, -0.99534418590] | [-1.10920229848, -0.97340729146] | [-1.51641886639, -0.55307504904] | 0 | 144 |
| Feature vs Local merge | -1.11756671343 | [-1.15107018855, -1.08408251364] | [-1.17196523829, -1.06318746390] | [-1.60467485327, -0.62982006896] | 0 | 144 |
| Feature vs Random pairs | -0.33329764332 | [-0.48292784246, -0.18367098731] | [-0.57629457195, -0.09030425781] | [-0.79633596310, +0.18049061782] | 2 | 144 |
| Feature vs No validation | -1.08751638625 | [-1.12932335501, -1.04573892512] | [-1.15539773857, -1.01966454156] | [-1.55245374927, -0.59887881203] | 0 | 144 |
| Feature vs No distance | -1.09332971950 | [-1.12651615221, -1.06018617481] | [-1.14720612051, -1.03949620651] | [-1.56344869135, -0.60496905878] | 0 | 144 |
| Feature vs Fresh pairs | -1.12579423039 | [-1.15929842861, -1.09230932253] | [-1.18019385037, -1.07141390077] | [-1.60205975997, -0.63559256163] | 0 | 144 |
| Feature vs Memoryless age | +0.15838096643 | [+0.12498303562, +0.19176195081] | [+0.10414851877, +0.21259646767] | [-0.29139034910, +0.46934201290] | 16 | 144 |
| Feature vs All ages | +1.08169341493 | [+1.04836364278, +1.11500792594] | [+1.02757646729, +1.13579510143] | [+0.76575895872, +1.30874432547] | 16 | 144 |
| Feature vs First age | +0.26502518031 | [+0.23163547547, +0.29839813338] | [+0.21080627440, +0.31922733445] | [-0.13959019521, +0.54603568848] | 16 | 144 |
| Feature vs Flat hazard | +3.69379866940 | [+3.66062397531, +3.72696287007] | [+3.63998696886, +3.74759987652] | [+3.43649566301, +3.88857938966] | 16 | 144 |
| Feature vs Falling | +0.96930900050 | [+0.93597130267, +1.00263123206] | [+0.91517820532, +1.02342432940] | [+0.49956466752, +1.23350872125] | 16 | 144 |
| Feature vs Rising | +8.85295420895 | [+8.81991978341, +8.88598755776] | [+8.79965032735, +8.90625701382] | [+8.27901346819, +9.57904875652] | 16 | 144 |
| Feature vs Private hazard | +0.07088857083 | [+0.03748382253, +0.10427621301] | [+0.01664497416, +0.12511506138] | [-0.35629378201, +0.35624480076] | 16 | 144 |
| Feature vs Duration | +0.19040622647 | [+0.14049782851, +0.24029969907] | [+0.10936022911, +0.27143729848] | [-0.24949947028, +0.49393969176] | 16 | 144 |
| Feature vs Shuffle cuts | +0.18332495262 | [+0.14302500030, +0.22359481594] | [+0.11849330813, +0.24812650811] | [-0.26564688584, +0.48564844774] | 16 | 144 |
| Feature vs Local duration | +0.05413328635 | [+0.02072722540, +0.08752221061] | [-0.00011244944, +0.10836188545] | [-0.40855206141, +0.35241642658] | 10 | 144 |
| Feature vs Scrambled | +0.18594633403 | [+0.14110629864, +0.23075653034] | [+0.11313598712, +0.25872684186] | [-0.25241507437, +0.48859324642] | 16 | 144 |
| Feature vs Shared counts | +2.62906572112 | [+2.33232370973, +2.92586503352] | [+2.14714559042, +3.11104315283] | [+2.27791088435, +2.96540560163] | 16 | 144 |
| Feature vs Short age | +0.17300960318 | [+0.12843278537, +0.21757973462] | [+0.10061948628, +0.24539303372] | [-0.26868657289, +0.48038469983] | 16 | 144 |
| Feature vs Deny | +0.67623976203 | [+0.64288091247, +0.70958261039] | [+0.62207258069, +0.73039094217] | [+0.34859990033, +0.94835283741] | 16 | 144 |
| Feature vs Allow | -0.43391211949 | [-0.46735741125, -0.40048485524] | [-0.48822073038, -0.37962153610] | [-0.77752762995, -0.19840104216] | 0 | 144 |
| Feature vs Recent | -0.32516086038 | [-0.35859724374, -0.29174230602] | [-0.37945536595, -0.27088418381] | [-0.65125063881, -0.05376518413] | 0 | 144 |
| Feature vs Restart | +2.46292410959 | [+2.42968331910, +2.49615216001] | [+2.40897255054, +2.51686292857] | [+1.93574691159, +2.84207403566] | 16 | 144 |
| Feature vs No archive | +0.63051093420 | [+0.59714872125, +0.66385706248] | [+0.57633803950, +0.68466774423] | [+0.41964092772, +0.81546432000] | 16 | 144 |
| Feature vs Private regime | -0.62135873557 | [-0.65481960593, -0.58791623483] | [-0.67569178623, -0.56704405454] | [-0.99054500932, -0.34925246349] | 0 | 144 |
| Feature vs Regime | -0.45154000321 | [-0.53521632887, -0.36794728171] | [-0.58740326325, -0.31576034732] | [-0.79848193324, -0.19354657562] | 0 | 144 |
| Feature vs Shuffle reads | -0.01471595969 | [-0.17943176111, +0.14966017952] | [-0.17315783583, +0.14338625424] | [-0.34367119281, +0.23030338059] | 9 | 144 |
| Feature vs Local regime | -0.50039147254 | [-0.53384225695, -0.46695883696] | [-0.55470873272, -0.44609236119] | [-0.84881595435, -0.20499645800] | 0 | 144 |
| Feature vs Swap identity | -0.04351993142 | [-0.12602581311, +0.03887621646] | [-0.17747445002, +0.09032485337] | [-0.33662317209, +0.23032554454] | 6 | 144 |
| Feature vs No fit | -0.42310171883 | [-0.50944962341, -0.33688557980] | [-0.56328864088, -0.28304656232] | [-0.76542648331, -0.16061283915] | 0 | 144 |
| Feature vs No lag | -0.48484951386 | [-0.54680019152, -0.42291263132] | [-0.58545217239, -0.38426065045] | [-0.83485218604, -0.24804251431] | 0 | 144 |
| Feature vs No size | +0.10736363976 | [-0.05965753910, +0.27431502895] | [-0.16385548149, +0.37851297133] | [-0.19804395795, +0.41913663242] | 8 | 144 |
| Feature vs Never commit | +3.55921463930 | [+3.52603332644, +3.59238521308] | [+3.50538799381, +3.61303054571] | [+3.30589978886, +4.07465363827] | 16 | 144 |
| Feature vs Delayed commit | -0.39466309358 | [-0.42810515924, -0.36123898379] | [-0.44896660751, -0.34037753552] | [-0.73858591516, -0.17472247791] | 0 | 144 |
| Feature vs Positive credit | -0.21634329096 | [-0.24977085605, -0.18293335625] | [-0.27062373701, -0.16208047529] | [-0.55028215731, +0.02097909659] | 0 | 144 |
| Feature vs Private commit | -0.47147507368 | [-0.50492346458, -0.43804477884] | [-0.52578856920, -0.41717967422] | [-0.83072173614, -0.26287111551] | 0 | 144 |
| Feature vs Consolidate | -0.36611573784 | [-0.39964516179, -0.33259815711] | [-0.42056314425, -0.31168017465] | [-0.70662286939, -0.14408983868] | 0 | 144 |
| Feature vs Shuffle credit | -0.32196650493 | [-0.36476426317, -0.27914706824] | [-0.38223646897, -0.26167486244] | [-0.65843094809, -0.09581367476] | 0 | 144 |
| Feature vs Local commit | -0.22501859085 | [-0.25844685546, -0.19160797247] | [-0.27930015578, -0.17075467214] | [-0.87330510158, +0.01498870374] | 0 | 144 |
| Feature vs No credit | -0.27038661795 | [-0.34895246389, -0.19184169397] | [-0.39797026732, -0.14282389055] | [-0.59915187141, -0.05406499527] | 2 | 144 |
| Feature vs No return | -0.37296408735 | [-0.40495392258, -0.34097400293] | [-0.42491493962, -0.32101298589] | [-0.71436817181, -0.15310538012] | 0 | 144 |
| Feature vs No size commit | -0.16298347339 | [-0.37435778980, +0.04848288311] | [-0.50628214353, +0.18040723684] | [-0.47851937917, +0.08195024408] | 2 | 144 |
| Feature vs Invert credit | -0.31793460285 | [-0.36462985922, -0.27123494723] | [-0.39376850488, -0.24209630156] | [-0.65263330963, -0.09695561461] | 0 | 144 |
| Feature vs Duplicate history | -0.43391211949 | [-0.46735741125, -0.40048485524] | [-0.48822073038, -0.37962153610] | [-0.77752762995, -0.19840104216] | 0 | 144 |
| Feature vs Always branch | -0.56789236866 | [-0.60134876659, -0.53445424277] | [-0.62221843180, -0.51358457756] | [-0.93475039539, -0.26335953497] | 0 | 144 |
| Feature vs Close branch | -0.53785319992 | [-0.57130709519, -0.50441752185] | [-0.59217534299, -0.48354927405] | [-0.87906411255, -0.31443395367] | 0 | 144 |
| Feature vs Private branch | -0.76057450914 | [-0.79404713284, -0.72712050917] | [-0.81492581541, -0.70624182660] | [-1.10166313474, -0.46622659324] | 0 | 144 |
| Feature vs Branch | -0.45847133937 | [-0.50007198659, -0.41688720330] | [-0.52602463816, -0.39093455173] | [-0.80015401420, -0.17933699348] | 0 | 144 |
| Feature vs Shuffle branch | -0.46653263520 | [-0.51789381453, -0.41523040620] | [-0.53949468657, -0.39362953416] | [-0.81466912312, -0.20041874105] | 0 | 144 |
| Feature vs Local branch | -0.55423864882 | [-0.58769390832, -0.52080163644] | [-0.60856292966, -0.49993261510] | [-0.91342338784, -0.24809076243] | 0 | 144 |
| Feature vs No close | -0.49462012692 | [-0.55001539759, -0.43926336413] | [-0.58456912604, -0.40470963567] | [-0.84956553892, -0.21973049109] | 0 | 144 |
| Feature vs No mature | -0.46574715540 | [-0.51856078979, -0.41297391362] | [-0.55150295344, -0.38003174997] | [-0.81559892715, -0.21470893417] | 0 | 144 |
| Feature vs Invert close | -0.48291644750 | [-0.55251650447, -0.41338170158] | [-0.59592563815, -0.36997256791] | [-0.83646751968, -0.19072100038] | 0 | 144 |
| Feature vs Invert mature | -0.53463795489 | [-0.58111393838, -0.48823484673] | [-0.61009110473, -0.45925768038] | [-0.89274628158, -0.27598096710] | 0 | 144 |
| Feature vs Residual base | -0.30891874310 | [-0.34235380417, -0.27550148138] | [-0.36321114669, -0.25464413887] | [-0.67153925206, -0.09946435765] | 0 | 144 |
| Feature vs Online matrix | -0.54360772502 | [-0.57706209916, -0.51017157859] | [-0.59793061873, -0.48930305902] | [-0.78751561276, -0.35792465643] | 0 | 144 |
| Feature vs Local matrix | -0.74913323612 | [-0.78260488800, -0.71568018709] | [-0.80348303872, -0.69480203637] | [-0.96125775515, -0.56201709765] | 0 | 144 |
| Feature vs Retrieval64 | +2.03147175798 | [+1.99820484976, +2.06472513863] | [+1.97746949265, +2.08546049573] | [+1.80092438724, +2.30346329906] | 16 | 144 |
| Feature vs Influence | -0.48176378717 | [-0.51535294652, -0.44817810587] | [-0.53631035499, -0.42722069740] | [-0.77632262960, -0.28055388889] | 0 | 144 |
| Feature vs Shuffle matrix | -0.35776062387 | [-0.39699169782, -0.31851454606] | [-0.41880844366, -0.29669780022] | [-0.68157874668, -0.15363136381] | 0 | 144 |
| Feature vs Diag matrix | -0.45337339376 | [-0.48284265787, -0.42391515148] | [-0.50122697027, -0.40553083907] | [-0.76546026097, -0.25325569620] | 0 | 144 |
| Feature vs Nonnegative | -0.48341009396 | [-0.51458126152, -0.45224041387] | [-0.53403041747, -0.43279125793] | [-0.78927242756, -0.28279653863] | 0 | 144 |
| Feature vs Transpose matrix | -0.46865124377 | [-0.49377943973, -0.44351835852] | [-0.50945958686, -0.42783821139] | [-0.75884985751, -0.26577119860] | 0 | 144 |
| Feature vs Offdiag matrix | -0.35840739065 | [-0.39538376260, -0.32143872819] | [-0.41845389045, -0.29836860034] | [-0.69379052293, -0.14960775879] | 0 | 144 |
| Feature vs Erased trace | -0.30891874310 | [-0.34235380417, -0.27550148138] | [-0.36321114669, -0.25464413887] | [-0.67153925206, -0.09946435765] | 0 | 144 |
| Feature vs Short trace | -0.37212775023 | [-0.40515644761, -0.33911098376] | [-0.42576188960, -0.31850554178] | [-0.72886016369, -0.16350228673] | 0 | 144 |
| Feature vs Flat delta | +0.25535503632 | [+0.22196458937, +0.28872871384] | [+0.20113490465, +0.30955839856] | [-0.41819200505, +0.65262772554] | 16 | 144 |
| Feature vs Online delta | -1.52925961294 | [-1.56279993621, -1.49573931644] | [-1.58371331453, -1.47482593812] | [-2.18760072522, -0.92595621040] | 0 | 144 |
| Feature vs Local delta | -0.88401716743 | [-0.91750034325, -0.85055284065] | [-0.93838473522, -0.82966844868] | [-1.85067053353, -0.08964794872] | 0 | 144 |
| Feature vs Marginal delta | +2.37555934902 | [+2.29461952232, +2.45660648960] | [+2.24409051878, +2.50713549314] | [+1.94432704935, +2.72422344299] | 16 | 144 |
| Feature vs Displacement | +0.22364036596 | [+0.18319002987, +0.26411348003] | [+0.15794248837, +0.28936102153] | [-0.48289718567, +0.62767004837] | 16 | 144 |
| Feature vs Shuffle delta | +2.13845866167 | [+1.85363485576, +2.42346737952] | [+1.80645999330, +2.47064224198] | [+1.50196533192, +2.59859583228] | 16 | 144 |
| Feature vs Unsigned delta | +0.08621920172 | [+0.05801210465, +0.11443087442] | [+0.04040977020, +0.13203320887] | [-0.61266614602, +0.48294624104] | 16 | 144 |
| Feature vs High delta | +0.97114202068 | [+0.92892955347, +1.01336786037] | [+0.90258843625, +1.03970897760] | [+0.10473478885, +1.46545629305] | 16 | 144 |
| Feature vs Low delta | +4.18676210549 | [+4.14524875857, +4.22829634474] | [+4.11939973860, +4.25414536471] | [+3.55521096134, +4.71106390157] | 16 | 144 |
| Feature vs Zero delta | +1.10806137135 | [+0.95209249384, +1.26413053856] | [+0.85473911632, +1.36148391608] | [+0.31337699750, +1.63107904517] | 16 | 144 |
| Feature vs Independence | +1.94997283189 | [+1.91670081878, +1.98323116866] | [+1.89596089073, +2.00397109671] | [+1.44584292774, +2.41435515264] | 16 | 144 |
| Feature vs Online rank | +0.83257164017 | [+0.79922416053, +0.86590340396] | [+0.77842391781, +0.88670364668] | [+0.41275668975, +1.14910482296] | 16 | 144 |
| Feature vs Local rank | +0.79392465000 | [+0.76057437808, +0.82725913552] | [+0.73977212769, +0.84806138591] | [+0.36114280143, +1.08384943042] | 16 | 144 |
| Feature vs Fixed rank | +6.00886047603 | [+5.93291278127, +6.08487017958] | [+5.88557040782, +6.13221255303] | [+5.40421350397, +6.79973723955] | 16 | 144 |
| Feature vs Copula | +1.94471313643 | [+1.91309932625, +1.97631560269] | [+1.89339397572, +1.99602095322] | [+1.44344272292, +2.39611305440] | 16 | 144 |
| Feature vs Shuffle rank | +1.93819812806 | [+1.90048440623, +1.97587618646] | [+1.88708579191, +1.98927480078] | [+1.43854703066, +2.39522102353] | 16 | 144 |
| Feature vs Transpose rank | +1.93984868790 | [+1.90903411375, +1.97065400398] | [+1.88982699002, +1.98986112771] | [+1.43954886319, +2.39228489388] | 16 | 144 |
| Feature vs High rank | +2.07965827195 | [+2.04344254711, +2.11583286548] | [+2.02087508466, +2.13840032793] | [+1.56380517997, +2.54482100129] | 16 | 144 |
| Feature vs Low rank | +2.05028481046 | [+2.00207738168, +2.09847842473] | [+1.97201415316, +2.12854165324] | [+1.54671934713, +2.51014123264] | 16 | 144 |
| Feature vs Fixed independence | +7.35492018036 | [+7.32186788700, +7.38796866272] | [+7.30148200804, +7.40835454168] | [+6.83214647685, +8.32843016747] | 16 | 144 |
| Feature vs Prefix | -0.07080980702 | [-0.10422572801, -0.03741125078] | [-0.12507153490, -0.01656544389] | [-0.41740291572, +0.23043442859] | 2 | 144 |
| Feature vs Online event | -0.94360708702 | [-0.97709540056, -0.91013773130] | [-0.99798252977, -0.88925060208] | [-1.15202692525, -0.67074849265] | 0 | 144 |
| Feature vs Local event | -1.16034971424 | [-1.19385695537, -1.12686182654] | [-1.21475393703, -1.10596484487] | [-1.37194396493, -0.84802128989] | 0 | 144 |
| Feature vs Recency | +0.55565729218 | [+0.52228953702, +0.58900882604] | [+0.50147502439, +0.60982333868] | [+0.29225939551, +0.79541380478] | 16 | 144 |
| Feature vs Novelty | -0.37142101992 | [-0.44772820236, -0.29511150408] | [-0.49534377543, -0.24749593101] | [-0.54701127728, -0.15077307368] | 0 | 144 |
| Feature vs Shuffle event | +0.31713955566 | [+0.22978380666, +0.40446381431] | [+0.20644141358, +0.42780620739] | [+0.07103613547, +0.55466638137] | 15 | 144 |
| Feature vs Private novelty | -0.46664894835 | [-0.52674012364, -0.40655985308] | [-0.56423548254, -0.36906449418] | [-0.66058303832, -0.26886144897] | 0 | 144 |
| Feature vs Private returns | -0.79668940886 | [-0.85171798759, -0.74166890069] | [-0.88605149102, -0.70733539726] | [-0.99641200403, -0.53882379158] | 0 | 144 |
| Feature vs Flat event | +1.39225691998 | [+1.28087214292, +1.50364602339] | [+1.21137073711, +1.57314742920] | [+1.19980262110, +1.57543037464] | 16 | 144 |
| Feature vs Fair event | +0.31740341814 | [+0.28401771972, +0.35077246039] | [+0.26319114404, +0.37159903607] | [+0.05960945005, +0.54750215437] | 16 | 144 |
| Feature vs Direct graph | -0.39293179050 | [-0.42637371413, -0.35950781956] | [-0.44723507975, -0.33864645394] | [-0.63863649327, -0.01705804698] | 0 | 144 |
| Feature vs Online graph | -1.60556729661 | [-1.63911459877, -1.57204016049] | [-1.66003131015, -1.55112344911] | [-1.84196463585, -1.28697292963] | 0 | 144 |
| Feature vs Local graph | -1.86595291523 | [-1.89952438173, -1.83240209005] | [-1.92045231591, -1.81147415587] | [-2.11282539854, -1.52569767161] | 0 | 144 |
| Feature vs Uniform graph | -0.50849976240 | [-0.54195121918, -0.47506646926] | [-0.56281807890, -0.45419960954] | [-0.74108369645, -0.18907572811] | 0 | 144 |
| Feature vs Links | -1.37334382550 | [-1.40842762913, -1.33828756804] | [-1.43030394343, -1.31641125374] | [-1.57919130000, -1.06780064066] | 0 | 144 |
| Feature vs Rewired | -0.54430398259 | [-0.57442721383, -0.51418347227] | [-0.59322174880, -0.49538893729] | [-0.78890446367, -0.33754034060] | 0 | 144 |
| Feature vs No bits | +0.25280138305 | [+0.19903483881, +0.30652441164] | [+0.16549893773, +0.34006031272] | [+0.00389997760, +0.42962281895] | 16 | 144 |
| Feature vs No frequency | -1.14389848619 | [-1.18076248948, -1.10705993924] | [-1.20375282354, -1.08406960519] | [-1.32062582343, -0.79076791955] | 0 | 144 |
| Feature vs No direct | -1.09037971444 | [-1.12286468084, -1.05791672075] | [-1.14312334335, -1.03765805824] | [-1.24877732817, -0.91368826813] | 0 | 144 |
| Feature vs No reverse | -1.32612818126 | [-1.36260089719, -1.28968182190] | [-1.38534502829, -1.26693769080] | [-1.52347240533, -1.05252176774] | 0 | 144 |
| Feature vs No peers | -1.34320900522 | [-1.37869829009, -1.30774646970] | [-1.40082826156, -1.28561649822] | [-1.54639581164, -1.06509225122] | 0 | 144 |
| Feature vs Shuffle graph | -0.62983706383 | [-0.77577088872, -0.48394321765] | [-0.79817265604, -0.46154145034] | [-0.80654285082, -0.30945038634] | 0 | 144 |
| Feature vs Empirical spectrum | +2.55041070652 | [+2.51717502565, +2.58363380700] | [+2.49646932306, +2.60433950958] | [+1.97670658123, +3.03230544423] | 16 | 144 |
| Feature vs Online spectrum | -1.46481287643 | [-1.49834734186, -1.43129832015] | [-1.51925788958, -1.41038777243] | [-1.67151829697, -1.23748707759] | 0 | 144 |
| Feature vs Local spectrum | -1.53140314359 | [-1.56494366227, -1.49788265560] | [-1.58585713449, -1.47696918338] | [-1.70467540527, -1.30694113769] | 0 | 144 |
| Feature vs Neutral spectrum | -1.06585799297 | [-1.09935693600, -1.03237823088] | [-1.12024964232, -1.01148552456] | [-1.35944648902, -0.81111284549] | 0 | 144 |
| Feature vs Spectrum | -1.30845427303 | [-1.35056839589, -1.26636113956] | [-1.37683535307, -1.24009418237] | [-1.48783502934, -1.08812400737] | 0 | 144 |
| Feature vs Shuffle spectrum | -1.10023293927 | [-1.17727866402, -1.02322300016] | [-1.17324404629, -1.02725761790] | [-1.35548740246, -0.86414102308] | 0 | 144 |
| Feature vs No movement | -1.16768922779 | [-1.20336278752, -1.13203661950] | [-1.22561128313, -1.10978812388] | [-1.34496599890, -0.96664042910] | 0 | 144 |
| Feature vs No population | -1.29129713071 | [-1.32994521222, -1.25267298451] | [-1.35404802456, -1.22857017217] | [-1.47776098682, -1.07273179331] | 0 | 144 |
| Feature vs No long | -1.31736985846 | [-1.36279778494, -1.27196689764] | [-1.39113167979, -1.24363300279] | [-1.49415656127, -1.10708545896] | 0 | 144 |
| Feature vs No direct spectrum | -1.22477324257 | [-1.26590530258, -1.18366246302] | [-1.29155995213, -1.15800781346] | [-1.39310510169, -1.02165204528] | 0 | 144 |
| Feature vs No bits spectrum | +0.99655459727 | [+0.95918809932, +1.03388067397] | [+0.93588866517, +1.05718010812] | [+0.75050007345, +1.23318959859] | 16 | 144 |
| Feature vs Good turing | +1.27941944247 | [+1.24610336467, +1.31272062001] | [+1.22532671547, +1.33349726921] | [+0.92644123313, +1.60644301337] | 16 | 144 |
| Feature vs Recency gaps | +5.93874498069 | [+5.90565856420, +5.97182500132] | [+5.88516991166, +5.99231365386] | [+5.22675288925, +6.33069853341] | 16 | 144 |
| Feature vs Online gaps | -0.99876309065 | [-1.03225618504, -0.96528905475] | [-1.05314583688, -0.94439940291] | [-1.26242339911, -0.70564603419] | 0 | 144 |
| Feature vs Local gaps | -1.12068770978 | [-1.15419145914, -1.08720324146] | [-1.17508665002, -1.06630805057] | [-1.34745631088, -0.88170448692] | 0 | 144 |
| Feature vs Neutral gaps | -1.06585799297 | [-1.09935693600, -1.03237823088] | [-1.12024964232, -1.01148552456] | [-1.35944648902, -0.81111284549] | 0 | 144 |
| Feature vs Gaps | -0.94378468431 | [-0.99340892004, -0.89419711303] | [-1.02436056308, -0.86324546999] | [-1.10953319063, -0.68929635512] | 0 | 144 |
| Feature vs Rotated gaps | -0.97571623455 | [-1.01713668683, -0.93433064616] | [-1.04296914254, -0.90849819045] | [-1.13875652720, -0.71913373146] | 0 | 144 |
| Feature vs No relative | -0.90034801113 | [-0.94828194228, -0.85243593724] | [-0.97818355017, -0.82253432935] | [-1.13543575335, -0.66739288882] | 0 | 144 |
| Feature vs No spread | -1.01673311495 | [-1.05991421250, -0.97361543579] | [-1.08683604710, -0.94669360119] | [-1.18152194874, -0.76331349037] | 0 | 144 |
| Feature vs No age gaps | -1.21976536188 | [-1.26031144602, -1.17922406272] | [-1.28560567520, -1.15392983353] | [-1.41290542486, -0.94719805416] | 0 | 144 |
| Feature vs No direct gaps | -0.81759847217 | [-0.86636703590, -0.76886583967] | [-0.89678549112, -0.73844738444] | [-0.98053742056, -0.57951490540] | 0 | 144 |
| Feature vs No bits gaps | +1.60702236277 | [+1.55618753129, +1.65783778702] | [+1.52448144314, +1.68954387517] | [+1.33790500061, +1.91101682676] | 16 | 144 |
| Feature vs Frequency gaps | +2.66028189656 | [+2.62705254358, +2.69349886969] | [+2.60635324145, +2.71419817182] | [+2.06975797836, +3.15295360100] | 16 | 144 |
| Feature vs Uniform analogy | -0.79526311911 | [-0.82873869568, -0.76180622959] | [-0.84961898798, -0.74092593730] | [-0.96643662948, -0.41031522732] | 0 | 144 |
| Feature vs Online analogy | -1.53951167329 | [-1.57305293148, -1.50599046058] | [-1.59396675876, -1.48507663329] | [-1.74401253564, -1.07486866850] | 0 | 144 |
| Feature vs Local analogy | -1.73668493396 | [-1.77024433645, -1.70314593684] | [-1.79116672820, -1.68222354508] | [-1.93927514351, -1.25306143230] | 0 | 144 |
| Feature vs Copy analogy | -0.75639690362 | [-0.78986917235, -0.72294325099] | [-0.81074766078, -0.70206476257] | [-0.91590734331, -0.57074486831] | 0 | 144 |
| Feature vs Analogy | -1.27513205627 | [-1.31696857400, -1.23333949604] | [-1.34305557836, -1.20725249168] | [-1.47494811023, -0.96601225617] | 0 | 144 |
| Feature vs Displaced analogy | -1.11589099244 | [-1.15626979425, -1.07555552744] | [-1.18144850941, -1.05037681227] | [-1.36202044725, -0.81449994809] | 0 | 144 |
| Feature vs No match | -1.30000021549 | [-1.33869617828, -1.26135080203] | [-1.36282203966, -1.23722494065] | [-1.49911678243, -0.99851157958] | 0 | 144 |
| Feature vs No votes | -1.23372720346 | [-1.27369672834, -1.19379878823] | [-1.29861978813, -1.16887572844] | [-1.45835528789, -0.96639536349] | 0 | 144 |
| Feature vs No support | -1.24872646642 | [-1.29129299615, -1.20620126011] | [-1.31783665479, -1.17965760147] | [-1.44681246598, -0.93879332688] | 0 | 144 |
| Feature vs Xor analogy | -0.85167467697 | [-0.92253051268, -0.78088112846] | [-0.96672344527, -0.73668819587] | [-1.05782923379, -0.63990825544] | 0 | 144 |
| Feature vs Add analogy | -1.10541160924 | [-1.15332549434, -1.05752302544] | [-1.18321225132, -1.02763626846] | [-1.37646656838, -0.83059915836] | 0 | 144 |
| Feature vs Rotated analogy | -1.24399784112 | [-1.28780306825, -1.20023882651] | [-1.31511826882, -1.17292362594] | [-1.46060164355, -0.93915480402] | 0 | 144 |
| Feature vs Bits analogy | -0.07080980702 | [-0.10422572801, -0.03741125078] | [-0.12507153490, -0.01656544389] | [-0.41740291572, +0.23043442859] | 2 | 144 |
| Feature vs Position partial | +0.14337327334 | [+0.10997417753, +0.17675539535] | [+0.08913891579, +0.19759065709] | [-0.30638287931, +0.45438030553] | 16 | 144 |
| Feature vs Online partial | -1.26758863433 | [-1.30110537974, -1.23409143807] | [-1.32200717615, -1.21318964166] | [-1.61964885745, -0.84313765425] | 0 | 144 |
| Feature vs Local partial | -1.04487299643 | [-1.07837010632, -1.01139502918] | [-1.09926185898, -0.99050327652] | [-1.36759980111, -0.57472570375] | 0 | 144 |
| Feature vs Half partial | -0.73999039350 | [-0.77346126955, -0.70653810361] | [-0.79433899494, -0.68566037822] | [-1.02431939554, -0.32134411742] | 0 | 144 |
| Feature vs Partial | -1.00863266905 | [-1.04577702915, -0.97151304744] | [-1.06894372746, -0.94834634913] | [-1.33456960658, -0.60892562389] | 0 | 144 |
| Feature vs Displaced partial | +2.00347712618 | [+1.96908680652, +2.03784848703] | [+1.94765132234, +2.05928397121] | [+1.61283513205, +2.27233797422] | 16 | 144 |
| Feature vs No depth partial | -1.05969687921 | [-1.09210449682, -1.02731714403] | [-1.11231355102, -1.00710808983] | [-1.38783609030, -0.66132449067] | 0 | 144 |
| Feature vs No count partial | -0.88842318695 | [-0.92178482001, -0.85507602356] | [-0.94259473285, -0.83426611073] | [-1.19094721417, -0.47558888832] | 0 | 144 |
| Feature vs No disagreement | -0.89272343921 | [-0.93428527888, -0.85120044657] | [-0.96020510064, -0.82528062481] | [-1.20206029230, -0.48356022411] | 0 | 144 |
| Feature vs Short partial | -0.95094823595 | [-0.99091862224, -0.91104901078] | [-1.01583451993, -0.88613311309] | [-1.32209697755, -0.54112394454] | 0 | 144 |
| Feature vs Exact partial | -0.97674165848 | [-1.01370458088, -0.93980652945] | [-1.03675730123, -0.91675380910] | [-1.29583661171, -0.59566565140] | 0 | 144 |
| Feature vs Raw partial | +0.41257965364 | [+0.32520823614, +0.49993920962] | [+0.27069354627, +0.55445389949] | [+0.03568576343, +0.69888223684] | 16 | 144 |
| Feature vs Long partial | -0.38526792139 | [-0.41870921665, -0.35184456485] | [-0.43957021629, -0.33098356521] | [-0.97493142564, +0.17330217900] | 0 | 144 |
| Feature vs Isotropic ridge | -0.75237335709 | [-0.78584528408, -0.71892003886] | [-0.80672358546, -0.69804173748] | [-0.89737559241, -0.56514269584] | 0 | 144 |
| Feature vs Online ridge | -1.01854189854 | [-1.05203671329, -0.98506617838] | [-1.07292726717, -0.96417562450] | [-1.19095142419, -0.81488000958] | 0 | 144 |
| Feature vs Local ridge | -0.87834347381 | [-0.91182616195, -0.84487962436] | [-0.93271029266, -0.82399549365] | [-0.99789541381, -0.64102544347] | 0 | 144 |
| Feature vs Uniform ridge | -1.11323694561 | [-1.14674004042, -1.07975311822] | [-1.16763489429, -1.05885826435] | [-1.29686579728, -0.92566004967] | 0 | 144 |
| Feature vs Ridge | -0.84898962175 | [-0.88846585570, -0.80954180326] | [-0.91308750440, -0.78492015456] | [-0.99720629853, -0.68342512227] | 0 | 144 |
| Feature vs Displaced ridge | -0.06398377932 | [-0.10281376623, -0.02520499063] | [-0.12702735123, -0.00099140563] | [-0.16249586610, +0.05054327736] | 2 | 144 |
| Feature vs Diagonal ridge | -0.33351830555 | [-0.37049688451, -0.29655904881] | [-0.39356487522, -0.27349105810] | [-0.43206451431, -0.20315347906] | 0 | 144 |
| Feature vs No prefix ridge | +0.29610883973 | [+0.23955535131, +0.35263711440] | [+0.20427474841, +0.38791771729] | [-0.10923333361, +0.42466848051] | 16 | 144 |
| Feature vs No past ridge | +0.45469978818 | [+0.40426942014, +0.50506366858] | [+0.37282282331, +0.53651026541] | [+0.19875752961, +0.61921065099] | 16 | 144 |
| Feature vs No products ridge | -0.75109042387 | [-0.79530759508, -0.70691109601] | [-0.82288538579, -0.67933330529] | [-0.89740159515, -0.60199422765] | 0 | 144 |
| Feature vs Shared ridge | -1.01464913008 | [-1.05804158929, -0.97128461117] | [-1.08510610794, -0.94422009252] | [-1.18410937324, -0.81817687045] | 0 | 144 |
| Feature vs No second ridge | -0.87598608600 | [-0.92081447826, -0.83119091693] | [-0.94877452774, -0.80323086746] | [-1.00925129933, -0.70783776485] | 0 | 144 |
| Feature vs No shrinkage ridge | -0.46600854584 | [-0.50477455609, -0.42726071902] | [-0.52895782074, -0.40307745437] | [-0.61400666805, -0.25153919565] | 0 | 144 |
| Feature vs Raw feature | -0.06509380470 | [-0.09850927185, -0.03169569187] | [-0.11935479940, -0.01085016433] | [-0.34552578973, +0.14575382359] | 2 | 144 |
| Feature vs Random feature | -0.13712095860 | [-0.17054216389, -0.10371723908] | [-0.19139120317, -0.08286819980] | [-0.19892723298, -0.07368621606] | 0 | 144 |
| Feature vs Local feature | -0.29748145378 | [-0.33091558502, -0.26406510103] | [-0.35177237794, -0.24320830811] | [-0.39735674211, -0.11092288646] | 0 | 144 |
| Feature vs Replay feature | -0.33401326417 | [-0.36745036911, -0.30059400439] | [-0.38830891588, -0.27973545761] | [-0.42923144068, -0.14005085354] | 0 | 144 |
| Feature vs Displaced feature | -0.05653263712 | [-0.07072346788, -0.04234082030] | [-0.07957870746, -0.03348558072] | [-0.09210562449, -0.00803718914] | 0 | 144 |
| Feature vs Detached feature | +0.03619878552 | [-0.01960431363, +0.09197688756] | [-0.05441713667, +0.12678971061] | [+0.02773995818, +0.04123061486] | 12 | 144 |
| Feature vs No prefix feature | +0.70715843796 | [+0.66506887642, +0.74923396511] | [+0.63881165205, +0.77549118947] | [+0.44645699230, +0.78516484078] | 16 | 144 |
| Feature vs No past feature | +0.64511986142 | [+0.60201118254, +0.68826284025] | [+0.57510241707, +0.71517160572] | [+0.41141868862, +0.77422267152] | 16 | 144 |
| Feature vs Linear feature | -0.12696263339 | [-0.14988744517, -0.10403474266] | [-0.16419311751, -0.08972907031] | [-0.22716405263, -0.04668629892] | 0 | 144 |
| Feature vs No update feature | +7.35492018036 | [+7.32186788700, +7.38796866272] | [+7.30148200804, +7.40835454168] | [+6.83214647685, +8.32843016747] | 16 | 144 |
| Feature vs Permuted feature | +0.24522197631 | [+0.22608194050, +0.26434066171] | [+0.21414576537, +0.27627683685] | [+0.15265339348, +0.29087133963] | 16 | 144 |
| Feature vs Online feature | -0.24263934877 | [-0.27606903605, -0.20922733986] | [-0.29692318735, -0.18837318856] | [-0.30238942474, -0.17827073220] | 0 | 144 |

### Cheapest whole path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted null vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Previous vs Native | +3.24806277400 | [+3.17338309501, +3.32257616661] | [+3.18546430628, +3.31049495533] | [+2.81034589725, +3.53418461040] | 16 |
| Full vs Pool | +3.83345082422 | [+3.78363015877, +3.88309906210] | [+3.78599358161, +3.88073563926] | [+3.41701427986, +4.18690212724] | 16 |
| Full vs Delayed | +3.24969573354 | [+3.17466401613, +3.32455934197] | [+3.18564811437, +3.31357524372] | [+2.81217201410, +3.53462978209] | 16 |
| Feature vs Base | -3.11874644014 | [-3.15268240516, -3.08483650264] | [-3.17381066381, -3.06370824398] | [-3.37624898214, -2.58871584760] | 0 |
| Online feature vs Replay feature | -0.09137391540 | [-0.09142203016, -0.09132596742] | [-0.09142112638, -0.09132687120] | [-0.16043401239, +0.04810068189] | 0 |
| Local feature vs Random feature | +0.16036049519 | [+0.16027634686, +0.16044493621] | [+0.16027793299, +0.16044335008] | [-0.04488535135, +0.27549465715] | 16 |
| Detached feature vs Random feature | -0.17331974412 | [-0.22343263875, -0.12319933816] | [-0.25470489548, -0.09192708143] | [-0.23631290004, -0.11491683092] | 0 |
| Raw feature vs Random feature | -0.07202715389 | [-0.07206508123, -0.07198935802] | [-0.07206436881, -0.07199007045] | [-0.24070417437, +0.14659855675] | 0 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Base vs Native | +3.24806277400 | [+3.17338309501, +3.32257616661] | [+3.18546430628, +3.31049495533] | [+2.81034589725, +3.53418461040] | 16 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Native | +3.24806277400 | [+3.17338309501, +3.32257616661] | [+3.18546430628, +3.31049495533] | [+2.81034589725, +3.53418461040] | 16 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Native | +3.24806277400 | [+3.17338309501, +3.32257616661] | [+3.18546430628, +3.31049495533] | [+2.81034589725, +3.53418461040] | 16 |
| Feature vs Previous | -3.11874644014 | [-3.15268240516, -3.08483650264] | [-3.17381066381, -3.06370824398] | [-3.37624898214, -2.58871584760] | 0 |
| Feature vs Native | +0.12931633386 | [+0.04855955135, +0.20988080247] | [+0.05125985769, +0.20718049613] | [-0.03186471126, +0.24159598197] | 14 |
| Feature vs Pool | +0.71470438408 | [+0.64860217634, +0.78060813674] | [+0.63133991008, +0.79787040299] | [+0.48775782126, +0.83893309089] | 16 |
| Feature vs Delayed | +0.13094929340 | [+0.05021571747, +0.21148873283] | [+0.05266969969, +0.20903475061] | [-0.03002507377, +0.24328161179] | 14 |
| Feature vs Transfer | +0.91147452533 | [+0.82935615408, +0.99335313257] | [+0.80786368183, +1.01484560482] | [+0.72987902750, +1.03746764593] | 16 |
| Feature vs Cold | +2.95845136332 | [+2.76206518192, +3.15474942549] | [+2.75408227399, +3.16273233343] | [+2.54725084091, +3.34479712878] | 16 |
| Feature vs Fresh0 | +1.63688698214 | [+1.52477296537, +1.74895818130] | [+1.51389216495, +1.75983898172] | [+1.36511537792, +1.85813371096] | 16 |
| Feature vs Fresh14 | +1.05795542692 | [+0.94435438420, +1.17147075489] | [+0.93316565635, +1.18265948274] | [+0.83561045841, +1.21071247337] | 16 |
| Feature vs Neutral | +7.35492018036 | [+7.32186788700, +7.38796866272] | [+7.30148200804, +7.40835454168] | [+6.83214647685, +8.32843016747] | 16 |
| Feature vs Top4 | +1.03497420294 | [+1.00164114851, +1.06829191095] | [+0.98085150586, +1.08908155359] | [+0.84674520005, +1.21369540175] | 16 |
| Feature vs Phase | +2.65294664472 | [+2.61971687238, +2.68616402383] | [+2.59901714160, +2.70686375461] | [+1.98023424721, +3.12147749839] | 16 |
| Feature vs Shared | +0.94008340589 | [+0.90674363013, +0.97340766203] | [+0.88594900006, +0.99420229210] | [+0.66707235766, +1.16748405324] | 16 |
| Feature vs Split | -0.11695084935 | [-0.15037044354, -0.08354870413] | [-0.17121850123, -0.06270064644] | [-0.54623212739, +0.12001585321] | 0 |
| Feature vs Xor | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 |
| Feature vs Sub | +0.79459001976 | [+0.76123979602, +0.82792445832] | [+0.74043758015, +0.84872667419] | [-0.07633095737, +1.31179641534] | 16 |
| Feature vs Add | +2.55152107516 | [+2.51828545874, +2.58474411321] | [+2.49757982062, +2.60544975133] | [+2.14879328006, +2.86740373770] | 16 |
| Feature vs Memory0 | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 |
| Feature vs Memory1 | +2.34188386784 | [+2.30863590440, +2.37511887029] | [+2.28791817146, +2.39583660322] | [+1.92698931348, +2.63953288660] | 16 |
| Feature vs Memory2 | -0.12846701153 | [-0.16188752518, -0.09506396786] | [-0.18273614349, -0.07421534956] | [-0.56098578337, +0.28597815426] | 0 |
| Feature vs Memory3 | +2.50184983899 | [+2.46861132971, +2.53507567924] | [+2.44790281183, +2.55578419712] | [+2.09913948171, +2.80157297851] | 16 |
| Feature vs Memory4 | -0.06562482801 | [-0.09904033730, -0.03222667399] | [-0.11988589081, -0.01138112049] | [-0.49620842159, +0.34771824989] | 2 |
| Feature vs Memory5 | +2.50156573837 | [+2.46832721249, +2.53479159472] | [+2.44761867817, +2.55550012904] | [+2.08872213733, +2.80533904149] | 16 |
| Feature vs Memory6 | -1.01954218056 | [-1.05303708240, -0.98606637514] | [-1.07392768186, -0.96517577567] | [-1.66543751932, -0.49896926092] | 0 |
| Feature vs Memory7 | +2.47213059642 | [+2.43889034659, +2.50535812298] | [+2.41818010987, +2.52606835970] | [+2.07934829305, +2.77396427472] | 16 |
| Feature vs Memory8 | +2.47213059642 | [+2.43889034659, +2.50535812298] | [+2.41818010987, +2.52606835970] | [+2.07934829305, +2.77396427472] | 16 |
| Feature vs Memory9 | -1.01954218056 | [-1.05303708240, -0.98606637514] | [-1.07392768186, -0.96517577567] | [-1.66543751932, -0.49896926092] | 0 |
| Feature vs Memory10 | +2.50156573837 | [+2.46832721249, +2.53479159472] | [+2.44761867817, +2.55550012904] | [+2.08872213733, +2.80533904149] | 16 |
| Feature vs Memory11 | -0.06562482801 | [-0.09904033730, -0.03222667399] | [-0.11988589081, -0.01138112049] | [-0.49620842159, +0.34771824989] | 2 |
| Feature vs Memory12 | +2.50184983899 | [+2.46861132971, +2.53507567924] | [+2.44790281183, +2.55578419712] | [+2.09913948171, +2.80157297851] | 16 |
| Feature vs Memory13 | -0.12846701153 | [-0.16188752518, -0.09506396786] | [-0.18273614349, -0.07421534956] | [-0.56098578337, +0.28597815426] | 0 |
| Feature vs Memory14 | +2.34188386784 | [+2.30863590440, +2.37511887029] | [+2.28791817146, +2.39583660322] | [+1.92698931348, +2.63953288660] | 16 |
| Feature vs Memory15 | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 |
| Feature vs Small private | -1.37782386187 | [-1.41135047320, -1.34431700091] | [-1.43225717753, -1.32341029658] | [-1.80818542201, -0.90522752604] | 0 |
| Feature vs Small | -1.39956642425 | [-1.43207139656, -1.36707770253] | [-1.45234116994, -1.34680792914] | [-1.83216907088, -0.92596651914] | 0 |
| Feature vs Uniform | +0.05689283534 | [+0.02348699074, +0.09028154829] | [+0.00264745195, +0.11112108708] | [-0.28003979094, +0.39414633970] | 12 |
| Feature vs Private | -1.46920394659 | [-1.50273881009, -1.43568900025] | [-1.52364955112, -1.41477825922] | [-1.91161136088, -1.01301104339] | 0 |
| Feature vs Adapt | -1.49333547484 | [-1.52597293697, -1.46072001166] | [-1.54632246691, -1.44037048172] | [-1.93888018084, -1.03346634161] | 0 |
| Feature vs Marginal | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 |
| Feature vs Winner | -0.90414114601 | [-0.93762605369, -0.87067512411] | [-0.95851137142, -0.84978980637] | [-1.34286008181, -0.39477564027] | 0 |
| Feature vs Runner | -0.45605561843 | [-0.48950273577, -0.42262656901] | [-0.51036710804, -0.40176219673] | [-0.79335443173, -0.11056092060] | 0 |
| Feature vs Nearest | -1.32294521453 | [-1.35646690212, -1.28944317714] | [-1.37737116837, -1.26853891089] | [-1.77911440919, -0.83911733427] | 0 |
| Feature vs Half | -0.97745986663 | [-1.01095111159, -0.94398764128] | [-1.03183979035, -0.92309896252] | [-1.34678433541, -0.56887217117] | 0 |
| Feature vs Matching | +0.21579413641 | [+0.18240064560, +0.24917078559] | [+0.16156898563, +0.27000244556] | [-0.19136393724, +0.49249609692] | 16 |
| Feature vs Positive | -0.82821982845 | [-0.86169821943, -0.79476018468] | [-0.88258003723, -0.77387836688] | [-1.25290765964, -0.33758411705] | 0 |
| Feature vs Online | -1.12766099707 | [-1.16116535943, -1.09417592847] | [-1.18206086556, -1.07328042234] | [-1.52424608757, -0.70671010477] | 0 |
| Feature vs Graph | -1.18740781481 | [-1.23316747376, -1.14159983399] | [-1.26173212757, -1.11303518019] | [-1.61676262442, -0.75859050027] | 0 |
| Feature vs Static | -0.68965292912 | [-0.72311954575, -0.65620480678] | [-0.74399492422, -0.63532942831] | [-1.07918704569, -0.25777923741] | 0 |
| Feature vs Refit | -0.76371016281 | [-0.79718305304, -0.73025590205] | [-0.81806188129, -0.70937707379] | [-1.16008640397, -0.32948365197] | 0 |
| Feature vs Arrival | +3.77154153193 | [+3.73837059300, +3.80470211933] | [+3.71773842543, +3.82533428690] | [+3.10943967748, +4.28857584579] | 16 |
| Feature vs Reverse | -0.41823461628 | [-0.45167861792, -0.38480861352] | [-0.47254119041, -0.36394604104] | [-1.30458782800, +0.09587915156] | 0 |
| Feature vs Random | +3.55421316723 | [+3.52103160552, +3.58738398073] | [+3.50038596470, +3.60802962154] | [+3.09945468937, +4.20979633114] | 16 |
| Feature vs Independent | -0.62810006142 | [-0.66344504816, -0.59277258808] | [-0.68549322303, -0.57072441321] | [-1.03126519163, -0.20739874563] | 0 |
| Feature vs Span | -0.69510549655 | [-0.73124137756, -0.65898649979] | [-0.75378297103, -0.63644490633] | [-1.09812254582, -0.28294227293] | 0 |
| Feature vs None | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 |
| Feature vs One | -0.84368534471 | [-0.87716505941, -0.81022440544] | [-0.89804759178, -0.78934187307] | [-1.22626062013, -0.45145596066] | 0 |
| Feature vs Immediate | -0.88115818023 | [-0.91464111028, -0.84769409401] | [-0.93552537061, -0.82680983367] | [-1.26713368218, -0.49953871604] | 0 |
| Feature vs Threshold | -0.92821367380 | [-0.96170065741, -0.89474561989] | [-0.98258708071, -0.87385919659] | [-1.32120979141, -0.50283054409] | 0 |
| Feature vs Growth | -0.84703836512 | [-0.87773856796, -0.81636173942] | [-0.89688497505, -0.79721533233] | [-1.23003504512, -0.44690864170] | 0 |
| Feature vs Shuffle growth | -0.84765412765 | [-0.87913803932, -0.81619546103] | [-0.89813174450, -0.79720175585] | [-1.23009395738, -0.45333627830] | 0 |
| Feature vs Local growth | -0.94993612872 | [-0.98342498961, -0.91646623720] | [-1.00431240883, -0.89557881798] | [-1.34585831566, -0.52712247531] | 0 |
| Feature vs Random mask | -0.82818084913 | [-0.86687452731, -0.78949909518] | [-0.89101305096, -0.76536057153] | [-1.20880856946, -0.44037286054] | 0 |
| Feature vs Exclusive | -0.84858874544 | [-0.87955303556, -0.81764876435] | [-0.89886402044, -0.79833777947] | [-1.23178001816, -0.44783042997] | 0 |
| Feature vs Hard single | -0.82737235273 | [-0.87242893576, -0.78232451493] | [-0.90053915991, -0.75421429078] | [-1.20789854818, -0.43346302511] | 0 |
| Feature vs Mixture growth | -0.88564363990 | [-0.92791543651, -0.84337006602] | [-0.95429097993, -0.81699452260] | [-1.27338095130, -0.47949230038] | 0 |
| Feature vs Local mixture growth | -0.89456566386 | [-0.92804974708, -0.86110044895] | [-0.94893462449, -0.84021557154] | [-1.28353056779, -0.43975344672] | 0 |
| Feature vs Global change | +2.95291716382 | [+2.91970418044, +2.98611830148] | [+2.89902213360, +3.00680034832] | [+2.62940416820, +3.32727896451] | 16 |
| Feature vs Phase change | +0.14431490551 | [+0.11091588285, +0.17769695609] | [+0.09008066782, +0.19853217111] | [-0.30505123583, +0.44332675950] | 16 |
| Feature vs Suffix change | +1.69121563533 | [+1.65792705388, +1.72449006816] | [+1.63717276823, +1.74524435380] | [+1.26017568509, +2.10154764430] | 16 |
| Feature vs Separate | -1.10005194353 | [-1.13355388114, -1.06656924928] | [-1.15444813816, -1.04567499227] | [-1.56445277159, -0.61038020075] | 0 |
| Feature vs Always merge | -0.91867452489 | [-0.95216068533, -0.88520727676] | [-0.97304667077, -0.86432129132] | [-1.41820931097, -0.43878586339] | 0 |
| Feature vs Validation | -1.10658238806 | [-1.14008489865, -1.07309913275] | [-1.16097945136, -1.05220458004] | [-1.58134905057, -0.62017272108] | 0 |
| Feature vs Distance | -1.06361387133 | [-1.09711261816, -1.03013430135] | [-1.11800522257, -1.00924169694] | [-1.54220127480, -0.57906245772] | 0 |
| Feature vs Merge | -1.10085737601 | [-1.14778643895, -1.05395244812] | [-1.17705902086, -1.02467986622] | [-1.56786619924, -0.61451651023] | 0 |
| Feature vs Shuffle merge | -1.04128760409 | [-1.08726540404, -0.99534418590] | [-1.10920229848, -0.97340729146] | [-1.51641886639, -0.55307504904] | 0 |
| Feature vs Local merge | -1.11756671343 | [-1.15107018855, -1.08408251364] | [-1.17196523829, -1.06318746390] | [-1.60467485327, -0.62982006896] | 0 |
| Feature vs Random pairs | -0.33329764332 | [-0.48292784246, -0.18367098731] | [-0.57629457195, -0.09030425781] | [-0.79633596310, +0.18049061782] | 2 |
| Feature vs No validation | -1.08751638625 | [-1.12932335501, -1.04573892512] | [-1.15539773857, -1.01966454156] | [-1.55245374927, -0.59887881203] | 0 |
| Feature vs No distance | -1.09332971950 | [-1.12651615221, -1.06018617481] | [-1.14720612051, -1.03949620651] | [-1.56344869135, -0.60496905878] | 0 |
| Feature vs Fresh pairs | -1.12579423039 | [-1.15929842861, -1.09230932253] | [-1.18019385037, -1.07141390077] | [-1.60205975997, -0.63559256163] | 0 |
| Feature vs Memoryless age | +0.15838096643 | [+0.12498303562, +0.19176195081] | [+0.10414851877, +0.21259646767] | [-0.29139034910, +0.46934201290] | 16 |
| Feature vs All ages | +1.08169341493 | [+1.04836364278, +1.11500792594] | [+1.02757646729, +1.13579510143] | [+0.76575895872, +1.30874432547] | 16 |
| Feature vs First age | +0.26502518031 | [+0.23163547547, +0.29839813338] | [+0.21080627440, +0.31922733445] | [-0.13959019521, +0.54603568848] | 16 |
| Feature vs Flat hazard | +3.69379866940 | [+3.66062397531, +3.72696287007] | [+3.63998696886, +3.74759987652] | [+3.43649566301, +3.88857938966] | 16 |
| Feature vs Falling | +0.96930900050 | [+0.93597130267, +1.00263123206] | [+0.91517820532, +1.02342432940] | [+0.49956466752, +1.23350872125] | 16 |
| Feature vs Rising | +8.85295420895 | [+8.81991978341, +8.88598755776] | [+8.79965032735, +8.90625701382] | [+8.27901346819, +9.57904875652] | 16 |
| Feature vs Private hazard | +0.07088857083 | [+0.03748382253, +0.10427621301] | [+0.01664497416, +0.12511506138] | [-0.35629378201, +0.35624480076] | 16 |
| Feature vs Duration | +0.19040622647 | [+0.14049782851, +0.24029969907] | [+0.10936022911, +0.27143729848] | [-0.24949947028, +0.49393969176] | 16 |
| Feature vs Shuffle cuts | +0.18332495262 | [+0.14302500030, +0.22359481594] | [+0.11849330813, +0.24812650811] | [-0.26564688584, +0.48564844774] | 16 |
| Feature vs Local duration | +0.05413328635 | [+0.02072722540, +0.08752221061] | [-0.00011244944, +0.10836188545] | [-0.40855206141, +0.35241642658] | 10 |
| Feature vs Scrambled | +0.18594633403 | [+0.14110629864, +0.23075653034] | [+0.11313598712, +0.25872684186] | [-0.25241507437, +0.48859324642] | 16 |
| Feature vs Shared counts | +2.62906572112 | [+2.33232370973, +2.92586503352] | [+2.14714559042, +3.11104315283] | [+2.27791088435, +2.96540560163] | 16 |
| Feature vs Short age | +0.17300960318 | [+0.12843278537, +0.21757973462] | [+0.10061948628, +0.24539303372] | [-0.26868657289, +0.48038469983] | 16 |
| Feature vs Deny | +0.67623976203 | [+0.64288091247, +0.70958261039] | [+0.62207258069, +0.73039094217] | [+0.34859990033, +0.94835283741] | 16 |
| Feature vs Allow | -0.43391211949 | [-0.46735741125, -0.40048485524] | [-0.48822073038, -0.37962153610] | [-0.77752762995, -0.19840104216] | 0 |
| Feature vs Recent | -0.32516086038 | [-0.35859724374, -0.29174230602] | [-0.37945536595, -0.27088418381] | [-0.65125063881, -0.05376518413] | 0 |
| Feature vs Restart | +2.46292410959 | [+2.42968331910, +2.49615216001] | [+2.40897255054, +2.51686292857] | [+1.93574691159, +2.84207403566] | 16 |
| Feature vs No archive | +0.63051093420 | [+0.59714872125, +0.66385706248] | [+0.57633803950, +0.68466774423] | [+0.41964092772, +0.81546432000] | 16 |
| Feature vs Private regime | -0.62135873557 | [-0.65481960593, -0.58791623483] | [-0.67569178623, -0.56704405454] | [-0.99054500932, -0.34925246349] | 0 |
| Feature vs Regime | -0.45154000321 | [-0.53521632887, -0.36794728171] | [-0.58740326325, -0.31576034732] | [-0.79848193324, -0.19354657562] | 0 |
| Feature vs Shuffle reads | -0.01471595969 | [-0.17943176111, +0.14966017952] | [-0.17315783583, +0.14338625424] | [-0.34367119281, +0.23030338059] | 9 |
| Feature vs Local regime | -0.50039147254 | [-0.53384225695, -0.46695883696] | [-0.55470873272, -0.44609236119] | [-0.84881595435, -0.20499645800] | 0 |
| Feature vs Swap identity | -0.04351993142 | [-0.12602581311, +0.03887621646] | [-0.17747445002, +0.09032485337] | [-0.33662317209, +0.23032554454] | 6 |
| Feature vs No fit | -0.42310171883 | [-0.50944962341, -0.33688557980] | [-0.56328864088, -0.28304656232] | [-0.76542648331, -0.16061283915] | 0 |
| Feature vs No lag | -0.48484951386 | [-0.54680019152, -0.42291263132] | [-0.58545217239, -0.38426065045] | [-0.83485218604, -0.24804251431] | 0 |
| Feature vs No size | +0.10736363976 | [-0.05965753910, +0.27431502895] | [-0.16385548149, +0.37851297133] | [-0.19804395795, +0.41913663242] | 8 |
| Feature vs Never commit | +3.55921463930 | [+3.52603332644, +3.59238521308] | [+3.50538799381, +3.61303054571] | [+3.30589978886, +4.07465363827] | 16 |
| Feature vs Delayed commit | -0.39466309358 | [-0.42810515924, -0.36123898379] | [-0.44896660751, -0.34037753552] | [-0.73858591516, -0.17472247791] | 0 |
| Feature vs Positive credit | -0.21634329096 | [-0.24977085605, -0.18293335625] | [-0.27062373701, -0.16208047529] | [-0.55028215731, +0.02097909659] | 0 |
| Feature vs Private commit | -0.47147507368 | [-0.50492346458, -0.43804477884] | [-0.52578856920, -0.41717967422] | [-0.83072173614, -0.26287111551] | 0 |
| Feature vs Consolidate | -0.36611573784 | [-0.39964516179, -0.33259815711] | [-0.42056314425, -0.31168017465] | [-0.70662286939, -0.14408983868] | 0 |
| Feature vs Shuffle credit | -0.32196650493 | [-0.36476426317, -0.27914706824] | [-0.38223646897, -0.26167486244] | [-0.65843094809, -0.09581367476] | 0 |
| Feature vs Local commit | -0.22501859085 | [-0.25844685546, -0.19160797247] | [-0.27930015578, -0.17075467214] | [-0.87330510158, +0.01498870374] | 0 |
| Feature vs No credit | -0.27038661795 | [-0.34895246389, -0.19184169397] | [-0.39797026732, -0.14282389055] | [-0.59915187141, -0.05406499527] | 2 |
| Feature vs No return | -0.37296408735 | [-0.40495392258, -0.34097400293] | [-0.42491493962, -0.32101298589] | [-0.71436817181, -0.15310538012] | 0 |
| Feature vs No size commit | -0.16298347339 | [-0.37435778980, +0.04848288311] | [-0.50628214353, +0.18040723684] | [-0.47851937917, +0.08195024408] | 2 |
| Feature vs Invert credit | -0.31793460285 | [-0.36462985922, -0.27123494723] | [-0.39376850488, -0.24209630156] | [-0.65263330963, -0.09695561461] | 0 |
| Feature vs Duplicate history | -0.43391211949 | [-0.46735741125, -0.40048485524] | [-0.48822073038, -0.37962153610] | [-0.77752762995, -0.19840104216] | 0 |
| Feature vs Always branch | -0.56789236866 | [-0.60134876659, -0.53445424277] | [-0.62221843180, -0.51358457756] | [-0.93475039539, -0.26335953497] | 0 |
| Feature vs Close branch | -0.53785319992 | [-0.57130709519, -0.50441752185] | [-0.59217534299, -0.48354927405] | [-0.87906411255, -0.31443395367] | 0 |
| Feature vs Private branch | -0.76057450914 | [-0.79404713284, -0.72712050917] | [-0.81492581541, -0.70624182660] | [-1.10166313474, -0.46622659324] | 0 |
| Feature vs Branch | -0.45847133937 | [-0.50007198659, -0.41688720330] | [-0.52602463816, -0.39093455173] | [-0.80015401420, -0.17933699348] | 0 |
| Feature vs Shuffle branch | -0.46653263520 | [-0.51789381453, -0.41523040620] | [-0.53949468657, -0.39362953416] | [-0.81466912312, -0.20041874105] | 0 |
| Feature vs Local branch | -0.55423864882 | [-0.58769390832, -0.52080163644] | [-0.60856292966, -0.49993261510] | [-0.91342338784, -0.24809076243] | 0 |
| Feature vs No close | -0.49462012692 | [-0.55001539759, -0.43926336413] | [-0.58456912604, -0.40470963567] | [-0.84956553892, -0.21973049109] | 0 |
| Feature vs No mature | -0.46574715540 | [-0.51856078979, -0.41297391362] | [-0.55150295344, -0.38003174997] | [-0.81559892715, -0.21470893417] | 0 |
| Feature vs Invert close | -0.48291644750 | [-0.55251650447, -0.41338170158] | [-0.59592563815, -0.36997256791] | [-0.83646751968, -0.19072100038] | 0 |
| Feature vs Invert mature | -0.53463795489 | [-0.58111393838, -0.48823484673] | [-0.61009110473, -0.45925768038] | [-0.89274628158, -0.27598096710] | 0 |
| Feature vs Residual base | -0.30891874310 | [-0.34235380417, -0.27550148138] | [-0.36321114669, -0.25464413887] | [-0.67153925206, -0.09946435765] | 0 |
| Feature vs Online matrix | -0.54360772502 | [-0.57706209916, -0.51017157859] | [-0.59793061873, -0.48930305902] | [-0.78751561276, -0.35792465643] | 0 |
| Feature vs Local matrix | -0.74913323612 | [-0.78260488800, -0.71568018709] | [-0.80348303872, -0.69480203637] | [-0.96125775515, -0.56201709765] | 0 |
| Feature vs Retrieval64 | +2.03147175798 | [+1.99820484976, +2.06472513863] | [+1.97746949265, +2.08546049573] | [+1.80092438724, +2.30346329906] | 16 |
| Feature vs Influence | -0.48176378717 | [-0.51535294652, -0.44817810587] | [-0.53631035499, -0.42722069740] | [-0.77632262960, -0.28055388889] | 0 |
| Feature vs Shuffle matrix | -0.35776062387 | [-0.39699169782, -0.31851454606] | [-0.41880844366, -0.29669780022] | [-0.68157874668, -0.15363136381] | 0 |
| Feature vs Diag matrix | -0.45337339376 | [-0.48284265787, -0.42391515148] | [-0.50122697027, -0.40553083907] | [-0.76546026097, -0.25325569620] | 0 |
| Feature vs Nonnegative | -0.48341009396 | [-0.51458126152, -0.45224041387] | [-0.53403041747, -0.43279125793] | [-0.78927242756, -0.28279653863] | 0 |
| Feature vs Transpose matrix | -0.46865124377 | [-0.49377943973, -0.44351835852] | [-0.50945958686, -0.42783821139] | [-0.75884985751, -0.26577119860] | 0 |
| Feature vs Offdiag matrix | -0.35840739065 | [-0.39538376260, -0.32143872819] | [-0.41845389045, -0.29836860034] | [-0.69379052293, -0.14960775879] | 0 |
| Feature vs Erased trace | -0.30891874310 | [-0.34235380417, -0.27550148138] | [-0.36321114669, -0.25464413887] | [-0.67153925206, -0.09946435765] | 0 |
| Feature vs Short trace | -0.37212775023 | [-0.40515644761, -0.33911098376] | [-0.42576188960, -0.31850554178] | [-0.72886016369, -0.16350228673] | 0 |
| Feature vs Flat delta | +0.25535503632 | [+0.22196458937, +0.28872871384] | [+0.20113490465, +0.30955839856] | [-0.41819200505, +0.65262772554] | 16 |
| Feature vs Online delta | -1.52925961294 | [-1.56279993621, -1.49573931644] | [-1.58371331453, -1.47482593812] | [-2.18760072522, -0.92595621040] | 0 |
| Feature vs Local delta | -0.88401716743 | [-0.91750034325, -0.85055284065] | [-0.93838473522, -0.82966844868] | [-1.85067053353, -0.08964794872] | 0 |
| Feature vs Marginal delta | +2.37555934902 | [+2.29461952232, +2.45660648960] | [+2.24409051878, +2.50713549314] | [+1.94432704935, +2.72422344299] | 16 |
| Feature vs Displacement | +0.22364036596 | [+0.18319002987, +0.26411348003] | [+0.15794248837, +0.28936102153] | [-0.48289718567, +0.62767004837] | 16 |
| Feature vs Shuffle delta | +2.13845866167 | [+1.85363485576, +2.42346737952] | [+1.80645999330, +2.47064224198] | [+1.50196533192, +2.59859583228] | 16 |
| Feature vs Unsigned delta | +0.08621920172 | [+0.05801210465, +0.11443087442] | [+0.04040977020, +0.13203320887] | [-0.61266614602, +0.48294624104] | 16 |
| Feature vs High delta | +0.97114202068 | [+0.92892955347, +1.01336786037] | [+0.90258843625, +1.03970897760] | [+0.10473478885, +1.46545629305] | 16 |
| Feature vs Low delta | +4.18676210549 | [+4.14524875857, +4.22829634474] | [+4.11939973860, +4.25414536471] | [+3.55521096134, +4.71106390157] | 16 |
| Feature vs Zero delta | +1.10806137135 | [+0.95209249384, +1.26413053856] | [+0.85473911632, +1.36148391608] | [+0.31337699750, +1.63107904517] | 16 |
| Feature vs Independence | +1.94997283189 | [+1.91670081878, +1.98323116866] | [+1.89596089073, +2.00397109671] | [+1.44584292774, +2.41435515264] | 16 |
| Feature vs Online rank | +0.83257164017 | [+0.79922416053, +0.86590340396] | [+0.77842391781, +0.88670364668] | [+0.41275668975, +1.14910482296] | 16 |
| Feature vs Local rank | +0.79392465000 | [+0.76057437808, +0.82725913552] | [+0.73977212769, +0.84806138591] | [+0.36114280143, +1.08384943042] | 16 |
| Feature vs Fixed rank | +6.00886047603 | [+5.93291278127, +6.08487017958] | [+5.88557040782, +6.13221255303] | [+5.40421350397, +6.79973723955] | 16 |
| Feature vs Copula | +1.94471313643 | [+1.91309932625, +1.97631560269] | [+1.89339397572, +1.99602095322] | [+1.44344272292, +2.39611305440] | 16 |
| Feature vs Shuffle rank | +1.93819812806 | [+1.90048440623, +1.97587618646] | [+1.88708579191, +1.98927480078] | [+1.43854703066, +2.39522102353] | 16 |
| Feature vs Transpose rank | +1.93984868790 | [+1.90903411375, +1.97065400398] | [+1.88982699002, +1.98986112771] | [+1.43954886319, +2.39228489388] | 16 |
| Feature vs High rank | +2.07965827195 | [+2.04344254711, +2.11583286548] | [+2.02087508466, +2.13840032793] | [+1.56380517997, +2.54482100129] | 16 |
| Feature vs Low rank | +2.05028481046 | [+2.00207738168, +2.09847842473] | [+1.97201415316, +2.12854165324] | [+1.54671934713, +2.51014123264] | 16 |
| Feature vs Fixed independence | +7.35492018036 | [+7.32186788700, +7.38796866272] | [+7.30148200804, +7.40835454168] | [+6.83214647685, +8.32843016747] | 16 |
| Feature vs Prefix | -0.07080980702 | [-0.10422572801, -0.03741125078] | [-0.12507153490, -0.01656544389] | [-0.41740291572, +0.23043442859] | 2 |
| Feature vs Online event | -0.94360708702 | [-0.97709540056, -0.91013773130] | [-0.99798252977, -0.88925060208] | [-1.15202692525, -0.67074849265] | 0 |
| Feature vs Local event | -1.16034971424 | [-1.19385695537, -1.12686182654] | [-1.21475393703, -1.10596484487] | [-1.37194396493, -0.84802128989] | 0 |
| Feature vs Recency | +0.55565729218 | [+0.52228953702, +0.58900882604] | [+0.50147502439, +0.60982333868] | [+0.29225939551, +0.79541380478] | 16 |
| Feature vs Novelty | -0.37142101992 | [-0.44772820236, -0.29511150408] | [-0.49534377543, -0.24749593101] | [-0.54701127728, -0.15077307368] | 0 |
| Feature vs Shuffle event | +0.31713955566 | [+0.22978380666, +0.40446381431] | [+0.20644141358, +0.42780620739] | [+0.07103613547, +0.55466638137] | 15 |
| Feature vs Private novelty | -0.46664894835 | [-0.52674012364, -0.40655985308] | [-0.56423548254, -0.36906449418] | [-0.66058303832, -0.26886144897] | 0 |
| Feature vs Private returns | -0.79668940886 | [-0.85171798759, -0.74166890069] | [-0.88605149102, -0.70733539726] | [-0.99641200403, -0.53882379158] | 0 |
| Feature vs Flat event | +1.39225691998 | [+1.28087214292, +1.50364602339] | [+1.21137073711, +1.57314742920] | [+1.19980262110, +1.57543037464] | 16 |
| Feature vs Fair event | +0.31740341814 | [+0.28401771972, +0.35077246039] | [+0.26319114404, +0.37159903607] | [+0.05960945005, +0.54750215437] | 16 |
| Feature vs Direct graph | -0.39293179050 | [-0.42637371413, -0.35950781956] | [-0.44723507975, -0.33864645394] | [-0.63863649327, -0.01705804698] | 0 |
| Feature vs Online graph | -1.60556729661 | [-1.63911459877, -1.57204016049] | [-1.66003131015, -1.55112344911] | [-1.84196463585, -1.28697292963] | 0 |
| Feature vs Local graph | -1.86595291523 | [-1.89952438173, -1.83240209005] | [-1.92045231591, -1.81147415587] | [-2.11282539854, -1.52569767161] | 0 |
| Feature vs Uniform graph | -0.50849976240 | [-0.54195121918, -0.47506646926] | [-0.56281807890, -0.45419960954] | [-0.74108369645, -0.18907572811] | 0 |
| Feature vs Links | -1.37334382550 | [-1.40842762913, -1.33828756804] | [-1.43030394343, -1.31641125374] | [-1.57919130000, -1.06780064066] | 0 |
| Feature vs Rewired | -0.54430398259 | [-0.57442721383, -0.51418347227] | [-0.59322174880, -0.49538893729] | [-0.78890446367, -0.33754034060] | 0 |
| Feature vs No bits | +0.25280138305 | [+0.19903483881, +0.30652441164] | [+0.16549893773, +0.34006031272] | [+0.00389997760, +0.42962281895] | 16 |
| Feature vs No frequency | -1.14389848619 | [-1.18076248948, -1.10705993924] | [-1.20375282354, -1.08406960519] | [-1.32062582343, -0.79076791955] | 0 |
| Feature vs No direct | -1.09037971444 | [-1.12286468084, -1.05791672075] | [-1.14312334335, -1.03765805824] | [-1.24877732817, -0.91368826813] | 0 |
| Feature vs No reverse | -1.32612818126 | [-1.36260089719, -1.28968182190] | [-1.38534502829, -1.26693769080] | [-1.52347240533, -1.05252176774] | 0 |
| Feature vs No peers | -1.34320900522 | [-1.37869829009, -1.30774646970] | [-1.40082826156, -1.28561649822] | [-1.54639581164, -1.06509225122] | 0 |
| Feature vs Shuffle graph | -0.62983706383 | [-0.77577088872, -0.48394321765] | [-0.79817265604, -0.46154145034] | [-0.80654285082, -0.30945038634] | 0 |
| Feature vs Empirical spectrum | +2.55041070652 | [+2.51717502565, +2.58363380700] | [+2.49646932306, +2.60433950958] | [+1.97670658123, +3.03230544423] | 16 |
| Feature vs Online spectrum | -1.46481287643 | [-1.49834734186, -1.43129832015] | [-1.51925788958, -1.41038777243] | [-1.67151829697, -1.23748707759] | 0 |
| Feature vs Local spectrum | -1.53140314359 | [-1.56494366227, -1.49788265560] | [-1.58585713449, -1.47696918338] | [-1.70467540527, -1.30694113769] | 0 |
| Feature vs Neutral spectrum | -1.06585799297 | [-1.09935693600, -1.03237823088] | [-1.12024964232, -1.01148552456] | [-1.35944648902, -0.81111284549] | 0 |
| Feature vs Spectrum | -1.30845427303 | [-1.35056839589, -1.26636113956] | [-1.37683535307, -1.24009418237] | [-1.48783502934, -1.08812400737] | 0 |
| Feature vs Shuffle spectrum | -1.10023293927 | [-1.17727866402, -1.02322300016] | [-1.17324404629, -1.02725761790] | [-1.35548740246, -0.86414102308] | 0 |
| Feature vs No movement | -1.16768922779 | [-1.20336278752, -1.13203661950] | [-1.22561128313, -1.10978812388] | [-1.34496599890, -0.96664042910] | 0 |
| Feature vs No population | -1.29129713071 | [-1.32994521222, -1.25267298451] | [-1.35404802456, -1.22857017217] | [-1.47776098682, -1.07273179331] | 0 |
| Feature vs No long | -1.31736985846 | [-1.36279778494, -1.27196689764] | [-1.39113167979, -1.24363300279] | [-1.49415656127, -1.10708545896] | 0 |
| Feature vs No direct spectrum | -1.22477324257 | [-1.26590530258, -1.18366246302] | [-1.29155995213, -1.15800781346] | [-1.39310510169, -1.02165204528] | 0 |
| Feature vs No bits spectrum | +0.99655459727 | [+0.95918809932, +1.03388067397] | [+0.93588866517, +1.05718010812] | [+0.75050007345, +1.23318959859] | 16 |
| Feature vs Good turing | +1.27941944247 | [+1.24610336467, +1.31272062001] | [+1.22532671547, +1.33349726921] | [+0.92644123313, +1.60644301337] | 16 |
| Feature vs Recency gaps | +5.93874498069 | [+5.90565856420, +5.97182500132] | [+5.88516991166, +5.99231365386] | [+5.22675288925, +6.33069853341] | 16 |
| Feature vs Online gaps | -0.99876309065 | [-1.03225618504, -0.96528905475] | [-1.05314583688, -0.94439940291] | [-1.26242339911, -0.70564603419] | 0 |
| Feature vs Local gaps | -1.12068770978 | [-1.15419145914, -1.08720324146] | [-1.17508665002, -1.06630805057] | [-1.34745631088, -0.88170448692] | 0 |
| Feature vs Neutral gaps | -1.06585799297 | [-1.09935693600, -1.03237823088] | [-1.12024964232, -1.01148552456] | [-1.35944648902, -0.81111284549] | 0 |
| Feature vs Gaps | -0.94378468431 | [-0.99340892004, -0.89419711303] | [-1.02436056308, -0.86324546999] | [-1.10953319063, -0.68929635512] | 0 |
| Feature vs Rotated gaps | -0.97571623455 | [-1.01713668683, -0.93433064616] | [-1.04296914254, -0.90849819045] | [-1.13875652720, -0.71913373146] | 0 |
| Feature vs No relative | -0.90034801113 | [-0.94828194228, -0.85243593724] | [-0.97818355017, -0.82253432935] | [-1.13543575335, -0.66739288882] | 0 |
| Feature vs No spread | -1.01673311495 | [-1.05991421250, -0.97361543579] | [-1.08683604710, -0.94669360119] | [-1.18152194874, -0.76331349037] | 0 |
| Feature vs No age gaps | -1.21976536188 | [-1.26031144602, -1.17922406272] | [-1.28560567520, -1.15392983353] | [-1.41290542486, -0.94719805416] | 0 |
| Feature vs No direct gaps | -0.81759847217 | [-0.86636703590, -0.76886583967] | [-0.89678549112, -0.73844738444] | [-0.98053742056, -0.57951490540] | 0 |
| Feature vs No bits gaps | +1.60702236277 | [+1.55618753129, +1.65783778702] | [+1.52448144314, +1.68954387517] | [+1.33790500061, +1.91101682676] | 16 |
| Feature vs Frequency gaps | +2.66028189656 | [+2.62705254358, +2.69349886969] | [+2.60635324145, +2.71419817182] | [+2.06975797836, +3.15295360100] | 16 |
| Feature vs Uniform analogy | -0.79526311911 | [-0.82873869568, -0.76180622959] | [-0.84961898798, -0.74092593730] | [-0.96643662948, -0.41031522732] | 0 |
| Feature vs Online analogy | -1.53951167329 | [-1.57305293148, -1.50599046058] | [-1.59396675876, -1.48507663329] | [-1.74401253564, -1.07486866850] | 0 |
| Feature vs Local analogy | -1.73668493396 | [-1.77024433645, -1.70314593684] | [-1.79116672820, -1.68222354508] | [-1.93927514351, -1.25306143230] | 0 |
| Feature vs Copy analogy | -0.75639690362 | [-0.78986917235, -0.72294325099] | [-0.81074766078, -0.70206476257] | [-0.91590734331, -0.57074486831] | 0 |
| Feature vs Analogy | -1.27513205627 | [-1.31696857400, -1.23333949604] | [-1.34305557836, -1.20725249168] | [-1.47494811023, -0.96601225617] | 0 |
| Feature vs Displaced analogy | -1.11589099244 | [-1.15626979425, -1.07555552744] | [-1.18144850941, -1.05037681227] | [-1.36202044725, -0.81449994809] | 0 |
| Feature vs No match | -1.30000021549 | [-1.33869617828, -1.26135080203] | [-1.36282203966, -1.23722494065] | [-1.49911678243, -0.99851157958] | 0 |
| Feature vs No votes | -1.23372720346 | [-1.27369672834, -1.19379878823] | [-1.29861978813, -1.16887572844] | [-1.45835528789, -0.96639536349] | 0 |
| Feature vs No support | -1.24872646642 | [-1.29129299615, -1.20620126011] | [-1.31783665479, -1.17965760147] | [-1.44681246598, -0.93879332688] | 0 |
| Feature vs Xor analogy | -0.85167467697 | [-0.92253051268, -0.78088112846] | [-0.96672344527, -0.73668819587] | [-1.05782923379, -0.63990825544] | 0 |
| Feature vs Add analogy | -1.10541160924 | [-1.15332549434, -1.05752302544] | [-1.18321225132, -1.02763626846] | [-1.37646656838, -0.83059915836] | 0 |
| Feature vs Rotated analogy | -1.24399784112 | [-1.28780306825, -1.20023882651] | [-1.31511826882, -1.17292362594] | [-1.46060164355, -0.93915480402] | 0 |
| Feature vs Bits analogy | -0.07080980702 | [-0.10422572801, -0.03741125078] | [-0.12507153490, -0.01656544389] | [-0.41740291572, +0.23043442859] | 2 |
| Feature vs Position partial | +0.14337327334 | [+0.10997417753, +0.17675539535] | [+0.08913891579, +0.19759065709] | [-0.30638287931, +0.45438030553] | 16 |
| Feature vs Online partial | -1.26758863433 | [-1.30110537974, -1.23409143807] | [-1.32200717615, -1.21318964166] | [-1.61964885745, -0.84313765425] | 0 |
| Feature vs Local partial | -1.04487299643 | [-1.07837010632, -1.01139502918] | [-1.09926185898, -0.99050327652] | [-1.36759980111, -0.57472570375] | 0 |
| Feature vs Half partial | -0.73999039350 | [-0.77346126955, -0.70653810361] | [-0.79433899494, -0.68566037822] | [-1.02431939554, -0.32134411742] | 0 |
| Feature vs Partial | -1.00863266905 | [-1.04577702915, -0.97151304744] | [-1.06894372746, -0.94834634913] | [-1.33456960658, -0.60892562389] | 0 |
| Feature vs Displaced partial | +2.00347712618 | [+1.96908680652, +2.03784848703] | [+1.94765132234, +2.05928397121] | [+1.61283513205, +2.27233797422] | 16 |
| Feature vs No depth partial | -1.05969687921 | [-1.09210449682, -1.02731714403] | [-1.11231355102, -1.00710808983] | [-1.38783609030, -0.66132449067] | 0 |
| Feature vs No count partial | -0.88842318695 | [-0.92178482001, -0.85507602356] | [-0.94259473285, -0.83426611073] | [-1.19094721417, -0.47558888832] | 0 |
| Feature vs No disagreement | -0.89272343921 | [-0.93428527888, -0.85120044657] | [-0.96020510064, -0.82528062481] | [-1.20206029230, -0.48356022411] | 0 |
| Feature vs Short partial | -0.95094823595 | [-0.99091862224, -0.91104901078] | [-1.01583451993, -0.88613311309] | [-1.32209697755, -0.54112394454] | 0 |
| Feature vs Exact partial | -0.97674165848 | [-1.01370458088, -0.93980652945] | [-1.03675730123, -0.91675380910] | [-1.29583661171, -0.59566565140] | 0 |
| Feature vs Raw partial | +0.41257965364 | [+0.32520823614, +0.49993920962] | [+0.27069354627, +0.55445389949] | [+0.03568576343, +0.69888223684] | 16 |
| Feature vs Long partial | -0.38526792139 | [-0.41870921665, -0.35184456485] | [-0.43957021629, -0.33098356521] | [-0.97493142564, +0.17330217900] | 0 |
| Feature vs Isotropic ridge | -0.75237335709 | [-0.78584528408, -0.71892003886] | [-0.80672358546, -0.69804173748] | [-0.89737559241, -0.56514269584] | 0 |
| Feature vs Online ridge | -1.01854189854 | [-1.05203671329, -0.98506617838] | [-1.07292726717, -0.96417562450] | [-1.19095142419, -0.81488000958] | 0 |
| Feature vs Local ridge | -0.87834347381 | [-0.91182616195, -0.84487962436] | [-0.93271029266, -0.82399549365] | [-0.99789541381, -0.64102544347] | 0 |
| Feature vs Uniform ridge | -1.11323694561 | [-1.14674004042, -1.07975311822] | [-1.16763489429, -1.05885826435] | [-1.29686579728, -0.92566004967] | 0 |
| Feature vs Ridge | -0.84898962175 | [-0.88846585570, -0.80954180326] | [-0.91308750440, -0.78492015456] | [-0.99720629853, -0.68342512227] | 0 |
| Feature vs Displaced ridge | -0.06398377932 | [-0.10281376623, -0.02520499063] | [-0.12702735123, -0.00099140563] | [-0.16249586610, +0.05054327736] | 2 |
| Feature vs Diagonal ridge | -0.33351830555 | [-0.37049688451, -0.29655904881] | [-0.39356487522, -0.27349105810] | [-0.43206451431, -0.20315347906] | 0 |
| Feature vs No prefix ridge | +0.29610883973 | [+0.23955535131, +0.35263711440] | [+0.20427474841, +0.38791771729] | [-0.10923333361, +0.42466848051] | 16 |
| Feature vs No past ridge | +0.45469978818 | [+0.40426942014, +0.50506366858] | [+0.37282282331, +0.53651026541] | [+0.19875752961, +0.61921065099] | 16 |
| Feature vs No products ridge | -0.75109042387 | [-0.79530759508, -0.70691109601] | [-0.82288538579, -0.67933330529] | [-0.89740159515, -0.60199422765] | 0 |
| Feature vs Shared ridge | -1.01464913008 | [-1.05804158929, -0.97128461117] | [-1.08510610794, -0.94422009252] | [-1.18410937324, -0.81817687045] | 0 |
| Feature vs No second ridge | -0.87598608600 | [-0.92081447826, -0.83119091693] | [-0.94877452774, -0.80323086746] | [-1.00925129933, -0.70783776485] | 0 |
| Feature vs No shrinkage ridge | -0.46600854584 | [-0.50477455609, -0.42726071902] | [-0.52895782074, -0.40307745437] | [-0.61400666805, -0.25153919565] | 0 |
| Feature vs Raw feature | -0.06509380470 | [-0.09850927185, -0.03169569187] | [-0.11935479940, -0.01085016433] | [-0.34552578973, +0.14575382359] | 2 |
| Feature vs Random feature | -0.13712095860 | [-0.17054216389, -0.10371723908] | [-0.19139120317, -0.08286819980] | [-0.19892723298, -0.07368621606] | 0 |
| Feature vs Local feature | -0.29748145378 | [-0.33091558502, -0.26406510103] | [-0.35177237794, -0.24320830811] | [-0.39735674211, -0.11092288646] | 0 |
| Feature vs Replay feature | -0.33401326417 | [-0.36745036911, -0.30059400439] | [-0.38830891588, -0.27973545761] | [-0.42923144068, -0.14005085354] | 0 |
| Feature vs Displaced feature | -0.05653263712 | [-0.07072346788, -0.04234082030] | [-0.07957870746, -0.03348558072] | [-0.09210562449, -0.00803718914] | 0 |
| Feature vs Detached feature | +0.03619878552 | [-0.01960431363, +0.09197688756] | [-0.05441713667, +0.12678971061] | [+0.02773995818, +0.04123061486] | 12 |
| Feature vs No prefix feature | +0.70715843796 | [+0.66506887642, +0.74923396511] | [+0.63881165205, +0.77549118947] | [+0.44645699230, +0.78516484078] | 16 |
| Feature vs No past feature | +0.64511986142 | [+0.60201118254, +0.68826284025] | [+0.57510241707, +0.71517160572] | [+0.41141868862, +0.77422267152] | 16 |
| Feature vs Linear feature | -0.12696263339 | [-0.14988744517, -0.10403474266] | [-0.16419311751, -0.08972907031] | [-0.22716405263, -0.04668629892] | 0 |
| Feature vs No update feature | +7.35492018036 | [+7.32186788700, +7.38796866272] | [+7.30148200804, +7.40835454168] | [+6.83214647685, +8.32843016747] | 16 |
| Feature vs Permuted feature | +0.24522197631 | [+0.22608194050, +0.26434066171] | [+0.21414576537, +0.27627683685] | [+0.15265339348, +0.29087133963] | 16 |
| Feature vs Online feature | -0.24263934877 | [-0.27606903605, -0.20922733986] | [-0.29692318735, -0.18837318856] | [-0.30238942474, -0.17827073220] | 0 |

## Computation, memory and restart

The main screen used **976.81 CPU seconds** and **305.46 elapsed seconds**. It included preparation, fitting, replay, scoring, the order subset fits and restart. The final invocation reused 0 seed checkpoints. CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. Earlier donor training, the order tabulation, independent checks and report generation are outside this receipt.

The sandbox ran 864 visits and compared 460,800 packets under two schedules. Restarting seed 16 after support byte 81 reproduced all 952 remaining predictions and synchronized state. This cost 132,864 of 44,369,664 total neuron steps.

One foreign map occupies 288 bytes. The archive contains 1,224 primary map digests, including Local. Public arrays occupy 6,957,576 bytes before compression, excluding temporary working memory and container overhead.

Each of 72 historical segments produced a Feature and a Detached map, with 7,077,888 scored predictions per training method across eight optimization steps and 16 widths. A final evaluation before quantization adds 884,736 scored predictions per method. The work table includes all 15,925,248 historical loss terms. Each evaluation updates readouts for the initial 256 bits and includes the next 768 bits in the training loss. Replay and Online also train at six prefix lengths on support and query. All query prices include opening bits and any incomplete final word.

The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference and storage are waived. This optimistic screen cannot establish retention or generalization at equal computing cost. The following counts include inherited controls. Terms count individual mixture contributions. Some rows are subsets of other rows.

The original 5,504-bit program charge is optimistic. The multipath sandbox worker declares 14,752 program bits. The Python judge prices the inherited controls separately.

| [Recorded work](../screen.py) | Count |
| --- | ---: |
| Native visits | 864 |
| Compared packets | 460,800 |
| External prices | 114,278,400 |
| Training segments | 72 |
| Training maps | 144 |
| Historical adam steps | 1,152 |
| Historical objective width ticks | 21,233,664 |
| Historical scored width ticks | 15,925,248 |
| Replay prefixes | 108 |
| Online prefixes | 108 |
| Replay adam steps | 864 |
| Online adam steps | 108 |
| Replay objective width ticks | 13,934,592 |
| Online objective width ticks | 3,096,576 |
| Prefix rebuild width ticks | 3,096,576 |
| Recipient segments | 18 |
| Primary maps | 1,224 |
| Detached maps | 81 |
| Grid prices | 1,958,400 |
| Grid terms | 31,334,400 |
| Support maps | 81 |
| Transfer bytes per fit | 288 |
| Private readout scalars | 1,976 |
| Paired intervention width ticks | 22,118,400 |
| Ridge fits | 1,260 |
| Ridge projections | 81 |
| Ridge full updates | 47,001,600 |
| Ridge diagonal updates | 7,833,600 |
| Ridge online prices | 7,833,600 |
| Ridge intervention terms | 95,846,400 |
| Partial panel fits | 81 |
| Partial removals | 216 |
| Partial prefix ticks | 460,800 |
| Partial intervention terms | 95,846,400 |
| Partial recipient suffix updates | 7,191,396 |
| Partial online prices | 7,774,236 |
| Analogy panel fits | 81 |
| Analogy removals | 216 |
| Analogy prefix ticks | 460,800 |
| Analogy intervention terms | 95,846,400 |
| Analogy recipient votes | 52,935,984 |
| Gaps panel fits | 81 |
| Gaps removals | 216 |
| Gaps prefix ticks | 460,800 |
| Gaps intervention terms | 88,473,600 |
| Spectrum panel fits | 81 |
| Spectrum removals | 216 |
| Spectrum prefix ticks | 460,800 |
| Spectrum intervention terms | 88,473,600 |
| Links panel fits | 81 |
| Links prefix ticks | 460,800 |
| Links intervention terms | 88,473,600 |
| Novelty fits | 81 |
| Novelty prefix ticks | 460,800 |
| Novelty intervention terms | 73,728,000 |
| Copula fits | 81 |
| Copula prefix ticks | 1,843,200 |
| Copula fixed terms | 1,843,200 |
| Copula intervention terms | 88,473,600 |
| Copula neutral codes | 460,800 |
| Displacement fits | 81 |
| Displacement prefix ticks | 921,600 |
| Displacement fixed terms | 1,843,200 |
| Displacement intervention terms | 103,219,200 |
| Influence base terms | 3,715,200 |
| Influence design entries | 7,372,800 |
| Influence online steps | 28,800 |
| Influence dot products | 3,715,200 |
| Influence retrieval | 1,805,760 |
| Branch width ticks | 921,600 |
| Branch bank codes | 14,745,600 |
| Branch terms | 14,745,600 |
| Branch scheduled parent ticks | 29,168,640 |
| Branch private terms | 460,800 |
| Branch fits | 288 |
| Branch permutations | 144 |
| Branch fit prices | 36,864 |
| Consolidation width ticks | 921,600 |
| Consolidation bank codes | 236,851,200 |
| Consolidation terms | 235,929,600 |
| Consolidation private terms | 7,372,800 |
| Consolidation fits | 288 |
| Consolidation permutations | 144 |
| Consolidation fit prices | 589,824 |
| Regime width ticks | 921,600 |
| Regime bank codes | 5,529,600 |
| Regime terms | 235,929,600 |
| Regime fixed terms | 2,764,800 |
| Regime private terms | 7,372,800 |
| Regime identity terms | 14,745,600 |
| Regime fits | 288 |
| Regime permutations | 144 |
| Regime fit prices | 589,824 |
| Age width ticks | 921,600 |
| Age areas | 41,472,000 |
| Age pooled ticks | 921,600 |
| Age terms | 235,929,600 |
| Age fixed terms | 2,764,800 |
| Age private terms | 7,372,800 |
| Age ablation terms | 44,236,800 |
| Age fits | 288 |
| Age permutations | 144 |
| Age fit prices | 589,824 |
| Merge width ticks | 921,600 |
| Merge bank codes | 4,608,000 |
| Merge private terms | 7,372,800 |
| Merge fitted terms | 88,473,600 |
| Merge fits | 288 |
| Merge permutations | 144 |
| Merge fit prices | 589,824 |
| Merge fresh ticks | 774,144 |
| Merge fresh max prices | 774,144 |
| Cause codes | 16,588,800 |
| Cause configurations | 66,355,200 |
| Cause background codes | 921,600 |
| Cause updates | 1,597,968 |
| Cause decisions | 2,142 |
| Cause gram products | 18,271,872 |
| Cause pairs | 364,536 |
| Cause private terms | 3,686,400 |
| Cause fitted terms | 117,964,800 |
| Cause fits | 288 |
| Cause permutations | 144 |
| Cause mask reads | 432 |
| Cause schedule checks | 186,624 |
| Inherited prices | 32,256,000 |
| Span likelihood terms | 549,090,432 |
| Span terms | 34,099,200 |
| Span fits | 144 |
| Recurrence bank | 235,929,600 |
| Recurrence terms | 140,544,000 |
| Recurrence fits | 288 |
| Channel codes | 6,451,200 |
| Top bank terms | 7,372,800 |
| Top reindexed | 46,006,272 |
| Top suffix codes | 115,200 |
| Graph edges | 23,713,488 |
| Graph padded | 31,539,744 |
| Graph fits | 144 |
| Graph private prices | 4,608,000 |
| Graph terms | 22,118,400 |

[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)
