# Do transferred precisions help predict new words while preserving returns?

Ridge **missed the registered event test**. First appearances must cost less than under both Isotropic and Diagonal. Return costs must be no higher than under either Online or Local. Every comparison must hold overall and after byte 25, including each single-home omission. The [replay](../REPLAY.md) reuses previously scored data. It cannot qualify a learner.

Select the width with the lowest Ridge loss over the preceding 200 support bytes for each home and historical panel. Ties favor smaller widths. Compare every rule at that width after a reset on the query. A complete word is new if it has never previously appeared as a complete word in this query. Only the judge uses these labels after prediction. The [primary comparison](RESULTS.md) mixes widths and scores all bits.

Positive values give raw bits saved by Ridge per byte. Assign a word to the window containing its last bit. Divide each event's savings by all complete word bytes in that window, including fractional bytes. The two contributions add up to the complete word savings. Homes and panels receive equal weight. The descriptive 95% t intervals use eight paired historical panels sharing the same nine queries. They do not measure uncertainty on unseen domains.

| Window | Event | Control | Savings | Panel 95% | Drop one home | Passed |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall | First appearances | Isotropic | +0.017277 | [+0.004647, +0.029907] | [+0.005082, +0.032164] | yes |
| Overall | First appearances | Diagonal | +0.033641 | [+0.026872, +0.040409] | [+0.011919, +0.049880] | yes |
| Overall | Returns | Online | -0.022216 | [-0.030623, -0.013808] | [-0.029774, -0.010951] | no |
| Overall | Returns | Local | -0.024473 | [-0.034514, -0.014433] | [-0.033001, -0.005770] | no |
| After byte 25 | First appearances | Isotropic | +0.021132 | [+0.006979, +0.035286] | [+0.006194, +0.036277] | yes |
| After byte 25 | First appearances | Diagonal | +0.010795 | [+0.005530, +0.016060] | [-0.004767, +0.027598] | no |
| After byte 25 | Returns | Online | -0.036191 | [-0.044600, -0.027782] | [-0.043523, -0.022707] | no |
| After byte 25 | Returns | Local | -0.021947 | [-0.031310, -0.012584] | [-0.029016, -0.005548] | no |

## Coverage at the chosen width

Widths follow panel order. Totals include repeated observations when panels select the same width. Early covers words ending by byte 25.

| Home | Widths | Early first | Early return | Later first | Later return | Tail bits |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 16, 16, 16, 16, 16, 16, 16, 16 | 96 | 0 | 672 | 32 | 0 |
| ECG | 16, 16, 16, 16, 16, 16, 16, 16 | 72 | 24 | 368 | 336 | 0 |
| EEG | 16, 16, 16, 16, 16, 16, 16, 16 | 96 | 0 | 504 | 200 | 0 |
| Weather | 16, 16, 16, 16, 16, 16, 16, 16 | 72 | 24 | 312 | 392 | 0 |
| Microscopy | 8, 8, 8, 8, 8, 8, 8, 8 | 64 | 136 | 104 | 1296 | 0 |
| Astronomy | 8, 8, 8, 8, 8, 8, 8, 8 | 128 | 72 | 120 | 1280 | 0 |
| Seismogram | 16, 4, 4, 4, 4, 16, 16, 4 | 106 | 180 | 268 | 1746 | 0 |
| Satellite | 8, 8, 8, 8, 8, 8, 8, 8 | 136 | 64 | 432 | 968 | 0 |
| Multilingual | 8, 8, 8, 8, 8, 8, 8, 8 | 96 | 104 | 112 | 1288 | 0 |
| All |  | 866 | 604 | 2892 | 7538 | 0 |

## Overall

| Control | Event | Savings | Panel 95% | Drop one home |
| --- | --- | ---: | ---: | ---: |
| Isotropic | First appearances | +0.017277 | [+0.004647, +0.029907] | [+0.005082, +0.032164] |
| Isotropic | Returns | +0.034788 | [+0.029134, +0.040443] | [+0.026529, +0.041902] |
| Isotropic | All words | +0.052065 | [+0.035895, +0.068235] | [+0.040619, +0.068632] |
| Online | First appearances | -0.041011 | [-0.055216, -0.026806] | [-0.053237, -0.004384] |
| Online | Returns | -0.022216 | [-0.030623, -0.013808] | [-0.029774, -0.010951] |
| Online | All words | -0.063227 | [-0.084394, -0.042060] | [-0.079281, -0.021581] |
| Local | First appearances | +0.038025 | [+0.029537, +0.046512] | [-0.007848, +0.052560] |
| Local | Returns | -0.024473 | [-0.034514, -0.014433] | [-0.033001, -0.005770] |
| Local | All words | +0.013551 | [+0.001996, +0.025107] | [-0.039186, +0.040950] |
| Uniform | First appearances | -0.055848 | [-0.065257, -0.046438] | [-0.068304, -0.026398] |
| Uniform | Returns | -0.017251 | [-0.025563, -0.008940] | [-0.025529, -0.003478] |
| Uniform | All words | -0.073099 | [-0.088600, -0.057598] | [-0.090824, -0.038247] |
| Displaced | First appearances | +0.039033 | [+0.031934, +0.046131] | [+0.023551, +0.049467] |
| Displaced | Returns | +0.123068 | [+0.112574, +0.133562] | [+0.057741, +0.144609] |
| Displaced | All words | +0.162101 | [+0.150490, +0.173712] | [+0.099727, +0.186133] |
| Diagonal | First appearances | +0.033641 | [+0.026872, +0.040409] | [+0.011919, +0.049880] |
| Diagonal | Returns | +0.111386 | [+0.104472, +0.118300] | [+0.088865, +0.125645] |
| Diagonal | All words | +0.145026 | [+0.134325, +0.155728] | [+0.111996, +0.175525] |
| No prefix | First appearances | +0.151064 | [+0.136121, +0.166006] | [+0.042961, +0.190875] |
| No prefix | Returns | +0.305285 | [+0.290243, +0.320328] | [+0.247516, +0.340528] |
| No prefix | All words | +0.456349 | [+0.437513, +0.475185] | [+0.348990, +0.509800] |
| No past | First appearances | +0.077843 | [+0.063472, +0.092214] | [+0.051821, +0.091673] |
| No past | Returns | +0.229658 | [+0.218003, +0.241314] | [+0.108325, +0.267726] |
| No past | All words | +0.307501 | [+0.293351, +0.321652] | [+0.183663, +0.359400] |
| No products | First appearances | -0.033879 | [-0.038558, -0.029200] | [-0.039532, -0.023803] |
| No products | Returns | +0.058993 | [+0.056423, +0.061562] | [+0.044790, +0.069912] |
| No products | All words | +0.025114 | [+0.019255, +0.030972] | [+0.009081, +0.044054] |
| Shared | First appearances | -0.032823 | [-0.047539, -0.018107] | [-0.050164, +0.007590] |
| Shared | Returns | -0.016080 | [-0.038828, +0.006667] | [-0.021316, -0.009105] |
| Shared | All words | -0.048903 | [-0.073236, -0.024571] | [-0.070917, -0.003833] |
| No second | First appearances | -0.011470 | [-0.018206, -0.004734] | [-0.017231, -0.005507] |
| No second | Returns | +0.001954 | [-0.004622, +0.008530] | [-0.008418, +0.009071] |
| No second | All words | -0.009516 | [-0.015991, -0.003041] | [-0.022521, -0.001367] |
| No shrinkage | First appearances | +0.170947 | [+0.145813, +0.196080] | [+0.157653, +0.184567] |
| No shrinkage | Returns | -0.030195 | [-0.036783, -0.023607] | [-0.039393, -0.020885] |
| No shrinkage | All words | +0.140752 | [+0.115991, +0.165513] | [+0.123491, +0.163681] |

### First appearances by home and panel

| Home | Isotropic | Diagonal |
| --- | ---: | ---: |
| Speech | +0.114835 | +0.055964 |
| ECG | -0.101819 | +0.067461 |
| EEG | -0.058350 | +0.076822 |
| Weather | +0.076966 | +0.207409 |
| Microscopy | +0.006761 | -0.020648 |
| Astronomy | +0.017137 | +0.056804 |
| Seismogram | +0.048065 | -0.032428 |
| Satellite | +0.011205 | -0.096272 |
| Multilingual | +0.040692 | -0.012348 |

| Panel | Isotropic | Diagonal |
| --- | ---: | ---: |
| 1 | +0.043403 | +0.030773 |
| 2 | -0.003708 | +0.036001 |
| 3 | +0.017586 | +0.050388 |
| 4 | +0.008891 | +0.034555 |
| 5 | +0.014116 | +0.035158 |
| 6 | +0.034171 | +0.031081 |
| 7 | +0.016902 | +0.022043 |
| 8 | +0.006855 | +0.029126 |

### Returns by home and panel

| Home | Online | Local |
| --- | ---: | ---: |
| Speech | -0.006299 | +0.030449 |
| ECG | -0.021357 | +0.043745 |
| EEG | -0.062362 | +0.022786 |
| Weather | +0.024850 | +0.009476 |
| Microscopy | -0.112333 | -0.174103 |
| Astronomy | -0.005762 | -0.028918 |
| Seismogram | -0.015384 | -0.041757 |
| Satellite | +0.038249 | +0.000830 |
| Multilingual | -0.039545 | -0.082770 |

| Panel | Online | Local |
| --- | ---: | ---: |
| 1 | -0.006991 | -0.006459 |
| 2 | -0.025844 | -0.029775 |
| 3 | -0.035995 | -0.039927 |
| 4 | -0.018906 | -0.022837 |
| 5 | -0.029333 | -0.033264 |
| 6 | -0.010696 | -0.010164 |
| 7 | -0.019348 | -0.018816 |
| 8 | -0.030614 | -0.034545 |

## Through byte 25

| Control | Event | Savings | Panel 95% | Drop one home |
| --- | --- | ---: | ---: | ---: |
| Isotropic | First appearances | -0.010754 | [-0.026666, +0.005158] | [-0.036871, +0.004316] |
| Isotropic | Returns | +0.075000 | [+0.054084, +0.095916] | [+0.059248, +0.087947] |
| Isotropic | All words | +0.064246 | [+0.044632, +0.083861] | [+0.038781, +0.088691] |
| Online | First appearances | +0.041636 | [+0.023630, +0.059642] | [+0.024792, +0.070769] |
| Online | Returns | +0.077171 | [+0.056189, +0.098153] | [+0.065188, +0.090613] |
| Online | All words | +0.118807 | [+0.095425, +0.142190] | [+0.098399, +0.157587] |
| Local | First appearances | -0.002489 | [-0.017184, +0.012205] | [-0.034084, +0.020955] |
| Local | Returns | -0.042014 | [-0.067102, -0.016926] | [-0.070382, -0.007160] |
| Local | All words | -0.044503 | [-0.065829, -0.023177] | [-0.091001, -0.004992] |
| Uniform | First appearances | -0.008709 | [-0.024758, +0.007340] | [-0.033699, +0.011340] |
| Uniform | Returns | +0.046633 | [+0.024814, +0.068453] | [+0.025820, +0.063074] |
| Uniform | All words | +0.037924 | [+0.016527, +0.059322] | [+0.013149, +0.062392] |
| Displaced | First appearances | +0.115064 | [+0.085640, +0.144487] | [+0.100389, +0.129023] |
| Displaced | Returns | +0.065441 | [+0.044533, +0.086350] | [+0.038341, +0.078399] |
| Displaced | All words | +0.180505 | [+0.145685, +0.215325] | [+0.154284, +0.203649] |
| Diagonal | First appearances | +0.198015 | [+0.174444, +0.221587] | [+0.130737, +0.234595] |
| Diagonal | Returns | +0.232647 | [+0.217669, +0.247624] | [+0.161113, +0.264684] |
| Diagonal | All words | +0.430662 | [+0.398842, +0.462482] | [+0.349608, +0.499279] |
| No prefix | First appearances | +0.189135 | [+0.158929, +0.219340] | [+0.103388, +0.227893] |
| No prefix | Returns | +0.237309 | [+0.200469, +0.274150] | [+0.181346, +0.266973] |
| No prefix | All words | +0.426444 | [+0.395852, +0.457036] | [+0.357260, +0.482569] |
| No past | First appearances | +0.153416 | [+0.128746, +0.178086] | [+0.133352, +0.176780] |
| No past | Returns | +0.057689 | [+0.026824, +0.088555] | [-0.016188, +0.089225] |
| No past | All words | +0.211105 | [+0.181235, +0.240975] | [+0.125483, +0.266005] |
| No products | First appearances | +0.051047 | [+0.038498, +0.063595] | [+0.029502, +0.063966] |
| No products | Returns | +0.007500 | [-0.007129, +0.022130] | [-0.003605, +0.020100] |
| No products | All words | +0.058547 | [+0.041064, +0.076030] | [+0.027934, +0.075691] |
| Shared | First appearances | -0.041588 | [-0.057943, -0.025233] | [-0.081022, +0.023648] |
| Shared | Returns | -0.042553 | [-0.076571, -0.008534] | [-0.050179, -0.028784] |
| Shared | All words | -0.084141 | [-0.118661, -0.049621] | [-0.123544, -0.024223] |
| No second | First appearances | +0.024468 | [+0.013904, +0.035032] | [+0.010942, +0.035731] |
| No second | Returns | -0.026526 | [-0.047909, -0.005143] | [-0.034517, -0.013664] |
| No second | All words | -0.002058 | [-0.016079, +0.011963] | [-0.010533, +0.009035] |
| No shrinkage | First appearances | +0.573384 | [+0.484126, +0.662643] | [+0.462234, +0.650287] |
| No shrinkage | Returns | -0.105145 | [-0.138824, -0.071466] | [-0.141408, -0.067288] |
| No shrinkage | All words | +0.468239 | [+0.366941, +0.569538] | [+0.343945, +0.566427] |

### First appearances by home and panel

| Home | Isotropic | Diagonal |
| --- | ---: | ---: |
| Speech | -0.074405 | +0.082920 |
| ECG | -0.114993 | +0.301507 |
| EEG | -0.131308 | +0.223193 |
| Weather | +0.198184 | +0.736241 |
| Microscopy | +0.036929 | -0.002558 |
| Astronomy | -0.051649 | +0.345007 |
| Seismogram | -0.032444 | -0.094623 |
| Satellite | +0.046834 | +0.095224 |
| Multilingual | +0.026070 | +0.095227 |

| Panel | Isotropic | Diagonal |
| --- | ---: | ---: |
| 1 | -0.019480 | +0.191870 |
| 2 | -0.012397 | +0.197493 |
| 3 | -0.011921 | +0.244750 |
| 4 | +0.011561 | +0.208562 |
| 5 | -0.039319 | +0.209407 |
| 6 | +0.016735 | +0.211408 |
| 7 | -0.002584 | +0.166628 |
| 8 | -0.028623 | +0.154005 |

### Returns by home and panel

| Home | Online | Local |
| --- | ---: | ---: |
| Speech | +0.000000 | +0.000000 |
| ECG | +0.173036 | +0.184928 |
| EEG | +0.000000 | +0.000000 |
| Weather | +0.073149 | -0.047872 |
| Microscopy | +0.109796 | -0.320847 |
| Astronomy | +0.105681 | -0.017207 |
| Seismogram | -0.030365 | -0.120561 |
| Satellite | +0.148778 | +0.064513 |
| Multilingual | +0.114466 | -0.121081 |

| Panel | Online | Local |
| --- | ---: | ---: |
| 1 | +0.129579 | +0.020416 |
| 2 | +0.070196 | -0.055003 |
| 3 | +0.046850 | -0.078348 |
| 4 | +0.056394 | -0.068805 |
| 5 | +0.086685 | -0.038513 |
| 6 | +0.065341 | -0.043822 |
| 7 | +0.080637 | -0.028527 |
| 8 | +0.081688 | -0.043510 |

## After byte 25

| Control | Event | Savings | Panel 95% | Drop one home |
| --- | --- | ---: | ---: | ---: |
| Isotropic | First appearances | +0.021132 | [+0.006979, +0.035286] | [+0.006194, +0.036277] |
| Isotropic | Returns | +0.029171 | [+0.023384, +0.034957] | [+0.021465, +0.035959] |
| Isotropic | All words | +0.050303 | [+0.034163, +0.066443] | [+0.036405, +0.068405] |
| Online | First appearances | -0.052420 | [-0.067811, -0.037030] | [-0.067028, -0.014788] |
| Online | Returns | -0.036191 | [-0.044600, -0.027782] | [-0.043523, -0.022707] |
| Online | All words | -0.088612 | [-0.109806, -0.067417] | [-0.106085, -0.046645] |
| Local | First appearances | +0.043774 | [+0.033398, +0.054150] | [-0.004018, +0.057636] |
| Local | Returns | -0.021947 | [-0.031310, -0.012584] | [-0.029016, -0.005548] |
| Local | All words | +0.021827 | [+0.010473, +0.033180] | [-0.033033, +0.047493] |
| Uniform | First appearances | -0.062319 | [-0.073168, -0.051470] | [-0.073071, -0.031401] |
| Uniform | Returns | -0.026163 | [-0.034297, -0.018030] | [-0.033430, -0.012744] |
| Uniform | All words | -0.088482 | [-0.103704, -0.073260] | [-0.105276, -0.052244] |
| Displaced | First appearances | +0.028375 | [+0.023432, +0.033318] | [+0.012033, +0.041335] |
| Displaced | Returns | +0.131247 | [+0.121034, +0.141459] | [+0.060452, +0.155053] |
| Displaced | All words | +0.159622 | [+0.149553, +0.169690] | [+0.092102, +0.186348] |
| Diagonal | First appearances | +0.010795 | [+0.005530, +0.016060] | [-0.004767, +0.027598] |
| Diagonal | Returns | +0.094153 | [+0.086873, +0.101432] | [+0.078645, +0.110140] |
| Diagonal | All words | +0.104948 | [+0.096406, +0.113491] | [+0.078326, +0.137738] |
| No prefix | First appearances | +0.145633 | [+0.130002, +0.161264] | [+0.034452, +0.187352] |
| No prefix | Returns | +0.314848 | [+0.302011, +0.327686] | [+0.256803, +0.351600] |
| No prefix | All words | +0.460481 | [+0.440744, +0.480218] | [+0.346136, +0.513532] |
| No past | First appearances | +0.067219 | [+0.053673, +0.080765] | [+0.040345, +0.082120] |
| No past | Returns | +0.253927 | [+0.244209, +0.263645] | [+0.125777, +0.292888] |
| No past | All words | +0.321146 | [+0.307908, +0.334385] | [+0.191833, +0.372619] |
| No products | First appearances | -0.045635 | [-0.050563, -0.040708] | [-0.053667, -0.035396] |
| No products | Returns | +0.066337 | [+0.064635, +0.068038] | [+0.049040, +0.078570] |
| No products | All words | +0.020701 | [+0.015443, +0.025960] | [+0.000925, +0.040926] |
| Shared | First appearances | -0.031728 | [-0.047172, -0.016284] | [-0.046070, +0.005287] |
| Shared | Returns | -0.012307 | [-0.033557, +0.008943] | [-0.017784, -0.006269] |
| Shared | All words | -0.044035 | [-0.067365, -0.020705] | [-0.063670, -0.000981] |
| No second | First appearances | -0.016536 | [-0.023278, -0.009795] | [-0.022622, -0.010439] |
| No second | Returns | +0.005967 | [+0.001158, +0.010777] | [-0.004752, +0.012255] |
| No second | All words | -0.010569 | [-0.016529, -0.004608] | [-0.024195, -0.001853] |
| No shrinkage | First appearances | +0.115010 | [+0.097014, +0.133006] | [+0.096433, +0.125019] |
| No shrinkage | Returns | -0.019641 | [-0.023002, -0.016281] | [-0.024992, -0.014429] |
| No shrinkage | All words | +0.095369 | [+0.078640, +0.112098] | [+0.078900, +0.107722] |

### First appearances by home and panel

| Home | Isotropic | Diagonal |
| --- | ---: | ---: |
| Speech | +0.140640 | +0.052288 |
| ECG | -0.100022 | +0.035546 |
| EEG | -0.048401 | +0.056863 |
| Weather | +0.060437 | +0.135296 |
| Microscopy | +0.002451 | -0.023232 |
| Astronomy | +0.026963 | +0.015632 |
| Seismogram | +0.059228 | -0.023889 |
| Satellite | +0.006115 | -0.123628 |
| Multilingual | +0.042781 | -0.027716 |

| Panel | Isotropic | Diagonal |
| --- | ---: | ---: |
| 1 | +0.052108 | +0.008308 |
| 2 | -0.002524 | +0.013475 |
| 3 | +0.021684 | +0.023497 |
| 4 | +0.008456 | +0.010357 |
| 5 | +0.021555 | +0.011000 |
| 6 | +0.036505 | +0.005995 |
| 7 | +0.019461 | +0.001928 |
| 8 | +0.011814 | +0.011803 |

### Returns by home and panel

| Home | Online | Local |
| --- | ---: | ---: |
| Speech | -0.007158 | +0.034601 |
| ECG | -0.047865 | +0.024493 |
| EEG | -0.070866 | +0.025894 |
| Weather | +0.018264 | +0.017297 |
| Microscopy | -0.144066 | -0.153140 |
| Astronomy | -0.021682 | -0.030591 |
| Seismogram | -0.013262 | -0.030514 |
| Satellite | +0.022459 | -0.008267 |
| Multilingual | -0.061546 | -0.077297 |

| Panel | Online | Local |
| --- | ---: | ---: |
| 1 | -0.026281 | -0.010280 |
| 2 | -0.039332 | -0.026142 |
| 3 | -0.047633 | -0.034443 |
| 4 | -0.029438 | -0.016248 |
| 5 | -0.045674 | -0.032484 |
| 6 | -0.021339 | -0.005338 |
| 7 | -0.033385 | -0.017384 |
| 8 | -0.046449 | -0.033258 |

## Unfinished words

Absolute bits per query average over 72 panel and home pairs, including empty tails. The last column includes both the complete words and any partial tail at the chosen width.

| Rule | Complete | Tail | Total |
| --- | ---: | ---: | ---: |
| Isotropic | 1051.341202 | 0.000000 | 1051.341202 |
| Online | 1028.282739 | 0.000000 | 1028.282739 |
| Local | 1043.638457 | 0.000000 | 1043.638457 |
| Uniform | 1026.308371 | 0.000000 | 1026.308371 |
| Ridge | 1040.928192 | 0.000000 | 1040.928192 |
| Displaced | 1073.348413 | 0.000000 | 1073.348413 |
| Diagonal | 1069.933482 | 0.000000 | 1069.933482 |
| No prefix | 1132.198028 | 0.000000 | 1132.198028 |
| No past | 1102.428412 | 0.000000 | 1102.428412 |
| No products | 1045.950903 | 0.000000 | 1045.950903 |
| Shared | 1031.147585 | 0.000000 | 1031.147585 |
| No second | 1039.024954 | 0.000000 | 1039.024954 |
| No shrinkage | 1069.078505 | 0.000000 | 1069.078505 |

## Checks and costs

Direct solves use the past design matrix at each position to check the recursive regressions. The first two numeric columns report the maximum absolute discrepancy in normalized predictions. The last four count posterior checks against exact likelihood products. Ridge query includes the eight paired fits and the final fit. Uniform includes both support and query.

| Home | Support drift | Query drift | Ridge query | Ridge support | Uniform inner | Uniform outer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 4.219e-15 | 3.664e-15 | 14,400 | 12,800 | 51,200 | 3,200 |
| ECG | 1.360e-14 | 7.994e-15 | 14,400 | 12,800 | 51,200 | 3,200 |
| EEG | 1.066e-14 | 9.659e-15 | 14,400 | 12,800 | 51,200 | 3,200 |
| Weather | 7.216e-15 | 8.146e-15 | 14,400 | 12,800 | 51,200 | 3,200 |
| Microscopy | 6.162e-15 | 9.215e-15 | 14,400 | 12,800 | 51,200 | 3,200 |
| Astronomy | 1.063e-14 | 1.943e-14 | 14,400 | 12,800 | 51,200 | 3,200 |
| Seismogram | 1.672e-15 | 1.610e-15 | 14,400 | 12,800 | 51,200 | 3,200 |
| Satellite | 1.665e-15 | 3.275e-15 | 14,400 | 12,800 | 51,200 | 3,200 |
| Multilingual | 5.385e-15 | 7.550e-15 | 14,400 | 12,800 | 51,200 | 3,200 |

The [replay with capacity analysis](diagnostic.json) used 257.141 CPU seconds in 101.015 elapsed seconds. [Evidence](diagnostic.npz) · [Limits](CAPACITY.md) · [Registration](../SCREEN.md)
