# What did a single change in uncertainty accomplish?

The directional criterion **passed**. The separate test of changing the noise amount **failed**. The [registered probe](../IMPULSE.md) holds earlier observations and the private state fixed. At one update it skips process noise, gives all directions an equal share, or fixes the amount by setting the surprise coefficient to zero. The branch then resumes its ordinary dynamics. The measured outcomes cover the next two visits to that same position. A branch never changes any other experiment.

At the first visit, only the predictive variance can differ. At the second, the intervening observation can also have changed the mean. Positive numbers favor the factual update. Surprise means the trigger received at most 25% probability. Support selected a fixed width separately for each fit. The primary mixed forecast and the [eligibility decision](RESULTS.md) remain unchanged.

## Savings in bits per event

Pool the eight panels within a destination by event count, then equally weight all nine destinations. Joint savings sum both visits. The last contrast subtracts the other-event mean from the surprise mean within each destination. Positive joint savings and positive contrasts must survive all single-destination omissions for both Skip and Isotropic. Constant tests the separate amount criterion. The 95% Student intervals are descriptive. Triggers overlap and donor histories repeat.

| Intervention | Trigger | First | Second | Joint | Joint 95% | Omit one | Wins / 9 |
|---|---|---:|---:|---:|---:|---:|---:|
| Skip | All | -0.00003319 | +0.00001792 | -0.00001526 | [-0.00006935, +0.00003882] | [-0.00002725, +0.00000315] | 3 |
| Skip | Surprising | +0.00005495 | +0.00015394 | +0.00020889 | [+0.00011305, +0.00030474] | [+0.00017921, +0.00022934] | 9 |
| Skip | Other | -0.00003752 | +0.00001316 | -0.00002436 | [-0.00007966, +0.00003095] | [-0.00003583, -0.00000552] | 3 |
| Skip | Surprising minus other | +0.00009247 | +0.00014078 | +0.00023325 | [+0.00012804, +0.00033846] | [+0.00019934, +0.00025384] | 9 |
| Isotropic | All | -0.00003992 | +0.00000009 | -0.00003983 | [-0.00007398, -0.00000569] | [-0.00004717, -0.00002727] | 1 |
| Isotropic | Surprising | +0.00000948 | +0.00008757 | +0.00009705 | [+0.00002164, +0.00017246] | [+0.00007765, +0.00011355] | 8 |
| Isotropic | Other | -0.00004221 | -0.00000228 | -0.00004449 | [-0.00008098, -0.00000799] | [-0.00005224, -0.00003145] | 2 |
| Isotropic | Surprising minus other | +0.00005168 | +0.00008985 | +0.00014153 | [+0.00005641, +0.00022666] | [+0.00012068, +0.00016388] | 8 |
| Constant | All | -0.00000361 | -0.00000160 | -0.00000521 | [-0.00000881, -0.00000161] | [-0.00000591, -0.00000401] | 1 |
| Constant | Surprising | -0.00000185 | -0.00000269 | -0.00000455 | [-0.00000956, +0.00000047] | [-0.00000522, -0.00000292] | 4 |
| Constant | Other | -0.00000364 | -0.00000155 | -0.00000519 | [-0.00000884, -0.00000155] | [-0.00000589, -0.00000396] | 1 |
| Constant | Surprising minus other | +0.00000179 | -0.00000114 | +0.00000065 | [-0.00000403, +0.00000532] | [-0.00000021, +0.00000190] | 6 |

## Event coverage

| Destination | Support widths in panel order | Eligible | Surprising | Other |
|---|---|---:|---:|---:|
| Speech | 16, 16, 16, 16, 16, 16, 16, 16 | 12,544 | 679 | 11,865 |
| ECG | 16, 16, 16, 16, 16, 16, 16, 16 | 12,544 | 526 | 12,018 |
| EEG | 16, 16, 16, 16, 16, 16, 16, 16 | 12,544 | 510 | 12,034 |
| Weather | 16, 16, 16, 16, 16, 16, 16, 16 | 12,544 | 434 | 12,110 |
| Microscopy | 8, 8, 8, 8, 8, 8, 8, 8 | 12,672 | 468 | 12,204 |
| Astronomy | 8, 8, 8, 8, 8, 8, 8, 8 | 12,672 | 445 | 12,227 |
| Seismogram | 2, 2, 2, 2, 2, 2, 2, 2 | 12,768 | 70 | 12,698 |
| Satellite | 8, 8, 8, 8, 8, 8, 8, 8 | 12,672 | 1,175 | 11,497 |
| Multilingual | 8, 8, 8, 8, 8, 8, 8, 8 | 12,672 | 708 | 11,964 |

## Computation

Both engines agreed on all 113,632 eligible triggers and all 681,792 counterfactual predictions. Each replayed 3,686,400 width forecasts across support and query, then 115,200 factual forecasts at selected widths. The second engine visits positions in parallel and uses a scaled complementary error function to evaluate conditional moments.

The [receipt](impulse.json) includes per-panel totals, event counts and all home effects. The calculation took 26.834 CPU seconds and 9.993 elapsed seconds. No new training or native steps. These probes on familiar domains cannot establish transfer to a new kind.
