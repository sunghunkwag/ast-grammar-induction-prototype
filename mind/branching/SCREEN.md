# Can a learned sequence of questions build a useful private context?

Changing the age of counts left the [best standalone reset schedule](../renewal/results/RESULTS.md) at 6.23338 bits per byte. Test changing the **identity of the context**. A tree can inspect a different lag depending on an earlier answer, spend more of its four questions on one branch and stop early on another. Only the branching instructions transfer. Every recipient learns all leaf probabilities privately. This differs from the earlier fixed lag sets and the tree that routed competing native forecasts.

## Fixed sample

Use the original 16 coupled generation-four checkpoints, paired seeds 1 through 16 and the same nine verified homes only. Keep raw inputs and the worker unchanged. Use [7225,7425) for support and [7425,7625) for query. Start separate recipients, retain the original pooled slots 0,14,7,8 then fresh local slots 0,14 followed by neutral. Recheck every pooled packet and final state with a separate execution and verify the seed 16 first support restart at byte 81. No newcomers or exam access.

## Search space

A query tests a previously untested lag from 1 to 16 on that root-to-leaf path. Use zero padding for missing history. Both children can independently choose further questions. The root and every child can stop, with at most four tests per path. Each leaf predicts (ones + 1/2)/(visits + 1) using only preceding observations at that leaf in the current fragment. Round to nearest 16-bit code, ties up and clipped to [1,65535]. Price the standalone forecast only. This screen excludes mixtures. The external judge must never export target counts or retrospective rules.

Each state is a subset of at most four lags and one assignment to that subset. Its stop cost is the total prequential loss at those visits. Optimize bottom up by minimizing stop cost versus the sum of the two child minima for each remaining split. Break ties in favor of stopping then smaller lag. This solves all trees, including asymmetric and non-greedy structures. Also optimize the restricted class in which one global set of up to four lags is always tested. Minimize total leaf costs, breaking ties by fewer lags then lexicographic order. Use integer sums of the existing wire losses on their exact grid. Check exhaustive small examples and the selected trajectories. Use no implicit penalty. This opportunity gives search, instructions, and access to complete query outcomes for free.

## Forward selection

Obtain training losses independently in each of eight disjoint 128-byte segments from the first 1,024 bytes of every home, resetting history and counts. For seed i pool segment (i−1) modulo eight from the other eight homes only. Historical local fits use all eight destination segments. Add costs before fitting any tree or fixed set. At every recipient birth start all private counts empty.

After the seven reference columns, include these standalone paths in order.

1. No questions. Then fixed suffixes with 1, 2, 3, 4 questions.
2. Best fixed set, greedy tree and exact tree fitted on the earlier destination support. In the support phase itself use its own fitted structures only to record their training loss. These three choices exclude query information. They receive 200 extra destination bytes for structure discovery.
3. Best fixed set, greedy tree and exact tree from the other eight homes. The greedy procedure chooses a split only when the sum of its immediate child stop costs is strictly below stopping. Continue recursively. Smallest lag wins ties.
4. Apply the exact foreign tree after replacing each lag j by entry j of a PCG64(seed) permutation of 1 through 16. Then price the exact tree from long local history.
5. The best fixed set and best tree on the fragment itself. These final two are hindsight only.

For forward comparisons select the first cheapest method on the support at 200 bytes, then freeze its identity. The support-fitted structures have an in-sample advantage on support. Also show direct individual comparisons on the query and a restricted menu without those structures. Reference uses the seven native and neutral columns, five simple suffixes and three support fits. Expand only by the exact foreign tree, or by its permutation as the equal-search null. Report the separate roles of conditional splits, depth, lookahead in structure search, donor history and permutation. Count identical forecasts and distinct programs. Reprice the exact foreign tree on identical fresh queries with a growing pool of the first 2g segments from each of the eight other homes for g=1 through 4. Measure decision changes and adjacent differences in the mean across prefix rates, with omission sensitivity. Only one deterministic history exists per destination.

## One decision

For each query use the cheapest complete trajectory among the seven native and neutral columns and the **best possible fixed set** on that query. Add the optimal conditional tree, keeping free fallback. Sum savings over 144 visits and divide by summed original pool loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per visit. Only an unrounded result of **2% or greater** admits a registered C learner to the original matched 16-seed transfer wall. Otherwise omit this conditional vocabulary. Also measure opportunity relative to the best fixed set in isolation. Report raw 25, 100 and 200-byte prefixes, paired seed and donor-panel uncertainty, home sensitivity, total search and evaluation work and bounded recovery. No retrospective result establishes transfer.
