# How much could a better transition matrix save?

The mean integer upper bound is **88.556 bits per 200 bytes**, or **1.329591%** of the original charge. This excludes a 2% saving on these queries under ideal width averaging against uniform quartiles. This [secondary calculation](../CAPACITY.md) holds the adaptive ranks, histogram and within-group probabilities fixed. It permits any transition law in the registered four by four family, even a different one for every width and query chosen after disclosure. It uses unrounded probabilities. The [primary decision](RESULTS.md) has a different reference and retains wire rounding.

## Ideal mixture over widths

The uniform column is loss in bits for the whole query. Wire minus ideal measures the actual Static rounding difference, including the width mixture. The fitted gain uses a matrix optimized for each width separately, with fallback to uniform. The numerical limit averages the individual probability upper bounds before converting to bits. The conservative integer limit takes the largest individual ceiling. Positive gains mean savings.

| Home | Uniform | Wire minus ideal | Fitted gain | Numerical limit | Integer limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 1034.109468 | -0.002734 | 21.327966 | 21.327973 | 58.000000 |
| ECG | 774.720606 | -0.007806 | 60.947345 | 60.947364 | 77.000000 |
| EEG | 931.650479 | -0.023202 | 25.195206 | 25.195218 | 67.000000 |
| Weather | 932.392546 | 0.024875 | 27.124774 | 27.124785 | 85.000000 |
| Microscopy | 599.841304 | 0.001093 | 31.425787 | 31.443313 | 329.000000 |
| Astronomy | 1077.802924 | -0.002964 | 15.638396 | 15.638425 | 44.000000 |
| Seismogram | 1608.675210 | 0.000659 | 23.809678 | 24.311166 | 39.000000 |
| Satellite | 1195.174450 | 0.001764 | 63.881640 | 63.881663 | 64.000000 |
| Multilingual | 1536.896519 | -0.298710 | 22.362894 | 22.362904 | 34.000000 |
| Mean | 1076.807056 | -0.034114 | 32.412632 | 32.470312 | 88.555556 |

## Relative to the same original charges

Each home has one query repeated 16 times. The original charge includes pooled loss, program bits and step costs on the retained homes. The last column divides only by 5,504 program bits per visit.

| Omit | Mean ceiling in bits | Original charge | Program only |
| --- | ---: | ---: | ---: |
| None | 88.555556 | 1.329591% | 1.608931% |
| Speech | 92.375000 | 1.388607% | 1.678325% |
| ECG | 90.000000 | 1.344741% | 1.635174% |
| EEG | 91.250000 | 1.367930% | 1.657885% |
| Weather | 89.000000 | 1.331497% | 1.617006% |
| Microscopy | 58.500000 | 0.873854% | 1.062863% |
| Astronomy | 94.125000 | 1.414749% | 1.710120% |
| Seismogram | 94.750000 | 1.433740% | 1.721475% |
| Satellite | 91.625000 | 1.377182% | 1.664698% |
| Multilingual | 95.375000 | 1.437669% | 1.732831% |

## Single-width sensitivity

Choose by largest integer ceiling or smallest ideal uniform loss, with smaller widths first. Gap is the numerical upper estimate less the achieved gain in bits. Both selections use answers.

| Choice | Home | Width | Achieved | Numerical upper | Gap | Ceiling |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Largest ceiling | Speech | 8 | 57.772363 | 57.772916 | 0.000554 | 58 |
| Largest ceiling | ECG | 8 | 76.834227 | 76.835633 | 0.001407 | 77 |
| Largest ceiling | EEG | 4 | 66.711020 | 66.711068 | 0.000048 | 67 |
| Largest ceiling | Weather | 8 | 84.707150 | 84.707183 | 0.000033 | 85 |
| Largest ceiling | Microscopy | 4 | 328.682920 | 328.682974 | 0.000054 | 329 |
| Largest ceiling | Astronomy | 4 | 43.742938 | 43.842507 | 0.099569 | 44 |
| Largest ceiling | Seismogram | 30 | 38.855626 | 38.855635 | 0.000009 | 39 |
| Largest ceiling | Satellite | 8 | 63.881640 | 63.881663 | 0.000023 | 64 |
| Largest ceiling | Multilingual | 29 | 33.683839 | 33.683848 | 0.000009 | 34 |
| Best static | Speech | 16 | 21.327966 | 21.327973 | 0.000007 | 22 |
| Best static | ECG | 16 | 60.947345 | 60.947364 | 0.000019 | 61 |
| Best static | EEG | 16 | 25.195206 | 25.195218 | 0.000013 | 26 |
| Best static | Weather | 16 | 27.124774 | 27.124785 | 0.000011 | 28 |
| Best static | Microscopy | 8 | 31.425787 | 31.443313 | 0.017526 | 32 |
| Best static | Astronomy | 8 | 15.638396 | 15.638425 | 0.000029 | 16 |
| Best static | Seismogram | 2 | 23.960294 | 24.461789 | 0.501496 | 25 |
| Best static | Satellite | 8 | 63.881640 | 63.881663 | 0.000023 | 64 |
| Best static | Multilingual | 24 | 22.362894 | 22.362904 | 0.000010 | 23 |

## Why the integer limit holds

The first group is fixed. For a later group, multiply the last span's quartile membership by the four probabilities of the observed current prefix. Their outer product A gives a likelihood proportional to ⟨A,M⟩ for a transition matrix M. Clear the common denominator. The [integer reconstruction](../group.py) checks chronology, memberships and each observed group likelihood against the primary implementation.

Let C be any strictly positive fitted matrix. Write N for the number of later groups. The likelihood ratio of M to C is a product of N ratios ⟨A,M⟩/⟨A,C⟩. By the arithmetic–geometric mean inequality the product is at most their mean raised to N. To maximize that mean, sum A/⟨A,C⟩ over groups, take the largest entry of each row, sum those four maxima and divide by N. Rounding each coefficient up on a 2⁻⁴⁰ grid preserves the inequality. Multiply by C's exact likelihood ratio to uniform and compare integer products with powers of two. The ceiling applies even when the numerical optimizer has not converged.

The mixture likelihood ratio is a weighted average of the individual ratios, weighted by the uniform model's likelihood at each width. The maximum single-width ratio therefore bounds the mixture. This does not constrain changes to rank order, observation probabilities or the number of states. The observed rounding difference at uniform is a sensitivity check only.

## Independent replay

Reconstructed 44,595 groups including partial groups. The 288 optimizations used 73,728 matrix updates with 11,342,592 group likelihood evaluations. The replay checked 460,800 width predictions through exact cumulative totals, 68,636,304 joint likelihood terms and all 144 Static query digests. No new training data, worker steps or support choices. Including primary verification this took 4.200 CPU seconds and 4.212 elapsed seconds.

The [aggregate receipt](capacity.json) permits an offline arithmetic check and report regeneration. Recreating the integer products needs the verified home streams. [Calculation](../capacity.py) · [Tests](../../tests/test_span_capacity.py)
