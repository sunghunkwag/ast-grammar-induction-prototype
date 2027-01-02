# Reproducing the assignment filter screen

Work in `mind` on `mind/living-core`. The measurements used Linux x86-64, four CPUs, 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Binary comparisons can depend on compiler, library and font versions.

## Versions and measured work

| Calculation | Design | Implementation | Evidence | CPU s | Elapsed s |
| --- | --- | --- | --- | ---: | ---: |
| Paired home study | [7d5ebb7](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7d5ebb7) | [48014a5](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/48014a5) | [e48d25e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e48d25e) | 736.40 | 228.33 |
| Acquisition orders | [7d5ebb7](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7d5ebb7) | [f2b3d99](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f2b3d99) | [e48d25e](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e48d25e) | 4.35 | 4.37 |
| Independent probes, group bound and private ceiling | [7d5ebb7](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7d5ebb7) and [f2b3d99](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/f2b3d99) | [3ca5401](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3ca5401) | [e2e9103](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/e2e9103) | 72.08 | 29.91 |
| **Receipts** | | | | **812.84** | **262.61** |
| Post hoc attribution | [ab4bc04](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ab4bc04) | [ff58a46](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ff58a46) | [ff58a46](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ff58a46) | 2.27 | 2.28 |
| **Including attribution** | | | | **815.11** | **264.88** |

Totals use unrounded measurements. The [screen](SCREEN.md) predates implementation and scoring. The [private ceiling](ENVELOPE.md) was specified during the run before opening results. [Attribution](BOTTLENECK.md) followed inspection of per-destination losses. Its shell timing includes startup and rendering. The three receipts cover preparation, fits, search, native visits, scoring, evaluation, restart and internal checks. Prior [coupled training](../coupled/REPRODUCE.md), engineering, tests, standalone audit invocations, other rendering and Git operations are separate.

The [work table](results/RESULTS.md#computation-memory-and-restart) includes inherited comparisons. The screen produced 52,494,336 branch codes, with 103,375,872 parent ticks after neutral groups, including dummy slots. Actual successor work depends on occupancy. For example, the query runs counted 5,349,838 scheduled proposals under the foreign rule and 5,164,384 under forced duplication. Work rows overlap. The primary judge compared 460,800 packets on two schedules. The sandbox ran 44,369,664 neuron steps including 132,864 for the wake. Extra diagnostics added no native steps. The [independent replay](results/DIAGNOSTIC.md) and [private comparison](results/ENVELOPE.md) list their operations separately within one timed job.

The original denominator uses 167,072.154879 raw pooled bits and 144 × (5,504 + 51,200 / 65,536) bits, or 959,760.654879 bits. Two percent requires about 133.30 bits saved per visit. The original charge waives search, extra inference, fitting, evaluation overhead and storage. The multi-method sandbox worker declares 14,752 program bits. This optimistic screen cannot establish transfer at equal native cost.

## Public verification without streams or checkpoints

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_branching_memory*.py'
sha256sum branching_memory/results/* > build/branching_memory.sha
python3 -m branching_memory.verify
python3 -m branching_memory.report
python3 -m branching_memory.order
python3 -m branching_memory.order_check
python3 -m branching_memory.diagnostic
python3 -m branching_memory.bottleneck
python3 -m branching_memory.plot
sha256sum -c build/branching_memory.sha
```

A clean export of [ff58a46](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/ff58a46) passed all 51 study tests and matched all 11 result hashes. The order command reports False for the failed robustness criterion. A second [enumeration](order_check.py) reproduced the schedule counts and all single omissions. The full worktree passed 807 Python tests and the native checks. Public verification checks hashes, prefix arithmetic, selection, charge, state identities, alias consistency and regenerated reports. Recomputing actual predictions and every posterior inequality requires original observations.

Load NumPy archives with `allow_pickle=False`.

* [Main arrays](results/paths.npz) contain prices for 16 seeds × 9 homes × 2 fragments × 126 paths × 3 prefixes. The [receipt](results/summary.json) records labels, source hashes, partial costs, clock measurements and the wake. Forecast hashes cover little-endian 16-bit wire codes. Training and recipient grid prices use 2⁻⁴⁹-bit units. Mask columns are foreign, shuffled, local, forced far, forced immature, inverted closeness and inverted maturity. Stats count updates, live proposals, distinct successors, merges, availability of a runner, close calls, retained pairs, recoveries, recoveries from close immature decisions, leader evictions, scheduled proposals and no-runner decisions. Cells 0–3 follow the design and 4 indicates no runner.
* [Order evidence](results/order.json) records all subset fits and metric summaries. All schedules reuse historical prices and the same query grids. [Attribution](bottleneck.py) uses rational differences between archived binary64 prices and verifies the original reference and charge.
* [Diagnostic arrays](results/diagnostic.npz) record group counts, final unprobed decisions, changed codes and prices for leader, runner and pair in each greedy cell. The [independent replay](shadow.py) reconstructs all 16 policies from literal histories and compares all 144 query path digests and prices with the primary bank. Schedule evidence includes prices per width and mask, selected group counts, mixed and fixed witness prices and hashes and rounding allowances. Envelope rows give the private rounding allowance and minimum slack. The [diagnostic receipt](results/diagnostic.json) binds the inputs and per-home arrays.

## Remeasurement in a disposable checkout

Keep the original run intact. Follow the [restoration instructions](../predictive/REPRODUCE.md) for streams, worker and 16 generation-four coupled checkpoints. Keep preceding study archives through consolidation. Restore the separate [weather continuation](../worlds/CONTINUATION.md). Apply the thread limits and worker build above. Move only the disposable checkout's `branching_memory/results` aside and start without `local/branching_memory`.

```sh
python3 -m worlds.continuation --check --strict
python3 -m branching_memory.screen
python3 -m branching_memory.verify --private
python3 -m branching_memory.report
python3 -m branching_memory.order --run
python3 -m branching_memory.order_check
python3 -m branching_memory.diagnostic --run
python3 -m branching_memory.diagnostic --private
python3 -m branching_memory.bottleneck
python3 -m branching_memory.plot
make -f coupled/Makefile coupled-test
```

The screen, order study and diagnostic use the exclusive comparison lock. The halt utility recognizes each driver. Resume only an incomplete command after its lock is free. The screen saves one training receipt per home and one paired receipt per seed. The order calculation writes an atomic completion record. Independent replay stores nine query receipts. No earlier cells were reused. Private audits verified the historical, seed and replay records. Restarting seed 16 after support byte 81 reproduced the remaining 952 predictions and synchronized state. Compare forecast digests, prices, fitted rules, decision and state arrays across repetitions. Timings and dependent receipt hashes may change.

Each fit used only the initial 1,024 original bytes per home. Support and query used [12825,13025) and [13025,13225) logical bytes, mapped for weather alone to [1200,1400) and [1400,1600) of the separately verified 2016–2025 period. The exact station snapshot matched. These familiar queries are now spent. No sealed inputs entered any measurement.
