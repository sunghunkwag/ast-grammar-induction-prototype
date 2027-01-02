# Is there a benefit beyond combining earlier forecasts?

**Blend met the robust advantage criterion.** This [post hoc comparison](../AVERAGING.md) keeps the same queries and observations. It requires lower final loss across all three metrics for the original order and the all-order average, including every omission.

Each pair represents two historical segments from every donor. Parameter averages the underlying learned coefficients once, then updates a single bank of readouts. Blend averages the predictions of separate pair policies at each tick. Draw gives the expected loss of committing uniformly to a single pair from the experience collected so far. All three coincide in round one.

## Raw loss in bits per byte

| Measure | Order | Method | R1 | R2 | R3 | R4 |
|---|---|---|---:|---:|---:|---:|
| Prefix mean | Chronological | Parameter | 5.86317382 | 5.86210935 | 5.86101304 | 5.85964728 |
| Prefix mean | Chronological | Blend | 5.86317382 | 5.85904908 | 5.85873277 | 5.85705772 |
| Prefix mean | Chronological | Draw | 5.86317382 | 5.86281283 | 5.86168660 | 5.86046988 |
| Prefix mean | All orders | Parameter | 5.86095564 | 5.86009004 | 5.85980011 | 5.85964728 |
| Prefix mean | All orders | Blend | 5.86095564 | 5.85872690 | 5.85796662 | 5.85759403 |
| Prefix mean | All orders | Draw | 5.86095564 | 5.86095564 | 5.86095564 | 5.86095564 |
| 200 bytes | Chronological | Parameter | 5.34384176 | 5.34105116 | 5.34172353 | 5.34199023 |
| 200 bytes | Chronological | Blend | 5.34384176 | 5.33799969 | 5.33942802 | 5.33936859 |
| 200 bytes | Chronological | Draw | 5.34384176 | 5.34184753 | 5.34248550 | 5.34292097 |
| 200 bytes | All orders | Parameter | 5.34353617 | 5.34251194 | 5.34217360 | 5.34199023 |
| 200 bytes | All orders | Blend | 5.34353617 | 5.34118963 | 5.34039212 | 5.33999915 |
| 200 bytes | All orders | Draw | 5.34353617 | 5.34353617 | 5.34353617 | 5.34353617 |
| Last 100 | Chronological | Parameter | 4.92977870 | 4.92524560 | 4.92730649 | 4.92889232 |
| Last 100 | Chronological | Blend | 4.92977870 | 4.92477922 | 4.92690537 | 4.92836014 |
| Last 100 | Chronological | Draw | 4.92977870 | 4.92608126 | 4.92807883 | 4.92989610 |
| Last 100 | All orders | Parameter | 4.93066960 | 4.92949800 | 4.92911585 | 4.92889232 |
| Last 100 | All orders | Blend | 4.93066960 | 4.92909758 | 4.92856906 | 4.92831060 |
| Last 100 | All orders | Draw | 4.93066960 | 4.93066960 | 4.93066960 | 4.93066960 |

## Sensitivity to ordering

Count orders with three strictly positive gains, then those also requiring nonshrinking gains. Brackets omit each destination once. The last two columns count omissions retaining each pattern in the original chronology. For the paired difference a gain means an increase in Blend loss minus Parameter loss.

| Measure | Method | Positive | Sustained | Original positive | Original sustained | Positive / 9 | Sustained / 9 |
|---|---|---:|---:|---|---|---:|---:|
| Prefix mean | Parameter | 328 [250, 346] | 20 [11, 26] | yes | yes | 7 | 5 |
| Prefix mean | Blend | 428 [316, 536] | 29 [16, 35] | yes | no | 7 | 0 |
| Prefix mean | Difference | 0 [0, 0] | 0 [0, 0] | no | no | 0 | 0 |
| 200 bytes | Parameter | 339 [323, 451] | 16 [11, 28] | no | no | 0 | 0 |
| 200 bytes | Blend | 474 [358, 675] | 40 [21, 57] | no | no | 0 | 0 |
| 200 bytes | Difference | 0 [0, 0] | 0 [0, 0] | no | no | 0 | 0 |
| Last 100 | Parameter | 388 [324, 395] | 25 [11, 20] | no | no | 0 | 0 |
| Last 100 | Blend | 375 [326, 382] | 20 [11, 19] | no | no | 0 | 0 |
| Last 100 | Difference | 0 [0, 0] | 0 [0, 0] | no | no | 0 | 0 |

## Where the gains came from

Each transition is Draw's decrease plus the increase in Draw minus Blend and the increase in Blend minus Parameter. Their sum equals the Parameter gain before display rounding. By symmetry the first contribution averages to zero over all orders. Intervals are paired 95% Student summaries across nine destinations. The range omits one destination at a time. Donor sets overlap. Neither averaging nor reordering adds independent replicates.

| Measure | Order | Change | Term | Mean | Home 95% | Omit one |
|---|---|---|---|---:|---:|---:|
| Prefix mean | Chronological | 1 → 2 | Component quality | +0.00036100 | [-0.00995818, +0.01068017] | [-0.00131076, +0.00361251] |
| Prefix mean | Chronological | 1 → 2 | Blending | +0.00376374 | [-0.00215604, +0.00968353] | [+0.00122216, +0.00418233] |
| Prefix mean | Chronological | 1 → 2 | Policy averaging | -0.00306026 | [-0.00878881, +0.00266829] | [-0.00349651, -0.00059577] |
| Prefix mean | Chronological | 1 → 2 | Total | +0.00106448 | [-0.00922875, +0.01135770] | [-0.00055613, +0.00431282] |
| Prefix mean | Chronological | 2 → 3 | Component quality | +0.00112622 | [-0.00179796, +0.00405041] | [+0.00039548, +0.00187776] |
| Prefix mean | Chronological | 2 → 3 | Blending | -0.00080991 | [-0.00226669, +0.00064687] | [-0.00095105, -0.00018840] |
| Prefix mean | Chronological | 2 → 3 | Policy averaging | +0.00077999 | [-0.00060646, +0.00216644] | [+0.00018644, +0.00089059] |
| Prefix mean | Chronological | 2 → 3 | Total | +0.00109631 | [-0.00181518, +0.00400780] | [+0.00034935, +0.00186017] |
| Prefix mean | Chronological | 3 → 4 | Component quality | +0.00121672 | [-0.00147159, +0.00390503] | [+0.00073130, +0.00201236] |
| Prefix mean | Chronological | 3 → 4 | Blending | +0.00045833 | [-0.00004448, +0.00096114] | [+0.00028399, +0.00053626] |
| Prefix mean | Chronological | 3 → 4 | Policy averaging | -0.00030929 | [-0.00067971, +0.00006114] | [-0.00036180, -0.00017593] |
| Prefix mean | Chronological | 3 → 4 | Total | +0.00136576 | [-0.00136067, +0.00409219] | [+0.00083936, +0.00214081] |
| Prefix mean | All orders | 1 → 2 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Prefix mean | All orders | 1 → 2 | Blending | +0.00222874 | [+0.00004066, +0.00441682] | [+0.00131757, +0.00247373] |
| Prefix mean | All orders | 1 → 2 | Policy averaging | -0.00136314 | [-0.00330472, +0.00057843] | [-0.00155277, -0.00055046] |
| Prefix mean | All orders | 1 → 2 | Total | +0.00086560 | [+0.00058790, +0.00114329] | [+0.00076711, +0.00092095] |
| Prefix mean | All orders | 2 → 3 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Prefix mean | All orders | 2 → 3 | Blending | +0.00076028 | [+0.00001327, +0.00150729] | [+0.00044829, +0.00084253] |
| Prefix mean | All orders | 2 → 3 | Policy averaging | -0.00047035 | [-0.00113728, +0.00019659] | [-0.00053494, -0.00018999] |
| Prefix mean | All orders | 2 → 3 | Total | +0.00028993 | [+0.00019681, +0.00038305] | [+0.00025830, +0.00030759] |
| Prefix mean | All orders | 3 → 4 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Prefix mean | All orders | 3 → 4 | Blending | +0.00037259 | [-0.00000517, +0.00075035] | [+0.00021473, +0.00041394] |
| Prefix mean | All orders | 3 → 4 | Policy averaging | -0.00021976 | [-0.00054149, +0.00010197] | [-0.00025118, -0.00008580] |
| Prefix mean | All orders | 3 → 4 | Total | +0.00015283 | [+0.00007678, +0.00022888] | [+0.00012892, +0.00017370] |
| 200 bytes | Chronological | 1 → 2 | Component quality | +0.00199423 | [-0.00720901, +0.01119748] | [-0.00050722, +0.00446692] |
| 200 bytes | Chronological | 1 → 2 | Blending | +0.00384784 | [-0.00193499, +0.00963066] | [+0.00136185, +0.00425484] |
| 200 bytes | Chronological | 1 → 2 | Policy averaging | -0.00305147 | [-0.00887571, +0.00277277] | [-0.00346086, -0.00053195] |
| 200 bytes | Chronological | 1 → 2 | Total | +0.00279060 | [-0.00634989, +0.01193109] | [+0.00034982, +0.00523501] |
| 200 bytes | Chronological | 2 → 3 | Component quality | -0.00063797 | [-0.00232287, +0.00104694] | [-0.00119065, -0.00029452] |
| 200 bytes | Chronological | 2 → 3 | Blending | -0.00079036 | [-0.00223222, +0.00065150] | [-0.00096061, -0.00017862] |
| 200 bytes | Chronological | 2 → 3 | Policy averaging | +0.00075596 | [-0.00070380, +0.00221572] | [+0.00012612, +0.00086988] |
| 200 bytes | Chronological | 2 → 3 | Total | -0.00067237 | [-0.00237807, +0.00103334] | [-0.00122358, -0.00032085] |
| 200 bytes | Chronological | 3 → 4 | Component quality | -0.00043547 | [-0.00203895, +0.00116801] | [-0.00077587, -0.00003918] |
| 200 bytes | Chronological | 3 → 4 | Blending | +0.00049490 | [-0.00000043, +0.00099022] | [+0.00034931, +0.00058941] |
| 200 bytes | Chronological | 3 → 4 | Policy averaging | -0.00032612 | [-0.00077304, +0.00012080] | [-0.00039199, -0.00015642] |
| 200 bytes | Chronological | 3 → 4 | Total | -0.00026669 | [-0.00188997, +0.00135658] | [-0.00065861, +0.00011053] |
| 200 bytes | All orders | 1 → 2 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| 200 bytes | All orders | 1 → 2 | Blending | +0.00234654 | [+0.00037063, +0.00432245] | [+0.00152901, +0.00258541] |
| 200 bytes | All orders | 1 → 2 | Policy averaging | -0.00132231 | [-0.00330136, +0.00065674] | [-0.00149278, -0.00047871] |
| 200 bytes | All orders | 1 → 2 | Total | +0.00102423 | [+0.00074724, +0.00130122] | [+0.00096110, +0.00109262] |
| 200 bytes | All orders | 2 → 3 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| 200 bytes | All orders | 2 → 3 | Blending | +0.00079750 | [+0.00012340, +0.00147160] | [+0.00051764, +0.00087743] |
| 200 bytes | All orders | 2 → 3 | Policy averaging | -0.00045916 | [-0.00113528, +0.00021695] | [-0.00051663, -0.00017045] |
| 200 bytes | All orders | 2 → 3 | Total | +0.00033834 | [+0.00024236, +0.00043432] | [+0.00031663, +0.00036080] |
| 200 bytes | All orders | 3 → 4 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| 200 bytes | All orders | 3 → 4 | Blending | +0.00039297 | [+0.00004955, +0.00073639] | [+0.00025020, +0.00043337] |
| 200 bytes | All orders | 3 → 4 | Policy averaging | -0.00020960 | [-0.00056320, +0.00014400] | [-0.00024174, -0.00005998] |
| 200 bytes | All orders | 3 → 4 | Total | +0.00018337 | [+0.00013423, +0.00023252] | [+0.00017094, +0.00019684] |
| Last 100 | Chronological | 1 → 2 | Component quality | +0.00369744 | [-0.00654772, +0.01394259] | [+0.00081100, +0.00657035] |
| Last 100 | Chronological | 1 → 2 | Blending | +0.00130204 | [+0.00060840, +0.00199568] | [+0.00106307, +0.00141608] |
| Last 100 | Chronological | 1 → 2 | Policy averaging | -0.00046637 | [-0.00077427, -0.00015848] | [-0.00052499, -0.00036994] |
| Last 100 | Chronological | 1 → 2 | Total | +0.00453311 | [-0.00527437, +0.01434058] | [+0.00171968, +0.00714101] |
| Last 100 | Chronological | 2 → 3 | Component quality | -0.00199756 | [-0.00408831, +0.00009319] | [-0.00270817, -0.00167181] |
| Last 100 | Chronological | 2 → 3 | Blending | -0.00012858 | [-0.00046572, +0.00020855] | [-0.00024536, -0.00004951] |
| Last 100 | Chronological | 2 → 3 | Policy averaging | +0.00006525 | [-0.00007246, +0.00020295] | [+0.00003277, +0.00010132] |
| Last 100 | Chronological | 2 → 3 | Total | -0.00206090 | [-0.00403790, -0.00008390] | [-0.00268034, -0.00174269] |
| Last 100 | Chronological | 3 → 4 | Component quality | -0.00181728 | [-0.00358063, -0.00005392] | [-0.00223873, -0.00144458] |
| Last 100 | Chronological | 3 → 4 | Blending | +0.00036250 | [-0.00002666, +0.00075166] | [+0.00025697, +0.00045053] |
| Last 100 | Chronological | 3 → 4 | Policy averaging | -0.00013105 | [-0.00034833, +0.00008624] | [-0.00018184, -0.00005463] |
| Last 100 | Chronological | 3 → 4 | Total | -0.00158582 | [-0.00324735, +0.00007570] | [-0.00197004, -0.00124224] |
| Last 100 | All orders | 1 → 2 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Last 100 | All orders | 1 → 2 | Blending | +0.00157202 | [+0.00100476, +0.00213927] | [+0.00143431, +0.00168843] |
| Last 100 | All orders | 1 → 2 | Policy averaging | -0.00040042 | [-0.00065411, -0.00014674] | [-0.00044661, -0.00032109] |
| Last 100 | All orders | 1 → 2 | Total | +0.00117160 | [+0.00081712, +0.00152607] | [+0.00108304, +0.00125272] |
| Last 100 | All orders | 2 → 3 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Last 100 | All orders | 2 → 3 | Blending | +0.00052852 | [+0.00033900, +0.00071804] | [+0.00048088, +0.00056605] |
| Last 100 | All orders | 2 → 3 | Policy averaging | -0.00014637 | [-0.00023065, -0.00006209] | [-0.00015900, -0.00012080] |
| Last 100 | All orders | 2 → 3 | Total | +0.00038215 | [+0.00026073, +0.00050357] | [+0.00035183, +0.00040903] |
| Last 100 | All orders | 3 → 4 | Component quality | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Last 100 | All orders | 3 → 4 | Blending | +0.00025846 | [+0.00016518, +0.00035174] | [+0.00023569, +0.00027774] |
| Last 100 | All orders | 3 → 4 | Policy averaging | -0.00003492 | [-0.00009675, +0.00002690] | [-0.00004597, -0.00001674] |
| Last 100 | All orders | 3 → 4 | Total | +0.00022353 | [+0.00016600, +0.00028107] | [+0.00021182, +0.00023647] |

## Parameter savings over Blend

| Measure | Order | Round | Mean | Home 95% | Omit one |
|---|---|---|---:|---:|---:|
| Prefix mean | Chronological | 1 | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Prefix mean | Chronological | 2 | -0.00306026 | [-0.00878881, +0.00266829] | [-0.00349651, -0.00059577] |
| Prefix mean | Chronological | 3 | -0.00228027 | [-0.00662566, +0.00206512] | [-0.00261387, -0.00040932] |
| Prefix mean | Chronological | 4 | -0.00258956 | [-0.00726322, +0.00208410] | [-0.00294707, -0.00058525] |
| Prefix mean | All orders | 1 | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Prefix mean | All orders | 2 | -0.00136314 | [-0.00330472, +0.00057843] | [-0.00155277, -0.00055046] |
| Prefix mean | All orders | 3 | -0.00183349 | [-0.00444190, +0.00077492] | [-0.00208772, -0.00074045] |
| Prefix mean | All orders | 4 | -0.00205325 | [-0.00498113, +0.00087463] | [-0.00232795, -0.00082625] |
| 200 bytes | Chronological | 1 | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| 200 bytes | Chronological | 2 | -0.00305147 | [-0.00887571, +0.00277277] | [-0.00346086, -0.00053195] |
| 200 bytes | Chronological | 3 | -0.00229551 | [-0.00666315, +0.00207213] | [-0.00260274, -0.00040584] |
| 200 bytes | Chronological | 4 | -0.00262163 | [-0.00739311, +0.00214985] | [-0.00296097, -0.00056225] |
| 200 bytes | All orders | 1 | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| 200 bytes | All orders | 2 | -0.00132231 | [-0.00330136, +0.00065674] | [-0.00149278, -0.00047871] |
| 200 bytes | All orders | 3 | -0.00178147 | [-0.00443658, +0.00087363] | [-0.00200941, -0.00064916] |
| 200 bytes | All orders | 4 | -0.00199107 | [-0.00499818, +0.00101603] | [-0.00224594, -0.00070914] |
| Last 100 | Chronological | 1 | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Last 100 | Chronological | 2 | -0.00046637 | [-0.00077427, -0.00015848] | [-0.00052499, -0.00036994] |
| Last 100 | Chronological | 3 | -0.00040113 | [-0.00064768, -0.00015458] | [-0.00044145, -0.00033717] |
| Last 100 | Chronological | 4 | -0.00053217 | [-0.00083814, -0.00022621] | [-0.00059329, -0.00044407] |
| Last 100 | All orders | 1 | +0.00000000 | [+0.00000000, +0.00000000] | [+0.00000000, +0.00000000] |
| Last 100 | All orders | 2 | -0.00040042 | [-0.00065411, -0.00014674] | [-0.00044661, -0.00032109] |
| Last 100 | All orders | 3 | -0.00054679 | [-0.00088376, -0.00020983] | [-0.00060561, -0.00044189] |
| Last 100 | All orders | 4 | -0.00058172 | [-0.00096859, -0.00019484] | [-0.00065080, -0.00045862] |

## Work

The [price receipt](blend.json) covers two reconstructions of 28 pair paths per home. Each uses 6,451,200 width updates, then prices 763 distinct collections per home. At round four Blend requires four policies, 64 coefficient bytes and 131,328 private state bytes plus four width mixtures, versus 16 and 32,832 bytes for Parameter. This is a comparison at matched historical exposure with different inference costs. No more history was fitted and no extra native steps were used.

The [order calculation](averaging.json) took 1.494 CPU seconds and 1.513 elapsed seconds. It reuses [aggregate prices](blend.npz) and checks the original [order analysis](ORDER.md) independently.
