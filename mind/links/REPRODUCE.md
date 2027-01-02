# Reproducing the private graph study

Run from `mind` on `mind/living-core`. Production used Linux x86-64, four CPUs, 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compiler, numerical library and font differences can affect exact hashes.

## Sequence of decisions

* The [opportunity measurement](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/269a5a4), [peer assignment test](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9ed4860) and [primary software and tests](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f95bf76) were pushed before the paired run. The [primary evidence](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/dea7397) includes failures, controls and schedules.
* The [secondary code](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/28a6c05) was frozen after the primary screen and before the registered replay, peer and capacity calculations. The [results](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8f32ba5) did not change the decision.
* The [post hoc question](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0c92051) followed inspection of the first-link gap. Its [implementation and exhaustive tests](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f441205) preceded the conditional cost calculation. It reuses existing forecasts.

## Compute and storage

| Production receipt | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Training, subset search, native visits, controls and wake](results/summary.json) | 703.72 | 213.47 |
| [Acquisition schedules](results/order.json) | 6.35 | 6.36 |
| [Independent replay, event and identity costs, likelihood bounds](results/diagnostic.json) | 87.69 | 41.55 |
| [Conditional decomposition](results/factors.json) | 17.53 | 17.56 |
| **Sum of unrounded receipts** | **815.30** | **278.94** |

The times include internal checks and no reused partial work. These are production totals. Earlier [native training](../coupled/REPRODUCE.md), builds, separate verification runs, tests, rendering and publication are outside the receipts.

* The [work inventory](results/RESULTS.md#computation-memory-and-restart) records 179,496 complete historical groups across 16 widths, 1,260 graph fits including 36 growing-volume controls, 864 sandbox visits, 460,800 compared packets and 79,257,600 external control prices. Restart used 132,864 of 44,369,664 native neuron steps. Resuming seed 16 after support byte 81 reproduced all 952 remaining predictions and the synchronized state.
* Order analysis reuses 1,143 destination and subset fits. Independent replay reconstructs 2,448 individual and 153 mixed paths, each 1,600 bits plus 952 repeated after a state copy. It checks 12 graph paths per query for 72 destination and panel pairs, 129,600 posterior decisions by integer products and the likelihood bounds over 144 destination and width pairs. The final decomposition prices 17,600 complete words including shared observations across panels.
* The charge was 161,240.134077 pooled raw bits plus 144 × (5,504 + 51,200 / 65,536) for a total of 953,928.634077 bits. Reaching 2% required 132.49009 saved bits per visit on average. The multipath sandbox declares 14,752 program bits. A transferred graph table occupies 2,560 bytes. The gate waives extra training, support, storage, search, selection and inference. The matched native schedules and equal historical volumes in the primary comparison do not establish equal end-to-end compute for a new learner.

## Public checks

The full build and test target passed its native checks and 1,054 Python tests. Five later factor tests passed separately. In a [clean export](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e1883f7) without streams or checkpoints, all 52 graph study tests passed and the 14 result file hashes matched after regenerating reports and the figure. A scientific failure or printed False can be the expected result of a successful verification. Check exit codes.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_links*.py'
sha256sum links/results/* > build/links.sha
python3 -m links.verify
python3 -m links.report
python3 -m links.order
python3 -m links.order_check
python3 -m links.diagnostic
python3 -m links.factors
python3 -m links.plot
sha256sum -c build/links.sha
```

Use NumPy with `allow_pickle=False`. Public reproduction recomputes the historical tables, comparisons, schedules, checks of stored evidence and reports. Regenerating the private prediction paths and bound witnesses requires the original inputs.

* [Primary arrays](results/paths.npz) contain prefix prices for 16 seeds × 9 homes × 2 fragments × 179 paths × 3 prefixes. Forecast hashes cover little-endian 16-bit codes. Training credits index home, segment, width, context and proposal. The 136 historical table digests per home cover eight foreign panels, 127 even subsets by increasing mask and the local fit. Growing-volume controls have separate prices and hashes.
* [Diagnostic arrays](results/diagnostic.npz) include support prices, widths, event counts, losses, coverage, peer assignment costs, witness hashes and posterior check counts. Bounds in microbits index home, width, freedom (per word or fixed per context) and precision (ideal or wire). The upper array holds feasible ideal losses rounded up. [Factor costs](results/factors.npz) index home, panel, rule (foreign, online, local), event and conditional factor, in ideal bits. No raw observations or private checkpoints are included.

## Private replay

In a disposable copy restore the original nine homes and 16 generation-four states via the [checkpoint guide](../predictive/REPRODUCE.md). Keep the prior evidence through the [event study](../novelty/REPRODUCE.md) and restore the [weather continuation](../worlds/CONTINUATION.md). Use the same build and thread limits. Start without `local/links` and move aside only the disposable copy of `links/results`.

```sh
set -e
python3 -m worlds.continuation --check --strict
python3 -m links.screen
python3 -m links.verify --private
python3 -m links.report
python3 -m links.order --run
python3 -m links.order_check
python3 -m links.plot
python3 -m links.diagnostic --run
python3 -m links.diagnostic --private
python3 -m links.factors --run
python3 -m links.factors --private
make -f coupled/Makefile coupled-test
```

Production uses the exclusive comparison lock. Resume only an unfinished job when the lock is free. The primary job stores bounded seed receipts, historical counts and fits. The two secondary replay jobs checkpoint one home at a time. The schedule tabulation writes one completion record. Compare arrays, forecast digests and decisions. Timings and dependent hashes will change.
