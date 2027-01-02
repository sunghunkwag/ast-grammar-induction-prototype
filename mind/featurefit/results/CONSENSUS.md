# Averaging maps or averaging predictions?

This [supplement](../CONSENSUS.md) reuses the primary queries. Each home has eight historical panels, each used by two seeds. Local repeats across all panels. Average each panel and destination equally. Intervals are descriptive paired 95% Student intervals over nine destination means or eight panel means. Queries and histories overlap, limiting inference. Best individual selects one complete trajectory by final cost with ties to the first. Its earlier windows include hindsight.

## Disjoint and complete query costs

| Source | Method | Bytes | Bits/byte | Home 95% | Panel 95% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Foreign | Parameters | 1–25 | +6.146966 | [+5.331859, +6.962073] | [+6.137621, +6.156311] |
| Foreign | Parameters | 26–100 | +5.393013 | [+4.414273, +6.371753] | [+5.376064, +5.409962] |
| Foreign | Parameters | 101–200 | +5.518368 | [+4.409733, +6.627003] | [+5.495197, +5.541539] |
| Foreign | Parameters | 1–200 | +5.549935 | [+4.641949, +6.457921] | [+5.531863, +5.568006] |
| Foreign | Equal | 1–25 | +6.010294 | [+5.134065, +6.886523] | [+6.000420, +6.020167] |
| Foreign | Equal | 26–100 | +5.306212 | [+4.302771, +6.309653] | [+5.289305, +5.323119] |
| Foreign | Equal | 101–200 | +5.431678 | [+4.337700, +6.525657] | [+5.420800, +5.442556] |
| Foreign | Equal | 1–200 | +5.456955 | [+4.532984, +6.380927] | [+5.445380, +5.468531] |
| Foreign | Adaptive | 1–25 | +5.880763 | [+4.919612, +6.841914] | [+5.871180, +5.890346] |
| Foreign | Adaptive | 26–100 | +5.184334 | [+4.132897, +6.235771] | [+5.145377, +5.223292] |
| Foreign | Adaptive | 101–200 | +5.427911 | [+4.264871, +6.590952] | [+5.397942, +5.457881] |
| Foreign | Adaptive | 1–200 | +5.393176 | [+4.431294, +6.355058] | [+5.364971, +5.421382] |
| Foreign | Best individual | 1–25 | +5.849631 | [+4.886095, +6.813167] | [+5.831241, +5.868021] |
| Foreign | Best individual | 26–100 | +5.179070 | [+4.137917, +6.220223] | [+5.135402, +5.222738] |
| Foreign | Best individual | 101–200 | +5.410933 | [+4.249860, +6.572006] | [+5.384191, +5.437675] |
| Foreign | Best individual | 1–200 | +5.378822 | [+4.416982, +6.340661] | [+5.350336, +5.407307] |
| Detached | Parameters | 1–25 | +6.143060 | [+5.329001, +6.957118] | [+6.114339, +6.171780] |
| Detached | Parameters | 26–100 | +5.416124 | [+4.439155, +6.393092] | [+5.389058, +5.443189] |
| Detached | Parameters | 101–200 | +5.526129 | [+4.414678, +6.637579] | [+5.496458, +5.555799] |
| Detached | Parameters | 1–200 | +5.561993 | [+4.652451, +6.471535] | [+5.534885, +5.589101] |
| Detached | Equal | 1–25 | +5.947091 | [+5.042482, +6.851699] | [+5.939227, +5.954954] |
| Detached | Equal | 26–100 | +5.262487 | [+4.241723, +6.283251] | [+5.251295, +5.273678] |
| Detached | Equal | 101–200 | +5.394208 | [+4.271012, +6.517403] | [+5.387693, +5.400722] |
| Detached | Equal | 1–200 | +5.413923 | [+4.466638, +6.361207] | [+5.406683, +5.421163] |
| Detached | Adaptive | 1–25 | +5.849396 | [+4.879865, +6.818927] | [+5.831550, +5.867242] |
| Detached | Adaptive | 26–100 | +5.177171 | [+4.128595, +6.225747] | [+5.152873, +5.201469] |
| Detached | Adaptive | 101–200 | +5.412123 | [+4.232791, +6.591455] | [+5.388064, +5.436182] |
| Detached | Adaptive | 1–200 | +5.378675 | [+4.405875, +6.351475] | [+5.359385, +5.397965] |
| Detached | Best individual | 1–25 | +5.849706 | [+4.881466, +6.817946] | [+5.804359, +5.895052] |
| Detached | Best individual | 26–100 | +5.172807 | [+4.124874, +6.220739] | [+5.145137, +5.200476] |
| Detached | Best individual | 101–200 | +5.387162 | [+4.209918, +6.564406] | [+5.363288, +5.411035] |
| Detached | Best individual | 1–200 | +5.364597 | [+4.391787, +6.337406] | [+5.345046, +5.384147] |
| Local | Parameters | 1–25 | +5.940608 | [+4.930652, +6.950564] | [+5.940608, +5.940608] |
| Local | Parameters | 26–100 | +5.276274 | [+4.252967, +6.299580] | [+5.276274, +5.276274] |
| Local | Parameters | 101–200 | +5.459318 | [+4.302602, +6.616035] | [+5.459318, +5.459318] |
| Local | Parameters | 1–200 | +5.450838 | [+4.482584, +6.419092] | [+5.450838, +5.450838] |
| Local | Equal | 1–25 | +5.875967 | [+4.854611, +6.897323] | [+5.875967, +5.875967] |
| Local | Equal | 26–100 | +5.180634 | [+4.134903, +6.226366] | [+5.180634, +5.180634] |
| Local | Equal | 101–200 | +5.376734 | [+4.246937, +6.506531] | [+5.376734, +5.376734] |
| Local | Equal | 1–200 | +5.365601 | [+4.398240, +6.332962] | [+5.365601, +5.365601] |
| Local | Adaptive | 1–25 | +5.859886 | [+4.841091, +6.878680] | [+5.859886, +5.859886] |
| Local | Adaptive | 26–100 | +5.120463 | [+4.080086, +6.160840] | [+5.120463, +5.120463] |
| Local | Adaptive | 101–200 | +5.391467 | [+4.218079, +6.564856] | [+5.391467, +5.391467] |
| Local | Adaptive | 1–200 | +5.348393 | [+4.376610, +6.320176] | [+5.348393, +5.348393] |
| Local | Best individual | 1–25 | +5.845725 | [+4.851771, +6.839678] | [+5.845725, +5.845725] |
| Local | Best individual | 26–100 | +5.101405 | [+4.051887, +6.150923] | [+5.101405, +5.101405] |
| Local | Best individual | 101–200 | +5.383823 | [+4.209356, +6.558291] | [+5.383823, +5.383823] |
| Local | Best individual | 1–200 | +5.335654 | [+4.363339, +6.307969] | [+5.335654, +5.335654] |

## Foreign Equal

Within-foreign benefit only. The full specialization criterion failed.

Positive savings favor this foreign mixture. The criterion requires strictly positive full and last-window savings over all three controls, including all omissions.

| Control | Bytes | Saved bits/byte | Home 95% | Panel 95% |
| --- | ---: | ---: | ---: | ---: |
| Feature | 1–25 | +0.136672 | [+0.047641, +0.225704] | [+0.125961, +0.147384] |
| Feature | 26–100 | +0.086801 | [+0.033968, +0.139634] | [+0.069893, +0.103709] |
| Feature | 101–200 | +0.086690 | [+0.027877, +0.145502] | [+0.064071, +0.109308] |
| Feature | 1–200 | +0.092979 | [+0.047192, +0.138766] | [+0.075858, +0.110100] |
| Equal local | 1–25 | -0.134327 | [-0.310422, +0.041768] | [-0.144200, -0.124454] |
| Equal local | 26–100 | -0.125578 | [-0.272189, +0.021033] | [-0.142485, -0.108671] |
| Equal local | 101–200 | -0.054944 | [-0.198359, +0.088470] | [-0.065822, -0.044066] |
| Equal local | 1–200 | -0.091355 | [-0.226988, +0.044278] | [-0.102930, -0.079779] |
| Equal Detached | 1–25 | -0.063203 | [-0.103057, -0.023349] | [-0.072899, -0.053507] |
| Equal Detached | 26–100 | -0.043726 | [-0.070986, -0.016465] | [-0.053841, -0.033610] |
| Equal Detached | 101–200 | -0.037471 | [-0.081468, +0.006527] | [-0.046172, -0.028769] |
| Equal Detached | 1–200 | -0.043033 | [-0.076083, -0.009983] | [-0.051362, -0.034703] |

| Excluded | Bytes | Feature | Equal local | Equal Detached |
| --- | ---: | ---: | ---: | ---: |
| Speech | 1–25 | +0.138245 | -0.163207 | -0.062777 |
| Speech | 26–100 | +0.091423 | -0.144536 | -0.045553 |
| Speech | 101–200 | +0.087563 | -0.074502 | -0.040324 |
| Speech | 1–200 | +0.095345 | -0.111853 | -0.045091 |
| ECG | 1–25 | +0.120928 | -0.107284 | -0.054739 |
| ECG | 26–100 | +0.083167 | -0.110373 | -0.042228 |
| ECG | 101–200 | +0.081080 | -0.049196 | -0.032384 |
| ECG | 1–200 | +0.086844 | -0.079398 | -0.038870 |
| EEG | 1–25 | +0.148918 | -0.125878 | -0.068026 |
| EEG | 26–100 | +0.076946 | -0.075141 | -0.039233 |
| EEG | 101–200 | +0.072148 | -0.000652 | -0.026742 |
| EEG | 1–200 | +0.083543 | -0.044239 | -0.036587 |
| Weather | 1–25 | +0.143562 | -0.146892 | -0.069395 |
| Weather | 26–100 | +0.073784 | -0.140143 | -0.039768 |
| Weather | 101–200 | +0.096885 | -0.067407 | -0.040385 |
| Weather | 1–200 | +0.094057 | -0.104619 | -0.043780 |
| Microscopy | 1–25 | +0.109773 | -0.086130 | -0.054443 |
| Microscopy | 26–100 | +0.086606 | -0.113608 | -0.037704 |
| Microscopy | 101–200 | +0.089636 | -0.046938 | -0.026119 |
| Microscopy | 1–200 | +0.091017 | -0.076838 | -0.034004 |
| Astronomy | 1–25 | +0.139010 | -0.162046 | -0.063144 |
| Astronomy | 26–100 | +0.096006 | -0.145333 | -0.048016 |
| Astronomy | 101–200 | +0.097615 | -0.076023 | -0.041199 |
| Astronomy | 1–200 | +0.102186 | -0.112767 | -0.046499 |
| Seismogram | 1–25 | +0.153957 | -0.146979 | -0.073236 |
| Seismogram | 26–100 | +0.092955 | -0.133891 | -0.050156 |
| Seismogram | 101–200 | +0.088769 | -0.047638 | -0.044861 |
| Seismogram | 1–200 | +0.098487 | -0.092400 | -0.050394 |
| Satellite | 1–25 | +0.127861 | -0.107763 | -0.058400 |
| Satellite | 26–100 | +0.081670 | -0.118262 | -0.042799 |
| Satellite | 101–200 | +0.072575 | -0.069491 | -0.043542 |
| Satellite | 1–200 | +0.082896 | -0.092564 | -0.045121 |
| Multilingual | 1–25 | +0.147796 | -0.162764 | -0.064667 |
| Multilingual | 26–100 | +0.098651 | -0.148914 | -0.048074 |
| Multilingual | 101–200 | +0.093938 | -0.062652 | -0.041677 |
| Multilingual | 1–200 | +0.102437 | -0.107514 | -0.046950 |

## Foreign Adaptive

Within-foreign benefit only. The full specialization criterion failed.

Positive savings favor this foreign mixture. The criterion requires strictly positive full and last-window savings over all three controls, including all omissions.

| Control | Bytes | Saved bits/byte | Home 95% | Panel 95% |
| --- | ---: | ---: | ---: | ---: |
| Feature | 1–25 | +0.266203 | [+0.076855, +0.455550] | [+0.251885, +0.280520] |
| Feature | 26–100 | +0.208679 | [+0.097349, +0.320008] | [+0.174490, +0.242867] |
| Feature | 101–200 | +0.090457 | [-0.071425, +0.252338] | [+0.058777, +0.122137] |
| Feature | 1–200 | +0.156758 | [+0.050929, +0.262587] | [+0.131018, +0.182499] |
| Adaptive local | 1–25 | -0.020877 | [-0.124104, +0.082349] | [-0.030460, -0.011294] |
| Adaptive local | 26–100 | -0.063872 | [-0.257542, +0.129799] | [-0.102829, -0.024914] |
| Adaptive local | 101–200 | -0.036444 | [-0.117795, +0.044906] | [-0.066413, -0.006475] |
| Adaptive local | 1–200 | -0.044784 | [-0.160822, +0.071255] | [-0.072989, -0.016578] |
| Adaptive Detached | 1–25 | -0.031367 | [-0.053810, -0.008925] | [-0.045211, -0.017524] |
| Adaptive Detached | 26–100 | -0.007163 | [-0.048483, +0.034157] | [-0.032250, +0.017924] |
| Adaptive Detached | 101–200 | -0.015788 | [-0.044154, +0.012578] | [-0.030640, -0.000936] |
| Adaptive Detached | 1–200 | -0.014501 | [-0.041013, +0.012011] | [-0.026837, -0.002165] |

| Excluded | Bytes | Feature | Adaptive local | Adaptive Detached |
| --- | ---: | ---: | ---: | ---: |
| Speech | 1–25 | +0.271749 | -0.037971 | -0.030021 |
| Speech | 26–100 | +0.213216 | -0.069826 | -0.010028 |
| Speech | 101–200 | +0.100918 | -0.045179 | -0.016309 |
| Speech | 1–200 | +0.164383 | -0.053521 | -0.015668 |
| ECG | 1–25 | +0.222328 | -0.021351 | -0.028080 |
| ECG | 26–100 | +0.198707 | -0.059665 | -0.009705 |
| ECG | 101–200 | +0.076586 | -0.038865 | -0.015619 |
| ECG | 1–200 | +0.140599 | -0.044476 | -0.014959 |
| EEG | 1–25 | +0.288601 | -0.002539 | -0.035786 |
| EEG | 26–100 | +0.202259 | +0.013517 | +0.010410 |
| EEG | 101–200 | +0.032627 | -0.005758 | -0.009476 |
| EEG | 1–200 | +0.128236 | +0.001873 | -0.005308 |
| Weather | 1–25 | +0.286388 | -0.022947 | -0.034609 |
| Weather | 26–100 | +0.178294 | -0.098767 | -0.011701 |
| Weather | 101–200 | +0.101954 | -0.047554 | -0.020998 |
| Weather | 1–200 | +0.153636 | -0.063683 | -0.019213 |
| Microscopy | 1–25 | +0.226732 | +0.008939 | -0.030936 |
| Microscopy | 26–100 | +0.202598 | -0.061609 | -0.006660 |
| Microscopy | 101–200 | +0.073566 | -0.042002 | -0.008114 |
| Microscopy | 1–200 | +0.141098 | -0.042987 | -0.010422 |
| Astronomy | 1–25 | +0.276388 | -0.040700 | -0.027762 |
| Astronomy | 26–100 | +0.224644 | -0.084156 | -0.009691 |
| Astronomy | 101–200 | +0.112256 | -0.041059 | -0.015384 |
| Astronomy | 1–200 | +0.174918 | -0.057175 | -0.014797 |
| Seismogram | 1–25 | +0.302464 | -0.016706 | -0.037493 |
| Seismogram | 26–100 | +0.229568 | -0.065297 | -0.009016 |
| Seismogram | 101–200 | +0.090806 | -0.030615 | -0.022187 |
| Seismogram | 1–200 | +0.169299 | -0.041882 | -0.019161 |
| Satellite | 1–25 | +0.231602 | -0.016374 | -0.029028 |
| Satellite | 26–100 | +0.195128 | -0.070648 | -0.009070 |
| Satellite | 101–200 | +0.115506 | -0.047380 | -0.016981 |
| Satellite | 1–200 | +0.159876 | -0.052230 | -0.015520 |
| Multilingual | 1–25 | +0.289574 | -0.038248 | -0.028587 |
| Multilingual | 26–100 | +0.233695 | -0.078392 | -0.009009 |
| Multilingual | 101–200 | +0.109892 | -0.029585 | -0.017023 |
| Multilingual | 1–200 | +0.178778 | -0.048970 | -0.015463 |

## Additional opportunity

Give Base plus Feature free hindsight fallback against the cheaper whole foreign Equal or Adaptive path on each of 144 visits. Divide the total saving by pooled column zero plus 5,504 + 51,200 / 65,536 bits per visit. Remove both charges and savings of excluded destinations. This comparison cannot authorize implementation.

| Excluded | Before bits | After bits | Saved bits | Charged bits | Extra % | Wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 129917.383829 | 129917.383829 | 0.000000 | 959383.373674 | 0.00000000 | 0 |
| Speech | 111850.292934 | 111850.292934 | 0.000000 | 848599.935965 | 0.00000000 | 0 |
| ECG | 119215.321189 | 119215.321189 | 0.000000 | 855360.183860 | 0.00000000 | 0 |
| EEG | 116709.349196 | 116709.349196 | 0.000000 | 853636.303554 | 0.00000000 | 0 |
| Weather | 117165.207672 | 117165.207672 | 0.000000 | 855451.426729 | 0.00000000 | 0 |
| Microscopy | 123977.978854 | 123977.978854 | 0.000000 | 857904.705136 | 0.00000000 | 0 |
| Astronomy | 114081.570859 | 114081.570859 | 0.000000 | 851599.430803 | 0.00000000 | 0 |
| Seismogram | 105865.959253 | 105865.959253 | 0.000000 | 845894.744296 | 0.00000000 | 0 |
| Satellite | 115269.390771 | 115269.390771 | 0.000000 | 854302.535180 | 0.00000000 | 0 |
| Multilingual | 115203.999902 | 115203.999902 | 0.000000 | 852317.723872 | 0.00000000 | 0 |

## Alignment

Squared norm of the unrounded mean displacement divided by mean squared displacement from initialization, for each panel. A zero denominator is undefined. Small values indicate geometric cancellation. The prediction comparisons change private compute and access to individual maps, so they cannot isolate destructive interference.

| Destination | Source | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | Foreign | 0.349634 | 0.334156 | 0.376657 | 0.309771 | 0.335901 | 0.305954 | 0.356457 | 0.325679 |
| Speech | Detached | 0.327228 | 0.300537 | 0.355081 | 0.289916 | 0.319319 | 0.260843 | 0.343839 | 0.281753 |
| Speech | Local | 0.768429 | 0.768429 | 0.768429 | 0.768429 | 0.768429 | 0.768429 | 0.768429 | 0.768429 |
| ECG | Foreign | 0.407651 | 0.360394 | 0.399982 | 0.338817 | 0.368526 | 0.321322 | 0.383417 | 0.352472 |
| ECG | Detached | 0.392845 | 0.315117 | 0.368777 | 0.309924 | 0.377194 | 0.292062 | 0.349964 | 0.325466 |
| ECG | Local | 0.668747 | 0.668747 | 0.668747 | 0.668747 | 0.668747 | 0.668747 | 0.668747 | 0.668747 |
| EEG | Foreign | 0.373053 | 0.370414 | 0.415422 | 0.349771 | 0.357188 | 0.336182 | 0.410670 | 0.365248 |
| EEG | Detached | 0.341127 | 0.339907 | 0.377828 | 0.317843 | 0.346337 | 0.290911 | 0.384485 | 0.333273 |
| EEG | Local | 0.594706 | 0.594706 | 0.594706 | 0.594706 | 0.594706 | 0.594706 | 0.594706 | 0.594706 |
| Weather | Foreign | 0.373634 | 0.384066 | 0.416790 | 0.341141 | 0.354800 | 0.339930 | 0.399276 | 0.372135 |
| Weather | Detached | 0.346481 | 0.339786 | 0.393059 | 0.318767 | 0.349252 | 0.302246 | 0.392180 | 0.329763 |
| Weather | Local | 0.597554 | 0.597554 | 0.597554 | 0.597554 | 0.597554 | 0.597554 | 0.597554 | 0.597554 |
| Microscopy | Foreign | 0.403880 | 0.399616 | 0.423411 | 0.364385 | 0.384068 | 0.357618 | 0.429212 | 0.396022 |
| Microscopy | Detached | 0.365454 | 0.375995 | 0.382783 | 0.343907 | 0.378965 | 0.312244 | 0.398845 | 0.350748 |
| Microscopy | Local | 0.753280 | 0.753280 | 0.753280 | 0.753280 | 0.753280 | 0.753280 | 0.753280 | 0.753280 |
| Astronomy | Foreign | 0.361745 | 0.359022 | 0.379480 | 0.329894 | 0.365064 | 0.320142 | 0.391780 | 0.352434 |
| Astronomy | Detached | 0.346232 | 0.329232 | 0.362111 | 0.315974 | 0.352080 | 0.289995 | 0.374177 | 0.327628 |
| Astronomy | Local | 0.790537 | 0.790537 | 0.790537 | 0.790537 | 0.790537 | 0.790537 | 0.790537 | 0.790537 |
| Seismogram | Foreign | 0.347549 | 0.349084 | 0.380918 | 0.334083 | 0.334124 | 0.337363 | 0.369364 | 0.338613 |
| Seismogram | Detached | 0.317260 | 0.302647 | 0.356865 | 0.306622 | 0.320964 | 0.286290 | 0.345436 | 0.295020 |
| Seismogram | Local | 0.917862 | 0.917862 | 0.917862 | 0.917862 | 0.917862 | 0.917862 | 0.917862 | 0.917862 |
| Satellite | Foreign | 0.392371 | 0.381910 | 0.408230 | 0.350823 | 0.366053 | 0.338154 | 0.408454 | 0.363183 |
| Satellite | Detached | 0.339654 | 0.330105 | 0.357291 | 0.329296 | 0.335082 | 0.291458 | 0.365766 | 0.322028 |
| Satellite | Local | 0.582916 | 0.582916 | 0.582916 | 0.582916 | 0.582916 | 0.582916 | 0.582916 | 0.582916 |
| Multilingual | Foreign | 0.367423 | 0.360564 | 0.390177 | 0.325204 | 0.342331 | 0.338204 | 0.379063 | 0.337647 |
| Multilingual | Detached | 0.329684 | 0.320453 | 0.371988 | 0.301931 | 0.343455 | 0.287912 | 0.364438 | 0.290831 |
| Multilingual | Local | 0.761729 | 0.761729 | 0.761729 | 0.761729 | 0.761729 | 0.761729 | 0.761729 | 0.761729 |

## Work and checks

Each group uses 1,024 historical bytes and existing training. Parameters requires one 288-byte map and 15,808 bytes of binary64 readouts. Equal and Adaptive each require eight maps (2,304 bytes), 126,464 bytes of readouts and eight width mixtures per tick, plus the final combination. Figures exclude temporary buffers, input history and mixture state. A query uses 204,800 width updates per ensemble versus 25,600 per parameter average. These are unmatched private costs and the tariff waives them.

Each reconstruction shares individual paths across rules, repeated seeds and local panels. Nine destinations × 17 groups × nine maps × 1,600 ticks × 16 widths gives 35,251,200 readout updates. Each pass prices 1,683 paths at three prefixes. All 244,800 Adaptive outputs were within one unit of their exact integer-product posterior means. The maximum rounded code discrepancy was 0. All Parameters hashes and prefixes matched the primary archive. See [reproduction and accounting](../REPRODUCE.md).
