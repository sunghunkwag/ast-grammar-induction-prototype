# Public pilot results

Charged growth wall **fail**. Paired endpoint controls **fail**. Overall pilot criterion **fail**.

0/16 seeds achieved three positive nonshrinking charged savings at 200 bytes. The minimum is 12. Mean shape **fail**. Three positive lower limits **fail**.

Each seed contributes one mean across six fixed public targets. The intervals describe seed variation on this panel only. A pass would still require fresh independent confirmation.

## Generation 4 at 200 bytes

Lower cumulative loss wins. Charged bits equal raw bits plus program bits plus steps divided by 65,536.

| Arm | Raw bits | Charged bits |
|---|---:|---:|
| full | 1179.06993 | 3405.85118 |
| scratch | 1173.96384 | 3400.74509 |
| frozen | 1175.99895 | 3402.78020 |
| swap | 1175.90062 | 3402.68187 |
| reset | 1176.57084 | 3403.35209 |
| core | 1336.58066 | 3563.36191 |
| replay | 1488.55604 | 3715.33729 |
| blend | 1334.55506 | 3561.33631 |
| ungated | 1183.33209 | 3410.11334 |

## Paired savings

Positive favors the second condition. Simultaneous one-sided 95% Bonferroni lower bounds cover 12 charged contrasts with 15 degrees of freedom (critical t = 3.03628). The last three compare consecutive generations of full.

| Comparison | Mean bits saved | Lower bound |
|---|---:|---:|
| scratch minus full | -5.106096 | -10.917543 |
| frozen minus full | -3.070985 | -8.845073 |
| swap minus full | -3.169319 | -7.094529 |
| reset minus full | -2.499092 | -8.359398 |
| core minus full | +157.510729 | +152.011843 |
| replay minus full | +309.486108 | +290.594098 |
| blend minus full | +155.485123 | +149.298355 |
| ungated minus full | +4.262158 | -4.170616 |
| scratch minus reset | -2.607004 | -9.011126 |
| G1 minus G2 | -4.458522 | -9.392755 |
| G2 minus G3 | -2.655008 | -8.395705 |
| G3 minus G4 | -4.621394 | -9.582099 |

The learned improver faces its frozen counterpart with the transferred task (swap minus full, **fail**) and with the initial task (scratch minus reset, **fail**). Each check requires a positive lower bound.

## Target breakdown

Descriptive generation 4 charged savings at 200 bytes. Positive favors full.

| Target | scratch | frozen | swap | reset | core | replay | blend | ungated |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| glass | -0.4662 | +1.4833 | -2.0132 | -0.4119 | +67.7219 | +236.3262 | +66.1234 | +11.8793 |
| license | -11.5383 | -4.8691 | -1.5446 | -8.5780 | +214.2147 | +299.4454 | +205.6531 | +0.7489 |
| ozone | -6.3172 | +1.8827 | -1.6235 | -2.6639 | +92.5929 | +192.2807 | +92.5763 | +5.7232 |
| penguins | -7.4987 | -4.7308 | -4.3487 | -6.3069 | +248.9839 | +321.9530 | +245.6766 | +7.9632 |
| photo | -2.0792 | -12.3592 | -9.3477 | +5.4471 | +95.7263 | +450.8565 | +104.0596 | -5.0005 |
| silver | -2.7369 | +0.1673 | -0.1382 | -2.4810 | +225.8247 | +356.0549 | +218.8217 | +4.2589 |

## Full learner trajectory

Each cell gives mean cumulative raw / charged bits. Prefixes overlap.

| Generation | 25 bytes | 100 bytes | 200 bytes |
|---|---:|---:|---:|
| 1 | 190.4361 / 2403.0337 | 657.2453 / 2870.1359 | 1180.8350 / 3394.1163 |
| 2 | 190.6573 / 2407.7550 | 657.1567 / 2874.5473 | 1180.7935 / 3398.5748 |
| 3 | 190.3380 / 2411.9357 | 656.9265 / 2878.8171 | 1178.9485 / 3401.2298 |
| 4 | 190.4002 / 2416.4979 | 656.3407 / 2882.7313 | 1179.0699 / 3405.8512 |

The separate three-prefix raw diagnostic averages each prefix's bits per byte equally. 0/16 seeds met the shape requirement. Aggregate shape **fail**. Mean adjacent savings in bits per byte were -0.0025849, +0.0080992, +0.0009213.

## Cumulative spend

Program bits / steps for one target. Ranges give minima and maxima across seeds and targets. Arms with identical ranges are grouped.

| Arms | Generation | 25 bytes | 100 bytes | 200 bytes |
|---|---:|---:|---:|---:|
| full, scratch, frozen, swap, reset, core, ungated | 1 | 2208 / 301312 | 2208 / 320512 | 2208 / 346112 |
| replay, blend | 1 | 2208 / 43264 | 2208 / 173056 | 2208 / 346112 |
| full, scratch, frozen, swap, reset, core, ungated | 2 | 2208 / 596224 | 2208 / 615424 | 2208 / 641024 |
| replay, blend | 2 | 2208 / 80128 | 2208 / 320512 | 2208 / 641024 |
| full, scratch, frozen, swap, reset, core, ungated | 3 | 2208 / 891136 | 2208 / 910336 | 2208 / 935936 |
| replay, blend | 3 | 2208 / 116992 | 2208 / 467968 | 2208 / 935936 |
| full, scratch, frozen, swap, reset, core, ungated | 4 | 2208 / 1186048 | 2208 / 1205248 | 2208 / 1230848 |
| replay, blend | 4 | 2208 / 153856 | 2208 / 615424 | 2208 / 1230848 |
