# Reproducing rank transfer and its limits

Work in `mind` on `mind/living-core`. The experiment ran on Linux x86-64 with four CPUs and 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compiler versions, numerical libraries and fonts can affect exact hashes.

## Decision history

* The [home protocol](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ccd175c) and [paired implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/17b56dc) were pushed before measurement. The [support intervention](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8c0e606) was registered while the paired screen was running, before inspecting scores.
* The [replay, ideal ceiling and support code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2c27796) were frozen before running those diagnostics. The [primary and order evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/1594eed) and [two secondary analyses](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7d069ba) retain the original rejection.
* The [rounding sensitivity](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f71f683) was specified after inspecting the ideal ceiling, then [frozen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c108c74) before checking exact posterior products. The result cannot authorize a second attempt on these queries.

## Cost of measurement

| Job | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Historical fits, subset search, paired visits and wake](results/summary.json) | 630.62 | 196.18 |
| [Order analysis](results/order.json) | 5.59 | 5.64 |
| [Independent replay and ideal ceilings](results/diagnostic.json) | 47.83 | 27.12 |
| [Private history intervention](results/warm.json) | 92.32 | 92.63 |
| [Rounding and posterior checks](results/wire.json) | 33.43 | 33.52 |
| **Total from unrounded receipts** | **809.79** | **355.09** |

These totals sum the five production jobs including internal audits. No job reused a partial receipt. Earlier [coupled training](../coupled/REPRODUCE.md), builds, standalone verification including repeat private replays, tests, plotting and publication are outside these timings.

The [inventory](results/RESULTS.md#computation-memory-and-restart) counts 356,688 historical transitions across 32 representations, 1,260 fits including the 36 growing-volume comparisons, 864 visits to the sandbox and 460,800 packets compared across schedules. The worker used 44,369,664 neuron steps, including 132,864 for the restart. Seed 16 resumed after 648 support bits and reproduced the next 952 outputs and final state. The acquisition analysis reuses all subset fits. Each of the two likelihood analyses replays 2,592 individual and 81 mixed wire paths, including a copied-state continuation. The history intervention priced 47,923,200 member forecasts and 1,497,600 mixtures including suffix controls.

The charge was 164,250.753220 pooled raw bits plus 144 × (5,504 + 51,200 / 65,536), a total of 956,939.253220 bits. Reaching 2% required 132.90823 bits saved per visit on average. The original screen waives fitting, search, selection, support, extra inference and storage. A transferred set of 32 tables occupies 4,096 bytes. The existing multipath worker declares 14,752 program bits. Matching native schedules and historical sample size here does not demonstrate equal total compute in a new learner trial.

## Public reproduction

A [clean Git export](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b2e4290) without private data or checkpoints passed 53 study tests and reproduced all 14 result hashes. The full working checkout passed 960 Python tests and all native checks. The order and support checks print False for failed scientific criteria. A successful audit exits with status zero.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_copula*.py'
sha256sum copula/results/* > build/copula.sha
python3 -m copula.verify
python3 -m copula.report
python3 -m copula.order
python3 -m copula.order_check
python3 -m copula.diagnostic
python3 -m copula.warm
python3 -m copula.wire
python3 -m copula.plot
sha256sum -c build/copula.sha
```

Use `allow_pickle=False` for NumPy archives. Public audits validate input and source digests, recompute historical fits and price comparisons, enumerate schedules and regenerate the reports. Reproducing each forecast, likelihood witness and exact posterior check requires the original streams.

* [Paths](results/paths.npz) include prefix charges for 16 seeds × 9 homes × 2 fragments × 157 paths × 3 prefixes and SHA-256 digests of little-endian 16-bit forecasts. Historical counts use home × segment × representation × previous rank × current rank. The 136 policy columns are eight single-segment panels, 127 nonempty even subsets by increasing mask and the local fit. Growing-volume fits are stored separately.
* [Ideal certificates](results/diagnostic.npz) store lower and upper losses in microbits, tangent gaps in units of 2⁻²⁴ nats, and digests for witnesses and forecasts. [Support evidence](results/warm.npz) contains prefix charges and path digests by home, seed, history treatment and comparator. [Rounding evidence](results/wire.json) stores 288 relaxed floors and tangent gaps, plus posterior check counts and work receipts. No raw observations, predictions or private model states are published.

## Private replay

Use a disposable checkout and the [checkpoint guide](../predictive/REPRODUCE.md) for original home data and all 16 generation-four states. Preserve earlier studies through displacement. Restore the [weather continuation](../worlds/CONTINUATION.md), use the thread limits above and build the coupled worker. Begin with no `local/copula` directory and move only the disposable copy of `copula/results` aside.

```sh
python3 -m worlds.continuation --check --strict
python3 -m copula.screen
python3 -m copula.verify --private
python3 -m copula.report
python3 -m copula.order --run
python3 -m copula.order_check
python3 -m copula.plot
python3 -m copula.diagnostic --run
python3 -m copula.diagnostic --private
python3 -m copula.warm --run
python3 -m copula.warm --private
python3 -m copula.wire --run
python3 -m copula.wire --private
make -f coupled/Makefile coupled-test
```

Production drivers use the exclusive comparison lock. For interrupted production, check that the lock is free and resume only the unfinished command. Training counts, fits and secondary replays use atomic home checkpoints. Native comparisons save a checkpoint per seed. The order analysis has one completion record. Compare arrays, numeric outcomes and forecast digests between replays. Timings and dependent receipt hashes will change.
