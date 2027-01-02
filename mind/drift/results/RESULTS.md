# Does transferring uncertainty dynamics improve prediction?

**Missed the 2% threshold.** Adding Drift with free complete-query fallback saved **0.000000000%** of 963,058.949606 charged bits. Drift improved 0 of 144 visits by 0.000000 bits in total. The [registration](../SCREEN.md) fixes this decision. The opportunity assumes hindsight and waives additional costs. All component paths issue their probabilities before disclosure.

![The four acquisition rounds and final-window effects against individual controls](dynamics.png)

Pool cost 170,370.449606 raw query bits. The best complete baseline had 135,185.364284 bits and the expanded menu had 135,185.364284. The threshold required 133.758187 saved bits per visit on average. Drift minus baseline cost ranged from +16.805418 to +333.307959 bits, averaging +136.734340.

## Forward selection

Base chooses among 273 whole paths, Full adds Drift and Null adds its scrambled covariance control. Choose the cheapest 200-byte support with first-index ties and start a fresh state on the query. Restricted menus omit columns 0–5. Intervals are paired descriptive 95% Student intervals. The point estimate pools bits. Seed intervals count repeated historical panels. Panel intervals use eight panel means.

| Comparison | Charged % | Seed 95% | Panel 95% | Drop one home | Without weather |
|---|---:|---:|---:|---:|---:|
| Opportunity | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward full vs base | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward null vs base | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward full vs null | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |
| Forward restricted full vs restricted base | +0.0000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.0000000, +0.0000000] | +0.0000000 |

Support selected Drift in 0 visits and Scramble in 0 of the respective menus. In restricted menus the counts were 0 and 0. Full changed the selected forecast path in 0 visits versus Base. Among 40,896 query paths, 5,696 repeated an earlier forecast digest within the same visit.

## Historical training

The 27 policies start fresh on each 128-byte segment. Center has fixed central parameters. Grid predicts by mixing all 27 running forecasts. The fitted policy is evaluated on the same segment used for its parameter search. This comparison measures fit only. A tie at 50% counts as a prediction of one.

| Fit | Bits per byte | Correct bits % | Segments cheaper than Center |
|---|---:|---:|---:|
| Center | 5.3625640 | 73.9936 | 0 |
| Grid | 5.2918236 | 74.3300 | 33 |
| Fitted | 5.2674605 | 74.3503 | 61 |

### Dynamics learned on historical segments

| Log parameter | Minimum | Mean | Maximum | Negative | Zero | Positive |
|---|---:|---:|---:|---:|---:|---:|
| Initial variance | -4.00000 | -1.94309 | +0.27734 | 69 | 0 | 3 |
| Base noise | -12.96875 | -10.46821 | -5.80859 | 72 | 0 | 0 |
| Surprise response | -1.38672 | -0.09608 | +0.82422 | 37 | 1 | 34 |

## Adaptation on fresh queries

Each row uses the actual path throughout. The first three columns give cumulative raw bits per byte. Correct bit percentages use the same cumulative prefixes. All bits are scored, including the initial uninformative forecasts.

| Path | 25 bytes | 100 bytes | 200 bytes | Correct 25 % | Correct 100 % | Correct 200 % |
|---|---:|---:|---:|---:|---:|---:|
| Drift | 5.6828351 | 5.4131696 | 5.3776080 | 73.2917 | 74.0694 | 73.3646 |
| Local | 5.5905863 | 5.3439673 | 5.3131563 | 73.6667 | 74.4722 | 73.9583 |
| Replay | 5.6467912 | 5.3827232 | 5.3546306 | 73.5000 | 74.2917 | 73.8472 |
| Online | 5.6457813 | 5.4115691 | 5.3653102 | 73.5000 | 74.0972 | 73.4167 |
| Grid | 5.5286637 | 5.3003083 | 5.3085933 | 73.6111 | 74.5556 | 73.9375 |
| Center | 5.6467912 | 5.4194035 | 5.3825260 | 73.5000 | 73.9722 | 73.3264 |
| Scramble | 5.5938184 | 5.3886474 | 5.3773820 | 73.2778 | 73.9062 | 73.1085 |
| Constant | 5.6828375 | 5.4135919 | 5.3785227 | 73.2917 | 74.0764 | 73.3698 |
| Static | 5.6861609 | 5.4233553 | 5.3964642 | 73.2569 | 74.0156 | 73.4627 |
| Fixed | 5.5968085 | 5.5449003 | 5.6902425 | 73.4792 | 74.4583 | 73.3811 |
| Scalar | 5.5823375 | 5.3659493 | 5.3635952 | 73.7639 | 74.0434 | 73.3420 |
| Diagonal | 5.6000984 | 5.3773600 | 5.3702457 | 73.6319 | 73.9566 | 73.3003 |
| Point | 5.6993661 | 5.4861864 | 5.4415998 | 73.1806 | 74.0590 | 73.3108 |
| Error | 5.5967225 | 5.5455067 | 5.6911415 | 73.4583 | 74.4497 | 73.3733 |
| Isotropic | 5.6850553 | 5.4186260 | 5.3865201 | 73.2986 | 74.0573 | 73.4019 |
| Reverse | 5.6828414 | 5.4139837 | 5.3793898 | 73.2917 | 74.0764 | 73.3767 |

### Paired savings over individual controls

Positive means Drift saved bits per byte. The first three windows are disjoint. The full 200-byte row overlaps them. Intervals use paired differences grouped by nine destinations and by eight historical panels. The omission range removes one destination from scoring at a time. Shared histories, multiple comparisons and repeated queries preclude independent confirmation.

| Control | Bytes | Saving | Home 95% | Panel 95% | Omit one | Wins / 9 |
|---|---|---:|---:|---:|---:|---:|
| Step | 1–25 | +0.2828436 | [+0.0081791, +0.5575082] | [+0.2645614, +0.3011259] | [+0.2234030, +0.3538493] | 7 |
| Step | 26–100 | +0.2678740 | [+0.0719835, +0.4637645] | [+0.2510055, +0.2847424] | [+0.2266296, +0.3112562] | 7 |
| Step | 101–200 | +0.2579501 | [+0.1038076, +0.4120927] | [+0.2404638, +0.2754365] | [+0.2343017, +0.3072925] | 8 |
| Step | 1–200 | +0.2647833 | [+0.1493040, +0.3802625] | [+0.2509768, +0.2785897] | [+0.2366403, +0.2906374] | 9 |
| Local step | 1–25 | +0.1133935 | [-0.1170057, +0.3437926] | [+0.0946969, +0.1320900] | [+0.0511226, +0.1803003] | 6 |
| Local step | 26–100 | +0.1791903 | [-0.0653279, +0.4237085] | [+0.1727862, +0.1855944] | [+0.1297708, +0.2364922] | 6 |
| Local step | 101–200 | +0.1814180 | [+0.0125716, +0.3502644] | [+0.1779382, +0.1848979] | [+0.1499300, +0.2317660] | 7 |
| Local step | 1–200 | +0.1720796 | [+0.0056119, +0.3385472] | [+0.1698839, +0.1742752] | [+0.1401482, +0.2256586] | 8 |
| Replay feature | 1–25 | +0.4966247 | [+0.0973401, +0.8959093] | [+0.4779281, +0.5153213] | [+0.4290619, +0.6072935] | 7 |
| Replay feature | 26–100 | +0.0544366 | [-0.1742261, +0.2830994] | [+0.0480325, +0.0608408] | [+0.0081693, +0.1050489] | 4 |
| Replay feature | 101–200 | +0.0820248 | [-0.0921913, +0.2562409] | [+0.0785449, +0.0855046] | [+0.0334893, +0.1227677] | 7 |
| Replay feature | 1–200 | +0.1235042 | [-0.0458669, +0.2928754] | [+0.1213086, +0.1256998] | [+0.0771585, +0.1706598] | 7 |
| Ridge | 1–25 | -0.0380351 | [-0.1755634, +0.0994933] | [-0.0849358, +0.0088657] | [-0.0824670, -0.0095381] | 3 |
| Ridge | 26–100 | -0.0415893 | [-0.2321616, +0.1489829] | [-0.0643429, -0.0188357] | [-0.0984965, -0.0051454] | 3 |
| Ridge | 101–200 | +0.0494140 | [-0.1211654, +0.2199933] | [+0.0329977, +0.0658303] | [+0.0075353, +0.0984659] | 5 |
| Ridge | 1–200 | +0.0043566 | [-0.1324448, +0.1411580] | [-0.0070020, +0.0157152] | [-0.0411449, +0.0303589] | 4 |
| Local | 1–25 | -0.0922488 | [-0.2430095, +0.0585118] | [-0.1109454, -0.0735523] | [-0.1311652, -0.0571823] | 2 |
| Local | 26–100 | -0.0615201 | [-0.1677064, +0.0446662] | [-0.0679242, -0.0551159] | [-0.0788696, -0.0208507] | 4 |
| Local | 101–200 | -0.0597011 | [-0.1286374, +0.0092353] | [-0.0631809, -0.0562212] | [-0.0749254, -0.0379845] | 2 |
| Local | 1–200 | -0.0644517 | [-0.1256673, -0.0032361] | [-0.0666473, -0.0622561] | [-0.0770919, -0.0499403] | 2 |
| Replay | 1–25 | -0.0360439 | [-0.1826771, +0.1105893] | [-0.0547405, -0.0173473] | [-0.0628182, -0.0059087] | 4 |
| Replay | 26–100 | -0.0285804 | [-0.0883071, +0.0311463] | [-0.0349846, -0.0221763] | [-0.0472826, -0.0145738] | 3 |
| Replay | 101–200 | -0.0155084 | [-0.0754271, +0.0444103] | [-0.0189883, -0.0120286] | [-0.0275776, +0.0031114] | 5 |
| Replay | 1–200 | -0.0229774 | [-0.0596594, +0.0137047] | [-0.0251730, -0.0207817] | [-0.0322584, -0.0149632] | 3 |
| Online | 1–25 | -0.0370538 | [-0.1831435, +0.1090360] | [-0.0557504, -0.0183572] | [-0.0630967, -0.0070205] | 4 |
| Online | 26–100 | +0.0102173 | [-0.0561510, +0.0765856] | [+0.0038132, +0.0166215] | [-0.0107742, +0.0243024] | 5 |
| Online | 101–200 | -0.0229950 | [-0.0749237, +0.0289338] | [-0.0264748, -0.0195151] | [-0.0355857, -0.0078718] | 5 |
| Online | 1–200 | -0.0122977 | [-0.0690014, +0.0444060] | [-0.0144933, -0.0101021] | [-0.0262030, +0.0027846] | 4 |
| Grid | 1–25 | -0.1541715 | [-0.2460912, -0.0622518] | [-0.1728680, -0.1354749] | [-0.1723924, -0.1330135] | 0 |
| Grid | 26–100 | -0.0990912 | [-0.2188950, +0.0207126] | [-0.1054953, -0.0926870] | [-0.1231334, -0.0643350] | 3 |
| Grid | 101–200 | -0.0251681 | [-0.0923241, +0.0419879] | [-0.0286479, -0.0216882] | [-0.0385091, -0.0058566] | 5 |
| Grid | 1–200 | -0.0690147 | [-0.1429686, +0.0049392] | [-0.0712103, -0.0668191] | [-0.0819567, -0.0536495] | 3 |
| Center | 1–25 | -0.0360439 | [-0.1826771, +0.1105893] | [-0.0547405, -0.0173473] | [-0.0628182, -0.0059087] | 4 |
| Center | 26–100 | +0.0203266 | [-0.0412073, +0.0818605] | [+0.0139224, +0.0267307] | [-0.0002772, +0.0327677] | 6 |
| Center | 101–200 | +0.0036021 | [-0.0447638, +0.0519681] | [+0.0001223, +0.0070820] | [-0.0086986, +0.0137094] | 6 |
| Center | 1–200 | +0.0049181 | [-0.0488159, +0.0586520] | [+0.0027224, +0.0071137] | [-0.0070694, +0.0169146] | 5 |
| Scramble | 1–25 | -0.0890167 | [-0.1480963, -0.0299372] | [-0.0909425, -0.0870909] | [-0.1006071, -0.0732932] | 1 |
| Scramble | 26–100 | -0.0030240 | [-0.0640340, +0.0579861] | [-0.0169219, +0.0108740] | [-0.0182751, +0.0107481] | 5 |
| Scramble | 101–200 | +0.0240701 | [-0.0202779, +0.0684181] | [+0.0160756, +0.0320647] | [+0.0106824, +0.0324735] | 5 |
| Scramble | 1–200 | -0.0002260 | [-0.0426921, +0.0422401] | [-0.0096631, +0.0092111] | [-0.0111921, +0.0089506] | 5 |
| Constant | 1–25 | +0.0000023 | [-0.0001001, +0.0001048] | [-0.0000176, +0.0000223] | [-0.0000379, +0.0000180] | 4 |
| Constant | 26–100 | +0.0005623 | [+0.0000862, +0.0010384] | [+0.0001400, +0.0009846] | [+0.0004285, +0.0006372] | 8 |
| Constant | 101–200 | +0.0014072 | [-0.0011647, +0.0039792] | [+0.0005942, +0.0022203] | [+0.0002992, +0.0016054] | 8 |
| Constant | 1–200 | +0.0009148 | [-0.0004887, +0.0023182] | [+0.0003525, +0.0014770] | [+0.0003125, +0.0010293] | 8 |
| Static | 1–25 | +0.0033258 | [+0.0006164, +0.0060351] | [+0.0024963, +0.0041552] | [+0.0026328, +0.0037321] | 9 |
| Static | 26–100 | +0.0124724 | [-0.0095831, +0.0345279] | [+0.0099055, +0.0150393] | [+0.0066823, +0.0195735] | 7 |
| Static | 101–200 | +0.0275268 | [-0.0579156, +0.1129691] | [+0.0210556, +0.0339980] | [-0.0069327, +0.0447474] | 7 |
| Static | 1–200 | +0.0188563 | [-0.0304707, +0.0681833] | [+0.0145633, +0.0231493] | [-0.0005474, +0.0300747] | 8 |
| Fixed | 1–25 | -0.0860266 | [-0.1581604, -0.0138928] | [-0.0906419, -0.0814113] | [-0.1055887, -0.0655870] | 1 |
| Fixed | 26–100 | +0.2043166 | [-0.0945429, +0.5031760] | [+0.1608899, +0.2477432] | [+0.1162506, +0.2714397] | 6 |
| Fixed | 101–200 | +0.4935384 | [+0.2323950, +0.7546817] | [+0.4281067, +0.5589700] | [+0.4193383, +0.5344012] | 9 |
| Fixed | 1–200 | +0.3126346 | [+0.0770001, +0.5482690] | [+0.2630913, +0.3621779] | [+0.2400646, +0.3507046] | 9 |
| Scalar | 1–25 | -0.1004976 | [-0.1478328, -0.0531624] | [-0.1008171, -0.1001781] | [-0.1105873, -0.0872353] | 0 |
| Scalar | 26–100 | -0.0294611 | [-0.0959216, +0.0369994] | [-0.0351297, -0.0237925] | [-0.0470593, -0.0133739] | 4 |
| Scalar | 101–200 | +0.0191947 | [-0.0212079, +0.0595973] | [+0.0131461, +0.0252434] | [+0.0084326, +0.0277262] | 6 |
| Scalar | 1–200 | -0.0140127 | [-0.0524129, +0.0243874] | [-0.0191537, -0.0088718] | [-0.0216310, -0.0058849] | 4 |
| Diagonal | 1–25 | -0.0827367 | [-0.1239179, -0.0415556] | [-0.0840464, -0.0814271] | [-0.0909349, -0.0700318] | 0 |
| Diagonal | 26–100 | -0.0201671 | [-0.0821021, +0.0417679] | [-0.0257717, -0.0145626] | [-0.0372230, -0.0034299] | 5 |
| Diagonal | 101–200 | +0.0210851 | [-0.0160951, +0.0582653] | [+0.0155370, +0.0266332] | [+0.0104203, +0.0270351] | 5 |
| Diagonal | 1–200 | -0.0073622 | [-0.0423359, +0.0276114] | [-0.0123692, -0.0023552] | [-0.0144794, +0.0005107] | 5 |
| Point | 1–25 | +0.0165310 | [-0.1759257, +0.2089876] | [-0.0280795, +0.0611414] | [-0.0365310, +0.0528784] | 4 |
| Point | 26–100 | +0.0918455 | [+0.0080521, +0.1756389] | [+0.0712692, +0.1124218] | [+0.0598898, +0.1024498] | 9 |
| Point | 101–200 | +0.0549667 | [-0.0178446, +0.1277781] | [+0.0432719, +0.0666616] | [+0.0284799, +0.0653840] | 5 |
| Point | 1–200 | +0.0639918 | [-0.0021766, +0.1301602] | [+0.0452671, +0.0827166] | [+0.0424115, +0.0745875] | 6 |
| Error | 1–25 | -0.0861127 | [-0.1585788, -0.0136465] | [-0.0908488, -0.0813766] | [-0.1058129, -0.0655670] | 1 |
| Error | 26–100 | +0.2051538 | [-0.0941638, +0.5044714] | [+0.1619166, +0.2483910] | [+0.1169508, +0.2723581] | 6 |
| Error | 101–200 | +0.4947299 | [+0.2331425, +0.7563172] | [+0.4295951, +0.5598646] | [+0.4203980, +0.5356946] | 9 |
| Error | 1–200 | +0.3135335 | [+0.0774509, +0.5496162] | [+0.2641950, +0.3628721] | [+0.2408290, +0.3516337] | 9 |
| Isotropic | 1–25 | +0.0022201 | [+0.0002699, +0.0041704] | [+0.0015499, +0.0028903] | [+0.0014712, +0.0024797] | 9 |
| Isotropic | 26–100 | +0.0065352 | [-0.0044686, +0.0175391] | [+0.0052959, +0.0077746] | [+0.0036734, +0.0099030] | 6 |
| Isotropic | 101–200 | +0.0123678 | [-0.0215228, +0.0462584] | [+0.0102979, +0.0144377] | [-0.0019063, +0.0162062] | 4 |
| Isotropic | 1–200 | +0.0089121 | [-0.0107414, +0.0285657] | [+0.0073411, +0.0104832] | [+0.0007000, +0.0111758] | 6 |
| Reverse | 1–25 | +0.0000063 | [-0.0001897, +0.0002022] | [-0.0000346, +0.0000471] | [-0.0000711, +0.0000359] | 4 |
| Reverse | 26–100 | +0.0010834 | [+0.0001724, +0.0019945] | [+0.0002792, +0.0018877] | [+0.0008326, +0.0012263] | 8 |
| Reverse | 101–200 | +0.0027495 | [-0.0022544, +0.0077534] | [+0.0011768, +0.0043222] | [+0.0005938, +0.0031373] | 8 |
| Reverse | 1–200 | +0.0017818 | [-0.0009399, +0.0045035] | [+0.0006984, +0.0028653] | [+0.0006136, +0.0020039] | 9 |

### Individual seeds

The last three columns give full-query savings in raw bits per byte. Seeds eight apart have identical foreign training panels. Native state can still differ.

| Seed | Panel | Charged opportunity % | Forward % | Drift b/B | vs Local | vs Replay | vs Grid |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | +0.0000000 | +0.0000000 | 5.3766784 | -0.0635222 | -0.0220478 | -0.0680852 |
| 2 | 2 | +0.0000000 | +0.0000000 | 5.3824042 | -0.0692479 | -0.0277736 | -0.0738109 |
| 3 | 3 | +0.0000000 | +0.0000000 | 5.3775220 | -0.0643658 | -0.0228914 | -0.0689287 |
| 4 | 4 | +0.0000000 | +0.0000000 | 5.3804005 | -0.0672442 | -0.0257699 | -0.0718072 |
| 5 | 5 | +0.0000000 | +0.0000000 | 5.3741695 | -0.0610132 | -0.0195389 | -0.0655762 |
| 6 | 6 | +0.0000000 | +0.0000000 | 5.3770755 | -0.0639192 | -0.0224449 | -0.0684822 |
| 7 | 7 | +0.0000000 | +0.0000000 | 5.3755602 | -0.0624039 | -0.0209296 | -0.0669669 |
| 8 | 8 | +0.0000000 | +0.0000000 | 5.3770534 | -0.0638971 | -0.0224228 | -0.0684601 |
| 9 | 1 | +0.0000000 | +0.0000000 | 5.3766784 | -0.0635222 | -0.0220478 | -0.0680852 |
| 10 | 2 | +0.0000000 | +0.0000000 | 5.3824042 | -0.0692479 | -0.0277736 | -0.0738109 |
| 11 | 3 | +0.0000000 | +0.0000000 | 5.3775220 | -0.0643658 | -0.0228914 | -0.0689287 |
| 12 | 4 | +0.0000000 | +0.0000000 | 5.3804005 | -0.0672442 | -0.0257699 | -0.0718072 |
| 13 | 5 | +0.0000000 | +0.0000000 | 5.3741695 | -0.0610132 | -0.0195389 | -0.0655762 |
| 14 | 6 | +0.0000000 | +0.0000000 | 5.3770755 | -0.0639192 | -0.0224449 | -0.0684822 |
| 15 | 7 | +0.0000000 | +0.0000000 | 5.3755602 | -0.0624039 | -0.0209296 | -0.0669669 |
| 16 | 8 | +0.0000000 | +0.0000000 | 5.3770534 | -0.0638971 | -0.0224228 | -0.0684601 |

### Destinations

The first two columns report the standalone query rates. Remaining columns give paired savings by Drift in raw bits per byte over the full query.

| Home | Drift | Best per visit | vs Local | vs Replay | vs Grid | vs Constant | vs Error | vs Scramble |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Speech | 7.2001525 | 6.2970262 | -0.1805428 | -0.0391834 | -0.1895601 | +0.0000634 | +0.5200307 | +0.0875031 |
| ECG | 3.9972083 | 3.3609853 | +0.0036791 | +0.0512706 | +0.0252707 | +0.0001819 | +0.1081125 | +0.0420715 |
| EEG | 4.5285926 | 3.9927919 | -0.0245590 | -0.0433254 | -0.0467688 | +0.0008559 | +0.1180600 | -0.0674249 |
| Weather | 4.4256448 | 4.1753157 | -0.0179114 | -0.0210503 | -0.0117386 | +0.0004803 | +0.1447788 | -0.0464059 |
| Microscopy | 3.4725500 | 1.8394394 | -0.0949614 | -0.0870910 | -0.0662190 | +0.0002664 | +0.0107102 | +0.0249303 |
| Astronomy | 4.8831489 | 4.7788589 | -0.0091422 | +0.0283538 | +0.0345219 | -0.0000014 | +0.5554955 | +0.0383756 |
| Seismogram | 8.1258891 | 7.3459696 | -0.1704582 | -0.0750467 | -0.1882108 | +0.0001683 | +0.8951700 | +0.0156003 |
| Satellite | 6.0649571 | 5.5331165 | -0.1228389 | -0.0439078 | -0.1919364 | +0.0057327 | +0.0087318 | -0.0230454 |
| Multilingual | 5.7003284 | 4.9219229 | +0.0366698 | +0.0231841 | +0.0135090 | +0.0004854 | +0.4607122 | -0.0736386 |

## Computation and restart

The [primary receipt](summary.json) includes all fitting, inherited controls, support, query, retention prices, restart and scoring. It records 1,272.602 CPU seconds and 399.613 elapsed seconds. It reused 0 seed receipts. Supplementary analyses, independent replay and the original donor training are separate.

The sandbox used 44,369,664 neuron steps. Of these, 132,864 verified restart for seed 16 after support byte 81. All 952 subsequent predictions and the synchronized state agreed. The registered gate charges 5,504 program bits and 51,200 steps at 1/65,536 bit per step per visit. The multipath worker declares 14,752 program bits. Extra fitting, support, inference, storage and selection are free for the opportunity decision. The native schedules match. Local and Drift have identical historical data volume and grid work. Grid, Online and Replay incur different inference and fitting costs.

One policy transmits six bytes. A deployed filter uses 6,536 binary64 state entries (52,288 bytes) plus input context, mixture evidence, parameters and temporary storage. The scratch grid uses 27 banks. Replay reuses their prefix losses but rebuilds its own private state. Online initializes once, then only the noise parameters change. Counts include the inherited paths. Some rows overlap.

| Physical work | Count |
|---|---:|
| Native visits | 864 |
| Compared packets | 460,800 |
| External prices | 127,641,600 |
| Historical segments | 72 |
| Historical grid paths | 1,944 |
| Historical width ticks | 33,030,144 |
| Historical grid mix terms | 1,990,656 |
| Foreign and local policies | 1,224 |
| Query width ticks | 31,334,400 |
| Support width ticks | 2,073,600 |
| Intervention width ticks | 37,555,200 |
| Private grid width ticks | 12,441,600 |
| Grid mix terms | 777,600 |
| Online width ticks | 460,800 |
| Replay refits | 108 |
| Replay width ticks | 1,935,360 |
| Retention width ticks | 20,643,840 |
| Envelope codes | 1,944,000 |
| Transfer bytes per fit | 6 |
| Private state scalars | 6,536 |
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

[Order sensitivity](ORDER.md) · [Retention](RETENTION.md) · [Selection bounds](ENVELOPE.md) · [Single-update probes](IMPULSE.md) · [Reproduction](../REPRODUCE.md)
