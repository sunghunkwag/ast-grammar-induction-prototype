# Can changing the proposed pairs rescue the model?

**Excluded.** Even the bound falls below 2%. The best constructed fixed width saved 1.437658% and the mixture saved 1.362591%. The better of those two savings gives a feasible lower estimate of **1.437658%**. The assignment relaxation certifies at most **1.467877%** charged savings in the enlarged class. Comparisons use exact fractions before rounding.

This [exploratory calculation](../MATCHING.md) followed the [acceptance](VETO.md) and [order](ORDER.md) diagnostics. It allows every context, even an unobserved one, to pair with any other at its width or stay separate. Choices can use all answers. The common reference is the cheapest whole query from columns 0–69 with free fallback on every visit. The denominator is pooled raw loss plus 144 × (5,504 + 51,200 / 65,536) bits. Search is free in this comparison. No witness can enter a learner or change the [primary decision](RESULTS.md).

## Loss on each destination

Loss is measured in bits per byte before fallback. Base averages the cheapest whole query in columns 0–69 at each seed. Separate chooses the cheapest width with no merging. Proposed chooses the cheapest width after perfect acceptance decisions restricted to the [previous proposals](VETO.md). Fixed uses the best constructed trajectory across widths. Mixed uses all 32 constructed trajectories with uniform starting weights. Floor gives a lower bound on fixed member loss before the mixture rounding allowance.

| Home | Base | Separate | Proposed | Fixed | Width | Mixed | Floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 4.566536 | 4.732327 | 4.563392 | 4.115464 | 16 | 4.140463 | 4.111242 |
| ECG | 2.704542 | 2.852953 | 2.734672 | 2.517218 | 16 | 2.542217 | 2.511022 |
| EEG | 3.977352 | 4.083371 | 3.982404 | 3.556456 | 16 | 3.581456 | 3.551022 |
| Weather | 4.492990 | 4.704022 | 4.591391 | 3.775742 | 32 | 3.800743 | 3.771753 |
| Microscopy | 2.632238 | 2.655878 | 2.597251 | 2.460216 | 8 | 2.485217 | 2.459777 |
| Astronomy | 5.064539 | 5.149056 | 5.066565 | 4.740986 | 32 | 4.765711 | 4.731531 |
| Seismogram | 7.844462 | 8.105926 | 8.026195 | 6.647814 | 32 | 6.672813 | 6.645373 |
| Satellite | 6.516751 | 6.770768 | 6.599272 | 5.811867 | 32 | 5.836779 | 5.804870 |
| Multilingual | 5.951899 | 7.248501 | 7.109516 | 5.824592 | 28 | 5.849528 | 5.818407 |

## Sensitivity to leaving out one destination

Each row drops all 16 visits to the named home and recomputes the charge. These are exact sensitivities to the nine familiar streams. Repeating a bank at 16 seeds does not provide independent evidence for new domains.

| Home omitted | Fixed savings | Mixed savings | Upper bound | Compared with 2% |
| --- | ---: | ---: | ---: | --- |
| Speech | 1.447769% | 1.372719% | 1.478296% | Excluded |
| ECG | 1.537484% | 1.462893% | 1.567086% | Excluded |
| EEG | 1.457557% | 1.382587% | 1.487596% | Excluded |
| Weather | 1.345145% | 1.270236% | 1.375701% | Excluded |
| Microscopy | 1.544703% | 1.470040% | 1.576488% | Excluded |
| Astronomy | 1.497114% | 1.421890% | 1.525699% | Excluded |
| Seismogram | 1.176940% | 1.101275% | 1.208391% | Excluded |
| Satellite | 1.357000% | 1.281656% | 1.386585% | Excluded |
| Multilingual | 1.572074% | 1.496878% | 1.601911% | Excluded |

## What the feasible constructions recover

Each of the 1,728 combinations of home, width and block receives three feasible solutions. Proposed accepts only profitable original pairs. Greedy scans all positive edges by decreasing gain with lexicographic tie breaking. Cycle optimizes over edges from cycles of a maximizing directed assignment. The witness takes the highest gain within each block. Unique wins count strict wins over the other two constructions. These sums over widths describe the search and do not measure the savings of a single predictor.

| Construction | Gain over separate in bits | Blocks tied or best | Unique wins |
| --- | ---: | ---: | ---: |
| Proposed | 12,500.9634 | 0 | 0 |
| Greedy | 53,771.6117 | 92 | 14 |
| Cycle | 55,937.3662 | 1,714 | 1,636 |

Together the witnesses saved 55,938.9652 bits across widths. The relaxed gain ceiling was 56,148.4761 bits. The remaining 209.5109 bits include upward rounding, the relaxation and any suboptimal construction. They need not be attainable.

Cycles count directed cycles of length at least three. Odd counts only odd cycles among them. Pairs count the selected undirected pairs in the witnesses. Width gap sums the difference between feasible and lower prices over the 32 widths. Best gap compares their separate minima over widths. Wire is the extra integer rounding allowance for Bayesian averaging. All three gap and allowance columns are in bits per 200-byte query.

| Home | Cycles | Odd | Pairs | Width gap | Best gap | Wire |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 580 | 332 | 6,062 | 22.341417 | 0.844328 | 1 |
| ECG | 612 | 327 | 5,963 | 26.195219 | 1.239164 | 1 |
| EEG | 633 | 345 | 5,905 | 23.065040 | 1.086830 | 1 |
| Weather | 645 | 314 | 5,894 | 21.271274 | 0.797813 | 1 |
| Microscopy | 684 | 319 | 5,967 | 22.056182 | 0.087692 | 1 |
| Astronomy | 594 | 346 | 5,958 | 24.739244 | 1.891025 | 1 |
| Seismogram | 508 | 279 | 6,255 | 21.436501 | 0.488351 | 1 |
| Satellite | 546 | 298 | 6,215 | 23.947915 | 1.399403 | 1 |
| Multilingual | 525 | 299 | 6,220 | 24.458125 | 1.237026 | 1 |

## Why the bound holds

At width s, each of 4s contexts retains its own history. Sharing changes the two endpoints’ predictions for one block. The underlying counts used after the block are invariant to that choice. Disjoint pairs have disjoint affected ticks, so savings add within each block and across blocks. The first 256 ticks always use separate counts.

Each undirected saving uses exact wire charges in units of 2⁻⁴⁹ bit. Replace negative gains with zero and round upward to multiples of 2⁻²⁰ bit. Any matching embeds in a permutation by swapping its paired endpoints and fixing every unpaired vertex. Its directed objective is at least twice the actual matching gain. Longer permutation cycles enlarge the feasible set. In particular, an odd cycle can make the relaxation strict.

For a rounded matrix A, integer row and column prices obey u[i] + v[j] ≥ A[i,j] for every entry. Summing along any permutation bounds its objective by the sum of all row and column prices. Equality on the proposed assignment certifies optimality in the relaxation. Subtract half this certificate from each width’s separate cost to bound its loss from below. Use the minimum over widths. The feasible prices come from repricing the constructed forecasts.

Inside a Bayesian width mixture the exact predictive probabilities telescope to a weighted average of complete path probabilities. Even allowing arbitrary starting weights, this cannot exceed the largest path probability. At a tick let m be the smallest integer code assigned to the observation under any width or possible partner, including staying separate. An output within one wire unit of the exact posterior can increase the assigned probability by a factor of at most 1 + 1/m. We subtract the integer ceiling of the base-two log of the product of these factors once per query and a further 0.001 bit for judge precision.

The bound covers disjoint pairs at the six fixed boundaries with unchanged counts and estimator. It excludes different contexts, timing, state updates, overlapping groups, non-Bayesian reweighting and numerical implementations outside the one-unit allowance.

## Computation and verification

The replay used 31.99 CPU and 18.20 elapsed seconds with SciPy 1.17.0. The compressed archive occupies 130,001 bytes. The last invocation reused 0 of nine home receipts. CPU includes all reused measurements. Elapsed time covers the final invocation. The primary experiment and other diagnostics have separate receipts. This calculation uses the original nine queries and adds no native training.

* The fresh primary bank produced 2,304,000 member codes. Original pairing used 770,688 proposal windows, 3,577,271 candidate edges and 48,961 proposals. There were 740,448 validation ticks including 702,436 matched ticks, requiring 1,404,872 validation prices. The post-boundary blocks covered 387,072 width ticks and 678,678 additional prices for the original pair diagnostics.
* The enlarged search considered 5,351,616 undirected candidate edges over 1,728 block assignments. The complete directed matrices have 10,824,192 entries to check, including self loops. Pricing all partners, including staying separate, covered 27,095,040 options over 1,344 ticks per width and query.
* Independent block verification used 774,144 prices. Whole-query repricing used 460,800 separate and 460,800 witness prices. Averaging used 460,800 mixture terms and the one-unit check used 460,800 exact member mass updates. The fixed and mixed outputs add 28,800 final prices. The public receipt retains aggregate bounds, equality checks and digests. Reconstructing the edge matrices, dual inequalities and forecasts requires replay of the original inputs.

[Registration](../MATCHING.md) · [Receipt](matching.json) · [Evidence](matching.npz) · [Code](../matching.py) · [Report generator](../match_report.py)
