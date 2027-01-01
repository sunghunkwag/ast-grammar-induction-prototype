# Reproducing dormant profile retrieval

Work from `mind` on branch `mind/living-core`. The original Cloud environment was Linux x86-64 with four CPUs, 16 GiB, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Exact compiler, library and font versions matter for binary comparisons.

## Versions and cost

| Study | Design | Implementation | Evidence | CPU s | Elapsed s |
| --- | --- | --- | --- | ---: | ---: |
| Primary | [d930eb3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d930eb3) | [22cd3b0](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/22cd3b0) | [83610ac](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/83610ac) | 689.98 | 218.19 |
| Acquisition order | [d930eb3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d930eb3) | [bca3613](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/bca3613) | [83610ac](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/83610ac) | 3.01 | 3.02 |
| Free group choices | [d930eb3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/d930eb3) | [bca3613](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/bca3613) | [4af4cc6](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/4af4cc6) | 33.79 | 16.72 |
| Count erasure | [6f4928f](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/6f4928f) | [71e86de](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/71e86de) | [2a339d2](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2a339d2) | 30.35 | 15.74 |
| **Four measured computations** | | | | **757.13** | **253.67** |

These receipts include preparation, fits, searches, scoring, evaluation and internal checks. The [post hoc pair omissions](OMISSIONS.md) took an additional 1.49 CPU seconds and 1.48 elapsed seconds by shell timing, including startup and file verification. The total including this analysis was about **758.61 CPU seconds and 255.15 elapsed seconds**. Earlier [donor training](../coupled/REPRODUCE.md), engineering, tests, standalone audit invocations, other report generation and Git operations are separate. The [primary work table](results/RESULTS.md) lists individual counts including inherited comparisons. Subsets overlap. For example the 603,979,776 training and 235,929,600 recipient terms count individual width contributions to fitted trajectories. The sandbox comparison ran 44,369,664 neuron steps including 132,864 for the restart. Diagnostics added no native steps.

The eligibility denominator is 165,609.59853 raw pool bits plus 144 × (5,504 + 51,200 / 65,536) bits, giving 958,298.09853 charged bits. The exact decision compares unrounded fractions. This optimistic convention waives fitting, support, search, extra inference, validation and storage. The underlying multipath worker declares 14,752 program bits. The test asks if enough opportunity exists to justify [matched development](../lens/PLAN.md).

## Public checks

These commands work without raw streams, private receipts or checkpoints. The table commands check regenerated text against the existing reports. The plot command regenerates the chart.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_regimes*.py'
sha256sum regimes/results/* > build/regimes.sha
python3 -m regimes.verify
python3 -m regimes.report
python3 -m regimes.order
python3 -m regimes.order_check
python3 -m regimes.bound
python3 -m regimes.carryover
python3 -m regimes.omissions
python3 -m regimes.plot
sha256sum -c build/regimes.sha
```

A clean Git export of 280dcb8 passed all 45 study tests. All 13 result hashes matched. The worktree passed all 704 Python tests and the native checks through the coupled test target. The order command prints False for the negative robustness result. The [second order implementation](order_check.py) enumerates every schedule independently and verifies the omission counts. The public checks reconstruct arithmetic, historical decisions, controls, aliases and recorded state identities. Recreating actual native and external forecasts requires private observations.

Open the NumPy archives with `allow_pickle=False`.

* [Primary archive](results/paths.npz) contains costs for 16 seeds × 9 homes × 2 fragments × 104 methods × 3 query or support prefixes. [Labels and work](results/summary.json) describe the columns. Hashes cover the entire sequence of little-endian 16-bit forecast codes. Mask columns are foreign, shuffled, local, without fit, without time gap and without size. Training and grid prices use 2⁻⁴⁹ bit units. Stats count complete change groups, wins by active, recent, older and fresh, then evictions, groups with at least one dormant and groups with two dormant. Access counts pair the two dormant cell indices, with eight indicating absence. The [order study](results/order.json) reuses training prices and archived query paths.
* [Group bound](results/bound.npz) records totals at each width for neither, recent, older, both, optimal mask and optimal per-group choices. It includes minimizing masks, counts by permission including partial groups, mixed and fixed witness costs, rounding allowances and forecast hashes. [Private replay](bound.py) decodes each mask and verifies every primary query trajectory. Integer posterior checks cover deny, allow and the optimized mixture.
* [Count erasure](results/carryover.npz) has axes destination, seed, rule, count retention and prefix for prices. The rules are denial, foreign, always allow and shuffled. Retention index zero means erasure. The [independent replay](shadow.py) reconstructs profiles from assigned groups and verifies the erased active counts against the consecutive groups since the last switch. Its logs are bounded by a single query. [Effects and omission vectors](results/carryover.json) are recomputed from prices. The [second omission analysis](results/OMISSIONS.md) was prompted by destination differences observed after this replay.

## Remeasuring in a separate checkout

Preserve the original experiment. In a disposable checkout follow the [restoration guide](../predictive/REPRODUCE.md) for original streams, worker and 16 coupled generation-four checkpoints. Keep the historical archives through duration. Use the [weather continuation guide](../worlds/CONTINUATION.md) for the verified station snapshot and separate stream. Use the same thread limits and build as above. Move only the disposable checkout's `regimes/results` aside. Start without `local/regimes`.

```sh
python3 -m worlds.continuation --check --strict
python3 -m regimes.screen
python3 -m regimes.verify --private
python3 -m regimes.report
python3 -m regimes.order --run
python3 -m regimes.order_check
python3 -m regimes.bound --run
python3 -m regimes.bound --private
python3 -m regimes.carryover --run
python3 -m regimes.carryover --private
python3 -m regimes.omissions
python3 -m regimes.plot
make -f coupled/Makefile coupled-test
```

The screen and both counterfactual replays hold the exclusive comparison lock and save one receipt per seed or home. The order calculation locks and writes an atomic completion record. The omission analysis reads published data. Resume only an incomplete command after its lock is free. No prior cells were reused in these measurements. Private audits matched all 16 seed receipts and both sets of nine home receipts. The original seed 16 wake after 81 support bytes matched all 952 remaining predictions and synchronized state. Standalone checks verify the recorded wake. A new measurement runs the wake again. Compare arrays, hashes, verdicts and learned masks across reproductions. Times and dependent receipt digests can differ.

Training used the first 1,024 bytes of each original stream. Support and query were [12025,12225) and [12225,12425) respectively. Weather used [400,600) and [600,800) in the registered separate 2016–2025 stream. Every fit excluded its destination except for the historical local control. All support-only selections are applied to independently reset query trajectories. No past query entered training. All studies use the same familiar domains.
