# Does the objective used to fit a growth rule explain its transfer?

Register during the [primary run](SCREEN.md), before inspecting results. A backward stop decision can be locally optimal but miss a better combination of stops. And minimizing a sum over widths gives a poorly predicting width as much weight as a good one. The actual recipient continuously reweights widths. Test these two possible sources of regret without adding any new action, input, donor, query or opportunity gate.

## Three fits

Use exactly the 72 historical segments from the primary run. For each of the nine destinations and eight distinct donor panels keep the original eight training segments. Again exclude the destination. Reuse the resulting fits for the second cycle of paired seeds. All ties in the two joint fits favor the smallest mask. Prices use the exact 2⁻⁴⁹-bit units and wide sums.

* Stage uses the original backward rule.
* Joint minimizes the same sum of losses over all widths and segments by trying every one of the 4,096 common masks.
* Mixture minimizes the sum of actual wire costs of the online width mixture over those same segments by trying the same 4,096 masks.

Compare all three under both historical objectives. Evaluate every fitted mask with the online mixture, separately on support and query, without ever selecting by either. Also fit Mixture with the eight historical segments from the destination alone. Compare with never adding, the private threshold, historical local and this matched local search. Record whether each rule and actual query prediction path changed. Show means for the 25, 100 and 200-byte prefixes and disjoint windows. Check historical prices and all original segment bins. Independently check the retrospective mixture winners from the primary run on all 18 fragments.

## Diagnostic criterion

Use bits per byte saved by Mixture over Stage. For an objective mismatch to be a credible explanation of lost transfer, require positive mean in-sample mixture savings, at least half of that rate on the subsequent 200 query bytes, positive mean on the last 100 alone, and positive query advantage over matched local search. Require all nine single-destination omissions to preserve the sign of the whole-query advantage over Stage. Show eight paired panel intervals, per-destination differences, and how much Joint alone changes the results. These are descriptive, dependent observations. Report nonpositive savings even if one method wins its own training objective.

Reuse only the registered home data. Generate forecasts from prefixes and transfer only stop decisions. Group identical action vectors when repricing. Count actual evaluated vectors, widths, training, evaluation and search separately and retain a compact price certificate for public recomputation. Compare the previous growth rounds only as registered in the primary run. This secondary diagnosis cannot authorize native training, alter the primary threshold or support a claim about unseen domains.
