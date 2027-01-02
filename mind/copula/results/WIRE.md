# Could probability rounding change the conclusion?

The conditional ceiling is **0.592496%** of the original charge. With one destination omitted the highest ceiling is 0.666594%. This [follow-up](../WIRE.md) uses the same queries and prices as the [ideal analysis](DIAGNOSTIC.md). It cannot change the decision.

Allow different fixed positive doubly stochastic tables and initial weights on each query. Retain the original private counts, rank bins and forecast clock. Allow one unit of error on the 65,536 grid for each member probability and one unit from the exact Bayesian mixture of these rounded members. The latter condition was checked by integer prefix products on all 129,600 archived mixture decisions across eight historical fits and the full fit in each home. For hypothetical tables the conclusion requires these same error limits.

| Home | Ideal floor, bits | Conservative wire floor, bits | Cap without home |
| --- | ---: | ---: | ---: |
| Speech | 1325.988042 | 1243.022969 | 0.666594% |
| ECG | 1069.766348 | 996.835690 | 0.665230% |
| EEG | 1150.889407 | 1070.627629 | 0.665528% |
| Weather | 888.384936 | 828.332867 | 0.653802% |
| Microscopy | 636.399419 | 596.237300 | 0.662787% |
| Astronomy | 963.016182 | 901.213999 | 0.529350% |
| Seismogram | 1520.813724 | 1376.984098 | 0.548876% |
| Satellite | 1051.397499 | 978.094614 | 0.527558% |
| Multilingual | 970.479819 | 907.888526 | 0.410955% |

## Derivation

Write δ = 1/65,536. For two probabilities a and b, (ab + δ)(1 + δ) exceeds (a + δ)(b + δ) by δ(1 − a)(1 − b). Induction gives the group allowance (P + δ)(1 + δ)^(k−1) for k bits of joint ideal probability P. The final partial group obeys the same inequality. Adding δ to P adds δ/8 to each normalized coefficient because the table entries sum to eight. Reuse the [ideal witnesses](DIAGNOSTIC.md) with these shifted coefficients, rounding the gradients upward by exact integer division. The tangent inequality still holds. Any negative relaxed floor yields zero when applying it to a proper probability path.

The ideal Bayesian likelihood of the rounded paths is their weighted average, bounded by its largest member. For its conditional probability x in [δ,1], x + δ ≤ (1 + δ) x^(15/16). Take logarithms and use convexity of log(exp(t) + δ) in t between log δ and zero. The proposed line bounds both endpoints. Each factor (1 + δ) over 1,600 bits costs less than 0.037 bits. Subtract 0.037 from the best relaxed floor, multiply by 15/16, subtract another 0.037 and allow 0.001 bit for tariff arithmetic. Round the result down to microbits and allow free fallback on each visit.

[Production](wire.json) used 33.43 CPU seconds and 33.52 elapsed seconds, including a replay of all 81 mixtures, 288 tangent calculations and the public input audit. The second private check repeats the calculation independently of the cached cells.
