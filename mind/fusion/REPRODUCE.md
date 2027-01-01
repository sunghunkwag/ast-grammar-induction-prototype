# Reproducing the causal address study

Use the [reference build and data](../worlds/README.md) in a clean checkout of `mind/living-core`. All commands below run from `mind`. Sources and public receipts are included. Download and extract the digest-pinned development streams separately. These artifacts contain no raw data.

## Verify without training

```sh
python3 worlds/fetch.py
make -f fusion/experiment.mk synthesis-test
make -f fusion/intervene.mk build/intervene
make -f fusion/speed.mk build/fusion_rate
cp hiring/results/controls.json build/hiring-proof.json
cp trust/results/controls.json build/trust-proof.json
cp fusion/results/controls.json build/fusion-proof.json
python3 -m fusion.verify
```

The last command validates source and binary digests, input receipts, address archive hashes, screening eligibility, every matched allocation, primary decision, previous trust traces, retention, proposal counts and secondary comparisons. The copied proof files are checked against the new build. Use the following command with the project Git origin to independently wake the [single-tip checkpoint](https://github.com/sunghunkwag/ast-grammar-induction-prototype/tree/mind/fusion-state). It reports the remote digest, reconstructs seed 16 from birth, compares all generation hashes, checks 512 further predictions and replays each final generator in the first development newcomer.

```sh
python3 -m fusion.restore
```

## Repeat with fresh measurements

Use a second clean checkout to avoid mixing receipts. Repeat the build commands above. For fresh calibration and full replication run the following sequence. Timing-dependent receipts change experiment digests. The published trust screen is a fixed dependency. An independent rerun will not replace the published remote checkpoint.

```sh
make hiring-prove
make trust-prove
python3 -m fusion.screen
python3 -m fusion.report
python3 -m fusion.controls
python3 -m fusion.run
python3 -m fusion.intervene
python3 -m fusion.results
python3 -m fusion.speed
```

The study uses four concurrent seeds and an exclusive comparison lock. Use `make stop` for the main run. Restart with `python3 -m fusion.run` to resume each seed after its latest complete generation. Each generation is installed atomically in `local/fusion` with a prior backup. Repeated continuation and independent target probes cannot feed back to training. The speed benchmark uses one CPU, one pinned speech stream, two initial 256-byte speech segments and the remaining bytes for timing. Two speech fragments are a timing fixture. They carry no evidence of transfer between domains.

## Reading the measurements

The [registered screen](SCREEN.md) uses a previous single-bank hiring trajectory as its reference. The [causal test](PLAN.md) uses a stronger previous two-bank trust learner. The two percentages have different denominators. Selecting in hindsight costs nothing in the idealized screen. The real comparison runs one seeded generator per recipient, with no search over alternatives using target outcomes. The transferred vector is recomputed from experience. Program charge includes its 64 float32 entries. The allocation includes paired networks, speculative neurons, both lag estimates, proposal draws and trust updates. It excludes dynamic memory rent. Visit-level CPU receipts count physical work including discarded updates. Search, evaluation, retention, replay, intervention, calibration, wake and speed runs have separate records. Source compilation, unit tests, storage and network costs and offline summaries are outside the reported step total.
