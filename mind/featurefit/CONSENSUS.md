# Does averaging maps suppress the benefit of training through adaptation?

Supplementary ablation registered during the primary home run, before inspecting scores. The [main decision](SCREEN.md) remains unchanged. This analysis only prices combinations of existing frozen predictions. No optimization, additional learner, thresholds for implementation or new observations.

All maps start at the same weights and train independently. Two maps might move in different directions. Arithmetic averaging of the weights can then reduce their effect even if both maps are useful. Compare this hypothesis to the simpler explanation that the benefit comes from learning separate specializations and selecting one privately.

Use the same 200-byte queries, historical segment panels, 16 seeds and 9 homes. For each panel i reconstruct the eight individual Feature maps (one per donor) and their Detached counterparts from segment i. Also use the eight local Feature maps, the same in all panels. Compute each map's predictions on the query in isolation, with the same empty readouts and causal width mixture. Hold data volume constant at 1,024 historical bytes. Cross the three sources with the following rules.

* Parameters reproduces the original quantized mean map and all price prefixes.
* Equal averages the eight mixed wire codes before each outcome, rounding ties up once.
* Adaptive mixes the eight mixed codes by the common Bayesian rule, assigning equal initial weights. Only the previously priced outcomes may affect the weights. Check its final posterior means to within a code unit using exact integer products.

Report disjoint windows, full query, each exclusion and descriptive intervals over homes and historical panels. Show the cheapest individual complete path retrospectively as a separate diagnostic. Report the additional headroom of the Equal and Adaptive foreign trajectories together against Base plus Feature under the original tariff with free fallback. They do not enter the main comparison. They require up to eight maps, readout banks and width mixtures per visit. State footprint and compute separately. These costs prohibit inferring a matched native improvement.

Require positive savings by Adaptive foreign over the original Feature, Adaptive local and Adaptive Detached in both the full and last window, and under all single-destination omissions, to call the result consistent with useful specialization lost by parameter averaging. Separately check the same criterion for Equal. If a method beats only the parameter average, describe it as a within-foreign benefit. The comparison changes private compute and access to individual maps. No identification of destructive interference follows from this test alone.

Also quantify alignment. Subtract initialization from each quantized map. For each panel compare the squared norm of the exact mean displacement to the mean squared displacement before rounding the average, reporting the ratio as undefined for zero denominator. This statistic describes geometric cancellation. It cannot demonstrate a prediction benefit. Confirm the aggregate prices by a second implementation and retain hashes, costs, prefix totals and tests. Never export tick forecasts.
