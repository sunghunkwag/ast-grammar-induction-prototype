# Inheriting address programs at birth

**Skip this family.** Even a perfect visit-specific choice of which programs to import saved **1.01106%** of charged bits across 144 home visits. The [registered cutoff](SCREEN.md) was 2%. No selector was trained. No newcomer or exam observation was used in the screen. The runner checked the already published development decision before starting.

| Intervention relative to all inherited addresses | Charged savings |
| --- | ---: |
| Perfect mask for each seed and home | 1.01106% |
| Best single mask in hindsight across all visits | 0.63706% |
| All addresses local, inherited hiring matrix | 0.06029% |

The mean of the 16 seed percentages was 1.00786% with a paired 95% Student interval of [0.79039%, 1.22533%]. The raw pooled ceiling was 1.96641%. Two individual streams, microscopy and multilingual text, exceeded 2% in hindsight. The pooled criterion includes all nine kinds. Per-visit results cannot justify selecting those kinds after the fact.

The [observer](observer.c) ran 256 complete trajectories for every visit in the sandbox. To fit in memory the build uses one private world per branch. At each visit it copies only the unmodified parent's eight address programs and hiring matrix. The learner initializes each selected local address before proposing challengers. It sees no further information from any other branch. Every mask-zero prediction and legacy vote matched the original [hiring trace](../hiring/results/donors.csv). On the first visit each mask was identical. Later visits had a median of 128 distinct cumulative losses among 256 masks. Duplicating a mask cannot improve the minimum. Masks are alternatives within a visit and provide no extra independent seeds.

The screen cost 1,207,959,552 neuron steps, 457.13 measured CPU seconds and 137.82 elapsed seconds on four workers. It examined 36,864 full trajectories. This is the cost of measuring headroom. Each individual hypothesis is billed only its own 32,768 steps and 1,536 program bits per visit. The [summary](results/summary.json) includes all work receipts. In [home.csv](results/home.csv), mask_losses is a JSON array in numeric mask order. A set bit selects the slot's local initial address. The [judge](../judge/birth_screen.py) scores every bit before disclosure. The oracle chooses only after the whole visit. No hindsight choices enter the learner.

The result rules out this specific choice on the measured paths. Generating new addresses, predicting the value of a rewrite from past experience or changing what future parents publish remain open.

## Verify

From a clean checkout use the build, input and proof-copy steps in the [lens guide](../lens/README.md). Then run the following commands from `mind`. The verification recomputes both ceilings, the 16-seed decision and the report using the published evidence. The final command repeats the birth screen and replaces its timing records locally.

```sh
make -f birth/Makefile build/birth_screen
python3 -m lens.verify
python3 -m birth.screen
```
