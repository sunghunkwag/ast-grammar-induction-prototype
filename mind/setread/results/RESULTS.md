# Can a learned function of private examples transfer?

**Missed the 2% threshold.** Adding Set with free whole-query fallback saved **0.000000000%** of 959,601.435919 charged bits. Set improved 0 of 144 visits by 0.000000 bits in total. The [registration](../SCREEN.md) makes this the sole implementation decision. Each predictor sees only earlier outcomes. The opportunity calculation chooses in hindsight. All findings are exploratory and use the same nine homes.

Pool cost 166,912.935919 raw query bits. Choosing the cheapest complete Base path per visit cost 127,743.034080 bits. Adding Set lowered or preserved that cost at 127,743.034080 bits. The threshold required 133.277977 bits saved per visit on average. Set minus the best Base path ranged from +69.144432 to +564.620099 bits, averaging +224.148639.

## Hindsight and choices made on support

Base includes columns 0–290. Full adds Set and Null adds Shuffle. Restricted menus remove columns 0–5. Each forward choice minimizes cost on all 200 support bytes, breaks ties by first index and starts a fresh state on the query. Positive savings favor the first menu. The charged percentage pools bits. The descriptive 95% Student intervals use nine home percentages or eight panel means of paired seed percentages. These can center on different values. Homes share donors and panels see repeated queries.

| Comparison | Charged % | Home 95% | Panel 95% | Drop one home | Without weather |
|---|---:|---:|---:|---:|---:|
| Opportunity | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward full vs base | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward null vs base | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward full vs null | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward restricted full vs restricted base | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward restricted null vs restricted base | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward restricted full vs restricted null | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |

Support selected Set in 0 visits and Shuffle in 0 in the respective menus. The restricted counts were 0 and 0. Full changed the selected query forecast relative to Base in 0 visits. Among 43,056 query paths, 5,700 repeated an earlier forecast digest within the same visit. Including support, the count was 11,460 of 86,112.

### Omit one destination from scoring

Training histories stay fixed. Each value is a percentage of the remaining charge.

| Omitted | Opportunity | Full vs Base | Full vs Null |
|---|---:|---:|---:|
| Speech | +0.0000000 | +0.0000000 | +0.0000000 |
| ECG | +0.0000000 | +0.0000000 | +0.0000000 |
| EEG | +0.0000000 | +0.0000000 | +0.0000000 |
| Weather | +0.0000000 | +0.0000000 | +0.0000000 |
| Microscopy | +0.0000000 | +0.0000000 | +0.0000000 |
| Astronomy | +0.0000000 | +0.0000000 | +0.0000000 |
| Seismogram | +0.0000000 | +0.0000000 | +0.0000000 |
| Satellite | +0.0000000 | +0.0000000 | +0.0000000 |
| Multilingual | +0.0000000 | +0.0000000 | +0.0000000 |

## Fit on historical data

There are 72 separate 128-byte segments. Full and Additive each start a new fit on each segment. The table prices quantized predictions on that same segment. These in-sample losses measure fit only. A tied prediction counts as a one.

| Fit | Bits per byte | Correct bits % | Segments cheaper than Initial |
|---|---:|---:|---:|
| Initial | 6.1155692 | 69.0240 | 0 |
| Full | 5.1249485 | 75.4625 | 72 |
| Additive | 5.2750243 | 74.4331 | 72 |

The optimizer minimizes ideal mixture loss in nats per bit before wire rounding. All fits use the final step, even if an earlier step had lower loss.

| Adam steps | Full | Additive |
|---:|---:|---:|
| 0 | 0.529874134 | 0.531852526 |
| 1 | 0.509379929 | 0.518068517 |
| 2 | 0.493205732 | 0.506548538 |
| 3 | 0.479967990 | 0.496482391 |
| 4 | 0.469646414 | 0.487276198 |
| 5 | 0.462482256 | 0.479281150 |
| 6 | 0.457804216 | 0.472687579 |
| 7 | 0.454884764 | 0.467557995 |
| 8 | 0.452964905 | 0.463872124 |
| 9 | 0.451133486 | 0.461282763 |
| 10 | 0.448921026 | 0.459457314 |
| 11 | 0.446402800 | 0.458140073 |
| 12 | 0.443865319 | 0.457118027 |

## Adaptation on fresh queries

Each row follows one method throughout the query. The three cumulative costs are raw bits per byte. Correct bit percentages cover those same prefixes. The first bits count. The final column counts full-query forecast digests identical to Set over 144 visits.

| Path | 25 bytes | 100 bytes | 200 bytes | Correct 25 % | Correct 100 % | Correct 200 % | Same as Set |
|---|---:|---:|---:|---:|---:|---:|---:|
| Set | 5.6206643 | 5.6841878 | 5.5562652 | 71.0139 | 71.5538 | 72.5234 | 144 |
| Local | 5.3759392 | 5.5007458 | 5.3082191 | 72.0000 | 72.7083 | 74.4375 | 0 |
| Replay | 6.2329837 | 6.0258957 | 5.5971151 | 68.5556 | 70.2639 | 73.1042 | 0 |
| Online | 6.2329837 | 6.0591350 | 5.6964574 | 68.5556 | 69.1667 | 71.5208 | 0 |
| Kernel | 5.7776816 | 5.5700930 | 5.3494603 | 71.1111 | 71.9861 | 73.8958 | 0 |
| Exact | 5.9218681 | 5.8198845 | 5.5587273 | 70.2778 | 72.1111 | 73.5139 | 0 |
| Initial | 6.2329837 | 6.2644063 | 6.1448040 | 68.5556 | 68.1250 | 69.0972 | 0 |
| Counts | 6.2862154 | 6.3262876 | 6.2155582 | 67.8333 | 67.8056 | 68.6389 | 0 |
| Shuffle | 5.9114541 | 6.4800669 | 6.4976251 | 70.8889 | 70.4184 | 70.7969 | 0 |
| Additive | 5.6179506 | 5.6497215 | 5.5075975 | 70.9861 | 71.6840 | 72.5877 | 0 |
| Ungated | 5.7584194 | 5.7576741 | 5.5967411 | 70.9097 | 71.3733 | 72.1007 | 0 |
| Blind | 6.8151823 | 7.0123460 | 7.0129152 | 63.1250 | 58.4861 | 58.1519 | 0 |
| Frozen | 5.7650580 | 5.7172363 | 5.5452567 | 70.7778 | 71.7083 | 72.7960 | 0 |
| Short | 5.7353484 | 5.8733229 | 5.7047526 | 71.3472 | 71.2674 | 72.6189 | 0 |
| No counts | 6.9494711 | 7.0184749 | 6.9544718 | 62.5764 | 63.1632 | 63.8663 | 0 |

### Paired savings over individual controls

Positive means Set saved raw bits per byte. The first three windows are disjoint. The full window overlaps them. Each comparison collapses repeated seed pairs before computing descriptive 95% Student intervals across nine home means or eight historical panel means. Wins count positive home means. Omission ranges drop one destination from scoring. Shared observations and multiple comparisons limit interpretation.

| Control | Bytes | Saving | Home 95% | Panel 95% | Omit one | Wins / 9 |
|---|---|---:|---:|---:|---:|---:|
| Drift | 1–25 | +0.1506537 | [-0.1142493, +0.4155567] | [+0.1239657, +0.1773417] | [+0.0783378, +0.2192850] | 7 |
| Drift | 26–100 | -0.2491527 | [-0.4296871, -0.0686184] | [-0.2988668, -0.1994387] | [-0.2839141, -0.1937974] | 2 |
| Drift | 101–200 | -0.4960039 | [-0.7739126, -0.2180952] | [-0.5588946, -0.4331132] | [-0.5982465, -0.4364785] | 1 |
| Drift | 1–200 | -0.3226025 | [-0.5308899, -0.1143151] | [-0.3729845, -0.2722206] | [-0.3874599, -0.2635027] | 1 |
| Local drift | 1–25 | +0.0160365 | [-0.2926447, +0.3247178] | [-0.0174900, +0.0495630] | [-0.0781616, +0.1110211] | 6 |
| Local drift | 26–100 | -0.3149786 | [-0.5397758, -0.0901813] | [-0.3571539, -0.2728032] | [-0.3641749, -0.2424758] | 1 |
| Local drift | 101–200 | -0.5705962 | [-0.8228328, -0.3183597] | [-0.6311478, -0.5100447] | [-0.6604798, -0.5104883] | 1 |
| Local drift | 1–200 | -0.4014105 | [-0.6218809, -0.1809401] | [-0.4499689, -0.3528522] | [-0.4567899, -0.3322950] | 1 |
| Grid drift | 1–25 | -0.0363881 | [-0.3476769, +0.2749006] | [-0.0699146, -0.0028616] | [-0.1429124, +0.0457984] | 3 |
| Grid drift | 26–100 | -0.3246516 | [-0.5570829, -0.0922204] | [-0.3668270, -0.2824763] | [-0.3792685, -0.2535522] | 1 |
| Grid drift | 101–200 | -0.5779900 | [-0.8650444, -0.2909356] | [-0.6385415, -0.5174385] | [-0.6712045, -0.4968972] | 1 |
| Grid drift | 1–200 | -0.4152879 | [-0.6487940, -0.1817817] | [-0.4638462, -0.3667295] | [-0.4674895, -0.3378059] | 1 |
| Replay feature | 1–25 | +0.6788243 | [+0.1538557, +1.2037930] | [+0.6452978, +0.7123508] | [+0.5485040, +0.7959718] | 7 |
| Replay feature | 26–100 | -0.1466413 | [-0.3607851, +0.0675025] | [-0.1888167, -0.1044659] | [-0.1941569, -0.0911094] | 3 |
| Replay feature | 101–200 | -0.4555032 | [-0.6782009, -0.2328055] | [-0.5160547, -0.3949517] | [-0.5197707, -0.4050343] | 1 |
| Replay feature | 1–200 | -0.1978891 | [-0.3832270, -0.0125511] | [-0.2464474, -0.1493307] | [-0.2351413, -0.1371867] | 2 |
| Local | 1–25 | -0.2447251 | [-0.4386185, -0.0508316] | [-0.2782516, -0.2111986] | [-0.2806440, -0.1900969] | 2 |
| Local | 26–100 | -0.1630143 | [-0.3295833, +0.0035547] | [-0.2051897, -0.1208389] | [-0.2095412, -0.1194059] | 2 |
| Local | 101–200 | -0.3126503 | [-0.6445841, +0.0192835] | [-0.3732018, -0.2520987] | [-0.4279324, -0.2405472] | 1 |
| Local | 1–200 | -0.2480461 | [-0.4808298, -0.0152625] | [-0.2966045, -0.1994878] | [-0.3275887, -0.1965254] | 2 |
| Replay | 1–25 | +0.6123193 | [+0.1857363, +1.0389024] | [+0.5787928, +0.6458458] | [+0.4605494, +0.6813628] | 9 |
| Replay | 26–100 | +0.2515040 | [-0.0769408, +0.5799488] | [+0.2093286, +0.2936794] | [+0.1582087, +0.3184933] | 6 |
| Replay | 101–200 | -0.2600081 | [-0.4491293, -0.0708868] | [-0.3205596, -0.1994565] | [-0.3162778, -0.2221314] | 1 |
| Replay | 1–200 | +0.0408499 | [-0.1707249, +0.2524247] | [-0.0077085, +0.0894082] | [-0.0011983, +0.0935396] | 5 |
| Online | 1–25 | +0.6123193 | [+0.1857363, +1.0389024] | [+0.5787928, +0.6458458] | [+0.4605494, +0.6813628] | 9 |
| Online | 26–100 | +0.2958231 | [-0.2347698, +0.8264161] | [+0.2536478, +0.3379985] | [+0.1386610, +0.3808363] | 5 |
| Online | 101–200 | -0.0945628 | [-0.4154824, +0.2263567] | [-0.1551144, -0.0340113] | [-0.1752484, -0.0302579] | 3 |
| Online | 1–200 | +0.1401922 | [-0.2385959, +0.5189803] | [+0.0916338, +0.1887505] | [+0.0339422, +0.2128550] | 5 |
| Kernel | 1–25 | +0.1570173 | [-0.0416115, +0.3556462] | [+0.1234908, +0.1905438] | [+0.1081163, +0.1965564] | 6 |
| Kernel | 26–100 | -0.2044655 | [-0.3478410, -0.0610900] | [-0.2466409, -0.1622901] | [-0.2295626, -0.1527242] | 0 |
| Kernel | 101–200 | -0.2995149 | [-0.4552358, -0.1437941] | [-0.3600665, -0.2389634] | [-0.3289935, -0.2490025] | 0 |
| Kernel | 1–200 | -0.2068049 | [-0.3149516, -0.0986582] | [-0.2553632, -0.1582465] | [-0.2255904, -0.1702014] | 0 |
| Exact | 1–25 | +0.3012038 | [+0.0794738, +0.5229337] | [+0.2676773, +0.3347303] | [+0.2439823, +0.3525651] | 8 |
| Exact | 26–100 | +0.0805276 | [-0.1352729, +0.2963281] | [+0.0383522, +0.1227030] | [+0.0440644, +0.1448132] | 6 |
| Exact | 101–200 | -0.1307724 | [-0.3435794, +0.0820345] | [-0.1913240, -0.0702209] | [-0.1676721, -0.0500289] | 3 |
| Exact | 1–200 | +0.0024621 | [-0.1740492, +0.1789734] | [-0.0460962, +0.0510204] | [-0.0191550, +0.0711854] | 6 |
| Initial | 1–25 | +0.6123193 | [+0.1857363, +1.0389024] | [+0.5787928, +0.6458458] | [+0.4605494, +0.6813628] | 9 |
| Initial | 26–100 | +0.5695182 | [-0.1395764, +1.2786128] | [+0.5273428, +0.6116936] | [+0.3810269, +0.6859717] | 5 |
| Initial | 101–200 | +0.5968591 | [-0.1466998, +1.3404181] | [+0.5363076, +0.6574106] | [+0.4089286, +0.7576018] | 6 |
| Initial | 1–200 | +0.5885388 | [-0.0763091, +1.2533867] | [+0.5399805, +0.6370971] | [+0.4169179, +0.7187857] | 6 |
| Counts | 1–25 | +0.6655511 | [+0.2078629, +1.1232392] | [+0.6320245, +0.6990776] | [+0.5037791, +0.7394146] | 9 |
| Counts | 26–100 | +0.6342827 | [-0.1099502, +1.3785156] | [+0.5921073, +0.6764580] | [+0.4378256, +0.7602656] | 6 |
| Counts | 101–200 | +0.6764862 | [-0.1116120, +1.4645843] | [+0.6159346, +0.7370377] | [+0.4854637, +0.8446068] | 6 |
| Counts | 1–200 | +0.6592930 | [-0.0461668, +1.3647528] | [+0.6107346, +0.7078513] | [+0.4821563, +0.7956937] | 6 |
| Shuffle | 1–25 | +0.2907898 | [+0.0169476, +0.5646319] | [+0.2592279, +0.3223517] | [+0.2112217, +0.3431546] | 8 |
| Shuffle | 26–100 | +0.9642422 | [+0.3955976, +1.5328867] | [+0.7876353, +1.1408491] | [+0.7864026, +1.0873078] | 8 |
| Shuffle | 101–200 | +1.0868407 | [+0.4628185, +1.7108629] | [+0.8965569, +1.2771244] | [+0.8695775, +1.2390653] | 8 |
| Shuffle | 1–200 | +0.9413599 | [+0.4228524, +1.4598674] | [+0.7764542, +1.1062655] | [+0.7582609, +1.0669826] | 8 |
| Additive | 1–25 | -0.0027137 | [-0.0618195, +0.0563921] | [-0.0334799, +0.0280525] | [-0.0140305, +0.0158254] | 5 |
| Additive | 26–100 | -0.0450505 | [-0.1914473, +0.1013463] | [-0.0759337, -0.0141673] | [-0.0930799, -0.0210430] | 4 |
| Additive | 101–200 | -0.0628691 | [-0.1995128, +0.0737746] | [-0.1046311, -0.0211071] | [-0.0889643, -0.0232675] | 4 |
| Additive | 1–200 | -0.0486677 | [-0.1694382, +0.0721029] | [-0.0836000, -0.0137354] | [-0.0811409, -0.0176289] | 3 |
| Ungated | 1–25 | +0.1377551 | [-0.0526377, +0.3281479] | [+0.1019644, +0.1735458] | [+0.0892159, +0.1779857] | 6 |
| Ungated | 26–100 | +0.0520633 | [-0.3003359, +0.4044625] | [-0.0095107, +0.1136373] | [-0.0576611, +0.1155820] | 4 |
| Ungated | 101–200 | +0.0074655 | [-0.3116462, +0.3265772] | [-0.0633360, +0.0782670] | [-0.0584094, +0.0922450] | 5 |
| Ungated | 1–200 | +0.0404759 | [-0.2552383, +0.3361900] | [-0.0215706, +0.1025223] | [-0.0371212, +0.1087559] | 5 |
| Blind | 1–25 | +1.1945180 | [+0.2295624, +2.1594736] | [+1.0980276, +1.2910084] | [+0.9397991, +1.3685337] | 6 |
| Blind | 26–100 | +1.3727049 | [+0.2972455, +2.4481643] | [+1.2293848, +1.5160249] | [+1.0331892, +1.5793735] | 8 |
| Blind | 101–200 | +1.5851418 | [+0.3800004, +2.7902833] | [+1.3817818, +1.7885019] | [+1.2734833, +1.8424493] | 7 |
| Blind | 1–200 | +1.4566500 | [+0.5006200, +2.4126800] | [+1.2909757, +1.6223243] | [+1.2058317, +1.6845564] | 8 |
| Frozen | 1–25 | +0.1443937 | [+0.0038308, +0.2849565] | [+0.1168391, +0.1719483] | [+0.1098240, +0.1751639] | 7 |
| Frozen | 26–100 | -0.0040666 | [-0.2685961, +0.2604629] | [-0.0629527, +0.0548195] | [-0.0941412, +0.0386998] | 4 |
| Frozen | 101–200 | -0.0550654 | [-0.2875285, +0.1773977] | [-0.1115881, +0.0014573] | [-0.1131103, +0.0042366] | 4 |
| Frozen | 1–200 | -0.0110085 | [-0.2305184, +0.2085015] | [-0.0637614, +0.0417444] | [-0.0781301, +0.0372677] | 4 |
| Short | 1–25 | +0.1146841 | [-0.1256689, +0.3550371] | [+0.0952063, +0.1341619] | [+0.0351542, +0.1586115] | 5 |
| Short | 26–100 | +0.2139521 | [-0.0643344, +0.4922385] | [+0.1975361, +0.2303680] | [+0.1500004, +0.2776259] | 6 |
| Short | 101–200 | +0.1078396 | [-0.1845448, +0.4002241] | [+0.0602291, +0.1554502] | [+0.0336830, +0.1716916] | 5 |
| Short | 1–200 | +0.1484874 | [-0.0594166, +0.3563914] | [+0.1182641, +0.1787106] | [+0.1002495, +0.1910065] | 6 |
| No counts | 1–25 | +1.3288067 | [+0.3327857, +2.3248278] | [+1.1778994, +1.4797141] | [+1.0263550, +1.5040792] | 8 |
| No counts | 26–100 | +1.3361138 | [+0.5925672, +2.0796605] | [+1.1867682, +1.4854595] | [+1.1480802, +1.4848989] | 9 |
| No counts | 101–200 | +1.4621261 | [+0.7234043, +2.2008480] | [+1.2694158, +1.6548365] | [+1.2443795, +1.5976592] | 9 |
| No counts | 1–200 | +1.3982066 | [+0.6589454, +2.1374677] | [+1.2278754, +1.5685378] | [+1.1810142, +1.5302342] | 9 |

### Four cumulative historical fits

Each round adds two historical segments per donor. The mean weights all three cumulative rates equally. Changes count revised wire predictions over 14,400 query positions. The final fit uses eight times the historical exposure of the paired Set fit. The [joint diagnostic](ORDER.md) checks early and late savings against all six registered controls for both fits, overall and with each destination omitted.

| Round | Bytes per donor | 25 bytes | 100 bytes | 200 bytes | Mean | Changes |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 256 | 5.6004071 | 5.6607789 | 5.5297572 | 5.5969811 | — |
| 2 | 512 | 5.5976857 | 5.6467899 | 5.5106865 | 5.5850540 | 12690 |
| 3 | 768 | 5.5916867 | 5.6483154 | 5.5150366 | 5.5850129 | 12669 |
| 4 | 1024 | 5.6015271 | 5.6560433 | 5.5291556 | 5.5955753 | 12661 |

## Individual seeds

Forward compares Full against Base. The last three columns give full-query savings in raw bits per byte. Seeds eight apart repeat a foreign training panel. Native states can differ.

| Seed | Panel | Charged opportunity % | Forward % | Set b/B | vs Local | vs Replay | vs Kernel |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | +0.0000000 | +0.0000000 | 5.5626543 | -0.2544352 | +0.0344608 | -0.2131940 |
| 2 | 2 | +0.0000000 | +0.0000000 | 5.5289545 | -0.2207354 | +0.0681606 | -0.1794941 |
| 3 | 3 | +0.0000000 | +0.0000000 | 5.5554458 | -0.2472268 | +0.0416693 | -0.2059855 |
| 4 | 4 | +0.0000000 | +0.0000000 | 5.4900350 | -0.1818159 | +0.1070801 | -0.1405747 |
| 5 | 5 | +0.0000000 | +0.0000000 | 5.5574628 | -0.2492438 | +0.0396523 | -0.2080025 |
| 6 | 6 | +0.0000000 | +0.0000000 | 5.5061175 | -0.1978984 | +0.0909976 | -0.1566571 |
| 7 | 7 | +0.0000000 | +0.0000000 | 5.6819597 | -0.3737406 | -0.0848446 | -0.3324994 |
| 8 | 8 | +0.0000000 | +0.0000000 | 5.5674920 | -0.2592730 | +0.0296231 | -0.2180317 |
| 9 | 1 | +0.0000000 | +0.0000000 | 5.5626543 | -0.2544352 | +0.0344608 | -0.2131940 |
| 10 | 2 | +0.0000000 | +0.0000000 | 5.5289545 | -0.2207354 | +0.0681606 | -0.1794941 |
| 11 | 3 | +0.0000000 | +0.0000000 | 5.5554458 | -0.2472268 | +0.0416693 | -0.2059855 |
| 12 | 4 | +0.0000000 | +0.0000000 | 5.4900350 | -0.1818159 | +0.1070801 | -0.1405747 |
| 13 | 5 | +0.0000000 | +0.0000000 | 5.5574628 | -0.2492438 | +0.0396523 | -0.2080025 |
| 14 | 6 | +0.0000000 | +0.0000000 | 5.5061175 | -0.1978984 | +0.0909976 | -0.1566571 |
| 15 | 7 | +0.0000000 | +0.0000000 | 5.6819597 | -0.3737406 | -0.0848446 | -0.3324994 |
| 16 | 8 | +0.0000000 | +0.0000000 | 5.5674920 | -0.2592730 | +0.0296231 | -0.2180317 |

### Destinations

The first two rates give Set and the cheapest complete Base trajectory per visit. Other columns give paired Set savings in raw bits per byte over the full query.

| Home | Set | Best Base | vs Local | vs Replay | vs Kernel | vs Exact | vs Shuffle | vs Additive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Speech | 7.4385400 | 6.0284547 | -0.2813946 | -0.0598539 | -0.1426314 | +0.1753990 | +1.0022846 | -0.0455694 |
| ECG | 4.4027903 | 3.3094074 | -0.3090502 | +0.1425345 | -0.1200561 | -0.0209842 | +0.5742693 | +0.0475448 |
| EEG | 4.8012821 | 3.9673230 | -0.1911181 | +0.3772354 | -0.0743387 | +0.0813724 | +0.6029822 | +0.2111180 |
| Weather | 4.4952981 | 4.0161815 | -0.3565561 | -0.1812475 | -0.2171730 | +0.1271067 | +0.8561716 | -0.1741061 |
| Microscopy | 4.2040414 | 1.6963411 | -0.4579194 | +0.1385209 | -0.3217269 | -0.5473245 | -0.0636219 | +0.1213961 |
| Astronomy | 5.1462882 | 4.5946934 | -0.3899898 | -0.2693422 | -0.1537637 | +0.1676322 | +1.3962897 | -0.1612479 |
| Seismogram | 8.5004155 | 7.1865789 | -0.6602119 | -0.3806680 | -0.4996323 | +0.1290974 | +2.4061513 | -0.2969782 |
| Satellite | 5.7363697 | 5.3134733 | +0.0255304 | +0.2495711 | -0.0565203 | +0.0537417 | +0.8605866 | -0.0497867 |
| Multilingual | 5.2813615 | 3.8072449 | +0.3882945 | +0.3508987 | -0.2754014 | -0.1438816 | +0.8371255 | -0.0903798 |

## Computation and restart

The [primary receipt](summary.json) records 1,618.667 CPU seconds and 503.841 seconds elapsed, with 0 reused seed receipts. It includes historical fitting, inherited forecasts, support, query, retention prices, restart and scoring. Independent replay, supplementary analyses and earlier donor state construction are separate. [Table timing](tables.json) covers public audit and analysis.

The sandbox used 44,369,664 neuron steps, including 132,864 for the seed 16 restart after support byte 81. The remaining 952 native forecasts and synchronized state agreed. The gate charges 5,504 program bits and 51,200 steps at 1/65,536 bit per step per visit. It waives additional model fitting, inference, support, storage and selection costs. Set and Local match the historical exposure and fitting budget by design. This screen cannot establish an equal-compute transfer result.

One transferable vector has 120 signed 16-bit coordinates. A recipient can keep up to 4,864 private examples across 152 width and position pairs, plus context, width evidence and temporary storage. Replay optimizes from initialization on six disclosed prefixes per fragment. Online carries moments and takes one step at each boundary. The work counts below include inherited controls and overlapping operations.

| Physical work | Count |
|---|---:|
| Native visits | 864 |
| Compared packets | 460,800 |
| External prices | 134,553,600 |
| Historical segments | 72 |
| Historical models | 144 |
| Historical adam steps | 1,728 |
| Historical objective width ticks | 30,670,848 |
| Historical reverse width ticks | 28,311,552 |
| Historical wire width ticks | 3,538,944 |
| Foreign and local policies | 1,224 |
| Additive projections | 81 |
| Query width ticks | 31,334,400 |
| Support width ticks | 2,073,600 |
| Intervention width ticks | 26,265,600 |
| Simple control width ticks | 1,843,200 |
| Scratch wire width ticks | 921,600 |
| Replay refits | 108 |
| Online refits | 108 |
| Replay adam steps | 1,296 |
| Online adam steps | 108 |
| Scratch objective width ticks | 20,127,744 |
| Scratch reverse width ticks | 20,127,744 |
| Retention width ticks | 20,643,840 |
| Envelope codes | 1,944,000 |
| Transfer bytes per fit | 240 |
| Private records | 4,864 |
| Drift projections | 1,224 |
| Drift recipient width ticks | 53,913,600 |
| Drift replay width ticks | 1,935,360 |
| Drift grid mix terms | 777,600 |
| Drift replay refits | 108 |
| Step projections | 1,521 |
| Step recipient width ticks | 34,099,200 |
| Step prefix adam steps | 540 |
| Step prefix objective width ticks | 10,838,016 |
| Step prefix rebuild width ticks | 3,096,576 |
| Feature projections | 1,305 |
| Feature recipient width ticks | 30,873,600 |
| Feature prefix adam steps | 972 |
| Feature prefix objective width ticks | 17,031,168 |
| Feature prefix rebuild width ticks | 3,096,576 |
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

[Order sensitivity](ORDER.md) · [Retention](RETENTION.md) · [Selection bounds](ENVELOPE.md) · [Registration](../SCREEN.md)
