# Can a better graph search rescue this representation?

Register during the primary run before reading its outcome. Use only the [same spent queries](SCREEN.md). The first test separates graph choice from the family’s expressive limits. The second checks whether free generation order reduces the training objective and whether that improvement survives disclosure. Neither test changes the original gate.

## A bound over every legal structure

Give the judge the answers and allow **any fixed legal graph per width**, separately per query, with any fixed initial distribution over widths. This includes unseen graphs and all policies of the registered form whose final mixed probability is within one wire unit of the exact posterior mean. Keep private conditional counts, rounding, group alignment and posterior updates fixed. Exclude graph changes during a query, altered conditional probability rules and adaptive routing. Keep free whole-query fallback to the original 338 options, denominator and omissions.

For each complete group at width w the probability P of the realized assignment is the product of the conditional factors of the graph. With ideal marginalization it is also the product of probabilities in disclosure order, even with late parents. For a factor with realized numerator k out of 64, set its price in units of 2⁻¹² bits to 6 × 4096 minus ceil(log₂(k⁴⁰⁹⁶)). Compute the ceiling exactly by integer bit length. Sum these lower prices as x in bits. Minimize their sum by the registered graph search, separately unrestricted and restricted to earlier parents. Incomplete last groups get free predictions. Also give a separate ideal illustration allowing the unrestricted graph to change every group, with the same counters for all child and parent choices. These ideal figures do not account for wire rounding.

To enclose actual wire loss, let W be the product of issued width probabilities for the realized outcomes. A single rounding or endpoint clip increases probability by at most 2⁻¹⁶. Expanding the product gives

    W ≤ P + c,    c = (1 + 2⁻¹⁶)ʷ − 1
    −log₂ W ≥ F(x),    F(x) = −log₂(2⁻ˣ + c).

F is increasing and concave. Let U be the ceiling of the sum of the largest lower price per child over all admissible parent choices in that group. It is an integer from 1 to 6w. A chord from 0 to U implies

    F(x) ≥ −1/4096 + a x,    a = floor(256 F(U)) / (256 U).

Here F(0) ≥ −1/4096 for all seven widths. For an integer M with M/2¹⁶ʷ = 2⁻ᵁ + c, the slope numerator equals 256 × 16w minus ceil(log₂(M²⁵⁶)). Round each node price times a down in 2⁻¹² bit units. Sum over groups and minimize by exact subset search before subtracting one such unit per group. This is a lower bound for every graph at that width. Check against an independent computation with a different graph optimizer and all 135 actual foreign trajectories.

Take the least of the seven wire bounds. Exact likelihood mixing telescopes to a convex combination of complete width likelihoods and so cannot cost less than this minimum. If the exact mixed price at a tick is y, then 0 ≤ y ≤ 16. The final rounding can improve it by at most log₂(1 + 2ʸ⁻¹⁶), bounded above by 1/32768 + y/16 by convexity between the endpoints. Therefore multiply the minimum by 15/16 and subtract 1600/32768 bits. Subtract another 0.000001 bit per query for judge rounding. Use exact fractions for all charges. Report all widths and omit each destination once. A wire upper bound under 2% rules out meeting the gate just by changing fixed graphs or initial width weights in this class. A larger bound is inconclusive.

## What does access to later parents change?

Use the eight paired foreign fits per destination. Compare Factor against Ordered and Strip. Count edges to earlier and later parents. Compute the savings in the registered 2⁻²⁰-bit fitting objective per complete target bit on the training segments and separately on the spent query. Normalize at each width by all complete ticks, then give widths equal weight. Disclose the final mixed 200-byte savings per raw bit separately. Compare both structural effects overall and after each destination omission. Require a strict improvement against both controls in all three measures under all omissions for a positive result. Give descriptive paired 95% Student intervals across the nine home means and eight historical panels. Never feed query statistics or hindsight decisions to a predictor. Publish only aggregated scores, counts, bound certificates and digests.
