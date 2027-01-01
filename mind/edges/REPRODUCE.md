# Reproduce the graph and span experiments

Run from `mind` at a revision with the evidence on `mind/living-core`. Original environment Linux x86-64, GCC 14.2.0, Python 3.12.14, NumPy 2.3.5 and Matplotlib 3.10.8, four CPUs and 16 GiB. Keep the same numerical stack for exact binary64 and image comparisons.

## Registration and boundaries

| Study | Registration | Frozen calculation | Support bytes | Query bytes |
| --- | --- | --- | --- | --- |
| [Directed graph](SCREEN.md) | [7fb8633](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/7fb8633) | [be93ef7](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/be93ef7) | [10025, 10225) | [10225, 10425) |
| [Persistence](PERSISTENCE.md) | [58a56c4](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/58a56c4) | [122d3a3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/122d3a3) | Same | Same |
| [Span](../span/SCREEN.md) | [9495c12](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/9495c12) | [2d0df31](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/2d0df31) | [10425, 10625) | [10625, 10825) |
| [Capacity](../span/CAPACITY.md) | [6b63df3](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/6b63df3) | [026a418](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/026a418) | None | Same as Span |

The two secondary plans were published while the corresponding primary studies ran. Their implementations were complete before the secondary calculations. The [breakdown by destination and chart](results/CHOICES.md) followed inspection of both studies. Neither a secondary result nor an individual control can admit a learner.

Each primary study compares all 16 G4 seeds on all nine home streams. Fragments start with empty private state. Training for destination w excludes w and takes historical segment (seed−1) modulo eight from every other home. Each segment contains 128 bytes within the first 1,024. The historical local fit uses all eight segments from w. The deterministic growth intervention uses the first two, four, six or eight segments of every other home. Earlier query fragments never enter historical fits. The original G4 donors are historical controls on familiar streams. Archive comparisons cannot make repeated seeds independent kinds.

## Public checks without private data

Keep the published result directories. From a clean export without any stream or checkpoint files, run the following commands.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_edges*.py'
python3 -m unittest discover -s tests -p 'test_span*.py'
python3 -m edges.verify
python3 -m edges.report
python3 -m edges.persistence
python3 -m span.verify
python3 -m span.report
python3 -m span.capacity
python3 -m edges.plot
```

The [common audit](../judge/home.py) checks inputs and worker identity, per-seed digests, restart receipt, history and summaries. Additional verifiers independently reconstruct the fitted rules, price minima, fractions of the original charge and support choices. The public certificate check validates summaries of recorded group bounds. Independent reconstruction of raw forecasts and likelihood products requires private replay. Repricing and support selection are batched. A support choice uses no query prices. Synthetic interventions check prefix invariance and the exclusion of retrospective paths. There is no separate time-stamped commitment for each support decision.

Both `results/paths.npz` files load with `numpy.load(path, allow_pickle=False)`. The cost axes are seed, home, fragment (support then query), method and prefix (25, 100 and 200 bytes). Hashes cover 1,600 little-endian unsigned 16-bit predictions. States cover a pooled trace, synchronized pooled checkpoint and fresh trace. The JSON receipts give ordered column labels, versions, seeds, times, work, intervals and resumption status.

* Graph uses 0–42 plus 47 as the retrospective reference and adds 43 and 48. The rule axes after fragment are foreign, shuffled and local, then cell. Usage and structure start with private online followed by those three rules. Historical prices store low and high limbs in base 2⁶⁰. Recipient prices use home, fragment, width minus two, cell and action. The fixed grid has seven controls and one table minimum. The removal array uses home, private then eight foreign panels, excluded residue and prefix.
* Span uses 0–49 plus 57 as the reference and adds 50, 54, 55, 56 and 58. Matrix order is independent, foreign, shuffled, historical local and random ranks. Training counts use home, segment, adaptive or random order, width minus two, source and destination quartiles. The grid has six baseline methods and four foreign strengths in protocol order at each width. Both studies use the existing exact wire grid in units of 2⁻⁴⁹ bits for member totals.

The sole gate divides whole-query savings by pooled raw loss plus 144 × (5,504 + 51,200 / 65,536) bits. A result below 2% before rounding omits that family. Instrumented worker validation separately checks 14,752 program bits. The optimistic gate grants free extra fitting, support, memory, selection, search and validation. No claim of matched-compute superiority follows.

## Private replay and cost

Preserve the original run. In a separate disposable checkout follow the [donor restoration guide](../predictive/REPRODUCE.md) to provide the nine verified home files, native controls and all 16 original G4 states. Keep the published [recurrence prices](../carry/results/paths.npz) and summary. Build the worker and set the thread limits above. Set aside both new result directories only in this disposable checkout. Use empty local namespaces for the new studies. Run sequentially.

```sh
python3 -m edges.screen
python3 -m edges.verify --private
python3 -m edges.report
python3 -m edges.persistence
python3 -m span.screen
python3 -m span.verify --private
python3 -m span.report
python3 -m span.capacity
python3 -m edges.plot
make -f coupled/Makefile coupled-test
```

The drivers acquire an exclusive lock. Use `make stop` for an intentional halt. When interrupted and unlocked, repeat the original command. Each primary driver rebuilds the shared inputs, checks each atomic seed receipt and resumes only missing seeds. A completed summary blocks replacement. The span run pins the graph files including timing, so keep the regenerated pair together. Check prices, proposal and state digests, matrices, choices and restart evidence. Times and signatures containing regenerated receipts may differ. To recreate only the capacity proof in an isolated checkout with its primary results, set aside the secondary JSON and Markdown, retain the nine home files, and run `python3 -m span.capacity`. That short replay repeats in full on interruption.

The [graph](results/RESULTS.md) and [span](../span/results/RESULTS.md) drivers used 636.01 CPU seconds and 213.49 elapsed seconds combined. Each ran 864 native visits and compared 460,800 packets. Restoring seed 16 at byte 81 reproduced 952 subsequent packets and the synchronized state in each study. Native work totaled 88,739,328 neuron steps including 265,728 for both restart checks. The [capacity replay](../span/results/CAPACITY.md) used another 4.20 CPU seconds and 4.21 elapsed seconds. Persistence reduced 288 paired width tables without new forecasts. These times exclude prior donor training, historical recurrence computations, separate offline audits, tests and rendering. The full reports account for external prediction work, controls, searches, stored tables and validation separately. No sealed data were needed.
