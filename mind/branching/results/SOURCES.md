# Keep eight donors separate or pool them?

Exploratory [regrouping](../SOURCES.md) using identical historical data and no new fitting. Each menu used 64 source segments in eight equal training sets. Choices use only preceding support unless marked hindsight. Local diagnostics are outside both menus. Each result is a raw loss in bits per byte. Lower is better.

| Menu | First 25 | Next 75 | Final 100 | Full 200 |
| --- | ---: | ---: | ---: | ---: |
| Mixed mean | 6.74893 | 6.36453 | 6.06310 | 6.26187 |
| Separate mean | 7.05524 | 6.65551 | 6.38300 | 6.56922 |
| Mixed chosen | 6.57481 | 6.20664 | 5.91764 | 6.10816 |
| Separate chosen | 6.70768 | 6.14251 | 5.86187 | 6.07284 |
| Mixed hindsight | 6.59535 | 6.19354 | 5.89607 | 6.09503 |
| Separate hindsight | 6.73405 | 6.13350 | 5.82905 | 6.05634 |
| Historical local | 6.24882 | 5.76394 | 5.44698 | 5.66607 |
| Support fit | 6.35858 | 5.85580 | 5.53971 | 5.76061 |

## Savings at 200 bytes

Positive values favor the first menu. The omission range drops one destination at a time. The same nine inputs and programs are reused. These are descriptive sensitivity checks.

| Comparison | Savings | Wins | Ties | Drop one home |
| --- | ---: | ---: | ---: | ---: |
| Separate mean vs Mixed mean | -0.307355 | 1 | 0 | [-0.349970, -0.260979] |
| Separate chosen vs Mixed chosen | +0.035321 | 6 | 0 | [-0.019839, +0.089942] |
| Separate hindsight vs Mixed hindsight | +0.038692 | 7 | 0 | [-0.016046, +0.083229] |
| Separate chosen vs Separate mean | +0.496382 | 9 | 0 | [+0.385982, +0.555316] |
| Mixed chosen vs Mixed mean | +0.153707 | 8 | 0 | [+0.105287, +0.173394] |
| Separate chosen vs Separate hindsight | -0.016499 | 0 | 7 | [-0.018561, -0.008056] |
| Mixed chosen vs Mixed hindsight | -0.013128 | 0 | 3 | [-0.014769, -0.010553] |
| Separate hindsight vs Historical local | -0.390270 | 0 | 0 | [-0.438539, -0.307691] |
| Separate chosen vs Historical local | -0.406769 | 0 | 0 | [-0.457101, -0.326252] |
| Separate chosen vs Support fit | -0.312235 | 3 | 0 | [-0.357704, -0.233714] |

## Earlier choices

Each pair counts distinct programs and distinct query forecasts out of eight. Panels use zero-based indexing. Local losses and all individual costs are in the [receipt](sources.json).

| Destination | Mixed panel | Separate home | Mixed diversity | Separate diversity | Mixed chosen | Separate chosen | Best mixed | Best separate |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 7 | ECG | 8 / 8 | 8 / 8 | 7.68360 | 7.67520 | 7.67757 | 7.67520 |
| ECG | 1 | Speech | 8 / 8 | 8 / 8 | 5.48144 | 5.00484 | 5.48144 | 5.00484 |
| EEG | 7 | Speech | 8 / 8 | 8 / 8 | 5.63087 | 5.49659 | 5.59714 | 5.49659 |
| Weather | 0 | Seismogram | 8 / 8 | 8 / 8 | 4.79264 | 4.79663 | 4.77770 | 4.73219 |
| Microscopy | 1 | Satellite | 8 / 8 | 8 / 8 | 3.69499 | 3.59800 | 3.66496 | 3.59800 |
| Astronomy | 6 | Satellite | 8 / 8 | 8 / 8 | 6.19409 | 6.05376 | 6.18325 | 6.05376 |
| Seismogram | 7 | EEG | 8 / 8 | 8 / 8 | 8.19964 | 8.13737 | 8.17705 | 8.13737 |
| Satellite | 3 | EEG | 8 / 8 | 8 / 8 | 5.81704 | 6.21869 | 5.81704 | 6.13464 |
| Multilingual | 0 | Microscopy | 8 / 8 | 8 / 8 | 7.47914 | 7.67448 | 7.47914 | 7.67448 |

Support found a cheapest query program in 3 of nine mixed menus and 7 of nine separate menus. The descriptive criterion of 0.10 bits per byte and six wins was missed. No eligibility decision depends on this result.

The chronological audit replayed 518,400 predictions and 1,996,190 lag tests in 1.07 CPU seconds and 1.07 elapsed seconds.
