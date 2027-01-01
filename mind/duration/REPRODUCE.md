# Reproducing the duration study

Work from `mind` on `mind/living-core` under Linux x86-64, limited to four CPUs and 16 GiB. The recorded system used GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compilers, numerical libraries and fonts can affect exact file identity.

## Versions and cost

| Measurement | Registration | Implementation | Results | CPU seconds | Elapsed seconds |
| --- | --- | --- | --- | ---: | ---: |
| Duration | [7485cb3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7485cb3) | [d579655](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d579655) | [8c4cb8e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8c4cb8e) | 536.99 | 169.24 |
| Acquisition order | [d579655](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d579655) | [0c5fcaa](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0c5fcaa) | [8c4cb8e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8c4cb8e) | 2.75 | 2.76 |
| Unrestricted boundaries | [d579655](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d579655) | [0584e1c](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0584e1c) | [0782f5a](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0782f5a) | 25.92 | 14.40 |
| Conditional change order | [7ce7f1e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7ce7f1e) | [8ca10af](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8ca10af) | [e148613](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e148613) | 11.20 | 11.21 |
| **Total from unrounded times** | | | | **576.85** | **197.62** |

Times cover preparation, fitting, all measured searches, scoring, evaluation and internal checks. They exclude prior [donor training](../coupled/REPRODUCE.md), development, tests, standalone verification, report generation and Git operations. Operation counts are in the four reports. The primary worker comparison used 44,369,664 native neuron steps including 132,864 for the restart. None of the three diagnostic computations added native steps. The aggregate comparison denominator was 957,684.05548 bits, raw pool losses plus 144 × (5,504 + 51,200 / 65,536). Selection, training, search, extra inference and storage are waived in this optimistic threshold. The multipath worker declares 14,752 program bits. In the primary receipt, pooled width ticks count unique inputs. Each of four active workers independently built that cache. The CPU time covers all four. Inherited prices are included in external prices.

## Public checks

These commands do not require observations or checkpoints. The archived report commands check existing tables against their regenerated text. The plot command rerenders the PNG.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_duration*.py'
python3 -m unittest discover -s tests -p test_extended.py
sha256sum duration/results/* > build/duration.sha
python3 -m duration.verify
python3 -m duration.report
python3 -m duration.order
python3 -m duration.order_check
python3 -m duration.partition
python3 -m duration.rates
python3 -m duration.plot
sha256sum -c build/duration.sha
```

A clean Git export of e148613 without private files passed 48 study tests and the continuation adapter test. All 11 published artifacts retained identical hashes. The full worktree passed all 659 Python tests and the native checks under the coupled test target. The order verifier prints False for the negative robustness verdict. The [independent order check](order_check.py) enumerates all schedules and verifies every single omission.

Read the NumPy archives with `allow_pickle=False`.

* [Primary](results/paths.npz) contains 16 seeds × 9 homes × 2 fragments × 91 methods × 3 prefixes for costs. Method labels and file digests are in [summary.json](results/summary.json). Masks store foreign, shuffled and local choices. The training and recipient grids use 2⁻⁴⁹-bit units. Stats have axes home, fragment, width, age group and exposure/event. Tails count right-censored positions. The [audit](verify.py) checks digests, exact decisions, historical masks, selected forecast identities, censoring constraints, window contrasts and the recorded restart. The [order receipt](results/order.json) uses only those published data.
* [Partition replay](results/partition.npz) stores the restricted costs by home, width and mask, minimum costs by home and width for the original, common and separate grids, and the minimizing cuts by width or position. The 560 positions per home are concatenated by ascending width. Four costs per home describe common fixed, common mixed, separate fixed and separate mixed. [Receipts](results/partition.json) verify each of nine rows. The public check covers stored prices, bounds, shapes and digests. Recomputing actual interval costs and posterior products requires the original observations.
* [Change counts](results/rates.json) contain only sorted transition lengths and change totals for each home and width, with the observed grouped counts available in the primary archive. This suffices to recompute both exact conditional expectations. Private verification also recovers each count and censored tail in chronological order.

## Remeasurement

Use a separate disposable checkout and preserve all source evidence. Follow the [restoration instructions](../predictive/REPRODUCE.md) for the nine original streams, sandboxed worker and 16 coupled G4 checkpoints. Keep all prior study archives through merging in place. Follow the [continuation record](../worlds/CONTINUATION.md) for the separately verified NOAA source and binary. The recorded snapshot passed strict verification. Match its exact identity for the private audit. A later live file may contain identical selected months but have a different full digest.

Use the same limits and compilation as above. Move only the disposable checkout's `duration/results` aside and begin without a `local/duration` folder.

```sh
python3 -m worlds.continuation --check --strict
python3 -m duration.screen
python3 -m duration.verify --private
python3 -m duration.report
python3 -m duration.order --run
python3 -m duration.order_check
python3 -m duration.partition --run
python3 -m duration.partition --private
python3 -m duration.rates --run
python3 -m duration.rates --private
python3 -m duration.plot
make -f coupled/Makefile coupled-test
```

Measurements hold the exclusive comparison lock. If an interruption leaves no lock holder and no completion receipt, resume the unfinished command. The primary saves one receipt per seed. Partition replay saves one per destination. Both check the original digests before reuse. Order and rate analyses write atomic completion receipts. No partial receipts were reused in this study. Compare measurements and forecast digests across reproductions. Times and dependent receipt hashes can change.

All 16 primary and nine partition receipts passed private checks. The original wake in seed 16 after support byte 81 reproduced all 952 subsequent predictions and synchronized state. The verifier checks the archived wake against the receipt. Remeasurement performs an actual restart. Support and query predictions are priced in a batch from independent empty starts, with a prefix-invariance test and support-only selection. The chronology of each prediction is specified in the [protocol](SCREEN.md). Only a cut rule travels. No answer-selected forecast participates in fitting.

The training bytes remain [0,1024) of the original homes. Support and query are [11625,11825) and [11825,12025) respectively. For weather alone these map to [0,200) and [200,400) of the 2016–2025 continuation. The last 63 original weather bytes remain unused. The period change in this familiar domain does not introduce a new independent kind.
