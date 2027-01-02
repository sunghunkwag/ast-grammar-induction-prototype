# Reproducing the regression study

Run in the `mind` directory on `mind/living-core`. The original Linux x86-64 workspace had four CPUs and 16 GiB. It used Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Different compilers, libraries or fonts can affect hashes.

## Decisions and versions

* [Registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e8b99e2) and [product-count clarification](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/72635d7) preceded implementation. During construction of the external judge an analytic bound ruled out eligibility. The [replay decision](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/89d47de) preceded any historical fitting or scoring in this study. It preserves the next unscored pair.
* The [frozen calculation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c3c2edd) used logical support [16425,16625) and query [16625,16825) in the original homes. Weather alone used [4800,5000) and [5000,5200) of the [verified continuation](../worlds/CONTINUATION.md). Only the first 1,024 bytes per original home entered historical fitting. All fragments were already used by [Partial](../partial/REPRODUCE.md).
* During the screen, before inspecting scores, we [registered the switching test and corrected the weather labels](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/68c9f6c) in the report template. The scoring offsets stayed unchanged. The [diagnostic code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ead4187) was frozen before the primary outcome. The [switch calculation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/511dfde) was frozen before the capacity results.
* [Primary evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e71a02b) includes historical retention and training orders. The [independent calculations](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a7e735b) verify individual forecasts and word prices. The [additional pooling question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a4b6b02) was motivated by the primary results. Its [implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c3e254d) was frozen before calculating the missing local control. All supplementary results are exploratory.
* The first clean export exposed two stale offset expectations in a single report test. The primary receipt, scored data and rendered replay offsets were correct. The [corrected test and refreshed receipt](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/fce462d) check the actual replay labels. Repeating the order calculation changed only the test hash and recorded times. All numerical analysis fields were identical. The original receipt remains available below.

## Accounting

| Calculation | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Screen including training, inherited controls and restart](results/summary.json) | 912.973 | 279.010 |
| [All 2,520 acquisition orders, first receipt](https://github.com/sunghunkwag/ast-grammar-induction-prototype/blob/e71a02b/mind/ridge/results/order.json) | 12.154 | 12.176 |
| [Repeat after the report test correction](results/order.json) | 11.113 | 11.159 |
| [Historical retention](results/retention.json) | 0.243 | 0.246 |
| [Independent replay, word attribution and capacity](results/diagnostic.json) | 257.141 | 101.015 |
| [Exact switch search](results/switches.json) | 61.351 | 28.378 |
| [Crossed pooling comparison](results/pooling.json) | 10.293 | 10.301 |
| **Total from unrounded receipts** | **1,265.267** | **442.286** |

These receipts include training, search, primary evaluation and calculation-specific input checks. No job reused an interrupted checkpoint. Elapsed time sums the seven production jobs. The table excludes [previous donor training](../coupled/REPRODUCE.md), compilation, extra verification, tests, visualization and publication. Separate private checks took 58.077 seconds for historical reconstruction and seed validation, 94.937 for recipient reproduction and 37.310 for switch search. The two order checks took 6.500 and 6.968 seconds. The separate retention and pooling checks took 1.444 and 13.799 seconds respectively. Some tests ran alongside these jobs.

* The [work inventory](results/RESULTS.md#computation-memory-and-restart) counts 20,054,016 historical regression updates, 15,040,512 scored historical actions, 47,001,600 full and 7,833,600 diagonal recipient updates. The main calculation priced 108,288,000 external predictions and 2,030,400 additional query forecasts for subset, penalty and pooling comparisons. It used 1,260 regular fits and 81 shared projections. The order analysis reused all 127 nonempty even subsets per destination. Retention reconstructed 90 policies.
* The native sandbox ran 864 visits and compared 460,800 packets. Total neuron steps were 44,369,664 including 132,864 for restart. Seed 16 woke after support byte 81 and exactly reproduced all 952 remaining predictions and synchronized state. The independent historical solve reproduced all 72 segments and their prices with maximum absolute discrepancy below 1.63 × 10⁻¹⁴ in normalized means. The recipient check compared 7,833,600 standard forecasts and tested state copies at bit 648 of all 18 fragments. Maximum discrepancy was below 1.95 × 10⁻¹⁴. All wire codes matched.
* The [posterior audit](results/EVENTS.md#checks-and-costs) checked 734,400 decisions by exact likelihood products, including the inner and outer stages of the private mixture. The [switch search](results/SWITCHES.md) evaluated all counts on 144 width and query pairs. Its private replay used direct solves. The [pooling analysis](results/POOLING.md) used recorded aggregate prices only.
* The original tariff is 165,596.010161 pooled query bits plus 144 × (5,504 + 51,200 / 65,536), or 958,284.510161 bits. It waives extra support, search, fitting, selection, inference and storage. The multipath sandbox worker declares 14,752 program bits. Paired native schedules used identical budgets and the main local and foreign fits had equal historical volume. This screen cannot establish a native advantage over compute-matched local replay. Such a trial requires passing the gate.

## Public reproduction

A clean tracked export of [fce462d](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/fce462d) without local checkpoints or private observations passed all 70 study tests. The public checks reproduced all 18 artifact hashes, including both charts. The full export check took 165.123 seconds. A printed negative scientific decision is expected.

The first broad test process had already loaded the stale assertion. Its only failure among 1,341 tests was the same report test. The corrected tree passed all 1,346 Python tests, including tests added after initial discovery. That check used three workers distributing 275 complete unittest modules in 250.344 seconds after discovery. All native tests passed separately, including the sandbox and coupled worker. The standard serial command appears at the end of the private reproduction instructions.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_ridge*.py'
sha256sum ridge/results/* > build/ridge.sha
python3 -m ridge.verify
python3 -m ridge.report
python3 -m ridge.order
python3 -m ridge.order_check
python3 -m ridge.diagnostic
python3 -m ridge.switches
python3 -m ridge.pooling
python3 -m ridge.retention
python3 -m ridge.plot
python3 -m ridge.switch_plot
sha256sum -c build/ridge.sha
```

Load NumPy archives with `allow_pickle=False`. Public verification reconstructs decisions, prices, uncertainty summaries and reports. Reproducing forecasts independently requires the private inputs. To check the gap to the cheapest Base path directly, take the final query costs from columns 0 through 232 and compare each visit to column 233.

```python
import numpy as np

with np.load("ridge/results/paths.npz", allow_pickle=False) as archive:
    query = archive["costs"][:, :, 1, :, 2]
    gap = query[:, :, 233] - query[:, :, :233].min(axis=2)
    print(gap.min(), gap.mean(), np.maximum(-gap, 0).sum())
```

The results are 4.77996 bits for the smallest gap, 130.54557 bits for the mean and zero incremental bits saved with free fallback.

* [Paths](results/paths.npz) index costs by seed, destination, support or query, path and cumulative prefix. Forecast hashes use unsigned little-endian 16-bit codes. Historical prices index home, segment, position and action in units of 2⁻²⁰ bits. Positions are concatenated in ascending width and position order. Policy digests use one byte per position. The 136 rows per home cover eight individual panels, 127 nonempty even subsets in increasing mask order, then Local. Constant-penalty and final shared results have separate arrays.
* [Diagnostics](results/diagnostic.npz) index complete word prices by home, historical panel, early or late, first appearance or return, then intervention. Tails are separate. The grid indexes home, position, time window and action in trillionths of a bit. [Exact switch costs](results/switches.npz) index home then concatenated width blocks of length 1,601 − width, starting at zero switches, in the same units.
* [Pooling](results/pooling.json) indexes summed costs by width convention, home, panel, cell and window. Divide the all-width sums by 16 before computing rates. The cells are separate and pooled foreign, then separate and pooled local. [Retention](results/retention.json) stores historical price totals, segment masks and fold statistics.

## Private reproduction

Use a disposable checkout. Restore the original homes and 16 generation-four states from the [checkpoint guide](../predictive/REPRODUCE.md). Restore the [continuation](../worlds/CONTINUATION.md) and keep earlier public evidence through [Partial](../partial/REPRODUCE.md). Begin without `local/ridge` and set aside only the disposable copy of `ridge/results`. Keep the thread limits and build above.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m ridge.screen
python3 -m ridge.verify --private
python3 -m ridge.order --run
python3 -m ridge.order_check
python3 -m ridge.report
python3 -m ridge.plot
python3 -m ridge.retention --run
python3 -m ridge.retention
python3 -m ridge.diagnostic --run
python3 -m ridge.diagnostic --private
python3 -m ridge.switches --run
python3 -m ridge.switches --private
python3 -m ridge.pooling --run
python3 -m ridge.pooling
make -f coupled/Makefile coupled-test
```

Run one production job at a time. The shared comparison lock protects production. Resume an interrupted command only with the same inputs and a free lock. The primary calculation checkpoints each historical fit and seed. Diagnostic and switch calculations checkpoint each home. Smaller jobs write completion receipts atomically. Compare arrays, forecasts and decisions across reruns. Timing values and dependent hashes will change.
