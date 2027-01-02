# Reproducing the return timing study

Run from `mind` on `mind/living-core`. The Linux x86-64 environment had four CPUs and 16 GiB. Versions were Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compiler versions, optimization libraries and fonts can affect the exact hashes.

## Decision history

* The [primary registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c8a1413) and [frozen screen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/10bf5b6) preceded the run. The [within-count limit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/36c7376) was registered while the screen ran and before inspecting scores.
* The first private audit rejected the correct continuation. Its verifier expected offset 11,515. The [preexisting adapter](../judge/extended.py) uses 11,625. The [audit correction and regression](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0b48726) checked the registered logical boundaries 15,625, 15,825 and 16,025 and weather boundaries 4,000, 4,200 and 4,400. All recorded digests matched the registered snapshot. No scoring source, input, prediction, archive or threshold changed. The original receipt passed private verification.
* The [paired results](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c5eed37) contain all 203 columns, orders and omissions. The [diagnostic code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/08d6bcf) was frozen after the initial scores and before computing the [independent replay and bounds](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3d84fb0).
* The [first-appearance question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/26a7a26) followed inspection of those bounds. Its [implementation and tests](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7a9222b) preceded the [measurement](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a941ac8). This exploratory coverage calculation reused the original questions. It could neither qualify a learner nor alter the decision.

## Accounting

| Production calculation | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Screen including all fits, search, comparisons and restart](results/summary.json) | 721.959 | 220.380 |
| [Order analysis](results/order.json) | 7.059 | 7.060 |
| [Sparse replay, factorization and both bounds](results/diagnostic.json) | 262.149 | 100.880 |
| [First-appearance coverage](results/reach.json) | 0.494 | 0.494 |
| **Total from unrounded receipts** | **991.661** | **328.815** |

Production used no partial receipts. The totals include the audits within those four jobs. Elapsed time sums job durations. It excludes gaps between jobs. The [earlier native training](../coupled/REPRODUCE.md), separate verification runs, builds, tests, figure rendering and publication are outside the receipts. The independent full private recomputation of the diagnostic alone took another 179.45 elapsed seconds. The full test target took 443.60 elapsed seconds and overlapped some production analysis.

* The [work inventory](results/RESULTS.md#computation-memory-and-restart) includes 179,496 historical words across widths, 106,037 hits, 1,469,122 exposures, 1,260 regular fits and 225 projections. It covers 90,316,800 external path prices and 2,030,400 subset, volume and final removal prices. Each foreign table occupies 4,832 bytes. The native checks ran 864 visits and compared 460,800 packets. Of 44,369,664 native neuron steps, 132,864 checked restart. Seed 16 woke at byte 81 of support and reproduced all 952 remaining predictions and synchronized state.
* Order analysis reused 1,143 fits for the 127 even subsets per home. Independent replay checked 2,448 width paths and 153 mixtures across 1,600 bits plus 952 repeated bits per path. The audit checked 129,600 posterior decisions by integer likelihood products, rebuilt all 12 controls at the support-selected widths and computed limits at 144 home and width combinations. The coverage study needed nine distinct home and width pairs, reused across all eight panels.
* The threshold uses 161,278.294825 pooled raw bits plus 144 × (5,504 + 51,200 / 65,536), or 953,966.794825 bits. It requires 132.49539 saved bits per visit on average. The native multipath worker declares 14,752 program bits. The screen uses the original optimistic tariff and waives extra fitting, support, selection, search, inference and storage. Native schedules and primary historical volumes were matched. Equal total compute on new tasks and retention of older capabilities remain untested.

## Public verification

The native target and 1,151 Python tests passed. Test discovery for that invocation preceded the verifier regression and eight coverage tests. A [clean export](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a941ac8) without private data or checkpoints ran all 54 study tests and regenerated the reports and plot. All 13 published result hashes matched. Printed scientific failures are expected.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_gaps*.py'
sha256sum gaps/results/* > build/gaps.sha
python3 -m gaps.verify
python3 -m gaps.report
python3 -m gaps.order
python3 -m gaps.order_check
python3 -m gaps.diagnostic
python3 -m gaps.reach
python3 -m gaps.plot
sha256sum -c build/gaps.sha
```

Use NumPy with `allow_pickle=False`. Public verification checks versions, receipts, historical estimates, saved prices, decisions, contrasts and schedule calculations. Recomputing forecasts, coverage and optimization certificates from raw observations requires private replay.

* [Primary archive](results/paths.npz) stores prefix prices indexed by 16 seeds, nine homes, two fragments, 203 paths and three prefixes, plus digests of 16-bit little-endian forecasts. Training statistics index home, segment, width, cell and hit or exposure. The policy order is eight foreign panels, 127 nonempty even subsets in increasing mask order, then Local. Growing-volume controls and the last relative-age removal are separate.
* [Diagnostics](results/diagnostic.npz) store prices by home, panel, window, rule and component (count, identity, wire total). Rules are Gaps, Online, Local, Neutral, Rotated, No relative, No spread, No age, No direct, No bits, Recency and Frequency. The bounds use integer microbits for ideal and wire limits. The first set indexes free cell, eligibility and fixed factors. The second indexes multiple appearances, one and zero. Strata record complete words, ties and low estimates of count and identity losses in units of 10⁻¹² bits. Exact count totals and certificate digests are included.
* [Coverage](results/reach.json) indexes home, panel, window, latest or displaced anchor, XOR or addition or both, and six totals. The totals are first appearances, hits, expected hits under Neutral and uniform subsets, conditional identity cost and that cost at hits. The receipt contains no candidates.

## Private reproduction

In a disposable checkout restore the nine original homes and 16 generation-four states using the [checkpoint guide](../predictive/REPRODUCE.md), retain all previous public evidence through [Spectrum](../spectrum/REPRODUCE.md), and restore the [weather continuation](../worlds/CONTINUATION.md). Use the thread limits and build above. Start without `local/gaps` and set aside only the disposable copy of `gaps/results`.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m gaps.screen
python3 -m gaps.verify --private
python3 -m gaps.report
python3 -m gaps.order --run
python3 -m gaps.order_check
python3 -m gaps.plot
python3 -m gaps.diagnostic --run
python3 -m gaps.diagnostic --private
python3 -m gaps.reach --run
python3 -m gaps.reach --private
make -f coupled/Makefile coupled-test
```

Keep one production job at a time. The shared comparison lock guards runs. The [stop command](../README.md#restore-or-stop) preserves complete checkpoints. Resume an interrupted job with its original command only when the lock is free. The screen uses per-home training and fit checkpoints plus atomic seed receipts. The replay diagnostic checkpoints each home. The smaller order and coverage jobs each write one atomic completion record. Compare forecasts, numerical arrays and decisions. Timing fields and dependent hashes will differ.
