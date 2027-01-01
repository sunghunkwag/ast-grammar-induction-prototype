# The timing of partner activity mattered

**The small routing family missed the 2% test.** Even retrospective selection per 200-byte visit across all five timing conditions offered 0.01228% for AdaGrad, 0.01745% for normalized updates and 0.00619% for shrinkage over 64 ticks of delay. No routing policy was trained.

The earlier development result could have reflected the period of inactivity at birth. Here all five conditions had the same initial blank. In the frozen delayed readers, replacing the 64-tick signal with a random delay hurt all three methods in every seed. So did replacing it with current activity. These effects arose on further home continuations with identical base trajectories.

| Reader | Cost with 64 ticks | Savings over current | Over one tick | Over average | Over random |
| --- | ---: | ---: | ---: | ---: | ---: |
| AdaGrad | 5.61394 | 0.03021 | 0.04566 | 0.11034 | 0.12355 |
| Normalized | 5.78899 | 0.05063 | 0.06140 | 0.07380 | 0.13761 |
| Shrinkage | 5.87389 | 0.04648 | 0.02187 | 0.04411 | 0.03856 |

Values are raw bits per byte. For AdaGrad the 95% paired intervals were [0.02526, 0.03516] against current and [0.11506, 0.13204] against random. All methods and seed results are in the [summary](results/summary.json). Matching the initial blank rules out a warm-up difference as the sole explanation. The reader trained with a 64-tick lag, so train-to-test mismatch could still explain the outcome. Sixty-four is also a multiple of eight on byte streams. These observations cannot establish a universal clock, a learned optimum or sustained transfer.

The [registered experiment](SCREEN.md) used 144 visits, an independent all-packet reference and four alternative delayed signal paths on the original causal generator. The intervention took 14,745,600 physical neuron steps, 20,736,000 readout predictions and 68.04 CPU seconds in 23.22 seconds. Run `make -f lagcheck/Makefile lagcheck-screen` with all 16 original coupled checkpoints in place. The [individual results](results/home.csv) and [judge](../judge/lagcheck.py) preserve both reference and intervention hashes.
