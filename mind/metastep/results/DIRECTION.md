# Do historical updates point downhill?

The registered classification for Step was **positive / ambiguous**. The two signs refer to initial and realized ideal savings versus Fixed. Classification requires agreement across the full mean and each destination omission. A conversion loss means the update initially pointed toward lower loss but the full move increased loss. Reverse means the opposite. Ambiguous includes zero.

This [supplement](../DIRECTION.md) is a retrospective analysis of the same queries. Every gradient was computed after forecasts were fixed. A derivative from a query cannot guide any decision. Nothing here can qualify a policy.

## Savings over Fixed in bits per byte

The tangent extrapolates the initial gradient by one full fitted vector. Ideal uses unrounded mixture probabilities. Wire uses the original prices. The last comparison subtracts paired savings. Positive favors Step. Counts include each panel once. The chronological fits and Local have one fit per home.

| Policy | Tangent | Ideal | Wire | Ideal − tangent | Wire − ideal | Positive tangent | Positive ideal | Positive wire | Classification |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Step | +0.0730518 | +0.0135241 | +0.0129275 | -0.0595277 | -0.0005966 | 64/72 | 38/72 | 38/72 | positive / ambiguous |
| Mean | -0.0190569 | -0.0397980 | -0.0397515 | -0.0207411 | +0.0000465 | 31/72 | 12/72 | 12/72 | negative / negative |
| Memoryless | +0.0288909 | -0.0030973 | -0.0032449 | -0.0319882 | -0.0001475 | 56/72 | 35/72 | 35/72 | positive / ambiguous |
| Local | +0.2327952 | +0.0840268 | +0.0832744 | -0.1487684 | -0.0007524 | 9/9 | 9/9 | 9/9 | positive / positive |
| Round 1 | +0.0826652 | +0.0153399 | +0.0146921 | -0.0673253 | -0.0006478 | 8/9 | 5/9 | 5/9 | positive / ambiguous |
| Round 2 | +0.0722516 | +0.0180622 | +0.0174827 | -0.0541894 | -0.0005795 | 8/9 | 5/9 | 5/9 | positive / ambiguous |
| Round 3 | +0.0747341 | +0.0174021 | +0.0168103 | -0.0573320 | -0.0005917 | 8/9 | 5/9 | 5/9 | positive / ambiguous |
| Round 4 | +0.0730637 | +0.0171352 | +0.0165436 | -0.0559285 | -0.0005915 | 8/9 | 5/9 | 5/9 | positive / ambiguous |
| Step minus Mean | +0.0921087 | +0.0533221 | +0.0526790 | -0.0387866 | -0.0006431 | 64/72 | 42/72 | 42/72 | positive / positive |

## Initial contributions

These coordinates decompose a derivative only. A zero retention derivative is expected because at zero coefficients the readout does not use the stored gradient.

| Policy | Instantaneous | Earlier surprise | Gradient memory | Retention |
|---|---:|---:|---:|---:|
| Step | +0.0284550 | +0.0416122 | +0.0029845 | +0.0000000 |
| Mean | -0.0155085 | +0.0003450 | -0.0038935 | +0.0000000 |
| Memoryless | +0.0288909 | +0.0000000 | +0.0000000 | +0.0000000 |
| Local | +0.1251745 | +0.0574356 | +0.0501851 | +0.0000000 |
| Round 1 | +0.0322679 | +0.0489526 | +0.0014447 | +0.0000000 |
| Round 2 | +0.0275991 | +0.0437961 | +0.0008564 | +0.0000000 |
| Round 3 | +0.0292362 | +0.0432866 | +0.0022113 | +0.0000000 |
| Round 4 | +0.0284618 | +0.0416189 | +0.0029830 | +0.0000000 |

## Paired uncertainty and sensitivity

Use descriptive two-sided 95% Student intervals over nine destination means. Donors overlap and there is only one query per destination. Omission removes one destination from the summary without refitting.

| Policy | Measure | Mean | Home 95% | Omission range |
|---|---|---:|---:|---:|
| Step | Tangent | +0.0730518 | [-0.0154046, +0.1615081] | [+0.0556676, +0.1049782] |
| Step | Ideal | +0.0135241 | [-0.0784909, +0.1055390] | [-0.0057470, +0.0448023] |
| Step | Wire | +0.0129275 | [-0.0791439, +0.1049989] | [-0.0063228, +0.0441306] |
| Step | Ideal − tangent | -0.0595277 | [-0.0707499, -0.0483055] | [-0.0614369, -0.0557244] |
| Step | Wire − ideal | -0.0005966 | [-0.0013511, +0.0001579] | [-0.0006716, -0.0003447] |
| Mean | Tangent | -0.0190569 | [-0.0457923, +0.0076785] | [-0.0240596, -0.0139348] |
| Mean | Ideal | -0.0397980 | [-0.0694334, -0.0101626] | [-0.0442517, -0.0326835] |
| Mean | Wire | -0.0397515 | [-0.0694137, -0.0100893] | [-0.0441996, -0.0326321] |
| Mean | Ideal − tangent | -0.0207411 | [-0.0273229, -0.0141592] | [-0.0223733, -0.0187487] |
| Mean | Wire − ideal | +0.0000465 | [-0.0000446, +0.0001377] | [+0.0000074, +0.0000530] |
| Memoryless | Tangent | +0.0288909 | [-0.0289600, +0.0867417] | [+0.0154300, +0.0497370] |
| Memoryless | Ideal | -0.0030973 | [-0.0706049, +0.0644102] | [-0.0184984, +0.0209449] |
| Memoryless | Wire | -0.0032449 | [-0.0707659, +0.0642761] | [-0.0186425, +0.0207782] |
| Memoryless | Ideal − tangent | -0.0319882 | [-0.0427379, -0.0212385] | [-0.0339284, -0.0287921] |
| Memoryless | Wire − ideal | -0.0001475 | [-0.0003694, +0.0000743] | [-0.0001667, -0.0000582] |
| Local | Tangent | +0.2327952 | [+0.1071759, +0.3584146] | [+0.2031005, +0.2585371] |
| Local | Ideal | +0.0840268 | [+0.0184019, +0.1496517] | [+0.0621824, +0.0943664] |
| Local | Wire | +0.0832744 | [+0.0179856, +0.1485632] | [+0.0616110, +0.0935333] |
| Local | Ideal − tangent | -0.1487684 | [-0.2278518, -0.0696851] | [-0.1645813, -0.1347496] |
| Local | Wire − ideal | -0.0007524 | [-0.0014674, -0.0000374] | [-0.0008468, -0.0005714] |
| Round 1 | Tangent | +0.0826652 | [-0.0131391, +0.1784696] | [+0.0637315, +0.1175718] |
| Round 1 | Ideal | +0.0153399 | [-0.0854647, +0.1161446] | [-0.0063771, +0.0492410] |
| Round 1 | Wire | +0.0146921 | [-0.0861802, +0.1155644] | [-0.0070017, +0.0485118] |
| Round 1 | Ideal − tangent | -0.0673253 | [-0.0826885, -0.0519621] | [-0.0701480, -0.0619759] |
| Round 1 | Wire − ideal | -0.0006478 | [-0.0014557, +0.0001601] | [-0.0007295, -0.0003806] |
| Round 2 | Tangent | +0.0722516 | [-0.0145955, +0.1590987] | [+0.0554420, +0.1040779] |
| Round 2 | Ideal | +0.0180622 | [-0.0739418, +0.1100662] | [-0.0012057, +0.0495137] |
| Round 2 | Wire | +0.0174827 | [-0.0745854, +0.1095508] | [-0.0017667, +0.0488617] |
| Round 2 | Ideal − tangent | -0.0541894 | [-0.0674843, -0.0408946] | [-0.0566476, -0.0497667] |
| Round 2 | Wire − ideal | -0.0005795 | [-0.0013198, +0.0001608] | [-0.0006530, -0.0003323] |
| Round 3 | Tangent | +0.0747341 | [-0.0139035, +0.1633717] | [+0.0572317, +0.1068749] |
| Round 3 | Ideal | +0.0174021 | [-0.0756661, +0.1104702] | [-0.0024193, +0.0489999] |
| Round 3 | Wire | +0.0168103 | [-0.0763157, +0.1099364] | [-0.0029903, +0.0483331] |
| Round 3 | Ideal − tangent | -0.0573320 | [-0.0695861, -0.0450778] | [-0.0596510, -0.0532155] |
| Round 3 | Wire − ideal | -0.0005917 | [-0.0013466, +0.0001631] | [-0.0006668, -0.0003385] |
| Round 4 | Tangent | +0.0730637 | [-0.0153783, +0.1615056] | [+0.0556768, +0.1049837] |
| Round 4 | Ideal | +0.0171352 | [-0.0749125, +0.1091828] | [-0.0023081, +0.0485095] |
| Round 4 | Wire | +0.0165436 | [-0.0755604, +0.1086477] | [-0.0028798, +0.0478435] |
| Round 4 | Ideal − tangent | -0.0559285 | [-0.0670158, -0.0448412] | [-0.0579850, -0.0522813] |
| Round 4 | Wire − ideal | -0.0005915 | [-0.0013469, +0.0001639] | [-0.0006666, -0.0003392] |
| Step minus Mean | Tangent | +0.0921087 | [-0.0160601, +0.2002775] | [+0.0696024, +0.1267313] |
| Step minus Mean | Ideal | +0.0533221 | [-0.0639238, +0.1705679] | [+0.0269366, +0.0889287] |
| Step minus Mean | Wire | +0.0526790 | [-0.0646830, +0.1700409] | [+0.0263092, +0.0882049] |
| Step minus Mean | Ideal − tangent | -0.0387866 | [-0.0522656, -0.0253077] | [-0.0426659, -0.0357294] |
| Step minus Mean | Wire − ideal | -0.0006431 | [-0.0014762, +0.0001900] | [-0.0007238, -0.0003521] |

| Destination | Step tangent | Step ideal | Step wire |
|---|---:|---:|---:|
| Speech | +0.0308619 | -0.0362633 | -0.0362651 |
| ECG | +0.1601825 | +0.1020465 | +0.1019547 |
| EEG | +0.1730126 | +0.1287583 | +0.1287622 |
| Weather | +0.1004239 | +0.0441674 | +0.0441680 |
| Microscopy | +0.2121250 | +0.1676923 | +0.1669302 |
| Astronomy | +0.0426356 | -0.0284433 | -0.0310548 |
| Seismogram | -0.1823597 | -0.2367015 | -0.2366978 |
| Satellite | +0.0613521 | +0.0111827 | +0.0111432 |
| Multilingual | +0.0592320 | -0.0307224 | -0.0325933 |

## Work

Each of two engines evaluated 279 complete trajectories. The reverse pass also evaluated 144 centered perturbations. This used 17,971,200 forward width predictions plus differentiation. Maximum initial gradient or objective discrepancy was 2.563e-15. Maximum Step directional derivative discrepancy was 1.214e-09. The [receipt](direction.json) covers 170.594 CPU seconds and 59.836 elapsed seconds. [Aggregate archive](direction.npz).
