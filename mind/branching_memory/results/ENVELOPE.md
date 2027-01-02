# How much can perfect rule selection save over the private mixture?

**At most 0.075034%** of the original charge on these nine queries. Even the more conservative count floor gives 0.617663% of the mandatory program and step charge alone. This falls below 2%. The [gate](RESULTS.md) is unchanged. All results here are explanatory.

## Which comparator mattered?

Each row keeps the original denominator and free fallback on every visit. The first three entries give hindsight savings from adding the cheapest full mask, using successively larger reference sets. The last row bounds possible savings against the complete Base. It may be loose because another reference can already beat Private.

| Reference | Bits | Charged savings | Drop one home |
| --- | ---: | ---: | ---: |
| Previous 0–113 | 0.0000000 | 0.0000000000% | [0.0000000000%, 0.0000000000%] |
| With fixed branches 0–116 | 0.0000000 | 0.0000000000% | [0.0000000000%, 0.0000000000%] |
| With Private 0–117, primary | 0.0000000 | 0.0000000000% | [0.0000000000%, 0.0000000000%] |
| Upper bound from Private alone | 720.1440000 | 0.0750337072% | [0.0744979254%, 0.0756221526%] |

## Why adaptive histories still have a ceiling

Take each causal rule's sequence of wire probabilities on the observed query. Every rule may change its own memory at every step. The ideal online Bayesian mixture starting with equal weights assigns the arithmetic mean of the 16 joint likelihoods to the entire sequence. This follows by cancellation of consecutive posterior normalizers. Any single member can therefore beat that ideal mixture by at most log₂(16) = 4 bits. This includes a member chosen after disclosure.

For every bit we checked the actual Private output against the exact posterior using integer prefix products. If p is Private’s wire code assigned to the outcome, the ideal assigned code is at most p + 1. The rounding allowance is the least integer k with ∏(p + 1) ≤ 2ᵏ ∏p over the query. The cap adds k and 0.001 bit of tariff tolerance to four bits. Each observed row below applies to all 16 seeds sharing its query. Slack is the minimum observed code above the floor.

| Home | Slack | Allowance, bits | Cap, bits | Private loss | Best member loss |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speech | 3 | 1 | 5.001 | 1119.10716 | 1116.78132 |
| ECG | 3 | 1 | 5.001 | 641.23193 | 639.16298 |
| EEG | 3 | 1 | 5.001 | 918.32361 | 918.24676 |
| Weather | 3 | 1 | 5.001 | 823.93808 | 822.93520 |
| Microscopy | 3 | 1 | 5.001 | 643.02304 | 640.56168 |
| Astronomy | 3 | 1 | 5.001 | 1238.10429 | 1235.23388 |
| Seismogram | 3 | 1 | 5.001 | 1590.83818 | 1590.34550 |
| Satellite | 3 | 1 | 5.001 | 1300.78251 | 1297.34026 |
| Multilingual | 3 | 1 | 5.001 | 1431.44994 | 1428.14363 |

## Conditional bound at this horizon

At bit t, each position in any profile has fewer than max(1, ⌊t/2⌋) preceding updates because the first group is neutral and the narrowest group has two bits. The half counts bound the unrounded probability of either outcome from below. Convex averaging preserves the minimum. We allow three wire units for rounding and check p ≥ ⌊32768 / max(1, ⌊t/2⌋)⌋ − 3 on every observed tick.

For any 1,600-bit query satisfying this floor and the posterior tolerance the rounding allowance is at most 30 bits. Thus one of 16 members can save at most 34.001 bits, whereas even a zero raw pooled loss requires 110.095625 bits per visit on average. With the same conditions, selecting among K members against their uniform mixture would require log₂ K ≥ 80.094625 before counting raw pooled loss. This necessary condition does not predict success. Enlarging an enumerable menu also increases work.

A mechanism producing a new prediction outside the parallel bank or changing history in ways absent from every member evades this particular argument. The bound makes no claim about the cost of a practical implementation or generalization to other horizons. The private comparator has access only to earlier outcomes.

Costs are included in the [diagnostic](DIAGNOSTIC.md), including 14,400 additional posterior checks, 230,400 private mixture terms and 23,400 private prefix prices. Public replay recomputes the caps and comparisons. Checking the actual wire inequalities requires the original streams.

[Design](../ENVELOPE.md) · [Code](../envelope.py) · [Receipt](diagnostic.json)
