# Reproduce the predictive-state merging study

Run from `mind` on branch `mind/living-core`. The original platform was Linux x86-64 with GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Match the compiler, numerical libraries and fonts for binary identity. Limit the environment to four CPUs and 16 GiB.

## Versions and execution cost

| Measurement | Registration | Implementation | Evidence | CPU s | Elapsed s |
| --- | --- | --- | --- | ---: | ---: |
| Merging | [5e0ed72](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5e0ed72) | [df59845](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/df59845) | [5eac29a](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5eac29a) | 437.92 | 140.95 |
| Acceptance | [6d6d38d](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/6d6d38d) | [e224624](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e224624) | [5eac29a](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5eac29a) | 53.91 | 21.77 |
| Acquisition order | [b6bde7c](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b6bde7c) | [ed20219](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ed20219) | [b5dc272](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b5dc272) | 0.88 | 0.88 |
| All disjoint pairs | [61b6bf9](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/61b6bf9) | [076f40d](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/076f40d) | [7cb513f](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7cb513f) | 31.99 | 18.20 |
| **Total** | | | | **524.70** | **181.80** |

Times include the recorded preparation, historical fitting, search, comparison, scoring and internal checks. The four receipts exclude earlier [donor training](../coupled/REPRODUCE.md), engineering, tests, standalone audits, rendering and Git operations. Reports itemize operation counts and memory. The primary study ran 44,369,664 native steps including 132,864 for the wake check. The other calculations add no native steps. The gate divides savings by 957,324.46 charged bits before display rounding, using exact fractions of raw pool price plus 144 × (5,504 + 51,200 / 65,536) bits. Extra support, search, training, inference, storage and validation are free for this optimistic screen and separately recorded. A qualifying development test would require equal budgets and full local replay under the [original wall](../lens/PLAN.md).

## Verify public evidence

The following commands need no raw observations or local checkpoints.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_merging*.py'
sha256sum merging/results/* > build/merging.sha
python3 -m merging.verify
python3 -m merging.report
python3 -m merging.veto
python3 -m merging.order
python3 -m merging.order_check
python3 -m merging.matching
python3 -m merging.plot
sha256sum -c build/merging.sha
```

The [primary audit](verify.py) independently reconstructs historical fits, controls, ablations, masks, alias constraints, exact eligibility, support selection and all four rounds. The [second implementation of the order check](order_check.py) enumerates permutations, verifies exact historical sums and compares every recorded count including omissions. In the order command, the final Boolean is the robustness verdict. An audited negative result prints False.

Use NumPy with `allow_pickle=False`. The public archives contain aggregate measurements and hashes. They cannot independently reconstruct private observations, forecasts, checkpoint bytes, proposal identities or assignment matrices.

* [Primary evidence](results/paths.npz) has cost axes seed, home, support/query, method and 25/100/200-byte prefix. Labels are in [summary.json](results/summary.json). Hashes cover 1,600 little-endian unsigned 16-bit probabilities. The mask axis is foreign, shuffled, local, without validation and without distance. Training and grid prices are in units of 2⁻⁴⁹ bit. Trace and tags give all 256 recipient prefix costs and digests. Stats count proposals, used, harmful, helpful and visits per cell. Gains are pre-averaging bits saved per cell. The order study uses only these arrays and [order.json](results/order.json).
* [Acceptance](results/veto.npz) stores separate and optimized totals per width. Columns for both cost matrices are Separate, Always, Validation, Fresh, hindsight mixture and hindsight width. The second matrix scores only the last half of each post-boundary block. The [receipt](results/veto.json) pins this archive. The exact raw replay independently rebuilds all context assignments and prices.
* [Matching](results/matching.npz) stores one record per home, width and post-boundary block. The nine block fields are original, greedy, cycle and best gains in units of 2⁻⁴⁹, directed primal and dual totals in units of 2⁻²⁰, cycle count, odd-cycle count and selected pair count. Width totals are separate, constructed and lower-bound losses. The [receipt](results/matching.json) links per-home digests. The public audit verifies aggregate arithmetic, price bounds and recorded equalities. Private replay constructs each gain matrix, tests every dual inequality and verifies one-unit posterior tolerance using exact prefix products. Assignment ties can yield different witnesses under another solver version.

## Remeasure with private state

Preserve the original experiment. In a **separate disposable checkout**, supply the original donor files, coupled controls and 16 G4 checkpoints following the [restoration guide](../predictive/REPRODUCE.md). Retain the published carry, edges, span and causes archives, including the historical mixture masks. Build the worker and set thread limits as above. Move only the disposable checkout's `merging/results` aside and start with no `local/merging` namespace. Run sequentially.

```sh
python3 -m merging.screen
python3 -m merging.verify --private
python3 -m merging.report
python3 -m merging.veto --run
python3 -m merging.order --run
python3 -m merging.order_check
python3 -m merging.matching --run
python3 -m merging.matching --private
python3 -m merging.plot
make -f coupled/Makefile coupled-test
```

Each calculation holds the comparison lock. The primary and matching replays save bounded, digest-checked seed or home receipts. If interrupted, resume only an unfinished command once its lock is free. The shorter acceptance and order calculations publish atomic completion receipts. The measured runs reused zero cells. The original seed 16 wake after the first 81 support bytes reproduced all 952 remaining predictions and synchronized state. Private verification matched all 16 primary and nine matching receipts. Reproduction should compare numerical arrays, labels, gates, raw forecast digests and certificates. Measured times and dependent receipt hashes can change.

The screen uses the original nine home streams only. Histories occupy [0,1024) bytes, support [11225,11425) and query [11425,11625). No earlier query, extension or newcomer enters a fit. The recipient resets before each fragment. The only information transferred for the new mechanism is a single mask byte. All support decisions use full support costs computed in a batch without a separate timestamp per visit. Hindsight decisions are excluded. The 16 visits reuse eight panels and nine destinations. No repetition of a familiar home counts as an independent task family.
