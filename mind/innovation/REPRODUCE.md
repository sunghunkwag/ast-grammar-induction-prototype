# Reproduce the reversible prediction screen

Use the `mind` directory of `mind/living-core`. The base commit was `1a1b7dc`. The [opportunity protocol](SCREEN.md) was published at `7d63e3f` and the implementation at `e9cc127` before measuring the home streams. The [secondary analysis](DIAGNOSTIC.md) was registered at `2934948` during the main run before inspecting outcomes, with its implementation published at `dbbcd76` before that analysis. It cannot change the gate. Both use the original [toolchain](../coupled/REPRODUCE.md), four CPUs and 16 GiB.

## Offline verification

Use Linux x86-64, GCC 14.2, Python 3.12.14 and NumPy 2.3.5. No raw data or donor state is needed for the following checks. The build is required for the native protocol tests and byte-identical worker comparison.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile build/coupled
python3 -m unittest discover -s tests -p 'test_innovation*.py'
python3 -m unittest discover -s tests -p 'test_growing.py'
python3 -m innovation.verify
python3 -m innovation.receipts
python3 -m innovation.diagnostic
python3 -m innovation.report
```

[The verifier](verify.py) reconstructs the implementation decision with rational arithmetic on the observed binary64 costs. It checks source and evidence hashes, trajectory consistency, support choices and restart evidence. [The secondary verifier](diagnostic.py) recomputes the sign tables if its receipt exists. Cryptographic digests allow equality checks. They cannot establish causal timing or independently reconstruct signed filters. A replay is required to do that.

## Evidence layout

[The path archive](results/paths.npz) contains only numeric arrays and fixed-width hexadecimal hashes. Load every archive using NumPy with `allow_pickle=False`.

* `costs` has shape (16, 9, 2, 24, 3) in seed, destination, support then query, path and prefix order. The final axis contains cumulative raw loss at 25, 100 and 200 bytes.
* `hashes` omits the prefix axis and records SHA-256 of each decoded full trajectory serialized as little-endian unsigned 16-bit codes. `states` contains the full original packet digest and final original state digest for each fragment. `filters` contains ten hashes per seed and destination of little-endian signed 64-bit coefficient vectors.
* [The summary](results/summary.json) gives path order, seed-level results, panel groupings and work. The first four paths are the native baselines. The other 20 paths alternate native slots 0 and 14 in filter order. The identity is followed by the local, foreign and shuffled fits, each in increasing depth order.
* [The sign archive](results/signs.npz) contains the private count control. Its `count` axes are seed, destination, fragment, filter and four values (error count and the three cumulative losses). `changes` counts disagreements with the same source's one-lag sign. `switches_hash` records hashes of the 1,600 switches packed most significant bit first. `generation` has axes destination, generation, depth and the same four values. `movement` holds sign disagreements across successive generations. [The diagnostic receipt](results/signs.json) contains every derived table.

## Remeasurement and recovery

Use a separate checkout at the same revision with no `local/innovation` directory. Follow the [existing reconstruction instructions](../predictive/REPRODUCE.md) for the original home streams, all 16 generation-four coupled checkpoints and the pinned proof files. Recreating those historical checkpoints requires the original development setup. This screen itself opens only the nine home streams. Move the published `innovation/results` aside in the disposable checkout first. Build the same coupled binary, set the thread variables above and run the following.

```sh
python3 -m innovation.screen
python3 -c 'from innovation.receipts import main; main(private=True)'
python3 -m innovation.diagnostic
python3 -m innovation.report
```

The existing Linux sandbox limits worker memory, time, files and network access. The main study and the sign diagnostic take the exclusive comparison lock. Use `make stop` to halt the driver. Run the interrupted command again in the same worktree. The main driver saves at most one complete receipt per seed atomically in `local/innovation`. It checks the archive digest, source inventory, original checkpoint and home inputs before reuse. An interrupted partial seed must be recomputed. The sign diagnostic is bounded and repeats from the main evidence if interrupted. A complete main result cannot be overwritten by the driver. Timings and their hashes vary on remeasurement. A partial seed's work would have to be reported separately from the completed receipts. No inherited model is changed by either analysis.
