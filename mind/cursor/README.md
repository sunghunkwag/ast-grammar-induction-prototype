# Should a neuron keep copying an imperfect match?

**Private sequence matching helped. Transferring confidence in the match added little.** The [preregistered test](SCREEN.md) gave the expanded search free fallback on all 144 queries. It improved 60 queries for a total of 241.81 bits out of 957,945.37 charged bits. That is **0.02524%** (eight-panel interval 0.01854% to 0.03194%), below the 2% requirement. Even against raw pool loss alone the savings were 0.14632%. Omit the rule from newcomer training.

The probe starts a new pointer each tick at the most recent occurrence of the longest matching suffix. It also considers earlier pointers that have kept moving, even through errors. Their reliability depends on age, initial match length and recent mismatches. A foreign table supplies initial probabilities, which private evidence updates. No symbols or positions leave their own fragment.

## What helped

* The reference adding private searches to the original menu saved **0.40837%** of the charged cost after choice on earlier support. Allowing a pointer with a recent mismatch saved **0.04556%** over the private clean-only menu. All 16 seed means favored both comparisons.
* Adding the foreign prior to the reference changed **82 of 144** query trajectories. Forward savings were **0.01547%**, with an eight-panel interval of **−0.00707% to +0.03802%**. Equal additional search with shuffled values also left the comparison uncertain. Across both phases all 18,144 paths were distinct within their respective visits. Repeated donor panels and shared home streams still limit the effective sample size.
* With access to native mixtures the adaptive foreign prior narrowly beat the private rule by 0.00829%, with a panel interval spanning zero. On its own the same transferred copy predictor **lost in all 16 comparisons**, using 6.35204 bits per byte against 6.30950 privately. These standalone paths have only eight distinct foreign training panels and a single private trajectory per destination. Matching 16 native seeds does not produce 16 independent replications.
* Stronger controls explain why copying alone can look promising. The adaptive prior beat forced reacquisition, a fixed foreign prior and a permutation in every seed mean. It lost to a prior learned from the same amount of destination history on every seed. The adaptive pointer was active after an earlier error on 75,694 of 230,400 query ticks. The mixture comparisons use independently selected settings, so they cannot isolate a single shared mixture weight.

## What accumulated

Giving the standalone adaptive rule progressively more foreign history increased its three-prefix mean loss from 6.60626 to 6.64118 bits per byte. The first two transitions were unfavorable even after omitting any one home. The small recovery on the last transition was sensitive to omission. The private rule finished at 6.61036 using only the current fragment. This is one deterministic intervention on familiar streams. Neither forgetting nor generalization to new kinds is measured here.

## Accounting and evidence

The [screen](results/summary.json) executed 44,369,664 native steps including restart, 102,438 suffix searches, 580,104 training pointer events and 227,970 recipient events. Each deterministic event stream was reused across native seeds. The judge evaluated 30,412,800 age entries, 25,804,800 copy and mixture probabilities including 3,686,400 standalone ones, and 115,200 additional history probabilities. It took 330.24 CPU seconds and 114.66 elapsed seconds. A 96-entry binary64 prior alone would take 6,144 bits. Private counts, local history, address bookkeeping and program code cost extra. All additional costs were waived for the screen.

[All results](results/RESULTS.md) · [Archive](results/paths.npz) · [Independent replay](results/replay.json) · [Reproduction and recovery](../plasticity/REPRODUCE.md)
