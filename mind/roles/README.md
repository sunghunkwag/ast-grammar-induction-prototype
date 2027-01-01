# Can a learner reuse the roles of observations across domains?

**The rule for choosing lag ranks missed the 2% gate.** A foreign rule beat local adaptation early on these nine homes. A simpler fixed choice of four ranks beat the foreign rule over the full query, and earlier support rarely chose the new method. The strongest effect came from which positions the recipient could see.

## What the recipient learns

The [earlier study](../branching/results/SOURCES.md) found that fixed lag identities traveled poorly. Here each private recipient ranks the previous 64 bit positions by their association with the next bit. Every 128 observations it reassigns the top six positions and rebuilds its private counts over all earlier examples under the new indexing. The foreign table chooses a subset of ranks based on strength, competition and experience. It carries no lag identities or observations. An identical local learner uses only blocks completed in this fragment. All candidate calculations are external to the unchanged sandboxed worker.

## What could perfect choices save?

| Selection with hindsight | Charged savings | 95% panel interval | Improved queries |
| --- | ---: | ---: | ---: |
| One rank mask per query | 0.02077% | [0.01657, 0.02496] | 30 / 144 |
| One rank mask per evidence cell | **0.13123%** | [0.12231, 0.14013] | 103 / 144 |
| One rank mask per block | 0.32247% | [0.31225, 0.33268] | 112 / 144 |

The middle row alone controls eligibility. It saved 1,254.355 bits on a denominator of 955,862.45 charged bits. Even the last row, which sees each block's outcomes before selecting a mask, falls short. That upper bound assumes one blending mode for the whole trajectory and the registered six ranks and count estimator. It leaves other estimators and within-block changes open.

## Was transfer useful before hindsight?

* **Early adaptation.** With standalone forecasts, the foreign rule saved 0.38255 bits per byte against private adaptation over the first 25 bytes [0.32255, 0.44254]. In the last 100 bytes this fell to 0.02215 [−0.01095, 0.05524]. The private rule defaults to no selected lag on first visiting a cell. Against a foreign rule using fixed absolute positions, reassignment initially cost 0.27145 bits per byte, then saved 0.30353 in the final window.
* **Simpler controls.** Over 200 bytes, private adaptation cost 6.25242 bits per byte, the foreign rule 5.86169, a single foreign mask 5.81332 and the first four ranks 5.77243. The native menu selected on support cost 5.47103. The top-four comparison is one member of a reported range of seven fixed widths. It has no separate confirmation.
* **Incremental value.** Adding the learned rule to the full reference changed five of 144 support-selected predictions at the trajectory level. Cost increased by 0.00270% of the original charge with a 95% panel interval of [−0.00111, 0.00651] for that increase. The expanded menu had no positive seed mean savings.
* **Accumulating history.** Mean prefix savings across consecutive rounds were +0.00205, +0.06584 and −0.01199 bits per byte. The last update changed 4,206 of 14,400 forecasts. The aggregate improvement reversed, with the sign sensitive to omission of a home. Each round has one deterministic trajectory per destination.

## Where the predictive signal came from

The top six positions changed order at 100 of 108 query boundaries. In 106 of 117 blocks at least one candidate lag was divisible by eight. The [registered removal study](ALIGNMENT.md), specified after seeing those results, tested whether the decline from excluding these positions was due simply to removing eight options.

![Matched lag removals and differences by home](results/alignment.png)

Removing the eight multiples of eight cost 1.12293 bits per byte after fitting the table again. The mean cost of the seven other removals was 0.00958. The difference was **1.11334** [1.06327, 1.16342], positive at 200 bytes for all nine homes. Keeping every original action and changing only the lag identities already gave a difference of 1.08162. Recomputing cells contributed −0.01277 and refitting contributed +0.04449. The removal study reproduced both original conditions including all wire digests and prefix costs.

This is evidence for the importance of relative spacing under this predictor. Data encoding and genuine periodic behavior remain possible explanations. Nothing here establishes that a recipient with an unfamiliar encoding would benefit, or that a particular stride should be built into the learner.

## Scope

These are repeated, exploratory home comparisons with 16 paired seeds and eight distinct training panels. Numerical intervals cover variation across panels, with common destinations and no adjustment for multiple contrasts. The estimates waive extra search and fitting costs. The main screen took 334.84 CPU seconds and used 44,369,664 native steps including the successful checkpoint replay. No new C learner or development evaluation qualified. Retention, a compute-matched replay challenge and independent transfer remain untested for these mechanisms.

[Primary tables](results/RESULTS.md) · [Matched removals](results/ALIGNMENT.md) · [Registration](SCREEN.md) · [Reproduction and costs](REPRODUCE.md) · [Research ledger](../CONTINUE_RESEARCH.md)
