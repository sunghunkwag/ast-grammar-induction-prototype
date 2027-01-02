# Reproducing Horizon

Use the `mind` directory on branch `mind/living-core`. The run used four CPUs and a 16 GiB limit on Linux x86-64 with Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Use matching numerical libraries, compiler and fonts for binary and plot hashes. All work here is exploratory.

## Decision history

1. [24198b3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/24198b3) registered the [spent-pair screen](SCREEN.md) on top of 750980e before building the method. Both charged comparisons had to meet 2% before registering a prospective screen.
2. [5224400](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5224400) froze training on closed windows, forecasting, controls, work counts, ceiling and verification. [60a86a3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/60a86a3) froze order sensitivity, retention, reporting and the figure before the primary run. The two implementations agreed on a complete synthetic query before home scoring.
3. [c084502](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c084502) specified the [probe and address interventions](DIAGNOSTIC.md) during the primary run before inspecting outcomes. Review caught a position-count timing error in the grouped calculation before running the probe. The usable earlier rows at relative tick t number floor(t/w) minus floor(7/w), bounded below by zero. [d84befa](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d84befa) froze the corrected calculation, independent streaming check and tests before auxiliary scoring.
4. After seeing the gap between per-bit and block ceilings, [a1aabd1](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a1aabd1) specified a [post hoc timing test](DWELL.md). [cc788ad](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/cc788ad) froze both optimizers before scoring. Neither supplementary test changes eligibility.

## Inputs and evidence

Check the [original inputs and checkpoints](../predictive/REPRODUCE.md) and [later weather period](../worlds/CONTINUATION.md). Train on eight independent 128-byte segments in the first 1,024 original bytes per home. Fit foreign projections without the destination. Local alone uses the destination. Support [18025,18225) and query [18225,18425) start empty. Weather uses [6400,6600) and [6600,6800) in the verified continuation. These observations were already scored in Set, Edit and Align. No fresh or sealed observations entered this study.

The [summary](results/summary.json) pins source and input digests, label order, native seed receipts, checkpoint wake, prices and workload. The [public archive](results/paths.npz) contains aggregate prices, integer sufficient statistics, correctness and change counts, and digests. No private streams, forecast arrays or neuron checkpoints are required for public verification.

* Costs are indexed by seed, home, support or query, compact path and prefix (25, 100, 200 bytes). Reconstruct columns 0–298 from Set, 299–311 from Edit, 312–324 from Align and 325–337 from Horizon. Compact columns 0–6 match across all four archives. Public verification also checks forecast digests and identical prices for repeated paths.
* Training indexes home, segment, objective, row and column. Objective order is Horizon, Permute, Immediate and Late. The quantized matrices reproduce the projections. For each destination the eight single panels precede all 127 even nonempty subsets by increasing mask and the Local fit. Final control order is Permute, Immediate and Read. The [acquisition orders](results/ORDER.md) use exact archived binary64 prices. [Retention](results/RETENTION.md) uses integer units of 2⁻²⁰ bits over complete 1,024-bit segments and the [original folds](../partial/RETENTION.md).
* [Diagnostic prices](results/diagnostic.json) index home, path and delay. The 36 paths consist of eight panels each of Horizon, Immediate, Permute and Late, followed by Axis, Random, Local and Position. Each price sums 1,560 rows across 16 widths in 2⁻²⁰ bit units. The [timing receipt](results/dwell.json) uses 2⁻⁴⁰ bit units and indexes home, rounding direction, then minimum spacing, with fixed 16-bit blocks and whole queries appended.

## Public verification

Use a clean checkout with the earlier evidence present. The verifier rebuilds the decision and downstream results from the archived evidence. Per-tick prices, forecasts and optimizers require private inputs for a fresh computation.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum horizon/results/* > build/horizon.sha
python3 -m unittest discover -s tests -p 'test_horizon*.py'
python3 -m horizon.verify
python3 -m horizon.order
python3 -m horizon.order_check
python3 -m horizon.report
python3 -m horizon.diagnostic
python3 -m horizon.dwell
python3 -m horizon.figure
sha256sum -c build/horizon.sha
```

The two decisions can also be checked directly from public prices. Column zero of bounds gives the conservative whole-query price floor. The corresponding savings are an upper bound.

```python
from fractions import Fraction as F
import numpy as np

panels = []
for name in ("setread", "edits", "align", "horizon"):
    with np.load(f"{name}/results/paths.npz", allow_pickle=False) as src:
        query = src["costs"][:, :, 1, :, 2]
        if panels:
            assert np.array_equal(panels[0][:,:,:7], query[:,:,:7])
            query = query[:,:,7:]
        panels.append(query)
        if name == "horizon":
            floors = src["bounds"][:,0]
paths = np.concatenate(panels, axis=2)
assert paths.shape == (16, 9, 338)
paid = oracle = gain = F()
for i, w in np.ndindex(16, 9):
    row = list(map(F, paths[i,w].tolist()))
    paid += row[0] + 5504 + F(51200,65536)
    oracle += max(0, min(row[:325]) - F(float(floors[w])))
    gain += max(0, min(row[:332]) - row[332])
print(float(paid), float(100*oracle/paid), float(100*gain/paid), 50*min(oracle,gain) >= paid)
```

## Full replay and interruption

Use a separate disposable checkout with the verified streams, original generation-four checkpoint set, native build and numerical settings above. Keep the published results and private worktree intact. In the disposable checkout move only its copy of `horizon/results` aside and start with no `local/horizon` receipts. The original studies' public files must stay in place.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m horizon.screen
python3 -m horizon.verify --private
python3 -m horizon.order --run
python3 -m horizon.order_check
python3 -m horizon.report --run
python3 -m horizon.figure
python3 -m horizon.diagnostic --run
python3 -m horizon.dwell --run
make -f coupled/Makefile coupled-test
```

Drivers hold the exclusive comparison lock during private runs. The controlled stop command is `python3 halt.py` in the same worktree. After interruption check the lock and repeat the identical unfinished command. Drivers check completed cell digests and refuse to overwrite final receipts. If a receipt is complete, use the public command without `--run` to check or render missing reports. Compare prices, digests, exact decisions and counts. CPU times and receipts incorporating timings can vary.

## Work and accounting

Every visit pays its original column-zero loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step. The total was 959,601.435919 bits. The required saving was 19,192.028718 bits. Free fallback and extra uncharged fitting, storage and search favor the candidate. This screen cannot establish performance at equal native compute.

| Stage | Receipt CPU seconds | Receipt elapsed seconds | Command CPU seconds | Command elapsed seconds |
|---|---:|---:|---:|---:|
| [Primary screen](results/summary.json) | 340.379 | 114.391 | 341.696 | 115.702 |
| Independent private replay | — | — | 461.319 | 124.861 |
| [Order study](results/order.json) | 2.132 | 2.140 | 3.699 | 3.708 |
| Independent order check | — | — | 1.066 | 1.082 |
| [Reports and retention](results/tables.json) | 1.663 | 1.669 | 2.831 | 2.839 |
| Figure | — | — | 3.329 | 3.347 |
| [Delayed forecasts and interventions](results/diagnostic.json) | 56.129 | 56.713 | 58.291 | 58.876 |
| [Timing bounds](results/dwell.json) | 23.380 | 23.768 | 25.138 | 25.543 |
| **Total before rounding** | **423.683** | **198.680** | **897.369** | **335.958** |

Command times include the work in the receipts, startup and writing. The [full inventory](results/RESULTS.md#computation-and-restart) records 1,133,568 training windows across widths, 4,896 historical projections, 216 online refits, 54,835,200 recipient width forecasts and 20,643,840 retention width forecasts. These counters overlap. The inherited 318 non-native paths reuse 146,534,400 prices. Earlier primary receipts record 1,618.667 CPU seconds for Set, 550.359 for Edit and 296.461 for Align. Those runs, original [donor training](../coupled/REPRODUCE.md), input preparation, software development, tests and export checks are separate.

* The sandbox made 864 visits, comparing 460,800 packets and using 44,369,664 neuron steps including 132,864 for the seed 16 restart at support byte 81. All 952 remaining native forecasts and the synchronized state agreed. A separate private projection wake reproduced 952 remaining predictions.
* Independent replay checked 126 training, recipient and retention cells. Of 4,746,240 path predictions, 4,717,440 width mixtures were checked against arbitrary-precision likelihoods within one wire unit and 28,800 five-way mixtures were checked using exact integer rounding. A partial training queue was restored at bit 648.
* Two calculations each produced 64,696,320 auxiliary codes, with a streaming wake at bit 648. The timing replay checked 1,944,000 forecasts and two dynamic programs agreed on all 414 rounded optima. All 160 checkpoints stayed private, including 16 native receipts and nine cells for each supplementary study. Reopening the 18 supplementary cells from a new process matched all source and data keys, saved prices and probe digests in 2.546 CPU seconds over 2.555 seconds including two checks of home means.

## Verification record

A clean export of [f8a6bb9](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f8a6bb994247cb0fc2d6417d173b34eb60f8db4c) without private data rebuilt the sandbox, passed all 75 Horizon tests, verified both decisions and both order calculations, and reproduced all 13 evidence files byte for byte. The export used 65.517 CPU seconds in 67.244 elapsed seconds. Five receipts bind 76 distinct inputs.

The three-worker regression passed all 1,799 tests in 351 modules present at launch in 876.283 CPU seconds over 304.310 elapsed seconds. The nine additional timing tests passed in a 26-test subset in 4.968 CPU seconds over 5.018 seconds and again in the clean export. Final discovery counted 1,808 tests in 353 modules. The six native sandbox, invariant, hiring, trust, fusion and coupled checks passed in 0.152 CPU seconds over 0.155 seconds. All six driver identities passed a separate stop check using disposable processes in an isolated directory. Regression and export overlapped single-worker analysis. The focused test counts overlap the broader suite.
