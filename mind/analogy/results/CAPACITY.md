# What could better transformation weights recover?

The fixed-factor wire ceiling is **0.779723%**, below the 2% threshold. These are upper bounds on savings using the answers. Only the [causal foreign fit](RESULTS.md) can authorize implementation.

Allow a separate best width on each whole query and free fallback to Base. Use the original denominator and remove destinations only from scoring. Cell grants the correct proposal cell at every complete word. Status grants only whether a buffered change proposed the word. In each case retain the unadjusted private word masses within the chosen class. For a partial tail grant the best conditional probability of its prefix. Fixed covers every constant table of factors in [128,32768] per width and query, retaining the registered cells. It grants free cell choice on a partial tail. The fixed relaxation gives any allowed factor to unproposed values as a single class.

| Included | Cell ideal | Cell wire | Status ideal | Status wire | Fixed ideal | Fixed wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 6.442342% | 6.890455% | 0.379000% | 1.057742% | 0.180141% | 0.779723% |
| Omit Speech | 6.269625% | 6.706844% | 0.428486% | 1.080105% | 0.203662% | 0.789683% |
| Omit ECG | 6.888869% | 7.304233% | 0.424921% | 1.129645% | 0.201968% | 0.849699% |
| Omit EEG | 6.588912% | 7.040601% | 0.426334% | 1.133429% | 0.202639% | 0.877102% |
| Omit Weather | 6.582505% | 7.040234% | 0.424355% | 1.131298% | 0.201699% | 0.873031% |
| Omit Microscopy | 6.936261% | 7.414699% | 0.423754% | 1.182644% | 0.201413% | 0.871795% |
| Omit Astronomy | 6.341437% | 6.792081% | 0.331268% | 0.990160% | 0.128480% | 0.679531% |
| Omit Seismogram | 5.796049% | 6.232345% | 0.314728% | 0.923907% | 0.204362% | 0.740319% |
| Omit Satellite | 6.235579% | 6.689207% | 0.306577% | 0.957123% | 0.123550% | 0.637638% |
| Omit Multilingual | 6.330369% | 6.782105% | 0.329614% | 0.988957% | 0.153514% | 0.697157% |

## Construction

For each complete word, split ideal loss into identity given its cell and the negative log probability of the cell. Several values can share one cell. The second term is convex in log factors. A numerical fit gives an integer witness. At that point enclose each derivative by integer division and minimize the tangent over the log factor box. The proof does not assume convergence. Log ratios use outward bounds at 10⁻¹² bit resolution.

To account for bit rounding, add δ = 1/65,536 to each group probability. Writing a for observed base mass, m for total base mass in the cell and T for total mass, the shifted loss is −log₂((a/m) 2^(−x) + δ) where x is the cell loss. Its chord on [0, log₂(1 + 256(T−m)/m)] is a lower bound by concavity. Use downward slopes and intercepts, including negative intercepts. Apply the same tangent check to the convex sum of weighted cell losses. Maximum complete-group gaps between witness and plane were 2.086568 bits for ideal loss and 4.292070 for the shifted chord objective. The latter excludes relaxation error from the chord and the remaining rounding allowance.

Keep the stronger of the fixed and cell floors. Subtract 0.037 bits from shifted floors, multiply by 15/16 and subtract 0.038 including tariff tolerance as in the [wire derivation](../../copula/results/WIRE.md). Exact integer prefix likelihoods checked 129,600 posterior decisions within one wire unit. The hypothetical extension requires the same tolerance. The fixed bound leaves changing the factors online or changing the private masses open.

[Protocol](../SCREEN.md) · [Convex certificate](../../spectrum/BOUND.md) · [Code](../capacity.py) · [Costs and coverage](FACTORS.md)
