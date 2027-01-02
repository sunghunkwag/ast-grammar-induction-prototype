# Does the gate make better use of bound examples?

**Missed the [registered diagnostic](../BINDING.md).** 2 of 12 required comparisons failed the strict sign or omission test. The four paths use the same private counts, historical fits and observations. Shuffle rotates earlier outcomes. Ungated removes the nonlinear interaction with the match distribution. The final path combines these changes.

## Whole-query loss

Bits per byte, averaged across nine destinations and eight panels. Rows supply the current width predictions. Columns supply the history of earlier width losses.

| Forecasts / history | Set | Shuffle | Ungated | Both |
| --- | ---: | ---: | ---: | ---: |
| Set | 5.5562652 | 5.5855458 | 5.5581530 | 5.5875119 |
| Shuffle | 6.3991124 | 6.4976251 | 6.3988001 | 6.5051170 |
| Ungated | 5.5960535 | 5.6318334 | 5.5967411 | 5.6220195 |
| Both | 5.8973367 | 5.9523175 | 5.9007627 | 5.9259595 |

## Effects

A positive binding benefit means correct past context and outcome pairs reduce cost. A positive interaction means that benefit is larger with the gate active. Diagonal uses each path’s own history. Fixed history uses Set’s earlier losses for all rows. Reallocation is their difference, which depends on the choice of reference. All values use raw bits per byte. Intervals are descriptive 95% Student intervals. Omissions keep donor fits fixed. The sign test includes every omission. A cross marks a failed requirement.

### Diagonal

| Bytes | Effect | Mean | Home interval | Panel interval | Omission range | Positive homes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1–25 | Binding with gate | +0.2907898 | [+0.0169476, +0.5646319] | [+0.2592279, +0.3223517] | [+0.2112217, +0.3431546] | 8/9 |
| 1–25 | Binding without gate | +0.1423264 | [-0.0351371, +0.3197899] | [+0.1200210, +0.1646317] | [+0.0868871, +0.1793656] | 7/9 |
| 1–25 | Gate with binding | +0.1377551 | [-0.0526377, +0.3281479] | [+0.1019644, +0.1735458] | [+0.0892159, +0.1779857] | 6/9 |
| 1–25 | Interaction | +0.1484634 | [+0.0343019, +0.2626249] | [+0.1301499, +0.1667770] | [+0.1152508, +0.1727627] | 8/9 |
| 26–100 | Binding with gate | +0.9642422 | [+0.3955976, +1.5328867] | [+0.7876353, +1.1408491] | [+0.7864026, +1.0873078] | 8/9 |
| 26–100 | Binding without gate | +0.3052084 | [+0.1075339, +0.5028829] | [+0.2503706, +0.3600462] | [+0.2597745, +0.3489228] | 7/9 |
| 26–100 | Gate with binding | +0.0520633 | [-0.3003359, +0.4044625] | [-0.0095107, +0.1136373] | [-0.0576611, +0.1155820] | 4/9 |
| 26–100 | Interaction | +0.6590338 | [+0.2373164, +1.0807512] | [+0.5212879, +0.7967797] | [+0.5038076, +0.7403322] | 9/9 |
| 101–200 | Binding with gate | +1.0868407 | [+0.4628185, +1.7108629] | [+0.8965569, +1.2771244] | [+0.8695775, +1.2390653] | 8/9 |
| 101–200 | Binding without gate | +0.3939489 | [+0.1422874, +0.6456104] | [+0.3454898, +0.4424081] | [+0.3172202, +0.4536538] | 8/9 |
| 101–200 | Gate with binding × | +0.0074655 | [-0.3116462, +0.3265772] | [-0.0633360, +0.0782670] | [-0.0584094, +0.0922450] | 5/9 |
| 101–200 | Interaction | +0.6928917 | [+0.3039429, +1.0818406] | [+0.5391520, +0.8466315] | [+0.5523572, +0.7854115] | 8/9 |
| 1–200 | Binding with gate | +0.9413599 | [+0.4228524, +1.4598674] | [+0.7764542, +1.1062655] | [+0.7582609, +1.0669826] | 8/9 |
| 1–200 | Binding without gate | +0.3292184 | [+0.1575175, +0.5009193] | [+0.2820013, +0.3764356] | [+0.2787481, +0.3750569] | 8/9 |
| 1–200 | Gate with binding | +0.0404759 | [-0.2552383, +0.3361900] | [-0.0215706, +0.1025223] | [-0.0371212, +0.1087559] | 5/9 |
| 1–200 | Interaction | +0.6121415 | [+0.2550936, +0.9691894] | [+0.4822421, +0.7420409] | [+0.4795128, +0.6919257] | 8/9 |

### Fixed history

| Bytes | Effect | Mean | Home interval | Panel interval | Omission range | Positive homes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1–25 | Binding with gate | +0.3459353 | [+0.0031984, +0.6886722] | [+0.2914883, +0.4003824] | [+0.2308127, +0.4094498] | 8/9 |
| 1–25 | Binding without gate | +0.1729418 | [-0.0006584, +0.3465420] | [+0.1480981, +0.1977854] | [+0.1221662, +0.2148906] | 8/9 |
| 1–25 | Gate with binding | +0.1181296 | [-0.0545309, +0.2907902] | [+0.0830047, +0.1532545] | [+0.0717231, +0.1518050] | 6/9 |
| 1–25 | Interaction | +0.1729935 | [-0.0036710, +0.3496580] | [+0.1401508, +0.2058363] | [+0.1086465, +0.1987782] | 8/9 |
| 26–100 | Binding with gate | +0.8631454 | [+0.4309085, +1.2953823] | [+0.7037451, +1.0225458] | [+0.7697455, +0.9735746] | 8/9 |
| 26–100 | Binding without gate | +0.2943900 | [+0.1051161, +0.4836640] | [+0.2469179, +0.3418621] | [+0.2476918, +0.3353208] | 7/9 |
| 26–100 | Gate with binding | +0.0424160 | [-0.3046588, +0.3894908] | [-0.0157678, +0.1005998] | [-0.0620892, +0.1054702] | 4/9 |
| 26–100 | Interaction | +0.5687554 | [+0.3121335, +0.8253774] | [+0.4438213, +0.6936895] | [+0.5220537, +0.6387699] | 9/9 |
| 101–200 | Binding with gate | +0.9518515 | [+0.5201742, +1.3835288] | [+0.7748598, +1.1288431] | [+0.8516366, +1.0872025] | 8/9 |
| 101–200 | Binding without gate | +0.3385385 | [+0.1500048, +0.5270722] | [+0.2836094, +0.3934676] | [+0.2904675, +0.3913170] | 8/9 |
| 101–200 | Gate with binding × | +0.0182321 | [-0.2863228, +0.3227870] | [-0.0510746, +0.0875389] | [-0.0462969, +0.0922743] | 5/9 |
| 101–200 | Interaction | +0.6133130 | [+0.3473111, +0.8793149] | [+0.4805685, +0.7460575] | [+0.5405178, +0.6958854] | 8/9 |
| 1–200 | Binding with gate | +0.8428472 | [+0.4841888, +1.2015056] | [+0.6884793, +0.9972150] | [+0.7571256, +0.9560165] | 8/9 |
| 1–200 | Binding without gate | +0.3012832 | [+0.1633868, +0.4391796] | [+0.2538438, +0.3487226] | [+0.2659743, +0.3436878] | 8/9 |
| 1–200 | Gate with binding | +0.0397883 | [-0.2461689, +0.3257454] | [-0.0204091, +0.0999856] | [-0.0333374, +0.1031541] | 5/9 |
| 1–200 | Interaction | +0.5415640 | [+0.3132094, +0.7699185] | [+0.4245789, +0.6585490] | [+0.4831390, +0.6123287] | 8/9 |

### Reallocation

| Bytes | Effect | Mean | Home interval | Panel interval | Omission range | Positive homes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1–25 | Binding with gate | -0.0551455 | [-0.1835364, +0.0732453] | [-0.0849961, -0.0252950] | [-0.0716509, -0.0022427] | 4/9 |
| 1–25 | Binding without gate | -0.0306154 | [-0.1018015, +0.0405706] | [-0.0402809, -0.0209499] | [-0.0492623, -0.0088470] | 4/9 |
| 1–25 | Gate with binding | +0.0196255 | [-0.0191916, +0.0584426] | [+0.0146722, +0.0245788] | [+0.0048961, +0.0261808] | 5/9 |
| 1–25 | Interaction | -0.0245301 | [-0.1062394, +0.0571792] | [-0.0484867, -0.0005736] | [-0.0437358, +0.0066043] | 3/9 |
| 26–100 | Binding with gate | +0.1010968 | [-0.1805410, +0.3827345] | [+0.0638897, +0.1383038] | [-0.0201461, +0.1307050] | 4/9 |
| 26–100 | Binding without gate | +0.0108184 | [-0.0043075, +0.0259443] | [-0.0058722, +0.0275090] | [+0.0067709, +0.0136020] | 5/9 |
| 26–100 | Gate with binding | +0.0096473 | [-0.0058433, +0.0251379] | [+0.0035148, +0.0157798] | [+0.0044281, +0.0117670] | 5/9 |
| 26–100 | Interaction | +0.0902784 | [-0.1838255, +0.3643822] | [+0.0650745, +0.1154823] | [-0.0276571, +0.1186224] | 3/9 |
| 101–200 | Binding with gate | +0.1349892 | [-0.1361485, +0.4061269] | [+0.1111344, +0.1588440] | [+0.0179409, +0.1518628] | 6/9 |
| 101–200 | Binding without gate | +0.0554104 | [-0.0587495, +0.1695703] | [+0.0473268, +0.0634941] | [+0.0061015, +0.0623368] | 6/9 |
| 101–200 | Gate with binding | -0.0107667 | [-0.0355271, +0.0139938] | [-0.0127338, -0.0087995] | [-0.0121128, -0.0000293] | 4/9 |
| 101–200 | Interaction | +0.0795788 | [-0.0791453, +0.2383029] | [+0.0538832, +0.1052743] | [+0.0118394, +0.0946095] | 7/9 |
| 1–200 | Binding with gate | +0.0985127 | [-0.1260679, +0.3230933] | [+0.0751920, +0.1218334] | [+0.0011353, +0.1116344] | 5/9 |
| 1–200 | Binding without gate | +0.0279352 | [-0.0258539, +0.0817243] | [+0.0219942, +0.0338761] | [+0.0047615, +0.0319545] | 6/9 |
| 1–200 | Gate with binding | +0.0006876 | [-0.0139847, +0.0153599] | [-0.0021021, +0.0034773] | [-0.0037839, +0.0056018] | 5/9 |
| 1–200 | Interaction | +0.0705775 | [-0.1005873, +0.2417423] | [+0.0508170, +0.0903381] | [-0.0036262, +0.0811933] | 3/9 |

## Checks and scope

Two independent engines compared 7,372,800 member codes each. Integer likelihood products checked 1,843,200 crossed mixtures within one code. The three overlapping diagonal paths matched the primary digests and prices. The [receipt](binding.json) retains cumulative prices and digests by destination, panel, row and column. Private verification and calculation took 121.988 CPU seconds and 124.961 elapsed seconds. No new fits, data or native steps were used. Seed repetitions, shared observations and multiple comparisons limit inference. This test cannot change the primary decision or certify independent transfer.
