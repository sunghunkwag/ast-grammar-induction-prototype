# Which edge decisions persist on the next fragment?

The [secondary check](../PERSISTENCE.md) freezes the width and constant action that minimize the first 200 bytes. At this width, fit a separate decision in each cell on the same support and carry it forward unchanged. Compare against retaining the constant on the next 200 bytes. A positive number is a saving. The original registration and decision remain unchanged.

| Criterion across all nine homes and each omission | Result |
| --- | --- |
| Retain at least half of a positive support gain | Fail |
| Foreign rule beats both the constant and historical local rule | Fail |
| Retain half with all widths weighted equally | Fail |

## Fixed-width comparison

All rows use the same frozen constant within a home. Query optimum uses future labels. The foreign average uses eight donor panels. The local rule trains on the same volume of destination history. The charged percentages use the original query denominator even for scaling support changes.

| Saving | Bits per byte | Charged percent | Drop one home, bits per byte | Drop one home, percent |
| --- | ---: | ---: | ---: | ---: |
| Fit on support | +0.148825 | +0.448189% | [+0.126305, +0.161229] | [+0.378469, +0.485984] |
| Support rule on query | +0.004065 | +0.012241% | [-0.007765, +0.016123] | [-0.023267, +0.048300] |
| Query optimum | +0.157895 | +0.475505% | [+0.143640, +0.175969] | [+0.432222, +0.527558] |
| Foreign | -0.058532 | -0.176271% | [-0.068730, -0.033471] | [-0.207538, -0.100345] |
| Local | -0.031125 | -0.093734% | [-0.042749, -0.023808] | [-0.128636, -0.071375] |
| Foreign over local | -0.027407 | -0.082537% | [-0.044271, -0.009663] | [-0.133681, -0.028970] |
| All widths fit | +0.173693 | +0.523081% | [+0.163979, +0.182879] | [+0.491610, +0.555510] |
| All widths forward | -0.005909 | -0.017795% | [-0.011594, -0.002762] | [-0.034760, -0.008312] |
| All widths optimum | +0.180252 | +0.542832% | [+0.175917, +0.188940] | [+0.527130, +0.573922] |

## Costs of resolving support ties

Query-active cells at the selected widths. Regret is excess loss over the query optimum. The last column gives the regret left even if a selector sees the query to resolve ties among support minimizers. All contributions use the same nine-home denominator in bits per byte.

| Support cell | Active | Forward saving | Regret | Regret with ideal ties |
| --- | ---: | ---: | ---: | ---: |
| Unseen | 39 | -0.004963 | +0.019022 | +0.000000 |
| Tied | 65 | +0.001929 | +0.023572 | +0.022100 |
| Unique | 143 | +0.007099 | +0.111236 | +0.111236 |
| All | 247 | +0.004065 | +0.153830 | +0.133337 |

## Each home and each omission

Rates are raw savings in bits per byte. Action is the constant selected on support. The five actions in order are marginal, winner, runner-up, nearest, and half blend.

| Home | Width | Action | Fit | Forward | Optimum | Foreign | Local | Foreign over local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 16 | Nearest | +0.096771 | +0.004940 | +0.205352 | +0.020992 | +0.031571 | -0.010579 |
| ECG | 16 | Nearest | +0.076859 | -0.092400 | +0.067261 | -0.105497 | -0.044704 | -0.060793 |
| EEG | 16 | Nearest | +0.270839 | +0.092136 | +0.271936 | -0.035199 | +0.061870 | -0.097069 |
| Weather | 32 | Half | +0.328981 | +0.098700 | +0.179260 | -0.076892 | -0.051859 | -0.025033 |
| Microscopy | 8 | Nearest | +0.049588 | -0.057407 | +0.013302 | -0.259024 | -0.089665 | -0.169359 |
| Astronomy | 8 | Half | +0.172740 | -0.025460 | +0.138459 | -0.044551 | -0.022237 | -0.022314 |
| Seismogram | 4 | Marginal | +0.059502 | -0.018669 | +0.117798 | -0.000508 | -0.002644 | +0.002136 |
| Satellite | 8 | Nearest | +0.101935 | -0.011650 | +0.234596 | -0.049159 | -0.078005 | +0.028846 |
| Multilingual | 8 | Half | +0.182207 | +0.046393 | +0.193093 | +0.023049 | -0.084452 | +0.107501 |

| Omit | Fit | Forward | Optimum | Foreign | Local | Foreign over local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.155331 | +0.003955 | +0.151963 | -0.068473 | -0.038962 | -0.029511 |
| ECG | +0.157820 | +0.016123 | +0.169224 | -0.052661 | -0.029428 | -0.023234 |
| EEG | +0.133573 | -0.006944 | +0.143640 | -0.061449 | -0.042749 | -0.018699 |
| Weather | +0.126305 | -0.007765 | +0.155225 | -0.056237 | -0.028533 | -0.027704 |
| Microscopy | +0.161229 | +0.011749 | +0.175969 | -0.033471 | -0.023808 | -0.009663 |
| Astronomy | +0.145835 | +0.007755 | +0.160325 | -0.060280 | -0.032236 | -0.028044 |
| Seismogram | +0.159990 | +0.006906 | +0.162907 | -0.065785 | -0.034685 | -0.031100 |
| Satellite | +0.154686 | +0.006029 | +0.148307 | -0.059704 | -0.025265 | -0.034439 |
| Multilingual | +0.144652 | -0.001226 | +0.153495 | -0.068730 | -0.024459 | -0.044271 |

## Foreign training panels

| Panel | Paired seeds | Foreign over constant, bits per byte | Charged percent | Foreign over local, bits per byte |
| ---: | --- | ---: | ---: | ---: |
| 1 | 1, 9 | -0.048950 | -0.147413% | -0.017825 |
| 2 | 2, 10 | -0.080783 | -0.243279% | -0.049658 |
| 3 | 3, 11 | -0.073479 | -0.221283% | -0.042354 |
| 4 | 4, 12 | -0.058136 | -0.175079% | -0.027011 |
| 5 | 5, 13 | -0.039107 | -0.117771% | -0.007982 |
| 6 | 6, 14 | -0.074102 | -0.223159% | -0.042977 |
| 7 | 7, 15 | -0.038239 | -0.115158% | -0.007114 |
| 8 | 8, 16 | -0.055462 | -0.167024% | -0.024337 |

The all-width sensitivity uses each width's own best support constant. Repeated seeds and widths supply no additional independent homes. The exercise operates on 288 paired width tables of 48 cells and five actions each. No new worker calls, fitting on raw streams or additional predictions.

[Calculation](../persistence.py) · [Price archive](paths.npz) · [Primary result](RESULTS.md)
