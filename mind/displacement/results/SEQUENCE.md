# Does the order of changes carry transferable information?

The foreign law **met the joint criterion** in this [secondary analysis](../SEQUENCE.md). For each historical panel and destination the foreign conditional law selected the lowest wire cost on earlier support. The local law used that same width and significance order. All predictions in the original experiment remain unchanged.

## Conditional savings in bits per byte

Positive values favor conditioning on the size of the last displacement over pooling the same fit across contexts. Order advantage is observed savings minus expected savings under a uniform random permutation. Each of the 72 panel and destination pairs has equal weight. The descriptive paired 95% t intervals use eight panel means. They share nine destinations and provide no estimate for unseen domains.

| Contrast | Mean | Panel 95% interval | Drop one home |
| --- | ---: | ---: | ---: |
| Foreign observed | +0.793826 | [+0.741044, +0.846607] | [+0.671236, +0.905848] |
| Foreign reordered | +0.557984 | [+0.504059, +0.611910] | [+0.408924, +0.705677] |
| Foreign order advantage | +0.235842 | [+0.228654, +0.243029] | [+0.116481, +0.269437] |
| Local observed | +0.593647 | [+0.592084, +0.595210] | [+0.383199, +0.877560] |
| Local reordered | +0.526241 | [+0.525480, +0.527001] | [+0.307295, +0.718516] |
| Local order advantage | +0.067406 | [+0.066201, +0.068611] | [-0.043402, +0.159044] |
| Foreign minus local advantage | +0.168435 | [+0.160966, +0.175904] | [+0.041127, +0.193533] |

The registered test requires each of these contrasts to remain positive with all destinations present and after each single omission.

* Foreign observed passed.
* Foreign order advantage passed.
* Foreign minus local advantage passed.

## Homes

| Homes | Foreign observed | Foreign reordered | Foreign order advantage | Local observed | Local reordered | Local order advantage | Foreign minus local advantage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | +1.536730 | +1.569649 | -0.032919 | +2.277230 | +2.277804 | -0.000574 | -0.032346 |
| ECG | +1.116889 | +1.102509 | +0.014380 | +2.024964 | +2.000937 | +0.024027 | -0.009647 |
| EEG | +1.482682 | +1.480390 | +0.002292 | +2.258352 | +2.228288 | +0.030064 | -0.027772 |
| Weather | +0.446724 | +0.365184 | +0.081540 | +0.022867 | -0.082613 | +0.105480 | -0.023940 |
| Microscopy | +1.774545 | +1.750467 | +0.024078 | +0.014850 | -0.029553 | +0.044403 | -0.020325 |
| Astronomy | +0.276034 | -0.016012 | +0.292046 | +0.011278 | -0.088715 | +0.099993 | +0.192053 |
| Seismogram | +0.016048 | -0.013178 | +0.029226 | -0.007926 | -0.023008 | +0.015083 | +0.014143 |
| Satellite | +0.597133 | -0.593595 | +1.190728 | +0.418864 | -0.535011 | +0.953876 | +0.236852 |
| Multilingual | -0.102353 | -0.623557 | +0.521204 | -1.677656 | -1.011961 | -0.665695 | +1.186899 |

## Historical panels

| Historical panels | Foreign observed | Foreign reordered | Foreign order advantage | Local observed | Local reordered | Local order advantage | Foreign minus local advantage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | +0.782069 | +0.558627 | +0.223442 | +0.595043 | +0.526318 | +0.068724 | +0.154718 |
| 2 | +0.767757 | +0.523661 | +0.244096 | +0.595043 | +0.526318 | +0.068724 | +0.175372 |
| 3 | +0.934493 | +0.694188 | +0.240304 | +0.592684 | +0.526739 | +0.065944 | +0.174360 |
| 4 | +0.784480 | +0.548412 | +0.236068 | +0.589803 | +0.524101 | +0.065702 | +0.170366 |
| 5 | +0.829486 | +0.602852 | +0.226633 | +0.592684 | +0.526739 | +0.065944 | +0.160689 |
| 6 | +0.746799 | +0.511546 | +0.235253 | +0.595043 | +0.526318 | +0.068724 | +0.166528 |
| 7 | +0.766051 | +0.534172 | +0.231878 | +0.595043 | +0.526318 | +0.068724 | +0.163154 |
| 8 | +0.739472 | +0.490414 | +0.249059 | +0.593836 | +0.527073 | +0.066764 | +0.182295 |

## Omitted destination

| Omitted destination | Foreign observed | Foreign reordered | Foreign order advantage | Local observed | Local reordered | Local order advantage | Foreign minus local advantage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | +0.700963 | +0.431526 | +0.269437 | +0.383199 | +0.307295 | +0.075904 | +0.193533 |
| ECG | +0.753443 | +0.489919 | +0.263524 | +0.414732 | +0.341904 | +0.072829 | +0.190695 |
| EEG | +0.707719 | +0.442683 | +0.265035 | +0.385559 | +0.313485 | +0.072074 | +0.192961 |
| Weather | +0.837213 | +0.582084 | +0.255129 | +0.664995 | +0.602347 | +0.062647 | +0.192482 |
| Microscopy | +0.671236 | +0.408924 | +0.262312 | +0.665997 | +0.595715 | +0.070282 | +0.192030 |
| Astronomy | +0.858550 | +0.629734 | +0.228816 | +0.666443 | +0.603110 | +0.063333 | +0.165483 |
| Seismogram | +0.891048 | +0.629379 | +0.261669 | +0.668844 | +0.594897 | +0.073947 | +0.187722 |
| Satellite | +0.818412 | +0.701932 | +0.116481 | +0.615495 | +0.658897 | -0.043402 | +0.159883 |
| Multilingual | +0.905848 | +0.705677 | +0.200171 | +0.877560 | +0.718516 | +0.159044 | +0.041127 |

## Selected representations

H reads most significant first. L reads least significant first. The number gives the width in bits. Ties favor smaller widths and then H. All support prices are in the [archive](sequence.npz) as integer units of 2⁻⁴⁹ bits.

| Home | Panel 1 | Panel 2 | Panel 3 | Panel 4 | Panel 5 | Panel 6 | Panel 7 | Panel 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | H16 | H16 | H16 | H16 | H16 | H16 | H16 | H16 |
| ECG | H16 | H16 | H16 | H16 | H16 | H16 | H16 | H16 |
| EEG | H16 | H16 | H16 | H16 | H16 | H16 | H16 | H16 |
| Weather | L16 | L16 | L16 | L16 | L16 | L16 | L16 | L16 |
| Microscopy | H8 | H8 | H8 | H8 | H8 | H8 | H8 | H8 |
| Astronomy | H8 | H8 | H8 | H8 | H8 | H8 | H8 | H8 |
| Seismogram | H2 | H2 | L2 | L10 | L2 | H2 | H2 | L12 |
| Satellite | H8 | H8 | H8 | H8 | H8 | H8 | H8 | H8 |
| Multilingual | H8 | H8 | H8 | H8 | H8 | H8 | H8 | H8 |

## Calculation and cost

The query calculation uses ideal log probabilities over complete displacements. It excludes the first group and any unfinished tail. Each sum divides by the number of complete changes times the width in bytes. The uniform likelihood within the same band cancels between conditional and marginal laws.

For N changes, each particular event is first with probability 1/N. Each ordered pair of distinct events is adjacent with probability 1/N. If a band occurs n times and m events induce a given context, its expected count there is n × (m − I + Z) / N. I marks events in this band that induce that context and Z marks the initial context zero. This preserves frequencies, including repeated events. The expectation is calculated analytically with the query disclosed. It cannot qualify a predictor or change the original gate.

Production used 9.94 CPU seconds in 9.98 elapsed seconds, including a primary audit and 0 reused destination records. CPU includes recorded work for reused destinations. The full analysis scores 2,304 support paths over 3,686,400 wire codes. It uses 72 paired query comparisons and no new native steps. The public audit reconstructs the comparisons from aggregate counts and prices. The private audit also replays the support forecasts and extracts query counts again.

[Receipt](sequence.json) · [Code](../sequence.py) · [Tests](../../tests/test_displacement_sequence.py)
