# Selective sharing with the destination excluded

**Omit selective source masks.** Even with hindsight, adding every subset of two through seven foreign sources saved **0.09530%** of the charged cost, with a paired 95% seed interval of [0.09108%, 0.09952%]. The result ranged from 0.06873% to 0.10802% when dropping one destination at a time. The registered threshold was 2%. The 73 improved visits out of 144 saved 918.88 bits against 19,283.21 required. The comparison charged the original pool loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step on every query. It gave the decision and search for free.

## What survived destination exclusion

For **retrieval alone**, selecting a kernel on the destination's earlier support and using an eight-foreign-source mean cost 5.76083 raw bits per byte. That beat the locally learned distance at 5.80189 and uniform distance at 6.21980. Yet it lost to including the destination in the nine-source mean at 5.72866. A distance learned solely from the destination's original training visits cost 5.62029. The eight-source mean's difference from delayed AdaGrad was inconclusive.

Allowing earlier support to choose among source subsets as well as kernels reduced retrieval-only loss from 5.58434 to **5.53184**. Gains came from weather, microscopy, satellite and multilingual data. Astronomy worsened. Four other homes were unchanged. With the four native paths also available, forward selection saved 0.09213% over its reference. The matched permutation search exactly tied that reference in aggregate in both comparisons with native paths. The [individual outcomes](results/RESULTS.md) identify the variation that a mean conceals.

This combination is encouraging as a way to use private examples on some familiar streams. It is a small incremental effect under extensive search. We did not implement a causal learner or run a newcomer test for it.

## Why this matters

The [previous comparison](../neighborhood/FINDINGS.md) found that one shared distance helped retrieval on familiar streams, yet later generations had not improved it. That distance included early training observations from the same destination. The [new decision](SCREEN.md) separates two questions.

1. Does a distance learned entirely from other homes still help?
2. Can selectively combining sources improve on an equally weighted mean, the individual sources and purely private alternatives?

This experiment concerns familiar domains. It cannot establish adaptation to a never-seen kind. There is no search over the task label. Home identities are used only by the external judge to exclude complete source contributions and construct the comparisons.

## What was held fixed

The [source reconstruction](source.py) independently reproduced the raw lag correlations on the original four 256-byte visits for each home. Each visit used a fresh history. The average matched all 64 recorded pooled vectors exactly. A separate check matched all 16 generation-four native donor priors. Each generation's pooled vector was identical across seeds. Every selective metric dropped one home before averaging any subset of the other eight.

Separate 200-byte supports at offset 4,825 and queries at 5,025 were used on nine homes with all 16 matched native seeds. The external [retrieval computation](metrics.py) used the preceding 64 bits as a key and only earlier outcomes in the same fragment. A neutral probability of one half replaced every native pseudo-observation. Each metric had the same eight kernel widths and four pseudo-count masses.

The reference included uniform and private metrics, eight individual foreign sources, the mean of all eight, and four native predictors. The larger search added 246 subsets of size two through seven. A matched control shuffled lag positions in all 246 additions. Neither a nine-source mean nor a destination-only metric could enter the decision. One source set and kernel applied throughout each fragment.

The first comparison chose using the whole query and granted free fallback. The second chose on the earlier support and measured that choice on an independent query recipient. The native predictors still have prior exposure to these homes. The retrieval-only comparison removes every native forecast on both sides. Support-selected policies still use earlier local experience. No selected masks, labels or outcomes entered the native worker.

## Physical work and storage

The original and independent native executions matched on all 27 forecasts at every tick and the final serialized states. Restoring at byte 81 of the first home support at seed 16 reproduced all 952 remaining packets and the final split state. The split and uninterrupted states matched after synchronizing the world entry. The 29,624,064 native steps include those restart checks. The external search evaluated 465,408,000 forecasts across 290,880 paths, including 290,190 distinct trajectories counted within fragments. It consumed 1,074.89 CPU seconds and 291.24 elapsed seconds including native comparisons. Repeated retrieval paths across the sixteen seeds were charged once in the physical work ledger. This is a search diagnostic with unequal search work across the small and expanded sets. The permutation comparison matches the expanded search.

Eight archived source vectors would require 2,048 bytes as binary32 weights. A fixed source mask and kernel identifier would take 13 bits before indexing additional baseline options. A private episode list could use 13,000 bytes packed or be reconstructed from a 200-byte history at extra computation. These figures omit working arrays and do not establish a deployed resource budget.

## Verification and reproduction

The [tables](results/RESULTS.md) include every registered comparison, per-home losses, omission ranges and work. The [summary](results/summary.json) includes all seed-level measurements and the [visit records](results/visits.csv) include state and packet digests. A 95% interval over 16 native seeds is conditional on these fragments. Retrieval-only losses are identical across seeds. Only the denominator varies for those comparisons. Use the individual home results to judge their variability.

The [price archive](results/subsets.npz) stores one binary64 array named `prices`. Its axes are nine destinations, 505 schedules, and three costs in bits. The costs are minimum support, minimum query and query under the kernel selected on support. Schedule rows 0 and 1 are uniform and private. Rows 2–256 are the 255 nonempty foreign subsets in ascending mask order. Rows 257–502 are the matched shuffles in the same order restricted to sizes two through seven. The last two rows are all nine sources and the destination alone.

The [independent verifier](verify.py) rebuilds the allowed choices and tie order, checks every retained price comparison, recomputes the gate with rational arithmetic and validates the work and restart receipts. Verifying the winner inside each set of 32 kernels or the original forecasts requires a fresh measurement.

From `mind` on the [reference platform](../coupled/REPRODUCE.md), use the following commands for offline verification.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_coalition*.py'
python3 -m coalition.verify
python3 -m coalition.report
```

For a fresh measurement use a separate checkout with the checked data, 16 generation-four states and original proofs as described in the [reconstruction guide](../predictive/REPRODUCE.md). Run `python3 -m coalition.screen` before the two final verification commands. This replaces the local receipts in the measurement checkout. If timings change, move the existing RESULTS.md aside before generating the new table. The driver takes the comparison lock and can be halted with `make stop`. It writes no learned state.
