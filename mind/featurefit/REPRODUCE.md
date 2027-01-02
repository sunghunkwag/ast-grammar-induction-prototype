# Reproducing the feature learning experiment

Work in `mind` on `mind/living-core`. The original Linux x86-64 environment provided four CPUs and 16 GiB. Versions were Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compiler, font and library differences may affect hashes.

## Versions and scope

* The [registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ba1c366) preceded the opportunity calculation. The [frozen implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f385e83) preceded fitting and pricing. The original homes supplied logical support [16825,17025) and query [17025,17225). Only weather used [5200,5400) and [5400,5600) of the [verified continuation](../worlds/CONTINUATION.md). The first 1,024 original bytes per home supplied all historical fits.
* The [combination question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/1eb48fd) was recorded during the primary run before looking at scores. The [diagnostic code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/021b346) was pushed after the primary decision and before running those calculations. [Primary evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/48865d3) includes the order test.
* The [post hoc training proxy question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/4cc2571) and [code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2455ad4) preceded that specific comparison on spent queries. [Diagnostic evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e503a17) includes the proxy results and historical retention. The subsequent [decomposition](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0fb8391) uses aggregate prices only. Its width choices and figure are explanatory. No follow-up can change eligibility.

## Accounting

| Production receipt | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Training, all controls, acquisition fits, scoring and restart](results/summary.json) | 976.810 | 305.463 |
| [All 2,520 acquisition orders](results/order.json) | 18.759 | 19.147 |
| [Recipient reproduction, forecast combinations, selection limits and retention inputs](results/diagnostic.json) | 220.682 | 86.219 |
| [Retention contrasts](results/retention.json) | 0.064 | 0.064 |
| [Training proxy and deployed forecasts, both engines](results/objective.json) | 5.141 | 5.237 |
| **Sum from unrounded receipts** | **1,221.456** | **416.131** |

These receipts include the physical search and evaluation work of this screen. No interrupted production cells were reused. Elapsed values sum job times. The extra private training verification, independent order check, private recipient reproduction, retention check and proxy audit took 62.936, 9.761, 83.699, 1.205 and 2.604 elapsed seconds respectively, totaling approximately 352.889 additional CPU seconds from shell timings. The post hoc table and second chart took 4.854 elapsed seconds including imports, 4.714 CPU seconds. [Prior donor training](../coupled/REPRODUCE.md), building, tests, other rendering, the clean public export and publication are separate. Some verification and tests overlapped.

* The [inventory](results/RESULTS.md#computation-memory-and-restart) counts 144 trained matrices, 1,152 historical Adam steps and 15,925,248 scored historical width predictions including the final objective evaluation. Scratch replay and online training added 864 and 108 Adam steps respectively. The screen priced 114,278,400 external predictions and an additional 1,958,400 acquisition forecasts. Both primary training arms used 1,024 bytes per paired fit. A transferred map takes 288 bytes. Eight-map combinations use eight readout banks.
* The native sandbox ran 864 visits, comparing 460,800 packets under two schedules. The 44,369,664 neuron steps include 132,864 for the restart. Waking seed 16 after byte 81 exactly reproduced the remaining 952 predictions and synchronized state. Independent historical training reproduced all 72 segment fits with maximum absolute objective discrepancy 2.23 × 10⁻¹⁶ or less. All quantized weights agreed. Before data, synthetic tests checked gradients by finite differences, resets, state copies, suffix changes and component removals.
* The two recipient engines reproduced all 13 new columns including scratch prefix fits and the acquisition forecasts. Each pass tested 244,800 Feature mixture codes against exact integer products within one code unit. It also checked 244,800 adaptive map combinations. Those combinations required 35,251,200 additional width updates per pass. The [selection analysis](results/ENVELOPE.md) compared 1,944,000 already mixed codes. The [proxy analysis](results/OBJECTIVE.md) reconstructed 4,147,200 width forecasts per engine.
* The eligible numerator is the sum of positive savings from adding column 246 to columns 0–245. The denominator is 166,694.873674 raw pooled bits plus 144 × (5,504 + 51,200 / 65,536) for 959,383.373674 bits. Extra fitting, support, selection, search, inference and storage are waived. The actual multipath worker declares 14,752 program bits. Native schedules have matched budgets. No compute-matched native learner trial was authorized.

## Public verification

A clean export of `e503a17` with no private streams or checkpoints passed 64 feature tests and reproduced all 16 artifact hashes in 111.396 elapsed seconds. Adding just the four tracked files of `0fb8391` to that export passed the three new accounting tests and reproduced both additional artifacts. All 18 hashes agreed. The C checks passed, including sandbox, fusion and coupled workers. The broader run executed 1,405 Python tests in 285 modules using up to three workers in 367.940 seconds after discovery. The two later modules passed separately with five and three tests. Final discovery found 1,413 tests in 287 modules. The commands below verify the complete feature study. The negative eligibility and retention decisions are expected.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_featurefit*.py'
sha256sum featurefit/results/* > build/featurefit.sha
python3 -m featurefit.verify
python3 -m featurefit.report
python3 -m featurefit.order
python3 -m featurefit.order_check
python3 -m featurefit.diagnostic
python3 -m featurefit.retention
python3 -m featurefit.objective
python3 -m featurefit.plot
python3 -m featurefit.decompose
sha256sum -c build/featurefit.sha
```

For a direct check of the decision, load the [primary array](results/paths.npz) without pickle. The smallest and mean excess over Base are 62.76179 and 207.78288 bits per query. No visit contributes a positive saving.

```python
import numpy as np
with np.load("featurefit/results/paths.npz", allow_pickle=False) as p:
    c = p["costs"][:, :, 1, :, -1]
gap = c[:, :, 246] - c[:, :, :246].min(axis=2)
paid = c[:, :, 0].sum() + 144 * (5504 + 51200 / 65536)
print(gap.min(), gap.mean(), 100 * np.maximum(-gap, 0).sum() / paid)
```

* Primary prices index seed, destination, support or query, path and cumulative prefix. Training maps index home, historical segment, full or blocked gradient and a 12 by 12 array of signed 16-bit weights in units of 1/4,096. Losses cover the initial and eight updated maps. The 136 acquisition rows per home contain eight panels, 127 nonempty even subsets in ascending mask order and Local. Hashes cover little-endian 16-bit codes.
* [Diagnostic arrays](results/diagnostic.npz) contain retention totals in 2⁻²⁰ bits per segment, the selection limits and consensus prices. Retention indexes destination, mask, group and segment, padding the two excluded groups with zeros after their second entry. Consensus indexes destination, panel, source, rule or member and prefix. No tick forecasts are included.
* [Objective totals](results/objective.npz) index home, map, predictor and window in bits. The map order is eight transferred, eight blocked-gradient, untrained and local. Predictors cover widths 2–17 and their deployed mixture. Windows in bytes are 33–128, 1–200, 1–25, 26–100 and 101–200 inclusive. The [decomposition](decompose.py) uses just these totals.

## Private reproduction

Use a disposable checkout. Restore the [original nine homes and 16 generation-four states](../predictive/REPRODUCE.md) and the [weather continuation](../worlds/CONTINUATION.md). Preserve earlier evidence through [Ridge](../ridge/REPRODUCE.md). Start without `local/featurefit` and set aside only the disposable copy of `featurefit/results`. Build and limit threads as above.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m featurefit.screen
python3 -m featurefit.verify --private
python3 -m featurefit.order --run
python3 -m featurefit.order_check
python3 -m featurefit.report
python3 -m featurefit.plot
python3 -m featurefit.diagnostic --run
python3 -m featurefit.diagnostic --private
python3 -m featurefit.retention --run
python3 -m featurefit.retention
python3 -m featurefit.objective --run
python3 -m featurefit.objective
python3 -m featurefit.decompose
make -f coupled/Makefile coupled-test
```

Run one production command at a time. The comparison lock guards the work. Resume only with a free lock, identical inputs and pinned code. The primary run saves historical fits, fragment results and seed cells. The diagnostic saves each home. Smaller jobs publish completion receipts atomically. Compare numerical arrays, hashes of learned weights and forecasts, decisions and restart identities across reruns. Timings and dependent receipt hashes will vary.
