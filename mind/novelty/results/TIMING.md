# Do historical probabilities identify the ordering of events?

The foreign comparison with uniform assignments **failed**. The stronger comparison against local assignment probabilities **failed**. Both [criteria](../TIMING.md) require positive conditional savings on the first-appearance node and the return nodes in aggregate and after every single destination omission.

At the [support-selected width](EVENTS.md), condition on the observed number of left outcomes for each node. Holding encountered contexts fixed, multiply each trial's right code plus its left code times z. The coefficient of the observed degree divided by 256 raised to the trial count gives the probability of that total. Divide the original assignment probability by this count probability. This removes any common log odds offset per node. Uniform assignment costs log₂ of the binomial coefficient. Empty and one-sided branches contribute zero.

The last three rows compare local cost minus foreign cost. The assignment and count components sum to the total branch difference before rounding. Units are raw bits per complete byte. The intervals summarize eight paired historical panels. These contrasts hold the trial design fixed, even though changing an earlier event can alter the design itself. Observed totals are used only in this retrospective calculation.

## First appearances

11,480 eligible branch decisions, 3,998 left outcomes.

| Contrast | Savings | Panel 95% | Drop one home |
| --- | ---: | ---: | ---: |
| Foreign vs uniform assignment | +0.036965 | [+0.029064, +0.044865] | [+0.026452, +0.043177] |
| Local vs uniform assignment | +0.055216 | [+0.052058, +0.058374] | [+0.027939, +0.074239] |
| Foreign vs local, assignment | -0.018251 | [-0.023935, -0.012568] | [-0.032488, -0.001487] |
| Foreign vs local, count | -0.013242 | [-0.020268, -0.006217] | [-0.023284, -0.009209] |
| Foreign vs local, total | -0.031494 | [-0.038588, -0.024399] | [-0.052090, -0.012831] |

| Home | Foreign vs uniform assignment | Local vs uniform assignment | Foreign vs local, assignment | Foreign vs local, count | Foreign vs local, total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | -0.001328 | -0.096967 | +0.095640 | +0.037634 | +0.133274 |
| ECG | +0.005959 | +0.030880 | -0.024920 | -0.042336 | -0.067256 |
| EEG | +0.121069 | +0.273433 | -0.152364 | -0.023830 | -0.176194 |
| Weather | +0.024439 | +0.042057 | -0.017618 | -0.045510 | -0.063128 |
| Microscopy | +0.034891 | +0.055068 | -0.020176 | -0.040473 | -0.060650 |
| Astronomy | +0.081752 | +0.020342 | +0.061410 | -0.018013 | +0.043397 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | -0.017812 | -0.017812 |
| Satellite | -0.012736 | +0.132126 | -0.144862 | -0.035932 | -0.180794 |
| Multilingual | +0.078634 | +0.040005 | +0.038629 | +0.067091 | +0.105719 |

| Panel | Foreign vs uniform assignment | Local vs uniform assignment | Foreign vs local, assignment | Foreign vs local, count | Foreign vs local, total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.022587 | +0.051499 | -0.028912 | -0.008889 | -0.037801 |
| 2 | +0.035776 | +0.058747 | -0.022971 | -0.003134 | -0.026105 |
| 3 | +0.031773 | +0.051872 | -0.020099 | -0.004255 | -0.024354 |
| 4 | +0.044603 | +0.058747 | -0.014143 | -0.011406 | -0.025549 |
| 5 | +0.038291 | +0.051872 | -0.013581 | -0.023870 | -0.037451 |
| 6 | +0.049529 | +0.058747 | -0.009218 | -0.010526 | -0.019744 |
| 7 | +0.027312 | +0.051499 | -0.024187 | -0.018948 | -0.043135 |
| 8 | +0.045848 | +0.058747 | -0.012899 | -0.024910 | -0.037809 |

## Returns

14,352 eligible branch decisions, 7,510 left outcomes.

| Contrast | Savings | Panel 95% | Drop one home |
| --- | ---: | ---: | ---: |
| Foreign vs uniform assignment | +0.003066 | [-0.004920, +0.011052] | [-0.019510, +0.013925] |
| Local vs uniform assignment | +0.090126 | [+0.087010, +0.093242] | [+0.038857, +0.103675] |
| Foreign vs local, assignment | -0.087060 | [-0.095666, -0.078454] | [-0.098659, -0.058367] |
| Foreign vs local, count | -0.143493 | [-0.171892, -0.115095] | [-0.164849, -0.107855] |
| Foreign vs local, total | -0.230553 | [-0.258193, -0.202913] | [-0.262913, -0.199186] |

| Home | Foreign vs uniform assignment | Local vs uniform assignment | Foreign vs local, assignment | Foreign vs local, count | Foreign vs local, total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.000429 | -0.000545 | +0.000973 | +0.027355 | +0.028328 |
| ECG | -0.012535 | -0.018269 | +0.005735 | +0.000638 | +0.006373 |
| EEG | +0.105246 | +0.217442 | -0.112196 | -0.087074 | -0.199270 |
| Weather | +0.183677 | +0.500277 | -0.316600 | -0.101964 | -0.418564 |
| Microscopy | -0.031300 | +0.021583 | -0.052883 | -0.428605 | -0.481488 |
| Astronomy | -0.083803 | +0.026795 | -0.110598 | -0.342318 | -0.452916 |
| Seismogram | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| Satellite | -0.064567 | +0.039212 | -0.103780 | -0.083250 | -0.187029 |
| Multilingual | -0.069549 | +0.024638 | -0.094187 | -0.276223 | -0.370410 |

| Panel | Foreign vs uniform assignment | Local vs uniform assignment | Foreign vs local, assignment | Foreign vs local, count | Foreign vs local, total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.008372 | +0.089801 | -0.081429 | -0.079655 | -0.161085 |
| 2 | -0.005053 | +0.093077 | -0.098130 | -0.136474 | -0.234604 |
| 3 | +0.010854 | +0.084549 | -0.073695 | -0.159049 | -0.232744 |
| 4 | +0.016144 | +0.093077 | -0.076933 | -0.164025 | -0.240958 |
| 5 | -0.000656 | +0.084549 | -0.085205 | -0.142191 | -0.227396 |
| 6 | +0.009478 | +0.093077 | -0.083599 | -0.194411 | -0.278009 |
| 7 | -0.011937 | +0.089801 | -0.101738 | -0.118978 | -0.220716 |
| 8 | -0.002671 | +0.093077 | -0.095748 | -0.153166 | -0.248913 |

[Calculation](../timing.py) · [Coverage and compute](EVENTS.md)
