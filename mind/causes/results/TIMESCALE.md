# How much answer access could rescue the existing forecasts?

This exploratory analysis followed the [two observed outcomes](../TIMESCALE.md). It gives the selector a separate hindsight decision at each fixed block boundary. The nine 200-byte queries, 16 visits per query and private trajectories stay fixed. Each visit can fall back to the best entire previous forecast from columns 0–50. The charge is unchanged. This is a more permissive comparison than the primary gate.

| Bytes per block | Choices per query | Best member per block | Bayesian upper bound | Upper bound omitting one home | Classification |
| ---: | ---: | ---: | ---: | ---: | --- |
| 200 | 1 | 0.000000% | 0.000000% | 0.000000–0.000000% | Excluded |
| 100 | 2 | 0.000000% | 0.000000% | 0.000000–0.000000% | Excluded |
| 50 | 4 | 0.000000% | 0.000000% | 0.000000–0.000000% | Excluded |
| 25 | 8 | 0.000000% | 0.000000% | 0.000000–0.000000% | Excluded |
| 10 | 20 | 0.115498% | 0.122188% | 0.081228–0.138072% | Excluded |
| 5 | 40 | 0.457461% | 0.467497% | 0.364365–0.528268% | Excluded |
| 1 | 200 | 3.705187% | 3.720241% | 3.423261–4.032756% | Crosses in hindsight |

Exclusion means even the upper bound misses 2% for this clock. Crossing means an answer-aware selector can reach 2%. A successful learner would have to choose before observation and pay for its computation. The intervals here are sensitivity ranges. All 16 seed visits share each component bank. Clocks of 25 and 10 bytes have different boundaries and neither refines the other.

## Loss by home

Raw bits per byte before fallback. Previous averages the 16 individual minima. The next seven columns choose one path independently in each block. The final column bounds additional rounding savings per query in bits before the judge allowance.

| Home | Previous | 200 | 100 | 50 | 25 | 10 | 5 | 1 | Rounding |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 4.40423 | 4.50628 | 4.50546 | 4.49930 | 4.48978 | 4.44840 | 4.36485 | 3.00258 | 1 |
| ECG | 2.95808 | 3.18731 | 3.18731 | 3.18550 | 3.16651 | 3.08847 | 3.01604 | 2.28059 | 1 |
| EEG | 4.03765 | 4.12469 | 4.11977 | 4.09300 | 4.08843 | 4.00250 | 3.88506 | 2.79068 | 1 |
| Weather | 4.21719 | 4.32941 | 4.32923 | 4.28297 | 4.25256 | 4.14977 | 4.01422 | 2.74629 | 1 |
| Microscopy | 2.35217 | 2.47421 | 2.47207 | 2.47140 | 2.46267 | 2.44328 | 2.39331 | 2.01797 | 1 |
| Astronomy | 5.56246 | 5.72941 | 5.72941 | 5.72012 | 5.65194 | 5.46570 | 5.26925 | 4.46769 | 1 |
| Seismogram | 7.74201 | 7.94675 | 7.94539 | 7.92235 | 7.85131 | 7.59573 | 7.30958 | 5.64796 | 1 |
| Satellite | 5.95112 | 6.37552 | 6.32124 | 6.30546 | 6.21166 | 5.99931 | 5.70284 | 4.53111 | 1 |
| Multilingual | 6.66604 | 7.77414 | 7.69904 | 7.65994 | 7.53142 | 7.28239 | 6.83808 | 5.31913 | 1 |

## Why the ceiling holds

On one block, an exact Bayesian mixture assigns the sequence a weighted mean of the members’ sequence probabilities. This follows by cancelling consecutive posterior normalizers. Even choosing weights after seeing the answers cannot beat the largest member probability. A point mass on that member attains it. Membership covers every width and every schedule, including all ablations, with states updated from query start.

Let m be the smallest integer code assigned to the observed outcome by any path at a tick. A posterior mean is at least m. An output within one unit of that mean improves the assigned probability by a factor of at most 1 + 1/m. Multiply these factors over the whole query, take the ceiling of the base-two logarithm by integer comparison, and add 0.001 bit per query for judge error. All 65,535 tariffs were checked within 10⁻¹² bit against 40-digit logarithms. This allowance covers even 1,600 terms and summation. The result covers outputs meeting the one-unit condition. No numerical claim is made for an arbitrary implementation outside that tolerance.

Different emissions, state resets, non-Bayesian updates and adaptive boundaries are outside this result. Selecting a winner with the answers can manufacture an advantage entirely from disagreement. No new data, native training or examination was used.

## Replay

Measured 30.06 CPU and 18.75 elapsed seconds including primary receipt verification. The bank used 8,294,400 latent forecasts with four configurations each and 460,800 independent forecasts. Seven partitions required 61,286,400 member prices in block sums, reusing one table of 8,755,200 losses. The replay checked all 2,592 primary query width and schedule totals across the nine grids for the five forced and four reference methods after seed reuse. Verification used 8,294,400 extra member prices across two grid passes, 28,800 fixed winner prices and 46,540,800 mixture terms. It checked 1,872 paths from columns 51–63 including all fitted ablations, prefix prices and forecast digests. The public check validates receipt structure, refinement and arithmetic. Recomputing minima and rounding products needs the original private queries.

[Receipt](timescale.json) · [Implementation](../timescale.py) · [Tests](../../tests/test_causes_timescale.py)
