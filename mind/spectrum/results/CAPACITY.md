# What could a better population correction recover?

The fixed-factor wire ceiling is **1.151533%**, below the 2% threshold. These are upper bounds on savings using the answers. Only the [causal foreign fit](RESULTS.md) can authorize implementation.

Allow a separate best width on each whole query and free fallback to Base. Use the original denominator and remove destinations only from scoring. Count grants the correct earlier count at every complete word. Status grants only whether the word is unseen. In each case retain the unadjusted private word masses within the chosen class. For a partial tail grant the best conditional probability of its prefix. Fixed covers every constant table of factors in [128,32768] per width and query, retaining the population cells. It grants free count choice on a partial tail.

| Included | Count ideal | Count wire | Status ideal | Status wire | Fixed ideal | Fixed wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 12.469043% | 12.500408% | 0.751819% | 1.318932% | 0.480834% | 1.151533% |
| Omit Speech | 12.557903% | 12.591145% | 0.844944% | 1.418658% | 0.540393% | 1.294169% |
| Omit ECG | 12.877495% | 12.911301% | 0.842847% | 1.473832% | 0.539052% | 1.290957% |
| Omit EEG | 12.493499% | 12.525954% | 0.846665% | 1.485322% | 0.541494% | 1.296804% |
| Omit Weather | 12.505907% | 12.538098% | 0.677168% | 1.220859% | 0.510981% | 1.148446% |
| Omit Microscopy | 13.370139% | 13.402903% | 0.840379% | 1.474294% | 0.537473% | 1.287176% |
| Omit Astronomy | 12.340330% | 12.369483% | 0.727681% | 1.260555% | 0.450396% | 1.082161% |
| Omit Seismogram | 11.284642% | 11.312867% | 0.574576% | 1.047369% | 0.445848% | 0.928655% |
| Omit Satellite | 12.386942% | 12.418941% | 0.752011% | 1.288723% | 0.384208% | 1.017981% |
| Omit Multilingual | 12.385710% | 12.414103% | 0.657409% | 1.196582% | 0.376543% | 1.013743% |

## Construction

For each complete word, split ideal loss into identity given its cell and the negative log probability of the cell. Several counts can share one cell. The second term is convex in log factors. A numerical fit gives an integer witness. At that point enclose each derivative by integer division and minimize the tangent over the log factor box. The proof does not assume convergence. Log ratios use outward bounds at 10⁻¹² bit resolution.

To account for bit rounding, add δ = 1/65,536 to each group probability. Writing a for observed base mass, m for total base mass in the cell and T for total mass, the shifted loss is −log₂((a/m) 2^(−x) + δ) where x is the cell loss. Its chord on [0, log₂(1 + 256(T−m)/m)] is a lower bound by concavity. Use downward slopes and intercepts, including negative intercepts. Apply the same tangent check to the convex sum of weighted cell losses. Maximum complete-group gaps between witness and plane were 0.753808 bits for ideal loss and 0.283037 for the shifted chord objective. The latter excludes relaxation error from the chord and the remaining rounding allowance.

Keep the stronger of the fixed and count floors. Subtract 0.037 bits from shifted floors, multiply by 15/16 and subtract 0.038 including tariff tolerance as in the [wire derivation](../../copula/results/WIRE.md). Exact integer prefix likelihoods checked 129,600 posterior decisions within one wire unit. The hypothetical extension requires the same tolerance. The fixed bound leaves changing the factors online or changing the private masses open.

[Specification](../BOUND.md) · [Code](../capacity.py) · [Costs and coverage](FACTORS.md)
