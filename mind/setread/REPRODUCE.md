# Reproduce the neural set experiment

Use the `mind` directory on `mind/living-core`. The original machine ran Linux x86-64 with four CPUs and 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Each process used one numerical library thread. Compiler, library and font differences can change digests.

## Decision history

1. [Registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/62c96e2) on parent `beea7ef`, before implementation. The [screen](SCREEN.md) preserves the 2% gate and adds just one eligible path. Use 1,024 original bytes from each home for fitting. Support occupies [18025,18225) and query [18225,18425) in logical bytes. Weather alone uses [6400,6600) and [6600,6800) of the [checked continuation](../worlds/CONTINUATION.md). Intervals exclude the right endpoint.
2. [Frozen primary implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/39e6b8a) pushed before fitting or scoring. The external judge constructs hypothetical trajectories. The sandboxed C process supplies native controls. The new method receives no native implementation unless the opportunity threshold is met.
3. [Factorial diagnostic](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2e28529) registered during training before inspecting outcomes. It reuses the same forecasts and queries, adding the joint ablation and crossing width histories. The [question](BINDING.md) has no effect on eligibility.
4. [Frozen diagnostic code and public analyses](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ece4c94) pushed before the paired results were available. Two independently implemented engines reconstruct the example sets and width forecasts. Exact integer products check each crossed mixture to one wire unit.
5. After seeing the primary result, we registered a [post hoc confidence bound](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e34fb3a) and pushed its [implementation and proof checks](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/172ec5f) before measuring it. All derived quantities use the same nine queries. The [evidence commit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2a3d160) contains all five receipts.

## Public verification

Use an export with the preceding studies and their published evidence. No private data or checkpoints are required.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum setread/results/* > build/setread.sha
python3 -m unittest discover -s tests -p 'test_setread*.py'
python3 -m setread.verify
python3 -m setread.order
python3 -m setread.order_check
python3 -m setread.report
python3 -m setread.binding
python3 -m setread.calibration
python3 -m setread.figure
sha256sum -c build/setread.sha
```

The primary decision can also be recomputed without importing any experiment module. Prices are binary64 totals. Treat each archived value as an exact rational for the comparison. Set may fall back to the cheapest complete baseline trajectory after the query. That deliberately optimistic selection uses hindsight.

```python
from fractions import Fraction
import numpy as np

with np.load("setread/results/paths.npz", allow_pickle=False) as a:
    query = a["costs"][:, :, 1, :, -1].reshape(144, 299)
    support = a["costs"][:, :, 0, :, -1].reshape(144, 299)
paid = sum(Fraction(float(row[0])) for row in query)
paid += 144 * (5504 + Fraction(51200, 65536))
gain = sum(max(0, Fraction(float(row[:291].min())) - Fraction(float(row[291])))
           for row in query)
print(float(100 * gain / paid), 50 * gain >= paid)

# Separate post hoc comparison within Base. Keep the same charged denominator.
chosen = support[:, :291].argmin(axis=1)
regret = sum(Fraction(float(row[i])) - Fraction(float(row[:291].min()))
             for row, i in zip(query, chosen, strict=True))
print(float(regret), float(100 * regret / paid))
```

## Archive layout

* [Primary archive](results/paths.npz) indexes cumulative costs by seed, destination, fragment (support then query), path and prefix (25, 100 and 200 bytes). The [summary](results/summary.json) lists labels and file hashes, every seed receipt, paired intervals, omissions, resource counters and restart identity. Prediction digests use little-endian unsigned 16-bit codes. Correct counts cover columns 284–298 with ties assigned to one.
* Historical fits index nine homes, eight consecutive 128-byte segments, full or additive model and 120 signed coordinates in units of 1/4,096. Ideal learning curves cover initialization and all 12 updates in nats per bit. Historical prices and correct counts cover Initial, Full and Additive in that order. The 136 query histories per destination use eight single-index fits, 127 nonempty even subsets in ascending mask order, then Local. The two final controls are Shuffle and Additive.
* [Acquisition](results/order.json) evaluates all 2,520 orders with exact archived price arithmetic. The [retention arrays](results/tables.json) summarize prices rounded per bit in units of 2⁻²⁰ bits. The underlying 9 × 7 × 3 × 16 table indexes destination, segment mask, evaluation set and segment. Masks are 3, 15, 63, 255, 12, 48 and 192. The two excluded sets use two segments each and zero padding.
* [Factorial receipt](results/binding.json) indexes cumulative prices by destination, historical panel, current width forecasts, earlier width history and prefix. Both intervention axes follow Set, Shuffle, Ungated and Both. Public verification checks the three overlapping diagonal paths, all derived contrasts and the decision. The exact integer product and raw example checks require private reproduction. No raw samples, private example sets or per-tick predictions are published.
* [Calibration receipt](results/calibration.json) stores the lower price endpoint, number of fitted blocks and number of distinct original codes per home and path. Each row lists eight Set panels, Local and Kernel. The private calculation reconstructs each original path, verifies the archived digest, fits the monotone map and checks a separate integer certificate. The public calculation reproduces the bounds and contrasts from aggregates.

## Private reproduction

Use a disposable checkout with the [nine home streams and generation-four checkpoints](../predictive/REPRODUCE.md), [weather continuation](../worlds/CONTINUATION.md), native executable and earlier published evidence. Set aside only the disposable copy of `setread/results`. Start with no `local/setread` in that copy. Keep the same thread settings as above.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m setread.screen
python3 -m setread.verify --private
python3 -m setread.order --run
python3 -m setread.order_check
python3 -m setread.report --run
python3 -m setread.binding --run
python3 -m setread.calibration --run
python3 -m setread.figure
make -f coupled/Makefile coupled-test
```

Use the exclusive comparison lock and run one comparison at a time. Historical fitting, policy banks, retention, fragments, seeds and factorial checks use bounded, signature-checked checkpoints. To resume an interrupted calculation run the same module with the same inputs and an idle lock. A completed calculation refuses to overwrite its receipt. Compare prices, digests, fitted coefficients and decisions. Timings and hashes that include timings will differ.

## Cost and verification

| Calculation | CPU seconds | Elapsed seconds |
|---|---:|---:|
| [Historical training, all paired paths, retention, selection and wake](results/summary.json) | 1,618.667 | 503.841 |
| [Acquisition orders and public audit](results/order.json) | 34.692 | 35.104 |
| [Public audit, tables and retention analysis](results/tables.json) | 39.793 | 41.063 |
| [Crossed forecasts and independent checks](results/binding.json) | 121.988 | 124.961 |
| [Calibration and optimality certificates](results/calibration.json) | 3.054 | 3.081 |
| **Sum of five receipts before rounding** | **1,818.194** | **708.050** |

The separate private verification took 193.613 CPU seconds over 72.419 seconds. Independent rational order verification took 2.970 CPU seconds over 3.127 seconds. Figure rendering took 4.167 CPU seconds over 4.247 seconds. Receipt timings omit process startup and final publication. For comparison, the primary command including startup and writing used 1,620.746 CPU seconds over 505.906 seconds. Original [native donor training](../coupled/REPRODUCE.md), software development, regression tests and export verification are separate. Some tests ran alongside single-process analyses.

* The [work inventory](results/RESULTS.md#computation-and-restart) covers the 144 historical fits and 1,728 Adam updates, 108 replay fits and 108 online updates, 134,553,600 externally priced predictions, inherited controls and 1,260 retention passes. Work counters overlap. The screen waives additional search, training and inference charges, making the decision optimistic. Set and Local match the volume and optimization of historical fitting. The full study provides no equal-compute native transfer claim.
* There were 16 new seed receipts and 864 sandbox visits with 460,800 packet comparisons. The native count was 44,369,664 neuron steps, including 132,864 for the seed 16 wake after support byte 81. All 952 remaining predictions and the synchronized state agreed. The private directory retains the bounded training, policy, retention, fragment, seed and factorial checkpoints.
* Independent sparse computations reproduced both models for every training segment. The largest absolute ideal loss discrepancy was 1.75 × 10⁻¹⁴ nats per bit or less. Quantized weights, prices, schedule commitments and prediction digests agreed. Exact integer products checked 244,800 primary mixture forecasts within one code. The crossed intervention checked 1,843,200 additional mixture calculations including the overlapping diagonal. The calibration check certified all 90 optimal partitions. These are computational checks on the same observations.

## Validation record

A clean Git export of [the evidence commit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2a3d160) with no private data or local checkpoints passed all 71 focused tests. It reproduced the primary decision, both order calculations, the tables, both secondary analyses and the chart. All 13 artifact hashes matched. Export, compilation, tests and public verification took 156.810 CPU seconds over 158.745 seconds. The five receipts collectively pin 317 distinct inputs, including the rebuilt sandbox executable.

The three-worker regression run passed 1,605 Python tests in 321 modules, using 1,102.930 CPU seconds over 383.071 seconds including discovery. The two calibration modules added during that run passed separately with nine tests in 1.689 CPU seconds over 1.698 seconds. Final discovery found 1,614 tests in 323 modules. The native sandbox, invariants, hiring, trust, fusion and coupled checks also passed. The complete private run retained 70 local checkpoints spanning the primary and crossed intervention studies.
