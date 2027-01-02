# Public pilot results

Charged growth wall **fail**. Paired endpoint controls **fail**. Overall pilot criterion **fail**.

0/16 seeds achieved three positive nonshrinking charged savings at 200 bytes. The minimum is 12. Mean shape **fail**. Three positive lower limits **fail**.

Each seed contributes one mean across six fixed public targets. The intervals describe seed variation on this panel only. A pass would still require fresh independent confirmation.

## Generation 4 at 200 bytes

Lower cumulative loss wins. Charged bits equal raw bits plus program bits plus steps divided by 65,536.

| Arm | Raw bits | Charged bits |
|---|---:|---:|
| full | 1177.09412 | 3411.87537 |
| scratch | 1174.61010 | 3409.39135 |
| frozen | 1175.61327 | 3410.39452 |
| swap | 1175.15994 | 3409.94119 |
| reset | 1173.66089 | 3408.44214 |
| core | 1336.58066 | 3571.36191 |
| replay | 1488.55604 | 3723.33729 |
| blend | 1334.55506 | 3569.33631 |
| ungated | 1176.71136 | 3411.49261 |

## Paired savings

Positive favors the second condition. Simultaneous one-sided 95% Bonferroni lower bounds cover 12 charged contrasts with 15 degrees of freedom (critical t = 3.03628). The last three compare consecutive generations of full.

| Comparison | Mean bits saved | Lower bound |
|---|---:|---:|
| scratch minus full | -2.484015 | -4.588135 |
| frozen minus full | -1.480850 | -2.939406 |
| swap minus full | -1.934183 | -3.380699 |
| reset minus full | -3.433233 | -5.377942 |
| core minus full | +159.486546 | +153.429828 |
| replay minus full | +311.461924 | +295.127812 |
| blend minus full | +157.460940 | +151.655464 |
| ungated minus full | -0.382755 | -2.459868 |
| scratch minus reset | +0.949219 | -1.356922 |
| G1 minus G2 | -5.918436 | -7.913366 |
| G2 minus G3 | -4.296141 | -5.950061 |
| G3 minus G4 | -6.228537 | -8.306272 |

The learned improver faces its frozen counterpart with the transferred task (swap minus full, **fail**) and with the initial task (scratch minus reset, **fail**). Each check requires a positive lower bound.

## Target breakdown

Descriptive generation 4 charged savings at 200 bytes. Positive favors full.

| Target | scratch | frozen | swap | reset | core | replay | blend | ungated |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| glass | -14.0059 | -3.8664 | -5.2346 | -6.9949 | +52.9366 | +221.5409 | +51.3381 | -1.5022 |
| license | +0.0865 | +1.0158 | +0.7135 | -6.4368 | +221.4337 | +306.6644 | +212.8721 | -0.6700 |
| ozone | -4.9825 | -0.2919 | -1.2372 | -4.0049 | +90.0575 | +189.7453 | +90.0409 | -0.5887 |
| penguins | +4.4056 | -0.4906 | -0.5039 | +3.2361 | +256.7590 | +329.7281 | +253.4517 | +1.1746 |
| photo | +4.0841 | -2.5673 | -1.3581 | +0.6191 | +111.7328 | +466.8630 | +120.0661 | +0.4968 |
| silver | -4.4920 | -2.6848 | -3.9847 | -7.0180 | +223.9996 | +354.2298 | +216.9966 | -1.2070 |

## Full learner trajectory

Each cell gives mean cumulative raw / charged bits. Prefixes overlap.

| Generation | 25 bytes | 100 bytes | 200 bytes |
|---|---:|---:|---:|
| 1 | 190.0149 / 2410.6125 | 654.1399 / 2875.0305 | 1174.1510 / 3395.4323 |
| 2 | 190.2336 / 2415.3312 | 654.7237 / 2880.1143 | 1175.5694 / 3401.3507 |
| 3 | 190.5975 / 2420.1952 | 654.6601 / 2884.5508 | 1175.3656 / 3405.6468 |
| 4 | 190.8884 / 2424.9861 | 655.2541 / 2889.6447 | 1177.0941 / 3411.8754 |

The separate three-prefix raw diagnostic averages each prefix's bits per byte equally. 0/16 seeds met the shape requirement. Aggregate shape **fail**. Mean adjacent savings in bits per byte were -0.0072264, -0.0043011, -0.0087396.

## Cumulative spend

Program bits / steps for one target. Ranges give minima and maxima across seeds and targets. Arms with identical ranges are grouped.

| Arms | Generation | 25 bytes | 100 bytes | 200 bytes |
|---|---:|---:|---:|---:|
| full, scratch, frozen, swap, reset, core, ungated | 1 | 2216 / 301312 | 2216 / 320512 | 2216 / 346112 |
| replay, blend | 1 | 2216 / 43264 | 2216 / 173056 | 2216 / 346112 |
| full, scratch, frozen, swap, reset, core, ungated | 2 | 2216 / 596224 | 2216 / 615424 | 2216 / 641024 |
| replay, blend | 2 | 2216 / 80128 | 2216 / 320512 | 2216 / 641024 |
| full, scratch, frozen, swap, reset, core, ungated | 3 | 2216 / 891136 | 2216 / 910336 | 2216 / 935936 |
| replay, blend | 3 | 2216 / 116992 | 2216 / 467968 | 2216 / 935936 |
| full, scratch, frozen, swap, reset, core, ungated | 4 | 2216 / 1186048 | 2216 / 1205248 | 2216 / 1230848 |
| replay, blend | 4 | 2216 / 153856 | 2216 / 615424 | 2216 / 1230848 |
