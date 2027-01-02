# Can earlier changes propose a value on its first appearance?

The union **met the positional structure criterion**. The rule requires positive excess coverage with the latest anchor and a positive advantage over the displaced anchor for the full query and after byte 25, overall and after dropping each home. An undefined comparison fails the requirement. The early window is descriptive.

The [protocol](../REACH.md) uses at most 128 earlier transitions. Apply each change by XOR or modular addition to the latest word or its predecessor. Remove known words and duplicates before disclosure. Score only first appearances of complete words, assigning them to query bytes by their last bit. Full combines both windows before division.

## Excess coverage in percentage points

Excess is hit rate minus the Neutral probability assigned to the proposed set among unseen words. Advantage subtracts displaced excess from latest excess. For every rate, average the available panels within each home, then give each contributing home equal weight. Brackets show descriptive 95% Student intervals across home means. The same queries recur across panels. These intervals do not measure generalization to new domains.

| Bytes | Set | Homes | Latest | 95% | Displaced | 95% | Advantage | 95% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | XOR | 9 | +9.57672 | [-4.04231, +23.19575] | +8.09612 | [+1.09249, +15.09975] | +1.48060 | [-6.33328, +9.29448] |
| Full | Addition | 9 | +17.25095 | [-1.91438, +36.41627] | +11.51468 | [+1.25649, +21.77287] | +5.73627 | [-4.97761, +16.45014] |
| Full | Union | 9 | +16.87037 | [-1.12346, +34.86421] | +12.65279 | [+2.40635, +22.89923] | +4.21758 | [-3.99101, +12.42618] |
| 1–25 | XOR | 9 | +2.91543 | [-7.34327, +13.17413] | +3.08636 | [+0.30539, +5.86734] | -0.17093 | [-9.47685, +9.13498] |
| 1–25 | Addition | 9 | +12.07871 | [-5.46957, +29.62700] | +6.57406 | [-0.23178, +13.37990] | +5.50465 | [-6.90230, +17.91161] |
| 1–25 | Union | 9 | +12.34211 | [-4.30945, +28.99368] | +7.45781 | [+0.53275, +14.38287] | +4.88430 | [-6.54724, +16.31584] |
| 26–200 | XOR | 9 | +12.33483 | [-2.41305, +27.08271] | +9.48156 | [+1.34958, +17.61355] | +2.85327 | [-5.14684, +10.85338] |
| 26–200 | Addition | 9 | +17.81118 | [-2.45530, +38.07765] | +11.95143 | [-0.23473, +24.13759] | +5.85975 | [-4.46888, +16.18838] |
| 26–200 | Union | 9 | +18.18150 | [+0.09959, +36.26340] | +12.82043 | [+0.32091, +25.31994] | +5.36107 | [-1.05577, +11.77791] |

## Coverage and concentration of identity loss

Rates use equal home and panel weights. Excess is in percentage points. Uniform uses a random subset of unseen words of the same size. Loss share is the fraction of actual Neutral identity bits at reachable first appearances. It gives no credit for predicting novelty or choosing among candidates. Pooled counts and bits sum all 72 panel visits, including repeated widths. The pooled loss share weights each bit equally.

| Bytes | Set | Anchor | Hit % | Neutral % | Uniform % | Excess (pp) | Loss share % | Firsts | Hits | Neutral expected | Uniform expected | Identity bits | Bits at hits | Pooled share % |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | XOR | Latest | 31.01250 | 21.43578 | 4.40868 | +9.57672 | 19.66364 | 3,648 | 978 | 610.1796 | 99.7613 | 33,003.4035 | 5,559.6025 | 16.84554 |
| Full | XOR | Displaced | 21.90812 | 13.81200 | 2.14845 | +8.09612 | 15.75336 | 3,648 | 744 | 428.5559 | 89.0786 | 33,003.4035 | 4,607.5267 | 13.96076 |
| Full | Addition | Latest | 34.28894 | 17.03800 | 3.66139 | +17.25095 | 29.79642 | 3,648 | 1,132 | 518.7746 | 106.2143 | 33,003.4035 | 7,435.4187 | 22.52925 |
| Full | Addition | Displaced | 24.98230 | 13.46762 | 4.53592 | +11.51468 | 18.92940 | 3,648 | 774 | 380.8875 | 105.0201 | 33,003.4035 | 4,863.2299 | 14.73554 |
| Full | Union | Latest | 43.68372 | 26.81334 | 7.13534 | +16.87037 | 35.36083 | 3,648 | 1,410 | 780.6136 | 169.9246 | 33,003.4035 | 9,198.2514 | 27.87061 |
| Full | Union | Displaced | 32.68945 | 20.03666 | 5.88021 | +12.65279 | 25.29858 | 3,648 | 1,044 | 590.3435 | 161.2045 | 33,003.4035 | 6,887.6779 | 20.86960 |
| 1–25 | XOR | Latest | 10.57818 | 7.66275 | 2.77370 | +2.91543 | 4.67216 | 790 | 62 | 52.1562 | 13.6689 | 7,267.7029 | 287.1540 | 3.95110 |
| 1–25 | XOR | Displaced | 6.35338 | 3.26702 | 0.60284 | +3.08636 | 4.56753 | 790 | 52 | 27.4953 | 6.7451 | 7,267.7029 | 294.7355 | 4.05541 |
| 1–25 | Addition | Latest | 17.77082 | 5.69210 | 1.77873 | +12.07871 | 15.96832 | 790 | 130 | 41.3372 | 11.1713 | 7,267.7029 | 782.6112 | 10.76834 |
| 1–25 | Addition | Displaced | 11.42753 | 4.85347 | 2.71008 | +6.57406 | 7.02597 | 790 | 78 | 29.9538 | 13.0531 | 7,267.7029 | 398.0460 | 5.47692 |
| 1–25 | Union | Latest | 23.00230 | 10.66018 | 4.36209 | +12.34211 | 18.20312 | 790 | 160 | 73.4517 | 23.0040 | 7,267.7029 | 956.8598 | 13.16592 |
| 1–25 | Union | Displaced | 14.15657 | 6.69876 | 3.17448 | +7.45781 | 9.66097 | 790 | 106 | 46.2955 | 18.4004 | 7,267.7029 | 587.5982 | 8.08506 |
| 26–200 | XOR | Latest | 40.28618 | 27.95135 | 5.12845 | +12.33483 | 30.27592 | 2,858 | 916 | 558.0234 | 86.0923 | 25,735.7006 | 5,272.4484 | 20.48690 |
| 26–200 | XOR | Displaced | 30.27727 | 20.79571 | 4.87383 | +9.48156 | 23.15616 | 2,858 | 692 | 401.0606 | 82.3334 | 25,735.7006 | 4,312.7912 | 16.75801 |
| 26–200 | Addition | Latest | 41.24027 | 23.42909 | 5.68693 | +17.81118 | 37.43786 | 2,858 | 1,002 | 477.4374 | 95.0430 | 25,735.7006 | 6,652.8075 | 25.85050 |
| 26–200 | Addition | Displaced | 29.66624 | 17.71481 | 5.47823 | +11.95143 | 26.68158 | 2,858 | 696 | 350.9337 | 91.9670 | 25,735.7006 | 4,465.1839 | 17.35015 |
| 26–200 | Union | Latest | 52.79337 | 34.61188 | 8.73820 | +18.18150 | 46.75869 | 2,858 | 1,250 | 707.1619 | 146.9206 | 25,735.7006 | 8,241.3916 | 32.02319 |
| 26–200 | Union | Displaced | 40.40086 | 27.58043 | 8.46013 | +12.82043 | 35.66831 | 2,858 | 938 | 544.0480 | 142.8040 | 25,735.7006 | 6,300.0797 | 24.47992 |

## Single-home exclusions in percentage points

Each row drops one home from scoring. The three entries for each set are latest excess, displaced excess and advantage, in that order.

| Bytes | Omit | XOR latest | XOR displaced | XOR advantage | Addition latest | Addition displaced | Addition advantage | Union latest | Union displaced | Union advantage |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full | Speech | +10.98658 | +9.00865 | +1.97793 | +18.86798 | +12.71148 | +6.15650 | +18.71360 | +13.98149 | +4.73212 |
| Full | ECG | +7.13720 | +5.98482 | +1.15238 | +14.87098 | +9.39937 | +5.47161 | +13.91963 | +10.32806 | +3.59157 |
| Full | EEG | +7.39715 | +7.41461 | -0.01746 | +15.84518 | +10.91513 | +4.93005 | +14.85297 | +11.69504 | +3.15793 |
| Full | Weather | +11.27205 | +8.63696 | +2.63510 | +18.02995 | +13.02386 | +5.00609 | +18.16157 | +13.68937 | +4.47220 |
| Full | Microscopy | +5.58756 | +6.65097 | -1.06341 | +10.79077 | +8.34521 | +2.44556 | +11.32486 | +9.80434 | +1.52052 |
| Full | Astronomy | +10.91995 | +8.45596 | +2.46399 | +16.57231 | +11.86987 | +4.70243 | +16.65459 | +12.67537 | +3.97923 |
| Full | Seismogram | +10.63822 | +8.97059 | +1.66764 | +20.56264 | +13.09370 | +7.46894 | +20.03040 | +14.24286 | +5.78755 |
| Full | Satellite | +11.00015 | +9.14101 | +1.85914 | +20.05485 | +12.51064 | +7.54421 | +19.22437 | +13.94107 | +5.28330 |
| Full | Multilingual | +11.25163 | +8.60155 | +2.65008 | +19.66386 | +11.76285 | +7.90101 | +18.95136 | +13.51752 | +5.43384 |
| 1–25 | Speech | +3.46104 | +3.56109 | -0.10005 | +13.69857 | +7.48420 | +6.21438 | +14.17036 | +8.55667 | +5.61369 |
| 1–25 | ECG | +2.61037 | +2.55974 | +0.05063 | +11.85620 | +6.52490 | +5.33130 | +11.26920 | +7.55505 | +3.71415 |
| 1–25 | EEG | +2.30863 | +3.53614 | -1.22751 | +13.79488 | +7.50340 | +6.29148 | +13.08664 | +8.55880 | +4.52784 |
| 1–25 | Weather | +3.46912 | +3.54146 | -0.07234 | +13.66951 | +7.44321 | +6.22631 | +14.12166 | +8.49163 | +5.63003 |
| 1–25 | Microscopy | -0.84680 | +2.32280 | -3.16960 | +5.84065 | +4.21858 | +1.62207 | +6.22236 | +5.49053 | +0.73183 |
| 1–25 | Astronomy | +5.48496 | +2.84675 | +2.63821 | +9.03623 | +6.34337 | +2.69285 | +10.58388 | +6.10647 | +4.47741 |
| 1–25 | Seismogram | +3.43554 | +3.22675 | +0.20878 | +14.70519 | +7.49113 | +7.21406 | +15.14317 | +8.23138 | +6.91179 |
| 1–25 | Satellite | +3.32254 | +3.26997 | +0.05257 | +12.93233 | +6.53524 | +6.39709 | +13.71052 | +7.21358 | +6.49693 |
| 1–25 | Multilingual | +2.99347 | +2.91257 | +0.08090 | +13.17486 | +5.62252 | +7.55235 | +12.77121 | +6.91618 | +5.85503 |
| 26–200 | Speech | +14.09345 | +10.54344 | +3.55001 | +19.41614 | +13.16098 | +6.25515 | +20.11894 | +14.11703 | +6.00191 |
| 26–200 | ECG | +9.67491 | +7.12231 | +2.55260 | +14.96715 | +9.37953 | +5.58762 | +14.92915 | +9.93163 | +4.99751 |
| 26–200 | EEG | +10.09232 | +8.67534 | +1.41698 | +15.83673 | +11.04267 | +4.79406 | +15.76392 | +11.42463 | +4.33930 |
| 26–200 | Weather | +14.45029 | +10.06375 | +4.38654 | +18.30452 | +13.52068 | +4.78384 | +19.37942 | +13.72025 | +5.65916 |
| 26–200 | Microscopy | +8.27837 | +7.70100 | +0.57737 | +11.08323 | +8.27983 | +2.80340 | +12.80306 | +9.39772 | +3.40535 |
| 26–200 | Astronomy | +12.37566 | +9.99317 | +2.38249 | +18.57642 | +12.33586 | +6.24056 | +18.91074 | +13.44359 | +5.46715 |
| 26–200 | Seismogram | +13.09630 | +10.20468 | +2.89163 | +20.00300 | +14.04036 | +5.96264 | +19.80241 | +14.59344 | +5.20897 |
| 26–200 | Satellite | +14.21559 | +10.84370 | +3.37189 | +21.48419 | +13.25768 | +8.22650 | +20.95653 | +14.67093 | +6.28560 |
| 26–200 | Multilingual | +14.73661 | +10.18668 | +4.54994 | +20.62925 | +12.54527 | +8.08398 | +20.96929 | +14.08461 | +6.88469 |

## First appearances by home

Empty panels are excluded separately for coverage and identity shares. A home with no eligible panel is excluded from that mean. Dashes indicate an undefined estimate. Each count of empty panels is out of eight. Widths follow the historical panel order.

| Home | Widths | Bytes | Firsts | Empty for coverage | Empty for loss |
| --- | --- | --- | ---: | ---: | ---: |
| Speech | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 784 | 0 | 0 |
| Speech |  | 1–25 | 88 | 0 | 0 |
| Speech |  | 26–200 | 696 | 0 | 0 |
| ECG | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 600 | 0 | 0 |
| ECG |  | 1–25 | 96 | 0 | 0 |
| ECG |  | 26–200 | 504 | 0 | 0 |
| EEG | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 552 | 0 | 0 |
| EEG |  | 1–25 | 80 | 0 | 0 |
| EEG |  | 26–200 | 472 | 0 | 0 |
| Weather | 16, 16, 16, 16, 16, 16, 16, 16 | Full | 408 | 0 | 0 |
| Weather |  | 1–25 | 80 | 0 | 0 |
| Weather |  | 26–200 | 328 | 0 | 0 |
| Microscopy | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 200 | 0 | 0 |
| Microscopy |  | 1–25 | 56 | 0 | 0 |
| Microscopy |  | 26–200 | 144 | 0 | 0 |
| Astronomy | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 216 | 0 | 0 |
| Astronomy |  | 1–25 | 96 | 0 | 0 |
| Astronomy |  | 26–200 | 120 | 0 | 0 |
| Seismogram | 8, 2, 2, 2, 8, 2, 2, 2 | Full | 248 | 0 | 0 |
| Seismogram |  | 1–25 | 62 | 0 | 0 |
| Seismogram |  | 26–200 | 186 | 6 | 6 |
| Satellite | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 400 | 0 | 0 |
| Satellite |  | 1–25 | 152 | 0 | 0 |
| Satellite |  | 26–200 | 248 | 0 | 0 |
| Multilingual | 8, 8, 8, 8, 8, 8, 8, 8 | Full | 240 | 0 | 0 |
| Multilingual |  | 1–25 | 80 | 0 | 0 |
| Multilingual |  | 26–200 | 160 | 0 | 0 |

The counts of hits sum across panels. Rates average over nonempty panels.

| Home | Bytes | Set | Anchor | Hits | Hit % | Neutral % | Uniform % | Excess (pp) | Loss share % |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | Full | XOR | Latest | 16 | 2.04082 | 3.74296 | 0.06975 | -1.70215 | 1.85719 |
| Speech | Full | XOR | Displaced | 24 | 3.06122 | 2.26528 | 0.06828 | +0.79594 | 2.70952 |
| Speech | Full | Addition | Latest | 56 | 7.14286 | 2.82815 | 0.06878 | +4.31471 | 6.97310 |
| Speech | Full | Addition | Displaced | 32 | 4.08163 | 2.14136 | 0.06730 | +1.94027 | 3.94850 |
| Speech | Full | Union | Latest | 64 | 8.16327 | 6.03874 | 0.13100 | +2.12453 | 7.89144 |
| Speech | Full | Union | Displaced | 48 | 6.12245 | 4.09923 | 0.12824 | +2.02322 | 5.73031 |
| Speech | 1–25 | XOR | Latest | 0 | 0.00000 | 1.44948 | 0.00499 | -1.44948 | 0.00000 |
| Speech | 1–25 | XOR | Displaced | 0 | 0.00000 | 0.71144 | 0.00402 | -0.71144 | 0.00000 |
| Speech | 1–25 | Addition | Latest | 0 | 0.00000 | 0.88017 | 0.00624 | -0.88017 | 0.00000 |
| Speech | 1–25 | Addition | Displaced | 0 | 0.00000 | 0.70702 | 0.00513 | -0.70702 | 0.00000 |
| Speech | 1–25 | Union | Latest | 0 | 0.00000 | 2.28389 | 0.01110 | -2.28389 | 0.00000 |
| Speech | 1–25 | Union | Displaced | 0 | 0.00000 | 1.33307 | 0.00888 | -1.33307 | 0.00000 |
| Speech | 26–200 | XOR | Latest | 16 | 2.29885 | 4.03295 | 0.07793 | -1.73409 | 2.10126 |
| Speech | 26–200 | XOR | Displaced | 24 | 3.44828 | 2.46175 | 0.07641 | +0.98653 | 3.06561 |
| Speech | 26–200 | Addition | Latest | 56 | 8.04598 | 3.07445 | 0.07669 | +4.97153 | 7.88950 |
| Speech | 26–200 | Addition | Displaced | 32 | 4.59770 | 2.32272 | 0.07516 | +2.27499 | 4.46742 |
| Speech | 26–200 | Union | Latest | 64 | 9.19540 | 6.51349 | 0.14616 | +2.68191 | 8.92853 |
| Speech | 26–200 | Union | Displaced | 48 | 6.89655 | 4.44898 | 0.14333 | +2.44758 | 6.48339 |
| ECG | Full | XOR | Latest | 296 | 49.33333 | 20.24044 | 0.02934 | +29.09289 | 33.49081 |
| ECG | Full | XOR | Displaced | 224 | 37.33333 | 12.34676 | 0.02804 | +24.98657 | 27.60774 |
| ECG | Full | Addition | Latest | 328 | 54.66667 | 18.37597 | 0.02598 | +36.29070 | 41.69527 |
| ECG | Full | Addition | Displaced | 240 | 40.00000 | 11.56285 | 0.02476 | +28.43715 | 28.69264 |
| ECG | Full | Union | Latest | 384 | 64.00000 | 23.52369 | 0.04534 | +40.47631 | 48.14307 |
| ECG | Full | Union | Displaced | 280 | 46.66667 | 15.41603 | 0.04331 | +31.25063 | 36.21971 |
| ECG | 1–25 | XOR | Latest | 8 | 8.33333 | 2.97743 | 0.00483 | +5.35591 | 6.38470 |
| ECG | 1–25 | XOR | Displaced | 8 | 8.33333 | 1.03399 | 0.00382 | +7.29934 | 4.27189 |
| ECG | 1–25 | Addition | Latest | 16 | 16.66667 | 2.80787 | 0.00610 | +13.85879 | 9.52145 |
| ECG | 1–25 | Addition | Displaced | 8 | 8.33333 | 1.36599 | 0.00496 | +6.96734 | 4.27189 |
| ECG | 1–25 | Union | Latest | 24 | 25.00000 | 4.07462 | 0.00954 | +20.92538 | 15.90615 |
| ECG | 1–25 | Union | Displaced | 8 | 8.33333 | 1.65344 | 0.00750 | +6.67990 | 4.27189 |
| ECG | 26–200 | XOR | Latest | 288 | 57.14286 | 23.52864 | 0.03401 | +33.61422 | 40.42886 |
| ECG | 26–200 | XOR | Displaced | 216 | 42.85714 | 14.50157 | 0.03265 | +28.35557 | 33.58075 |
| ECG | 26–200 | Addition | Latest | 312 | 61.90476 | 21.34132 | 0.02977 | +40.56345 | 49.93044 |
| ECG | 26–200 | Addition | Displaced | 232 | 46.03175 | 13.50510 | 0.02853 | +32.52664 | 34.94335 |
| ECG | 26–200 | Union | Latest | 360 | 71.42857 | 27.22828 | 0.05216 | +44.20030 | 56.39439 |
| ECG | 26–200 | Union | Displaced | 272 | 53.96825 | 18.03748 | 0.05013 | +35.93077 | 44.39703 |
| EEG | Full | XOR | Latest | 184 | 33.33333 | 6.31999 | 0.03578 | +27.01334 | 25.17888 |
| EEG | Full | XOR | Displaced | 96 | 17.39130 | 3.84304 | 0.03501 | +13.54827 | 14.43877 |
| EEG | Full | Addition | Latest | 192 | 34.78261 | 6.28557 | 0.04039 | +28.49703 | 25.47345 |
| EEG | Full | Addition | Displaced | 112 | 20.28986 | 3.97880 | 0.03988 | +16.31105 | 15.63892 |
| EEG | Full | Union | Latest | 232 | 42.02899 | 9.01940 | 0.06278 | +33.00958 | 31.53450 |
| EEG | Full | Union | Displaced | 144 | 26.08696 | 5.77217 | 0.06189 | +20.31479 | 21.39509 |
| EEG | 1–25 | XOR | Latest | 8 | 10.00000 | 2.23014 | 0.00443 | +7.76986 | 5.94091 |
| EEG | 1–25 | XOR | Displaced | 0 | 0.00000 | 0.51181 | 0.00366 | -0.51181 | 0.00000 |
| EEG | 1–25 | Addition | Latest | 0 | 0.00000 | 1.65064 | 0.00717 | -1.65064 | 0.00000 |
| EEG | 1–25 | Addition | Displaced | 0 | 0.00000 | 0.86069 | 0.00610 | -0.86069 | 0.00000 |
| EEG | 1–25 | Union | Latest | 8 | 10.00000 | 3.61407 | 0.01099 | +6.38593 | 5.94091 |
| EEG | 1–25 | Union | Displaced | 0 | 0.00000 | 1.35008 | 0.00946 | -1.35008 | 0.00000 |
| EEG | 26–200 | XOR | Latest | 176 | 37.28814 | 7.01318 | 0.04110 | +30.27495 | 29.50233 |
| EEG | 26–200 | XOR | Displaced | 96 | 20.33898 | 4.40765 | 0.04032 | +15.93133 | 17.68367 |
| EEG | 26–200 | Addition | Latest | 192 | 40.67797 | 7.07116 | 0.04601 | +33.60681 | 31.19823 |
| EEG | 26–200 | Addition | Displaced | 112 | 23.72881 | 4.50729 | 0.04560 | +19.22152 | 19.15353 |
| EEG | 26–200 | Union | Latest | 224 | 47.45763 | 9.93556 | 0.07156 | +37.52207 | 37.28628 |
| EEG | 26–200 | Union | Displaced | 144 | 30.50847 | 6.52167 | 0.07078 | +23.98680 | 26.20332 |
| Weather | Full | XOR | Latest | 16 | 3.92157 | 7.90750 | 0.04059 | -3.98593 | 2.99009 |
| Weather | Full | XOR | Displaced | 40 | 9.80392 | 6.03447 | 0.04556 | +3.76945 | 8.47711 |
| Weather | Full | Addition | Latest | 64 | 15.68627 | 4.66737 | 0.04221 | +11.01891 | 14.86813 |
| Weather | Full | Addition | Displaced | 16 | 3.92157 | 4.48035 | 0.04400 | -0.55878 | 3.39519 |
| Weather | Full | Union | Latest | 72 | 17.64706 | 11.10625 | 0.07603 | +6.54081 | 16.36976 |
| Weather | Full | Union | Displaced | 56 | 13.72549 | 9.36534 | 0.08178 | +4.36015 | 11.87230 |
| Weather | 1–25 | XOR | Latest | 0 | 0.00000 | 1.51406 | 0.00504 | -1.51406 | 0.00000 |
| Weather | 1–25 | XOR | Displaced | 0 | 0.00000 | 0.55440 | 0.00397 | -0.55440 | 0.00000 |
| Weather | 1–25 | Addition | Latest | 0 | 0.00000 | 0.64767 | 0.00610 | -0.64767 | 0.00000 |
| Weather | 1–25 | Addition | Displaced | 0 | 0.00000 | 0.37910 | 0.00504 | -0.37910 | 0.00000 |
| Weather | 1–25 | Union | Latest | 0 | 0.00000 | 1.89427 | 0.01068 | -1.89427 | 0.00000 |
| Weather | 1–25 | Union | Displaced | 0 | 0.00000 | 0.81274 | 0.00870 | -0.81274 | 0.00000 |
| Weather | 26–200 | XOR | Latest | 16 | 4.87805 | 9.46687 | 0.04926 | -4.58882 | 3.91194 |
| Weather | 26–200 | XOR | Displaced | 40 | 12.19512 | 7.37107 | 0.05571 | +4.82405 | 11.09064 |
| Weather | 26–200 | Addition | Latest | 64 | 19.51220 | 5.64778 | 0.05101 | +13.86442 | 19.45204 |
| Weather | 26–200 | Addition | Displaced | 16 | 4.87805 | 5.48065 | 0.05351 | -0.60261 | 4.44195 |
| Weather | 26–200 | Union | Latest | 72 | 21.95122 | 13.35308 | 0.09197 | +8.59814 | 21.41663 |
| Weather | 26–200 | Union | Displaced | 56 | 17.07317 | 11.45134 | 0.09961 | +5.62183 | 15.53259 |
| Microscopy | Full | XOR | Latest | 144 | 72.00000 | 30.50997 | 0.88508 | +41.49003 | 37.39366 |
| Microscopy | Full | XOR | Displaced | 80 | 40.00000 | 20.34265 | 0.66873 | +19.65735 | 16.59333 |
| Microscopy | Full | Addition | Latest | 184 | 92.00000 | 23.06763 | 0.39521 | +68.93237 | 88.66867 |
| Microscopy | Full | Addition | Displaced | 96 | 48.00000 | 11.12955 | 0.19746 | +36.87045 | 40.54075 |
| Microscopy | Full | Union | Latest | 184 | 92.00000 | 30.76553 | 0.98264 | +61.23447 | 88.66867 |
| Microscopy | Full | Union | Displaced | 112 | 56.00000 | 20.55960 | 0.73339 | +35.44040 | 43.08301 |
| Microscopy | 1–25 | XOR | Latest | 24 | 42.85714 | 9.84391 | 0.22744 | +33.01323 | 17.81770 |
| Microscopy | 1–25 | XOR | Displaced | 8 | 14.28571 | 5.09087 | 0.17097 | +9.19485 | 5.43649 |
| Microscopy | 1–25 | Addition | Latest | 40 | 71.42857 | 9.44535 | 0.28346 | +61.98322 | 73.24937 |
| Microscopy | 1–25 | Addition | Displaced | 16 | 28.57143 | 3.15354 | 0.11316 | +25.41788 | 18.69952 |
| Microscopy | 1–25 | Union | Latest | 40 | 71.42857 | 10.12846 | 0.34037 | +61.30011 | 73.24937 |
| Microscopy | 1–25 | Union | Displaced | 16 | 28.57143 | 5.37536 | 0.22722 | +23.19606 | 18.69952 |
| Microscopy | 26–200 | XOR | Latest | 120 | 83.33333 | 38.54677 | 1.14083 | +44.78656 | 51.77962 |
| Microscopy | 26–200 | XOR | Displaced | 72 | 50.00000 | 26.27390 | 0.86230 | +23.72610 | 24.79226 |
| Microscopy | 26–200 | Addition | Latest | 144 | 100.00000 | 28.36519 | 0.43867 | +71.63481 | 100.00000 |
| Microscopy | 26–200 | Addition | Displaced | 80 | 55.55556 | 14.23133 | 0.23024 | +41.32423 | 56.59141 |
| Microscopy | 26–200 | Union | Latest | 144 | 100.00000 | 38.79105 | 1.23241 | +61.20895 | 100.00000 |
| Microscopy | 26–200 | Union | Displaced | 96 | 66.66667 | 26.46458 | 0.93024 | +40.20208 | 61.00193 |
| Astronomy | Full | XOR | Latest | 80 | 37.03704 | 38.20616 | 2.72101 | -1.16912 | 26.44736 |
| Astronomy | Full | XOR | Displaced | 72 | 33.33333 | 28.11593 | 2.23426 | +5.21740 | 26.07637 |
| Astronomy | Full | Addition | Latest | 112 | 51.85185 | 29.17179 | 2.35407 | +22.68007 | 45.78201 |
| Astronomy | Full | Addition | Displaced | 72 | 33.33333 | 24.66021 | 1.97436 | +8.67312 | 30.95830 |
| Astronomy | Full | Union | Latest | 136 | 62.96296 | 44.36635 | 3.79151 | +18.59662 | 53.60077 |
| Astronomy | Full | Union | Displaced | 104 | 48.14815 | 35.67599 | 3.24143 | +12.47216 | 44.30477 |
| Astronomy | 1–25 | XOR | Latest | 0 | 0.00000 | 17.64084 | 1.31127 | -17.64084 | 0.00000 |
| Astronomy | 1–25 | XOR | Displaced | 16 | 16.66667 | 11.66340 | 1.07751 | +5.00327 | 16.75872 |
| Astronomy | 1–25 | Addition | Latest | 48 | 50.00000 | 13.58138 | 1.04084 | +36.41862 | 39.21662 |
| Astronomy | 1–25 | Addition | Displaced | 16 | 16.66667 | 8.24709 | 0.74026 | +8.41958 | 16.39541 |
| Astronomy | 1–25 | Union | Latest | 48 | 50.00000 | 23.59204 | 1.94709 | +26.40796 | 39.21662 |
| Astronomy | 1–25 | Union | Displaced | 32 | 33.33333 | 15.06483 | 1.54771 | +18.26851 | 33.15413 |
| Astronomy | 26–200 | XOR | Latest | 80 | 66.66667 | 54.65841 | 3.84881 | +12.00825 | 52.05440 |
| Astronomy | 26–200 | XOR | Displaced | 56 | 46.66667 | 41.27795 | 3.15966 | +5.38871 | 35.09798 |
| Astronomy | 26–200 | Addition | Latest | 64 | 53.33333 | 41.64411 | 3.40466 | +11.68922 | 52.13880 |
| Astronomy | 26–200 | Addition | Displaced | 56 | 46.66667 | 37.79071 | 2.96164 | +8.87596 | 45.05847 |
| Astronomy | 26–200 | Union | Latest | 88 | 73.33333 | 60.98579 | 5.26705 | +12.34755 | 67.52788 |
| Astronomy | 26–200 | Union | Displaced | 72 | 60.00000 | 52.16491 | 4.59640 | +7.83509 | 55.10111 |
| Seismogram | Full | XOR | Latest | 66 | 25.44643 | 24.36171 | 24.01396 | +1.08471 | 6.39579 |
| Seismogram | Full | XOR | Displaced | 56 | 6.25000 | 5.14956 | 5.18659 | +1.10044 | 6.08767 |
| Seismogram | Full | Addition | Latest | 52 | 5.80357 | 15.04618 | 15.02077 | -9.24260 | 5.69990 |
| Seismogram | Full | Addition | Displaced | 46 | 23.21429 | 24.33176 | 24.35589 | -1.11748 | 4.45864 |
| Seismogram | Full | Union | Latest | 98 | 29.01786 | 37.42773 | 37.05956 | -8.40987 | 9.89580 |
| Seismogram | Full | Union | Displaced | 84 | 27.45536 | 27.52313 | 27.59156 | -0.06777 | 8.57582 |
| Seismogram | 1–25 | XOR | Latest | 6 | 18.75000 | 19.99543 | 19.48685 | -1.24543 | 0.00000 |
| Seismogram | 1–25 | XOR | Displaced | 4 | 2.63158 | 0.66833 | 0.66217 | +1.96325 | 2.49480 |
| Seismogram | 1–25 | Addition | Latest | 2 | 1.31579 | 10.24887 | 10.22966 | -8.93308 | 1.21129 |
| Seismogram | 1–25 | Addition | Displaced | 6 | 18.75000 | 19.51251 | 19.50801 | -0.76251 | 0.00000 |
| Seismogram | 1–25 | Union | Latest | 8 | 20.06579 | 30.13217 | 29.64521 | -10.06638 | 1.21129 |
| Seismogram | 1–25 | Union | Displaced | 10 | 21.38158 | 20.11234 | 20.11016 | +1.26924 | 2.49480 |
| Seismogram | 26–200 | XOR | Latest | 60 | 32.25806 | 26.01500 | 24.75543 | +6.24306 | 31.45584 |
| Seismogram | 26–200 | XOR | Displaced | 52 | 27.95699 | 24.26033 | 24.44376 | +3.69666 | 27.64971 |
| Seismogram | 26–200 | Addition | Latest | 50 | 26.88172 | 26.60508 | 26.49839 | +0.27664 | 26.92107 |
| Seismogram | 26–200 | Addition | Displaced | 40 | 21.50538 | 26.26536 | 26.38528 | -4.75998 | 21.92853 |
| Seismogram | 26–200 | Union | Latest | 90 | 48.38710 | 43.17288 | 41.79727 | +5.21422 | 47.55741 |
| Seismogram | 26–200 | Union | Displaced | 74 | 39.78495 | 41.14863 | 41.48006 | -1.36368 | 39.88697 |
| Satellite | Full | XOR | Latest | 104 | 26.00000 | 27.81071 | 5.84025 | -1.81071 | 18.18554 |
| Satellite | Full | XOR | Displaced | 80 | 20.00000 | 20.26299 | 5.49592 | -0.26299 | 14.42407 |
| Satellite | Full | Addition | Latest | 80 | 20.00000 | 25.18026 | 6.03155 | -5.18026 | 15.97252 |
| Satellite | Full | Addition | Displaced | 88 | 22.00000 | 18.45298 | 5.73048 | +3.54702 | 16.45264 |
| Satellite | Full | Union | Latest | 136 | 34.00000 | 35.96158 | 9.87127 | -1.96158 | 25.97729 |
| Satellite | Full | Union | Displaced | 120 | 30.00000 | 27.65342 | 9.42413 | +2.34658 | 22.49631 |
| Satellite | 1–25 | XOR | Latest | 8 | 5.26316 | 5.60461 | 2.79357 | -0.34145 | 4.11856 |
| Satellite | 1–25 | XOR | Displaced | 8 | 5.26316 | 3.64568 | 2.49394 | +1.61748 | 4.46152 |
| Satellite | 1–25 | Addition | Latest | 16 | 10.52632 | 5.27652 | 2.98487 | +5.24980 | 9.94735 |
| Satellite | 1–25 | Addition | Displaced | 16 | 10.52632 | 3.64168 | 2.64204 | +6.88464 | 8.39495 |
| Satellite | 1–25 | Union | Latest | 16 | 10.52632 | 9.13143 | 5.23630 | +1.39488 | 9.94735 |
| Satellite | 1–25 | Union | Displaced | 24 | 15.78947 | 6.37783 | 4.68033 | +9.41164 | 12.85647 |
| Satellite | 26–200 | XOR | Latest | 96 | 38.70968 | 41.42090 | 7.70757 | -2.71122 | 27.11341 |
| Satellite | 26–200 | XOR | Displaced | 72 | 29.03226 | 30.44779 | 7.33584 | -1.41553 | 20.74699 |
| Satellite | 26–200 | Addition | Latest | 64 | 25.80645 | 37.37934 | 7.89887 | -11.57288 | 19.79650 |
| Satellite | 26–200 | Addition | Displaced | 72 | 29.03226 | 27.53087 | 7.62340 | +1.50139 | 21.56660 |
| Satellite | 26–200 | Union | Latest | 120 | 48.38710 | 52.40587 | 12.71206 | -4.01877 | 36.15099 |
| Satellite | 26–200 | Union | Displaced | 96 | 38.70968 | 40.69330 | 12.33162 | -1.98362 | 28.61441 |
| Multilingual | Full | XOR | Latest | 72 | 30.00000 | 33.82256 | 6.04234 | -3.82256 | 25.03341 |
| Multilingual | Full | XOR | Displaced | 72 | 30.00000 | 25.94732 | 5.57370 | +4.05268 | 25.36570 |
| Multilingual | Full | Addition | Latest | 64 | 26.66667 | 28.71907 | 8.97358 | -2.05240 | 23.03471 |
| Multilingual | Full | Addition | Displaced | 72 | 30.00000 | 20.47071 | 8.38916 | +9.52929 | 26.27906 |
| Multilingual | Full | Union | Latest | 104 | 43.33333 | 43.11083 | 12.19795 | +0.22251 | 36.16619 |
| Multilingual | Full | Union | Displaced | 96 | 40.00000 | 34.26506 | 11.61614 | +5.73494 | 34.00988 |
| Multilingual | 1–25 | XOR | Latest | 8 | 10.00000 | 7.70887 | 1.12487 | +2.29113 | 7.78759 |
| Multilingual | 1–25 | XOR | Displaced | 8 | 10.00000 | 5.52325 | 1.00550 | +4.47675 | 7.68433 |
| Multilingual | 1–25 | Addition | Latest | 8 | 10.00000 | 6.69046 | 1.44410 | +3.30954 | 10.56879 |
| Multilingual | 1–25 | Addition | Displaced | 16 | 20.00000 | 5.81358 | 1.36601 | +14.18642 | 15.47192 |
| Multilingual | 1–25 | Union | Latest | 16 | 20.00000 | 11.09070 | 2.04750 | +8.90930 | 18.35638 |
| Multilingual | 1–25 | Union | Displaced | 16 | 20.00000 | 8.20914 | 1.97037 | +11.79086 | 15.47192 |
| Multilingual | 26–200 | XOR | Latest | 64 | 40.00000 | 46.87941 | 8.50108 | -6.87941 | 34.13563 |
| Multilingual | 26–200 | XOR | Displaced | 64 | 40.00000 | 36.15935 | 7.85780 | +3.84065 | 34.69779 |
| Multilingual | 26–200 | Addition | Latest | 56 | 35.00000 | 39.73337 | 12.73831 | -4.73337 | 29.61413 |
| Multilingual | 26–200 | Addition | Displaced | 56 | 35.00000 | 27.79927 | 11.90074 | +7.20073 | 31.98300 |
| Multilingual | 26–200 | Union | Latest | 88 | 55.00000 | 59.12089 | 17.27318 | -4.12089 | 45.56608 |
| Multilingual | 26–200 | Union | Displaced | 80 | 50.00000 | 47.29302 | 16.43903 | +2.70698 | 43.79409 |

## Allocation on first appearances

The [two-stage criterion](../REACH.md) **failed**. Both membership and choice within proposals must improve relative to Neutral across the full query and after byte 25, including every single-home omission.

Membership prices whether the true word belongs to the union conditional on novelty. The second term prices the word within the realized side. Both predictors assign the same conditional probabilities within misses because a common factor cancels there. Their two savings sum to the independently measured identity saving for first appearances. Positive contributions favor Analogy. Each figure divides by the number of complete bytes in the entire window. Intervals below use the eight paired historical panels, which all share the same nine query fragments.

| Bytes | Component | Bits saved per byte | Panel 95% | Drop one home |
| --- | --- | ---: | ---: | ---: |
| Full | Membership on misses | -0.018766 | [-0.023714, -0.013819] | [-0.023235, -0.012211] |
| Full | Membership on hits | +0.043058 | [+0.035359, +0.050757] | [+0.019484, +0.053550] |
| Full | Membership | +0.024292 | [+0.021247, +0.027337] | [+0.007273, +0.032438] |
| Full | Within proposals | -0.001047 | [-0.005740, +0.003646] | [-0.004025, +0.002990] |
| Full | Identity | +0.023245 | [+0.016471, +0.030018] | [+0.004796, +0.031408] |
| 1–25 | Membership on misses | -0.003777 | [-0.006720, -0.000835] | [-0.006528, -0.001041] |
| 1–25 | Membership on hits | -0.004981 | [-0.015933, +0.005970] | [-0.022236, +0.004983] |
| 1–25 | Membership | -0.008759 | [-0.017382, -0.000136] | [-0.023277, +0.000733] |
| 1–25 | Within proposals | -0.015078 | [-0.022456, -0.007700] | [-0.019716, -0.008543] |
| 1–25 | Identity | -0.023837 | [-0.037794, -0.009880] | [-0.037942, -0.011721] |
| 26–200 | Membership on misses | -0.020821 | [-0.026162, -0.015479] | [-0.025524, -0.013746] |
| 26–200 | Membership on hits | +0.049693 | [+0.041800, +0.057586] | [+0.025268, +0.060232] |
| 26–200 | Membership | +0.028872 | [+0.025570, +0.032174] | [+0.011522, +0.036808] |
| 26–200 | Within proposals | +0.000907 | [-0.004148, +0.005962] | [-0.002215, +0.004956] |
| 26–200 | Identity | +0.029779 | [+0.022314, +0.037245] | [+0.010753, +0.037991] |

### Full by home and historical panel

| Home | Membership on misses | Membership on hits | Membership | Within proposals | Identity |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | -0.052329 | +0.045343 | -0.006986 | +0.007558 | +0.000573 |
| ECG | -0.071210 | +0.231651 | +0.160440 | +0.010393 | +0.170834 |
| EEG | -0.029618 | +0.154683 | +0.125065 | -0.017614 | +0.107451 |
| Weather | -0.044237 | +0.045853 | +0.001616 | +0.022778 | +0.024394 |
| Microscopy | +0.000000 | -0.040877 | -0.040877 | -0.001187 | -0.042065 |
| Astronomy | +0.002834 | -0.016077 | -0.013243 | -0.002920 | -0.016163 |
| Seismogram | +0.002858 | -0.004745 | -0.001887 | -0.000374 | -0.002261 |
| Satellite | +0.016986 | -0.018201 | -0.001215 | +0.005286 | +0.004071 |
| Multilingual | +0.005820 | -0.010107 | -0.004288 | -0.033344 | -0.037631 |

| Panel | Membership on misses | Membership on hits | Membership | Within proposals | Identity |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | -0.017986 | +0.039320 | +0.021334 | -0.010501 | +0.010833 |
| 2 | -0.025831 | +0.053839 | +0.028008 | -0.001498 | +0.026510 |
| 3 | -0.013116 | +0.032980 | +0.019864 | -0.001193 | +0.018671 |
| 4 | -0.015581 | +0.038711 | +0.023130 | +0.004000 | +0.027130 |
| 5 | -0.024584 | +0.054853 | +0.030269 | +0.002657 | +0.032926 |
| 6 | -0.009623 | +0.030575 | +0.020952 | -0.007087 | +0.013865 |
| 7 | -0.024693 | +0.049871 | +0.025179 | -0.001142 | +0.024036 |
| 8 | -0.018717 | +0.044315 | +0.025598 | +0.006388 | +0.031986 |

### 1–25 by home and historical panel

| Home | Membership on misses | Membership on hits | Membership | Within proposals | Identity |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | -0.019476 | +0.000000 | -0.019476 | +0.000000 | -0.019476 |
| ECG | -0.025671 | +0.133054 | +0.107383 | -0.018380 | +0.089003 |
| EEG | -0.017456 | +0.028788 | +0.011332 | -0.028118 | -0.016786 |
| Weather | -0.014737 | +0.000000 | -0.014737 | +0.000000 | -0.014737 |
| Microscopy | +0.000000 | -0.084694 | -0.084694 | -0.000436 | -0.085130 |
| Astronomy | +0.018124 | -0.071529 | -0.053404 | -0.067362 | -0.120767 |
| Seismogram | -0.002638 | -0.001131 | -0.003769 | +0.002953 | -0.000815 |
| Satellite | +0.018229 | -0.026688 | -0.008459 | +0.022021 | +0.013562 |
| Multilingual | +0.009626 | -0.022633 | -0.013007 | -0.046382 | -0.059389 |

| Panel | Membership on misses | Membership on hits | Membership | Within proposals | Identity |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | -0.006481 | +0.009026 | +0.002545 | -0.016403 | -0.013857 |
| 2 | -0.006627 | +0.006721 | +0.000094 | -0.002012 | -0.001918 |
| 3 | -0.002898 | -0.003855 | -0.006753 | -0.020434 | -0.027187 |
| 4 | -0.001421 | -0.024091 | -0.025511 | -0.012330 | -0.037841 |
| 5 | -0.009228 | +0.003834 | -0.005394 | -0.013627 | -0.019021 |
| 6 | +0.001975 | -0.024697 | -0.022722 | -0.032229 | -0.054951 |
| 7 | -0.002527 | +0.000490 | -0.002037 | -0.008741 | -0.010778 |
| 8 | -0.003013 | -0.007280 | -0.010293 | -0.014852 | -0.025145 |

### 26–200 by home and historical panel

| Home | Membership on misses | Membership on hits | Membership | Within proposals | Identity |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | -0.056808 | +0.051526 | -0.005282 | +0.008589 | +0.003307 |
| ECG | -0.077420 | +0.245096 | +0.167675 | +0.014317 | +0.181992 |
| EEG | -0.031276 | +0.171851 | +0.140574 | -0.016182 | +0.124392 |
| Weather | -0.048259 | +0.052106 | +0.003846 | +0.025884 | +0.029730 |
| Microscopy | +0.000000 | -0.034618 | -0.034618 | -0.001294 | -0.035912 |
| Astronomy | +0.000650 | -0.008156 | -0.007506 | +0.006286 | -0.001220 |
| Seismogram | +0.003643 | -0.005261 | -0.001618 | -0.000849 | -0.002467 |
| Satellite | +0.016808 | -0.016988 | -0.000180 | +0.002896 | +0.002715 |
| Multilingual | +0.005276 | -0.008318 | -0.003042 | -0.031481 | -0.034523 |

| Panel | Membership on misses | Membership on hits | Membership | Within proposals | Identity |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | -0.019558 | +0.043463 | +0.023905 | -0.009705 | +0.014200 |
| 2 | -0.028471 | +0.060319 | +0.031847 | -0.001445 | +0.030402 |
| 3 | -0.014514 | +0.038078 | +0.023564 | +0.001489 | +0.025053 |
| 4 | -0.017518 | +0.047443 | +0.029925 | +0.006275 | +0.036200 |
| 5 | -0.026688 | +0.061890 | +0.035202 | +0.004970 | +0.040172 |
| 6 | -0.011205 | +0.038226 | +0.027022 | -0.003565 | +0.023457 |
| 7 | -0.027752 | +0.056689 | +0.028937 | -0.000100 | +0.028837 |
| 8 | -0.020862 | +0.051436 | +0.030575 | +0.009339 | +0.039914 |

## Scope and cost

The [earlier measurement](../../gaps/results/REACH.md) used Gaps to select widths. This calculation uses 10 home and width pairs selected on preceding support by Analogy. The updated questions are later fragments of the same homes. This exploratory check cannot change the primary decision. Rebuilding proposals and checking allocations used 1.294 CPU seconds in 1.297 elapsed seconds.

[Archive](reach.json) · [Implementation](../reach.py) · [Coverage tables](../../gaps/reach_report.py)
