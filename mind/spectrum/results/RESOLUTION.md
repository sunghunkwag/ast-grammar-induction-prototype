# How much does knowing the next count reveal?

The two-bit width alone gives an ideal count ceiling of 12.469043% of the charge, equivalent to 96.293% of Base prediction cost. It has the lowest count floor in 9 of nine destinations. Using the earlier support widths gives 4.262664% of the charge.

This is a post hoc summary of the [capacity evidence](CAPACITY.md). When the four two-bit words have different previous counts, knowing the count identifies the entire next word. A large answer-conditioned ceiling does not say how accurately a causal system can anticipate the answer. Even at a width chosen before the query, the calculation still discloses the count and grants free fallback.

The first row lets every query choose a width separately for each relaxation. The next uses the historical Spectrum fit's width chosen on support per panel. The remaining rows impose one common width. All columns except the last divide by the original charged denominator. The last divides the same ideal count savings by Base prediction cost with program and step charges excluded. These are upper bounds on savings, in percent.

| Width | Count ideal | Count wire | Status ideal | Status wire | Fixed ideal | Fixed wire | Count ideal / Base |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Best separately | 12.469043 | 12.500408 | 0.751819 | 1.318932 | 0.480834 | 1.151533 | 96.292858 |
| Chosen on support | 4.262664 | 4.739369 | 0.690342 | 1.255462 | 0.406033 | 1.014458 | 32.918651 |
| 2 | 12.469043 | 12.500408 | 0.000000 | 0.142851 | 0.000000 | 0.159458 | 96.292858 |
| 3 | 11.192253 | 11.303375 | 0.000000 | 0.124746 | 0.003196 | 0.172989 | 86.432783 |
| 4 | 9.708560 | 9.912512 | 0.030089 | 0.193227 | 0.088268 | 0.258701 | 74.974881 |
| 5 | 6.020860 | 6.421786 | 0.034295 | 0.197300 | 0.049409 | 0.228617 | 46.496417 |
| 6 | 3.953596 | 4.484671 | 0.152282 | 0.308096 | 0.008672 | 0.195835 | 30.531856 |
| 7 | 1.208827 | 1.647986 | 0.241611 | 0.392290 | 0.000000 | 0.167947 | 9.335229 |
| 8 | 4.119395 | 4.686349 | 0.603063 | 1.110457 | 0.384751 | 0.898134 | 31.812248 |
| 9 | 0.104470 | 0.355043 | 0.071583 | 0.235752 | 0.000000 | 0.104355 | 0.806773 |
| 10 | 0.000000 | 0.165211 | 0.000000 | 0.163078 | 0.000000 | 0.088585 | 0.000000 |
| 11 | 0.000000 | 0.135558 | 0.000000 | 0.128330 | 0.000000 | 0.092496 | 0.000000 |
| 12 | 0.000000 | 0.193889 | 0.000000 | 0.118058 | 0.000000 | 0.096277 | 0.000000 |
| 13 | 0.000000 | 0.119429 | 0.000000 | 0.119391 | 0.000000 | 0.103210 | 0.000000 |
| 14 | 0.000000 | 0.158125 | 0.000000 | 0.158085 | 0.000000 | 0.145135 | 0.000000 |
| 15 | 0.000000 | 0.184004 | 0.000000 | 0.184004 | 0.000000 | 0.183957 | 0.000000 |
| 16 | 0.312172 | 1.006867 | 0.148756 | 0.604111 | 0.025772 | 0.389190 | 2.410763 |
| 17 | 0.000000 | 0.333872 | 0.000000 | 0.333872 | 0.000000 | 0.333859 | 0.000000 |

## Ideal floors with count access

Each loss is in bits for one 200-byte query. Break tied minima by the smaller width.

| Destination | Best width | Best floor | Width 2 | Width 8 | Width 16 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 2 | 15.566572 | 15.566572 | 789.834539 | 802.952970 |
| ECG | 2 | 10.083883 | 10.083883 | 589.787965 | 574.597228 |
| EEG | 2 | 22.779187 | 22.779187 | 669.339905 | 1021.518929 |
| Weather | 2 | 24.215715 | 24.215715 | 594.457744 | 658.627190 |
| Microscopy | 2 | 18.097967 | 18.097967 | 145.484240 | 508.618228 |
| Astronomy | 2 | 50.711550 | 50.711550 | 388.941808 | 992.291795 |
| Seismogram | 2 | 60.508145 | 60.508145 | 1280.577347 | 1635.158029 |
| Satellite | 2 | 25.952233 | 25.952233 | 468.207004 | 874.396777 |
| Multilingual | 2 | 57.446830 | 57.446830 | 326.541473 | 1042.082382 |

The analysis reuses the published microbit bounds with no new fits or predictions. [Code](../resolution.py) · [Cost and reproduction](../REPRODUCE.md)
