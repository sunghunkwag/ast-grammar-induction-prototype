# Does the gate improve the use of correctly bound examples?

This secondary question is registered during the [primary screen](SCREEN.md), before looking at any outcomes. It cannot change the primary decision. Use only the same nine queries and eight historical panels. Treat each pair of seed copies as a single path. Reuse the frozen parameters and examples. Add no training or model selection.

For every home and panel cross two interventions on the 16 width forecasts. Index 0 uses the original Set network, 1 rotates the labels as in Shuffle, 2 zeros the last eight parameters as in Ungated, and 3 does both. Each path keeps the original private outcome counts. Reconstruct all four banks independently from raw bits. Cross current forecasts from row i with width weights updated using only earlier outcomes under column j. For each of the 16 cells round once as in the registered mixture. Validate the first three diagonal streams against the primary digests and prices. Compare the two engines exactly and check mixture codes against integer likelihood products within one code. Retain only aggregate prices and hashes.

For any four costs c in bits per byte report the following contrasts.

* Binding benefit with gate on equals c₁ − c₀.
* Binding benefit with gate off equals c₃ − c₂.
* Gate benefit on correctly bound examples equals c₂ − c₀.
* Interaction equals (c₁ − c₀) − (c₃ − c₂). A positive value means correct binding helps more with the gate active.

Use diagonal cells first. Repeat using the original Set history for all four rows to isolate the change in current forecasts. The diagonal contrast minus that fixed-history contrast measures the remainder from width reallocation under this reference. It depends on the reference. Report costs, paired effects, two-sided descriptive 95% Student intervals over nine home means and eight panel means, and the range of leave-one-home-out means for bytes 1–25, 26–100, 101–200 and 1–200. Hold donor panels fixed under omission.

Support the narrow hypothesis only if binding with the gate on, the gate benefit and the interaction are all strictly positive in both the first and last windows under both diagonal and fixed-history comparisons, including every omission. Otherwise identify the failed contrasts. This diagnostic cannot establish generalization, growth across generations or superiority over equally trained local policies. Shared data and multiple comparisons make it exploratory.
