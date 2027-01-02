# Fitting history and predicting later data

Each historical entry averages unrounded log loss in nats per bit over ticks 256–1023 and 16 widths with fresh private readouts. Columns show the initial value and the objective after each update, before final matrix quantization. Detached updates the private readouts in the forward pass but stops the derivative through those updates. Each method has its own optimization trajectory.

| Steps | Feature | Detached | Detached minus Feature |
|---:|---:|---:|---:|
| 0 | 0.58952525 | 0.58952525 | +0.00000000 |
| 1 | 0.57880919 | 0.58016308 | +0.00135389 |
| 2 | 0.57167471 | 0.57383574 | +0.00216103 |
| 3 | 0.56685418 | 0.56964405 | +0.00278988 |
| 4 | 0.56351442 | 0.56689547 | +0.00338105 |
| 5 | 0.56122803 | 0.56507214 | +0.00384411 |
| 6 | 0.55968745 | 0.56383360 | +0.00414616 |
| 7 | 0.55860622 | 0.56296266 | +0.00435644 |
| 8 | 0.55778483 | 0.56231507 | +0.00453023 |

| Home | Feature gain | Detached gain | Feature wins vs Detached / 8 |
|---|---:|---:|---:|
| Speech | +0.0215734 | +0.0179138 | 8 |
| ECG | +0.0453792 | +0.0408061 | 8 |
| EEG | +0.0417890 | +0.0370815 | 8 |
| Weather | +0.0229384 | +0.0193198 | 8 |
| Microscopy | +0.0452347 | +0.0404396 | 8 |
| Astronomy | +0.0296631 | +0.0268634 | 8 |
| Seismogram | +0.0250879 | +0.0224765 | 8 |
| Satellite | +0.0356535 | +0.0258249 | 8 |
| Multilingual | +0.0183446 | +0.0141660 | 8 |

Loss decreased on 72/72 segments for Feature and 72/72 for Detached. Feature finished below Detached on 72/72. These are in-sample differences.

| Historical savings (nats/bit) | Mean | Home 95% | Drop-one range |
|---|---:|---:|---:|
| Feature vs initial | +0.0317404 | [+0.0236181, +0.0398628] | [+0.0300356, +0.0334149] |
| Detached vs initial | +0.0272102 | [+0.0195207, +0.0348997] | [+0.0255107, +0.0288407] |
| Feature vs Detached | +0.0045302 | [+0.0028869, +0.0061736] | [+0.0038679, +0.0047701] |

## Later, time-disjoint queries

Positive differences favor Feature. Report bits per byte after quantization and causal width mixing. Average the eight panels in each destination once. Seeds 9–16 repeat these maps. Each interval uses paired means across nine homes with a two-sided 95% Student multiplier and eight degrees of freedom. Omit one home at a time from the summary only. Shared donor data and one query per home make these descriptive sensitivity measures. Historical and later objectives differ in units, aggregation and observations. No inference about unseen families follows.

| Feature vs | Bytes | Mean | Home 95% | Drop-one range | Homes positive |
|---|---|---:|---:|---:|---:|
| Detached | 1–25 | -0.0039064 | [-0.0302509, +0.0224380] | [-0.0144116, -0.0004233] | 3 |
| Detached | 26–100 | +0.0231106 | [+0.0052633, +0.0409578] | [+0.0186784, +0.0278573] | 8 |
| Detached | 101–200 | +0.0077607 | [-0.0028124, +0.0183338] | [+0.0049934, +0.0105962] | 7 |
| Detached | 1–200 | +0.0120585 | [+0.0024084, +0.0217086] | [+0.0092696, +0.0138172] | 7 |
| Random | 1–25 | -0.1458683 | [-0.2882026, -0.0035340] | [-0.1840159, -0.1047897] | 2 |
| Random | 26–100 | -0.0727755 | [-0.1845000, +0.0389490] | [-0.0937872, -0.0370519] | 3 |
| Random | 101–200 | -0.0003066 | [-0.1035763, +0.1029631] | [-0.0198857, +0.0289694] | 5 |
| Random | 1–200 | -0.0456776 | [-0.1294337, +0.0380784] | [-0.0657311, -0.0246937] | 3 |
| Local | 1–25 | -0.2063580 | [-0.4542272, +0.0415113] | [-0.2483469, -0.1304444] | 3 |
| Local | 26–100 | -0.1167393 | [-0.2978615, +0.0643829] | [-0.1445405, -0.0559461] | 3 |
| Local | 101–200 | -0.0590496 | [-0.2644241, +0.1463248] | [-0.0937051, +0.0199444] | 5 |
| Local | 1–200 | -0.0990968 | [-0.2795642, +0.0813706] | [-0.1317175, -0.0369874] | 4 |
| Replay | 1–25 | -0.1458683 | [-0.2882026, -0.0035340] | [-0.1840159, -0.1047897] | 2 |
| Replay | 26–100 | -0.1341368 | [-0.3111202, +0.0428466] | [-0.1681977, -0.0796404] | 3 |
| Replay | 101–200 | -0.0854628 | [-0.3342812, +0.1633556] | [-0.1320156, +0.0043781] | 5 |
| Replay | 1–200 | -0.1112662 | [-0.2937780, +0.0712455] | [-0.1432397, -0.0467002] | 3 |
| Online | 1–25 | -0.1458683 | [-0.2882026, -0.0035340] | [-0.1840159, -0.1047897] | 2 |
| Online | 26–100 | -0.0852793 | [-0.2063266, +0.0357680] | [-0.1080192, -0.0442952] | 4 |
| Online | 101–200 | -0.0612291 | [-0.2175069, +0.0950487] | [-0.0824323, -0.0125699] | 5 |
| Online | 1–200 | -0.0808278 | [-0.1747008, +0.0130452] | [-0.0999178, -0.0597419] | 3 |
| Raw | 1–25 | -0.5295806 | [-0.9710655, -0.0880958] | [-0.6345270, -0.4221687] | 1 |
| Raw | 26–100 | -0.1383421 | [-0.4760219, +0.1993376] | [-0.2415202, -0.0836369] | 4 |
| Raw | 101–200 | +0.1927838 | [-0.1539046, +0.5394722] | [+0.1114294, +0.2787630] | 6 |
| Raw | 1–200 | -0.0216840 | [-0.3332559, +0.2898879] | [-0.1141713, +0.0488449] | 4 |
| Displaced | 1–25 | -0.0271117 | [-0.0589064, +0.0046831] | [-0.0338495, -0.0190344] | 2 |
| Displaced | 26–100 | +0.0010424 | [-0.0527495, +0.0548343] | [-0.0096613, +0.0171923] | 6 |
| Displaced | 101–200 | -0.0316681 | [-0.1031996, +0.0398634] | [-0.0498541, -0.0135225] | 4 |
| Displaced | 1–200 | -0.0188321 | [-0.0675741, +0.0299099] | [-0.0306653, -0.0026934] | 3 |
| No prefix | 1–25 | +0.1564278 | [+0.0546767, +0.2581788] | [+0.1334423, +0.1795811] | 8 |
| No prefix | 26–100 | +0.1950297 | [+0.0675632, +0.3224962] | [+0.1517714, +0.2188552] | 9 |
| No prefix | 101–200 | +0.2857569 | [-0.0498490, +0.6213628] | [+0.1505545, +0.3253225] | 8 |
| No prefix | 1–200 | +0.2355681 | [+0.0156515, +0.4554847] | [+0.1488718, +0.2600302] | 9 |
| No past | 1–25 | +0.2802246 | [+0.0734099, +0.4870392] | [+0.2132909, +0.3172645] | 8 |
| No past | 26–100 | +0.2272872 | [+0.0554151, +0.3991594] | [+0.1826944, +0.2685560] | 7 |
| No past | 101–200 | +0.1892821 | [-0.1494377, +0.5280018] | [+0.0768181, +0.2713427] | 6 |
| No past | 1–200 | +0.2149018 | [-0.0154338, +0.4452374] | [+0.1378742, +0.2558246] | 6 |
| Linear | 1–25 | -0.1499874 | [-0.2842809, -0.0156939] | [-0.1785053, -0.1205416] | 2 |
| Linear | 26–100 | -0.0514716 | [-0.1513760, +0.0484327] | [-0.0821602, -0.0301575] | 3 |
| Linear | 101–200 | -0.0084868 | [-0.1635039, +0.1465302] | [-0.0438761, +0.0448347] | 6 |
| Linear | 1–200 | -0.0422937 | [-0.1542287, +0.0696413] | [-0.0750613, -0.0155676] | 4 |
| No update | 1–25 | +1.8530341 | [+1.0379273, +2.6681408] | [+1.6706724, +2.0923183] | 8 |
| No update | 26–100 | +2.6069869 | [+1.6282466, +3.5857272] | [+2.4015159, +2.9263882] | 9 |
| No update | 101–200 | +2.4816320 | [+1.3729971, +3.5902668] | [+2.2587740, +2.7860162] | 9 |
| No update | 1–200 | +2.4500653 | [+1.5420795, +3.3580512] | [+2.2895823, +2.7519435] | 9 |
| Permuted | 1–25 | +0.0719839 | [-0.0024797, +0.1464475] | [+0.0471808, +0.0911792] | 8 |
| Permuted | 26–100 | +0.0970973 | [+0.0348247, +0.1593699] | [+0.0819075, +0.1105420] | 8 |
| Permuted | 101–200 | +0.0725573 | [-0.0594761, +0.2045908] | [+0.0221257, +0.1002260] | 6 |
| Permuted | 1–200 | +0.0816882 | [-0.0033524, +0.1667287] | [+0.0509025, +0.0971874] | 8 |

## Reproduction and cost

The diagnostic reconstructs all 13 added columns on both fragments, including the prefix replay checkpoints, and all acquisition paths on the query. Exact integer products check 244,800 mixed codes per pass within one unit. The two engines must agree exactly on the archived codes' hashes and prefix prices. See the [receipt](diagnostic.json) for source hashes and work by home. Private verification requires the original inputs.

The first diagnostic pass including retention inputs, selection limits and voting took 86.219 elapsed seconds and 220.682 CPU seconds. The extra verification pass and primary study are accounted for separately.
