# Can earlier changes propose a value on its first appearance?

The union **met the positional structure criterion**. The rule requires positive excess coverage with the latest anchor and a positive advantage over the displaced anchor for the full query and after byte 25, overall and after dropping each home. An undefined comparison fails the requirement. The early window is descriptive.

The [protocol](../REACH.md) uses at most 128 earlier transitions. Apply each change by XOR or modular addition to the latest word or its predecessor. Remove known words and duplicates before disclosure. Score only first appearances of complete words, assigning them to query bytes by their last bit. Full combines both windows before division.

## Excess coverage in percentage points

Excess is hit rate minus the Neutral probability assigned to the proposed set among unseen words. Advantage subtracts displaced excess from latest excess. For every rate, average the available panels within each home, then give each contributing home equal weight. Brackets show descriptive 95% Student intervals across home means. The same queries recur across panels. These intervals do not measure generalization to new domains.

| Bytes | Set | Homes | Latest | 95% | Displaced | 95% | Advantage | 95% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | XOR | 9 | +8.17701 | [-4.04979, +20.40382] | +8.39171 | [+0.92003, +15.86340] | -0.21470 | [-9.92817, +9.49877] |
| Full | Addition | 9 | +18.85280 | [+1.91254, +35.79306] | +10.53541 | [+0.81893, +20.25189] | +8.31739 | [-2.94804, +19.58282] |
| Full | Union | 9 | +16.22190 | [-0.15627, +32.60006] | +11.18629 | [+1.29980, +21.07278] | +5.03560 | [-4.40695, +14.47815] |
| 1–25 | XOR | 9 | +1.32720 | [-9.27050, +11.92490] | +2.69586 | [-4.41028, +9.80200] | -1.36866 | [-6.94984, +4.21252] |
| 1–25 | Addition | 9 | +9.92745 | [-7.31000, +27.16491] | +6.85852 | [-4.33311, +18.05015] | +3.06894 | [-4.53506, +10.67293] |
| 1–25 | Union | 9 | +7.80680 | [-8.24541, +23.85901] | +5.95695 | [-4.61504, +16.52894] | +1.84985 | [-6.16544, +9.86514] |
| 26–200 | XOR | 9 | +9.65041 | [-3.99246, +23.29328] | +7.39011 | [-2.40309, +17.18332] | +2.26030 | [-11.78222, +16.30281] |
| 26–200 | Addition | 9 | +22.09373 | [+4.42710, +39.76036] | +10.38206 | [+1.33748, +19.42663] | +11.71167 | [-4.99406, +28.41740] |
| 26–200 | Union | 9 | +18.50242 | [+0.65181, +36.35304] | +10.50605 | [+0.66505, +20.34705] | +7.99637 | [-6.29180, +22.28455] |

## Coverage and concentration of identity loss

Rates use equal home and panel weights. Excess is in percentage points. Uniform uses a random subset of unseen words of the same size. Loss share is the fraction of actual Neutral identity bits at reachable first appearances. It gives no credit for predicting novelty or choosing among candidates. Pooled counts and bits sum all 72 panel visits, including repeated widths. The pooled loss share weights each bit equally.

| Bytes | Set | Anchor | Hit % | Neutral % | Uniform % | Excess (pp) | Loss share % | Firsts | Hits | Neutral expected | Uniform expected | Identity bits | Bits at hits | Pooled share % |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | XOR | Latest | 33.22722 | 25.05020 | 4.78922 | +8.17701 | 22.70143 | 4,256 | 1,304 | 964.3275 | 281.7930 | 35,308.7353 | 7,959.8177 | 22.54348 |
| Full | XOR | Displaced | 25.53189 | 17.14018 | 4.54933 | +8.39171 | 19.51044 | 4,256 | 1,064 | 677.9045 | 271.1890 | 35,308.7353 | 7,166.8755 | 20.29774 |
| Full | Addition | Latest | 39.93879 | 21.08599 | 5.12557 | +18.85280 | 31.78881 | 4,256 | 1,520 | 852.9264 | 302.6702 | 35,308.7353 | 9,653.6471 | 27.34068 |
| Full | Addition | Displaced | 25.40067 | 14.86526 | 4.87642 | +10.53541 | 21.36185 | 4,256 | 1,016 | 635.8176 | 291.9312 | 35,308.7353 | 6,678.4166 | 18.91435 |
| Full | Union | Latest | 47.82282 | 31.60093 | 8.03127 | +16.22190 | 38.73975 | 4,256 | 1,920 | 1,284.9186 | 475.1487 | 35,308.7353 | 12,715.1422 | 36.01132 |
| Full | Union | Displaced | 34.48996 | 23.30367 | 7.73459 | +11.18629 | 29.59939 | 4,256 | 1,456 | 985.2039 | 461.6224 | 35,308.7353 | 10,054.0972 | 28.47482 |
| 1–25 | XOR | Latest | 11.84544 | 10.51824 | 0.98686 | +1.32720 | 7.12564 | 952 | 120 | 108.4760 | 12.0005 | 8,106.7242 | 364.8673 | 4.50080 |
| 1–25 | XOR | Displaced | 8.73497 | 6.03911 | 0.85476 | +2.69586 | 5.89365 | 952 | 96 | 61.9211 | 10.5370 | 8,106.7242 | 389.4859 | 4.80448 |
| 1–25 | Addition | Latest | 17.98621 | 8.05876 | 1.13260 | +9.92745 | 14.32668 | 952 | 168 | 81.6294 | 13.7627 | 8,106.7242 | 701.0697 | 8.64800 |
| 1–25 | Addition | Displaced | 12.33125 | 5.47273 | 0.99319 | +6.85852 | 9.63900 | 952 | 120 | 55.1633 | 12.1007 | 8,106.7242 | 537.9458 | 6.63580 |
| 1–25 | Union | Latest | 21.20731 | 13.40051 | 1.82260 | +7.80680 | 16.61701 | 952 | 200 | 137.5581 | 22.3804 | 8,106.7242 | 865.0326 | 10.67056 |
| 1–25 | Union | Displaced | 14.31778 | 8.36083 | 1.59737 | +5.95695 | 11.29349 | 952 | 144 | 84.9637 | 19.7474 | 8,106.7242 | 676.6351 | 8.34659 |
| 26–200 | XOR | Latest | 41.65130 | 32.00089 | 6.13460 | +9.65041 | 28.89939 | 3,304 | 1,184 | 855.8515 | 269.7925 | 27,202.0112 | 7,594.9504 | 27.92055 |
| 26–200 | XOR | Displaced | 29.78798 | 22.39787 | 5.83515 | +7.39011 | 23.96340 | 3,304 | 968 | 615.9835 | 260.6520 | 27,202.0112 | 6,777.3895 | 24.91503 |
| 26–200 | Addition | Latest | 48.88096 | 26.78723 | 6.55675 | +22.09373 | 40.41637 | 3,304 | 1,352 | 771.2970 | 288.9075 | 27,202.0112 | 8,952.5774 | 32.91145 |
| 26–200 | Addition | Displaced | 29.05029 | 18.66824 | 6.25159 | +10.38206 | 26.18629 | 3,304 | 896 | 580.6543 | 279.8305 | 27,202.0112 | 6,140.4707 | 22.57359 |
| 26–200 | Union | Latest | 58.18483 | 39.68241 | 10.23150 | +18.50242 | 48.97047 | 3,304 | 1,720 | 1,147.3606 | 452.7683 | 27,202.0112 | 11,850.1096 | 43.56336 |
| 26–200 | Union | Displaced | 40.39705 | 29.89100 | 9.91644 | +10.50605 | 36.56381 | 3,304 | 1,312 | 900.2402 | 441.8751 | 27,202.0112 | 9,377.4621 | 34.47341 |

## Single-home exclusions in percentage points

Each row drops one home from scoring. The three entries for each set are latest excess, displaced excess and advantage, in that order.

| Bytes | Omit | XOR latest | XOR displaced | XOR advantage | Addition latest | Addition displaced | Addition advantage | Union latest | Union displaced | Union advantage |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | Speech | +8.16969 | +7.63407 | +0.53562 | +18.43092 | +10.43949 | +7.99144 | +15.16378 | +10.37714 | +4.78664 |
| Full | ECG | +6.35847 | +6.02981 | +0.32866 | +16.92921 | +8.64905 | +8.28017 | +14.12064 | +8.83648 | +5.28416 |
| Full | EEG | +6.93387 | +7.96202 | -1.02815 | +18.06105 | +10.12851 | +7.93254 | +15.33556 | +10.55687 | +4.77869 |
| Full | Weather | +8.18313 | +9.64149 | -1.45836 | +19.40891 | +11.73968 | +7.66923 | +16.18696 | +12.70027 | +3.48669 |
| Full | Microscopy | +4.65040 | +7.72382 | -3.07342 | +13.34499 | +7.50996 | +5.83504 | +11.17168 | +8.85123 | +2.32045 |
| Full | Astronomy | +9.67410 | +9.29432 | +0.37978 | +18.45556 | +12.23169 | +6.22388 | +17.54185 | +12.50195 | +5.03990 |
| Full | Seismogram | +8.36590 | +9.12402 | -0.75811 | +21.03410 | +11.99305 | +9.04104 | +17.65354 | +12.29148 | +5.36206 |
| Full | Satellite | +10.76680 | +8.27482 | +2.49198 | +21.38475 | +11.25913 | +10.12561 | +18.78548 | +11.56865 | +7.21682 |
| Full | Multilingual | +10.49076 | +9.84106 | +0.64970 | +22.62572 | +10.86814 | +11.75758 | +20.03757 | +12.99256 | +7.04501 |
| 1–25 | Speech | +1.64396 | +3.08498 | -1.44102 | +11.27309 | +7.75775 | +3.51534 | +8.96069 | +6.76654 | +2.19415 |
| 1–25 | ECG | +2.06705 | +3.30893 | -1.24188 | +9.33367 | +5.78637 | +3.54731 | +7.34037 | +4.96443 | +2.37593 |
| 1–25 | EEG | +2.00309 | +3.30657 | -1.30348 | +10.57321 | +8.04339 | +2.52982 | +8.52653 | +7.21993 | +1.30660 |
| 1–25 | Weather | +1.71242 | +3.10063 | -1.38821 | +11.30644 | +7.77710 | +3.52934 | +9.11774 | +6.82482 | +2.29292 |
| 1–25 | Microscopy | -3.14266 | -0.20871 | -2.93396 | +3.05574 | +2.35175 | +0.70400 | +1.58342 | +1.76898 | -0.18555 |
| 1–25 | Astronomy | +2.62793 | +2.62359 | +0.00434 | +10.12170 | +7.69239 | +2.42932 | +9.27994 | +6.15320 | +3.12673 |
| 1–25 | Seismogram | +1.96878 | +2.27222 | -0.30344 | +11.79142 | +7.56109 | +4.23033 | +9.66862 | +6.27157 | +3.39705 |
| 1–25 | Satellite | +1.11957 | +3.53183 | -2.41226 | +9.27681 | +7.02344 | +2.25337 | +6.11063 | +6.32915 | -0.21852 |
| 1–25 | Multilingual | +1.94468 | +3.24272 | -1.29804 | +12.61500 | +7.73339 | +4.88160 | +9.67326 | +7.31391 | +2.35935 |
| 26–200 | Speech | +9.63632 | +6.20659 | +3.42974 | +21.61057 | +10.03163 | +11.57894 | +17.20139 | +9.24427 | +7.95712 |
| 26–200 | ECG | +7.27955 | +4.10778 | +3.17177 | +20.04780 | +8.20178 | +11.84602 | +16.10674 | +7.63746 | +8.46928 |
| 26–200 | EEG | +8.12178 | +6.53866 | +1.58313 | +21.27502 | +9.60883 | +11.66618 | +17.45135 | +9.36072 | +8.09063 |
| 26–200 | Weather | +9.49228 | +8.55222 | +0.94006 | +22.50819 | +11.51811 | +10.99008 | +18.07626 | +11.93286 | +6.14340 |
| 26–200 | Microscopy | +6.42981 | +8.73160 | -2.30179 | +17.33856 | +8.76782 | +8.57074 | +13.90705 | +9.76490 | +4.14215 |
| 26–200 | Astronomy | +10.50685 | +8.49615 | +2.01070 | +19.96766 | +12.56266 | +7.40500 | +18.60111 | +12.31885 | +6.28226 |
| 26–200 | Seismogram | +9.72036 | +8.10003 | +1.62033 | +24.49526 | +11.88895 | +12.60631 | +19.87592 | +11.55791 | +8.31801 |
| 26–200 | Satellite | +12.73088 | +6.88515 | +5.84573 | +25.35714 | +11.10227 | +14.25487 | +21.85758 | +10.70177 | +11.15580 |
| 26–200 | Multilingual | +12.93587 | +8.89285 | +4.04302 | +26.24336 | +9.75646 | +16.48690 | +23.44440 | +12.03570 | +11.40871 |

## First appearances by home

Empty panels are excluded separately for coverage and identity shares. A home with no eligible panel is excluded from that mean. Dashes indicate an undefined estimate. Each count of empty panels is out of eight. Widths follow the historical panel order.

| Home | Widths | Bytes | Firsts | Empty for coverage | Empty for loss |
| --- | --- | --- | ---: | ---: | ---: |
| Speech | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 632 | 0 | 0 |
| Speech |  | 1–25 | 88 | 0 | 0 |
| Speech |  | 26–200 | 544 | 0 | 0 |
| ECG | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 496 | 0 | 0 |
| ECG |  | 1–25 | 88 | 0 | 0 |
| ECG |  | 26–200 | 408 | 0 | 0 |
| EEG | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 608 | 0 | 0 |
| EEG |  | 1–25 | 88 | 0 | 0 |
| EEG |  | 26–200 | 520 | 0 | 0 |
| Weather | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 400 | 0 | 0 |
| Weather |  | 1–25 | 88 | 0 | 0 |
| Weather |  | 26–200 | 312 | 0 | 0 |
| Microscopy | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 192 | 0 | 0 |
| Microscopy |  | 1–25 | 112 | 0 | 0 |
| Microscopy |  | 26–200 | 80 | 0 | 0 |
| Astronomy | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 216 | 0 | 0 |
| Astronomy |  | 1–25 | 120 | 0 | 0 |
| Astronomy |  | 26–200 | 96 | 0 | 0 |
| Seismogram | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 936 | 0 | 0 |
| Seismogram |  | 1–25 | 176 | 0 | 0 |
| Seismogram |  | 26–200 | 760 | 0 | 0 |
| Satellite | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 528 | 0 | 0 |
| Satellite |  | 1–25 | 72 | 0 | 0 |
| Satellite |  | 26–200 | 456 | 0 | 0 |
| Multilingual | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 248 | 0 | 0 |
| Multilingual |  | 1–25 | 120 | 0 | 0 |
| Multilingual |  | 26–200 | 128 | 0 | 0 |

The counts of hits sum across panels. Rates average over nonempty panels.

| Home | Bytes | Set | Anchor | Hits | Hit % | Neutral % | Uniform % | Excess (pp) | Loss share % |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | Full | XOR | Latest | 120 | 18.98734 | 10.75171 | 0.04396 | +8.23564 | 13.86469 |
| Speech | Full | XOR | Displaced | 136 | 21.51899 | 7.06611 | 0.04237 | +14.45288 | 16.32743 |
| Speech | Full | Addition | Latest | 200 | 31.64557 | 9.41774 | 0.04262 | +22.22783 | 24.18684 |
| Speech | Full | Addition | Displaced | 112 | 17.72152 | 6.41871 | 0.04098 | +11.30281 | 13.85308 |
| Speech | Full | Union | Latest | 248 | 39.24051 | 14.55370 | 0.07071 | +24.68681 | 30.38626 |
| Speech | Full | Union | Displaced | 176 | 27.84810 | 10.18858 | 0.06818 | +17.65952 | 21.16945 |
| Speech | 1–25 | XOR | Latest | 0 | 0.00000 | 1.20688 | 0.00486 | -1.20688 | 0.00000 |
| Speech | 1–25 | XOR | Displaced | 0 | 0.00000 | 0.41710 | 0.00388 | -0.41710 | 0.00000 |
| Speech | 1–25 | Addition | Latest | 0 | 0.00000 | 0.83765 | 0.00624 | -0.83765 | 0.00000 |
| Speech | 1–25 | Addition | Displaced | 0 | 0.00000 | 0.33534 | 0.00513 | -0.33534 | 0.00000 |
| Speech | 1–25 | Union | Latest | 0 | 0.00000 | 1.42432 | 0.00985 | -1.42432 | 0.00000 |
| Speech | 1–25 | Union | Displaced | 0 | 0.00000 | 0.51980 | 0.00791 | -0.51980 | 0.00000 |
| Speech | 26–200 | XOR | Latest | 120 | 22.05882 | 12.29572 | 0.05028 | +9.76310 | 17.35436 |
| Speech | 26–200 | XOR | Displaced | 136 | 25.00000 | 8.14169 | 0.04860 | +16.85831 | 20.43695 |
| Speech | 26–200 | Addition | Latest | 200 | 36.76471 | 10.80570 | 0.04851 | +25.95901 | 30.27453 |
| Speech | 26–200 | Addition | Displaced | 112 | 20.58824 | 7.40278 | 0.04678 | +13.18545 | 17.33983 |
| Speech | 26–200 | Union | Latest | 248 | 45.58824 | 16.67757 | 0.08055 | +28.91066 | 38.03431 |
| Speech | 26–200 | Union | Displaced | 176 | 32.35294 | 11.75265 | 0.07793 | +20.60029 | 26.49768 |
| ECG | Full | XOR | Latest | 216 | 43.54839 | 20.82299 | 0.02667 | +22.72540 | 31.08620 |
| ECG | Full | XOR | Displaced | 200 | 40.32258 | 13.03561 | 0.02527 | +27.28697 | 29.83929 |
| ECG | Full | Addition | Latest | 256 | 51.61290 | 17.37139 | 0.02108 | +34.24152 | 37.68436 |
| ECG | Full | Addition | Displaced | 184 | 37.09677 | 11.47045 | 0.01968 | +25.62632 | 28.07801 |
| ECG | Full | Union | Latest | 288 | 58.06452 | 25.03256 | 0.03726 | +33.03196 | 43.50133 |
| ECG | Full | Union | Displaced | 232 | 46.77419 | 16.78937 | 0.03519 | +29.98483 | 35.30110 |
| ECG | 1–25 | XOR | Latest | 0 | 0.00000 | 4.59161 | 0.00499 | -4.59161 | 0.00000 |
| ECG | 1–25 | XOR | Displaced | 0 | 0.00000 | 2.20866 | 0.00402 | -2.20866 | 0.00000 |
| ECG | 1–25 | Addition | Latest | 16 | 18.18182 | 3.50412 | 0.00527 | +14.67770 | 13.68769 |
| ECG | 1–25 | Addition | Displaced | 16 | 18.18182 | 2.74608 | 0.00416 | +15.43574 | 13.44632 |
| ECG | 1–25 | Union | Latest | 16 | 18.18182 | 6.64356 | 0.00902 | +11.53826 | 13.68769 |
| ECG | 1–25 | Union | Displaced | 16 | 18.18182 | 4.28475 | 0.00735 | +13.89707 | 13.44632 |
| ECG | 26–200 | XOR | Latest | 216 | 52.94118 | 24.32387 | 0.03134 | +28.61731 | 40.80104 |
| ECG | 26–200 | XOR | Displaced | 200 | 49.01961 | 15.37084 | 0.02985 | +33.64877 | 39.16445 |
| ECG | 26–200 | Addition | Latest | 240 | 58.82353 | 20.36237 | 0.02449 | +38.46116 | 45.18363 |
| ECG | 26–200 | Addition | Displaced | 168 | 41.17647 | 13.35218 | 0.02302 | +27.82429 | 32.65061 |
| ECG | 26–200 | Union | Latest | 272 | 66.66667 | 28.99882 | 0.04335 | +37.66785 | 52.81848 |
| ECG | 26–200 | Union | Displaced | 216 | 52.94118 | 19.48644 | 0.04119 | +33.45473 | 42.13101 |
| EEG | Full | XOR | Latest | 224 | 36.84211 | 18.71994 | 0.03805 | +18.12217 | 28.87993 |
| EEG | Full | XOR | Displaced | 152 | 25.00000 | 13.17070 | 0.03719 | +11.82930 | 21.54385 |
| EEG | Full | Addition | Latest | 256 | 42.10526 | 16.91847 | 0.03602 | +25.18679 | 31.12223 |
| EEG | Full | Addition | Displaced | 160 | 26.31579 | 12.52521 | 0.03546 | +13.79057 | 19.72904 |
| EEG | Full | Union | Latest | 288 | 47.36842 | 24.05587 | 0.05823 | +23.31255 | 36.95207 |
| EEG | Full | Union | Displaced | 208 | 34.21053 | 17.98884 | 0.05714 | +16.22168 | 28.34485 |
| EEG | 1–25 | XOR | Latest | 0 | 0.00000 | 4.07991 | 0.00458 | -4.07991 | 0.00000 |
| EEG | 1–25 | XOR | Displaced | 0 | 0.00000 | 2.18982 | 0.00375 | -2.18982 | 0.00000 |
| EEG | 1–25 | Addition | Latest | 8 | 9.09091 | 4.32952 | 0.00583 | +4.76139 | 6.60907 |
| EEG | 1–25 | Addition | Displaced | 0 | 0.00000 | 2.62045 | 0.00486 | -2.62045 | 0.00000 |
| EEG | 1–25 | Union | Latest | 8 | 9.09091 | 7.04195 | 0.00902 | +2.04896 | 6.60907 |
| EEG | 1–25 | Union | Displaced | 0 | 0.00000 | 4.14689 | 0.00749 | -4.14689 | 0.00000 |
| EEG | 26–200 | XOR | Latest | 224 | 43.07692 | 21.19748 | 0.04372 | +21.87944 | 34.42245 |
| EEG | 26–200 | XOR | Displaced | 152 | 29.23077 | 15.02900 | 0.04285 | +14.20177 | 25.67846 |
| EEG | 26–200 | Addition | Latest | 248 | 47.69231 | 19.04891 | 0.04114 | +28.64340 | 35.82670 |
| EEG | 26–200 | Addition | Displaced | 160 | 30.76923 | 14.20141 | 0.04064 | +16.56782 | 23.51536 |
| EEG | 26–200 | Union | Latest | 280 | 53.84615 | 26.93515 | 0.06655 | +26.91100 | 42.77538 |
| EEG | 26–200 | Union | Displaced | 208 | 40.00000 | 20.33133 | 0.06554 | +19.66867 | 33.78468 |
| Weather | Full | XOR | Latest | 64 | 16.00000 | 7.87194 | 0.03508 | +8.12806 | 14.74490 |
| Weather | Full | XOR | Displaced | 24 | 6.00000 | 7.60653 | 0.03994 | -1.60653 | 5.83161 |
| Weather | Full | Addition | Latest | 88 | 22.00000 | 7.59609 | 0.03853 | +14.40391 | 19.22270 |
| Weather | Full | Addition | Displaced | 32 | 8.00000 | 7.09878 | 0.03951 | +0.90122 | 7.00571 |
| Weather | Full | Union | Latest | 120 | 30.00000 | 13.49861 | 0.06491 | +16.50139 | 26.93895 |
| Weather | Full | Union | Displaced | 48 | 12.00000 | 12.92552 | 0.07010 | -0.92552 | 11.06950 |
| Weather | 1–25 | XOR | Latest | 0 | 0.00000 | 1.75452 | 0.00513 | -1.75452 | 0.00000 |
| Weather | 1–25 | XOR | Displaced | 0 | 0.00000 | 0.54224 | 0.00402 | -0.54224 | 0.00000 |
| Weather | 1–25 | Addition | Latest | 0 | 0.00000 | 1.10446 | 0.00652 | -1.10446 | 0.00000 |
| Weather | 1–25 | Addition | Displaced | 0 | 0.00000 | 0.49016 | 0.00527 | -0.49016 | 0.00000 |
| Weather | 1–25 | Union | Latest | 0 | 0.00000 | 2.68073 | 0.01096 | -2.68073 | 0.00000 |
| Weather | 1–25 | Union | Displaced | 0 | 0.00000 | 0.98606 | 0.00874 | -0.98606 | 0.00000 |
| Weather | 26–200 | XOR | Latest | 64 | 20.51282 | 9.59737 | 0.04353 | +10.91546 | 20.08314 |
| Weather | 26–200 | XOR | Displaced | 24 | 7.69231 | 9.59902 | 0.05007 | -1.90671 | 7.94288 |
| Weather | 26–200 | Addition | Latest | 88 | 28.20513 | 9.42707 | 0.04756 | +18.77806 | 26.18208 |
| Weather | 26–200 | Addition | Displaced | 32 | 10.25641 | 8.96275 | 0.04917 | +1.29366 | 9.54206 |
| Weather | 26–200 | Union | Latest | 120 | 38.46154 | 16.54981 | 0.08013 | +21.91173 | 36.69191 |
| Weather | 26–200 | Union | Displaced | 48 | 15.38462 | 16.29306 | 0.08741 | -0.90844 | 15.07710 |
| Microscopy | Full | XOR | Latest | 128 | 66.66667 | 30.27675 | 0.91989 | +36.38992 | 26.73757 |
| Microscopy | Full | XOR | Displaced | 56 | 29.16667 | 15.43183 | 0.69609 | +13.73484 | 11.25080 |
| Microscopy | Full | Addition | Latest | 168 | 87.50000 | 24.58473 | 0.50038 | +62.91527 | 69.55563 |
| Microscopy | Full | Addition | Displaced | 88 | 45.83333 | 11.09429 | 0.32826 | +34.73905 | 49.25959 |
| Microscopy | Full | Union | Latest | 168 | 87.50000 | 30.87636 | 1.11052 | +56.62364 | 69.55563 |
| Microscopy | Full | Union | Displaced | 88 | 45.83333 | 15.96655 | 0.87026 | +29.86679 | 49.25959 |
| Microscopy | 1–25 | XOR | Latest | 72 | 64.28571 | 27.19960 | 0.49005 | +37.08612 | 34.13687 |
| Microscopy | 1–25 | XOR | Displaced | 48 | 42.85714 | 16.92473 | 0.34730 | +25.93241 | 22.94341 |
| Microscopy | 1–25 | Addition | Latest | 96 | 85.71429 | 20.81315 | 0.34499 | +64.90114 | 67.35002 |
| Microscopy | 1–25 | Addition | Displaced | 64 | 57.14286 | 14.23019 | 0.23104 | +42.91267 | 45.03254 |
| Microscopy | 1–25 | Union | Latest | 96 | 85.71429 | 28.12046 | 0.57509 | +57.59383 | 67.35002 |
| Microscopy | 1–25 | Union | Displaced | 64 | 57.14286 | 17.68212 | 0.40410 | +39.46074 | 45.03254 |
| Microscopy | 26–200 | XOR | Latest | 56 | 70.00000 | 34.58475 | 1.52166 | +35.41525 | 21.10234 |
| Microscopy | 26–200 | XOR | Displaced | 8 | 10.00000 | 13.34176 | 1.18439 | -3.34176 | 2.34582 |
| Microscopy | 26–200 | Addition | Latest | 72 | 90.00000 | 29.86493 | 0.71792 | +60.13507 | 71.23540 |
| Microscopy | 26–200 | Addition | Displaced | 24 | 30.00000 | 6.70403 | 0.46435 | +23.29597 | 52.47887 |
| Microscopy | 26–200 | Union | Latest | 72 | 90.00000 | 34.73461 | 1.86013 | +55.26539 | 71.23540 |
| Microscopy | 26–200 | Union | Displaced | 24 | 30.00000 | 13.56475 | 1.52287 | +16.43525 | 52.47887 |
| Astronomy | Full | XOR | Latest | 80 | 37.03704 | 40.83674 | 2.89807 | -3.79970 | 24.56128 |
| Astronomy | Full | XOR | Displaced | 72 | 33.33333 | 32.16250 | 2.51273 | +1.17084 | 23.67403 |
| Astronomy | Full | Addition | Latest | 112 | 51.85185 | 29.82114 | 2.60013 | +22.03071 | 44.68430 |
| Astronomy | Full | Addition | Displaced | 48 | 22.22222 | 25.25703 | 2.23094 | -3.03481 | 14.63364 |
| Astronomy | Full | Union | Latest | 120 | 55.55556 | 49.89331 | 4.18972 | +5.66225 | 46.91544 |
| Astronomy | Full | Union | Displaced | 88 | 40.74074 | 40.07972 | 3.60882 | +0.66102 | 28.61522 |
| Astronomy | 1–25 | XOR | Latest | 16 | 13.33333 | 22.41193 | 1.89960 | -9.07860 | 9.38084 |
| Astronomy | 1–25 | XOR | Displaced | 24 | 20.00000 | 16.72595 | 1.65705 | +3.27405 | 15.60172 |
| Astronomy | 1–25 | Addition | Latest | 32 | 26.66667 | 18.29321 | 1.86979 | +8.37345 | 20.22227 |
| Astronomy | 1–25 | Addition | Displaced | 16 | 13.33333 | 13.14579 | 1.49161 | +0.18754 | 9.38084 |
| Astronomy | 1–25 | Union | Latest | 32 | 26.66667 | 30.64498 | 3.00510 | -3.97831 | 20.22227 |
| Astronomy | 1–25 | Union | Displaced | 32 | 26.66667 | 22.27976 | 2.44036 | +4.38690 | 20.22227 |
| Astronomy | 26–200 | XOR | Latest | 64 | 66.66667 | 63.86774 | 4.14616 | +2.79892 | 45.50134 |
| Astronomy | 26–200 | XOR | Displaced | 48 | 50.00000 | 51.45818 | 3.58234 | -1.45818 | 34.80906 |
| Astronomy | 26–200 | Addition | Latest | 80 | 83.33333 | 44.23105 | 3.51306 | +39.10228 | 78.42749 |
| Astronomy | 26–200 | Addition | Displaced | 32 | 33.33333 | 40.39608 | 3.15511 | -7.06275 | 21.87939 |
| Astronomy | 26–200 | Union | Latest | 88 | 91.66667 | 73.95371 | 5.67049 | +17.71295 | 83.73627 |
| Astronomy | 26–200 | Union | Displaced | 56 | 58.33333 | 62.32966 | 5.06940 | -3.99633 | 40.19255 |
| Seismogram | Full | XOR | Latest | 280 | 29.91453 | 23.24863 | 20.96178 | +6.66590 | 28.51090 |
| Seismogram | Full | XOR | Displaced | 216 | 23.07692 | 20.54363 | 20.48446 | +2.53329 | 22.79531 |
| Seismogram | Full | Addition | Latest | 232 | 24.78632 | 23.38387 | 23.00661 | +1.40245 | 23.62314 |
| Seismogram | Full | Addition | Displaced | 200 | 21.36752 | 22.49325 | 22.51356 | -1.12572 | 20.94104 |
| Seismogram | Full | Union | Latest | 400 | 42.73504 | 37.96631 | 35.90965 | +4.76874 | 40.97029 |
| Seismogram | Full | Union | Displaced | 352 | 37.60684 | 35.26207 | 35.22626 | +2.34477 | 36.64401 |
| Seismogram | 1–25 | XOR | Latest | 8 | 4.54545 | 8.35087 | 3.39454 | -3.80541 | 3.13405 |
| Seismogram | 1–25 | XOR | Displaced | 16 | 9.09091 | 3.00592 | 3.03938 | +6.08499 | 10.05905 |
| Seismogram | 1–25 | Addition | Latest | 0 | 0.00000 | 4.98423 | 3.90151 | -4.98423 | 0.00000 |
| Seismogram | 1–25 | Addition | Displaced | 8 | 4.54545 | 3.30750 | 3.45206 | +1.23796 | 6.01014 |
| Seismogram | 1–25 | Union | Latest | 8 | 4.54545 | 11.63319 | 6.63499 | -7.08773 | 3.13405 |
| Seismogram | 1–25 | Union | Displaced | 16 | 9.09091 | 5.65089 | 5.98221 | +3.44002 | 10.05905 |
| Seismogram | 26–200 | XOR | Latest | 272 | 35.78947 | 26.69864 | 25.02998 | +9.09083 | 35.05666 |
| Seismogram | 26–200 | XOR | Displaced | 200 | 26.31579 | 24.60500 | 24.52437 | +1.71079 | 26.08053 |
| Seismogram | 26–200 | Addition | Latest | 232 | 30.52632 | 27.64484 | 27.43095 | +2.88147 | 29.71655 |
| Seismogram | 26–200 | Addition | Displaced | 192 | 25.26316 | 26.93626 | 26.92781 | -1.67310 | 24.79235 |
| Seismogram | 26–200 | Union | Latest | 392 | 51.57895 | 44.06450 | 42.68905 | +7.51444 | 50.72985 |
| Seismogram | 26–200 | Union | Displaced | 336 | 44.21053 | 42.11939 | 41.99857 | +2.09113 | 43.50139 |
| Satellite | Full | XOR | Latest | 128 | 24.24242 | 36.78373 | 11.32067 | -12.54131 | 17.30183 |
| Satellite | Full | XOR | Displaced | 152 | 28.78788 | 19.46101 | 10.53172 | +9.32687 | 27.33528 |
| Satellite | Full | Addition | Latest | 168 | 31.81818 | 33.22093 | 10.96071 | -1.40274 | 24.20937 |
| Satellite | Full | Addition | Displaced | 128 | 24.24242 | 19.49678 | 10.25002 | +4.74565 | 19.38264 |
| Satellite | Full | Union | Latest | 216 | 40.90909 | 45.19585 | 17.90095 | -4.28676 | 32.24015 |
| Satellite | Full | Union | Displaced | 192 | 36.36364 | 28.23623 | 17.00378 | +8.12741 | 33.50890 |
| Satellite | 1–25 | XOR | Latest | 8 | 11.11111 | 8.12288 | 1.06884 | +2.98823 | 8.63103 |
| Satellite | 1–25 | XOR | Displaced | 0 | 0.00000 | 3.99186 | 0.75754 | -3.99186 | 0.00000 |
| Satellite | 1–25 | Addition | Latest | 16 | 22.22222 | 7.08960 | 1.28966 | +15.13262 | 21.07106 |
| Satellite | 1–25 | Addition | Displaced | 8 | 11.11111 | 5.57194 | 1.11293 | +5.53917 | 8.44255 |
| Satellite | 1–25 | Union | Latest | 24 | 33.33333 | 11.95717 | 2.00169 | +21.37617 | 29.70209 |
| Satellite | 1–25 | Union | Displaced | 8 | 11.11111 | 8.13177 | 1.69143 | +2.97934 | 8.44255 |
| Satellite | 26–200 | XOR | Latest | 120 | 26.31579 | 41.30913 | 12.93938 | -14.99334 | 18.49840 |
| Satellite | 26–200 | XOR | Displaced | 152 | 33.33333 | 21.90351 | 12.07502 | +11.42982 | 31.10753 |
| Satellite | 26–200 | Addition | Latest | 152 | 33.33333 | 37.34692 | 12.48772 | -4.01359 | 24.64245 |
| Satellite | 26–200 | Addition | Displaced | 120 | 26.31579 | 21.69544 | 11.69272 | +4.62035 | 20.89237 |
| Satellite | 26–200 | Union | Latest | 192 | 42.10526 | 50.44407 | 20.41136 | -8.33880 | 32.59040 |
| Satellite | 26–200 | Union | Displaced | 184 | 40.35088 | 31.41061 | 19.42152 | +8.94026 | 36.96803 |
| Multilingual | Full | XOR | Latest | 64 | 25.80645 | 36.13940 | 6.85879 | -10.33295 | 18.62554 |
| Multilingual | Full | XOR | Displaced | 56 | 22.58065 | 25.78367 | 6.57420 | -3.20303 | 16.99634 |
| Multilingual | Full | Addition | Latest | 40 | 16.12903 | 27.45955 | 8.92404 | -11.33052 | 11.81069 |
| Multilingual | Full | Addition | Displaced | 64 | 25.80645 | 17.93285 | 8.42937 | +7.87360 | 19.37392 |
| Multilingual | Full | Union | Latest | 72 | 29.03226 | 43.33577 | 12.93951 | -14.30351 | 21.19761 |
| Multilingual | Full | Union | Displaced | 72 | 29.03226 | 32.29612 | 12.67155 | -3.26386 | 22.48186 |
| Multilingual | 1–25 | XOR | Latest | 16 | 13.33333 | 16.94594 | 2.00913 | -3.61261 | 8.84794 |
| Multilingual | 1–25 | XOR | Displaced | 8 | 6.66667 | 8.34567 | 1.87589 | -1.67900 | 4.43864 |
| Multilingual | 1–25 | Addition | Latest | 0 | 0.00000 | 11.57287 | 2.76360 | -11.57287 | 0.00000 |
| Multilingual | 1–25 | Addition | Displaced | 8 | 6.66667 | 6.80714 | 2.63166 | -0.14047 | 4.43864 |
| Multilingual | 1–25 | Union | Latest | 16 | 13.33333 | 20.45826 | 4.14769 | -7.12493 | 8.84794 |
| Multilingual | 1–25 | Union | Displaced | 8 | 6.66667 | 11.56544 | 3.82677 | -4.89878 | 4.43864 |
| Multilingual | 26–200 | XOR | Latest | 48 | 37.50000 | 54.13327 | 11.40535 | -16.63327 | 27.27483 |
| Multilingual | 26–200 | XOR | Displaced | 48 | 37.50000 | 42.13180 | 10.97887 | -4.63180 | 28.10494 |
| Multilingual | 26–200 | Addition | Latest | 40 | 31.25000 | 42.35332 | 14.69945 | -11.10332 | 22.25848 |
| Multilingual | 26–200 | Addition | Displaced | 56 | 43.75000 | 28.36320 | 13.86471 | +15.38680 | 32.58573 |
| Multilingual | 26–200 | Union | Latest | 56 | 43.75000 | 64.78343 | 21.18184 | -21.03343 | 32.12218 |
| Multilingual | 26–200 | Union | Displaced | 64 | 50.00000 | 51.73113 | 20.96353 | -1.73113 | 38.44297 |

## Scope and cost

Replayed 9 distinct home and width pairs using widths chosen on preceding support. The calculation used 0.494 CPU seconds and 0.494 elapsed seconds. This exploratory diagnostic authorizes no learner. It measures candidate coverage without a forecast or a charged saving.

[Receipt](reach.json) · [Computation](../reach.py) · [Report](../reach_report.py)
