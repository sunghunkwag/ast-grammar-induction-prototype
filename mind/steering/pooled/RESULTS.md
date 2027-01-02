# Public pilot results

Charged growth wall **fail**. Paired endpoint controls **fail**. Overall pilot criterion **fail**.

0/16 seeds achieved three positive nonshrinking charged savings at 200 bytes. The minimum is 12. Mean shape **fail**. Three positive lower limits **fail**.

Each seed contributes one mean across six fixed public targets. The intervals describe seed variation on this panel only. A pass would still require fresh independent confirmation.

## Generation 4 at 200 bytes

Lower cumulative loss wins. Charged bits equal raw bits plus program bits plus steps divided by 65,536.

| Arm | Raw bits | Charged bits |
|---|---:|---:|
| full | 1176.96943 | 3403.75068 |
| scratch | 1174.61010 | 3401.39135 |
| frozen | 1175.61327 | 3402.39452 |
| swap | 1175.15994 | 3401.94119 |
| reset | 1173.15153 | 3399.93278 |
| core | 1336.58066 | 3563.36191 |
| replay | 1488.55604 | 3715.33729 |
| blend | 1334.55506 | 3561.33631 |
| ungated | 1176.33641 | 3403.11766 |

## Paired savings

Positive favors the second condition. Simultaneous one-sided 95% Bonferroni lower bounds cover 12 charged contrasts with 15 degrees of freedom (critical t = 3.03628). The last three compare consecutive generations of full.

| Comparison | Mean bits saved | Lower bound |
|---|---:|---:|
| scratch minus full | -2.359322 | -4.435476 |
| frozen minus full | -1.356158 | -2.737329 |
| swap minus full | -1.809490 | -3.246131 |
| reset minus full | -3.817894 | -5.290557 |
| core minus full | +159.611238 | +153.665849 |
| replay minus full | +311.586617 | +295.223664 |
| blend minus full | +157.585632 | +151.840688 |
| ungated minus full | -0.633011 | -2.464745 |
| scratch minus reset | +1.458572 | -0.186010 |
| G1 minus G2 | -6.567452 | -8.157955 |
| G2 minus G3 | -4.749011 | -6.100369 |
| G3 minus G4 | -6.512126 | -8.217280 |

The learned improver faces its frozen counterpart with the transferred task (swap minus full, **fail**) and with the initial task (scratch minus reset, **fail**). Each check requires a positive lower bound.

## Target breakdown

Descriptive generation 4 charged savings at 200 bytes. Positive favors full.

| Target | scratch | frozen | swap | reset | core | replay | blend | ungated |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| glass | -13.7757 | -3.6361 | -5.0043 | -7.2116 | +53.1668 | +221.7712 | +51.5684 | -1.8377 |
| license | -0.4949 | +0.4343 | +0.1320 | -7.0597 | +220.8523 | +306.0829 | +212.2906 | -0.6452 |
| ozone | -5.1722 | -0.4816 | -1.4269 | -4.8222 | +89.8678 | +189.5557 | +89.8513 | -0.8520 |
| penguins | +4.3121 | -0.5841 | -0.5975 | +2.7584 | +256.6655 | +329.6345 | +253.3582 | +0.6718 |
| photo | +6.0263 | -0.6252 | +0.5840 | +0.6456 | +113.6749 | +468.8051 | +122.0083 | +0.3275 |
| silver | -5.0515 | -3.2443 | -4.5442 | -7.2179 | +223.4401 | +353.6703 | +216.4371 | -1.4624 |

## Full learner trajectory

Each cell gives mean cumulative raw / charged bits. Prefixes overlap.

| Generation | 25 bytes | 100 bytes | 200 bytes |
|---|---:|---:|---:|
| 1 | 190.7328 / 2403.3304 | 653.6793 / 2866.5700 | 1172.6408 / 3385.9221 |
| 2 | 190.8854 / 2407.9830 | 654.5785 / 2871.9691 | 1174.7083 / 3392.4895 |
| 3 | 190.9272 / 2412.5249 | 654.6009 / 2876.4916 | 1174.9573 / 3397.2385 |
| 4 | 191.0797 / 2417.1774 | 655.3365 / 2881.7272 | 1176.9694 / 3403.7507 |

The separate three-prefix raw diagnostic averages each prefix's bits per byte equally. 0/16 seeds met the shape requirement. Aggregate shape **fail**. Mean adjacent savings in bits per byte were -0.0084776, -0.0010480, -0.0078387.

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
