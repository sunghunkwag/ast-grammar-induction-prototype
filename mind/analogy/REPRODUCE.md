# Reproducing the transformation study

Run from `mind` on `mind/living-core`. The Linux x86-64 workspace had four CPUs and 16 GiB. Versions were Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Different compilers, math libraries or fonts can affect byte comparisons.

## Decision history

* The [home registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c272242) and [frozen screen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/291d04f) preceded scoring. The [component normalization](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a7127ff) and [membership question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c7d8c3e) were recorded during the screen before inspecting its scores.
* The [primary evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5157aa3) includes the chronological order and all 2,520 schedules. The [independent analysis](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f4bfbe0) was frozen after the screen and before computing the [replay and bounds](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ceaaaad).
* Local training won all three windows. The [donor subset question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/4c82802) and [code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0496701) preceded the [exhaustive calculation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c75d0a4). This post hoc intervention uses the same nine queries. Only the original foreign fit can qualify for native implementation.

## Cost

| Production job | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Screen with search, training, comparisons and restart](results/summary.json) | 852.015 | 276.301 |
| [Order tabulation](results/order.json) | 7.677 | 7.677 |
| [Independent predictions, cost decomposition and bounds](results/diagnostic.json) | 356.989 | 128.388 |
| [First appearances and proposal allocation](results/reach.json) | 1.294 | 1.297 |
| [All donor subsets](results/sources.json) | 59.938 | 21.751 |
| **Total using unrounded receipts** | **1,277.912** | **435.415** |

No job reused partial receipts. Elapsed seconds sum the five jobs. Production totals exclude the [earlier checkpoint training](../coupled/REPRODUCE.md), separate audits, builds, tests, rendering and publication. Separate private verification of the primary, diagnostic, coverage and donor results took 55.383, 101.105, 2.413 and 18.049 elapsed seconds respectively. Several checks overlapped the test suite.

* The [work inventory](results/RESULTS.md#computation-memory-and-restart) includes 179,496 training events, 28,465,920 historical and 52,935,984 recipient votes, 1,260 regular fits, 225 projections, 96,307,200 external prediction prices and 2,030,400 additional prices for the acquisition and removal comparisons. The sandbox executed 864 visits and compared 460,800 packets. Of 44,369,664 neuron steps, 132,864 tested restart. Seed 16 woke after support byte 81 and reproduced all 952 remaining predictions and synchronized state.
* Order analysis used the screen's 127 nonempty even subsets per destination. Independent replay checked 2,448 width paths, 153 mixtures, 129,600 posterior decisions and the final 952 bits after copying state at bit 648. It evaluated the capacity limits for 144 home and width combinations. The coverage check used ten distinct home and width pairs. The subset intervention added 2,295 fits, 4,590 trajectories and 117,504,000 width predictions for 7,344,000 mixed predictions.
* The registered denominator was 162,064.169957 pooled bits plus 144 × (5,504 + 51,200 / 65,536), or 954,752.669957 bits. Reaching 2% required saving 132.60454 bits per visit on average. The sandbox worker declares 14,752 program bits. The optimistic tariff retains the original program charge and waives additional fitting, support, selection, inference, search and storage. Primary foreign and local fits received equal history, and the native reference schedules were paired. The screening calculation cannot demonstrate equal total compute on new tasks.

## Public verification

The [export](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c75d0a4) needs the tracked evidence and no private data or checkpoints. It passed all 58 study tests and reproduced all 15 result hashes. The full test target passed the native checks and 1,210 Python tests in 521.765 elapsed seconds. Test discovery for that run preceded the eight donor subset tests, which passed separately and in the export. A printed failure of a scientific criterion is an expected result.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_analogy*.py'
sha256sum analogy/results/* > build/analogy.sha
python3 -m analogy.verify
python3 -m analogy.report
python3 -m analogy.order
python3 -m analogy.order_check
python3 -m analogy.diagnostic
python3 -m analogy.reach
python3 -m analogy.sources
python3 -m analogy.plot
sha256sum -c build/analogy.sha
```

Public checks validate receipt hashes, historical estimates, prices, choices, contrasts, bounds from the archived floors and acquisition orders. Rebuilding the predictions and optimization certificates from the observations requires private replay. Load arrays with NumPy and `allow_pickle=False`.

* [Paths](results/paths.npz) index costs by seed, home, support or query, path and 25, 100 or 200 bytes. Forecast digests use little-endian unsigned 16-bit codes. Historical counts index home, segment, width, cell and hits or exposure units. Policy records use the eight paired fits, 127 even subsets in increasing mask order and Local. Fixed-smoothing and final removal checks are separate.
* [Diagnostics](results/diagnostic.npz) index prices by home, historical panel, time window, first appearance or return, miss or hit, rule and term. Terms are status, conditional identity and wire cost. The first rule is Analogy, followed by the controls in [analysis.py](analysis.py). The bounds index home, width, free cell or proposed status or fixed factors, then ideal or rounded cost in integer microbits. [Coverage](results/reach.json) records the aggregate set and allocation checks.
* [Donor evidence](results/sources.npz) indexes prices by home, mask minus one, fragment and prefix. Bit zero selects the first remaining donor in manifest order after removing the destination. Table and trajectory digests bind the subset fits to predictions. Mask 255 must reproduce the final chronological query exactly.

## Private reproduction

Use a disposable checkout. Restore the nine homes and 16 generation-four states following the [checkpoint guide](../predictive/REPRODUCE.md), keep public evidence through [Gaps](../gaps/REPRODUCE.md) and restore the [weather continuation](../worlds/CONTINUATION.md). Use the same build and thread limits. Begin without `local/analogy` and set aside only the disposable copy of `analogy/results`.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m analogy.screen
python3 -m analogy.verify --private
python3 -m analogy.report
python3 -m analogy.order --run
python3 -m analogy.order_check
python3 -m analogy.plot
python3 -m analogy.diagnostic --run
python3 -m analogy.diagnostic --private
python3 -m analogy.reach --run
python3 -m analogy.reach --private
python3 -m analogy.sources --run
python3 -m analogy.sources --private
make -f coupled/Makefile coupled-test
```

Keep one production job at a time. Use the [stop command](../README.md#restore-or-stop) to preserve completed receipts. Resume an interrupted command only after the comparison lock is free. The screen checkpoints historical tables and seed results. Diagnostics and subset enumeration checkpoint each home. The smaller order and coverage jobs store atomic completion records. Compare forecast digests, costs and decisions. Timings and hashes that depend on timing fields will differ.
