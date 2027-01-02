# Does increasing confidence explain the regression?

The [post hoc diagnostic](../CONFIDENCE.md) **met the registered criterion**. The change in mean prefix loss was +0.159241 bits per byte. Varying effective training volume accounted for +0.167076 (104.92% of the change) and varying evidence for -0.007835. The test requires a positive increase with more than half attributable to volume, both overall and after every single destination omission.

## Evidence and effective volume

Rows give the number of evidence rounds r. Columns give the effective training volume s. Each round contributes two segments per donor. Band weights are 2s times the accumulated count plus r. Changing s keeps relative frequencies fixed before smoothing. Changing r at fixed volume can change both relative frequencies and the distribution of contexts. The diagonal reproduced all original forecast hashes and prefix charges. Lower loss is better.

| Evidence | Volume 1 | Volume 2 | Volume 3 | Volume 4 |
| --- | ---: | ---: | ---: | ---: |
| Round 1 | 5.764491 | 5.847506 | 5.902266 | 5.943364 |
| Round 2 | 5.767394 | 5.846606 | 5.898328 | 5.936866 |
| Round 3 | 5.764743 | 5.838733 | 5.886497 | 5.921911 |
| Round 4 | 5.768453 | 5.841786 | 5.888913 | 5.923732 |

## Learning curves by destination

Each rate gives equal weight to the 25, 100 and 200-byte prefix losses in bits per byte. Both curves reuse the same queries.

| Destination | Original R1 | R2 | R3 | R4 | Volume 1 at R1 | R2 | R3 | R4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 5.764491 | 5.846606 | 5.886497 | 5.923732 | 5.764491 | 5.767394 | 5.764743 | 5.768453 |
| Speech | 5.286570 | 5.554369 | 5.696305 | 5.793520 | 5.286570 | 5.290412 | 5.274106 | 5.266377 |
| ECG | 4.132119 | 4.328238 | 4.454690 | 4.561633 | 4.132119 | 4.141989 | 4.164005 | 4.183832 |
| EEG | 5.019750 | 5.218102 | 5.309922 | 5.420228 | 5.019750 | 4.997039 | 4.972987 | 4.980831 |
| Weather | 5.190174 | 5.133538 | 5.151259 | 5.157489 | 5.190174 | 5.133956 | 5.151674 | 5.153818 |
| Microscopy | 3.051437 | 3.090920 | 3.106126 | 3.152708 | 3.051437 | 3.100312 | 3.119122 | 3.165935 |
| Astronomy | 6.786055 | 6.881147 | 6.857924 | 6.827966 | 6.786055 | 6.849112 | 6.820922 | 6.790570 |
| Seismogram | 8.065810 | 8.058536 | 8.053202 | 8.051451 | 8.065810 | 8.061864 | 8.059024 | 8.057842 |
| Satellite | 6.627661 | 6.617994 | 6.615664 | 6.616046 | 6.627661 | 6.604433 | 6.600341 | 6.599606 |
| Multilingual | 7.720841 | 7.736608 | 7.733381 | 7.732545 | 7.720841 | 7.727429 | 7.720509 | 7.717268 |

## Attribution in bits per byte

The confidence effect averages the two changes from volume one to four at the first and last evidence sets. The evidence effect averages the corresponding changes of evidence at fixed endpoint volumes. These sum exactly to the original change before display rounding. A percentage can exceed 100% when the effects oppose each other. For a negative change the percentage describes a share of an improvement.

| Destination | R4 minus R1 | Confidence | Evidence | Confidence share |
| --- | ---: | ---: | ---: | ---: |
| Speech | +0.506950 | +0.548432 | -0.041482 | 108.18% |
| ECG | +0.429514 | +0.382478 | +0.047036 | 89.05% |
| EEG | +0.400478 | +0.468847 | -0.068369 | 117.07% |
| Weather | -0.032685 | +0.015714 | -0.048399 | -48.08% |
| Microscopy | +0.101271 | -0.013437 | +0.114708 | -13.27% |
| Astronomy | +0.041912 | +0.058628 | -0.016716 | 139.88% |
| Seismogram | -0.014358 | -0.005504 | -0.008855 | 38.33% |
| Satellite | -0.011614 | +0.030682 | -0.042297 | -264.17% |
| Multilingual | +0.011704 | +0.017845 | -0.006141 | 152.47% |

| Omitted destination | R4 minus R1 | Confidence | Evidence | Confidence share |
| --- | ---: | ---: | ---: | ---: |
| Speech | +0.115778 | +0.119407 | -0.003629 | 103.13% |
| ECG | +0.125457 | +0.140151 | -0.014694 | 111.71% |
| EEG | +0.129087 | +0.129355 | -0.000268 | 100.21% |
| Weather | +0.183232 | +0.185996 | -0.002764 | 101.51% |
| Microscopy | +0.166488 | +0.189640 | -0.023153 | 113.91% |
| Astronomy | +0.173907 | +0.180632 | -0.006725 | 103.87% |
| Seismogram | +0.180941 | +0.188649 | -0.007708 | 104.26% |
| Satellite | +0.180598 | +0.184125 | -0.003527 | 101.95% |
| Multilingual | +0.177683 | +0.185730 | -0.008047 | 104.53% |

## Dropping two destinations from the order analysis

These 36 overlapping omissions reuse the [support-selected comparisons](SEQUENCE.md). The three contrasts measure ideal savings per byte of complete displacements. Historical fits and representation choices stay fixed. Reversals require opposite signs compared with the nine-destination estimate. Exact zero counts as a tie.

| Measure | All | Omission range | Reversals | Ties | Reversed pairs |
| --- | ---: | ---: | ---: | ---: | --- |
| Foreign observed | +0.793826 | [+0.547594, +1.032962] | 0 | 0 | None |
| Foreign order advantage | +0.235842 | [+0.058663, +0.307600] | 0 | 0 | None |
| Foreign minus local advantage | +0.168435 | [+0.013167, +0.225148] | 0 | 0 | None |

The omissions are dependent sensitivity checks. They leave the original single-omission result and the eligibility decision unchanged. The confidence intervention identifies a property of these fixed forecasts. No setting was selected for deployment.

## Computation

Production used 13.47 CPU seconds in 13.49 elapsed seconds including the primary and sequence audits. The invocation reused 0 destination receipts. CPU includes their recorded costs. The crossing refits 36 tables and scores 144 mixtures of 32 representations, or 7,372,800 member codes, with no additional native training. The [archive](confidence.npz) stores query prefix prices and digests for all 16 cells per destination. The [receipt](confidence.json) lists pair omission values in the lexicographic order of destination indices.

[Code](../confidence.py) · [Tests](../../tests/test_displacement_confidence.py)
