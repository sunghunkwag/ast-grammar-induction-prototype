# Can a learned update improve the strongest predictors?

**The transferred optimizer saved 0.00000000000%** of 956,960.803281 charged bits with free fallback and **missed the 2% threshold**. The paired seed interval was [+0.00000000000, +0.00000000000] and the paired panel interval [+0.00000000000, +0.00000000000] percent. Dropping each destination once gave [+0.00000000000, +0.00000000000] percent. It improved 0 of 144 queries for a total of 0.000000000 bits.

Support selected Step 0 times in 144 visits and 0 times with six native choices removed. Scrambled was selected 0 and 0 times in the corresponding Null menus. Full changed 0 query paths and saved +0.00000000000% against Base.

![Chronological loss and paired adaptation intervals](curve.png)

## What the screen measures

Adding the historical foreign fit with free fallback to the cheapest whole query path among columns 0–257 moved loss from 128,624.843038067 to 128,624.843038067 bits. Dividing by the pooled raw loss of 164,272.303281 bits gives 0.00000000000% savings. Reaching the gate required 132.911223 saved bits per visit on average. Only unrounded charged savings govern eligibility. The fallback requires hindsight. All 268 individual paths predict causally. The forward selection uses only the preceding support fragment.

Each recipient keeps a private readout for every position at each word width from 2 to 17 bits. All 13 new paths use the same fixed [Random representation](../../featurefit/SCREEN.md). The inputs contain a constant, eight disclosed bits from earlier words and up to three bits of the current prefix. Each readout predicts from a bias and 12 nonlinear features. All widths mix by their earlier losses, starting fresh for each fragment.

After disclosure, Step writes to the active readouts using their current prediction errors, earlier surprise and a running mean of gradients. A learned gain scales each coordinate's update. A separate momentum term can also write from memory. Only the eight coefficients of this update rule travel between homes. The ledger of errors and the readouts stay private.

Step averages quantized policies from one 128-byte segment per donor across eight other homes. Local uses the recipient's own eight segments. Fits start from zero and take four Adam steps. They differentiate through the readout updates to minimize the ideal mixture's loss before rounding. Mean trains on the average of individual width losses. Memoryless and Plain train without memory under the mixture and mean objectives respectively. Truncated propagates loss through just the preceding update at the same position.

Fixed keeps the zero coefficients. Its predictions must match the earlier Random control. Replay and Online start with Fixed. Every 256 bits they refit from scratch on the observed prefix and rebuild their private states using that prefix. Replay takes four steps per refit and Online takes one. Both keep the mixture evidence from predictions actually issued.

Four interventions keep Step's coefficients. Scrambled shifts the prior gradient memory one coordinate to the right for the readout update. Erase turns off both memory types. No momentum removes only the direct contribution of past gradients. No surprise removes the running surprise while preserving the current error.

## What changed during fitting?

Each entry is the historical training objective in nats per bit averaged across 72 segment fits. All 1,024 ticks contribute to each loss. The final column counts fits with a lower loss after four updates than at initialization. These are in-sample losses before quantization. Compare like objectives only. Mean gives every width equal weight. Mixture prices the entire segment under the ideal Bayesian mixture.

| Fit | Objective | Initial | 1 | 2 | 3 | 4 | Improved / 72 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Step | Mixture | 0.48979953 | 0.48370153 | 0.47987670 | 0.47791395 | 0.47689478 | 72 |
| Mean | Mean | 0.60088000 | 0.59738863 | 0.59517037 | 0.59484582 | 0.59496776 | 71 |
| Memoryless | Mixture | 0.48979953 | 0.48605383 | 0.48314998 | 0.48156057 | 0.48063244 | 66 |
| Plain | Mean | 0.60088000 | 0.59866009 | 0.59633910 | 0.59588641 | 0.59600179 | 56 |
| Truncated | Mixture | 0.48979953 | 0.48491920 | 0.48492558 | 0.48724001 | 0.48998130 | 40 |

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Step against each control. A positive difference favors Step. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Feature | First 25 | +0.173308 | [+0.15673, +0.18989] | [+0.14638, +0.20024] | [+0.11553, +0.21287] | 16 |
| Feature | Next 75 | +0.043211 | [+0.02629, +0.06013] | [+0.01573, +0.07069] | [+0.00221, +0.10864] | 16 |
| Feature | Last 100 | -0.024136 | [-0.04082, -0.00745] | [-0.05123, +0.00296] | [-0.05930, +0.02088] | 4 |
| Random feature | First 25 | +0.080276 | [+0.07015, +0.09040] | [+0.06383, +0.09672] | [+0.05039, +0.10507] | 16 |
| Random feature | Next 75 | +0.029794 | [+0.02796, +0.03162] | [+0.02682, +0.03277] | [+0.00356, +0.06154] | 16 |
| Random feature | Last 100 | -0.016560 | [-0.02690, -0.00622] | [-0.03335, +0.00023] | [-0.03993, +0.01939] | 4 |
| Replay feature | First 25 | +0.080276 | [+0.07015, +0.09040] | [+0.06383, +0.09672] | [+0.05039, +0.10507] | 16 |
| Replay feature | Next 75 | -0.090195 | [-0.09202, -0.08837] | [-0.09317, -0.08722] | [-0.11848, -0.06499] | 0 |
| Replay feature | Last 100 | -0.121240 | [-0.13158, -0.11090] | [-0.13803, -0.10445] | [-0.15454, -0.07110] | 0 |
| Ridge | First 25 | -0.320239 | [-0.34230, -0.29818] | [-0.35607, -0.28441] | [-0.36531, -0.23006] | 0 |
| Ridge | Next 75 | -0.366085 | [-0.37340, -0.35877] | [-0.37796, -0.35421] | [-0.40918, -0.32626] | 0 |
| Ridge | Last 100 | -0.150348 | [-0.16518, -0.13551] | [-0.17444, -0.12626] | [-0.20713, -0.11433] | 0 |
| Local step | First 25 | -0.029095 | [-0.03922, -0.01897] | [-0.04554, -0.01265] | [-0.04877, +0.00652] | 0 |
| Local step | Next 75 | -0.110043 | [-0.11187, -0.10821] | [-0.11301, -0.10707] | [-0.13242, -0.08545] | 0 |
| Local step | Last 100 | -0.050888 | [-0.06123, -0.04055] | [-0.06768, -0.03410] | [-0.07555, +0.01463] | 0 |
| Replay step | First 25 | +0.080276 | [+0.07015, +0.09040] | [+0.06383, +0.09672] | [+0.05039, +0.10507] | 16 |
| Replay step | Next 75 | +0.072393 | [+0.07056, +0.07422] | [+0.06942, +0.07536] | [+0.03911, +0.11648] | 16 |
| Replay step | Last 100 | +0.053352 | [+0.04301, +0.06369] | [+0.03656, +0.07014] | [+0.01620, +0.12989] | 16 |
| Online step | First 25 | +0.080276 | [+0.07015, +0.09040] | [+0.06383, +0.09672] | [+0.05039, +0.10507] | 16 |
| Online step | Next 75 | +0.001872 | [+0.00004, +0.00370] | [-0.00110, +0.00484] | [-0.03211, +0.03773] | 10 |
| Online step | Last 100 | +0.002712 | [-0.00762, +0.01305] | [-0.01408, +0.01950] | [-0.02947, +0.06061] | 8 |
| Scrambled step | First 25 | +0.001431 | [+0.00018, +0.00268] | [-0.00060, +0.00346] | [-0.00272, +0.00545] | 14 |
| Scrambled step | Next 75 | -0.016723 | [-0.01856, -0.01488] | [-0.01971, -0.01373] | [-0.02182, -0.01049] | 0 |
| Scrambled step | Last 100 | -0.027109 | [-0.03292, -0.02130] | [-0.03655, -0.01767] | [-0.03120, -0.01893] | 0 |
| Mean step | First 25 | +0.149586 | [+0.14029, +0.15888] | [+0.13449, +0.16468] | [+0.10653, +0.17390] | 16 |
| Mean step | Next 75 | +0.083859 | [+0.07351, +0.09421] | [+0.06704, +0.10067] | [+0.04954, +0.12150] | 16 |
| Mean step | Last 100 | +0.005067 | [-0.00643, +0.01656] | [-0.01360, +0.02373] | [-0.01927, +0.04299] | 12 |
| Memoryless step | First 25 | +0.006844 | [+0.00446, +0.00923] | [+0.00297, +0.01072] | [-0.00294, +0.01971] | 14 |
| Memoryless step | Next 75 | +0.030376 | [+0.02635, +0.03440] | [+0.02384, +0.03691] | [+0.01592, +0.04162] | 16 |
| Memoryless step | Last 100 | +0.007852 | [+0.00378, +0.01193] | [+0.00123, +0.01447] | [+0.00113, +0.01532] | 14 |
| Plain step | First 25 | +0.145529 | [+0.13605, +0.15500] | [+0.13014, +0.16092] | [+0.10415, +0.17032] | 16 |
| Plain step | Next 75 | +0.083179 | [+0.07202, +0.09434] | [+0.06505, +0.10131] | [+0.05205, +0.12244] | 16 |
| Plain step | Last 100 | -0.002302 | [-0.01542, +0.01082] | [-0.02361, +0.01901] | [-0.02493, +0.03870] | 8 |
| Truncated step | First 25 | +0.038359 | [+0.02564, +0.05107] | [+0.01771, +0.05901] | [+0.02812, +0.04845] | 16 |
| Truncated step | Next 75 | +0.022906 | [+0.01253, +0.03328] | [+0.00606, +0.03976] | [+0.01533, +0.02679] | 14 |
| Truncated step | Last 100 | +0.005827 | [-0.00509, +0.01675] | [-0.01191, +0.02356] | [+0.00277, +0.00897] | 12 |
| Erase step | First 25 | +0.012245 | [+0.00939, +0.01510] | [+0.00760, +0.01689] | [+0.00095, +0.02522] | 16 |
| Erase step | Next 75 | +0.028277 | [+0.02421, +0.03234] | [+0.02167, +0.03488] | [+0.01237, +0.04100] | 16 |
| Erase step | Last 100 | +0.001123 | [-0.00583, +0.00808] | [-0.01017, +0.01241] | [-0.00635, +0.01243] | 8 |
| No momentum step | First 25 | +0.008130 | [+0.00631, +0.00995] | [+0.00517, +0.01109] | [+0.00390, +0.01223] | 16 |
| No momentum step | Next 75 | -0.011894 | [-0.01297, -0.01082] | [-0.01364, -0.01014] | [-0.01645, -0.00535] | 0 |
| No momentum step | Last 100 | -0.023410 | [-0.02833, -0.01849] | [-0.03141, -0.01541] | [-0.02766, -0.01515] | 0 |
| No surprise step | First 25 | +0.000962 | [-0.00014, +0.00206] | [-0.00083, +0.00275] | [-0.00567, +0.01296] | 10 |
| No surprise step | Next 75 | +0.037074 | [+0.03313, +0.04102] | [+0.03067, +0.04348] | [+0.02637, +0.04721] | 16 |
| No surprise step | Last 100 | +0.024582 | [+0.02243, +0.02673] | [+0.02109, +0.02807] | [+0.01937, +0.02802] | 16 |
| Fixed step | First 25 | +0.080276 | [+0.07015, +0.09040] | [+0.06383, +0.09672] | [+0.05039, +0.10507] | 16 |
| Fixed step | Next 75 | +0.029794 | [+0.02796, +0.03162] | [+0.02682, +0.03277] | [+0.00356, +0.06154] | 16 |
| Fixed step | Last 100 | -0.016560 | [-0.02690, -0.00622] | [-0.03335, +0.00023] | [-0.03993, +0.01939] | 4 |

## Does the training objective change the value of memory?

Compare actual mixed forecasts throughout. Each contrast is a saving in bits per byte. Take differences within a historical panel and destination before averaging. Memoryless uses mixture training and Plain uses mean training, both without memory. Positive interaction means that retaining memory helps more under mixture training. This can happen even if memory hurts under both objectives.

Use the eight historical panels once each. The two descriptive 95% Student intervals use nine destination means and eight panel means, respectively. Repeated observations and overlapping donors limit inference. Omission ranges remove one destination at a time from scoring. The last column counts positive destination means. Full queries overlap the disjoint windows.

| Contrast | Bytes | Saving | Home 95% | Panel 95% | Drop one home | Wins / 9 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Memory under mixture (Memoryless − Step) | 1–25 | +0.0068440 | [-0.0376248, +0.0513127] | [+0.0029690, +0.0107190] | [-0.0029404, +0.0197106] | 5 |
| Memory under mixture (Memoryless − Step) | 26–100 | +0.0303761 | [-0.0235474, +0.0842995] | [+0.0238415, +0.0369106] | [+0.0159193, +0.0416231] | 6 |
| Memory under mixture (Memoryless − Step) | 101–200 | +0.0078517 | [-0.0215641, +0.0372675] | [+0.0012345, +0.0144689] | [+0.0011256, +0.0153224] | 5 |
| Memory under mixture (Memoryless − Step) | 1–200 | +0.0161724 | [-0.0123493, +0.0446940] | [+0.0102741, +0.0220707] | [+0.0089963, +0.0233525] | 6 |
| Memory under mean (Plain − Mean) | 1–25 | -0.0040571 | [-0.0129427, +0.0048285] | [-0.0103779, +0.0022637] | [-0.0056609, -0.0014082] | 4 |
| Memory under mean (Plain − Mean) | 26–100 | -0.0006808 | [-0.0120453, +0.0106836] | [-0.0055877, +0.0042260] | [-0.0032082, +0.0025098] | 4 |
| Memory under mean (Plain − Mean) | 101–200 | -0.0073692 | [-0.0178869, +0.0031485] | [-0.0181352, +0.0033968] | [-0.0097359, -0.0042945] | 3 |
| Memory under mean (Plain − Mean) | 1–200 | -0.0044470 | [-0.0121625, +0.0032684] | [-0.0115439, +0.0026498] | [-0.0058362, -0.0025019] | 4 |
| Mixture with memory (Mean − Step) | 1–25 | +0.1495861 | [-0.0096277, +0.3088000] | [+0.1344928, +0.1646794] | [+0.1065290, +0.1739025] | 6 |
| Mixture with memory (Mean − Step) | 26–100 | +0.0838594 | [-0.0936288, +0.2613475] | [+0.0670443, +0.1006744] | [+0.0495412, +0.1214969] | 5 |
| Mixture with memory (Mean − Step) | 101–200 | +0.0050669 | [-0.1162330, +0.1263667] | [-0.0135959, +0.0237297] | [-0.0192739, +0.0429949] | 4 |
| Mixture with memory (Mean − Step) | 1–200 | +0.0526790 | [-0.0646830, +0.1700409] | [+0.0365271, +0.0688309] | [+0.0263092, +0.0882049] | 5 |
| Mixture without memory (Plain − Memoryless) | 1–25 | +0.1386851 | [+0.0221107, +0.2552594] | [+0.1233971, +0.1539731] | [+0.1070907, +0.1605553] | 8 |
| Mixture without memory (Plain − Memoryless) | 26–100 | +0.0528025 | [-0.0756780, +0.1812829] | [+0.0399755, +0.0656294] | [+0.0283122, +0.0838121] | 5 |
| Mixture without memory (Plain − Memoryless) | 101–200 | -0.0101540 | [-0.1070144, +0.0867064] | [-0.0258147, +0.0055067] | [-0.0266826, +0.0233780] | 3 |
| Mixture without memory (Plain − Memoryless) | 1–200 | +0.0320595 | [-0.0608872, +0.1250063] | [+0.0191591, +0.0449600] | [+0.0113101, +0.0623506] | 6 |
| Interaction | 1–25 | +0.0109010 | [-0.0404576, +0.0622596] | [+0.0020369, +0.0197652] | [-0.0005617, +0.0249406] | 5 |
| Interaction | 26–100 | +0.0310569 | [-0.0249125, +0.0870263] | [+0.0232960, +0.0388177] | [+0.0191275, +0.0434223] | 6 |
| Interaction | 101–200 | +0.0152209 | [-0.0142701, +0.0447119] | [+0.0069509, +0.0234909] | [+0.0071300, +0.0196169] | 5 |
| Interaction | 1–200 | +0.0206194 | [-0.0069141, +0.0481529] | [+0.0136781, +0.0275607] | [+0.0143355, +0.0267570] | 6 |
| Step vs Local | 1–25 | -0.0290945 | [-0.1545661, +0.0963770] | [-0.0455412, -0.0126479] | [-0.0487676, +0.0065223] | 6 |
| Step vs Local | 26–100 | -0.1100431 | [-0.1857037, -0.0343825] | [-0.1130147, -0.1070714] | [-0.1324238, -0.0854491] | 1 |
| Step vs Local | 101–200 | -0.0508879 | [-0.2186493, +0.1168736] | [-0.0676756, -0.0341002] | [-0.0755459, +0.0146342] | 3 |
| Step vs Local | 1–200 | -0.0703469 | [-0.1675481, +0.0268543] | [-0.0769920, -0.0637018] | [-0.0831162, -0.0308150] | 3 |
| Step vs Replay | 1–25 | +0.0802758 | [-0.0416551, +0.2022067] | [+0.0638291, +0.0967224] | [+0.0503864, +0.1050712] | 5 |
| Step vs Replay | 26–100 | +0.0723926 | [-0.0925329, +0.2373182] | [+0.0694210, +0.0753643] | [+0.0391132, +0.1164823] | 7 |
| Step vs Replay | 101–200 | +0.0533523 | [-0.1605894, +0.2672940] | [+0.0365646, +0.0701400] | [+0.0162036, +0.1298907] | 6 |
| Step vs Replay | 1–200 | +0.0638578 | [-0.0757322, +0.2034479] | [+0.0572127, +0.0705030] | [+0.0422094, +0.1199859] | 8 |
| Step vs Online | 1–25 | +0.0802758 | [-0.0416551, +0.2022067] | [+0.0638291, +0.0967224] | [+0.0503864, +0.1050712] | 5 |
| Step vs Online | 26–100 | +0.0018721 | [-0.1310665, +0.1348106] | [-0.0010996, +0.0048437] | [-0.0321074, +0.0377332] | 6 |
| Step vs Online | 101–200 | +0.0027124 | [-0.1443757, +0.1498004] | [-0.0140754, +0.0195001] | [-0.0294738, +0.0606087] | 7 |
| Step vs Online | 1–200 | +0.0120927 | [-0.0939773, +0.1181627] | [+0.0054475, +0.0187378] | [-0.0026359, +0.0558141] | 8 |
| Step vs Scrambled | 1–25 | +0.0014309 | [-0.0123755, +0.0152373] | [-0.0005961, +0.0034580] | [-0.0027158, +0.0054504] | 4 |
| Step vs Scrambled | 26–100 | -0.0167230 | [-0.0452356, +0.0117896] | [-0.0197117, -0.0137343] | [-0.0218160, -0.0104918] | 5 |
| Step vs Scrambled | 101–200 | -0.0271095 | [-0.0501402, -0.0040787] | [-0.0365491, -0.0176698] | [-0.0312028, -0.0189260] | 1 |
| Step vs Scrambled | 1–200 | -0.0196470 | [-0.0389219, -0.0003721] | [-0.0252169, -0.0140770] | [-0.0223941, -0.0136634] | 2 |
| Step vs Plain | 1–25 | +0.1455290 | [-0.0065079, +0.2975660] | [+0.1301402, +0.1609179] | [+0.1041503, +0.1703151] | 8 |
| Step vs Plain | 26–100 | +0.0831785 | [-0.0926999, +0.2590569] | [+0.0650518, +0.1013052] | [+0.0520510, +0.1224383] | 5 |
| Step vs Plain | 101–200 | -0.0023023 | [-0.1254595, +0.1208548] | [-0.0236127, +0.0190080] | [-0.0249281, +0.0387004] | 4 |
| Step vs Plain | 1–200 | +0.0482319 | [-0.0707512, +0.1672151] | [+0.0297977, +0.0666662] | [+0.0236297, +0.0857031] | 5 |
| Step vs Truncated | 1–25 | +0.0383586 | [-0.0021579, +0.0788751] | [+0.0177075, +0.0590097] | [+0.0281185, +0.0484461] | 7 |
| Step vs Truncated | 26–100 | +0.0229056 | [-0.0012005, +0.0470117] | [+0.0060553, +0.0397560] | [+0.0153275, +0.0267945] | 6 |
| Step vs Truncated | 101–200 | +0.0058269 | [-0.0075111, +0.0191650] | [-0.0119097, +0.0235636] | [+0.0027721, +0.0089670] | 5 |
| Step vs Truncated | 1–200 | +0.0162979 | [-0.0013888, +0.0339846] | [+0.0019875, +0.0306083] | [+0.0114691, +0.0191077] | 7 |
| Step vs Erase | 1–25 | +0.0122450 | [-0.0367179, +0.0612079] | [+0.0076026, +0.0168874] | [+0.0009492, +0.0252228] | 5 |
| Step vs Erase | 26–100 | +0.0282768 | [-0.0331024, +0.0896561] | [+0.0216726, +0.0348810] | [+0.0123730, +0.0410036] | 6 |
| Step vs Erase | 101–200 | +0.0011230 | [-0.0357541, +0.0380001] | [-0.0101675, +0.0124136] | [-0.0063545, +0.0124274] | 4 |
| Step vs Erase | 1–200 | +0.0126960 | [-0.0224666, +0.0478586] | [+0.0052458, +0.0201461] | [+0.0046155, +0.0229737] | 5 |
| Step vs No momentum | 1–25 | +0.0081300 | [-0.0081892, +0.0244492] | [+0.0051747, +0.0110853] | [+0.0038982, +0.0122305] | 4 |
| Step vs No momentum | 26–100 | -0.0118943 | [-0.0391595, +0.0153708] | [-0.0136441, -0.0101446] | [-0.0164467, -0.0053513] | 5 |
| Step vs No momentum | 101–200 | -0.0234101 | [-0.0452102, -0.0016100] | [-0.0314061, -0.0154140] | [-0.0276609, -0.0151467] | 1 |
| Step vs No momentum | 1–200 | -0.0151492 | [-0.0336213, +0.0033230] | [-0.0192932, -0.0110052] | [-0.0179522, -0.0084112] | 3 |
| Step vs No surprise | 1–25 | +0.0009616 | [-0.0342543, +0.0361775] | [-0.0008277, +0.0027509] | [-0.0056651, +0.0129578] | 6 |
| Step vs No surprise | 26–100 | +0.0370744 | [-0.0000145, +0.0741633] | [+0.0306652, +0.0434837] | [+0.0263669, +0.0472114] | 7 |
| Step vs No surprise | 101–200 | +0.0245818 | [+0.0081049, +0.0410588] | [+0.0210899, +0.0280737] | [+0.0193720, +0.0280159] | 8 |
| Step vs No surprise | 1–200 | +0.0263140 | [+0.0080669, +0.0445612] | [+0.0222993, +0.0303287] | [+0.0211933, +0.0317713] | 8 |
| Step vs Fixed | 1–25 | +0.0802758 | [-0.0416551, +0.2022067] | [+0.0638291, +0.0967224] | [+0.0503864, +0.1050712] | 5 |
| Step vs Fixed | 26–100 | +0.0297942 | [-0.1066353, +0.1662237] | [+0.0268225, +0.0327659] | [+0.0035637, +0.0615374] | 4 |
| Step vs Fixed | 101–200 | -0.0165596 | [-0.1217639, +0.0886447] | [-0.0333473, +0.0002281] | [-0.0399265, +0.0193888] | 3 |
| Step vs Fixed | 1–200 | +0.0129275 | [-0.0791439, +0.1049989] | [+0.0062824, +0.0195726] | [-0.0063228, +0.0441306] | 5 |

### Interaction by destination

| Destination | 1–25 | 26–100 | 101–200 | 1–200 |
| --- | ---: | ---: | ---: | ---: |
| Speech | +0.0029513 | +0.0211598 | -0.0194484 | -0.0014204 |
| ECG | +0.1026031 | +0.0872120 | +0.0005064 | +0.0457831 |
| EEG | -0.1014156 | +0.1264918 | +0.0722662 | +0.0708906 |
| Weather | -0.0405635 | +0.0793898 | +0.0192202 | +0.0343108 |
| Microscopy | +0.0816780 | +0.1096798 | +0.0284836 | +0.0655815 |
| Astronomy | +0.0834839 | +0.0053449 | -0.0114203 | +0.0067297 |
| Seismogram | -0.0243924 | -0.0219664 | -0.0199474 | -0.0212601 |
| Satellite | -0.0086678 | -0.0678666 | +0.0799482 | +0.0134407 |
| Multilingual | +0.0024324 | -0.0599331 | -0.0126205 | -0.0284811 |

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Changed coefficients | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.487775 | 5.757905 | 5.343842 | 5.863174 | — | — | — | — |
| R2 | 6.488420 | 5.756857 | 5.341051 | 5.862109 | 72 | 14030 | +0.001064 | [-0.000556, +0.004313] |
| R3 | 6.485175 | 5.756141 | 5.341724 | 5.861013 | 72 | 14001 | +0.001096 | [+0.000349, +0.001860] |
| R4 | 6.481863 | 5.755088 | 5.341990 | 5.859647 | 71 | 13877 | +0.001366 | [+0.000839, +0.002141] |
| Random | 6.564628 | 5.800577 | 5.358534 | 5.907913 | — | — | — | — |
| Fixed | 6.564628 | 5.800577 | 5.358534 | 5.907913 | — | — | — | — |
| Local | 6.455258 | 5.668357 | 5.275259 | 5.799625 | — | — | — | — |
| Replay | 6.564628 | 5.832526 | 5.409464 | 5.935539 | — | — | — | — |
| Online | 6.564628 | 5.779636 | 5.357699 | 5.900654 | — | — | — | — |

Each round adds two chronological 128-byte segments from each of eight donors. The three transitions changed 9, 9, 9 of nine policies respectively. Each transition compares 72 coefficients and 14,400 forecast codes. All rounds reuse the same queries. R4 pools eight times the historical observations of the local fit. Only the paired foreign fit with one segment per donor matches the local fit's historical volume.

### Last 100 bytes of the chronological query

Positive savings favor R4. Removing weather as a destination preserves its historical observations as a donor for the other homes.

| Comparison | Bits saved per byte | Drop one home | Without weather |
| --- | ---: | ---: | ---: |
| R4 vs Fixed | -0.012402 | [-0.036091, +0.023616] | -0.012821 |
| R4 vs Local | -0.046730 | [-0.071147, +0.018861] | -0.071147 |
| R4 vs Replay | +0.057510 | [+0.020039, +0.134118] | +0.036263 |
| R4 vs Online | +0.006870 | [-0.025638, +0.064836] | +0.004148 |
| R4 vs Mean | +0.007072 | [-0.017796, +0.045191] | +0.006900 |

Mean uses the same 64 historical segments as R4 in this comparison. The paired version of Mean uses the same eight segments as its matching Step fit.

The [order analysis](ORDER.md) checks three positive nonshrinking gains, robustness across 2,520 schedules and lower late loss than all five controls with every single omission. These diagnostics cannot qualify a method for implementation.

## Destination differences

The first two columns give percentages of the original charge. Remaining columns give mean prefix losses in raw bits per byte.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Random | Fixed | Local | Replay | Online |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000000000 | +0.00000000000 | 6.943299 | 6.938693 | 6.940307 | 6.940205 | 6.936205 | 6.936205 | 6.907653 | 7.019170 | 6.965184 |
| ECG | 0.00000000000 | +0.00000000000 | 4.317219 | 4.335179 | 4.330491 | 4.326839 | 4.540000 | 4.540000 | 4.184814 | 4.561948 | 4.502722 |
| EEG | 0.00000000000 | +0.00000000000 | 5.431500 | 5.422333 | 5.418453 | 5.412876 | 5.472386 | 5.472386 | 5.398468 | 5.519300 | 5.473822 |
| Weather | 0.00000000000 | +0.00000000000 | 5.319724 | 5.317731 | 5.316424 | 5.313102 | 5.344823 | 5.344823 | 5.300957 | 5.396170 | 5.324635 |
| Microscopy | 0.00000000000 | +0.00000000000 | 4.403925 | 4.428847 | 4.421775 | 4.424846 | 4.663309 | 4.663309 | 4.244445 | 4.566329 | 4.626146 |
| Astronomy | 0.00000000000 | +0.00000000000 | 5.495927 | 5.492325 | 5.491313 | 5.489974 | 5.561347 | 5.561347 | 5.485995 | 5.670096 | 5.594285 |
| Seismogram | 0.00000000000 | +0.00000000000 | 8.039630 | 8.025601 | 8.028202 | 8.027111 | 7.892097 | 7.892097 | 7.876621 | 7.828564 | 7.843221 |
| Satellite | 0.00000000000 | +0.00000000000 | 7.109621 | 7.100482 | 7.105497 | 7.110331 | 7.059693 | 7.059693 | 7.124565 | 7.064428 | 7.058023 |
| Multilingual | 0.00000000000 | +0.00000000000 | 5.707720 | 5.697793 | 5.696655 | 5.691541 | 5.701358 | 5.701358 | 5.673104 | 5.793849 | 5.717850 |

### Drop each destination from scoring

Training histories stay fixed. All three columns give percentages of the original charge. The final two columns use the decision locked on support.

| Omitted | Opportunity | Full vs Base | Full vs Null |
| --- | ---: | ---: | ---: |
| Speech | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| ECG | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| EEG | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Weather | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Microscopy | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Astronomy | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Seismogram | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Satellite | 0.00000000000 | +0.00000000000 | +0.00000000000 |
| Multilingual | 0.00000000000 | +0.00000000000 | +0.00000000000 |

## Weather sensitivity

The support and query start at logical bytes 17,225 and 17,425. For weather alone these correspond to bytes 5,600 and 5,800 of the [verified 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses the first 1,024 original bytes. This changes the period in a familiar kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.

With that omission, free fallback saved 0.000000000 of 852,695.082482 charged bits (0.00000000000%). Full saved +0.00000000000% against Base and +0.00000000000% against Null.

Step savings against each control with weather omitted, in raw bits per byte.

| Control | First 25 | Next 75 | Last 100 |
| --- | ---: | ---: | ---: |
| Feature | +0.212867 | +0.002209 | -0.017478 |
| Random feature | +0.097550 | +0.014430 | -0.017165 |
| Replay feature | +0.097550 | -0.087532 | -0.125492 |
| Ridge | -0.343720 | -0.326264 | -0.154844 |
| Local step | -0.033383 | -0.109861 | -0.075491 |
| Replay step | +0.097550 | +0.058378 | +0.031919 |
| Online step | +0.097550 | -0.008159 | -0.000196 |
| Scrambled step | +0.001812 | -0.020759 | -0.028514 |
| Mean step | +0.163947 | +0.058916 | +0.004579 |
| Memoryless step | +0.012011 | +0.024720 | +0.004985 |
| Plain step | +0.158624 | +0.058620 | -0.005157 |
| Truncated step | +0.029761 | +0.017894 | +0.002772 |
| Erase step | +0.017725 | +0.021556 | -0.002188 |
| No momentum step | +0.009427 | -0.016039 | -0.024775 |
| No surprise step | +0.005064 | +0.034963 | +0.023128 |
| Fixed step | +0.097550 | +0.014430 | -0.017165 |

## Repeated decisions and forecasts

Compare each method with Step on the same visit. Equal paths share the full forecast digest. Changed codes count individual disagreements out of 230,400 ticks for support and query separately.

| Rule | Equal support paths | Equal query paths | Changed support codes | Changed query codes |
| --- | ---: | ---: | ---: | ---: |
| Local step | 0 | 0 | 226,258 | 226,594 |
| Replay step | 0 | 0 | 225,910 | 225,840 |
| Online step | 0 | 0 | 227,436 | 227,008 |
| Step | 144 | 144 | 0 | 0 |
| Scrambled step | 0 | 0 | 223,240 | 223,728 |
| Mean step | 0 | 0 | 229,634 | 229,614 |
| Memoryless step | 0 | 0 | 227,584 | 227,750 |
| Plain step | 0 | 0 | 229,632 | 229,610 |
| Truncated step | 0 | 0 | 225,230 | 225,474 |
| Erase step | 0 | 0 | 227,472 | 227,630 |
| No momentum step | 2 | 2 | 221,308 | 221,704 |
| No surprise step | 0 | 0 | 226,626 | 226,670 |
| Fixed step | 0 | 0 | 229,002 | 229,124 |

Step reproduced a Base path on 0 of 144 queries. Within visits, 5,705 of 38,592 query forecasts repeated a path. Across support and query, 11,384 of 77,184 forecasts repeated a path.

Seeds eight places apart use the same historical panel. Policy digests cover all eight quantized coefficients. The counts below compare the eight foreign panels with one another and with Local. Each panel contributes one comparison with Local.

| Home | Unique policies | Unique query paths | Local policy matches | Local query path matches |
| --- | ---: | ---: | ---: | ---: |
| Speech | 8 | 8 | 0 | 0 |
| ECG | 8 | 8 | 0 | 0 |
| EEG | 8 | 8 | 0 | 0 |
| Weather | 8 | 8 | 0 | 0 |
| Microscopy | 8 | 8 | 0 | 0 |
| Astronomy | 8 | 8 | 0 | 0 |
| Seismogram | 8 | 8 | 0 | 0 |
| Satellite | 8 | 8 | 0 | 0 |
| Multilingual | 8 | 8 | 0 | 0 |

## Support-selected forecasts

Loss is in raw bits per byte. Lower is better. The first least costly method on the full 200 support bytes remains fixed through all query prefixes. Native contains the original seven methods. Previous contains columns 0–254 including all Feature controls. Base adds controls 255–257. Full adds Step to Base. Null adds Scrambled to Base. Restricted menus remove the first six native controls and retain the uniform native prediction.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.616427 | 6.023036 | 5.703899 |
| Delayed | 6.570501 | 5.885408 | 5.502119 |
| Transfer | 6.613032 | 6.062924 | 5.781894 |
| Cold | 7.014197 | 6.587871 | 6.336801 |
| Fresh0 | 7.001292 | 6.404097 | 6.009332 |
| Fresh14 | 6.928172 | 6.257731 | 5.808521 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 7.214575 | 6.289891 | 5.924210 |
| Phase | 7.097871 | 6.572706 | 6.379754 |
| Shared | 6.708837 | 6.148173 | 5.862565 |
| Split | 6.696596 | 5.851515 | 5.477618 |
| Xor | 6.722650 | 5.939516 | 5.580154 |
| Sub | 6.633713 | 5.944875 | 5.636500 |
| Add | 6.933031 | 6.450506 | 6.323919 |
| Memory0 | 6.722650 | 5.939516 | 5.580154 |
| Memory1 | 7.038141 | 6.450546 | 6.251040 |
| Memory2 | 6.519524 | 5.758766 | 5.399727 |
| Memory3 | 7.120306 | 6.551920 | 6.362908 |
| Memory4 | 6.638747 | 5.834838 | 5.449897 |
| Memory5 | 7.197480 | 6.565096 | 6.367578 |
| Memory6 | 6.011347 | 5.329042 | 5.081104 |
| Memory7 | 7.036598 | 6.560784 | 6.383565 |
| Memory8 | 7.036598 | 6.560784 | 6.383565 |
| Memory9 | 6.011347 | 5.329042 | 5.081104 |
| Memory10 | 7.197480 | 6.565096 | 6.367578 |
| Memory11 | 6.638747 | 5.834838 | 5.449897 |
| Memory12 | 7.120306 | 6.551920 | 6.362908 |
| Memory13 | 6.519524 | 5.758766 | 5.399727 |
| Memory14 | 7.038141 | 6.450546 | 6.251040 |
| Memory15 | 6.722650 | 5.939516 | 5.580154 |
| Small private | 6.016352 | 5.273999 | 5.008272 |
| Small | 5.969013 | 5.263487 | 5.002243 |
| Uniform | 6.244283 | 5.782181 | 5.565487 |
| Private | 5.990800 | 5.260636 | 4.978992 |
| Adapt | 5.966140 | 5.247834 | 4.973679 |
| Marginal | 6.722650 | 5.939516 | 5.580154 |
| Winner | 6.748175 | 5.590449 | 5.156434 |
| Runner | 6.761465 | 5.696530 | 5.291077 |
| Nearest | 6.267351 | 5.346889 | 5.008280 |
| Half | 6.444233 | 5.576898 | 5.191707 |
| Matching | 6.830784 | 5.988896 | 5.589310 |
| Positive | 6.802604 | 5.627272 | 5.178851 |
| Online | 6.367948 | 5.459693 | 5.063409 |
| Graph | 6.403369 | 5.458826 | 5.093744 |
| Static | 6.578932 | 5.669797 | 5.230178 |
| Refit | 6.582799 | 5.621436 | 5.166457 |
| Arrival | 7.162647 | 6.941224 | 6.832208 |
| Reverse | 5.883355 | 5.463616 | 5.243187 |
| Random | 7.011357 | 6.786345 | 6.684371 |
| Independent | 6.610429 | 5.702660 | 5.276366 |
| Span | 6.549036 | 5.665737 | 5.228361 |
| None | 6.722650 | 5.939516 | 5.580154 |
| One | 6.237660 | 5.439903 | 5.154124 |
| Immediate | 6.286554 | 5.465626 | 5.170574 |
| Threshold | 6.249450 | 5.423645 | 5.123706 |
| Growth | 6.238991 | 5.440487 | 5.149984 |
| Shuffle growth | 6.241308 | 5.440759 | 5.152365 |
| Local growth | 6.250323 | 5.433412 | 5.135132 |
| Random mask | 6.239686 | 5.445319 | 5.157711 |
| Exclusive | 6.238378 | 5.439829 | 5.149477 |
| Hard single | 6.238062 | 5.441169 | 5.153403 |
| Mixture growth | 6.247688 | 5.443138 | 5.143846 |
| Local mixture growth | 6.273964 | 5.437278 | 5.124331 |
| Global change | 6.870438 | 6.557849 | 6.495386 |
| Phase change | 6.722650 | 5.939516 | 5.580154 |
| Suffix change | 6.531327 | 6.157519 | 6.010141 |
| Separate | 6.390379 | 5.452011 | 5.063652 |
| Always merge | 6.390379 | 5.491627 | 5.152083 |
| Validation | 6.390379 | 5.453724 | 5.062672 |
| Distance | 6.390379 | 5.473910 | 5.109040 |
| Merge | 6.390379 | 5.453646 | 5.069306 |
| Shuffle merge | 6.390379 | 5.462476 | 5.088998 |
| Local merge | 6.390379 | 5.455320 | 5.076270 |
| Random pairs | 6.390379 | 5.644196 | 5.339336 |
| No validation | 6.390379 | 5.454222 | 5.071480 |
| No distance | 6.390379 | 5.456037 | 5.066977 |
| Fresh pairs | 6.390379 | 5.450880 | 5.062870 |
| Memoryless age | 6.665299 | 5.931519 | 5.568639 |
| All ages | 7.194649 | 6.372292 | 5.867879 |
| First age | 6.830380 | 5.978997 | 5.570095 |
| Flat hazard | 6.877916 | 6.785120 | 6.743445 |
| Falling | 6.773928 | 6.183930 | 5.751231 |
| Rising | 7.953769 | 8.344676 | 8.379612 |
| Private hazard | 6.705979 | 5.926121 | 5.476272 |
| Duration | 6.702721 | 5.949312 | 5.578236 |
| Shuffle cuts | 6.692517 | 5.945708 | 5.568513 |
| Local duration | 6.654007 | 5.910132 | 5.490256 |
| Scrambled | 6.701718 | 5.942913 | 5.576684 |
| Shared counts | 6.820418 | 6.488504 | 6.378747 |
| Short age | 6.695483 | 5.941598 | 5.579465 |
| Deny | 6.630572 | 5.949188 | 5.637097 |
| Allow | 6.462785 | 5.667054 | 5.415789 |
| Recent | 6.446342 | 5.713760 | 5.401486 |
| Restart | 7.065458 | 6.425834 | 5.976622 |
| No archive | 6.699619 | 5.973161 | 5.637531 |
| Private regime | 6.467844 | 5.633379 | 5.338860 |
| Regime | 6.464931 | 5.672578 | 5.384221 |
| Shuffle reads | 6.533770 | 5.774216 | 5.476272 |
| Local regime | 6.454940 | 5.666167 | 5.384120 |
| Swap identity | 6.486633 | 5.826873 | 5.503843 |
| No fit | 6.466144 | 5.673663 | 5.386940 |
| No lag | 6.467506 | 5.663493 | 5.394380 |
| No size | 6.523075 | 5.789102 | 5.487348 |
| Never commit | 6.945474 | 6.718646 | 6.655698 |
| Delayed commit | 6.490869 | 5.691806 | 5.424995 |
| Positive credit | 6.587118 | 5.799633 | 5.475191 |
| Private commit | 6.518592 | 5.660120 | 5.391353 |
| Consolidate | 6.509606 | 5.704776 | 5.431439 |
| Shuffle credit | 6.522790 | 5.724017 | 5.447224 |
| Local commit | 6.501452 | 5.712608 | 5.451383 |
| No credit | 6.540988 | 5.747848 | 5.460365 |
| No return | 6.510515 | 5.701054 | 5.431642 |
| No size commit | 6.529225 | 5.778324 | 5.495775 |
| Invert credit | 6.532467 | 5.730424 | 5.448865 |
| Duplicate history | 6.462785 | 5.667054 | 5.415789 |
| Always branch | 6.454007 | 5.607075 | 5.348287 |
| Close branch | 6.473090 | 5.691832 | 5.427098 |
| Private branch | 6.445418 | 5.609453 | 5.288394 |
| Branch | 6.451261 | 5.643847 | 5.372662 |
| Shuffle branch | 6.449642 | 5.633760 | 5.369739 |
| Local branch | 6.461179 | 5.651742 | 5.357921 |
| No close | 6.451301 | 5.637852 | 5.370281 |
| No mature | 6.453653 | 5.630132 | 5.381969 |
| Invert close | 6.457752 | 5.646089 | 5.375774 |
| Invert mature | 6.460649 | 5.638304 | 5.369214 |
| Residual base | 6.529863 | 5.836111 | 5.469672 |
| Online matrix | 6.449050 | 5.729111 | 5.330613 |
| Local matrix | 6.269753 | 5.591818 | 5.253568 |
| Retrieval64 | 7.141946 | 6.536246 | 6.053757 |
| Influence | 6.388798 | 5.721729 | 5.365278 |
| Shuffle matrix | 6.480962 | 5.797832 | 5.436341 |
| Diag matrix | 6.440656 | 5.756413 | 5.392911 |
| Nonnegative | 6.389191 | 5.725259 | 5.364988 |
| Transpose matrix | 6.396943 | 5.723318 | 5.367359 |
| Offdiag matrix | 6.462984 | 5.785282 | 5.428291 |
| Erased trace | 6.529863 | 5.836111 | 5.469672 |
| Short trace | 6.485957 | 5.805101 | 5.442521 |
| Flat delta | 5.938871 | 5.692221 | 5.526665 |
| Online delta | 5.734892 | 5.215014 | 4.924176 |
| Local delta | 5.642885 | 5.350363 | 5.122459 |
| Marginal delta | 6.503034 | 6.312859 | 6.212039 |
| Displacement | 5.953540 | 5.743356 | 5.517629 |
| Shuffle delta | 6.494678 | 6.276791 | 6.171006 |
| Unsigned delta | 5.915135 | 5.702195 | 5.473836 |
| High delta | 6.097771 | 5.943254 | 5.741988 |
| Low delta | 6.959356 | 6.904183 | 6.869005 |
| Zero delta | 6.175917 | 6.012966 | 5.815256 |
| Independence | 6.660964 | 6.059057 | 5.914749 |
| Online rank | 6.494667 | 5.819375 | 5.539134 |
| Local rank | 6.330979 | 5.781545 | 5.547504 |
| Fixed rank | 7.675401 | 7.596400 | 7.551864 |
| Copula | 6.654999 | 6.052319 | 5.898256 |
| Shuffle rank | 6.660887 | 6.058706 | 5.911196 |
| Transpose rank | 6.655401 | 6.062982 | 5.900749 |
| High rank | 6.686356 | 6.105454 | 5.947463 |
| Low rank | 6.676633 | 6.077232 | 5.932192 |
| Fixed independence | 8.000000 | 8.000000 | 8.000000 |
| Prefix | 6.523680 | 5.850467 | 5.487379 |
| Online event | 6.420285 | 5.550886 | 5.151911 |
| Local event | 6.225654 | 5.442043 | 5.078390 |
| Recency | 6.570069 | 5.936851 | 5.564981 |
| Novelty | 6.475385 | 5.696463 | 5.323640 |
| Shuffle event | 6.730371 | 5.911061 | 5.503783 |
| Private novelty | 6.521135 | 5.687655 | 5.305916 |
| Private returns | 6.388717 | 5.578653 | 5.190603 |
| Flat event | 6.736165 | 6.097046 | 5.869198 |
| Fair event | 6.579604 | 5.828173 | 5.460370 |
| Direct graph | 6.588839 | 5.716138 | 5.357703 |
| Online graph | 6.368013 | 5.250715 | 4.828940 |
| Local graph | 6.179218 | 5.172769 | 4.772575 |
| Uniform graph | 6.564604 | 5.549821 | 5.190145 |
| Links | 6.304906 | 5.327404 | 4.953037 |
| Rewired | 6.463513 | 5.571613 | 5.277392 |
| No bits | 6.512865 | 5.728234 | 5.393283 |
| No frequency | 6.350528 | 5.409710 | 5.028853 |
| No direct | 6.321525 | 5.373919 | 5.066409 |
| No reverse | 6.307326 | 5.347336 | 4.974337 |
| No peers | 6.306423 | 5.323430 | 4.953217 |
| Shuffle graph | 6.540140 | 5.535033 | 5.155443 |
| Empirical spectrum | 6.869434 | 6.265445 | 6.099761 |
| Online spectrum | 6.277588 | 5.326839 | 4.956653 |
| Local spectrum | 6.204631 | 5.250385 | 4.916209 |
| Neutral spectrum | 6.317264 | 5.423990 | 5.069828 |
| Spectrum | 6.232270 | 5.333568 | 5.022497 |
| Shuffle spectrum | 6.327186 | 5.416460 | 5.060368 |
| No movement | 6.238113 | 5.330616 | 4.999625 |
| No population | 6.258743 | 5.339739 | 5.027550 |
| No long | 6.232833 | 5.337820 | 5.008770 |
| No direct spectrum | 6.249093 | 5.349794 | 5.056905 |
| No bits spectrum | 6.841527 | 6.042742 | 5.748769 |
| Good turing | 6.643036 | 5.960990 | 5.780901 |
| Recency gaps | 8.632923 | 7.448785 | 7.076789 |
| Online gaps | 6.320731 | 5.416529 | 5.122542 |
| Local gaps | 6.268073 | 5.384657 | 5.080101 |
| Neutral gaps | 6.317264 | 5.423990 | 5.069828 |
| Gaps | 6.279690 | 5.446510 | 5.128786 |
| Rotated gaps | 6.289044 | 5.454942 | 5.138954 |
| No relative | 6.335769 | 5.463622 | 5.141729 |
| No spread | 6.255453 | 5.410453 | 5.104478 |
| No age gaps | 6.288806 | 5.383037 | 5.036893 |
| No direct gaps | 6.290437 | 5.496151 | 5.185380 |
| No bits gaps | 6.803327 | 6.231896 | 5.883791 |
| Frequency gaps | 6.946398 | 6.318992 | 6.125981 |
| Uniform analogy | 6.403203 | 5.511873 | 5.174390 |
| Online analogy | 6.282734 | 5.284858 | 4.886020 |
| Local analogy | 6.105708 | 5.169578 | 4.852525 |
| Copy analogy | 6.368195 | 5.444512 | 5.137646 |
| Analogy | 6.329504 | 5.344114 | 4.975876 |
| Displaced analogy | 6.276712 | 5.379352 | 4.996476 |
| No match | 6.339152 | 5.328165 | 4.966871 |
| No votes | 6.306981 | 5.343186 | 4.973810 |
| No support | 6.349648 | 5.346451 | 4.976050 |
| Xor analogy | 6.381857 | 5.458496 | 5.168669 |
| Add analogy | 6.290102 | 5.404017 | 5.026096 |
| Rotated analogy | 6.357057 | 5.364153 | 4.987085 |
| Bits analogy | 6.523680 | 5.850467 | 5.487379 |
| Position partial | 6.625365 | 5.936042 | 5.564511 |
| Online partial | 6.425136 | 5.463063 | 5.072213 |
| Local partial | 6.395941 | 5.498226 | 5.120857 |
| Half partial | 6.425505 | 5.579771 | 5.218083 |
| Partial | 6.456329 | 5.562050 | 5.161867 |
| Displaced partial | 6.922462 | 6.315975 | 6.083475 |
| No depth partial | 6.459755 | 5.550458 | 5.148724 |
| No count partial | 6.457605 | 5.602364 | 5.223461 |
| No disagreement | 6.447906 | 5.600955 | 5.183915 |
| Short partial | 6.465684 | 5.548623 | 5.162745 |
| Exact partial | 6.487537 | 5.587798 | 5.172394 |
| Raw partial | 6.578694 | 5.755919 | 5.506896 |
| Long partial | 6.526166 | 5.602027 | 5.265320 |
| Isotropic ridge | 6.292583 | 5.498127 | 5.138379 |
| Online ridge | 6.264716 | 5.378189 | 5.037186 |
| Local ridge | 6.127947 | 5.392577 | 5.105326 |
| Uniform ridge | 6.244839 | 5.362605 | 5.024835 |
| Ridge | 6.164113 | 5.403539 | 5.093121 |
| Displaced ridge | 6.299429 | 5.588721 | 5.319015 |
| Diagonal ridge | 6.462678 | 5.645141 | 5.255444 |
| No prefix ridge | 6.660730 | 5.981204 | 5.609847 |
| No past ridge | 6.317516 | 5.682183 | 5.471709 |
| No products ridge | 6.120326 | 5.411364 | 5.131746 |
| Shared ridge | 6.097519 | 5.357737 | 5.039617 |
| No second ridge | 6.106290 | 5.397185 | 5.096550 |
| No shrinkage ridge | 6.299254 | 5.518391 | 5.184907 |
| Raw feature | 6.279721 | 5.666707 | 5.345410 |
| Random feature | 6.564628 | 5.800577 | 5.358534 |
| Local feature | 6.535906 | 5.739035 | 5.289268 |
| Replay feature | 6.564628 | 5.710586 | 5.261197 |
| Feature | 6.657660 | 5.833898 | 5.371406 |
| Displaced feature | 6.628750 | 5.819042 | 5.347793 |
| Detached feature | 6.671542 | 5.837730 | 5.381973 |
| No prefix feature | 6.822265 | 6.096932 | 5.647340 |
| No past feature | 6.882538 | 6.029012 | 5.550176 |
| Linear feature | 6.523914 | 5.765272 | 5.328284 |
| No update feature | 8.000000 | 8.000000 | 8.000000 |
| Permuted feature | 6.750728 | 5.959022 | 5.495555 |
| Online feature | 6.564628 | 5.749562 | 5.314603 |
| Local step | 6.455258 | 5.668357 | 5.275259 |
| Replay step | 6.564628 | 5.832526 | 5.409464 |
| Online step | 6.564628 | 5.779636 | 5.357699 |
| Step | 6.484352 | 5.758163 | 5.345606 |
| Scrambled step | 6.485783 | 5.745978 | 5.325959 |
| Mean step | 6.633938 | 5.858454 | 5.398285 |
| Memoryless step | 6.491196 | 5.782656 | 5.361779 |
| Plain step | 6.629881 | 5.856929 | 5.393838 |
| Truncated step | 6.522711 | 5.784932 | 5.361904 |
| Erase step | 6.496597 | 5.782432 | 5.358302 |
| No momentum step | 6.492482 | 5.751275 | 5.330457 |
| No surprise step | 6.485314 | 5.786209 | 5.371920 |
| Fixed step | 6.564628 | 5.800577 | 5.358534 |
| Native | 6.568458 | 5.885084 | 5.503344 |
| Previous | 5.460312 | 4.854841 | 4.510552 |
| Base | 5.460312 | 4.854841 | 4.510552 |
| Full | 5.460312 | 4.854841 | 4.510552 |
| Null | 5.460312 | 4.854841 | 4.510552 |
| Restricted base | 5.460312 | 4.854841 | 4.510552 |
| Restricted full | 5.460312 | 4.854841 | 4.510552 |
| Restricted null | 5.460312 | 4.854841 | 4.510552 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Full vs Null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Null vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted full vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted full vs Restricted null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Restricted null vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Previous vs Native | +2.98783672306 | [+2.89807891019, +3.07728644010] | [+2.89529969523, +3.08006565506] | [+2.43348735241, +3.37707805883] | 16 | 144 |
| Full vs Pool | +3.59141250077 | [+3.53263950573, +3.64995400817] | [+3.52455582322, +3.65803769068] | [+3.05531567187, +4.05294506010] | 16 | 144 |
| Full vs Delayed | +2.98414898910 | [+2.89672607894, +3.07127145010] | [+2.89689752540, +3.07110000364] | [+2.42936051434, +3.37400281687] | 16 | 144 |
| Step vs Base | -2.51311964911 | [-2.52748867387, -2.49874990305] | [-2.53638763650, -2.48985094043] | [-2.70754374689, -2.04971714822] | 0 | 144 |
| Online step vs Replay step | +0.15578868571 | [+0.15569537230, +0.15588236974] | [+0.15568402295, +0.15589371910] | [+0.11749401925, +0.20523927717] | 16 | 144 |
| Local step vs Fixed step | +0.25061661829 | [+0.25046650540, +0.25076732741] | [+0.25044824774, +0.25078558507] | [+0.18444282323, +0.28149783192] | 16 | 144 |
| Mean step vs Fixed step | -0.11963314572 | [-0.13753286207, -0.10173066101] | [-0.14870286605, -0.09056065704] | [-0.13377102969, -0.09768959717] | 0 | 144 |
| Memoryless step vs Fixed step | -0.00976552912 | [-0.01462361514, -0.00491385991] | [-0.01765300727, -0.00188446778] | [-0.05580951767, +0.06306436081] | 2 | 144 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Base vs Native | +2.98783672306 | [+2.89807891019, +3.07728644010] | [+2.89529969523, +3.08006565506] | [+2.43348735241, +3.37707805883] | 16 | 144 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Full vs Native | +2.98783672306 | [+2.89807891019, +3.07728644010] | [+2.89529969523, +3.08006565506] | [+2.43348735241, +3.37707805883] | 16 | 144 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 | 0 |
| Null vs Native | +2.98783672306 | [+2.89807891019, +3.07728644010] | [+2.89529969523, +3.08006565506] | [+2.43348735241, +3.37707805883] | 16 | 144 |
| Step vs Previous | -2.51311964911 | [-2.52748867387, -2.49874990305] | [-2.53638763650, -2.48985094043] | [-2.70754374689, -2.04971714822] | 0 | 144 |
| Step vs Native | +0.47471707395 | [+0.38213768902, +0.56698908435] | [+0.37685849944, +0.57226827393] | [+0.38377020418, +0.66953431194] | 16 | 144 |
| Step vs Pool | +1.07829285166 | [+1.01868203133, +1.13767290565] | [+1.01130849811, +1.14504643887] | [+0.95255534842, +1.34540131321] | 16 | 144 |
| Step vs Delayed | +0.47102933999 | [+0.38058573653, +0.56117321558] | [+0.37784258388, +0.56391636824] | [+0.37964336612, +0.66645906997] | 16 | 144 |
| Step vs Transfer | +1.31302040847 | [+1.23264133079, +1.39311935671] | [+1.22770700187, +1.39805368563] | [+1.20032750031, +1.61235030531] | 16 | 144 |
| Step vs Cold | +2.98302648409 | [+2.82884915063, +3.13723140914] | [+2.86001660574, +3.10606395403] | [+2.57862441679, +3.48664834721] | 16 | 144 |
| Step vs Fresh0 | +1.99750179073 | [+1.88978566260, +2.10511406713] | [+1.91207094490, +2.08282878482] | [+1.82470859807, +2.37941268859] | 16 | 144 |
| Step vs Fresh14 | +1.39315411285 | [+1.29629115058, +1.48990238256] | [+1.31741249076, +1.46878104238] | [+1.23110947379, +1.69867191588] | 16 | 144 |
| Step vs Neutral | +7.98847104208 | [+7.97485374562, +8.00211191761] | [+7.96707697950, +8.00988868373] | [+7.35238629321, +9.16493368956] | 16 | 144 |
| Step vs Top4 | +1.74132223261 | [+1.72886771221, +1.75378546976] | [+1.72113057197, +1.76152261001] | [+1.64081789223, +2.00468082987] | 16 | 144 |
| Step vs Phase | +3.11229700456 | [+3.09967305579, +3.12493293171] | [+3.09190944856, +3.13269653894] | [+2.20316467833, +3.62581343773] | 16 | 144 |
| Step vs Shared | +1.55580049067 | [+1.54336489691, +1.56824435981] | [+1.53563224519, +1.57597701153] | [+1.26433468577, +1.89223997757] | 16 | 144 |
| Step vs Split | +0.39729329930 | [+0.38495382609, +0.40963829175] | [+0.37725430019, +0.41733781765] | [+0.00787048324, +0.54104752131] | 16 | 144 |
| Step vs Xor | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 | 144 |
| Step vs Sub | +0.87545260037 | [+0.86307809401, +0.88783376352] | [+0.85536382009, +0.89554803745] | [+0.17453986046, +1.22146846934] | 16 | 144 |
| Step vs Add | +2.94426016059 | [+2.93165974094, +2.95687215886] | [+2.92389875955, +2.96463314025] | [+2.28084567109, +3.41982864988] | 16 | 144 |
| Step vs Memory0 | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 | 144 |
| Step vs Memory1 | +2.72492649984 | [+2.71235564267, +2.73750841382] | [+2.70459834317, +2.74526571333] | [+2.05689769592, +3.17227951905] | 16 | 144 |
| Step vs Memory2 | +0.16287671694 | [+0.15055201555, +0.17520637986] | [+0.14286027938, +0.18289811603] | [-0.26374957267, +0.44088134878] | 16 | 144 |
| Step vs Memory3 | +3.06159848761 | [+3.04898171800, +3.07422711498] | [+3.04121888534, +3.08198994764] | [+2.41048373471, +3.55143920159] | 16 | 144 |
| Step vs Memory4 | +0.31386476080 | [+0.30153072665, +0.32620411570] | [+0.29383393073, +0.33390091162] | [-0.13388130603, +0.58884877759] | 16 | 144 |
| Step vs Memory5 | +3.07565117739 | [+3.06303242478, +3.08828182120] | [+3.05526937590, +3.09604487008] | [+2.42683278519, +3.56830731035] | 16 | 144 |
| Step vs Memory6 | -0.79602646717 | [-0.80830734113, -0.78374291295] | [-0.81596334379, -0.77608691030] | [-1.45927791941, -0.34954418246] | 0 | 144 |
| Step vs Memory7 | +3.12376397729 | [+3.11113839514, +3.13640156509] | [+3.10337461484, +3.14416534540] | [+2.49392086765, +3.62290227760] | 16 | 144 |
| Step vs Memory8 | +3.12376397729 | [+3.11113839514, +3.13640156509] | [+3.10337461484, +3.14416534540] | [+2.49392086765, +3.62290227760] | 16 | 144 |
| Step vs Memory9 | -0.79602646717 | [-0.80830734113, -0.78374291295] | [-0.81596334379, -0.77608691030] | [-1.45927791941, -0.34954418246] | 0 | 144 |
| Step vs Memory10 | +3.07565117739 | [+3.06303242478, +3.08828182120] | [+3.05526937590, +3.09604487008] | [+2.42683278519, +3.56830731035] | 16 | 144 |
| Step vs Memory11 | +0.31386476080 | [+0.30153072665, +0.32620411570] | [+0.29383393073, +0.33390091162] | [-0.13388130603, +0.58884877759] | 16 | 144 |
| Step vs Memory12 | +3.06159848761 | [+3.04898171800, +3.07422711498] | [+3.04121888534, +3.08198994764] | [+2.41048373471, +3.55143920159] | 16 | 144 |
| Step vs Memory13 | +0.16287671694 | [+0.15055201555, +0.17520637986] | [+0.14286027938, +0.18289811603] | [-0.26374957267, +0.44088134878] | 16 | 144 |
| Step vs Memory14 | +2.72492649984 | [+2.71235564267, +2.73750841382] | [+2.70459834317, +2.74526571333] | [+2.05689769592, +3.17227951905] | 16 | 144 |
| Step vs Memory15 | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 | 144 |
| Step vs Small private | -1.01521792823 | [-1.02749254981, -1.00294114786] | [-1.03513950812, -0.99529418955] | [-1.44234820679, -0.60044789359] | 0 | 144 |
| Step vs Small | -1.03336006215 | [-1.04657556304, -1.02013955685] | [-1.05481098090, -1.01190413899] | [-1.46226704989, -0.61716506913] | 0 | 144 |
| Step vs Uniform | +0.66173784185 | [+0.64937980438, +0.67410202767] | [+0.64167193356, +0.68180989850] | [+0.37104416533, +0.94470680608] | 16 | 144 |
| Step vs Private | -1.10333645812 | [-1.11560896254, -1.09106200454] | [-1.12325219298, -1.08341877410] | [-1.54193137392, -0.70357751384] | 0 | 144 |
| Step vs Adapt | -1.11932466312 | [-1.13800321230, -1.10064217217] | [-1.14964932927, -1.08899605520] | [-1.56011349287, -0.71546161797] | 0 | 144 |
| Step vs Marginal | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 | 144 |
| Step vs Winner | -0.56932033791 | [-0.58160915635, -0.55702829987] | [-0.58927417019, -0.54936328603] | [-0.97353804837, -0.11829542356] | 0 | 144 |
| Step vs Runner | -0.16410627054 | [-0.17641302245, -0.15179533500] | [-0.18409327374, -0.14411508371] | [-0.52217946897, +0.10720790663] | 0 | 144 |
| Step vs Nearest | -1.01519247442 | [-1.02746709665, -1.00291569334] | [-1.03511405603, -0.99526873396] | [-1.46051070200, -0.60865603299] | 0 | 144 |
| Step vs Half | -0.46316332011 | [-0.47545637435, -0.45086679371] | [-0.48312548777, -0.44319768029] | [-0.77016310184, -0.15580416084] | 0 | 144 |
| Step vs Matching | +0.73343237462 | [+0.72106895813, +0.74580211004] | [+0.71335890539, +0.75351216278] | [+0.35692000817, +0.93572098786] | 16 | 144 |
| Step vs Positive | -0.50185556012 | [-0.51414703242, -0.48956070771] | [-0.52181466049, -0.48189307964] | [-0.89919966597, -0.05112855449] | 0 | 144 |
| Step vs Online | -0.84928226720 | [-0.86156149277, -0.83700048807] | [-0.86921532797, -0.82934665287] | [-1.19093243365, -0.48255950752] | 0 | 144 |
| Step vs Graph | -0.75798540057 | [-0.78885732616, -0.72708957609] | [-0.80812556220, -0.70782134005] | [-1.12471607803, -0.41582966739] | 0 | 144 |
| Step vs Static | -0.34738495524 | [-0.35968300366, -0.33508315922] | [-0.36735650101, -0.32740966187] | [-0.65228045488, -0.05665096019] | 0 | 144 |
| Step vs Refit | -0.53915378154 | [-0.55144377023, -0.52686050147] | [-0.55910995683, -0.51919431487] | [-0.84135436603, -0.25922895904] | 0 | 144 |
| Step vs Arrival | +4.47396969360 | [+4.46112747112, +4.48682713395] | [+4.45334855568, +4.49460604940] | [+3.60024492329, +5.15893653745] | 16 | 144 |
| Step vs Reverse | -0.30823538293 | [-0.32053520841, -0.29593171671] | [-0.32821016758, -0.28825675754] | [-1.10007977266, +0.06070778903] | 0 | 144 |
| Step vs Random | +4.02904797246 | [+4.01628240390, +4.04182770040] | [+4.00850735568, +4.04960274862] | [+3.41847728595, +4.66113740555] | 16 | 144 |
| Step vs Independent | -0.20838138566 | [-0.22236213948, -0.19438847057] | [-0.23108930957, -0.18566130048] | [-0.49549457112, +0.08498088817] | 0 | 144 |
| Step vs Span | -0.35285169858 | [-0.36632230801, -0.33937067380] | [-0.37472967917, -0.33096330264] | [-0.63970579077, -0.07429122488] | 0 | 144 |
| Step vs None | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 | 144 |
| Step vs One | -0.57627053465 | [-0.58855908723, -0.56397877900] | [-0.59622383001, -0.55631403623] | [-0.96116922570, -0.24044528517] | 0 | 144 |
| Step vs Immediate | -0.52676495309 | [-0.53905543007, -0.51447115526] | [-0.54672209651, -0.50680448882] | [-0.91448029311, -0.19213496681] | 0 | 144 |
| Step vs Threshold | -0.66781487627 | [-0.68010005873, -0.65552670853] | [-0.68776120047, -0.64786556680] | [-1.07104171908, -0.29611358065] | 0 | 144 |
| Step vs Growth | -0.58873055597 | [-0.60673852694, -0.57073657336] | [-0.61796792715, -0.55950717315] | [-0.97730479054, -0.24468763616] | 0 | 144 |
| Step vs Shuffle growth | -0.58156460481 | [-0.59794625226, -0.56519188235] | [-0.60738599262, -0.55575214199] | [-0.96861228092, -0.24151907630] | 0 | 144 |
| Step vs Local growth | -0.63342735975 | [-0.64571377946, -0.62113787294] | [-0.65337628055, -0.61347537185] | [-1.02547218751, -0.25763149006] | 0 | 144 |
| Step vs Random mask | -0.56547532853 | [-0.57906402421, -0.55187523446] | [-0.58754315614, -0.54339610253] | [-0.95116918225, -0.23162768461] | 0 | 144 |
| Step vs Exclusive | -0.59025749750 | [-0.60877938551, -0.57175041829] | [-0.62032927977, -0.56020052403] | [-0.97809177489, -0.24620707471] | 0 | 144 |
| Step vs Hard single | -0.57844263030 | [-0.59322091714, -0.56366452947] | [-0.60243878831, -0.55444665830] | [-0.96377960071, -0.23989048250] | 0 | 144 |
| Step vs Mixture growth | -0.60720228951 | [-0.63400366940, -0.58037982358] | [-0.65073195762, -0.56365153536] | [-1.00032889128, -0.26069054030] | 0 | 144 |
| Step vs Local mixture growth | -0.66593292711 | [-0.67821817639, -0.65364468807] | [-0.68587939272, -0.64598347174] | [-1.06892538326, -0.29400754493] | 0 | 144 |
| Step vs Global change | +3.46029422739 | [+3.44761914146, +3.47298211962] | [+3.43985062476, +3.48075063631] | [+3.16690554838, +4.01901739547] | 16 | 144 |
| Step vs Phase change | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 | 144 |
| Step vs Suffix change | +1.99993516133 | [+1.98745264995, +2.01242700472] | [+1.97970962071, +2.02017003396] | [+1.66063651139, +2.34915959691] | 16 | 144 |
| Step vs Separate | -0.84854796084 | [-0.86082720857, -0.83626615779] | [-0.86848107379, -0.82861229258] | [-1.28246765233, -0.44727998803] | 0 | 144 |
| Step vs Always merge | -0.58241536395 | [-0.59470368265, -0.57012385679] | [-0.60236818549, -0.56245935395] | [-1.10554605964, -0.19971745427] | 0 | 144 |
| Step vs Validation | -0.85149756343 | [-0.86377672223, -0.83921585635] | [-0.87143046686, -0.83156211172] | [-1.28669273761, -0.44692709318] | 0 | 144 |
| Step vs Distance | -0.71195212856 | [-0.72423577358, -0.69966560326] | [-0.73189515878, -0.69200621806] | [-1.24407558663, -0.31743575325] | 0 | 144 |
| Step vs Merge | -0.83153389220 | [-0.85065656911, -0.81243402127] | [-0.86257638288, -0.80051420750] | [-1.27245999475, -0.43164598722] | 0 | 144 |
| Step vs Shuffle merge | -0.77227015554 | [-0.80348258452, -0.74109268465] | [-0.81882019719, -0.72575507199] | [-1.23963972884, -0.37620559780] | 0 | 144 |
| Step vs Local merge | -0.81057623626 | [-0.82285665164, -0.79829317525] | [-0.83051206405, -0.79063776284] | [-1.30077006545, -0.40113320114] | 0 | 144 |
| Step vs Random pairs | -0.01887119473 | [-0.21619444224, +0.17806565917] | [-0.33920178758, +0.30107300451] | [-0.42433407190, +0.31577759853] | 8 | 144 |
| Step vs No validation | -0.82499173422 | [-0.84564854422, -0.80435912374] | [-0.85852568833, -0.79148197964] | [-1.26482281909, -0.42586936979] | 0 | 144 |
| Step vs No distance | -0.83854127906 | [-0.85683761721, -0.82028174866] | [-0.86823679362, -0.80888257225] | [-1.28127151082, -0.43542913902] | 0 | 144 |
| Step vs Fresh pairs | -0.85090431735 | [-0.86318349402, -0.83862259098] | [-0.87083726290, -0.83096882210] | [-1.28057670561, -0.44718562937] | 0 | 144 |
| Step vs Memoryless age | +0.67122238947 | [+0.65886364886, +0.68358730100] | [+0.65115548743, +0.69129546244] | [+0.38678713645, +0.89546555593] | 16 | 144 |
| Step vs All ages | +1.57179514603 | [+1.55935795861, +1.58424064688] | [+1.55162491117, +1.59197369432] | [+1.20656128065, +1.82322452849] | 16 | 144 |
| Step vs First age | +0.67560545576 | [+0.66324638935, +0.68797070353] | [+0.65553809381, +0.69567899907] | [+0.33822752283, +0.85712741772] | 16 | 144 |
| Step vs Flat hazard | +4.20683463075 | [+4.19403904424, +4.21964479961] | [+4.18626232281, +4.22742152103] | [+3.99232044724, +4.41194244980] | 16 | 144 |
| Step vs Falling | +1.22073732083 | [+1.20833345248, +1.23314866744] | [+1.20060947247, +1.24087264745] | [+0.96657798437, +1.38112421013] | 16 | 144 |
| Step vs Rising | +9.13092330941 | [+9.11699458748, +9.14487832837] | [+9.10922842257, +9.15264449328] | [+8.45497096149, +10.03185909967] | 16 | 144 |
| Step vs Private hazard | +0.39324083208 | [+0.38090162770, +0.40558554605] | [+0.37320223333, +0.41328494043] | [+0.10702090170, +0.56628908957] | 16 | 144 |
| Step vs Duration | +0.70010474012 | [+0.67375701990, +0.72644877003] | [+0.65732011380, +0.74288567613] | [+0.39883922592, +0.91464203655] | 16 | 144 |
| Step vs Shuffle cuts | +0.67084256164 | [+0.65275247898, +0.68890249624] | [+0.64484833676, +0.69680663846] | [+0.38076345351, +0.88469480845] | 16 | 144 |
| Step vs Local duration | +0.43532788562 | [+0.42298586620, +0.44767551476] | [+0.41528511122, +0.45537626974] | [+0.12182631583, +0.62883442072] | 16 | 144 |
| Step vs Scrambled | +0.69543482207 | [+0.66502000328, +0.72585088262] | [+0.64604352097, +0.74482736494] | [+0.40038269972, +0.91422180011] | 16 | 144 |
| Step vs Shared counts | +3.10926680677 | [+2.80653767479, +3.41195242992] | [+2.61765571015, +3.60083439456] | [+2.82969594236, +3.62379081155] | 16 | 144 |
| Step vs Short age | +0.70380406925 | [+0.67510655863, +0.73250143225] | [+0.65720211237, +0.75040587851] | [+0.40274934265, +0.92146949269] | 16 | 144 |
| Step vs Deny | +0.87725011036 | [+0.86487545995, +0.88963142185] | [+0.85716113345, +0.89734574834] | [+0.57640980826, +1.15109334814] | 16 | 144 |
| Step vs Allow | +0.21121718305 | [+0.19888956535, +0.22354987729] | [+0.19119619254, +0.23124325010] | [-0.08706340975, +0.49887306335] | 16 | 144 |
| Step vs Recent | +0.16816989877 | [+0.15584488135, +0.18049989033] | [+0.14815296521, +0.18819180647] | [-0.13727107583, +0.43606238560] | 16 | 144 |
| Step vs Restart | +1.89905878761 | [+1.88658741665, +1.91153925059] | [+1.87884663383, +1.91928003342] | [+1.58104493119, +2.23008155377] | 16 | 144 |
| Step vs No archive | +0.87855554797 | [+0.86618079288, +0.89093696724] | [+0.85846642822, +0.89865133190] | [+0.75776880776, +1.07741803022] | 16 | 144 |
| Step vs Private regime | -0.02030376036 | [-0.03261802439, -0.00798497060] | [-0.04030341560, -0.00029957939] | [-0.33192098464, +0.23680726701] | 2 | 144 |
| Step vs Regime | +0.11621069972 | [+0.07956233422, +0.15286002119] | [+0.05669381812, +0.17572853729] | [-0.20506052629, +0.36169255417] | 16 | 144 |
| Step vs Shuffle reads | +0.39324119215 | [+0.27230975840, +0.51397037872] | [+0.29114599296, +0.49513414416] | [+0.10457361824, +0.58935661875] | 16 | 144 |
| Step vs Local regime | +0.11590782498 | [+0.10358589243, +0.12823460734] | [+0.09589576157, +0.13592473820] | [-0.18899632544, +0.31530282885] | 16 | 144 |
| Step vs Swap identity | +0.47621633432 | [+0.39603763108, +0.55627024334] | [+0.34604606657, +0.60626180784] | [+0.19115190924, +0.71670049328] | 16 | 144 |
| Step vs No fit | +0.12439332727 | [+0.08042138797, +0.16835016793] | [+0.05298803290, +0.19578352300] | [-0.19696016823, +0.36375862199] | 16 | 144 |
| Step vs No lag | +0.14678427767 | [+0.10013395199, +0.19349122228] | [+0.07100697107, +0.22261820320] | [-0.16013976088, +0.42688310646] | 16 | 144 |
| Step vs No size | +0.42657511009 | [+0.31520649473, +0.53788851935] | [+0.24573091542, +0.60736409866] | [+0.12039933284, +0.64924679816] | 16 | 144 |
| Step vs Never commit | +3.94275692952 | [+3.93000563471, +3.95552217843] | [+3.92223146098, +3.96329635216] | [+3.61863629227, +4.60555307530] | 16 | 144 |
| Step vs Delayed commit | +0.23892268039 | [+0.22659336082, +0.25125714242] | [+0.21889905709, +0.25895144614] | [-0.06417294246, +0.50571862679] | 16 | 144 |
| Step vs Positive credit | +0.38998834190 | [+0.37764935295, +0.40233283271] | [+0.36995006421, +0.41003212144] | [+0.08934313056, +0.62275046032] | 16 | 144 |
| Step vs Private commit | +0.13767622636 | [+0.12535301849, +0.15000433582] | [+0.11766214177, +0.15769521253] | [-0.17020798097, +0.38124723121] | 16 | 144 |
| Step vs Consolidate | +0.25831675825 | [+0.24090952936, +0.27573109995] | [+0.23004598905, +0.28659464025] | [-0.04251208769, +0.52403170823] | 16 | 144 |
| Step vs Shuffle credit | +0.30582255539 | [+0.26673449873, +0.34491294452] | [+0.25217579806, +0.35947164520] | [+0.01116577488, +0.56676881080] | 16 | 144 |
| Step vs Local commit | +0.31833808032 | [+0.30600375962, +0.33067773240] | [+0.29830681614, +0.33837467588] | [-0.21975163938, +0.59459013956] | 16 | 144 |
| Step vs No credit | +0.34536783293 | [+0.27682770281, +0.41390189879] | [+0.23406160300, +0.45666799860] | [+0.05699510545, +0.56449617437] | 16 | 144 |
| Step vs No return | +0.25892785893 | [+0.24242231614, +0.27544643216] | [+0.23211964966, +0.28574909863] | [-0.04165318754, +0.52810585260] | 16 | 144 |
| Step vs No size commit | +0.45193668469 | [+0.24507129771, +0.65891762561] | [+0.11595365410, +0.78803526922] | [+0.17373074385, +0.72628725872] | 16 | 144 |
| Step vs Invert credit | +0.31075941313 | [+0.27028309127, +0.35122791628] | [+0.24502916993, +0.37648183762] | [+0.01722604461, +0.55325659407] | 16 | 144 |
| Step vs Duplicate history | +0.21121718305 | [+0.19888956535, +0.22354987729] | [+0.19119619254, +0.23124325010] | [-0.08706340975, +0.49887306335] | 16 | 144 |
| Step vs Always branch | +0.00806831625 | [-0.00424750076, +0.02038872650] | [-0.01193388955, +0.02807511529] | [-0.32347385305, +0.28430624699] | 10 | 144 |
| Step vs Close branch | +0.24524985113 | [+0.23292013978, +0.25758471998] | [+0.22522562419, +0.26527923558] | [-0.06024527715, +0.54121815910] | 16 | 144 |
| Step vs Private branch | -0.17218233738 | [-0.18448868521, -0.15987182514] | [-0.19216864369, -0.15219186666] | [-0.45486241963, +0.07925468927] | 0 | 144 |
| Step vs Branch | +0.08142559482 | [+0.03680721596, +0.12604984792] | [+0.00896398307, +0.15389308082] | [-0.21864825316, +0.36093866836] | 14 | 144 |
| Step vs Shuffle branch | +0.07262752563 | [+0.03167514373, +0.11356299321] | [+0.00990061949, +0.13533751745] | [-0.21248750484, +0.35038037842] | 12 | 144 |
| Step vs Local branch | +0.03706060806 | [+0.02474318002, +0.04938269833] | [+0.01705577746, +0.05707010088] | [-0.26064381310, +0.31675069523] | 16 | 144 |
| Step vs No close | +0.07425913884 | [+0.02363806680, +0.12489564311] | [-0.00795379643, +0.15648750635] | [-0.24606687951, +0.35230556689] | 10 | 144 |
| Step vs No mature | +0.10943397775 | [+0.05920562418, +0.15967413676] | [+0.02785996802, +0.19101979291] | [-0.19095474560, +0.39102326786] | 14 | 144 |
| Step vs Invert close | +0.09078921114 | [+0.06089954690, +0.12067454089] | [+0.04225009486, +0.13932399293] | [-0.21091532281, +0.37183405681] | 14 | 144 |
| Step vs Invert mature | +0.07104849838 | [+0.00797018595, +0.13411858521] | [-0.03138750162, +0.17347627279] | [-0.22712738723, +0.34874265280] | 10 | 144 |
| Step vs Residual base | +0.37337937938 | [+0.36104148573, +0.38572273536] | [+0.35334273757, +0.39342148352] | [-0.01979148097, +0.56778953516] | 16 | 144 |
| Step vs Online matrix | -0.04512172960 | [-0.05743465431, -0.03280433819] | [-0.06511916845, -0.02511982405] | [-0.30440228985, +0.09354501606] | 0 | 144 |
| Step vs Local matrix | -0.27699294746 | [-0.28929422308, -0.26468775676] | [-0.29697034136, -0.25701163849] | [-0.52017309258, -0.17081740885] | 0 | 144 |
| Step vs Retrieval64 | +2.13119887924 | [+2.11870144780, +2.14370595498] | [+2.11095559189, +2.15145181088] | [+1.96093297595, +2.34148784250] | 16 | 144 |
| Step vs Influence | +0.05920329209 | [+0.02232067690, +0.09611452049] | [-0.00070266863, +0.11913786602] | [-0.26024579821, +0.19759136982] | 14 | 144 |
| Step vs Shuffle matrix | +0.27306777271 | [+0.24960324645, +0.29656642734] | [+0.24156200727, +0.30460766652] | [-0.05941037536, +0.44091725506] | 16 | 144 |
| Step vs Diag matrix | +0.14236334630 | [+0.12043785295, +0.16428950317] | [+0.10675645704, +0.17797089909] | [-0.18963640999, +0.30448796594] | 16 | 144 |
| Step vs Nonnegative | +0.05832829180 | [+0.03104003713, +0.08563761787] | [+0.01400584570, +0.10267180931] | [-0.24785447158, +0.20247255459] | 16 | 144 |
| Step vs Transpose matrix | +0.06546400472 | [+0.02867316655, +0.10227899555] | [+0.00570848368, +0.12524367841] | [-0.24534966709, +0.20913042648] | 16 | 144 |
| Step vs Offdiag matrix | +0.24884309085 | [+0.21815254451, +0.27957348687] | [+0.19898975139, +0.29873628000] | [-0.12237017390, +0.41396816349] | 16 | 144 |
| Step vs Erased trace | +0.37337937938 | [+0.36104148573, +0.38572273536] | [+0.35334273757, +0.39342148352] | [-0.01979148097, +0.56778953516] | 16 | 144 |
| Step vs Short trace | +0.29166844454 | [+0.27761426832, +0.30573832470] | [+0.26884060392, +0.31451198910] | [-0.09246909263, +0.47552672199] | 16 | 144 |
| Step vs Flat delta | +0.54490160367 | [+0.53255201610, +0.55725706164] | [+0.52484777451, +0.56496130324] | [-0.03453601325, +0.84017691738] | 16 | 144 |
| Step vs Online delta | -1.26830498316 | [-1.28057413576, -1.25603427388] | [-1.28821024567, -1.24839816397] | [-1.77014134901, -0.77489856808] | 0 | 144 |
| Step vs Local delta | -0.67156703163 | [-0.68385208117, -0.65927900573] | [-0.69151307410, -0.65161801280] | [-1.48614252390, +0.01111194943] | 0 | 144 |
| Step vs Marginal delta | +2.60755284576 | [+2.49087869877, +2.72425562900] | [+2.41807507489, +2.79705925288] | [+2.31579511206, +3.04617999666] | 16 | 144 |
| Step vs Displacement | +0.51770680616 | [+0.45882221254, +0.57656710064] | [+0.42208706825, +0.61330224494] | [-0.04584855629, +0.79479843917] | 16 | 144 |
| Step vs Shuffle delta | +2.48406422215 | [+2.18706766064, +2.78140774211] | [+2.11123821959, +2.85723718316] | [+1.93539616896, +2.88965845271] | 16 | 144 |
| Step vs Unsigned delta | +0.38591210567 | [+0.33509434470, +0.43673937448] | [+0.30338209320, +0.46845162598] | [-0.16472972430, +0.65561943507] | 16 | 144 |
| Step vs High delta | +1.19292149955 | [+1.12330933455, +1.26245831435] | [+1.07989858766, +1.30586906124] | [+0.41857780545, +1.55228278602] | 16 | 144 |
| Step vs Low delta | +4.58471129066 | [+4.53324595973, +4.63618641379] | [+4.50119206747, +4.66824030604] | [+3.88094116256, +5.28591120799] | 16 | 144 |
| Step vs Zero delta | +1.41342253265 | [+1.23144003384, +1.59558280339] | [+1.11783086943, +1.70919196779] | [+0.75510054358, +1.80802733429] | 16 | 144 |
| Step vs Independence | +1.71285173013 | [+1.70040017699, +1.72531193230] | [+1.69266371117, +1.73304839811] | [+1.31109681129, +2.19795007146] | 16 | 144 |
| Step vs Online rank | +0.58242690273 | [+0.57007464397, +0.59478512117] | [+0.56236922680, +0.60249053834] | [+0.14135524564, +0.93521212801] | 16 | 144 |
| Step vs Local rank | +0.60761503576 | [+0.59526096132, +0.61997512980] | [+0.58755476035, +0.62768133077] | [+0.17302562137, +0.94528766390] | 16 | 144 |
| Step vs Fixed rank | +6.63979383344 | [+6.55995025635, +6.71965333498] | [+6.51020654740, +6.76939704393] | [+5.91651730774, +7.63616735502] | 16 | 144 |
| Step vs Copula | +1.66321286099 | [+1.63483976805, +1.69157759516] | [+1.61715229993, +1.70926506328] | [+1.26417507511, +2.13029839473] | 16 | 144 |
| Step vs Shuffle rank | +1.70215641461 | [+1.67782317385, +1.72648309976] | [+1.68011347849, +1.72419279511] | [+1.31126030116, +2.17930104362] | 16 | 144 |
| Step vs Transpose rank | +1.67071792054 | [+1.64358984387, +1.69785073408] | [+1.62667600132, +1.71476457663] | [+1.27292418156, +2.13674166186] | 16 | 144 |
| Step vs High rank | +1.81130515139 | [+1.79684041053, +1.82576472002] | [+1.78785001776, +1.83475511278] | [+1.36848164848, +2.29758043161] | 16 | 144 |
| Step vs Low rank | +1.76534541652 | [+1.74656530692, +1.78413280101] | [+1.73486993519, +1.79582817275] | [+1.37374090697, +2.23281470519] | 16 | 144 |
| Step vs Fixed independence | +7.98847104208 | [+7.97485374562, +8.00211191761] | [+7.96707697950, +8.00988868373] | [+7.35238629321, +9.16493368956] | 16 | 144 |
| Step vs Prefix | +0.42666944006 | [+0.41432800393, +0.43901646530] | [+0.40662752790, +0.44671694133] | [+0.19554160606, +0.66272811417] | 16 | 144 |
| Step vs Online event | -0.58293216936 | [-0.59522046844, -0.57064068305] | [-0.60288495109, -0.56297620040] | [-0.80520285352, -0.47032769751] | 0 | 144 |
| Step vs Local event | -0.80419502979 | [-0.81647564552, -0.79191175322] | [-0.82413131698, -0.78425608177] | [-0.95863585151, -0.65140738042] | 0 | 144 |
| Step vs Recency | +0.66021292149 | [+0.64785499684, +0.67257699088] | [+0.64014717279, +0.68028481492] | [+0.51193988066, +0.79083299173] | 16 | 144 |
| Step vs Novelty | -0.06610988780 | [-0.11413397590, -0.01805557046] | [-0.14410997900, +0.01192043264] | [-0.25154518315, +0.06167553061] | 4 | 144 |
| Step vs Shuffle event | +0.47603773012 | [+0.42606585038, +0.52601830712] | [+0.42699067935, +0.52509347815] | [+0.33725061574, +0.60269081909] | 16 | 144 |
| Step vs Private novelty | -0.11944897507 | [-0.15594373302, -0.08291820732] | [-0.17872731484, -0.06013462550] | [-0.30135230281, +0.03028400286] | 0 | 144 |
| Step vs Private returns | -0.46648541856 | [-0.50294040350, -0.43002230249] | [-0.52568963950, -0.40727306649] | [-0.70908177591, -0.36751285947] | 0 | 144 |
| Step vs Flat event | +1.57576261007 | [+1.48840759531, +1.66315854830] | [+1.43389088707, +1.71767525653] | [+1.11675683028, +1.87344256864] | 16 | 144 |
| Step vs Fair event | +0.34538470788 | [+0.33304864240, +0.35772616910] | [+0.32535080958, +0.36542400192] | [+0.19066431699, +0.47604628077] | 16 | 144 |
| Step vs Direct graph | +0.03640510803 | [+0.02408771668, +0.04872716004] | [+0.01640033699, +0.05641453974] | [-0.30537316760, +0.43249619757] | 16 | 144 |
| Step vs Online graph | -1.55492084889 | [-1.56718607621, -1.54265474677] | [-1.57480937702, -1.53503144596] | [-1.68868351559, -1.28222480541] | 0 | 144 |
| Step vs Local graph | -1.72455501736 | [-1.73681905738, -1.71229050611] | [-1.74443451603, -1.70467504746] | [-1.84883468767, -1.42847933548] | 0 | 144 |
| Step vs Uniform graph | -0.46786643887 | [-0.48015929849, -0.45557011828] | [-0.48782823191, -0.44790118486] | [-0.76183457853, -0.16677329583] | 0 | 144 |
| Step vs Links | -1.18144732745 | [-1.19639241495, -1.16650849316] | [-1.20570143599, -1.15719947212] | [-1.32429944685, -0.91267009122] | 0 | 144 |
| Step vs Rewired | -0.20529240499 | [-0.22931648226, -0.18124860669] | [-0.24431313578, -0.16625195316] | [-0.47334959602, -0.03675392718] | 0 | 144 |
| Step vs No bits | +0.14348351433 | [+0.10887470370, +0.17808107657] | [+0.08728274769, +0.19967303258] | [-0.07038509937, +0.34742172419] | 16 | 144 |
| Step vs No frequency | -0.95327949938 | [-0.97563117976, -0.93092562856] | [-0.98957277795, -0.91698403037] | [-1.11008505349, -0.62180168830] | 0 | 144 |
| Step vs No direct | -0.84025189613 | [-0.85265209739, -0.82784872692] | [-0.86038191155, -0.82011891275] | [-1.01107946462, -0.70417639089] | 0 | 144 |
| Step vs No reverse | -1.11734684439 | [-1.13443057965, -1.10027971079] | [-1.14507396470, -1.08963632573] | [-1.39175872509, -0.88210199977] | 0 | 144 |
| Step vs No peers | -1.18090759268 | [-1.19512030115, -1.16670016533] | [-1.20397192197, -1.15784854452] | [-1.32070358832, -0.93915012030] | 0 | 144 |
| Step vs Shuffle graph | -0.57230320689 | [-0.67393318158, -0.47079175979] | [-0.67912258276, -0.46560235861] | [-0.80829262552, -0.26886869912] | 0 | 144 |
| Step vs Empirical spectrum | +2.26964955693 | [+2.25713587097, +2.28217321657] | [+2.24938715104, +2.28992193650] | [+1.78762273268, +2.77000096128] | 16 | 144 |
| Step vs Online spectrum | -1.17056463258 | [-1.18283567476, -1.15829180120] | [-1.19047602570, -1.15065145026] | [-1.47394592127, -0.96685663901] | 0 | 144 |
| Step vs Local spectrum | -1.29228424668 | [-1.30455297849, -1.28001401524] | [-1.31218803804, -1.27237895569] | [-1.54555561372, -1.10778908981] | 0 | 144 |
| Step vs Neutral spectrum | -0.82996353420 | [-0.84224334814, -0.81768112073] | [-0.84989797182, -0.81002649706] | [-1.10470689279, -0.64476710142] | 0 | 144 |
| Step vs Spectrum | -0.97240721979 | [-0.99356706225, -0.95124507741] | [-1.00676439428, -0.93804774537] | [-1.25844592112, -0.79314304853] | 0 | 144 |
| Step vs Shuffle spectrum | -0.85843384951 | [-0.89663763116, -0.82021723191] | [-0.89342416037, -0.82343070271] | [-1.13397431577, -0.67693934581] | 0 | 144 |
| Step vs No movement | -1.04124196340 | [-1.06293843960, -1.01953880713] | [-1.07647132596, -1.00600592076] | [-1.33695822424, -0.86197174252] | 0 | 144 |
| Step vs No population | -0.95719819251 | [-0.97465255942, -0.93974778145] | [-0.98553451348, -0.92886582739] | [-1.24338313936, -0.79813232456] | 0 | 144 |
| Step vs No long | -1.01371706339 | [-1.03195686762, -0.99547658852] | [-1.04332985427, -0.98410360188] | [-1.30462178975, -0.82265614007] | 0 | 144 |
| Step vs No direct spectrum | -0.86885558685 | [-0.88911551114, -0.84859549820] | [-0.90175178931, -0.83595922003] | [-1.14125386330, -0.70940217564] | 0 | 144 |
| Step vs No bits spectrum | +1.21332884019 | [+1.18334873597, +1.24328667994] | [+1.16465591401, +1.26197950190] | [+0.90844634563, +1.50188770642] | 16 | 144 |
| Step vs Good turing | +1.31003246072 | [+1.29762044768, +1.32245216445] | [+1.28989408511, +1.33017852702] | [+0.97025647246, +1.69404951429] | 16 | 144 |
| Step vs Recency gaps | +5.21004201158 | [+5.19706192270, +5.22303906950] | [+5.18927887514, +5.23082211706] | [+4.78666873858, +5.74386489715] | 16 | 144 |
| Step vs Online gaps | -0.67131983868 | [-0.68360489697, -0.65903180345] | [-0.69126589971, -0.65137080072] | [-0.93370959301, -0.49189670743] | 0 | 144 |
| Step vs Local gaps | -0.79904433653 | [-0.81132511486, -0.78676088512] | [-0.81898099521, -0.77910500477] | [-1.07757030419, -0.63056835400] | 0 | 144 |
| Step vs Neutral gaps | -0.82996353420 | [-0.84224334814, -0.81768112073] | [-0.84989797182, -0.81002649706] | [-1.10470689279, -0.64476710142] | 0 | 144 |
| Step vs Gaps | -0.65252581281 | [-0.68647272997, -0.61857865935] | [-0.70765360923, -0.59739778010] | [-0.90517136157, -0.43073466748] | 0 | 144 |
| Step vs Rotated gaps | -0.62192646242 | [-0.65040468478, -0.59342012609] | [-0.66818168288, -0.57564312798] | [-0.86451252363, -0.41279202095] | 0 | 144 |
| Step vs No relative | -0.61357586583 | [-0.65018902072, -0.57696249060] | [-0.67303386771, -0.55411764360] | [-0.86573808065, -0.44973343345] | 0 | 144 |
| Step vs No spread | -0.72568299057 | [-0.75815251945, -0.69325638208] | [-0.77839736119, -0.67301154034] | [-0.97996254254, -0.49765921638] | 0 | 144 |
| Step vs No age gaps | -0.92908185988 | [-0.96367471362, -0.89448813769] | [-0.98525681766, -0.87290603365] | [-1.08145871508, -0.74910583607] | 0 | 144 |
| Step vs No direct gaps | -0.48220714687 | [-0.51648278149, -0.44793153849] | [-0.53786953141, -0.42654478857] | [-0.71256045758, -0.27593795906] | 0 | 144 |
| Step vs No bits gaps | +1.61968126978 | [+1.57270491719, +1.66666593682] | [+1.54339831595, +1.69597253806] | [+1.37389908384, +1.98488383100] | 16 | 144 |
| Step vs Frequency gaps | +2.34855775033 | [+2.33603456338, +2.36109109868] | [+2.32828426472, +2.36884139734] | [+1.86068094620, +2.85602787730] | 16 | 144 |
| Step vs Uniform analogy | -0.51528186623 | [-0.52757279980, -0.50298758449] | [-0.53523991007, -0.49532047422] | [-0.70698281064, -0.17591567663] | 0 | 144 |
| Step vs Online analogy | -1.38313900334 | [-1.39540629385, -1.37087042935] | [-1.40303733839, -1.36323938481] | [-1.65481659998, -0.98235323043] | 0 | 144 |
| Step vs Local analogy | -1.48394248937 | [-1.49620846418, -1.47167547090] | [-1.50383498877, -1.46404894631] | [-1.74441924878, -1.03407268686] | 0 | 144 |
| Step vs Copy analogy | -0.62586170263 | [-0.63814839918, -0.61357192098] | [-0.64581119828, -0.60590912189] | [-0.91673362230, -0.38047531667] | 0 | 144 |
| Step vs Analogy | -1.11271313063 | [-1.13925044905, -1.08618854608] | [-1.15579849409, -1.06964050104] | [-1.35619688606, -0.84097885092] | 0 | 144 |
| Step vs Displaced analogy | -1.05071731933 | [-1.07560316291, -1.02585788830] | [-1.09111666689, -1.01034438431] | [-1.29573085755, -0.82592624026] | 0 | 144 |
| Step vs No match | -1.13981376954 | [-1.16294185454, -1.11671127533] | [-1.17735697725, -1.10229615263] | [-1.37691779763, -0.87333349641] | 0 | 144 |
| Step vs No votes | -1.11893145759 | [-1.14472572650, -1.09315854969] | [-1.16080708145, -1.07707719474] | [-1.35646996139, -0.88505018364] | 0 | 144 |
| Step vs No support | -1.11219021187 | [-1.13606342581, -1.08832979464] | [-1.15094825948, -1.07344496098] | [-1.35310205413, -0.84084255790] | 0 | 144 |
| Step vs Xor analogy | -0.53249759955 | [-0.58493293144, -0.48006648912] | [-0.61765012248, -0.44734929808] | [-0.77168694979, -0.32632444565] | 0 | 144 |
| Step vs Add analogy | -0.96157573360 | [-0.97326559193, -0.94987934310] | [-0.98055002775, -0.94259490728] | [-1.18472276562, -0.74581214235] | 0 | 144 |
| Step vs Rotated analogy | -1.07898002596 | [-1.09998827237, -1.05798137063] | [-1.11308595765, -1.04488368535] | [-1.31353988154, -0.80703320428] | 0 | 144 |
| Step vs Bits analogy | +0.42666944006 | [+0.41432800393, +0.43901646530] | [+0.40662752790, +0.44671694133] | [+0.19554160606, +0.66272811417] | 16 | 144 |
| Step vs Position partial | +0.65879988376 | [+0.64644206358, +0.67116384531] | [+0.63873428289, +0.67887162599] | [+0.37471246221, +0.88331485980] | 16 | 144 |
| Step vs Online partial | -0.82278441491 | [-0.83506445028, -0.81050176294] | [-0.84271936632, -0.80284684689] | [-1.09776157561, -0.44732658698] | 0 | 144 |
| Step vs Local partial | -0.67638848313 | [-0.68867336249, -0.66410063889] | [-0.69633416406, -0.65643983732] | [-0.93193998667, -0.24824262683] | 0 | 144 |
| Step vs Half partial | -0.38378487844 | [-0.39608131464, -0.37148478123] | [-0.40375344352, -0.36381265235] | [-0.71817139083, -0.06146828059] | 0 | 144 |
| Step vs Partial | -0.55296980662 | [-0.57889142071, -0.52705401677] | [-0.59506264704, -0.51088279043] | [-0.79961665260, -0.23533016730] | 0 | 144 |
| Step vs Displaced partial | +2.22063756216 | [+2.20461691099, +2.23666032175] | [+2.19466588582, +2.24661134691] | [+1.84674619600, +2.61196165580] | 16 | 144 |
| Step vs No depth partial | -0.59252214366 | [-0.60834604536, -0.57672274806] | [-0.61820897228, -0.56685982114] | [-0.84643265526, -0.27477227649] | 0 | 144 |
| Step vs No count partial | -0.36760075611 | [-0.38644158127, -0.34877101873] | [-0.39819348513, -0.33701911486] | [-0.58468036840, -0.02119568010] | 0 | 144 |
| Step vs No disagreement | -0.48661443058 | [-0.51008213310, -0.46316168035] | [-0.52471953904, -0.44852427440] | [-0.78534597426, -0.16690276539] | 0 | 144 |
| Step vs Short partial | -0.55032635365 | [-0.58962041143, -0.51111164380] | [-0.61411342810, -0.48661862713] | [-0.88550819286, -0.22753964335] | 0 | 144 |
| Step vs Exact partial | -0.52128850439 | [-0.54385038928, -0.49873672086] | [-0.55792378045, -0.48466332969] | [-0.78005027506, -0.21603799108] | 0 | 144 |
| Step vs Raw partial | +0.48540590991 | [+0.39603867101, +0.57473264596] | [+0.34028739993, +0.63048391704] | [+0.08637692412, +0.79146213029] | 16 | 144 |
| Step vs Long partial | -0.24162416295 | [-0.25392711450, -0.22931721218] | [-0.26160453699, -0.22163978968] | [-0.79068775235, +0.23737745506] | 0 | 144 |
| Step vs Isotropic ridge | -0.62365678652 | [-0.63594356408, -0.61136691863] | [-0.64360644994, -0.60370403277] | [-0.69807075408, -0.55410474920] | 0 | 144 |
| Step vs Online ridge | -0.92819856616 | [-0.94047550166, -0.91591926486] | [-0.94812608963, -0.90826867688] | [-1.04530508820, -0.83063794024] | 0 | 144 |
| Step vs Local ridge | -0.72312893426 | [-0.73541219899, -0.71084281584] | [-0.74307113728, -0.70318387755] | [-0.89644612727, -0.57620795234] | 0 | 144 |
| Step vs Uniform ridge | -0.96536993487 | [-0.97764585483, -0.95309173754] | [-0.98529489864, -0.94544269373] | [-1.07023618664, -0.87784667451] | 0 | 144 |
| Step vs Ridge | -0.75986228897 | [-0.78487114383, -0.73485802849] | [-0.80047141437, -0.71925775796] | [-0.84755139743, -0.68024714409] | 0 | 144 |
| Step vs Displaced ridge | -0.08002698739 | [-0.11124370647, -0.04885427023] | [-0.13070888154, -0.02938909516] | [-0.20025194254, +0.06537764193] | 0 | 144 |
| Step vs Diagonal ridge | -0.27134526965 | [-0.30212315869, -0.24057457478] | [-0.32132569803, -0.22137203544] | [-0.33178257277, -0.21141093978] | 0 | 144 |
| Step vs No prefix ridge | +0.79523967339 | [+0.75487653368, +0.83560777603] | [+0.72969108696, +0.86079322274] | [+0.40113018458, +0.99462759023] | 16 | 144 |
| Step vs No past ridge | +0.37951009183 | [+0.34400251407, +0.41498393901] | [+0.32185720075, +0.43712925233] | [+0.12356630924, +0.58641685698] | 16 | 144 |
| Step vs No products ridge | -0.64361826849 | [-0.66906473105, -0.61819065662] | [-0.68493464798, -0.60232073970] | [-0.76808923341, -0.54372025262] | 0 | 144 |
| Step vs Shared ridge | -0.92088485668 | [-0.95910633693, -0.88267725201] | [-0.98294829968, -0.85883528925] | [-1.01310562944, -0.84908019348] | 0 | 144 |
| Step vs No second ridge | -0.74954305518 | [-0.77150084593, -0.72759329507] | [-0.78519587553, -0.71389826547] | [-0.82163481837, -0.65618256900] | 0 | 144 |
| Step vs No shrinkage ridge | -0.48363065150 | [-0.52387507156, -0.44341516711] | [-0.54897718503, -0.41831305364] | [-0.58853064018, -0.37868438082] | 0 | 144 |
| Step vs Raw feature | -0.00059045152 | [-0.01290579210, +0.01172946171] | [-0.02059187702, +0.01941554663] | [-0.16124010135, +0.11578866936] | 8 | 144 |
| Step vs Random feature | +0.03890564735 | [+0.02658811596, +0.05122784536] | [+0.01890064908, +0.05891531223] | [-0.01892850644, +0.13394207973] | 16 | 144 |
| Step vs Local feature | -0.16955195667 | [-0.18185843589, -0.15724130677] | [-0.18953848979, -0.14956125287] | [-0.27367620372, -0.06344150008] | 0 | 144 |
| Step vs Replay feature | -0.25403084829 | [-0.26633320782, -0.24172451906] | [-0.27401017378, -0.23404755310] | [-0.31947524213, -0.16674345782] | 0 | 144 |
| Step vs Feature | +0.07764563898 | [+0.03179477124, +0.12344102073] | [+0.00320157685, +0.15203421513] | [-0.00931854683, +0.19839007749] | 12 | 144 |
| Step vs Displaced feature | +0.00658142782 | [-0.02755394827, +0.04068666097] | [-0.04884471088, +0.06197742357] | [-0.07271313550, +0.11781171501] | 10 | 144 |
| Step vs Detached feature | +0.10944788466 | [+0.06796393467, +0.15092266830] | [+0.04208124584, +0.17680535713] | [+0.02629716183, +0.23475563952] | 14 | 144 |
| Step vs No prefix feature | +0.90807508389 | [+0.87951215935, +0.93665172663] | [+0.86168932718, +0.95447455881] | [+0.69032250712, +1.11155644524] | 16 | 144 |
| Step vs No past feature | +0.61565882070 | [+0.55747875753, +0.67385000532] | [+0.52117232544, +0.71015643741] | [+0.37144502215, +0.82995936116] | 16 | 144 |
| Step vs Linear feature | -0.05213199315 | [-0.11627205560, +0.01193037275] | [-0.15627061320, +0.05192893035] | [-0.08898985404, +0.00763870868] | 6 | 144 |
| Step vs No update feature | +7.98847104208 | [+7.97485374562, +8.00211191761] | [+7.96707697950, +8.00988868373] | [+7.35238629321, +9.16493368956] | 16 | 144 |
| Step vs Permuted feature | +0.45127445738 | [+0.41004551262, +0.49243452983] | [+0.38434114686, +0.51813889559] | [+0.28967392787, +0.61804776555] | 16 | 144 |
| Step vs Online feature | -0.09330604918 | [-0.10561642462, -0.08099132167] | [-0.11329922401, -0.07330852228] | [-0.14026983983, -0.00035204710] | 0 | 144 |
| Step vs Local step | -0.21171097093 | [-0.22401536831, -0.19940250319] | [-0.23169388722, -0.19172398427] | [-0.24953534953, -0.09352740728] | 0 | 144 |
| Step vs Replay step | +0.19218194166 | [+0.17985548040, +0.20451343419] | [+0.17216275018, +0.21220616441] | [+0.12634154597, +0.36417244292] | 16 | 144 |
| Step vs Online step | +0.03639325595 | [+0.02407586527, +0.04871530727] | [+0.01638848598, +0.05640268656] | [-0.00789105197, +0.16940269943] | 16 | 144 |
| Step vs Scrambled step | -0.05912815271 | [-0.06945072135, -0.04880410967] | [-0.07589231551, -0.04236251552] | [-0.06704038330, -0.04147012204] | 0 | 144 |
| Step vs Mean step | +0.15853879308 | [+0.12859871241, +0.18848077198] | [+0.10991590414, +0.20716358026] | [+0.07876109073, +0.26771310943] | 16 | 144 |
| Step vs Memoryless step | +0.04867117647 | [+0.03773787512, +0.05961556124] | [+0.03091217216, +0.06644126420] | [+0.02703183437, +0.07087771892] | 16 | 144 |
| Step vs Plain step | +0.14515527618 | [+0.11098600631, +0.17935528841] | [+0.08965520045, +0.20068609427] | [+0.07073960611, +0.26011960277] | 16 | 144 |
| Step vs Truncated step | +0.04904897063 | [+0.02252253211, +0.07556503234] | [+0.00597352477, +0.09211403968] | [+0.03451727792, +0.05777590784] | 14 | 144 |
| Step vs Erase step | +0.03820883893 | [+0.02440066809, +0.05202663872] | [+0.01578151000, +0.06064579681] | [+0.01386834271, +0.06972798198] | 16 | 144 |
| Step vs No momentum step | -0.04559181196 | [-0.05327427830, -0.03791005890] | [-0.05806779982, -0.03311653738] | [-0.05374298787, -0.02552906830] | 0 | 142 |
| Step vs No surprise step | +0.07919276544 | [+0.07174173775, +0.08665402944] | [+0.06708930009, +0.09130646710] | [+0.06368079141, +0.09561891233] | 16 | 144 |
| Step vs Fixed step | +0.03890564735 | [+0.02658811596, +0.05122784536] | [+0.01890064908, +0.05891531223] | [-0.01892850644, +0.13394207973] | 16 | 144 |

### Cheapest whole path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted full vs Restricted null | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Restricted null vs Restricted base | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Previous vs Native | +3.11743325141 | [+3.03026602273, +3.20430784380] | [+3.03003567727, +3.20453818927] | [+2.57851513714, +3.46847200144] | 16 |
| Full vs Pool | +3.72507004682 | [+3.66830723089, +3.78160869463] | [+3.66284952735, +3.78706639817] | [+3.20488802587, +4.14772989464] | 16 |
| Full vs Delayed | +3.11780653515 | [+3.03033207462, +3.20498786604] | [+3.03030456877, +3.20501537189] | [+2.57893286834, +3.46878765141] | 16 |
| Step vs Base | -2.64677719515 | [-2.65773427994, -2.63582670861] | [-2.66447074446, -2.62909024409] | [-2.80232858144, -2.19928950222] | 0 |
| Online step vs Replay step | +0.15578868571 | [+0.15569537230, +0.15588236974] | [+0.15568402295, +0.15589371910] | [+0.11749401925, +0.20523927717] | 16 |
| Local step vs Fixed step | +0.25061661829 | [+0.25046650540, +0.25076732741] | [+0.25044824774, +0.25078558507] | [+0.18444282323, +0.28149783192] | 16 |
| Mean step vs Fixed step | -0.11963314572 | [-0.13753286207, -0.10173066101] | [-0.14870286605, -0.09056065704] | [-0.13377102969, -0.09768959717] | 0 |
| Memoryless step vs Fixed step | -0.00976552912 | [-0.01462361514, -0.00491385991] | [-0.01765300727, -0.00188446778] | [-0.05580951767, +0.06306436081] | 2 |
| Base vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Base vs Native | +3.11743325141 | [+3.03026602273, +3.20430784380] | [+3.03003567727, +3.20453818927] | [+2.57851513714, +3.46847200144] | 16 |
| Full vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Full vs Native | +3.11743325141 | [+3.03026602273, +3.20430784380] | [+3.03003567727, +3.20453818927] | [+2.57851513714, +3.46847200144] | 16 |
| Null vs Previous | +0.00000000000 | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | [+0.00000000000, +0.00000000000] | 0 |
| Null vs Native | +3.11743325141 | [+3.03026602273, +3.20430784380] | [+3.03003567727, +3.20453818927] | [+2.57851513714, +3.46847200144] | 16 |
| Step vs Previous | -2.64677719515 | [-2.65773427994, -2.63582670861] | [-2.66447074446, -2.62909024409] | [-2.80232858144, -2.19928950222] | 0 |
| Step vs Native | +0.47065605625 | [+0.38049206283, +0.56052081516] | [+0.37751346414, +0.56349941384] | [+0.37922563492, +0.66614342000] | 16 |
| Step vs Pool | +1.07829285166 | [+1.01868203133, +1.13767290565] | [+1.01130849811, +1.14504643887] | [+0.95255534842, +1.34540131321] | 16 |
| Step vs Delayed | +0.47102933999 | [+0.38058573653, +0.56117321558] | [+0.37784258388, +0.56391636824] | [+0.37964336612, +0.66645906997] | 16 |
| Step vs Transfer | +1.31302040847 | [+1.23264133079, +1.39311935671] | [+1.22770700187, +1.39805368563] | [+1.20032750031, +1.61235030531] | 16 |
| Step vs Cold | +2.98302648409 | [+2.82884915063, +3.13723140914] | [+2.86001660574, +3.10606395403] | [+2.57862441679, +3.48664834721] | 16 |
| Step vs Fresh0 | +1.99750179073 | [+1.88978566260, +2.10511406713] | [+1.91207094490, +2.08282878482] | [+1.82470859807, +2.37941268859] | 16 |
| Step vs Fresh14 | +1.39315411285 | [+1.29629115058, +1.48990238256] | [+1.31741249076, +1.46878104238] | [+1.23110947379, +1.69867191588] | 16 |
| Step vs Neutral | +7.98847104208 | [+7.97485374562, +8.00211191761] | [+7.96707697950, +8.00988868373] | [+7.35238629321, +9.16493368956] | 16 |
| Step vs Top4 | +1.74132223261 | [+1.72886771221, +1.75378546976] | [+1.72113057197, +1.76152261001] | [+1.64081789223, +2.00468082987] | 16 |
| Step vs Phase | +3.11229700456 | [+3.09967305579, +3.12493293171] | [+3.09190944856, +3.13269653894] | [+2.20316467833, +3.62581343773] | 16 |
| Step vs Shared | +1.55580049067 | [+1.54336489691, +1.56824435981] | [+1.53563224519, +1.57597701153] | [+1.26433468577, +1.89223997757] | 16 |
| Step vs Split | +0.39729329930 | [+0.38495382609, +0.40963829175] | [+0.37725430019, +0.41733781765] | [+0.00787048324, +0.54104752131] | 16 |
| Step vs Xor | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 |
| Step vs Sub | +0.87545260037 | [+0.86307809401, +0.88783376352] | [+0.85536382009, +0.89554803745] | [+0.17453986046, +1.22146846934] | 16 |
| Step vs Add | +2.94426016059 | [+2.93165974094, +2.95687215886] | [+2.92389875955, +2.96463314025] | [+2.28084567109, +3.41982864988] | 16 |
| Step vs Memory0 | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 |
| Step vs Memory1 | +2.72492649984 | [+2.71235564267, +2.73750841382] | [+2.70459834317, +2.74526571333] | [+2.05689769592, +3.17227951905] | 16 |
| Step vs Memory2 | +0.16287671694 | [+0.15055201555, +0.17520637986] | [+0.14286027938, +0.18289811603] | [-0.26374957267, +0.44088134878] | 16 |
| Step vs Memory3 | +3.06159848761 | [+3.04898171800, +3.07422711498] | [+3.04121888534, +3.08198994764] | [+2.41048373471, +3.55143920159] | 16 |
| Step vs Memory4 | +0.31386476080 | [+0.30153072665, +0.32620411570] | [+0.29383393073, +0.33390091162] | [-0.13388130603, +0.58884877759] | 16 |
| Step vs Memory5 | +3.07565117739 | [+3.06303242478, +3.08828182120] | [+3.05526937590, +3.09604487008] | [+2.42683278519, +3.56830731035] | 16 |
| Step vs Memory6 | -0.79602646717 | [-0.80830734113, -0.78374291295] | [-0.81596334379, -0.77608691030] | [-1.45927791941, -0.34954418246] | 0 |
| Step vs Memory7 | +3.12376397729 | [+3.11113839514, +3.13640156509] | [+3.10337461484, +3.14416534540] | [+2.49392086765, +3.62290227760] | 16 |
| Step vs Memory8 | +3.12376397729 | [+3.11113839514, +3.13640156509] | [+3.10337461484, +3.14416534540] | [+2.49392086765, +3.62290227760] | 16 |
| Step vs Memory9 | -0.79602646717 | [-0.80830734113, -0.78374291295] | [-0.81596334379, -0.77608691030] | [-1.45927791941, -0.34954418246] | 0 |
| Step vs Memory10 | +3.07565117739 | [+3.06303242478, +3.08828182120] | [+3.05526937590, +3.09604487008] | [+2.42683278519, +3.56830731035] | 16 |
| Step vs Memory11 | +0.31386476080 | [+0.30153072665, +0.32620411570] | [+0.29383393073, +0.33390091162] | [-0.13388130603, +0.58884877759] | 16 |
| Step vs Memory12 | +3.06159848761 | [+3.04898171800, +3.07422711498] | [+3.04121888534, +3.08198994764] | [+2.41048373471, +3.55143920159] | 16 |
| Step vs Memory13 | +0.16287671694 | [+0.15055201555, +0.17520637986] | [+0.14286027938, +0.18289811603] | [-0.26374957267, +0.44088134878] | 16 |
| Step vs Memory14 | +2.72492649984 | [+2.71235564267, +2.73750841382] | [+2.70459834317, +2.74526571333] | [+2.05689769592, +3.17227951905] | 16 |
| Step vs Memory15 | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 |
| Step vs Small private | -1.01521792823 | [-1.02749254981, -1.00294114786] | [-1.03513950812, -0.99529418955] | [-1.44234820679, -0.60044789359] | 0 |
| Step vs Small | -1.03336006215 | [-1.04657556304, -1.02013955685] | [-1.05481098090, -1.01190413899] | [-1.46226704989, -0.61716506913] | 0 |
| Step vs Uniform | +0.66173784185 | [+0.64937980438, +0.67410202767] | [+0.64167193356, +0.68180989850] | [+0.37104416533, +0.94470680608] | 16 |
| Step vs Private | -1.10333645812 | [-1.11560896254, -1.09106200454] | [-1.12325219298, -1.08341877410] | [-1.54193137392, -0.70357751384] | 0 |
| Step vs Adapt | -1.11932466312 | [-1.13800321230, -1.10064217217] | [-1.14964932927, -1.08899605520] | [-1.56011349287, -0.71546161797] | 0 |
| Step vs Marginal | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 |
| Step vs Winner | -0.56932033791 | [-0.58160915635, -0.55702829987] | [-0.58927417019, -0.54936328603] | [-0.97353804837, -0.11829542356] | 0 |
| Step vs Runner | -0.16410627054 | [-0.17641302245, -0.15179533500] | [-0.18409327374, -0.14411508371] | [-0.52217946897, +0.10720790663] | 0 |
| Step vs Nearest | -1.01519247442 | [-1.02746709665, -1.00291569334] | [-1.03511405603, -0.99526873396] | [-1.46051070200, -0.60865603299] | 0 |
| Step vs Half | -0.46316332011 | [-0.47545637435, -0.45086679371] | [-0.48312548777, -0.44319768029] | [-0.77016310184, -0.15580416084] | 0 |
| Step vs Matching | +0.73343237462 | [+0.72106895813, +0.74580211004] | [+0.71335890539, +0.75351216278] | [+0.35692000817, +0.93572098786] | 16 |
| Step vs Positive | -0.50185556012 | [-0.51414703242, -0.48956070771] | [-0.52181466049, -0.48189307964] | [-0.89919966597, -0.05112855449] | 0 |
| Step vs Online | -0.84928226720 | [-0.86156149277, -0.83700048807] | [-0.86921532797, -0.82934665287] | [-1.19093243365, -0.48255950752] | 0 |
| Step vs Graph | -0.75798540057 | [-0.78885732616, -0.72708957609] | [-0.80812556220, -0.70782134005] | [-1.12471607803, -0.41582966739] | 0 |
| Step vs Static | -0.34738495524 | [-0.35968300366, -0.33508315922] | [-0.36735650101, -0.32740966187] | [-0.65228045488, -0.05665096019] | 0 |
| Step vs Refit | -0.53915378154 | [-0.55144377023, -0.52686050147] | [-0.55910995683, -0.51919431487] | [-0.84135436603, -0.25922895904] | 0 |
| Step vs Arrival | +4.47396969360 | [+4.46112747112, +4.48682713395] | [+4.45334855568, +4.49460604940] | [+3.60024492329, +5.15893653745] | 16 |
| Step vs Reverse | -0.30823538293 | [-0.32053520841, -0.29593171671] | [-0.32821016758, -0.28825675754] | [-1.10007977266, +0.06070778903] | 0 |
| Step vs Random | +4.02904797246 | [+4.01628240390, +4.04182770040] | [+4.00850735568, +4.04960274862] | [+3.41847728595, +4.66113740555] | 16 |
| Step vs Independent | -0.20838138566 | [-0.22236213948, -0.19438847057] | [-0.23108930957, -0.18566130048] | [-0.49549457112, +0.08498088817] | 0 |
| Step vs Span | -0.35285169858 | [-0.36632230801, -0.33937067380] | [-0.37472967917, -0.33096330264] | [-0.63970579077, -0.07429122488] | 0 |
| Step vs None | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 |
| Step vs One | -0.57627053465 | [-0.58855908723, -0.56397877900] | [-0.59622383001, -0.55631403623] | [-0.96116922570, -0.24044528517] | 0 |
| Step vs Immediate | -0.52676495309 | [-0.53905543007, -0.51447115526] | [-0.54672209651, -0.50680448882] | [-0.91448029311, -0.19213496681] | 0 |
| Step vs Threshold | -0.66781487627 | [-0.68010005873, -0.65552670853] | [-0.68776120047, -0.64786556680] | [-1.07104171908, -0.29611358065] | 0 |
| Step vs Growth | -0.58873055597 | [-0.60673852694, -0.57073657336] | [-0.61796792715, -0.55950717315] | [-0.97730479054, -0.24468763616] | 0 |
| Step vs Shuffle growth | -0.58156460481 | [-0.59794625226, -0.56519188235] | [-0.60738599262, -0.55575214199] | [-0.96861228092, -0.24151907630] | 0 |
| Step vs Local growth | -0.63342735975 | [-0.64571377946, -0.62113787294] | [-0.65337628055, -0.61347537185] | [-1.02547218751, -0.25763149006] | 0 |
| Step vs Random mask | -0.56547532853 | [-0.57906402421, -0.55187523446] | [-0.58754315614, -0.54339610253] | [-0.95116918225, -0.23162768461] | 0 |
| Step vs Exclusive | -0.59025749750 | [-0.60877938551, -0.57175041829] | [-0.62032927977, -0.56020052403] | [-0.97809177489, -0.24620707471] | 0 |
| Step vs Hard single | -0.57844263030 | [-0.59322091714, -0.56366452947] | [-0.60243878831, -0.55444665830] | [-0.96377960071, -0.23989048250] | 0 |
| Step vs Mixture growth | -0.60720228951 | [-0.63400366940, -0.58037982358] | [-0.65073195762, -0.56365153536] | [-1.00032889128, -0.26069054030] | 0 |
| Step vs Local mixture growth | -0.66593292711 | [-0.67821817639, -0.65364468807] | [-0.68587939272, -0.64598347174] | [-1.06892538326, -0.29400754493] | 0 |
| Step vs Global change | +3.46029422739 | [+3.44761914146, +3.47298211962] | [+3.43985062476, +3.48075063631] | [+3.16690554838, +4.01901739547] | 16 |
| Step vs Phase change | +0.70587909319 | [+0.69351776136, +0.71824667838] | [+0.68580854312, +0.72595589663] | [+0.38287175104, +0.94677238655] | 16 |
| Step vs Suffix change | +1.99993516133 | [+1.98745264995, +2.01242700472] | [+1.97970962071, +2.02017003396] | [+1.66063651139, +2.34915959691] | 16 |
| Step vs Separate | -0.84854796084 | [-0.86082720857, -0.83626615779] | [-0.86848107379, -0.82861229258] | [-1.28246765233, -0.44727998803] | 0 |
| Step vs Always merge | -0.58241536395 | [-0.59470368265, -0.57012385679] | [-0.60236818549, -0.56245935395] | [-1.10554605964, -0.19971745427] | 0 |
| Step vs Validation | -0.85149756343 | [-0.86377672223, -0.83921585635] | [-0.87143046686, -0.83156211172] | [-1.28669273761, -0.44692709318] | 0 |
| Step vs Distance | -0.71195212856 | [-0.72423577358, -0.69966560326] | [-0.73189515878, -0.69200621806] | [-1.24407558663, -0.31743575325] | 0 |
| Step vs Merge | -0.83153389220 | [-0.85065656911, -0.81243402127] | [-0.86257638288, -0.80051420750] | [-1.27245999475, -0.43164598722] | 0 |
| Step vs Shuffle merge | -0.77227015554 | [-0.80348258452, -0.74109268465] | [-0.81882019719, -0.72575507199] | [-1.23963972884, -0.37620559780] | 0 |
| Step vs Local merge | -0.81057623626 | [-0.82285665164, -0.79829317525] | [-0.83051206405, -0.79063776284] | [-1.30077006545, -0.40113320114] | 0 |
| Step vs Random pairs | -0.01887119473 | [-0.21619444224, +0.17806565917] | [-0.33920178758, +0.30107300451] | [-0.42433407190, +0.31577759853] | 8 |
| Step vs No validation | -0.82499173422 | [-0.84564854422, -0.80435912374] | [-0.85852568833, -0.79148197964] | [-1.26482281909, -0.42586936979] | 0 |
| Step vs No distance | -0.83854127906 | [-0.85683761721, -0.82028174866] | [-0.86823679362, -0.80888257225] | [-1.28127151082, -0.43542913902] | 0 |
| Step vs Fresh pairs | -0.85090431735 | [-0.86318349402, -0.83862259098] | [-0.87083726290, -0.83096882210] | [-1.28057670561, -0.44718562937] | 0 |
| Step vs Memoryless age | +0.67122238947 | [+0.65886364886, +0.68358730100] | [+0.65115548743, +0.69129546244] | [+0.38678713645, +0.89546555593] | 16 |
| Step vs All ages | +1.57179514603 | [+1.55935795861, +1.58424064688] | [+1.55162491117, +1.59197369432] | [+1.20656128065, +1.82322452849] | 16 |
| Step vs First age | +0.67560545576 | [+0.66324638935, +0.68797070353] | [+0.65553809381, +0.69567899907] | [+0.33822752283, +0.85712741772] | 16 |
| Step vs Flat hazard | +4.20683463075 | [+4.19403904424, +4.21964479961] | [+4.18626232281, +4.22742152103] | [+3.99232044724, +4.41194244980] | 16 |
| Step vs Falling | +1.22073732083 | [+1.20833345248, +1.23314866744] | [+1.20060947247, +1.24087264745] | [+0.96657798437, +1.38112421013] | 16 |
| Step vs Rising | +9.13092330941 | [+9.11699458748, +9.14487832837] | [+9.10922842257, +9.15264449328] | [+8.45497096149, +10.03185909967] | 16 |
| Step vs Private hazard | +0.39324083208 | [+0.38090162770, +0.40558554605] | [+0.37320223333, +0.41328494043] | [+0.10702090170, +0.56628908957] | 16 |
| Step vs Duration | +0.70010474012 | [+0.67375701990, +0.72644877003] | [+0.65732011380, +0.74288567613] | [+0.39883922592, +0.91464203655] | 16 |
| Step vs Shuffle cuts | +0.67084256164 | [+0.65275247898, +0.68890249624] | [+0.64484833676, +0.69680663846] | [+0.38076345351, +0.88469480845] | 16 |
| Step vs Local duration | +0.43532788562 | [+0.42298586620, +0.44767551476] | [+0.41528511122, +0.45537626974] | [+0.12182631583, +0.62883442072] | 16 |
| Step vs Scrambled | +0.69543482207 | [+0.66502000328, +0.72585088262] | [+0.64604352097, +0.74482736494] | [+0.40038269972, +0.91422180011] | 16 |
| Step vs Shared counts | +3.10926680677 | [+2.80653767479, +3.41195242992] | [+2.61765571015, +3.60083439456] | [+2.82969594236, +3.62379081155] | 16 |
| Step vs Short age | +0.70380406925 | [+0.67510655863, +0.73250143225] | [+0.65720211237, +0.75040587851] | [+0.40274934265, +0.92146949269] | 16 |
| Step vs Deny | +0.87725011036 | [+0.86487545995, +0.88963142185] | [+0.85716113345, +0.89734574834] | [+0.57640980826, +1.15109334814] | 16 |
| Step vs Allow | +0.21121718305 | [+0.19888956535, +0.22354987729] | [+0.19119619254, +0.23124325010] | [-0.08706340975, +0.49887306335] | 16 |
| Step vs Recent | +0.16816989877 | [+0.15584488135, +0.18049989033] | [+0.14815296521, +0.18819180647] | [-0.13727107583, +0.43606238560] | 16 |
| Step vs Restart | +1.89905878761 | [+1.88658741665, +1.91153925059] | [+1.87884663383, +1.91928003342] | [+1.58104493119, +2.23008155377] | 16 |
| Step vs No archive | +0.87855554797 | [+0.86618079288, +0.89093696724] | [+0.85846642822, +0.89865133190] | [+0.75776880776, +1.07741803022] | 16 |
| Step vs Private regime | -0.02030376036 | [-0.03261802439, -0.00798497060] | [-0.04030341560, -0.00029957939] | [-0.33192098464, +0.23680726701] | 2 |
| Step vs Regime | +0.11621069972 | [+0.07956233422, +0.15286002119] | [+0.05669381812, +0.17572853729] | [-0.20506052629, +0.36169255417] | 16 |
| Step vs Shuffle reads | +0.39324119215 | [+0.27230975840, +0.51397037872] | [+0.29114599296, +0.49513414416] | [+0.10457361824, +0.58935661875] | 16 |
| Step vs Local regime | +0.11590782498 | [+0.10358589243, +0.12823460734] | [+0.09589576157, +0.13592473820] | [-0.18899632544, +0.31530282885] | 16 |
| Step vs Swap identity | +0.47621633432 | [+0.39603763108, +0.55627024334] | [+0.34604606657, +0.60626180784] | [+0.19115190924, +0.71670049328] | 16 |
| Step vs No fit | +0.12439332727 | [+0.08042138797, +0.16835016793] | [+0.05298803290, +0.19578352300] | [-0.19696016823, +0.36375862199] | 16 |
| Step vs No lag | +0.14678427767 | [+0.10013395199, +0.19349122228] | [+0.07100697107, +0.22261820320] | [-0.16013976088, +0.42688310646] | 16 |
| Step vs No size | +0.42657511009 | [+0.31520649473, +0.53788851935] | [+0.24573091542, +0.60736409866] | [+0.12039933284, +0.64924679816] | 16 |
| Step vs Never commit | +3.94275692952 | [+3.93000563471, +3.95552217843] | [+3.92223146098, +3.96329635216] | [+3.61863629227, +4.60555307530] | 16 |
| Step vs Delayed commit | +0.23892268039 | [+0.22659336082, +0.25125714242] | [+0.21889905709, +0.25895144614] | [-0.06417294246, +0.50571862679] | 16 |
| Step vs Positive credit | +0.38998834190 | [+0.37764935295, +0.40233283271] | [+0.36995006421, +0.41003212144] | [+0.08934313056, +0.62275046032] | 16 |
| Step vs Private commit | +0.13767622636 | [+0.12535301849, +0.15000433582] | [+0.11766214177, +0.15769521253] | [-0.17020798097, +0.38124723121] | 16 |
| Step vs Consolidate | +0.25831675825 | [+0.24090952936, +0.27573109995] | [+0.23004598905, +0.28659464025] | [-0.04251208769, +0.52403170823] | 16 |
| Step vs Shuffle credit | +0.30582255539 | [+0.26673449873, +0.34491294452] | [+0.25217579806, +0.35947164520] | [+0.01116577488, +0.56676881080] | 16 |
| Step vs Local commit | +0.31833808032 | [+0.30600375962, +0.33067773240] | [+0.29830681614, +0.33837467588] | [-0.21975163938, +0.59459013956] | 16 |
| Step vs No credit | +0.34536783293 | [+0.27682770281, +0.41390189879] | [+0.23406160300, +0.45666799860] | [+0.05699510545, +0.56449617437] | 16 |
| Step vs No return | +0.25892785893 | [+0.24242231614, +0.27544643216] | [+0.23211964966, +0.28574909863] | [-0.04165318754, +0.52810585260] | 16 |
| Step vs No size commit | +0.45193668469 | [+0.24507129771, +0.65891762561] | [+0.11595365410, +0.78803526922] | [+0.17373074385, +0.72628725872] | 16 |
| Step vs Invert credit | +0.31075941313 | [+0.27028309127, +0.35122791628] | [+0.24502916993, +0.37648183762] | [+0.01722604461, +0.55325659407] | 16 |
| Step vs Duplicate history | +0.21121718305 | [+0.19888956535, +0.22354987729] | [+0.19119619254, +0.23124325010] | [-0.08706340975, +0.49887306335] | 16 |
| Step vs Always branch | +0.00806831625 | [-0.00424750076, +0.02038872650] | [-0.01193388955, +0.02807511529] | [-0.32347385305, +0.28430624699] | 10 |
| Step vs Close branch | +0.24524985113 | [+0.23292013978, +0.25758471998] | [+0.22522562419, +0.26527923558] | [-0.06024527715, +0.54121815910] | 16 |
| Step vs Private branch | -0.17218233738 | [-0.18448868521, -0.15987182514] | [-0.19216864369, -0.15219186666] | [-0.45486241963, +0.07925468927] | 0 |
| Step vs Branch | +0.08142559482 | [+0.03680721596, +0.12604984792] | [+0.00896398307, +0.15389308082] | [-0.21864825316, +0.36093866836] | 14 |
| Step vs Shuffle branch | +0.07262752563 | [+0.03167514373, +0.11356299321] | [+0.00990061949, +0.13533751745] | [-0.21248750484, +0.35038037842] | 12 |
| Step vs Local branch | +0.03706060806 | [+0.02474318002, +0.04938269833] | [+0.01705577746, +0.05707010088] | [-0.26064381310, +0.31675069523] | 16 |
| Step vs No close | +0.07425913884 | [+0.02363806680, +0.12489564311] | [-0.00795379643, +0.15648750635] | [-0.24606687951, +0.35230556689] | 10 |
| Step vs No mature | +0.10943397775 | [+0.05920562418, +0.15967413676] | [+0.02785996802, +0.19101979291] | [-0.19095474560, +0.39102326786] | 14 |
| Step vs Invert close | +0.09078921114 | [+0.06089954690, +0.12067454089] | [+0.04225009486, +0.13932399293] | [-0.21091532281, +0.37183405681] | 14 |
| Step vs Invert mature | +0.07104849838 | [+0.00797018595, +0.13411858521] | [-0.03138750162, +0.17347627279] | [-0.22712738723, +0.34874265280] | 10 |
| Step vs Residual base | +0.37337937938 | [+0.36104148573, +0.38572273536] | [+0.35334273757, +0.39342148352] | [-0.01979148097, +0.56778953516] | 16 |
| Step vs Online matrix | -0.04512172960 | [-0.05743465431, -0.03280433819] | [-0.06511916845, -0.02511982405] | [-0.30440228985, +0.09354501606] | 0 |
| Step vs Local matrix | -0.27699294746 | [-0.28929422308, -0.26468775676] | [-0.29697034136, -0.25701163849] | [-0.52017309258, -0.17081740885] | 0 |
| Step vs Retrieval64 | +2.13119887924 | [+2.11870144780, +2.14370595498] | [+2.11095559189, +2.15145181088] | [+1.96093297595, +2.34148784250] | 16 |
| Step vs Influence | +0.05920329209 | [+0.02232067690, +0.09611452049] | [-0.00070266863, +0.11913786602] | [-0.26024579821, +0.19759136982] | 14 |
| Step vs Shuffle matrix | +0.27306777271 | [+0.24960324645, +0.29656642734] | [+0.24156200727, +0.30460766652] | [-0.05941037536, +0.44091725506] | 16 |
| Step vs Diag matrix | +0.14236334630 | [+0.12043785295, +0.16428950317] | [+0.10675645704, +0.17797089909] | [-0.18963640999, +0.30448796594] | 16 |
| Step vs Nonnegative | +0.05832829180 | [+0.03104003713, +0.08563761787] | [+0.01400584570, +0.10267180931] | [-0.24785447158, +0.20247255459] | 16 |
| Step vs Transpose matrix | +0.06546400472 | [+0.02867316655, +0.10227899555] | [+0.00570848368, +0.12524367841] | [-0.24534966709, +0.20913042648] | 16 |
| Step vs Offdiag matrix | +0.24884309085 | [+0.21815254451, +0.27957348687] | [+0.19898975139, +0.29873628000] | [-0.12237017390, +0.41396816349] | 16 |
| Step vs Erased trace | +0.37337937938 | [+0.36104148573, +0.38572273536] | [+0.35334273757, +0.39342148352] | [-0.01979148097, +0.56778953516] | 16 |
| Step vs Short trace | +0.29166844454 | [+0.27761426832, +0.30573832470] | [+0.26884060392, +0.31451198910] | [-0.09246909263, +0.47552672199] | 16 |
| Step vs Flat delta | +0.54490160367 | [+0.53255201610, +0.55725706164] | [+0.52484777451, +0.56496130324] | [-0.03453601325, +0.84017691738] | 16 |
| Step vs Online delta | -1.26830498316 | [-1.28057413576, -1.25603427388] | [-1.28821024567, -1.24839816397] | [-1.77014134901, -0.77489856808] | 0 |
| Step vs Local delta | -0.67156703163 | [-0.68385208117, -0.65927900573] | [-0.69151307410, -0.65161801280] | [-1.48614252390, +0.01111194943] | 0 |
| Step vs Marginal delta | +2.60755284576 | [+2.49087869877, +2.72425562900] | [+2.41807507489, +2.79705925288] | [+2.31579511206, +3.04617999666] | 16 |
| Step vs Displacement | +0.51770680616 | [+0.45882221254, +0.57656710064] | [+0.42208706825, +0.61330224494] | [-0.04584855629, +0.79479843917] | 16 |
| Step vs Shuffle delta | +2.48406422215 | [+2.18706766064, +2.78140774211] | [+2.11123821959, +2.85723718316] | [+1.93539616896, +2.88965845271] | 16 |
| Step vs Unsigned delta | +0.38591210567 | [+0.33509434470, +0.43673937448] | [+0.30338209320, +0.46845162598] | [-0.16472972430, +0.65561943507] | 16 |
| Step vs High delta | +1.19292149955 | [+1.12330933455, +1.26245831435] | [+1.07989858766, +1.30586906124] | [+0.41857780545, +1.55228278602] | 16 |
| Step vs Low delta | +4.58471129066 | [+4.53324595973, +4.63618641379] | [+4.50119206747, +4.66824030604] | [+3.88094116256, +5.28591120799] | 16 |
| Step vs Zero delta | +1.41342253265 | [+1.23144003384, +1.59558280339] | [+1.11783086943, +1.70919196779] | [+0.75510054358, +1.80802733429] | 16 |
| Step vs Independence | +1.71285173013 | [+1.70040017699, +1.72531193230] | [+1.69266371117, +1.73304839811] | [+1.31109681129, +2.19795007146] | 16 |
| Step vs Online rank | +0.58242690273 | [+0.57007464397, +0.59478512117] | [+0.56236922680, +0.60249053834] | [+0.14135524564, +0.93521212801] | 16 |
| Step vs Local rank | +0.60761503576 | [+0.59526096132, +0.61997512980] | [+0.58755476035, +0.62768133077] | [+0.17302562137, +0.94528766390] | 16 |
| Step vs Fixed rank | +6.63979383344 | [+6.55995025635, +6.71965333498] | [+6.51020654740, +6.76939704393] | [+5.91651730774, +7.63616735502] | 16 |
| Step vs Copula | +1.66321286099 | [+1.63483976805, +1.69157759516] | [+1.61715229993, +1.70926506328] | [+1.26417507511, +2.13029839473] | 16 |
| Step vs Shuffle rank | +1.70215641461 | [+1.67782317385, +1.72648309976] | [+1.68011347849, +1.72419279511] | [+1.31126030116, +2.17930104362] | 16 |
| Step vs Transpose rank | +1.67071792054 | [+1.64358984387, +1.69785073408] | [+1.62667600132, +1.71476457663] | [+1.27292418156, +2.13674166186] | 16 |
| Step vs High rank | +1.81130515139 | [+1.79684041053, +1.82576472002] | [+1.78785001776, +1.83475511278] | [+1.36848164848, +2.29758043161] | 16 |
| Step vs Low rank | +1.76534541652 | [+1.74656530692, +1.78413280101] | [+1.73486993519, +1.79582817275] | [+1.37374090697, +2.23281470519] | 16 |
| Step vs Fixed independence | +7.98847104208 | [+7.97485374562, +8.00211191761] | [+7.96707697950, +8.00988868373] | [+7.35238629321, +9.16493368956] | 16 |
| Step vs Prefix | +0.42666944006 | [+0.41432800393, +0.43901646530] | [+0.40662752790, +0.44671694133] | [+0.19554160606, +0.66272811417] | 16 |
| Step vs Online event | -0.58293216936 | [-0.59522046844, -0.57064068305] | [-0.60288495109, -0.56297620040] | [-0.80520285352, -0.47032769751] | 0 |
| Step vs Local event | -0.80419502979 | [-0.81647564552, -0.79191175322] | [-0.82413131698, -0.78425608177] | [-0.95863585151, -0.65140738042] | 0 |
| Step vs Recency | +0.66021292149 | [+0.64785499684, +0.67257699088] | [+0.64014717279, +0.68028481492] | [+0.51193988066, +0.79083299173] | 16 |
| Step vs Novelty | -0.06610988780 | [-0.11413397590, -0.01805557046] | [-0.14410997900, +0.01192043264] | [-0.25154518315, +0.06167553061] | 4 |
| Step vs Shuffle event | +0.47603773012 | [+0.42606585038, +0.52601830712] | [+0.42699067935, +0.52509347815] | [+0.33725061574, +0.60269081909] | 16 |
| Step vs Private novelty | -0.11944897507 | [-0.15594373302, -0.08291820732] | [-0.17872731484, -0.06013462550] | [-0.30135230281, +0.03028400286] | 0 |
| Step vs Private returns | -0.46648541856 | [-0.50294040350, -0.43002230249] | [-0.52568963950, -0.40727306649] | [-0.70908177591, -0.36751285947] | 0 |
| Step vs Flat event | +1.57576261007 | [+1.48840759531, +1.66315854830] | [+1.43389088707, +1.71767525653] | [+1.11675683028, +1.87344256864] | 16 |
| Step vs Fair event | +0.34538470788 | [+0.33304864240, +0.35772616910] | [+0.32535080958, +0.36542400192] | [+0.19066431699, +0.47604628077] | 16 |
| Step vs Direct graph | +0.03640510803 | [+0.02408771668, +0.04872716004] | [+0.01640033699, +0.05641453974] | [-0.30537316760, +0.43249619757] | 16 |
| Step vs Online graph | -1.55492084889 | [-1.56718607621, -1.54265474677] | [-1.57480937702, -1.53503144596] | [-1.68868351559, -1.28222480541] | 0 |
| Step vs Local graph | -1.72455501736 | [-1.73681905738, -1.71229050611] | [-1.74443451603, -1.70467504746] | [-1.84883468767, -1.42847933548] | 0 |
| Step vs Uniform graph | -0.46786643887 | [-0.48015929849, -0.45557011828] | [-0.48782823191, -0.44790118486] | [-0.76183457853, -0.16677329583] | 0 |
| Step vs Links | -1.18144732745 | [-1.19639241495, -1.16650849316] | [-1.20570143599, -1.15719947212] | [-1.32429944685, -0.91267009122] | 0 |
| Step vs Rewired | -0.20529240499 | [-0.22931648226, -0.18124860669] | [-0.24431313578, -0.16625195316] | [-0.47334959602, -0.03675392718] | 0 |
| Step vs No bits | +0.14348351433 | [+0.10887470370, +0.17808107657] | [+0.08728274769, +0.19967303258] | [-0.07038509937, +0.34742172419] | 16 |
| Step vs No frequency | -0.95327949938 | [-0.97563117976, -0.93092562856] | [-0.98957277795, -0.91698403037] | [-1.11008505349, -0.62180168830] | 0 |
| Step vs No direct | -0.84025189613 | [-0.85265209739, -0.82784872692] | [-0.86038191155, -0.82011891275] | [-1.01107946462, -0.70417639089] | 0 |
| Step vs No reverse | -1.11734684439 | [-1.13443057965, -1.10027971079] | [-1.14507396470, -1.08963632573] | [-1.39175872509, -0.88210199977] | 0 |
| Step vs No peers | -1.18090759268 | [-1.19512030115, -1.16670016533] | [-1.20397192197, -1.15784854452] | [-1.32070358832, -0.93915012030] | 0 |
| Step vs Shuffle graph | -0.57230320689 | [-0.67393318158, -0.47079175979] | [-0.67912258276, -0.46560235861] | [-0.80829262552, -0.26886869912] | 0 |
| Step vs Empirical spectrum | +2.26964955693 | [+2.25713587097, +2.28217321657] | [+2.24938715104, +2.28992193650] | [+1.78762273268, +2.77000096128] | 16 |
| Step vs Online spectrum | -1.17056463258 | [-1.18283567476, -1.15829180120] | [-1.19047602570, -1.15065145026] | [-1.47394592127, -0.96685663901] | 0 |
| Step vs Local spectrum | -1.29228424668 | [-1.30455297849, -1.28001401524] | [-1.31218803804, -1.27237895569] | [-1.54555561372, -1.10778908981] | 0 |
| Step vs Neutral spectrum | -0.82996353420 | [-0.84224334814, -0.81768112073] | [-0.84989797182, -0.81002649706] | [-1.10470689279, -0.64476710142] | 0 |
| Step vs Spectrum | -0.97240721979 | [-0.99356706225, -0.95124507741] | [-1.00676439428, -0.93804774537] | [-1.25844592112, -0.79314304853] | 0 |
| Step vs Shuffle spectrum | -0.85843384951 | [-0.89663763116, -0.82021723191] | [-0.89342416037, -0.82343070271] | [-1.13397431577, -0.67693934581] | 0 |
| Step vs No movement | -1.04124196340 | [-1.06293843960, -1.01953880713] | [-1.07647132596, -1.00600592076] | [-1.33695822424, -0.86197174252] | 0 |
| Step vs No population | -0.95719819251 | [-0.97465255942, -0.93974778145] | [-0.98553451348, -0.92886582739] | [-1.24338313936, -0.79813232456] | 0 |
| Step vs No long | -1.01371706339 | [-1.03195686762, -0.99547658852] | [-1.04332985427, -0.98410360188] | [-1.30462178975, -0.82265614007] | 0 |
| Step vs No direct spectrum | -0.86885558685 | [-0.88911551114, -0.84859549820] | [-0.90175178931, -0.83595922003] | [-1.14125386330, -0.70940217564] | 0 |
| Step vs No bits spectrum | +1.21332884019 | [+1.18334873597, +1.24328667994] | [+1.16465591401, +1.26197950190] | [+0.90844634563, +1.50188770642] | 16 |
| Step vs Good turing | +1.31003246072 | [+1.29762044768, +1.32245216445] | [+1.28989408511, +1.33017852702] | [+0.97025647246, +1.69404951429] | 16 |
| Step vs Recency gaps | +5.21004201158 | [+5.19706192270, +5.22303906950] | [+5.18927887514, +5.23082211706] | [+4.78666873858, +5.74386489715] | 16 |
| Step vs Online gaps | -0.67131983868 | [-0.68360489697, -0.65903180345] | [-0.69126589971, -0.65137080072] | [-0.93370959301, -0.49189670743] | 0 |
| Step vs Local gaps | -0.79904433653 | [-0.81132511486, -0.78676088512] | [-0.81898099521, -0.77910500477] | [-1.07757030419, -0.63056835400] | 0 |
| Step vs Neutral gaps | -0.82996353420 | [-0.84224334814, -0.81768112073] | [-0.84989797182, -0.81002649706] | [-1.10470689279, -0.64476710142] | 0 |
| Step vs Gaps | -0.65252581281 | [-0.68647272997, -0.61857865935] | [-0.70765360923, -0.59739778010] | [-0.90517136157, -0.43073466748] | 0 |
| Step vs Rotated gaps | -0.62192646242 | [-0.65040468478, -0.59342012609] | [-0.66818168288, -0.57564312798] | [-0.86451252363, -0.41279202095] | 0 |
| Step vs No relative | -0.61357586583 | [-0.65018902072, -0.57696249060] | [-0.67303386771, -0.55411764360] | [-0.86573808065, -0.44973343345] | 0 |
| Step vs No spread | -0.72568299057 | [-0.75815251945, -0.69325638208] | [-0.77839736119, -0.67301154034] | [-0.97996254254, -0.49765921638] | 0 |
| Step vs No age gaps | -0.92908185988 | [-0.96367471362, -0.89448813769] | [-0.98525681766, -0.87290603365] | [-1.08145871508, -0.74910583607] | 0 |
| Step vs No direct gaps | -0.48220714687 | [-0.51648278149, -0.44793153849] | [-0.53786953141, -0.42654478857] | [-0.71256045758, -0.27593795906] | 0 |
| Step vs No bits gaps | +1.61968126978 | [+1.57270491719, +1.66666593682] | [+1.54339831595, +1.69597253806] | [+1.37389908384, +1.98488383100] | 16 |
| Step vs Frequency gaps | +2.34855775033 | [+2.33603456338, +2.36109109868] | [+2.32828426472, +2.36884139734] | [+1.86068094620, +2.85602787730] | 16 |
| Step vs Uniform analogy | -0.51528186623 | [-0.52757279980, -0.50298758449] | [-0.53523991007, -0.49532047422] | [-0.70698281064, -0.17591567663] | 0 |
| Step vs Online analogy | -1.38313900334 | [-1.39540629385, -1.37087042935] | [-1.40303733839, -1.36323938481] | [-1.65481659998, -0.98235323043] | 0 |
| Step vs Local analogy | -1.48394248937 | [-1.49620846418, -1.47167547090] | [-1.50383498877, -1.46404894631] | [-1.74441924878, -1.03407268686] | 0 |
| Step vs Copy analogy | -0.62586170263 | [-0.63814839918, -0.61357192098] | [-0.64581119828, -0.60590912189] | [-0.91673362230, -0.38047531667] | 0 |
| Step vs Analogy | -1.11271313063 | [-1.13925044905, -1.08618854608] | [-1.15579849409, -1.06964050104] | [-1.35619688606, -0.84097885092] | 0 |
| Step vs Displaced analogy | -1.05071731933 | [-1.07560316291, -1.02585788830] | [-1.09111666689, -1.01034438431] | [-1.29573085755, -0.82592624026] | 0 |
| Step vs No match | -1.13981376954 | [-1.16294185454, -1.11671127533] | [-1.17735697725, -1.10229615263] | [-1.37691779763, -0.87333349641] | 0 |
| Step vs No votes | -1.11893145759 | [-1.14472572650, -1.09315854969] | [-1.16080708145, -1.07707719474] | [-1.35646996139, -0.88505018364] | 0 |
| Step vs No support | -1.11219021187 | [-1.13606342581, -1.08832979464] | [-1.15094825948, -1.07344496098] | [-1.35310205413, -0.84084255790] | 0 |
| Step vs Xor analogy | -0.53249759955 | [-0.58493293144, -0.48006648912] | [-0.61765012248, -0.44734929808] | [-0.77168694979, -0.32632444565] | 0 |
| Step vs Add analogy | -0.96157573360 | [-0.97326559193, -0.94987934310] | [-0.98055002775, -0.94259490728] | [-1.18472276562, -0.74581214235] | 0 |
| Step vs Rotated analogy | -1.07898002596 | [-1.09998827237, -1.05798137063] | [-1.11308595765, -1.04488368535] | [-1.31353988154, -0.80703320428] | 0 |
| Step vs Bits analogy | +0.42666944006 | [+0.41432800393, +0.43901646530] | [+0.40662752790, +0.44671694133] | [+0.19554160606, +0.66272811417] | 16 |
| Step vs Position partial | +0.65879988376 | [+0.64644206358, +0.67116384531] | [+0.63873428289, +0.67887162599] | [+0.37471246221, +0.88331485980] | 16 |
| Step vs Online partial | -0.82278441491 | [-0.83506445028, -0.81050176294] | [-0.84271936632, -0.80284684689] | [-1.09776157561, -0.44732658698] | 0 |
| Step vs Local partial | -0.67638848313 | [-0.68867336249, -0.66410063889] | [-0.69633416406, -0.65643983732] | [-0.93193998667, -0.24824262683] | 0 |
| Step vs Half partial | -0.38378487844 | [-0.39608131464, -0.37148478123] | [-0.40375344352, -0.36381265235] | [-0.71817139083, -0.06146828059] | 0 |
| Step vs Partial | -0.55296980662 | [-0.57889142071, -0.52705401677] | [-0.59506264704, -0.51088279043] | [-0.79961665260, -0.23533016730] | 0 |
| Step vs Displaced partial | +2.22063756216 | [+2.20461691099, +2.23666032175] | [+2.19466588582, +2.24661134691] | [+1.84674619600, +2.61196165580] | 16 |
| Step vs No depth partial | -0.59252214366 | [-0.60834604536, -0.57672274806] | [-0.61820897228, -0.56685982114] | [-0.84643265526, -0.27477227649] | 0 |
| Step vs No count partial | -0.36760075611 | [-0.38644158127, -0.34877101873] | [-0.39819348513, -0.33701911486] | [-0.58468036840, -0.02119568010] | 0 |
| Step vs No disagreement | -0.48661443058 | [-0.51008213310, -0.46316168035] | [-0.52471953904, -0.44852427440] | [-0.78534597426, -0.16690276539] | 0 |
| Step vs Short partial | -0.55032635365 | [-0.58962041143, -0.51111164380] | [-0.61411342810, -0.48661862713] | [-0.88550819286, -0.22753964335] | 0 |
| Step vs Exact partial | -0.52128850439 | [-0.54385038928, -0.49873672086] | [-0.55792378045, -0.48466332969] | [-0.78005027506, -0.21603799108] | 0 |
| Step vs Raw partial | +0.48540590991 | [+0.39603867101, +0.57473264596] | [+0.34028739993, +0.63048391704] | [+0.08637692412, +0.79146213029] | 16 |
| Step vs Long partial | -0.24162416295 | [-0.25392711450, -0.22931721218] | [-0.26160453699, -0.22163978968] | [-0.79068775235, +0.23737745506] | 0 |
| Step vs Isotropic ridge | -0.62365678652 | [-0.63594356408, -0.61136691863] | [-0.64360644994, -0.60370403277] | [-0.69807075408, -0.55410474920] | 0 |
| Step vs Online ridge | -0.92819856616 | [-0.94047550166, -0.91591926486] | [-0.94812608963, -0.90826867688] | [-1.04530508820, -0.83063794024] | 0 |
| Step vs Local ridge | -0.72312893426 | [-0.73541219899, -0.71084281584] | [-0.74307113728, -0.70318387755] | [-0.89644612727, -0.57620795234] | 0 |
| Step vs Uniform ridge | -0.96536993487 | [-0.97764585483, -0.95309173754] | [-0.98529489864, -0.94544269373] | [-1.07023618664, -0.87784667451] | 0 |
| Step vs Ridge | -0.75986228897 | [-0.78487114383, -0.73485802849] | [-0.80047141437, -0.71925775796] | [-0.84755139743, -0.68024714409] | 0 |
| Step vs Displaced ridge | -0.08002698739 | [-0.11124370647, -0.04885427023] | [-0.13070888154, -0.02938909516] | [-0.20025194254, +0.06537764193] | 0 |
| Step vs Diagonal ridge | -0.27134526965 | [-0.30212315869, -0.24057457478] | [-0.32132569803, -0.22137203544] | [-0.33178257277, -0.21141093978] | 0 |
| Step vs No prefix ridge | +0.79523967339 | [+0.75487653368, +0.83560777603] | [+0.72969108696, +0.86079322274] | [+0.40113018458, +0.99462759023] | 16 |
| Step vs No past ridge | +0.37951009183 | [+0.34400251407, +0.41498393901] | [+0.32185720075, +0.43712925233] | [+0.12356630924, +0.58641685698] | 16 |
| Step vs No products ridge | -0.64361826849 | [-0.66906473105, -0.61819065662] | [-0.68493464798, -0.60232073970] | [-0.76808923341, -0.54372025262] | 0 |
| Step vs Shared ridge | -0.92088485668 | [-0.95910633693, -0.88267725201] | [-0.98294829968, -0.85883528925] | [-1.01310562944, -0.84908019348] | 0 |
| Step vs No second ridge | -0.74954305518 | [-0.77150084593, -0.72759329507] | [-0.78519587553, -0.71389826547] | [-0.82163481837, -0.65618256900] | 0 |
| Step vs No shrinkage ridge | -0.48363065150 | [-0.52387507156, -0.44341516711] | [-0.54897718503, -0.41831305364] | [-0.58853064018, -0.37868438082] | 0 |
| Step vs Raw feature | -0.00059045152 | [-0.01290579210, +0.01172946171] | [-0.02059187702, +0.01941554663] | [-0.16124010135, +0.11578866936] | 8 |
| Step vs Random feature | +0.03890564735 | [+0.02658811596, +0.05122784536] | [+0.01890064908, +0.05891531223] | [-0.01892850644, +0.13394207973] | 16 |
| Step vs Local feature | -0.16955195667 | [-0.18185843589, -0.15724130677] | [-0.18953848979, -0.14956125287] | [-0.27367620372, -0.06344150008] | 0 |
| Step vs Replay feature | -0.25403084829 | [-0.26633320782, -0.24172451906] | [-0.27401017378, -0.23404755310] | [-0.31947524213, -0.16674345782] | 0 |
| Step vs Feature | +0.07764563898 | [+0.03179477124, +0.12344102073] | [+0.00320157685, +0.15203421513] | [-0.00931854683, +0.19839007749] | 12 |
| Step vs Displaced feature | +0.00658142782 | [-0.02755394827, +0.04068666097] | [-0.04884471088, +0.06197742357] | [-0.07271313550, +0.11781171501] | 10 |
| Step vs Detached feature | +0.10944788466 | [+0.06796393467, +0.15092266830] | [+0.04208124584, +0.17680535713] | [+0.02629716183, +0.23475563952] | 14 |
| Step vs No prefix feature | +0.90807508389 | [+0.87951215935, +0.93665172663] | [+0.86168932718, +0.95447455881] | [+0.69032250712, +1.11155644524] | 16 |
| Step vs No past feature | +0.61565882070 | [+0.55747875753, +0.67385000532] | [+0.52117232544, +0.71015643741] | [+0.37144502215, +0.82995936116] | 16 |
| Step vs Linear feature | -0.05213199315 | [-0.11627205560, +0.01193037275] | [-0.15627061320, +0.05192893035] | [-0.08898985404, +0.00763870868] | 6 |
| Step vs No update feature | +7.98847104208 | [+7.97485374562, +8.00211191761] | [+7.96707697950, +8.00988868373] | [+7.35238629321, +9.16493368956] | 16 |
| Step vs Permuted feature | +0.45127445738 | [+0.41004551262, +0.49243452983] | [+0.38434114686, +0.51813889559] | [+0.28967392787, +0.61804776555] | 16 |
| Step vs Online feature | -0.09330604918 | [-0.10561642462, -0.08099132167] | [-0.11329922401, -0.07330852228] | [-0.14026983983, -0.00035204710] | 0 |
| Step vs Local step | -0.21171097093 | [-0.22401536831, -0.19940250319] | [-0.23169388722, -0.19172398427] | [-0.24953534953, -0.09352740728] | 0 |
| Step vs Replay step | +0.19218194166 | [+0.17985548040, +0.20451343419] | [+0.17216275018, +0.21220616441] | [+0.12634154597, +0.36417244292] | 16 |
| Step vs Online step | +0.03639325595 | [+0.02407586527, +0.04871530727] | [+0.01638848598, +0.05640268656] | [-0.00789105197, +0.16940269943] | 16 |
| Step vs Scrambled step | -0.05912815271 | [-0.06945072135, -0.04880410967] | [-0.07589231551, -0.04236251552] | [-0.06704038330, -0.04147012204] | 0 |
| Step vs Mean step | +0.15853879308 | [+0.12859871241, +0.18848077198] | [+0.10991590414, +0.20716358026] | [+0.07876109073, +0.26771310943] | 16 |
| Step vs Memoryless step | +0.04867117647 | [+0.03773787512, +0.05961556124] | [+0.03091217216, +0.06644126420] | [+0.02703183437, +0.07087771892] | 16 |
| Step vs Plain step | +0.14515527618 | [+0.11098600631, +0.17935528841] | [+0.08965520045, +0.20068609427] | [+0.07073960611, +0.26011960277] | 16 |
| Step vs Truncated step | +0.04904897063 | [+0.02252253211, +0.07556503234] | [+0.00597352477, +0.09211403968] | [+0.03451727792, +0.05777590784] | 14 |
| Step vs Erase step | +0.03820883893 | [+0.02440066809, +0.05202663872] | [+0.01578151000, +0.06064579681] | [+0.01386834271, +0.06972798198] | 16 |
| Step vs No momentum step | -0.04559181196 | [-0.05327427830, -0.03791005890] | [-0.05806779982, -0.03311653738] | [-0.05374298787, -0.02552906830] | 0 |
| Step vs No surprise step | +0.07919276544 | [+0.07174173775, +0.08665402944] | [+0.06708930009, +0.09130646710] | [+0.06368079141, +0.09561891233] | 16 |
| Step vs Fixed step | +0.03890564735 | [+0.02658811596, +0.05122784536] | [+0.01890064908, +0.05891531223] | [-0.01892850644, +0.13394207973] | 16 |

## Computation, memory and restart

The main screen used **1251.19 CPU seconds** and **394.22 elapsed seconds**. It included preparation, fitting, replay, scoring, the order subset fits and restart. The final invocation reused 0 seed checkpoints. CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. Earlier donor training, the order tabulation, independent checks and report generation are outside this receipt.

The sandbox ran 864 visits and compared 460,800 packets under two schedules. Restarting seed 16 after support byte 81 reproduced all 952 remaining predictions and synchronized state. This cost 132,864 of 44,369,664 total neuron steps.

One foreign policy occupies 16 bytes. The archive contains 1,224 primary policy digests, including Local. Public arrays occupy 7,255,368 bytes before compression, excluding temporary working memory and container overhead.

Each of 72 historical segments produced five policies with 4,718,592 scored predictions per training method across four optimization steps and 16 widths. A final evaluation before quantization adds 1,179,648 scored predictions per method. The five methods together use 29,491,200 historical width losses, including all opening bits. Replay and Online also train at six prefix lengths on both support and query. Across 18 fragments they take 432 and 108 additional optimizer steps respectively. An active recurrent policy needs 152 private states of 27 binary64 values each, or 32,832 bytes before input history, temporary storage, coefficients and mixture state.

The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference and storage are waived. This optimistic screen cannot establish retention or generalization at equal computing cost. The following counts include inherited controls. Terms count individual mixture contributions. Some rows are subsets of other rows.

The original 5,504-bit program charge is optimistic. The multipath sandbox worker declares 14,752 program bits. The Python judge prices the inherited controls separately.

| [Recorded work](../screen.py) | Count |
| --- | ---: |
| Native visits | 864 |
| Compared packets | 460,800 |
| External prices | 120,268,800 |
| Training segments | 72 |
| Training policies | 360 |
| Historical adam steps | 1,440 |
| Historical objective width ticks | 29,491,200 |
| Replay prefixes | 108 |
| Online prefixes | 108 |
| Replay adam steps | 432 |
| Online adam steps | 108 |
| Replay objective width ticks | 7,741,440 |
| Online objective width ticks | 3,096,576 |
| Prefix rebuild width ticks | 3,096,576 |
| Recipient segments | 18 |
| Primary policies | 1,224 |
| Alternate policies | 297 |
| Grid prices | 1,958,400 |
| Grid terms | 31,334,400 |
| Support policies | 81 |
| Transfer bytes per fit | 16 |
| Private state scalars | 4,104 |
| Paired intervention width ticks | 29,491,200 |
| Mean final width ticks | 230,400 |
| Fixed width ticks | 460,800 |
| Feature projections | 1,305 |
| Feature recipient width ticks | 30,873,600 |
| Feature prefix adam steps | 972 |
| Feature prefix objective width ticks | 17,031,168 |
| Feature prefix rebuild width ticks | 3,096,576 |
| Ridge fits | 1,260 |
| Ridge projections | 81 |
| Ridge full updates | 47,001,600 |
| Ridge diagonal updates | 7,833,600 |
| Ridge online prices | 7,833,600 |
| Ridge intervention terms | 95,846,400 |
| Partial panel fits | 81 |
| Partial removals | 216 |
| Partial prefix ticks | 460,800 |
| Partial intervention terms | 95,846,400 |
| Partial recipient suffix updates | 7,191,396 |
| Partial online prices | 7,774,236 |
| Analogy panel fits | 81 |
| Analogy removals | 216 |
| Analogy prefix ticks | 460,800 |
| Analogy intervention terms | 95,846,400 |
| Analogy recipient votes | 52,935,984 |
| Gaps panel fits | 81 |
| Gaps removals | 216 |
| Gaps prefix ticks | 460,800 |
| Gaps intervention terms | 88,473,600 |
| Spectrum panel fits | 81 |
| Spectrum removals | 216 |
| Spectrum prefix ticks | 460,800 |
| Spectrum intervention terms | 88,473,600 |
| Links panel fits | 81 |
| Links prefix ticks | 460,800 |
| Links intervention terms | 88,473,600 |
| Novelty fits | 81 |
| Novelty prefix ticks | 460,800 |
| Novelty intervention terms | 73,728,000 |
| Copula fits | 81 |
| Copula prefix ticks | 1,843,200 |
| Copula fixed terms | 1,843,200 |
| Copula intervention terms | 88,473,600 |
| Copula neutral codes | 460,800 |
| Displacement fits | 81 |
| Displacement prefix ticks | 921,600 |
| Displacement fixed terms | 1,843,200 |
| Displacement intervention terms | 103,219,200 |
| Influence base terms | 3,715,200 |
| Influence design entries | 7,372,800 |
| Influence online steps | 28,800 |
| Influence dot products | 3,715,200 |
| Influence retrieval | 1,805,760 |
| Branch width ticks | 921,600 |
| Branch bank codes | 14,745,600 |
| Branch terms | 14,745,600 |
| Branch scheduled parent ticks | 29,168,640 |
| Branch private terms | 460,800 |
| Branch fits | 288 |
| Branch permutations | 144 |
| Branch fit prices | 36,864 |
| Consolidation width ticks | 921,600 |
| Consolidation bank codes | 236,851,200 |
| Consolidation terms | 235,929,600 |
| Consolidation private terms | 7,372,800 |
| Consolidation fits | 288 |
| Consolidation permutations | 144 |
| Consolidation fit prices | 589,824 |
| Regime width ticks | 921,600 |
| Regime bank codes | 5,529,600 |
| Regime terms | 235,929,600 |
| Regime fixed terms | 2,764,800 |
| Regime private terms | 7,372,800 |
| Regime identity terms | 14,745,600 |
| Regime fits | 288 |
| Regime permutations | 144 |
| Regime fit prices | 589,824 |
| Age width ticks | 921,600 |
| Age areas | 41,472,000 |
| Age pooled ticks | 921,600 |
| Age terms | 235,929,600 |
| Age fixed terms | 2,764,800 |
| Age private terms | 7,372,800 |
| Age ablation terms | 44,236,800 |
| Age fits | 288 |
| Age permutations | 144 |
| Age fit prices | 589,824 |
| Merge width ticks | 921,600 |
| Merge bank codes | 4,608,000 |
| Merge private terms | 7,372,800 |
| Merge fitted terms | 88,473,600 |
| Merge fits | 288 |
| Merge permutations | 144 |
| Merge fit prices | 589,824 |
| Merge fresh ticks | 774,144 |
| Merge fresh max prices | 774,144 |
| Cause codes | 16,588,800 |
| Cause configurations | 66,355,200 |
| Cause background codes | 921,600 |
| Cause updates | 1,597,968 |
| Cause decisions | 2,142 |
| Cause gram products | 18,271,872 |
| Cause pairs | 364,536 |
| Cause private terms | 3,686,400 |
| Cause fitted terms | 117,964,800 |
| Cause fits | 288 |
| Cause permutations | 144 |
| Cause mask reads | 432 |
| Cause schedule checks | 186,624 |
| Inherited prices | 32,256,000 |
| Span likelihood terms | 549,090,432 |
| Span terms | 34,099,200 |
| Span fits | 144 |
| Recurrence bank | 235,929,600 |
| Recurrence terms | 140,544,000 |
| Recurrence fits | 288 |
| Channel codes | 6,451,200 |
| Top bank terms | 7,372,800 |
| Top reindexed | 46,006,272 |
| Top suffix codes | 115,200 |
| Graph edges | 23,713,488 |
| Graph padded | 31,539,744 |
| Graph fits | 144 |
| Graph private prices | 4,608,000 |
| Graph terms | 22,118,400 |

[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)
