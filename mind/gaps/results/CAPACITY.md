# What could a better return clock recover?

The fixed-factor wire ceiling is **1.009684%**, below the 2% threshold. These are upper bounds on savings using the answers. Only the [causal foreign fit](RESULTS.md) can authorize implementation.

Allow a separate best width on each whole query and free fallback to Base. Use the original denominator and remove destinations only from scoring. Cell grants the correct clock cell at every complete word. Status grants only whether the word has appeared at least twice. In each case retain the unadjusted private word masses within the chosen class. For a partial tail grant the best conditional probability of its prefix. Fixed covers every constant table of factors in [128,32768] per width and query, retaining the registered cells. It grants free cell choice on a partial tail. In the fixed relaxation, the factor for counts zero and one is also free. Unlike the exact count used in the identity test, a cell can separate equal counts and combine different counts.

| Included | Cell ideal | Cell wire | Status ideal | Status wire | Fixed ideal | Fixed wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 12.559388% | 12.591830% | 0.639277% | 1.178674% | 0.394581% | 1.009684% |
| Omit Speech | 12.627079% | 12.659964% | 0.719067% | 1.325789% | 0.443830% | 1.135706% |
| Omit ECG | 12.959588% | 12.994030% | 0.716378% | 1.320830% | 0.442171% | 1.131458% |
| Omit EEG | 12.691789% | 12.726093% | 0.718038% | 1.308507% | 0.443195% | 1.134080% |
| Omit Weather | 12.720561% | 12.752159% | 0.593061% | 1.114075% | 0.328894% | 0.923360% |
| Omit Microscopy | 13.480019% | 13.513466% | 0.714647% | 1.317639% | 0.441102% | 1.128725% |
| Omit Astronomy | 12.402883% | 12.436094% | 0.547516% | 1.053199% | 0.348332% | 0.918451% |
| Omit Seismogram | 11.603800% | 11.633111% | 0.633649% | 1.076190% | 0.382797% | 0.901114% |
| Omit Satellite | 12.103528% | 12.135404% | 0.570864% | 1.045515% | 0.370372% | 0.900005% |
| Omit Multilingual | 12.426377% | 12.457233% | 0.538848% | 1.043010% | 0.349884% | 0.911444% |

## Construction

For each complete word, split ideal loss into identity given its cell and the negative log probability of the cell. Several counts can share one cell. The second term is convex in log factors. A numerical fit gives an integer witness. At that point enclose each derivative by integer division and minimize the tangent over the log factor box. The proof does not assume convergence. Log ratios use outward bounds at 10⁻¹² bit resolution.

To account for bit rounding, add δ = 1/65,536 to each group probability. Writing a for observed base mass, m for total base mass in the cell and T for total mass, the shifted loss is −log₂((a/m) 2^(−x) + δ) where x is the cell loss. Its chord on [0, log₂(1 + 256(T−m)/m)] is a lower bound by concavity. Use downward slopes and intercepts, including negative intercepts. Apply the same tangent check to the convex sum of weighted cell losses. Maximum complete-group gaps between witness and plane were 1.041222 bits for ideal loss and 0.796888 for the shifted chord objective. The latter excludes relaxation error from the chord and the remaining rounding allowance.

Keep the stronger of the fixed and cell floors. Subtract 0.037 bits from shifted floors, multiply by 15/16 and subtract 0.038 including tariff tolerance as in the [wire derivation](../../copula/results/WIRE.md). Exact integer prefix likelihoods checked 129,600 posterior decisions within one wire unit. The hypothetical extension requires the same tolerance. The fixed bound leaves changing the factors online or changing the private masses open.

[Protocol](../SCREEN.md) · [Convex certificate](../../spectrum/BOUND.md) · [Code](../capacity.py) · [Costs and coverage](FACTORS.md)
