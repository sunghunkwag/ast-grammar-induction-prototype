# Can a second predictor tell when a forecast needs correction?

**The [registered screen](SCREEN.md) missed the 2% cutoff.** Allowing confidence estimates to use predictions learned in the other eight homes saved 142.36 bits in hindsight across 144 queries. The threshold was 19,187.41 bits. Charged headroom was **0.014839%** with a paired 95% seed interval of [0.00772%, 0.02195%]. An equally large search using shuffled lag positions did slightly better in hindsight. The difference against the shuffle was inconclusive.

## What happened with decisions made in advance

Using the earlier support, the expanded search selected a new path on **59 of 144** visits. All 59 changes produced different decoded forecasts. Cost rose by 0.00850% against the reference. The paired interval for savings was [−0.02065%, +0.00364%]. Seven seed means improved. Three home means improved, five worsened and one tied. Any single destination could be removed without reversing the aggregate loss.

| Selection on support | Raw bits per byte at 200 bytes |
| --- | ---: |
| Pool | 5.7876 |
| Delayed AdaGrad | 5.6106 |
| Reference | 5.5683 |
| Expanded with transferred signs | 5.5711 |
| Reference with shuffled additions | 5.5680 |
| Fresh reference | 5.7742 |
| Fresh expanded | 5.7575 |
| Fresh with shuffled additions | 5.7660 |

With **fresh native recipients only**, adding foreign signs saved 0.05018% over the reference in 15 of 16 seed means. The improvement over the matched shuffle was only 0.02558%. Its interval over the eight donor panels crossed zero [−0.00334%, +0.05449%]. This result is exploratory. The fresh workers have no inherited state, but the search still includes predictors learned from earlier local training bytes and chooses on local support. Neither this comparison nor an improvement over the original uncalibrated pool qualifies a learner for the transfer test.

## Why preserve raw input?

In the [earlier experiment](../innovation/README.md), a more accurate transferred predictor made the remaining error stream harder for the native learner to model. Here each worker still learned from the raw bits in order. The external judge grouped earlier correct and incorrect guesses by confidence and agreement with independently fitted predictors. Counts and corrections never changed a native update. The [scalar comparison and suffix tests](../tests/test_calibration_judge.py) check chronology.

All 16 generation-four coupled donor states were used. The reference offered six native forecasts, confidence bins alone, bins with a local sign and bins with two local signs. The expanded search also offered bins with a foreign sign, with or without a local sign. A matched control replaced the foreign weights with their coordinate permutations. Every fit matched its earlier [digest](../innovation/results/paths.npz). The foreign regressions excluded all training observations from the destination. Native pooled forecasts retained their previous home exposure. Each of the eight distinct donor panels occurred twice.

Each comparison used a fresh support [5625,5825) and a separate query [5825,6025) on the nine familiar streams. Hindsight fixed one path for the query. The forward test committed to a path before receiving any query bits. Within the query, private confidence counts updated after each disclosure. Only the raw bits crossed the prediction interface after each forecast.

The [full comparisons](results/RESULTS.md) include adaptation at all prefixes, uncertainty and per-home differences. The [post hoc window analysis](../innovation/results/WINDOWS.md) uses the same support-selected paths. Saving 0.00960 raw bits per byte against the reference in bytes 1–25 was followed by losses of 0.00637 and 0.00328 in the next two windows. This descriptive result did not change the decision. The two studies used disjoint fragments. No newcomer, retention panel, exam or replication data was used.

## Work and limits

The common denominator of 959,370.54 bits includes the original pooled loss, 5,504 program bits and 51,200 steps at 1/65,536 bit per step on each query. The gate granted all additional calibration, fitting and search for free. A single largest grouping needs up to 64 private buckets, or 256 bytes for two 16-bit counts per bucket. This excludes coefficients, working memory and the native state. A dense 64-entry signed integer filter at 64 bits per entry uses 512 bytes before compression. The pooled and local native workers each checked a 14,752-bit program budget. No deployment savings can be inferred from the common screen tariff.

The 288 fragments produced 133,056 priced paths, of which 129,120 were distinct when counted within fragments. The judge used 288 fits on 2,211,840 rows, 4,608,000 binary decisions, 70,041,600 counter visits and 210,124,800 corrected forecasts. Physical work totaled **44,369,664 native neuron steps**, 302.46 CPU seconds and 101.33 elapsed seconds including scoring and search. All 27 original forecasts and final states matched separate pooled replays. Restoring the first home support at byte 81 for seed 16 reproduced 952 remaining packets and the split state. The uninterrupted state matched after synchronized world entry. This was a native restart check. The external counts are recomputed from fragment start.

Across the two screens and the separate sign diagnostic, the totals are **221,582,592** native steps and **1,135.34 CPU seconds**. Builds, tests, post hoc tabulation, offline verification, historical training and publication are additional. No new persistent learner was eligible. Neither screen measured improvement across generations on unfamiliar tasks.

## Reproduce

Follow the [first study instructions](../innovation/REPRODUCE.md) from `mind` using its original evidence. Protocol `ed9c606` and code `ca1ae8f` were published before measuring the new data. Run the following after the first audit.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m unittest discover -s tests -p 'test_calibration*.py'
python3 -m calibration.verify
python3 -m calibration.report
python3 -m innovation.windows
python3 -m innovation.figure
```

The [verifier](verify.py) checks source and receipt hashes, the exact unrounded gate, all 16 search sets and every selected endpoint. The [archive](results/prices.npz) contains the binary64 array `endpoints` with shape (144, 2, 462). Rows follow [visits.csv](results/visits.csv) in seed then home order. The second axis is support then query. Columns follow the labels in [summary.json](results/summary.json). The archive cannot independently reconstruct every intermediate prefix, decoded digest or timing of disclosure.

For a fresh measurement, use a separate copy with the verified streams and 16 earlier states. Keep the original innovation receipts bound to the study. Move only the calibration results folder aside and run `python3 -m calibration.screen` followed by the audit and report. Regenerating the study with different timings can change receipt hashes. The analysis holds the comparison lock. Use `make stop` to halt it and rerun from the checked donors if interrupted.
