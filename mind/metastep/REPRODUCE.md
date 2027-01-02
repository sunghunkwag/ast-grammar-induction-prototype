# Reproducing the recurrent optimizer experiment

Run from `mind` on `mind/living-core`. The Linux x86-64 machine provided four CPUs and 16 GiB. The run used Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Use one numerical library thread per worker. Compiler, library and font changes can affect hashes.

## Version history

* The [home registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7596e91) and [frozen implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d442c15) preceded historical training and subsequent scoring. They specify the only eligibility decision. The previous [Feature study](../featurefit/REPRODUCE.md) supplied the original representation, historical controls and motivation.
* The [directional test](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a6ee034) and [supplementary code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/dfd89b1) were published while the primary job ran and before inspecting results. Only the same home data enter the diagnostics. Query gradients are computed after scoring and cannot be used for fitting, prediction or qualification.
* Only the first 1,024 original bytes of each home entered historical fits. The new support [17225,17425) and query [17425,17625) use logical offsets. Weather alone uses [5600,5800) and [5800,6000) of the [verified continuation](../worlds/CONTINUATION.md). This is a different period in one familiar domain. The [comparison](results/RESULTS.md) includes that omission. All offsets are half-open and measured in bytes.
* The [primary results](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/108733f) include all home decisions and acquisition orders. The subsequent comparison of forecast and parameter averaging was explicitly post hoc. Its [question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/db48d19) followed inspection of the original order results. The [code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/695abe6) was frozen before that comparison. The [additional evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d7abc97) includes the independent replay, retention, derivative audit and forecast averaging. None can alter the decision.

## Compute and restart

| Production receipt | CPU seconds | Elapsed seconds |
|---|---:|---:|
| [Training, forecasts, controls, restart and scoring](results/summary.json) | 1,251.193 | 394.222 |
| [All 2,520 experience orders](results/order.json) | 15.849 | 15.960 |
| [Independent recipient replay, selection limits and retention inputs](results/diagnostic.json) | 187.590 | 76.131 |
| [Retention comparisons](results/retention.json) | 0.062 | 0.073 |
| [Two gradient calculations and finite differences](results/direction.json) | 170.594 | 59.836 |
| [Reconstruct and combine forecasts using two engines](results/blend.json) | 37.219 | 13.463 |
| [Order analysis for forecast averaging](results/averaging.json) | 1.494 | 1.513 |
| **Sum from unrounded receipts** | **1,664.001** | **561.198** |

The receipts cover the search, training, selection, replay and evaluation for this study, including controls. Elapsed times sum individual job durations. No interrupted cells were reused. Seven additional checks of training, order, recipient replay, retention, gradients, blends and averaging took 104.383, 17.506, 105.908, 1.756, 1.939, 3.104 and 5.628 elapsed seconds respectively, totaling about 564.695 additional CPU seconds from shell timings. Rendering the main report and two figures used another 33.828 CPU seconds over 34.415 elapsed seconds. The [original donor training](../coupled/REPRODUCE.md), compilation, tests, clean export and publication are separate. Some tests overlapped other work.

* Five independent objectives or update conditions on each of 72 segments produced 360 policies and 1,440 historical optimizer steps. Each step used a forward and reverse pass. Each final pre-quantization loss used a further forward pass. Total historical width losses were 29,491,200 with 23,592,960 width steps in the reverse passes. Each policy contains eight signed 16-bit coefficients. Each deployment carries at most 152 private states of 27 binary64 values before mixture evidence, stencil and temporary storage.
* Replay and Online each refitted 108 times on already disclosed prefixes, using 432 and 108 Adam steps respectively. Their forward passes scored 7,741,440 and 3,096,576 width losses and their private rebuilds used 3,096,576 further width steps combined. The 255 inherited paths include the previous feature training receipts and fresh prefix refits. The [work inventory](results/RESULTS.md#computation-memory-and-restart) separates costs that can overlap.
* The fixed, local and foreign comparisons all receive identical recipient observations. Paired Local and Step use eight 128-byte historical segments each, with identical iteration counts. Scratch controls use different work. The charged decision waives support, search, additional fitting, selection, storage and extra inference. Native schedules are matched in the sandbox. These facts limit what the opportunity study establishes about equal-compute transfer.
* [Independent diagnostic replay](results/diagnostic.json) prices all 13 new columns, including prefix refits, using the second engine. The private check repeats the calculation with the primary engine. Each pass reconstructs 1,944,000 predictions for the foreign selection analysis and checks 244,800 paired or final mixture forecasts against integer likelihood products. Historical retention uses 1,260 complete 128-byte evaluations. [Directional accounting](results/DIRECTION.md) covers both engines, centered differences and all four chronological fits.
* Each [forecast averaging engine](results/blend.json) reproduced the 28 distinct pair trajectories for nine domains, or 6,451,200 width updates, 30,643,200 contributions to 10,987,200 combined forecasts and 20,601 cumulative prices. Each additional policy in a blend requires another private readout bank. [Final storage and work](results/AVERAGING.md#work) give the four-way comparison.
* The sandbox ran 864 visits across all 16 paired seeds and compared 460,800 packets under two schedules. The 44,369,664 neuron steps include 132,864 for the restart check. Waking seed 16 after support byte 81 reproduced the remaining 952 predictions and synchronized state exactly. The independent engine recovered all 360 quantized policies across 72 historical segments. The largest absolute objective difference was 4.45 × 10⁻¹⁶ or less. Both engines validated the posterior products within one wire code unit. The [primary receipt](results/summary.json) contains the individual seed digests.

## Public checks

A clean export of `d7abc97` with no private checkpoints or raw data passed 70 focused tests, checked the public evidence and reproduced all 20 file hashes in 182.080 elapsed seconds (174.328 CPU seconds). The checks recalculate decisions and regenerate reports and charts using the archived prices. A fresh training run requires the private inputs below. Seven receipts pin 291 distinct files. The negative eligibility, order and retention decisions are expected.

The wider regression run passed 1,475 Python tests in 298 modules using up to three workers in 565.580 seconds after discovery (1,007.784 CPU seconds including discovery). The two later modules passed separately with five and three tests, bringing the total to 1,483 tests in 300 modules. The native checks passed, including the sandbox and coupled worker. The following commands reproduce the focused public checks.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_metastep*.py'
sha256sum metastep/results/* > build/metastep.sha
python3 -m metastep.verify
python3 -m metastep.order
python3 -m metastep.order_check
python3 -m metastep.report
python3 -m metastep.diagnostic
python3 -m metastep.retention
python3 -m metastep.direction
python3 -m metastep.blend
python3 -m metastep.averaging
python3 -m metastep.effects
python3 -m metastep.plot
sha256sum -c build/metastep.sha
```

A short check of the primary gate follows. The actual decision uses exact fractions of the stored binary64 prices.

```python
import numpy as np
with np.load("metastep/results/paths.npz", allow_pickle=False) as p:
    query = p["costs"][:, :, 1, :, -1]
gap = query[:, :, 258] - query[:, :, :258].min(axis=2)
paid = query[:, :, 0].sum() + 144 * (5504 + 51200 / 65536)
print((gap < 0).sum(), gap.mean(), 100 * np.maximum(-gap, 0).sum() / paid)
```

* [Primary evidence](results/paths.npz) indexes costs by seed, destination, fragment, column and cumulative prefix. The training array indexes home, historical segment, fit type and coefficient, in units of 1/4,096. Losses are in nats per bit before quantization, initially and after each optimizer step. The 136 acquisition rows per home cover eight panels, 127 nonempty even subsets in increasing mask order and Local. The full chronological Mean fit is stored separately. Forecast hashes use unsigned little-endian 16-bit codes.
* [Independent prices](results/diagnostic.npz) store 26 policies per destination in order of eight Step, eight Mean, eight Memoryless, Fixed and Local. Widths 2–17 precede the mixture. Window totals in bits cover bytes 33–128, 1–200, 1–25, 26–100 and 101–200 inclusive. The first window belongs to the shared archive format. The registered analysis uses the remaining four. Retention prices in units of 2⁻²⁰ bits index destination, seven masks, three groups and segment, with padding after two entries in excluded groups.
* [Directional evidence](results/direction.npz) contains the initial recurrent and memoryless losses, followed by 29 fitted losses in the order of eight Step, eight Mean, eight Memoryless, Local and the four chronological Step policies. Initial gradients, numerical derivatives and engine discrepancies are aggregate statistics. No per-bit forecasts or native states are published.
* [Blended prices](results/blend.npz) index destination, 763 unordered collections of disjoint segment pairs and the three cumulative prefixes. Collections are sorted first by count and then by ascending mask tuple. Counts are 28, 210, 420 and 105 for one through four pairs. The [post hoc analysis](AVERAGING.md) uses no further fitting.

## Private checks

Use a disposable checkout. Restore the [original nine homes and 16 generation-four checkpoints](../predictive/REPRODUCE.md) and the [weather continuation](../worlds/CONTINUATION.md). Retain prior published evidence. Begin without `local/metastep` and set aside only the disposable copy of `metastep/results`. Use the build and thread settings above.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m metastep.screen
python3 -m metastep.verify --private
python3 -m metastep.order --run
python3 -m metastep.order_check
python3 -m metastep.report
python3 -m metastep.plot
python3 -m metastep.diagnostic --run
python3 -m metastep.diagnostic --private
python3 -m metastep.retention --run
python3 -m metastep.retention
python3 -m metastep.direction --run
python3 -m metastep.direction
python3 -m metastep.blend --run
python3 -m metastep.blend
python3 -m metastep.averaging --run
python3 -m metastep.averaging
python3 -m metastep.effects
make -f coupled/Makefile coupled-test
```

Use one production job at a time. The comparison lock guards production. Resume an interrupted command only with the lock free and identical inputs and code. The primary run checkpoints historical training, policies, fragments and paired seeds. The diagnostic checkpoints each destination. Smaller jobs publish completion receipts atomically. Compare learned weights, wire digests, numerical arrays and decisions across runs. Timings and dependent hashes will vary.
