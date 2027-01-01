# Reproducing the conditional learning experiment

Run from `mind` on `mind/living-core`. Use Linux x86-64 with the existing sandbox and GCC 14.2. The reference run used Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8. Use four CPUs and 16 GiB or less. The published source archive excludes raw data, local checkpoints and binaries.

## Receipt and test checks

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -f coupled/Makefile coupled-test
make -f writegate/Makefile build/interaction_observer build/writegate
make -f coupled/speed.mk build/coupled_rate
for name in hiring trust fusion coupled
do
    cp "$name/results/controls.json" "build/$name-proof.json"
done
python3 -m interaction.verify
python3 -m writegate.verify
python3 -m coupled.evidence
python3 -m coupled.report
```

These checks bind earlier controls and require byte-identical native builds. The Python audits reprice published rows and decisions. They cannot reconstruct unpublished feature matrices and optimization gradients. A changed compiler may produce different binary hashes. Never overwrite the original receipts to suppress a mismatch.

## Repeat the experiment in an independent worktree

Obtain the specified public development streams with `python3 worlds/fetch.py` as described in the [manifest guide](../worlds/README.md). The screens require the prior fusion donor states for every seed. To recreate them, use the published control receipts above and run `python3 -m fusion.run` in the clean worktree. State hashes must match the published [donor states](../fusion/results/states.csv). Do not use a fresh experimental run to replace previously published evidence. Run the following in a disposable copy. Both screens write local CSV and JSON files, including timings. The step budgets and data identities are deterministic. Binary, source and timing-dependent receipt hashes can change.

```sh
make -f interaction/Makefile interaction-screen
python3 -m interaction.verify
make -f writegate/Makefile writegate-screen
python3 -m writegate.verify
python3 -m coupled.controls
python3 -m coupled.run
python3 -m coupled.speed
```

Only a qualifying interaction screen and passed causal checks enable the training command. Use `make stop` for the main experiment. Reissue `python3 -m coupled.run` to resume at each seed's last complete generation. A partial generation is discarded. The [driver](run.py) verifies all baseline traces before accepting a checkpoint. Keep the same pinned dependencies. A fresh calibration and rerun can have different timing receipts. The [evidence audit](evidence.py) intentionally requires separate review of interrupted or repeated work.

## Check the remote wake

From the original published checkout with the same build, published proofs, verified inputs and Git origin, use `python3 -m coupled.restore`. This fetches the [separate checkpoint](https://github.com/sunghunkwag/ast-grammar-induction-prototype/tree/mind/coupled-state) without replacing local files, reconstructs seed 16 from birth, checks four state hashes, and compares 512 additional donor predictions and two fresh recipient trajectories. Publication mode is restricted to creating a new ref. The [wake receipt](results/restore.json) records the verified remote commit.

The two independent exam panels remain sealed. These instructions exercise development data only.

## Two follow-up screens

Run the receipt checks in the original archive without refitting. The recall screen uses the original fusion donor snapshots and the timing check uses the newer coupled donors.

```sh
make -f recall/Makefile build/recall
make -f lagcheck/Makefile build/lagcheck
python3 -c 'from recall.screen import verify; print(verify()["decision"])'
python3 -c 'from lagcheck.screen import verify; print(verify()["decision"])'
```

To remeasure both in a separate worktree containing all sixteen checkpoints of each kind, run `make -f recall/Makefile recall-screen` and `make -f lagcheck/Makefile lagcheck-screen`. The original receipt used the published evidence file as a dependency. Neither screen reads fresh development newcomers or independent exam data.
