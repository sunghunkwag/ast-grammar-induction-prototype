# Does sharing help specifically on repeats?

The [post hoc test](../PAIRING.md) **failed** the requirement for a loss on first appearances and a saving on repeats in all four comparisons and all home omissions. The weaker requirement that sharing help more on repeats **failed**. Neither result can promote Pulse.

## Matching within each home

Positive entries mean that Pulse used fewer bits per byte than Independent. The registered pooled event comparison in [the first analysis](DIAGNOSTIC.md) weights individual blocks equally. Here each eligible home gets one vote after averaging the eight paired forecasts. The contrast is the repeat benefit minus the first benefit. The intervals are descriptive Student 95% intervals over eligible homes. The last three columns give the full range after dropping one eligible home.

| Matching | Homes | First | Repeat | Contrast | Contrast 95% | Omit first | Omit repeat | Omit contrast |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All events | 8 | +0.01531 | +0.25384 | +0.23853 | [-0.1239803, +0.6010325] | [-0.10706, +0.07075] | [+0.12907, +0.37887] | [+0.10680, +0.30812] |
| First and second | 8 | +0.08674 | +0.08494 | -0.00180 | [-0.1072073, +0.1036105] | [-0.05276, +0.16274] | [-0.03296, +0.18585] | [-0.02225, +0.02312] |
| First and mean return | 8 | +0.08674 | +0.08245 | -0.00429 | [-0.1296060, +0.1210211] | [-0.05276, +0.16274] | [-0.04182, +0.18300] | [-0.02967, +0.02614] |
| Same 20 bytes | 8 | +0.06773 | +0.20842 | +0.14069 | [-0.0456995, +0.3270789] | [-0.03736, +0.14090] | [+0.09115, +0.29637] | [+0.07100, +0.17954] |

The first row compares all first events to all returns within the same home. The next two rows give each repeated identity one vote. They match the first appearance to the second or to all subsequent returns averaged together. The last row gives one vote to each aligned 20-byte bin containing both types. A dash means that home has no eligible comparison. Differences below are contrasts.

| Home | First | Repeats | Repeated identities | Mixed bins | All events | First and second | First and mean return | Same 20 bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 100 | 0 | 0 | 0 | — | — | — | — |
| ECG | 79 | 21 | 17 | 8 | +0.17501 | +0.11690 | +0.11235 | +0.16055 |
| EEG | 66 | 34 | 23 | 9 | +0.07634 | +0.14138 | +0.17333 | +0.07161 |
| Weather | 52 | 48 | 21 | 9 | -0.09460 | -0.05983 | -0.02438 | -0.13127 |
| Microscopy | 53 | 47 | 20 | 10 | +0.25528 | -0.15299 | -0.11094 | +0.22591 |
| Astronomy | 87 | 13 | 13 | 7 | -0.24863 | -0.17619 | -0.17619 | +0.03728 |
| Seismogram | 99 | 1 | 1 | 1 | +0.09061 | +0.13418 | +0.13418 | +0.03596 |
| Satellite | 68 | 32 | 12 | 6 | +0.49355 | -0.03593 | -0.21733 | +0.09698 |
| Multilingual | 49 | 51 | 13 | 9 | +1.16064 | +0.01809 | +0.07465 | +0.62851 |

120 distinct identities returned and 59 of 90 bins contained both event types. Repeats necessarily come later than their matched first occurrence. Earlier context and other simultaneous changes can differ. This analysis describes an association on spent queries.

## Could a better decision about sharing clear the gate?

Each percentage gives a charged upper bound after granting the judge the answers. Pair allows the two fixed trajectories Pulse and Independent. All allows all 13 new trajectories in the same paired panel. Columns give the number of bits between switches. The one-bit limit also covers rounded convex mixtures on these paths. A mixture cannot assign the realized bit more probability than the larger endpoint.

| Omitted | Pair every 16 | Pair every 4 | Pair every 1 | All every 16 | All every 4 | All every 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.8396098% | 3.4941312% |
| Speech | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.7232255% | 3.3117694% |
| ECG | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.9416332% | 3.6476113% |
| EEG | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.9234892% | 3.5597284% |
| Weather | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.8683855% | 3.5676716% |
| Microscopy | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.9392959% | 3.7886171% |
| Astronomy | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.8124391% | 3.3729356% |
| Seismogram | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.7901623% | 3.4931306% |
| Satellite | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.6125381% | 3.2057674% |
| Multilingual | 0.0000000% | 0.0000000% | 0.0000000% | 0.0000000% | 0.9425538% | 3.4958967% |

All experts keep their uninterrupted shadow states. The judge can instead fall back for the whole query to the best of 377 earlier alternatives. The bounds do not cover changed state updates, different emissions or switching into earlier alternatives during the query.

The [receipt](pairing.json) stores counts, paired means and price sums as whole bits plus integer remainders in units of 2⁻⁴⁹ bits. Two summations checked each of 432 selection prices. The judge checked 1,497,600 original wire predictions, subtracted one millionth of a bit per visit for pricing error and retained the original denominator. The calculation took 4.649 CPU seconds over 4.683 elapsed seconds. Public replay reconstructs comparisons from these aggregates. Private replay is needed to recover the matches.
