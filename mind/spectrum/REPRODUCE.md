# Reproducing the frequency population experiment

Run from `mind` on `mind/living-core`. Production used four CPUs and 16 GiB on Linux x86-64 with Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compiler, numerical libraries, optimizer versions and fonts can affect exact hashes.

## Decisions and versions

* The [opportunity protocol](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/4ae3838), [bounded correction analysis](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7d10fef) and [primary implementation and tests](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/24ffc4a) preceded scoring. The [primary archive](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a316c4a) reports the failure and all 2,520 schedules.
* The [diagnostic implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9edc7d6) was frozen after the main screen and before running the registered factor and capacity analyses. The [width summary](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7a38d4a) followed inspection of these capacity results. It is a post hoc tabulation of the [published evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/74cadba).
* The [smoothing question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9727d5d) followed inspection of the primary window results. Its [frozen implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c69ef35) preceded the intervention. The analysis cannot alter eligibility.

## Cost and restart

| Job | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Paired screen, fits, subset search, scoring and restart](results/summary.json) | 649.48 | 199.87 |
| [Order analysis](results/order.json) | 7.97 | 8.03 |
| [Replay, decomposition and capacity](results/diagnostic.json) | 185.28 | 82.63 |
| [Smoothing intervention](results/shrinkage.json) | 13.37 | 13.43 |
| **Sum of unrounded production receipts** | **856.10** | **303.95** |

These totals cover the four production calculations and their internal audits. None reused partial work. The subsequent public width table and its audit used 11.60 additional CPU seconds and 11.60 elapsed seconds on the first rendering. The [earlier native training](../coupled/REPRODUCE.md), builds, external verification, test runs, figure rendering and publication are outside these receipts. The receipts count elapsed time within each job, excluding time between jobs.

* The [work inventory](results/RESULTS.md#computation-memory-and-restart) covers 179,496 complete historical groups across 16 widths, 1,260 historical fits and 225 projections onto reduced features. It includes 864 native visits, 460,800 packets compared across schedules, 84,787,200 external control prices and 2,030,400 subset, volume and final removal prices. Restart used 132,864 of the 44,369,664 native neuron steps. Seed 16 woke after support byte 81 and reproduced the remaining 952 predictions and synchronized state.
* The acquisition analysis reused 1,143 destination and subset fits. Sparse replay checked 2,448 width paths and 153 mixed paths over 1,600 bits each, plus 952 repeated bits per path. It checked the exact posterior tolerance at 129,600 outputs, reconstructed nine component paths at support-selected widths and computed bounds for 144 home and width combinations. Smoothing analysis replayed 216 original paths and priced 144 interventions, a total of 9,216,000 width forecasts.
* The original denominator is 158,437.371199 pooled raw bits plus 144 × (5,504 + 51,200 / 65,536), or 951,125.871199 charged bits. The threshold required 132.10082 saved bits per visit on average. The existing multipath worker declares 14,752 program bits and each candidate table occupies 5,184 bytes. The gate waives extra fitting, support, search, inference, selection and storage. This is an optimistic feasibility test with equal native schedules and matched historical training volume in the paired comparison. Equal total compute for a new learner remains untested.

## Public reproduction

The full target passed native checks and 1,103 Python tests. The two later smoothing tests and the width test passed separately. A [clean export](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/70bd473) without local observations or checkpoints passed 47 study tests and matched all 14 result hashes after regenerating reports and the figure. Printed scientific failures are expected. The verifying commands exit successfully.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_spectrum*.py'
sha256sum spectrum/results/* > build/spectrum.sha
python3 -m spectrum.verify
python3 -m spectrum.report
python3 -m spectrum.order
python3 -m spectrum.order_check
python3 -m spectrum.diagnostic
python3 -m spectrum.resolution
python3 -m spectrum.shrinkage
python3 -m spectrum.plot
sha256sum -c build/spectrum.sha
```

Open archives with NumPy and `allow_pickle=False`. The public audit recomputes fits, prices from saved aggregates, decisions and schedule comparisons. Full prediction replay and recomputing the likelihood certificates require the original observations.

* [Primary evidence](results/paths.npz) includes prefix prices indexed by 16 seeds, 9 homes, 2 fragments, 191 paths and 3 prefixes, and forecast hashes over little-endian 16-bit wire codes. The training statistics index home, segment, width, cell and hit or exposure. The policy hashes cover eight donor panels, 127 nonempty even subsets in increasing mask order, and the historical local fit. Separate fields record the four volume controls and final movement removal.
* [Diagnostic arrays](results/diagnostic.npz) include support costs and widths. The prices index home, panel, window, rule and component (count, identity, wire total). The rule order is Spectrum, Online, Local, Neutral, No movement, No population, No long, No direct, No bits. Bounds index home, width, relaxation (count, status, fixed) and precision (ideal, wire) in microbits. The archive includes complete-group tangent gaps and witness digests.
* [Smoothing evidence](results/shrinkage.npz) records prices and hashes for the original full, short-only and pooled paths followed by the tied long and tied short projections. No raw streams or private checkpoints are published.

## Private replay

In a disposable copy, use the [checkpoint guide](../predictive/REPRODUCE.md) to restore the original nine homes and all 16 generation-four states. Keep prior evidence through the [graph study](../links/REPRODUCE.md) and restore the [weather continuation](../worlds/CONTINUATION.md). Use the build and thread limits above. Start without `local/spectrum` and move aside only the disposable copy of `spectrum/results`.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m spectrum.screen
python3 -m spectrum.verify --private
python3 -m spectrum.report
python3 -m spectrum.order --run
python3 -m spectrum.order_check
python3 -m spectrum.plot
python3 -m spectrum.diagnostic --run
python3 -m spectrum.diagnostic --private
python3 -m spectrum.resolution
python3 -m spectrum.shrinkage --run
python3 -m spectrum.shrinkage --private
make -f coupled/Makefile coupled-test
```

Production uses the exclusive comparison lock. Resume only an unfinished job when the lock is free. The primary run uses bounded training and fit checkpoints per home and atomic seed receipts. Secondary replay jobs use per-home checkpoints and schedule tabulation writes one completion record. Compare numerical arrays, forecast hashes and decisions. Timing fields and dependent hashes will differ.
