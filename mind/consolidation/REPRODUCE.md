# Reproducing the delayed consolidation experiment

Run from `mind` on `mind/living-core`. The measurement used Linux x86-64, four CPUs, 16 GiB, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Match compiler and library versions and fonts for binary comparisons.

## Frozen versions and accounting

| Measurement | Design | Code | Evidence | CPU s | Elapsed s |
| --- | --- | --- | --- | ---: | ---: |
| Primary | [2e04074](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2e04074) | [b630db2](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/b630db2) | [dc8d16a](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/dc8d16a) | 726.80 | 238.17 |
| All acquisition orders | [2e04074](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2e04074) | [997be19](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/997be19) | [dc8d16a](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/dc8d16a) | 4.29 | 4.30 |
| Choice per group and assignment analysis | [2e04074](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2e04074) | [997be19](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/997be19) | [dc8d16a](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/dc8d16a) | 66.84 | 31.91 |
| Third-group intervention | [a200b36](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a200b36) | [db9d7dd](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/db9d7dd) | [e232e00](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e232e00) | 43.81 | 22.50 |
| **Four receipt totals** | | | | **841.74** | **296.88** |
| Post hoc matching | [c3ac92d](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c3ac92d) | [a4cf704](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a4cf704) | [a4cf704](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a4cf704) | 6.61 | 6.61 |
| **Including matching** | | | | **848.35** | **303.49** |

The [primary design](SCREEN.md) preceded implementation and measurement. The [third-group design](VALIDATION.md) was recorded during the screen before inspecting outcomes. The [matching question](MATCHING.md) followed the third-group results. Table totals use unrounded times. Matching uses shell timing including startup, archive audits and rendering. These costs include preparation, training fits, search, scoring, evaluation and internal checks. The earlier [coupled training](../coupled/REPRODUCE.md), engineering, tests, standalone verification, separate report generation and Git operations are outside these measurements.

The [primary receipt](results/summary.json) lists source digests and work. There were 843,190,272 width-level forecast codes for the new bank and immediate writer, 18,874,368 training prices and 7,372,800 support and query grid prices. See [work by method](results/RESULTS.md#computation-memory-and-restart) for the inherited controls and memory accounting. Some counts overlap. Sandbox visits ran 44,369,664 neuron steps including the 132,864-step restart. The diagnostics used no additional native training.

The eligibility denominator was 163,228.210273 pooled bits plus 144 × (5,504 + 51,200 / 65,536) bits, or 955,916.710273 charged bits. The multipath worker declares 14,752 program bits. The fixed screen uses the original optimistic charge and waives support, fitting, selection, search, storage and extra inference costs. The decision uses unrounded prices. A pass would only authorize [matched development](../lens/PLAN.md).

## Public verification

No streams or private checkpoints are needed. The commands below assume published results are present.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_consolidation*.py'
sha256sum consolidation/results/* > build/consolidation.sha
python3 -m consolidation.verify
python3 -m consolidation.report
python3 -m consolidation.order
python3 -m consolidation.order_check
python3 -m consolidation.bound
python3 -m consolidation.validation
python3 -m consolidation.matching
python3 -m consolidation.plot
sha256sum -c build/consolidation.sha
```

An export of [a4cf704](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a4cf704) passed all 52 dedicated tests and all 13 result hashes matched. The order command prints False for the failed criterion. The [independent enumeration](order_check.py) matched all schedules and omissions. The full worktree passed 756 Python tests and the native checks in the coupled target. The public checks verify recorded prices, selection, arithmetic, aliases, state identities and regenerated reports. Recomputing original forecasts requires the private inputs.

Load archives with NumPy and `allow_pickle=False`.

* [Main archive](results/paths.npz) records prices for 16 seeds × 9 homes × 2 fragments × 115 methods × 3 prefixes. Labels, charged work and the restart appear in the receipt. Hashes cover complete forecast vectors of little-endian 16-bit codes. The seven mask columns are foreign, shuffled, local, no credit, no return, no size and inverted credit. Training and grid prices use 2⁻⁴⁹-bit units. Statistics follow the [previous archive](../regimes/REPRODUCE.md). Credit cells 0–7 follow the design. Cell 8 denotes no pending evidence. [Order results](results/order.json) reuse the grid and query prices.
* [Bound archive](results/bound.npz) records prices, assignments, selected masks, schedule counts, rounding allowances and digests. The [replay](bound.py) checks all 2,304 mixed mask paths and all nine immediate query paths. It verifies assignments from literal histories and independently checks selected posterior forecasts by integer products.
* [Validation archive](results/validation.npz) contains counts, code changes and two prices (keep, erase) per home, width and cell. The last complete group's verdict lacks a full probe and is stored separately. Traces and hashes cover immediate writes, masks 0, 240 and 255 and the final chronological fit in that order. The [independent replay](probe.py) uses literal groups. [Matching](matching.py) checks the published aggregate arrays with exact fractions, including a synthetic weighting check.

## Remeasuring in a disposable checkout

Preserve all original results. Restore original streams, worker and the 16 generation-four checkpoints following the [restoration guide](../predictive/REPRODUCE.md). Keep the historical archives through regimes. Use the [weather instructions](../worlds/CONTINUATION.md) to obtain the separately verified station snapshot. In the disposable checkout only, move `consolidation/results` aside and start with no `local/consolidation` directory. Apply the same thread limits and worker build as above.

```sh
python3 -m worlds.continuation --check --strict
python3 -m consolidation.screen
python3 -m consolidation.verify --private
python3 -m consolidation.report
python3 -m consolidation.order --run
python3 -m consolidation.order_check
python3 -m consolidation.bound --run
python3 -m consolidation.bound --private
python3 -m consolidation.validation --run
python3 -m consolidation.validation --private
python3 -m consolidation.matching
python3 -m consolidation.plot
make -f coupled/Makefile coupled-test
```

Training used the first 1,024 original bytes per home. Support and query were [12425,12625) and [12625,12825). Weather used [800,1000) and [1000,1200) in the distinct verified 2016–2025 continuation. The original snapshot matched exactly. Each forecast path starts fresh on each fragment. Historical queries never enter training.

The screen, order measurement and replays use the exclusive comparison lock. The screen stores nine training and 16 seed receipts. Both replays store nine per-home receipts each. The order calculation saves an atomic completion record. Resume only an incomplete command once the lock is free. The existing halt utility recognizes these drivers. The private checks passed with no reused checkpoints. Restoring seed 16 after support byte 81 matched all 952 remaining predictions and synchronized state. Compare arrays, digests of forecasts, masks and decisions across measurements. Timings and dependent receipt digests may change.
