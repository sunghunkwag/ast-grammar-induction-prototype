# Selecting hidden representations

**All three rules failed the development gate and are retired.** Geometry, recent credit and address memory reached 1, 3 and 2 of the same 16 seeds with three successive positive nonshrinking gains. Each needed at least 12. All three lost to the previous joint trust rule at 200 bytes in generation 4. No sealed data was used.

The [screen](SCREEN.md) scored 75,497,472 masks on 294,912 ticks. A perfect selector of eight hidden vectors could save 3.46970% over the previous causal joint predictor at the common charge. Mean seed savings were 3.47005% with a paired 95% interval of 3.17670% to 3.76341%. Holding each choice for a byte left 1.21325%. Holding it for 256 bits raised cost by 0.08280%. The real selectors raised cost on the same home data by 0.32280%, 0.33837% and 0.31065%. The retrospective ceiling measures access to the right answer as well as diversity of the paths. It overstates the predictable opportunity.

## What transferred

At 200 fresh bytes in generation 4, inheriting the memory selector saved 0.01405 [0.01202, 0.01607] bits per byte over clearing just those coefficients. It helped in 16 of 16 seeds. Its raw cost was still 6.96037 compared with 6.93175 for joint trust and 6.86013 for two local replay schedules blended together. Its disadvantage to joint trust was 0.02862 [0.01770, 0.03954] bits per byte. It lost on five of six development streams on average, most on aviation. Its mean gains fell from 0.03350 to 0.03066 to 0.01954. These fixed data support a small benefit from the inherited coefficients within this architecture. They give no evidence for a general accelerating transfer effect.

[Decisions and measurements](results/RESULTS.md) cover 6,912 target measurements, all arms, budgets, paired intervals and costs. The [registered protocol](PLAN.md) fixes the design and multiple-testing adjustment. The address programs produce private hidden activations in each world. The [selector](route.c) sees normalized vectors, address keys and past feedback before decoding the chosen voice. The earlier twin computes independent control predictions. No current endpoint probabilities enter selection. Only coefficients are frozen in the frozen arms. The underlying representations and prior evidence still evolve. All trajectories in this study use the original base updates. The natural next experiment would change the address programs themselves at birth.

## Accounting and recovery

All 1,344 baseline packet hashes and 1,920 baseline target costs matched. Each generation 4 arm received 2,410,496 neuron steps per birth at 200 bytes. The total comparison executed 643,301,376 neuron steps in 134.438 elapsed seconds on four workers. It used 423.19 measured CPU seconds including evaluation. This is equal allocated work at the endpoint. The shorter prefixes match fresh observations while solo spends its historical steps gradually. No timing equality is assumed across architectures. Nine selectors, ten new readouts including fixed interpolation and six earlier trust rules run together. The [combined kernel](results/speed.json) reached 7.51 million neuron steps per CPU second on one core, below the 10 million goal. A standalone selector was not timed. The program tariff excludes private dynamic memory. The memory and credit traces occupy 8,192 and 64 extra bytes per world respectively.

The [controls](results/controls.json) checked 100 no-ops, 100 suffix changes, eight replay paths and checkpoint continuation. The no-ops test deterministic ties. The [remote wake](results/restore.json) verified 36 visits, four state hashes and the next 512 forecasts and state after a fresh reconstruction. Counting the comparison, exhaustive screen, calibration, three speed passes and reconstruction gives 728,086,272 neuron steps. Builds, unit tests and reports are separate. No claim of retention on an independent panel follows from checkpoint equality.

## Reproduce

From the repository root on Linux x86-64-v2 with GCC 14.2 and Python 3.12, verify a clean build and the published artifacts as follows. Raw observations stay out of Git. The remote check needs the project origin.

```sh
cd mind
python3 worlds/fetch.py
make -f lens/Makefile lens-test build/lens_rate
cp hiring/results/controls.json build/hiring-proof.json
cp trust/results/controls.json build/trust-proof.json
cp lens/results/controls.json build/lens-proof.json
python3 -m lens.restore
```

To repeat the study, run the data and build commands in a fresh worktree and then run these commands. Fresh timings change the evidence digests and the local run identity. Keep the published trust screen intact. The comparison resumes from the last completed generation per seed. Use `make stop` in this directory to interrupt the comparison.

```sh
make hiring-prove
make trust-prove
python3 -m lens.screen
python3 -m lens.controls
python3 -m lens.run
python3 -m lens.report
python3 -m lens.speed
```
