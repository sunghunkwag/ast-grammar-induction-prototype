# Which predictions improved?

Against Random, the reversal test **passed on the matched interval** and **passed on the full query**. A reversal requires lower average width loss and higher deployed loss for Feature, including every single destination omission. Persistence requires both tests. This [post hoc diagnostic](../OBJECTIVE.md) uses the spent queries. It has no effect on the gate.

All prices use the actual wire codes. The training analogue averages 16 log losses. Best fixed width chooses the cheapest complete path per query and map, using the first in a tie. The original mixture uses only earlier evidence. Its excess over that fixed width is a comparison to hindsight. A width selected on the full query need not win within a window. The matched interval reproduces historical scoring times on different data with quantization and clipping.

| Map | Bytes | Mean width loss | Best fixed width | Actual mixture | Mixture minus best |
|---|---|---:|---:|---:|---:|
| Feature | 33–128 | 6.6420092 | 5.2815068 | 5.3270696 | +0.0455628 |
| Feature | 1–200 | 6.7942657 | 5.5299574 | 5.5499347 | +0.0199773 |
| Feature | 1–25 | 7.2401278 | 6.2251306 | 6.1469659 | -0.0781647 |
| Feature | 26–100 | 6.6759488 | 5.3539980 | 5.3930131 | +0.0390151 |
| Feature | 101–200 | 6.7715379 | 5.4881336 | 5.5183680 | +0.0302344 |
| Detached | 33–128 | 6.6612495 | 5.2952392 | 5.3476130 | +0.0523737 |
| Detached | 1–200 | 6.8109246 | 5.5420134 | 5.5619932 | +0.0199798 |
| Detached | 1–25 | 7.2519636 | 6.2298949 | 6.1430595 | -0.0868354 |
| Detached | 26–100 | 6.6949865 | 5.3743498 | 5.4161237 | +0.0417739 |
| Detached | 101–200 | 6.7876185 | 5.4957908 | 5.5261287 | +0.0303379 |
| Random | 33–128 | 6.7676730 | 5.2362203 | 5.2786001 | +0.0423799 |
| Random | 1–200 | 6.9190681 | 5.4842565 | 5.5042570 | +0.0200005 |
| Random | 1–25 | 7.2410462 | 6.0608374 | 6.0010976 | -0.0597397 |
| Random | 26–100 | 6.8019396 | 5.2748084 | 5.3202377 | +0.0454292 |
| Random | 101–200 | 6.9264198 | 5.4971973 | 5.5180614 | +0.0208641 |
| Local | 33–128 | 6.5050606 | 5.1578156 | 5.2035512 | +0.0457356 |
| Local | 1–200 | 6.6709751 | 5.4308375 | 5.4508379 | +0.0200004 |
| Local | 1–25 | 6.9763471 | 6.0150784 | 5.9406079 | -0.0744705 |
| Local | 26–100 | 6.5270704 | 5.1983485 | 5.2762739 | +0.0779254 |
| Local | 101–200 | 6.7025605 | 5.4591441 | 5.4593184 | +0.0001743 |

## Paired savings in bits per byte

Positive favors Feature. Treat the eight panel indices equally and use each once. Use paired, descriptive 95% Student intervals on nine destination means. The range removes each home from scoring in turn. Shared donors, overlapping windows and one query per home restrict inference.

| Feature vs | Bytes | Criterion | Mean | Home 95% | Drop-one range |
|---|---|---|---:|---:|---:|
| Random | 33–128 | Mean width loss | +0.1256637 | [+0.0959498, +0.1553777] | [+0.1155209, +0.1307725] |
| Random | 33–128 | Best fixed width | -0.0452865 | [-0.1419178, +0.0513448] | [-0.0715344, -0.0230725] |
| Random | 33–128 | Actual mixture | -0.0484695 | [-0.1572738, +0.0603348] | [-0.0748232, -0.0260132] |
| Random | 1–200 | Mean width loss | +0.1248023 | [+0.0981915, +0.1514132] | [+0.1167148, +0.1306174] |
| Random | 1–200 | Best fixed width | -0.0457009 | [-0.1294483, +0.0380466] | [-0.0657576, -0.0247198] |
| Random | 1–200 | Actual mixture | -0.0456776 | [-0.1294337, +0.0380784] | [-0.0657311, -0.0246937] |
| Random | 1–25 | Mean width loss | +0.0009184 | [-0.0461593, +0.0479961] | [-0.0119058, +0.0138895] |
| Random | 1–25 | Best fixed width | -0.1642933 | [-0.3089454, -0.0196411] | [-0.2060979, -0.1254615] |
| Random | 1–25 | Actual mixture | -0.1458683 | [-0.2882026, -0.0035340] | [-0.1840159, -0.1047897] |
| Random | 26–100 | Mean width loss | +0.1259908 | [+0.0903412, +0.1616405] | [+0.1146044, +0.1326312] |
| Random | 26–100 | Best fixed width | -0.0791896 | [-0.1605430, +0.0021639] | [-0.1010663, -0.0627439] |
| Random | 26–100 | Actual mixture | -0.0727755 | [-0.1845000, +0.0389490] | [-0.0937872, -0.0370519] |
| Random | 101–200 | Mean width loss | +0.1548820 | [+0.1194539, +0.1903100] | [+0.1478198, +0.1633793] |
| Random | 101–200 | Best fixed width | +0.0090638 | [-0.0985229, +0.1166504] | [-0.0093475, +0.0395111] |
| Random | 101–200 | Actual mixture | -0.0003066 | [-0.1035763, +0.1029631] | [-0.0198857, +0.0289694] |
| Local | 33–128 | Mean width loss | -0.1369486 | [-0.2148811, -0.0590161] | [-0.1623399, -0.1209136] |
| Local | 33–128 | Best fixed width | -0.1236911 | [-0.3174975, +0.0701152] | [-0.1613662, -0.0587073] |
| Local | 33–128 | Actual mixture | -0.1235184 | [-0.3407741, +0.0937372] | [-0.1611731, -0.0456448] |
| Local | 1–200 | Mean width loss | -0.1232907 | [-0.1991670, -0.0474143] | [-0.1429052, -0.1022194] |
| Local | 1–200 | Best fixed width | -0.0991198 | [-0.2796290, +0.0813893] | [-0.1317436, -0.0369876] |
| Local | 1–200 | Actual mixture | -0.0990968 | [-0.2795642, +0.0813706] | [-0.1317175, -0.0369874] |
| Local | 1–25 | Mean width loss | -0.2637807 | [-0.4694208, -0.0581406] | [-0.3021702, -0.1989402] |
| Local | 1–25 | Best fixed width | -0.2100522 | [-0.4580110, +0.0379065] | [-0.2527559, -0.1506392] |
| Local | 1–25 | Actual mixture | -0.2063580 | [-0.4542272, +0.0415113] | [-0.2483469, -0.1304444] |
| Local | 26–100 | Mean width loss | -0.1488783 | [-0.2420634, -0.0556933] | [-0.1796030, -0.1310718] |
| Local | 26–100 | Best fixed width | -0.1556495 | [-0.3654937, +0.0541946] | [-0.1883028, -0.0834950] |
| Local | 26–100 | Actual mixture | -0.1167393 | [-0.2978615, +0.0643829] | [-0.1445405, -0.0559461] |
| Local | 101–200 | Mean width loss | -0.0689774 | [-0.1645122, +0.0265574] | [-0.0929214, -0.0414548] |
| Local | 101–200 | Best fixed width | -0.0289895 | [-0.1896486, +0.1316696] | [-0.0598875, +0.0263058] |
| Local | 101–200 | Actual mixture | -0.0590496 | [-0.2644241, +0.1463248] | [-0.0937051, +0.0199444] |
| Detached | 33–128 | Mean width loss | +0.0192403 | [+0.0048043, +0.0336763] | [+0.0159031, +0.0219359] |
| Detached | 33–128 | Best fixed width | +0.0137324 | [-0.0054307, +0.0328956] | [+0.0076653, +0.0187278] |
| Detached | 33–128 | Actual mixture | +0.0205433 | [+0.0020833, +0.0390034] | [+0.0153224, +0.0237669] |
| Detached | 1–200 | Mean width loss | +0.0166589 | [+0.0018115, +0.0315063] | [+0.0121546, +0.0193656] |
| Detached | 1–200 | Best fixed width | +0.0120561 | [+0.0024057, +0.0217064] | [+0.0092670, +0.0138144] |
| Detached | 1–200 | Actual mixture | +0.0120585 | [+0.0024084, +0.0217086] | [+0.0092696, +0.0138172] |
| Detached | 1–25 | Mean width loss | +0.0118357 | [-0.0066322, +0.0303037] | [+0.0082817, +0.0183608] |
| Detached | 1–25 | Best fixed width | +0.0047643 | [-0.0299605, +0.0394890] | [-0.0087233, +0.0093654] |
| Detached | 1–25 | Actual mixture | -0.0039064 | [-0.0302509, +0.0224380] | [-0.0144116, -0.0004233] |
| Detached | 26–100 | Mean width loss | +0.0190377 | [+0.0034175, +0.0346579] | [+0.0146561, +0.0227946] |
| Detached | 26–100 | Best fixed width | +0.0203518 | [+0.0042076, +0.0364959] | [+0.0166356, +0.0248073] |
| Detached | 26–100 | Actual mixture | +0.0231106 | [+0.0052633, +0.0409578] | [+0.0186784, +0.0278573] |
| Detached | 101–200 | Mean width loss | +0.0160807 | [-0.0029463, +0.0351076] | [+0.0096339, +0.0192044] |
| Detached | 101–200 | Best fixed width | +0.0076572 | [-0.0034826, +0.0187970] | [+0.0048769, +0.0104798] |
| Detached | 101–200 | Actual mixture | +0.0077607 | [-0.0028124, +0.0183338] | [+0.0049934, +0.0105962] |

## Matched interval by destination and width

The three columns compare Feature to Random on bytes 33–128. Each individual width contributes one sixteenth of its savings to the mean.

| Home | Mean width loss | Best fixed width | Actual mixture |
|---|---:|---:|---:|
| Speech | +0.1474129 | -0.0452390 | -0.0451992 |
| ECG | +0.2068062 | -0.2229981 | -0.2229993 |
| EEG | +0.1097987 | +0.0019269 | +0.0623295 |
| Weather | +0.1175608 | -0.1337081 | -0.2281199 |
| Microscopy | +0.0962534 | -0.1518216 | -0.1518277 |
| Astronomy | +0.1422195 | +0.1191440 | +0.1188792 |
| Seismogram | +0.0847934 | +0.1646964 | +0.1623602 |
| Satellite | +0.1400190 | -0.0461269 | -0.0381909 |
| Multilingual | +0.0861098 | -0.0934520 | -0.0934573 |

| Width | Random | Local | Detached |
|---|---:|---:|---:|
| 2 | +0.0896142 | -0.0479683 | +0.0058709 |
| 3 | +0.0199220 | -0.0522250 | -0.0048370 |
| 4 | +0.1390827 | -0.0513693 | +0.0223020 |
| 5 | +0.1325158 | -0.1370954 | +0.0331976 |
| 6 | +0.2665912 | -0.1047594 | +0.0186443 |
| 7 | +0.1594303 | -0.1620711 | +0.0144208 |
| 8 | +0.0388058 | -0.1224327 | -0.0037376 |
| 9 | +0.1751136 | -0.2423604 | +0.0483178 |
| 10 | +0.0753711 | -0.1908049 | +0.0214273 |
| 11 | +0.1873106 | -0.1009673 | +0.0147878 |
| 12 | +0.1411407 | -0.1196883 | +0.0130222 |
| 13 | +0.0868315 | -0.1073233 | +0.0120245 |
| 14 | +0.2487714 | -0.1525751 | +0.0123899 |
| 15 | +0.2183463 | -0.2079976 | +0.0390207 |
| 16 | -0.0811216 | -0.1195232 | +0.0136579 |
| 17 | +0.1128945 | -0.2720164 | +0.0473357 |

## Cost and scope

Each engine reconstructed 162 maps over nine queries for 4,147,200 width forecasts and 259,200 final forecasts. Both had to reproduce the original mixture codes by digest and the three cumulative prices exactly. All 2,592 member digests and all window totals must agree across engines. No new historical training or native steps. The [receipt](objective.json) covers both runs in 5.141 CPU seconds and 5.237 elapsed seconds. [Price archive](objective.npz).
