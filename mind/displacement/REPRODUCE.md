# Reproducing the whole-group experiment

Work in `mind` on `mind/living-core`. The production run used Linux x86-64, four CPUs, 16 GiB, Python 3.12.14, GCC 14.2.0, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Compilers, numerical libraries and fonts can affect hashes.

## Version history

* [Primary protocol](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/faeea50) and [implementation](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/0b2d05b) were published before the paired screen. The [ordering control](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/5a3ea4e) was registered during production before opening scores.
* The first independent audit used the preceding influence predictor as its window reference and rejected the comparison. The [correction and regression test](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/1e64ce4) changed the verifier to use the registered displacement path. The frozen scorer, forecasts and original receipts stayed unchanged. The corrected audit passed before [publication](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/968655e).
* The [ideal floors](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/909885e) follow the primary design. The [confidence intervention and two-home omissions](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/c662059) were specified after inspecting the primary and order results, then [frozen](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/4d2eb49) before the crossed analysis.

## Recorded production costs

| Job | CPU seconds | Elapsed seconds |
| --- | ---: | ---: |
| [Paired screen, fit search, native comparisons and wake](results/summary.json) | 562.69 | 169.19 |
| [Acquisition schedules](results/order.json) | 4.38 | 4.40 |
| [Sequence analysis](results/sequence.json) | 9.94 | 9.98 |
| [Independent replay and ideal bounds](results/diagnostic.json) | 52.29 | 24.64 |
| [Confidence and two-home omissions](results/confidence.json) | 13.47 | 13.49 |
| **Total from unrounded receipts** | **642.78** | **221.69** |

The five receipts include fitting, scoring, evaluation and internal checks. No partial receipts were reused. Prior [coupled training](../coupled/REPRODUCE.md), builds, separate verifier invocations including the failed audit, tests, rendering and publication fall outside these measurements.

The [work inventory](results/RESULTS.md#computation-memory-and-restart) includes 356,688 historical events across 32 representations, 1,224 table fits and 864 native visits. Both native schedules matched on 460,800 packets. The worker ran 44,369,664 neuron steps including 132,864 during restart. The order test reuses all subset fits. Sequence analysis prices 3,686,400 support member codes. Independent replay checks 90 mixtures of 32 members over 1,600 bits plus 952 repeated bits per path. Confidence analysis adds 7,372,800 member codes.

The denominator was 161,419.527876 pooled raw bits plus 144 × (5,504 + 51,200 / 65,536), totaling 954,108.027876 bits. The original gate required 132.51500 bits saved per visit on average. It waives support, storage, search, fitting and extra inference. One padded table uses 10,880 bytes. The actual multi-path worker declares 14,752 program bits. Equal training volume and matched native controls in a home screen cannot establish transfer at equal total computation.

## Public reproduction

A [clean export](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/a960a12) without streams or checkpoints passed 52 study tests and reproduced all 15 result hashes. The full working checkout passed 907 Python tests and the native checks. The False returned by the order analysis reports the failed robustness criterion.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -s -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_displacement*.py'
sha256sum displacement/results/* > build/displacement.sha
python3 -m displacement.verify
python3 -m displacement.report
python3 -m displacement.order
python3 -m displacement.order_check
python3 -m displacement.diagnostic
python3 -m displacement.sequence
python3 -m displacement.confidence
python3 -m displacement.plot
sha256sum -c build/displacement.sha
```

Load arrays with `allow_pickle=False`. Public checks bind source and receipt hashes, reproduce historical fits, check prices and choices, enumerate schedules, verify aggregate calculations and regenerate the reports. Replaying individual forecasts requires the private inputs.

* [Primary archive](results/paths.npz) stores prices for 16 seeds × 9 homes × 2 fragments × 147 paths × 3 prefixes. Hashes cover little-endian 16-bit codes. Historical count arrays use home × segment × representation × context × band. Tables store 34 slots per row with zero padding beyond 2w. Columns in the historical grid are eight single-segment foreign fits, 127 nonempty even subsets by increasing mask and the local fit. There is a separate matched full-history marginal path.
* [Ideal bounds](results/diagnostic.npz) store aggregate query counts, digests, widths, uniform costs and conditional and marginal floors in microbits. [Sequence evidence](results/sequence.npz) includes exact support prices in 2⁻⁴⁹ bits, selected representations and aggregate transitions. [Confidence evidence](results/confidence.npz) stores prefix prices and digests by history and effective volume. No raw fragments or private states are published.

## Private replay

Use a disposable checkout. Follow the [checkpoint guide](../predictive/REPRODUCE.md) for original home data, worker and 16 generation-four states. Preserve archived studies through influence. Restore the [weather continuation](../worlds/CONTINUATION.md). Apply the thread limits and build above. Start without `local/displacement` and move only the disposable checkout's `displacement/results` aside. Keep the original experiment intact.

```sh
python3 -m worlds.continuation --check --strict
python3 -m displacement.screen
python3 -m displacement.verify --private
python3 -m displacement.report
python3 -m displacement.order --run
python3 -m displacement.order_check
python3 -m displacement.plot
python3 -m displacement.sequence --run
python3 -m displacement.sequence --private
python3 -m displacement.diagnostic --run
python3 -m displacement.diagnostic --private
python3 -m displacement.confidence --run
python3 -m displacement.confidence --private
make -f coupled/Makefile coupled-test
```

The production drivers take the comparison lock and support the halt command. Resume only an incomplete job after checking that the lock is free. Training counts, fitted tables and secondary analyses use atomic home receipts. Native comparisons save a receipt per seed. The schedule analysis writes one completion record. Compare numeric arrays, decisions and digests across replays. Timings and dependent receipt hashes vary.

The private audit reconstructed training counts from all 72 original segments. Seed 16 restarted on first support after 81 bytes and matched 952 subsequent predictions and the synchronized state. Independent replay verified the same cut on all nine queries, even inside incomplete groups. Logical support [13625,13825) and query [13825,14025) map only for weather to [2000,2200) and [2200,2400) of the separate continuation. The station snapshot matched exactly. Training remained in original bytes [0,1024). The familiar query pairs are spent. No newcomer or sealed observations entered the study.
