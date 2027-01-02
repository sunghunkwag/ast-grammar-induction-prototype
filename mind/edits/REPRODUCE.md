# Reproduce the private program edit study

Run from `mind` on `mind/living-core`. The experiment used Linux x86-64, four CPUs, 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compiler, numerical library and font changes can affect digests.

## Decisions

1. The [registration](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/114dde5) preceded implementation. The [protocol](SCREEN.md) fixes the grammar, proposal table, training, comparisons, two thresholds and interpretation of reused observations. Two fresh support and query pairs remained at the time. They stayed reserved.
2. The [frozen primary engines and tests](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e221ff0) were pushed before training and scoring. The sandboxed learner supplies the original C controls. The external Python judge prices counterfactual edit trajectories using only earlier disclosed observations to issue a forecast. Only the judge uses hindsight in the explicit capacity and fallback calculations.
3. During the primary run, before inspecting outcomes, we published the [specialization question and report code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/94832d6) and a [timing correction](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0d7bae1). The latter documents the structurally impossible early superiority requirement. The original failure stands. Neither additional calculation can change the threshold.
4. The [diagnostic engines and tests](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/70ff4cd) were pushed before scoring position, timing and survival. The study uses one worker for these checks alongside three independent regression workers.

## Data boundary

Retain the [Set sample](../setread/REPRODUCE.md). Use eight disjoint 128-byte historical segments from original bytes [0,1024) of each of the nine homes. Always exclude the destination from foreign fitting. Support occupies [18025,18225) and query [18225,18425). Weather alone uses [6400,6600) and [6600,6800) of the [verified later period](../worlds/CONTINUATION.md). Ranges are half-open. Both the initial period and the later weather digest are verified. The query observations and baseline results had already been used. All conclusions are exploratory.

The [compact archive](results/paths.npz) keeps only the seven freshly repeated native and neutral columns followed by the 13 private program paths. For the complete 312-column inventory, insert columns 7–298 from the [Set archive](../setread/results/paths.npz) between them. The [summary](results/summary.json) gives the full labels, per-seed digests, input hashes, selection indices and computational counts. All checkpoint states and per-bit codes remain local. Public `states` entries are digests. Seed-dependent policies use eight historical panels twice.

## Public reproduction

No raw data, private checkpoints or network access are needed in a clean export. Source and prior public receipts must be present.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
sha256sum edits/results/* > build/edits.sha
python3 -m unittest discover -s tests -p 'test_edits*.py'
python3 -m edits.verify
python3 -m edits.order
python3 -m edits.order_check
python3 -m edits.report
python3 -m edits.diagnostic
python3 -m edits.figure
sha256sum -c build/edits.sha
```

The following independent calculation uses exact fractions of the archived binary64 prices. It checks the upper estimate against 299 original options, then the realized policy opportunity against the 306 paths including the new references. The fallback takes the lower whole-query price in hindsight. Both tests require 2% before display rounding.

```python
from fractions import Fraction
import numpy as np

with np.load("setread/results/paths.npz", allow_pickle=False) as f:
    old = f["costs"][:, :, 1, :, 2]
with np.load("edits/results/paths.npz", allow_pickle=False) as f:
    extra = f["costs"][:, :, 1, 7:, 2]
    floors = f["bounds"][:, 3]
paid = upper = realized = Fraction()
for i, w in np.ndindex(16, 9):
    paid += Fraction(float(old[i,w,0])) + 5504 + Fraction(51200,65536)
    best = Fraction(float(old[i,w].min()))
    upper += max(0, best - Fraction(float(floors[w])))
    base = min(best, Fraction(float(extra[i,w,:7].min())))
    realized += max(0, base - Fraction(float(extra[i,w,7])))
print(float(100*upper/paid), float(100*realized/paid), 50*min(upper,realized) >= paid)
```

## Private reproduction

Use a disposable checkout with the [verified homes and generation-four checkpoints](../predictive/REPRODUCE.md), [weather continuation](../worlds/CONTINUATION.md), prior evidence and native executable. Keep the original results intact. Set aside only the disposable copy of `edits/results` and start with no `local/edits` there. Use the same numerical thread settings.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m edits.screen
python3 -m edits.verify --private
python3 -m edits.order --run
python3 -m edits.order_check
python3 -m edits.report --run
python3 -m edits.diagnostic --run --workers 1
python3 -m edits.figure
make -f coupled/Makefile coupled-test
```

The exclusive comparison lock protects experiment runs. The halt command is `python3 halt.py`. Resume an interrupted screen or diagnostic with the identical inputs and command after checking the lock. Completed runs refuse to replace their receipts. Local cells cover training, fragments, retention, seeds and position diagnostics. Compare prices, hashes of trajectories, policies, counts and decisions across reproductions. Timing values and receipts that incorporate them can differ.

## Reading the evidence

* Costs index seed, destination, support or query, compact path and cumulative prefix (25, 100 or 200 bytes). Accuracy and changed counts cover the 13 new paths in order. The training array indexes home, segment, parent depth, action, previous-gain bin, then gain sum and count. Each historical table contributes 65,408 delayed training targets across overlapping widths and parent programs.
* The 136 history entries are eight single panels, 127 nonempty even subsets in increasing bitmask order, then Local. Policy, active schedule and mixed forecast digests distinguish different parameters from different actions and predictions. The three final ablations are Shuffle, Shallow and Direct. [Acquisition](results/ORDER.md) uses exact archived price arithmetic. [Retention](results/RETENTION.md) prices all 1,024 bits per segment at 2⁻²⁰-bit resolution. Its axes are destination, mask, evaluation set and segment, with zero padding for excluded sets.
* The trial array indexes destination, fragment, panel, method, resulting depth, refine or predict error, then nine statistics. They count proposed, validated, positive, adopted, won again and tied again, followed by validation savings, subsequent savings in integer units and tested ticks. [Survival](results/SURVIVAL.md) uses only the query entries. The timing and specialization [receipt](results/diagnostic.json) retains aggregate window prices and six price floors. The public audit checks these values against the overlapping primary measurements. Regenerating the primary likelihood products and validating the hidden raw paths require private replay.

## Cost and verification

The [work inventory](results/RESULTS.md#computation-and-restart) covers all primary bank construction, historical fitting, query replay, comparisons, search and retention. It includes 1,304,709,120 individual width and program codes and 9,250,560 recipient refit pairs. The position diagnostic rebuilt 134,784,000 codes. Counts describe overlapping work. For the opportunity calculation each visit pays the original column-zero raw loss plus 5,504 program bits and 51,200 steps priced at 1/65,536 bit per step. Total charges came to 959,601.435919 bits. All extra analysis, fitting and search were free in this optimistic screen. A native equal-compute evaluation was ineligible.

* The judge compared 460,800 packets over 864 sandbox visits. The sandbox used 44,369,664 neuron steps, including 132,864 for an extra wake from support byte 81 on seed 16. All 952 remaining codes and the synchronized state matched. The original [donor training](../coupled/REPRODUCE.md) and the [Set screen](../setread/REPRODUCE.md) are earlier costs. Set used 1,618.667 CPU seconds over 503.841 seconds in its primary receipt. Here we reused 134,553,600 prices across 292 paths.
* Independent replay checked 126 primary private cells and 4,746,240 posterior codes including retention against exact likelihoods within the registered one-code tolerance. It used 651.986 CPU seconds over 172.253 seconds. Independent rational verification of acquisition orders used 1.464 CPU seconds over 1.481 seconds. Rendering the figure used 3.294 CPU seconds over 3.338 seconds.

| Receipt | CPU seconds | Elapsed seconds |
|---|---:|---:|
| [Training, search, native checks and primary scoring](results/summary.json) | 550.359 | 181.732 |
| [Acquisition orders](results/order.json) | 1.971 | 1.993 |
| [Reporting and retention](results/tables.json) | 1.206 | 1.207 |
| [Specialization and opening](results/diagnostic.json) | 242.095 | 246.655 |
| **Sum before rounding** | **795.631** | **431.587** |

The four receipts omit interpreter startup and final writes. The corresponding full commands took 551.876, 3.016, 3.501 and 243.528 CPU seconds over 183.089, 3.050, 3.508 and 248.107 seconds respectively. Together with independent private replay, independent order verification and rendering this gives **1,458.665 CPU seconds** over **614.826 summed command seconds**. Original data preparation, earlier studies, software development, regression tests and clean export verification are separate. Some validation ran concurrently.

## Validation record

A clean Git export of [the evidence commit](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0e7abebb157bd4ad5023b55cd056a880c1845196) rebuilt the sandbox and ran 59 focused tests without private inputs or checkpoints. It reproduced the primary decision, both order analyses, the tables, the diagnostic summaries and the chart. All 13 result hashes matched. Export and verification took 56.365 CPU seconds over 57.162 seconds. Four receipts pin 63 distinct inputs. All 151 private checkpoints stayed local, comprising 72 training, 36 retention, 18 recipient, 16 seed and nine position cells.

The three-worker regression run passed 1,673 Python tests in 333 modules using 1,030.060 CPU seconds over 358.046 seconds including discovery. Native sandbox, invariants, hiring, trust, fusion and coupled checks also passed. The focused export tests are a subset of the regression coverage.
