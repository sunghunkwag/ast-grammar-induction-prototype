# Could a different graph search close the gap?

The conservative upper limit is **0.41339342%** of the charge with all legal fixed graphs, private counts, and free initial weights over widths. The whole class falls short of 2% on this sample.

The [registered calculation](../DIAGNOSTIC.md) allows the judge to see the answers. It keeps the same counts and group alignment, and requires each final code to be within one wire unit of the exact posterior mean based on issued width probabilities. All 135 trained foreign paths passed the corresponding private checks. This argument does not extend to changing graphs online, new probability estimates or adaptive routing.

## Upper limits with free fallback

All entries are percentages against the original 338 options. Each omission excludes a destination from scoring. The first three ideal columns ignore wire rounding. The third even allows a new graph after seeing every complete group, keeping all private conditional counts. Only the last column bounds deployed fixed-graph codes. The bound allows zero loss on every incomplete tail.

| Omit | Ideal unrestricted | Ideal Ordered | Ideal per group | Wire unrestricted | Wire below 2% |
|---|---:|---:|---:|---:|---|
| None | 0.00000000 | 0.00000000 | 1.43734747 | 0.41339342 | yes |
| Speech | 0.00000000 | 0.00000000 | 1.39376469 | 0.46803669 | yes |
| ECG | 0.00000000 | 0.00000000 | 1.61200372 | 0.46362605 | yes |
| EEG | 0.00000000 | 0.00000000 | 1.61472758 | 0.46440945 | yes |
| Weather | 0.00000000 | 0.00000000 | 1.58141567 | 0.46342354 | yes |
| Microscopy | 0.00000000 | 0.00000000 | 1.60800245 | 0.46247525 | yes |
| Astronomy | 0.00000000 | 0.00000000 | 1.41896919 | 0.45819333 | yes |
| Seismogram | 0.00000000 | 0.00000000 | 0.99741374 | 0.20933767 | yes |
| Satellite | 0.00000000 | 0.00000000 | 1.18747231 | 0.26467373 | yes |
| Multilingual | 0.00000000 | 0.00000000 | 1.51576988 | 0.46407933 | yes |

## Lower price limits by width

Each cell is a lower bound in bits on the price of the 200-byte query. The seven width columns include the conservative group rounding correction. The mixed column takes the smallest of those prices and accounts for final rounding. The best actual price among 135 fitted foreign paths is shown for scale.

| Home | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Mixed | Best fitted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Speech | 1598.3115 | 1610.1755 | 1614.6914 | 1611.8616 | 1588.3013 | 1532.7478 | 1374.1890 | 1288.2533 | 1607.7188 |
| ECG | 1541.8716 | 1598.9189 | 1542.8552 | 1604.5820 | 1548.2671 | 1533.9031 | 1168.6423 | 1095.5534 | 1547.3213 |
| EEG | 1277.5361 | 1340.7432 | 1407.5378 | 1494.4526 | 1466.5117 | 1418.1819 | 1110.1023 | 1040.6721 | 1283.0853 |
| Weather | 1300.7974 | 1379.4368 | 1414.3757 | 1470.7483 | 1491.0757 | 1412.1597 | 1088.0547 | 1020.0024 | 1306.5755 |
| Microscopy | 1601.2466 | 1607.2251 | 1497.2307 | 1611.5051 | 1514.6653 | 1506.8901 | 415.8733 | 389.8324 | 533.3651 |
| Astronomy | 1585.7078 | 1610.5938 | 1599.1533 | 1603.1099 | 1521.7656 | 1396.6147 | 976.5012 | 915.4211 | 1018.2236 |
| Seismogram | 1600.9663 | 1609.9187 | 1613.0649 | 1603.8484 | 1567.1038 | 1516.1484 | 1386.8101 | 1300.0856 | 1606.7147 |
| Satellite | 1580.1694 | 1610.4287 | 1510.7222 | 1605.9370 | 1542.6816 | 1469.6917 | 1019.4316 | 955.6683 | 1214.8325 |
| Multilingual | 1517.0156 | 1561.0811 | 1243.1953 | 1544.4060 | 1365.5461 | 1435.7297 | 933.5820 | 875.1843 | 1166.8776 |

## What changes when a parent can arrive later?

Factor compared with both Ordered and Strip must improve in every measure overall and when each destination is omitted. The joint test **failed**. The training comparison uses the data that selected the graph. It measures the effect on the fitted objective. The query comparison replays the same objective on a later reset fragment. Both average the seven width rates equally over complete groups. The last comparison uses actual mixed wire prices on all 1,600 raw bits.

Positive values are bits saved by Factor per target bit. Student 95% intervals are descriptive across nine home means and eight historical panel means. The 16 seeds repeat each panel twice, the homes share donors and the queries are reused.

| Against | Measure | Saved | Home 95% | Panel 95% | Omit one home | Passed |
|---|---|---:|---:|---:|---:|---|
| Ordered | Training | +0.00039500 | [+0.0003280, +0.0004620] | [+0.0002079, +0.0005821] | [+0.00038592, +0.00041910] | yes |
| Ordered | Query | -0.00018737 | [-0.0008582, +0.0004835] | [-0.0006949, +0.0003202] | [-0.00031440, +0.00005133] | no |
| Ordered | Mixed wire | +0.00070519 | [-0.0002509, +0.0016613] | [-0.0013685, +0.0027789] | [+0.00041544, +0.00087799] | yes |
| Strip | Training | +0.00317127 | [+0.0027338, +0.0036088] | [+0.0025109, +0.0038316] | [+0.00305992, +0.00326330] | yes |
| Strip | Query | +0.00205203 | [+0.0001358, +0.0039682] | [+0.0014659, +0.0026382] | [+0.00170655, +0.00248077] | yes |
| Strip | Mixed wire | +0.00478344 | [+0.0015803, +0.0079865] | [+0.0024797, +0.0070872] | [+0.00411703, +0.00556080] | yes |

## Where the effect occurs

Edge counts sum the eight paired Factor graphs per width. A late parent arrives after its child. Strip removes those edges without refitting the graph. Ordered reoptimizes over all legal earlier parents. Each block of three columns gives the mean savings against one control, in the same units as above.

| Home | Earlier | Later | Ordered training | Query | Mixed | Strip training | Query | Mixed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Speech | 118 | 45 | +0.0003943 | -0.0001953 | -0.0003276 | +0.0035351 | -0.0013779 | -0.0014354 |
| ECG | 97 | 44 | +0.0003779 | -0.0006811 | +0.0001075 | +0.0026843 | +0.0029050 | +0.0101147 |
| EEG | 95 | 42 | +0.0004572 | -0.0006583 | +0.0002004 | +0.0036716 | +0.0048158 | +0.0074556 |
| Weather | 104 | 37 | +0.0003169 | +0.0003446 | -0.0006772 | +0.0024828 | +0.0039851 | +0.0096169 |
| Microscopy | 103 | 41 | +0.0004540 | +0.0008289 | +0.0011095 | +0.0029415 | +0.0010306 | +0.0043482 |
| Astronomy | 101 | 48 | +0.0004346 | +0.0001632 | +0.0023045 | +0.0040621 | -0.0002162 | +0.0032674 |
| Seismogram | 119 | 45 | +0.0004502 | +0.0001332 | -0.0001263 | +0.0034961 | -0.0010864 | -0.0001286 |
| Satellite | 108 | 38 | +0.0002022 | +0.0004755 | +0.0030232 | +0.0024350 | +0.0047208 | +0.0076144 |
| Multilingual | 106 | 46 | +0.0004676 | -0.0020970 | +0.0007326 | +0.0032330 | +0.0036914 | +0.0021977 |

The 1,337 edges include 386 late parents. These counts include repeated graphs. No answer or query-selected graph entered the issued forecasts.

## Reproduction

Each of two calculations solved 24,723 group problems and 189 whole-query structure problems across the nine homes. They agreed on all 252 integer prices. The private diagnostic used 3.629 CPU seconds in 3.659 seconds elapsed through the aggregate checks. The [receipt](diagnostic.json) retains per-width prices, training and query scores and edge counts. Public replay verifies training scores and contrasts and recomputes every charged limit. Recomputing the node scores on the queries requires the private observations.
