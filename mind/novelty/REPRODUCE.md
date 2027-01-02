# Reproducing the novelty and return study

Run from `mind` on `mind/living-core`. Production used Linux x86-64 with four CPUs and 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Numerical libraries, compiler and rendering fonts can affect byte identity.

## Frozen decisions and software

* [Primary protocol](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/18c4ae4) and [code, tests and additional capacity specification](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5597865) preceded the paired screen.
* The [conditional timing diagnostic](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c9aa915) was registered during production, before opening the primary scores. The [diagnostic implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/258b386) was frozen after the screen and before the secondary calculation. The [paired screen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/3ca76fc) and [diagnostics](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/33238d2) retain all failures.
* The [ensemble comparison](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2b85cd0) followed inspection of the primary and acquisition results. Its [implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a0a6ff8) preceded that intervention. It has no role in eligibility.

## Recorded compute

| Production job | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Paired screen, fitting, subset search, all controls and wake](results/summary.json) | 632.57 | 193.90 |
| [Acquisition schedules](results/order.json) | 4.66 | 4.68 |
| [Independent replay, event costs, timing and bounds](results/diagnostic.json) | 97.38 | 44.49 |
| [Separate historical predictors](results/pool.json) | 23.16 | 23.22 |
| **Total from unrounded receipts** | **757.78** | **266.29** |

These figures sum the production receipts including their internal checks. All jobs started without partial receipts. Earlier [native training](../coupled/REPRODUCE.md), builds, standalone audits including repeated private replays, tests, plot generation and publication are outside these timings.

* The [work inventory](results/RESULTS.md#computation-memory-and-restart) covers 179,496 historical groups across 16 widths, 1,260 fits including 36 growing-volume controls, 864 sandbox visits, 460,800 packets compared across two schedules and 73,728,000 external control prices. Of 44,369,664 native neuron steps, 132,864 were for restart. Seed 16 resumed after support byte 81, reproduced the next 952 outputs and reached the same synchronized state.
* The order calculation reuses the archived fits. The independent diagnostic replays 2,448 individual and 153 mixed paths over 1,600 bits, plus 952 repeated bits per path. It reproduces ten controls for each of 72 distinct historical panels and homes, checks 129,600 posterior predictions with integer products and computes three likelihood limits at every width. The ensemble replays 252 pair fits and prices 10,987,200 ensemble outputs.
* The charged denominator was 159,501.100517 pooled raw bits plus 144 × (5,504 + 51,200 / 65,536), totaling 952,189.600517 bits. The 2% threshold required 132.24856 saved bits per visit on average. This screen waives fitting, support, selection, additional inference, search and storage. One table set occupies 2,048 bytes, four separate sets 8,192 bytes. The existing multipath worker declares 14,752 program bits. The paired screen cannot establish equal total computing cost for a new native mechanism.

## Public reproduction

The full checkout passed all native checks and 1,004 Python tests. Three later ensemble tests passed separately. A [clean export](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/65d37df) without the streams or checkpoints passed all 47 study tests and reproduced all 14 result hashes. A printed False or failed scientific criterion is an experimental outcome. Each successful audit exits with status zero.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_novelty*.py'
sha256sum novelty/results/* > build/novelty.sha
python3 -m novelty.verify
python3 -m novelty.report
python3 -m novelty.order
python3 -m novelty.order_check
python3 -m novelty.diagnostic
python3 -m novelty.pool
python3 -m novelty.plot
sha256sum -c build/novelty.sha
```

Use `allow_pickle=False` for the archives. Public verification checks digests, historical fits, decisions, prefix contrasts, subsets, schedules and aggregate calculations. Checking individual predictions against the raw observations requires private replay.

* [Paths](results/paths.npz) stores 16 seeds × 9 homes × 2 fragments × 167 paths × 3 prefix prices with hashes of little-endian 16-bit forecasts. Training counts index home, historical segment, width, context, node and branch. Policy digests cover eight single-segment foreign panels, 127 even subsets by increasing mask and the historical local fit. Separate arrays cover four growing-volume comparisons.
* [Diagnostics](results/diagnostic.npz) stores support width prices, selected widths, complete event counts and losses, eligible node totals, assignment costs, certificate digests and posterior check counts. The bounds array indexes home, panel, width, freedom (event, novelty, fixed) and rounding (ideal, wire) in microbits. [Ensemble prices](results/pool.npz) index home, partial partition and prefix. The [partition order](pool.py) sorts by number of pairs then by increasing tuples of pair masks. No raw observations or private checkpoints are published.

## Private replay

Use a disposable copy. Follow the [checkpoint guide](../predictive/REPRODUCE.md) to restore the original homes and all 16 generation-four states. Preserve archived work through the rank study and restore the [weather continuation](../worlds/CONTINUATION.md). Apply the same thread limits and build above. Begin without `local/novelty` and move only the disposable copy of `novelty/results` aside.

```sh
python3 -m worlds.continuation --check --strict
python3 -m novelty.screen
python3 -m novelty.verify --private
python3 -m novelty.report
python3 -m novelty.order --run
python3 -m novelty.order_check
python3 -m novelty.plot
python3 -m novelty.diagnostic --run
python3 -m novelty.diagnostic --private
python3 -m novelty.pool --run
python3 -m novelty.pool --private
make -f coupled/Makefile coupled-test
```

Production jobs use the exclusive comparison lock and support the halt command. Resume only unfinished production after verifying the lock is free. The native screen writes bounded seed checkpoints, count and fit checkpoints are per home, and both secondary drivers use atomic home receipts. The order analysis writes a single completion record. Compare decisions, numeric arrays and forecast digests. Timings and hashes depending on those timings will differ.
