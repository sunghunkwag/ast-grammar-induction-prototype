# Can better hiring break the transfer wall?

**The development test failed.** 1 of 16 seeds improved on all three transitions with gains that never shrank. Twelve were required. No sealed kind was opened. All six targets are public development data. These results cannot establish a qualitative leap.

The primary measure averages raw bits per byte at 25, 100 and 200 bytes within each kind, then weights the six kinds equally. Lower is better. Positive savings favor the later generation. Intervals are two-sided paired 95% Student intervals across the same 16 seeds. They describe these files and do not include uncertainty over new kinds.

## Learning over four generations

| Transition | Hiring savings | Positive seeds | Original savings | Extra progress from hiring |
| --- | ---: | ---: | ---: | ---: |
| 1->2 | +0.02885 [-0.00438, +0.06207] | 10/16 | +0.02473 [-0.00858, +0.05804] | +0.00412 [+0.00204, +0.00620] |
| 2->3 | +0.03010 [-0.01129, +0.07149] | 11/16 | +0.02504 [-0.01738, +0.06746] | +0.00506 [+0.00188, +0.00824] |
| 3->4 | +0.01816 [-0.01755, +0.05388] | 6/16 | +0.01832 [-0.01549, +0.05214] | -0.00016 [-0.00485, +0.00453] |
| 1->4 | +0.07711 [+0.02233, +0.13189] | 14/16 | +0.06809 [+0.01125, +0.12493] | +0.00902 [+0.00452, +0.01352] |

## Fresh targets at 200 bytes

All conditions pay the same step budget and target program allocation in the matched columns. Savings equal control minus full. The last column removes the dormant 512 bits for legacy and splits all prior donor program charges across six recipients. The solo learner has no donor charges.

| Generation | Arm | Fresh raw | Matched cost | Savings vs control | Amortized cost |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | full | 7.10422 | 14.80867 | — | 26.32867 |
| 1 | legacy | 7.11328 | 14.81774 | +0.00906 [+0.00667, +0.01145] | 19.93774 |
| 1 | local | 7.11174 | 14.81619 | +0.00752 [+0.00545, +0.00959] | 26.33619 |
| 1 | frozen | 7.10509 | 14.80954 | +0.00087 [+0.00057, +0.00116] | 26.32954 |
| 1 | rule_only | 7.14794 | 14.85239 | +0.04372 [-0.02537, +0.11280] | 26.37239 |
| 1 | cold | 7.15109 | 14.85554 | +0.04687 [-0.02200, +0.11574] | 26.37554 |
| 1 | solo | 7.14899 | 14.85345 | +0.04477 [-0.05314, +0.14269] | 14.85345 |
| 2 | full | 7.06516 | 14.79211 | — | 37.83211 |
| 2 | legacy | 7.07712 | 14.80407 | +0.01196 [+0.00843, +0.01549] | 27.60407 |
| 2 | local | 7.07546 | 14.80242 | +0.01030 [+0.00727, +0.01333] | 37.84242 |
| 2 | frozen | 7.06592 | 14.79287 | +0.00076 [+0.00032, +0.00120] | 37.83287 |
| 2 | rule_only | 7.14762 | 14.87458 | +0.08246 [+0.00309, +0.16184] | 37.91458 |
| 2 | cold | 7.15109 | 14.87804 | +0.08593 [+0.00706, +0.16480] | 37.91804 |
| 2 | solo | 7.11512 | 14.84207 | +0.04996 [-0.04445, +0.14436] | 14.84207 |
| 3 | full | 7.02809 | 14.77755 | — | 49.33755 |
| 3 | legacy | 7.04251 | 14.79196 | +0.01442 [+0.01040, +0.01844] | 35.27196 |
| 3 | local | 7.04063 | 14.79008 | +0.01254 [+0.00902, +0.01606] | 49.35008 |
| 3 | frozen | 7.02888 | 14.77834 | +0.00079 [+0.00046, +0.00112] | 49.33834 |
| 3 | rule_only | 7.14740 | 14.89685 | +0.11931 [+0.04004, +0.19858] | 49.45685 |
| 3 | cold | 7.15109 | 14.90054 | +0.12300 [+0.04465, +0.20134] | 49.46054 |
| 3 | solo | 7.08423 | 14.83368 | +0.05614 [-0.04247, +0.15475] | 14.83368 |
| 4 | full | 6.99708 | 14.76903 | — | 60.84903 |
| 4 | legacy | 7.01274 | 14.78469 | +0.01566 [+0.01081, +0.02051] | 42.94469 |
| 4 | local | 7.01077 | 14.78272 | +0.01369 [+0.00947, +0.01792] | 60.86272 |
| 4 | frozen | 6.99776 | 14.76972 | +0.00068 [+0.00041, +0.00096] | 60.84972 |
| 4 | rule_only | 7.14691 | 14.91886 | +0.14983 [+0.06366, +0.23600] | 60.99886 |
| 4 | cold | 7.15109 | 14.92304 | +0.15401 [+0.06853, +0.23949] | 61.00304 |
| 4 | solo | 7.04597 | 14.81793 | +0.04889 [-0.05007, +0.14786] | 14.81793 |

## Adaptation and differences across worlds

| Generation | 25 bytes | 100 bytes | 200 bytes | Learning cost | Neuron steps per birth |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 7.44345 | 7.11762 | 7.10422 | 7.22176 | 320,512 |
| 2 | 7.43786 | 7.07573 | 7.06516 | 7.19292 | 615,424 |
| 3 | 7.42228 | 7.03807 | 7.02809 | 7.16281 | 910,336 |
| 4 | 7.42419 | 7.01269 | 6.99708 | 7.14465 | 1,205,248 |

Final-generation savings at 200 bytes are descriptive by kind. Earlier prefixes match fresh samples. Solo spends its additional compute gradually.

| Kind | Legacy minus full | Solo minus full |
| --- | ---: | ---: |
| source_code | +0.03706 [+0.02217, +0.05194] | +0.33499 [+0.21966, +0.45033] |
| machine_code | +0.00795 [+0.00193, +0.01397] | -0.12808 [-0.24116, -0.01500] |
| migration | +0.00652 [+0.00178, +0.01126] | +0.25899 [+0.06573, +0.45225] |
| employment | +0.01212 [+0.00392, +0.02032] | +0.14000 [+0.03900, +0.24100] |
| aviation | +0.03593 [+0.02439, +0.04748] | -0.74774 [-1.07320, -0.42227] |
| sonar | -0.00563 [-0.00915, -0.00211] | +0.43520 [+0.36056, +0.50984] |

## Home check against the earlier 24.17% ceiling

The original selector knew each correct next bit and always picked its best voter. The causal matrix only sees learned voices before prediction. The percentage here uses the original common tariff to isolate prediction gains. Only the first generation uses the original oracle observations. The full matrix incurs additional cost in deployment.

| Generation | Legacy raw | Full raw | Savings | Reduction under common version 1 tariff |
| --- | ---: | ---: | ---: | ---: |
| 1 | 6.35787 | 6.35196 | +0.00590 [+0.00218, +0.00963] | +0.0570% |
| 2 | 6.17387 | 6.15349 | +0.02038 [+0.01047, +0.03028] | +0.2002% |
| 3 | 6.18589 | 6.15931 | +0.02658 [+0.01592, +0.03725] | +0.2609% |
| 4 | 6.15939 | 6.13576 | +0.02363 [+0.01744, +0.02982] | +0.2325% |

## Work actually executed

| Stage | Steps | Router ticks | CPU seconds | Sum of job seconds |
| --- | ---: | ---: | ---: | ---: |
| donors | 18,874,368 | 1,179,648 | 53.53 | 74.68 |
| full | 9,830,400 | 614,400 | 52.86 | 76.12 |
| legacy | 9,830,400 | 614,400 | 53.00 | 72.88 |
| local | 9,830,400 | 614,400 | 51.51 | 71.12 |
| frozen | 9,830,400 | 614,400 | 47.34 | 69.15 |
| rule_only | 9,830,400 | 614,400 | 52.50 | 69.55 |
| cold | 9,830,400 | 614,400 | 44.81 | 66.09 |
| solo | 292,945,920 | 18,309,120 | 80.89 | 101.72 |
| total | 370,802,688 | 23,175,168 | 436.43 | 601.32 |

The training path was shared across births, so the physical ledger counts donor work once. Solo repeated the full budget separately on every target. Matched work covers resident and challenger learning, search and one routing pass per tick, including shadow updates in controls. CPU time includes the external scorer and subprocess startup. Jobs overlap across four workers. Checkpoint writes, proof runs, speed measurements and offline reporting are excluded from this table. Equal steps do not imply equal CPU time.

See the [plan](../PLAN.md), [checks before training](controls.json), [all decisions and paired intervals](summary.json), [target losses](targets.csv), [donor losses](donors.csv), [work](work.csv) and [matrix values and state hashes](states.csv).
