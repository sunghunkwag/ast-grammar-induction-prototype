# Reproduce the uncertainty dynamics screen

Use the `mind` directory on `mind/living-core`. The run used Linux x86-64, four CPUs and 16 GiB with one numerical library thread per process. Versions were Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compiler, numerical library and font differences can change hashes.

## Frozen decisions

1. [Registered screen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3d32cda) on parent `b36326f`, before implementation. The [decision](SCREEN.md) uses the same tariffs and threshold as the preceding study. No improvement can be certified by a hindsight selector.
2. [Frozen engines, paired comparisons and single-update question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/96aeb58), pushed before historical training or scoring. Only the nine checked homes and the [weather continuation](../worlds/CONTINUATION.md) were used. Original bytes [0,1024) supply the training data for each domain. Support [17625,17825) and query [17825,18025) are logical byte offsets. Weather alone takes [6000,6200) and [6200,6400) in the later period. Half-open intervals apply throughout. The weather omission removes its score and leaves all donor fits unchanged.
3. [Single-update engines and report code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8df33d4) pushed during the primary run before the paired results or any intervention analysis. The [probes](IMPULSE.md) use exactly the same observations. No output changes the registered decision.
4. After seeing the main result we published the [post hoc substitution question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3be2239) and [implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/407bda6) before measuring the hybrids. That implementation also supplied a missing signal handler import in the report command. The [initial evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b4969cb) includes all the prices. Converting the 2⁶⁴ scale for display overflowed a machine integer after those prices were saved. The [formatting fix](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/41f7007) changed only the display conversion and added a test. The [repeated calculation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/90b8d9f) gave the identical archive digest `563a1ae190785eea025650742d7acb8a9679a4b55d8f0fd9b37eaebf3a57e10e` and identical classifications. The primary experiment ran once.

## Public verification

An export of `90b8d9f` with no raw data or local checkpoints passed 60 focused tests, repeated the public decisions and reproduced all 14 artifact hashes. This took 96.212 elapsed seconds and 95.354 CPU seconds including export, compilation, tests and rendering. The five current receipts pin 295 distinct files. The original wider run passed 1,538 Python tests in 309 modules using three workers, taking 336.328 seconds after discovery (985.767 CPU seconds including discovery). The final focused suite covers the five later tests, one report check and four attribution tests. Final discovery counted 1,543 tests in 310 modules. The native sandbox, invariants, hiring, trust, fusion and coupled checks passed. The use of the comparison lock, three test workers and single-threaded numerical libraries kept the study within the machine limit.

Run these commands from `mind`. Only aggregate evidence, source files and the native executable are needed. A private replay additionally requires the historical checkpoints and data.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_drift*.py'
sha256sum drift/results/* > build/drift.sha
python3 -m drift.verify
python3 -m drift.order
python3 -m drift.order_check
python3 -m drift.report
python3 -m drift.impulse
python3 -m drift.attribution
python3 -m drift.figure
sha256sum -c build/drift.sha
```

The short calculation below checks the charged gate without the experiment modules. Inputs use seed, destination, support or query, path and cumulative prefix in that order. Column 273 is Drift. Only the primary transferred fit may enter the baseline with free fallback.

```python
from fractions import Fraction
import numpy as np
with np.load("drift/results/paths.npz", allow_pickle=False) as a:
    query = a["costs"][:, :, 1, :, -1].reshape(144, 284)
paid = sum(Fraction(float(row[0])) for row in query)
paid += 144 * (5504 + Fraction(51200, 65536))
gain = sum(max(0, Fraction(float(row[:273].min())) - Fraction(float(row[273])))
           for row in query)
print(float(100 * gain / paid), 50 * gain >= paid)
```

## Archive layout

* [Primary archive](results/paths.npz) contains cumulative prices at 25, 100 and 200 bytes. The [receipt](results/summary.json) lists every column and seed, file hashes, forward selections, pooled totals, panel and seed intervals, individual destinations, omissions, work counters and restart identity. Digests commit to the actual forecasts as little-endian 16-bit codes. Correct counts for paths 268–283 predict one on a tie at 32,768.
* The historical arrays index nine homes and eight segments of 128 bytes. Grid losses are in bits for the 27 lexicographically ordered parameter triples. Learned triples are signed 16-bit integers in units of 1/256. Historical loss and correct counts cover Center, Grid and the fitted triple in order. The 136 query histories per destination use eight single-index fits, 127 nonempty even subsets in ascending mask order, then Local. The three additional final controls store Error, Scramble and Constant in that order.
* The [order receipt](results/order.json) evaluates 2,520 permutations of pairs with exact archived price arithmetic. Retention totals have shape 9 × 7 × 3 × 16, indexing fold, mask, evaluation set and segment. The masks are 3, 15, 63, 255, 12, 48, 192. The excluded sets use two segments each, then zero padding. [Exact rates](results/tables.json) use per-bit charges rounded to units of 2⁻²⁰ bits. Selection bounds use outcome products with directed price rounding.
* [Intervention evidence](results/impulse.json) indexes destination, historical panel, surprise or other event, factual or three interventions (skip, isotropic, constant) and horizon. Each cell stores a total cost, with event counts and selected widths alongside it. No stream, tick-level trajectory or native state is published.
* [Substitution prices](results/attribution.npz) index destination, panel, mask and cumulative prefix. The post hoc check below grants free whole-query selection over every mask and panel together. It reproduces the minimum cost gap across all visits. It cannot enter eligibility.

```python
import numpy as np
with np.load("drift/results/paths.npz", allow_pickle=False) as a:
    baseline = a["costs"][:, :, 1, :273, -1].min(axis=2)
with np.load("drift/results/attribution.npz", allow_pickle=False) as b:
    best = b["prices"][:, :, :, -1].min(axis=(1, 2))
print((best - baseline).min(), np.maximum(baseline - best, 0).sum())
```

## Private reproduction

Use a separate disposable checkout with the [nine original homes and generation-four checkpoints](../predictive/REPRODUCE.md), the verified [weather data](../worlds/CONTINUATION.md), the native executable and the preceding published studies. Keep the original run intact. Set aside only the disposable copy of `drift/results`. Start with no `local/drift` in that copy. Use the same thread settings as above.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m drift.screen
python3 -m drift.verify --private
python3 -m drift.impulse --run
python3 -m drift.order --run
python3 -m drift.order_check
python3 -m drift.report --run
python3 -m drift.figure
python3 -m drift.attribution --run
make -f coupled/Makefile coupled-test
```

Run one comparison at a time. Historical fits, policy banks, retention, fragments and individual seeds have bounded, signature-checked checkpoints. An interrupted screen may resume with the same inputs, source and free comparison lock. Completed runs refuse to overwrite the summary. Compare prices, parameter triples, hash commitments, decisions and wake behavior. Timings and hashes that include elapsed time will vary.

## Accounting

| Receipt | CPU seconds | Elapsed seconds |
|---|---:|---:|
| [Fit, selection, support, query, retention prices, wake and controls](results/summary.json) | 1,272.602 | 399.613 |
| [Two independent intervention engines](results/impulse.json) | 26.834 | 9.993 |
| [Order analysis and public audit](results/order.json) | 29.002 | 29.420 |
| [Tables, retention and public audit](results/tables.json) | 18.785 | 18.935 |
| [Parameter attribution, repeated for verification](results/attribution.json) | 39.608 | 40.070 |
| **Current receipts from unrounded values** | **1,386.832** | **498.031** |
| [First substitution calculation before the display fix](https://github.com/sunghunkwag/ast-grammar-induction-prototype/blob/b4969cb/mind/drift/results/attribution.json) | 38.782 | 39.447 |
| **Including both substitution passes** | **1,425.613** | **537.478** |

Elapsed values sum individual job durations. The separate private audit took another 213.390 CPU seconds and 72.842 elapsed seconds. The independent exact order check took 1.055 CPU seconds over 1.065 seconds. Figure rendering took 2.406 CPU seconds over 2.432 seconds. The failed report launch used 1.594 CPU seconds before calculating anything. The table includes the full measurements in both substitution receipts. Shell timings for those two processes including import and display were 40.525 and 43.880 CPU seconds respectively. The [original donor training](../coupled/REPRODUCE.md), build, tests, private verification, clean export and publication are separate from the receipt totals. Tests and some analysis overlapped.

* [Detailed inventory](results/RESULTS.md#computation-and-restart) includes the 27-way search on each of 72 historical segments, the interpolated fit, 127,641,600 externally priced predictions and the inherited controls. Some counters overlap. The local and foreign fits each use eight 128-byte segments and the same 27-policy evaluation budget. The opportunity gate waives extra costs. The broader comparisons cannot establish equal-compute transfer.
* All 16 seed cells were produced in this run. The C sandbox executed 864 visits with 460,800 packet comparisons under matched schedules. The 44,369,664 neuron steps include 132,864 for restarting seed 16 at support byte 81. The remaining 952 predictions and synchronized state were identical.
* A second implementation uses visit order within each position and scaled complementary error functions. It reproduced the historical training, transferred settings, all new forecast hashes and prices including scratch replay, 1,260 retention segment evaluations and the selection diagnostics. Exact integer products checked 244,800 issued mixture forecasts within one wire unit. Two independent implementations also agreed on 113,632 single-update interventions with 681,792 alternative predictions and on the 576 substitution trajectories in each pass. These checks establish numerical reproducibility on the same observations. Independent replication on new domains remains open.
