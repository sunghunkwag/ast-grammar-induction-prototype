# Does keeping every supported suffix length help?

The normalized comparison **failed**. The expanded wire ceiling was at least 2% in one or more comparisons. The [exploratory test](../DEPTHS.md) reuses the original queries. No choice here can qualify a learner.

## Conditional upper bounds

Give the judge the better code for each answer, the best width, and free fallback to Base. At each position the endpoints are the unconditional change rate at that position and the estimate after the longest supported suffix. All adds each shorter supported suffix. Ideal uses the best member likelihood. Wire allows [one unit of final mixing error](../CAPACITY.md).

| Omit | Endpoints ideal | Endpoints wire | All ideal | All wire |
| --- | ---: | ---: | ---: | ---: |
| None | 1.278390% | 1.332767% | 2.210672% | 2.260812% |
| Speech | 1.132457% | 1.185927% | 2.051638% | 2.100930% |
| ECG | 1.331135% | 1.387254% | 2.331434% | 2.383006% |
| EEG | 1.242016% | 1.296918% | 2.196345% | 2.246909% |
| Weather | 1.379907% | 1.434510% | 2.328311% | 2.378603% |
| Microscopy | 1.429054% | 1.489840% | 2.471210% | 2.527260% |
| Astronomy | 1.275279% | 1.328838% | 2.185647% | 2.235069% |
| Seismogram | 1.145584% | 1.196040% | 1.948824% | 1.995629% |
| Satellite | 1.135670% | 1.188036% | 2.064169% | 2.112314% |
| Multilingual | 1.431171% | 1.484214% | 2.312919% | 2.361955% |

## Where did the savings come from?

Fix each panel's width on earlier support. For each outcome take its largest probability over available depths. These two maxima can sum to more than one. Normalizing them before observing the bit gives a valid distribution. Maximum savings equal normalized savings plus the increase in log total mass. Benefits and harms partition normalized savings by the sign of the change in the realized probability. All costs use bits per byte of the entire window.

Positive normalized savings favor the complete depth set. Require them on the full query and last 100 bytes including every omission. Intervals use paired historical panels on shared queries. Averaging equally over homes and panels does not supply new independent observations.

| Window | Term | Mean | Panel 95% | Drop one home |
| --- | --- | ---: | ---: | ---: |
| Full | Maximum savings | +0.181283 | [+0.181283, +0.181283] | [+0.159565, +0.203944] |
| Full | Extra log mass | +0.177966 | [+0.177966, +0.177966] | [+0.157971, +0.200212] |
| Full | Normalized savings | +0.003317 | [+0.003317, +0.003317] | [+0.001456, +0.008800] |
| Full | Benefits | +0.077649 | [+0.077649, +0.077649] | [+0.068423, +0.087356] |
| Full | Harms | -0.074332 | [-0.074332, -0.074332] | [-0.083624, -0.066661] |
| 1–25 | Maximum savings | +0.117454 | [+0.117454, +0.117454] | [+0.105189, +0.132136] |
| 1–25 | Extra log mass | +0.106895 | [+0.106895, +0.106895] | [+0.095767, +0.120257] |
| 1–25 | Normalized savings | +0.010560 | [+0.010560, +0.010560] | [+0.008528, +0.011931] |
| 1–25 | Benefits | +0.055211 | [+0.055211, +0.055211] | [+0.048894, +0.062112] |
| 1–25 | Harms | -0.044651 | [-0.044651, -0.044651] | [-0.050233, -0.039178] |
| 26–100 | Maximum savings | +0.204032 | [+0.204032, +0.204032] | [+0.178396, +0.229536] |
| 26–100 | Extra log mass | +0.199338 | [+0.199338, +0.199338] | [+0.173808, +0.224256] |
| 26–100 | Normalized savings | +0.004694 | [+0.004694, +0.004694] | [+0.002335, +0.008578] |
| 26–100 | Benefits | +0.090170 | [+0.090170, +0.090170] | [+0.078160, +0.101442] |
| 26–100 | Harms | -0.085476 | [-0.085476, -0.085476] | [-0.096161, -0.073571] |
| 101–200 | Maximum savings | +0.180179 | [+0.180179, +0.180179] | [+0.155092, +0.202701] |
| 101–200 | Extra log mass | +0.179705 | [+0.179705, +0.179705] | [+0.157755, +0.202168] |
| 101–200 | Normalized savings | +0.000474 | [+0.000474, +0.000474] | [-0.002662, +0.008817] |
| 101–200 | Benefits | +0.073868 | [+0.073868, +0.073868] | [+0.064146, +0.083102] |
| 101–200 | Harms | -0.073395 | [-0.073395, -0.073395] | [-0.082569, -0.066808] |

## How often do intermediate depths matter?

Percent of bit positions. Expansion counts bits for which some intermediate suffix assigned a higher probability to the indicated outcome than both endpoints did. Benefit and harm use normalized probabilities.

| Window | Zero | One | Either | Benefit | Harm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full | 15.9375% | 15.5625% | 27.2569% | 14.7083% | 12.5486% |
| 1–25 | 7.1111% | 6.5556% | 12.5556% | 7.0556% | 5.5000% |
| 26–100 | 15.5370% | 15.6852% | 27.3519% | 14.8333% | 12.5185% |
| 101–200 | 18.4444% | 17.7222% | 30.8611% | 16.5278% | 14.3333% |

## Full by home and panel

| Home | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.355030 | +0.337930 | +0.017100 | +0.151463 | -0.134363 |
| ECG | +0.116686 | +0.111697 | +0.004989 | +0.057611 | -0.052622 |
| EEG | +0.247986 | +0.233461 | +0.014525 | +0.100793 | -0.086268 |
| Weather | +0.256413 | +0.242981 | +0.013433 | +0.110573 | -0.097140 |
| Microscopy | +0.042833 | +0.024627 | +0.018206 | +0.019652 | -0.001446 |
| Astronomy | +0.118129 | +0.109495 | +0.008634 | +0.054267 | -0.045633 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Satellite | +0.303577 | +0.310068 | -0.006491 | +0.129210 | -0.135701 |
| Multilingual | +0.190894 | +0.231438 | -0.040544 | +0.075276 | -0.115819 |

| Panel | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |
| 2 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |
| 3 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |
| 4 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |
| 5 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |
| 6 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |
| 7 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |
| 8 | +0.181283 | +0.177966 | +0.003317 | +0.077649 | -0.074332 |

## 1–25 by home and panel

| Home | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.206994 | +0.180183 | +0.026811 | +0.098966 | -0.072155 |
| ECG | +0.056573 | +0.042113 | +0.014460 | +0.034420 | -0.019961 |
| EEG | +0.093756 | +0.081572 | +0.012184 | +0.039794 | -0.027610 |
| Weather | +0.133867 | +0.113997 | +0.019870 | +0.064306 | -0.044436 |
| Microscopy | +0.014272 | +0.011727 | +0.002546 | +0.004280 | -0.001734 |
| Astronomy | +0.140436 | +0.140852 | -0.000416 | +0.061255 | -0.061670 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Satellite | +0.195617 | +0.195921 | -0.000304 | +0.088133 | -0.088437 |
| Multilingual | +0.215575 | +0.195690 | +0.019885 | +0.105742 | -0.085857 |

| Panel | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |
| 2 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |
| 3 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |
| 4 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |
| 5 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |
| 6 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |
| 7 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |
| 8 | +0.117454 | +0.106895 | +0.010560 | +0.055211 | -0.044651 |

## 26–100 by home and panel

| Home | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.369922 | +0.367343 | +0.002579 | +0.168715 | -0.166136 |
| ECG | +0.096569 | +0.087940 | +0.008629 | +0.048409 | -0.039781 |
| EEG | +0.299436 | +0.275874 | +0.023562 | +0.130352 | -0.106790 |
| Weather | +0.262034 | +0.253542 | +0.008491 | +0.112915 | -0.104424 |
| Microscopy | +0.042053 | +0.026313 | +0.015740 | +0.017297 | -0.001557 |
| Astronomy | +0.118701 | +0.114617 | +0.004084 | +0.054731 | -0.050646 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Satellite | +0.409121 | +0.403585 | +0.005537 | +0.186254 | -0.180717 |
| Multilingual | +0.238453 | +0.264830 | -0.026377 | +0.092860 | -0.119237 |

| Panel | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |
| 2 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |
| 3 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |
| 4 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |
| 5 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |
| 6 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |
| 7 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |
| 8 | +0.204032 | +0.199338 | +0.004694 | +0.090170 | -0.085476 |

## 101–200 by home and panel

| Home | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.380870 | +0.355307 | +0.025564 | +0.151648 | -0.126084 |
| ECG | +0.146803 | +0.146911 | -0.000108 | +0.070310 | -0.070418 |
| EEG | +0.247956 | +0.239623 | +0.008333 | +0.093873 | -0.085540 |
| Weather | +0.282835 | +0.267305 | +0.015530 | +0.120383 | -0.104853 |
| Microscopy | +0.050558 | +0.026588 | +0.023970 | +0.025260 | -0.001290 |
| Astronomy | +0.112123 | +0.097814 | +0.014309 | +0.052173 | -0.037864 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Satellite | +0.251409 | +0.268467 | -0.017058 | +0.096696 | -0.113754 |
| Multilingual | +0.149055 | +0.215331 | -0.066275 | +0.054471 | -0.120747 |

| Panel | Maximum savings | Extra log mass | Normalized savings | Benefits | Harms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |
| 2 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |
| 3 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |
| 4 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |
| 5 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |
| 6 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |
| 7 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |
| 8 | +0.180179 | +0.179705 | +0.000474 | +0.073868 | -0.073395 |

## Verification and cost

Two independent searches over 230,400 positions each, one using context dictionaries and one directly scanning earlier changes, agreed on all four extremes. All 144 endpoint loss floors matched the free-action archive exactly. Logs use outward enclosures in trillionths of a bit. No new native steps or observations were used. The [receipt](depths.json) records 42.188 CPU seconds in 42.247 elapsed seconds including the public input checks. [Calculation](../depths.py)
