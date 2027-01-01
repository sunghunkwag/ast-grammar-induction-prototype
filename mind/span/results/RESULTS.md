# Learning the dynamics of a group of changes

**Hindsight saved 0.000000%** of 959091.79 charged bits. The paired seed interval was [+0.00000, +0.00000] and the paired panel interval [+0.00000, +0.00000] percent. Dropping each home once gave [+0.000000, +0.000000] percent. The expanded class improved 0 of 144 queries for a total of 0.000 bits.

Earlier support selected Span on 0 of 144 visits and on 0 with the first six native options removed. The corresponding counts for Shuffle span were 0 and 0. Adding Span changed 0 query trajectories and saved +0.000000% of the original charge. At 200 bytes Span cost 5.378230 bits per byte, Static 5.383865, Refit 5.310799 and Local span 5.385143.

## What did the retrospective searches add?

The [registered search](../SCREEN.md) **missed the 2% threshold**. The reference takes the cheapest complete query from Base and the first fixed-width search. The expansion adds the four foreign strengths with online width averaging and the second fixed-width search, retaining free fallback. This saved 0.000000% relative to raw pooled loss.

The first search compares Static, Refit, Arrival, Reverse, Random and Independent in that order. The second compares Span at full, quarter, half and three-quarter strength. Each method has 32 widths from 2 through 33. Ties prefer the earlier method and then the smaller width. Both searches use the answers for the entire fragment. Neither result enters forward selection.

Without fallback the first search cost 5.092675 raw bits per byte and the second 5.340491. First minus second was -0.247816, with paired seed interval [-0.24852, -0.24712] and panel interval [-0.24895, -0.24668]. Dropping one home gave [-0.280964, -0.204095]. A negative difference favors the first search. The sets of methods differ, so this signed difference can disagree with the gate.

Each winner entry gives the method / width × number of visits across 16 seeds. Costs are means in raw bits per byte. Seeds eight apart reuse the same historical segments.

| Fragment | Home | Reference winners | Loss | Foreign winners | Loss | First minus second |
| --- | --- | --- | ---: | --- | ---: | ---: |
| Support | Speech | Reverse / 16 × 16 | 4.802182 | Quarter / 16 × 2, Half strength / 16 × 12, Three quarters / 16 × 2 | 5.226732 | -0.424551 |
| Support | ECG | Reverse / 16 × 16 | 2.867611 | Quarter / 16 × 16 | 3.146006 | -0.278395 |
| Support | EEG | Reverse / 16 × 16 | 4.241246 | Span / 16 × 12, Three quarters / 16 × 4 | 4.582468 | -0.341222 |
| Support | Weather | Reverse / 16 × 16 | 4.476405 | Span / 32 × 16 | 4.789897 | -0.313492 |
| Support | Microscopy | Reverse / 8 × 16 | 2.683486 | Quarter / 8 × 16 | 2.861738 | -0.178252 |
| Support | Astronomy | Reverse / 8 × 16 | 5.421786 | Span / 8 × 12, Three quarters / 8 × 4 | 5.649058 | -0.227272 |
| Support | Seismogram | Arrival / 4 × 16 | 8.007922 | Quarter / 2 × 16 | 8.025843 | -0.017921 |
| Support | Satellite | Reverse / 8 × 16 | 5.644148 | Span / 8 × 16 | 5.717149 | -0.073001 |
| Support | Multilingual | Refit / 8 × 16 | 6.705807 | Span / 8 × 16 | 6.817747 | -0.111940 |
| Query | Speech | Reverse / 16 × 16 | 4.703093 | Span / 16 × 4, Half strength / 16 × 2, Three quarters / 16 × 10 | 5.137670 | -0.434577 |
| Query | ECG | Reverse / 16 × 16 | 3.241205 | Span / 16 × 8, Half strength / 16 × 2, Three quarters / 16 × 6 | 3.838791 | -0.597586 |
| Query | EEG | Reverse / 16 × 16 | 4.152416 | Half strength / 16 × 8, Three quarters / 16 × 8 | 4.625197 | -0.472781 |
| Query | Weather | Reverse / 16 × 16 | 4.398532 | Quarter / 16 × 16 | 4.639589 | -0.241057 |
| Query | Microscopy | Reverse / 8 × 16 | 2.808607 | Quarter / 8 × 16 | 2.973351 | -0.164744 |
| Query | Astronomy | Reverse / 8 × 16 | 5.188252 | Quarter / 8 × 16 | 5.366900 | -0.178649 |
| Query | Seismogram | Refit / 2 × 16 | 7.968621 | Quarter / 2 × 16 | 8.019347 | -0.050727 |
| Query | Satellite | Refit / 8 × 16 | 5.737003 | Span / 8 × 16 | 5.844594 | -0.107590 |
| Query | Multilingual | Refit / 24 × 16 | 7.636348 | Span / 24 × 16 | 7.618981 | +0.017366 |

## Reading the controls

A change is a bit differing from the same position one group earlier, using zero when missing. Rank positions by decreasing historical change count before each group, breaking ties in arrival order. The span is the largest changed rank or zero. For a given positive span, the last rank in the span must change, earlier ranks change with probability one half and higher ranks stay fixed. Predictions condition on the group's observed prefix in arrival order. Each standalone method averages 32 widths using only earlier wire losses.

Static uses uniform quartiles with private ranks and a private span histogram. Refit learns transitions from earlier complete groups at each width. Arrival, Reverse and Random keep uniform quartiles and fix the position ordering. Independent shares a historical distribution with identical rows. Span learns the transition matrix from one 128-byte fragment per other home. Shuffle span permutes destination quartiles. Local span uses eight historical fragments of the destination. Random span learns foreign transitions with a fixed random rank order. Quarter, Half strength and Three quarters blend the indicated fraction of Span's quartile distribution with uniform before conditioning on the prefix. The [previous menu](../../edges/SCREEN.md) retains the native, recurrence and graph controls.

## Standalone adaptation over disjoint windows

Raw bits saved per byte by Span against each control, with no delayed blend. A positive difference favors Span. Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.

| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Static | First 25 | +0.012943 | [+0.01098, +0.01491] | [+0.00976, +0.01613] | [+0.00125, +0.02467] | 16 |
| Static | Next 75 | +0.007972 | [+0.00672, +0.00923] | [+0.00594, +0.01001] | [+0.00129, +0.01354] | 16 |
| Static | Last 100 | +0.002054 | [+0.00101, +0.00309] | [+0.00037, +0.00374] | [-0.01861, +0.01363] | 12 |
| Refit | First 25 | -0.032308 | [-0.03427, -0.03035] | [-0.03550, -0.02912] | [-0.04625, -0.00847] | 0 |
| Refit | Next 75 | -0.051102 | [-0.05235, -0.04985] | [-0.05314, -0.04907] | [-0.06134, -0.03753] | 0 |
| Refit | Last 100 | -0.088459 | [-0.08950, -0.08742] | [-0.09015, -0.08677] | [-0.10502, -0.06340] | 0 |
| Independent | First 25 | +0.072405 | [+0.07105, +0.07376] | [+0.07021, +0.07460] | [+0.06355, +0.08137] | 16 |
| Independent | Next 75 | +0.028935 | [+0.02824, +0.02963] | [+0.02780, +0.03007] | [+0.01954, +0.03501] | 16 |
| Independent | Last 100 | +0.030227 | [+0.02992, +0.03053] | [+0.02973, +0.03073] | [+0.01554, +0.03658] | 16 |
| Local span | First 25 | +0.002708 | [+0.00075, +0.00467] | [-0.00048, +0.00590] | [-0.00422, +0.01094] | 12 |
| Local span | Next 75 | +0.008124 | [+0.00687, +0.00938] | [+0.00609, +0.01016] | [-0.00031, +0.01228] | 16 |
| Local span | Last 100 | +0.007054 | [+0.00601, +0.00809] | [+0.00537, +0.00874] | [-0.00503, +0.01130] | 16 |
| Random span | First 25 | +0.376982 | [+0.37474, +0.37922] | [+0.37335, +0.38062] | [+0.20943, +0.46043] | 16 |
| Random span | Next 75 | +1.551235 | [+1.55028, +1.55219] | [+1.54969, +1.55278] | [+1.39063, +1.75113] | 16 |
| Random span | Last 100 | +1.510019 | [+1.50830, +1.51174] | [+1.50723, +1.51281] | [+1.22511, +1.70329] | 16 |

## What moved between homes?

Each matrix maps a distribution over the previous completed group's relative span to a distribution over the next group's relative span. Q1 is the lowest quartile of historical span mass. A tied span can occupy several quartiles. A receiver starts each fragment with uniform quartiles.

The first five fits average the 144 query matrices. Counts of distinct matrices compare stored binary64 entries. Diagonal mass is the mean of four diagonal entries. Dependence is the mean total variation distance between a row and its matrix's average row. This describes variation in the learned rule before consulting a private prefix. These diagnostics give all previous quartiles equal weight.

| Fit | Distinct matrices | Diagonal mass | Dependence |
| --- | ---: | ---: | ---: |
| Independent | 72 | 0.250000 | 0.000000 |
| Span | 72 | 0.316581 | 0.075423 |
| Shuffle span | 144 | 0.245177 | 0.075423 |
| Local span | 9 | 0.315603 | 0.076917 |
| Random span | 72 | 0.312230 | 0.069322 |

### Mean transition probabilities

R1 through R4 use nested histories and average the nine destination-specific matrices. These rounds are separate from the paired seed fits. Row sums can differ from one by rounding.

| Fit | Previous | Next Q1 | Next Q2 | Next Q3 | Next Q4 |
| --- | --- | ---: | ---: | ---: | ---: |
| Independent | Q1 | 0.183157 | 0.239878 | 0.269805 | 0.307160 |
| Independent | Q2 | 0.183157 | 0.239878 | 0.269805 | 0.307160 |
| Independent | Q3 | 0.183157 | 0.239878 | 0.269805 | 0.307160 |
| Independent | Q4 | 0.183157 | 0.239878 | 0.269805 | 0.307160 |
| Span | Q1 | 0.289625 | 0.251838 | 0.229269 | 0.229268 |
| Span | Q2 | 0.195705 | 0.288504 | 0.259692 | 0.256100 |
| Span | Q3 | 0.158165 | 0.238511 | 0.296558 | 0.306766 |
| Span | Q4 | 0.133078 | 0.197160 | 0.278127 | 0.391635 |
| Shuffle span | Q1 | 0.250267 | 0.245966 | 0.246127 | 0.257639 |
| Shuffle span | Q2 | 0.241697 | 0.252735 | 0.262104 | 0.243464 |
| Shuffle span | Q3 | 0.250711 | 0.257600 | 0.259869 | 0.231821 |
| Shuffle span | Q4 | 0.279932 | 0.251345 | 0.250887 | 0.217837 |
| Local span | Q1 | 0.285907 | 0.252188 | 0.230739 | 0.231166 |
| Local span | Q2 | 0.195540 | 0.288280 | 0.259821 | 0.256359 |
| Local span | Q3 | 0.158124 | 0.238577 | 0.296371 | 0.306929 |
| Local span | Q4 | 0.132953 | 0.196948 | 0.278244 | 0.391855 |
| Random span | Q1 | 0.283471 | 0.248271 | 0.231300 | 0.236958 |
| Random span | Q2 | 0.182730 | 0.279205 | 0.265152 | 0.272913 |
| Random span | Q3 | 0.161059 | 0.230857 | 0.295809 | 0.312275 |
| Random span | Q4 | 0.137700 | 0.196287 | 0.275577 | 0.390436 |
| R1 | Q1 | 0.300481 | 0.243225 | 0.226462 | 0.229832 |
| R1 | Q2 | 0.193390 | 0.287479 | 0.259283 | 0.259848 |
| R1 | Q3 | 0.154576 | 0.242813 | 0.295834 | 0.306777 |
| R1 | Q4 | 0.127904 | 0.197356 | 0.276384 | 0.398357 |
| R2 | Q1 | 0.297251 | 0.249393 | 0.228127 | 0.225229 |
| R2 | Q2 | 0.195185 | 0.288154 | 0.260956 | 0.255704 |
| R2 | Q3 | 0.157502 | 0.240220 | 0.297600 | 0.304678 |
| R2 | Q4 | 0.132226 | 0.196156 | 0.275495 | 0.396123 |
| R3 | Q1 | 0.291209 | 0.251106 | 0.229435 | 0.228250 |
| R3 | Q2 | 0.195583 | 0.288009 | 0.261092 | 0.255316 |
| R3 | Q3 | 0.157960 | 0.238752 | 0.297558 | 0.305731 |
| R3 | Q4 | 0.132440 | 0.196507 | 0.277869 | 0.393184 |
| R4 | Q1 | 0.289717 | 0.251850 | 0.229248 | 0.229185 |
| R4 | Q2 | 0.195722 | 0.288554 | 0.259663 | 0.256061 |
| R4 | Q3 | 0.158130 | 0.238495 | 0.296593 | 0.306782 |
| R4 | Q4 | 0.133005 | 0.197152 | 0.278134 | 0.391709 |

## Repeated predictions

Span matched a Base trajectory on 0 of 144 queries. A match requires the same digest of all 1,600 wire predictions. Among the 8,208 feasible query paths, 1,449 repeated an earlier path within their visit. Across support and query 2,898 of 16,416 feasible paths repeated. With both retrospective searches included, 2,898 of 16,992 repeated. The reference preserves earlier duplicates such as Marginal, XOR and Memory0. Choosing the minimum cannot improve the result by adding another copy of the same trajectory.

## Accumulating foreign observations

One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.

| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | Matrix movement | Changed forecasts | Savings | Drop one home |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 6.254438 | 5.501847 | 5.378809 | 5.711698 | — | — | — | — |
| R2 | 6.251528 | 5.500007 | 5.377129 | 5.709555 | 0.042594 | 10815 | +0.002143 | [+0.001908, +0.002565] |
| R3 | 6.253417 | 5.501358 | 5.378040 | 5.710938 | 0.023068 | 10314 | -0.001384 | [-0.001546, -0.001162] |
| R4 | 6.253397 | 5.501489 | 5.378141 | 5.711009 | 0.011937 | 10157 | -0.000071 | [-0.000138, -0.000018] |
| Static | 6.266518 | 5.510647 | 5.383865 | 5.720343 | — | — | — | — |
| Refit | 6.221266 | 5.455029 | 5.310799 | 5.662365 | — | — | — | — |
| Arrival | 6.980383 | 7.122051 | 7.105055 | 7.069163 | — | — | — | — |
| Reverse | 5.398119 | 5.132414 | 5.150439 | 5.226991 | — | — | — | — |
| Random | 6.649669 | 6.794387 | 6.780987 | 6.741681 | — | — | — | — |
| Local span | 6.256283 | 5.508202 | 5.385143 | 5.716542 | — | — | — | — |

Each round adds two earlier 128-byte fragments from every other home. Matrix movement sums absolute changes over all 16 entries and then averages over nine destinations. Forecast changes count differing wire codes out of 14,400 on the same nine queries. The last six controls stay fixed. These deterministic rounds cannot establish sustained learning across generations.

## Destination differences

The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.

| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Static | Refit | Arrival | Reverse | Random | Local span |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Speech | 0.00000 | +0.00000 | 6.10372 | 6.10047 | 6.10265 | 6.10292 | 6.10296 | 6.10596 | 7.59342 | 5.19975 | 7.46527 | 6.13339 |
| ECG | 0.00000 | +0.00000 | 4.99004 | 4.98606 | 4.98782 | 4.98770 | 4.98147 | 4.91644 | 7.71873 | 4.05635 | 6.99629 | 5.03730 |
| EEG | 0.00000 | +0.00000 | 5.12409 | 5.12194 | 5.12436 | 5.12457 | 5.14284 | 5.06771 | 6.69451 | 4.14310 | 6.75380 | 5.11254 |
| Weather | 0.00000 | +0.00000 | 5.23839 | 5.23606 | 5.23635 | 5.23685 | 5.22206 | 5.22157 | 6.34334 | 4.59089 | 6.36523 | 5.23166 |
| Microscopy | 0.00000 | +0.00000 | 2.91619 | 2.91508 | 2.91517 | 2.91470 | 2.88205 | 2.79958 | 4.17963 | 2.61313 | 3.23763 | 2.88833 |
| Astronomy | 0.00000 | +0.00000 | 5.58988 | 5.58643 | 5.58654 | 5.58677 | 5.56995 | 5.60474 | 8.04000 | 5.22994 | 7.58313 | 5.58079 |
| Seismogram | 0.00000 | +0.00000 | 8.13391 | 8.13370 | 8.13419 | 8.13415 | 8.15721 | 8.06314 | 8.14533 | 8.15398 | 8.16175 | 8.14746 |
| Satellite | 0.00000 | +0.00000 | 5.43720 | 5.43318 | 5.43513 | 5.43501 | 5.48475 | 5.30492 | 6.87689 | 5.09917 | 6.21129 | 5.44218 |
| Multilingual | 0.00000 | +0.00000 | 7.87185 | 7.87308 | 7.87623 | 7.87642 | 7.93979 | 7.87723 | 8.03061 | 7.95662 | 7.90073 | 7.87522 |

## Support-selected forecasts

Each entry gives cumulative query loss in raw bits per byte. Lower is better. The first cheapest trajectory over all 200 support bytes determines the choice for every query prefix. Native includes the original seven choices. Previous includes columns 0 through 43. Base adds the six methods through Independent. Full adds Span at full strength only. Null adds Shuffle span to Base. Restricted menus drop the first six native options and retain neutral. Neither fixed-width search enters a forward menu.

| Menu | 25 bytes | 100 bytes | 200 bytes |
| --- | ---: | ---: | ---: |
| Pool | 6.311434 | 5.915527 | 5.777892 |
| Delayed | 6.184535 | 5.688966 | 5.567891 |
| Transfer | 6.323633 | 5.981268 | 5.891558 |
| Cold | 6.739479 | 6.523819 | 6.427638 |
| Fresh0 | 6.716250 | 6.328988 | 6.060084 |
| Fresh14 | 6.583103 | 6.122286 | 5.875766 |
| Neutral | 8.000000 | 8.000000 | 8.000000 |
| Top4 | 6.566076 | 6.107123 | 5.929218 |
| Phase | 6.525117 | 6.386215 | 6.573883 |
| Shared | 6.307853 | 6.053226 | 5.948828 |
| Split | 6.193816 | 5.594773 | 5.504266 |
| Xor | 6.361073 | 5.719183 | 5.666685 |
| Sub | 6.280824 | 5.558703 | 5.478427 |
| Add | 6.554196 | 6.417828 | 6.484585 |
| Memory0 | 6.361073 | 5.719183 | 5.666685 |
| Memory1 | 6.669955 | 6.359182 | 6.439236 |
| Memory2 | 5.995845 | 5.517048 | 5.460941 |
| Memory3 | 6.626028 | 6.456441 | 6.492530 |
| Memory4 | 6.294409 | 5.564372 | 5.462737 |
| Memory5 | 6.709691 | 6.383061 | 6.463620 |
| Memory6 | 5.753209 | 5.240727 | 5.159242 |
| Memory7 | 6.507196 | 6.411133 | 6.484669 |
| Memory8 | 6.507196 | 6.411133 | 6.484669 |
| Memory9 | 5.753209 | 5.240727 | 5.159242 |
| Memory10 | 6.709691 | 6.383061 | 6.463620 |
| Memory11 | 6.294409 | 5.564372 | 5.462737 |
| Memory12 | 6.626028 | 6.456441 | 6.492530 |
| Memory13 | 5.995845 | 5.517048 | 5.460941 |
| Memory14 | 6.669955 | 6.359182 | 6.439236 |
| Memory15 | 6.361073 | 5.719183 | 5.666685 |
| Small private | 5.814173 | 5.242202 | 5.143760 |
| Small | 5.774618 | 5.232643 | 5.138937 |
| Uniform | 5.884036 | 5.550240 | 5.540841 |
| Private | 5.663761 | 5.220467 | 5.113451 |
| Adapt | 5.674388 | 5.210438 | 5.109324 |
| Marginal | 6.361073 | 5.719183 | 5.666685 |
| Winner | 6.272737 | 5.498841 | 5.222941 |
| Runner | 6.305512 | 5.662297 | 5.419806 |
| Nearest | 5.859418 | 5.294334 | 5.145599 |
| Half | 6.062814 | 5.375821 | 5.220567 |
| Matching | 6.496375 | 5.802106 | 5.662721 |
| Positive | 6.419686 | 5.535275 | 5.242866 |
| Online | 6.030832 | 5.375176 | 5.177254 |
| Graph | 6.019396 | 5.367352 | 5.171885 |
| Static | 6.266518 | 5.510647 | 5.383865 |
| Refit | 6.221266 | 5.455029 | 5.310799 |
| Arrival | 6.980383 | 7.122051 | 7.105055 |
| Reverse | 5.398119 | 5.132414 | 5.150439 |
| Random | 6.649669 | 6.794387 | 6.780987 |
| Independent | 6.325979 | 5.541234 | 5.413245 |
| Span | 6.253574 | 5.501432 | 5.378230 |
| Shuffle span | 6.296230 | 5.535498 | 5.412075 |
| Local span | 6.256283 | 5.508202 | 5.385143 |
| Random span | 6.630556 | 6.759104 | 6.762076 |
| Quarter | 6.258266 | 5.505141 | 5.377565 |
| Half strength | 6.252412 | 5.501962 | 5.375181 |
| Three quarters | 6.250917 | 5.500566 | 5.376124 |
| Native | 6.186259 | 5.689836 | 5.568750 |
| Previous | 5.631125 | 5.080109 | 4.951443 |
| Base | 5.512221 | 5.024345 | 4.919587 |
| Full | 5.512221 | 5.024345 | 4.919587 |
| Null | 5.512221 | 5.024345 | 4.919587 |
| Restricted base | 5.580773 | 5.001813 | 4.910151 |
| Restricted full | 5.580773 | 5.001813 | 4.910151 |
| Restricted null | 5.580773 | 5.001813 | 4.910151 |

## Matched savings in percent of the original charge

Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.

### Frozen on support

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins | Changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Null vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Restricted null vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 | 0 |
| Previous vs Native | +1.853674 | [+1.77871, +1.92846] | [+1.78212, +1.92504] | [+1.43033, +2.20057] | 16 | 114 |
| Full vs Pool | +2.577352 | [+2.52329, +2.63122] | [+2.51656, +2.63795] | [+2.17287, +2.91334] | 16 | 144 |
| Full vs Delayed | +1.946753 | [+1.86912, +2.02419] | [+1.87396, +2.01935] | [+1.53451, +2.20857] | 16 | 116 |
| Span vs Base | -1.377232 | [-1.39407, -1.36040] | [-1.39966, -1.35482] | [-1.57188, -1.16078] | 0 | 144 |
| Static vs Arrival | +5.168461 | [+5.16558, +5.17135] | [+5.16534, +5.17160] | [+4.43013, +5.87369] | 16 | 144 |
| Static vs Reverse | -0.700941 | [-0.70133, -0.70055] | [-0.70137, -0.70052] | [-0.82612, -0.55787] | 0 | 144 |
| Static vs Random | +4.195336 | [+4.19300, +4.19768] | [+4.19280, +4.19788] | [+3.56021, +4.76402] | 16 | 144 |
| Refit vs Static | +0.219404 | [+0.21928, +0.21953] | [+0.21927, +0.21954] | [+0.16673, +0.25547] | 16 | 144 |
| Independent vs Static | -0.088224 | [-0.09226, -0.08419] | [-0.09478, -0.08168] | [-0.10672, -0.05995] | 0 | 144 |
| Random span vs Random | +0.056788 | [+0.05113, +0.06243] | [+0.04761, +0.06596] | [+0.02307, +0.09101] | 16 | 144 |
| Base vs Previous | +0.095656 | [+0.07918, +0.11213] | [+0.06890, +0.12241] | [+0.00026, +0.10846] | 16 | 32 |
| Base vs Native | +1.949330 | [+1.87319, +2.02528] | [+1.87452, +2.02395] | [+1.53739, +2.21150] | 16 | 114 |
| Full vs Previous | +0.095656 | [+0.07918, +0.11213] | [+0.06890, +0.12241] | [+0.00026, +0.10846] | 16 | 32 |
| Full vs Native | +1.949330 | [+1.87319, +2.02528] | [+1.87452, +2.02395] | [+1.53739, +2.21150] | 16 | 114 |
| Null vs Previous | +0.095656 | [+0.07918, +0.11213] | [+0.06890, +0.12241] | [+0.00026, +0.10846] | 16 | 32 |
| Null vs Native | +1.949330 | [+1.87319, +2.02528] | [+1.87452, +2.02395] | [+1.53739, +2.21150] | 16 | 114 |
| Span vs Previous | -1.281575 | [-1.30798, -1.25520] | [-1.32150, -1.24167] | [-1.57162, -1.05274] | 0 | 144 |
| Span vs Native | +0.572099 | [+0.48780, +0.65619] | [+0.48143, +0.66257] | [+0.18445, +1.04093] | 16 | 144 |
| Span vs Pool | +1.200120 | [+1.14387, +1.25617] | [+1.13791, +1.26212] | [+0.81993, +1.66139] | 16 | 144 |
| Span vs Delayed | +0.569521 | [+0.48462, +0.65421] | [+0.48141, +0.65742] | [+0.18157, +1.04093] | 16 | 144 |
| Span vs Transfer | +1.541441 | [+1.45188, +1.63071] | [+1.44136, +1.64123] | [+1.12864, +1.83634] | 16 | 144 |
| Span vs Cold | +3.151203 | [+2.98443, +3.31803] | [+2.99787, +3.30459] | [+2.47925, +3.84212] | 16 | 144 |
| Span vs Fresh0 | +2.047498 | [+1.93087, +2.16408] | [+1.96203, +2.13291] | [+1.54969, +2.59646] | 16 | 144 |
| Span vs Fresh14 | +1.494021 | [+1.37574, +1.61219] | [+1.40845, +1.57948] | [+1.00970, +2.04141] | 16 | 144 |
| Span vs Neutral | +7.872757 | [+7.86789, +7.87764] | [+7.86690, +7.87862] | [+6.94883, +8.95879] | 16 | 144 |
| Span vs Top4 | +1.654529 | [+1.65119, +1.65787] | [+1.64921, +1.65984] | [+1.27846, +1.91757] | 16 | 144 |
| Span vs Phase | +3.590354 | [+3.58682, +3.59389] | [+3.58515, +3.59556] | [+2.61458, +4.24665] | 16 | 144 |
| Span vs Shared | +1.713415 | [+1.71007, +1.71676] | [+1.70811, +1.71872] | [+1.38751, +2.03696] | 16 | 144 |
| Span vs Split | +0.378466 | [+0.37506, +0.38187] | [+0.37294, +0.38399] | [-0.03048, +0.85862] | 16 | 144 |
| Span vs Xor | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 | 144 |
| Span vs Sub | +0.300874 | [+0.29746, +0.30429] | [+0.29533, +0.30641] | [+0.14930, +0.39453] | 16 | 144 |
| Span vs Add | +3.322207 | [+3.31872, +3.32570] | [+3.31700, +3.32741] | [+2.53618, +3.78156] | 16 | 144 |
| Span vs Memory0 | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 | 144 |
| Span vs Memory1 | +3.186032 | [+3.18256, +3.18950] | [+3.18083, +3.19124] | [+2.43462, +3.64290] | 16 | 144 |
| Span vs Memory2 | +0.248366 | [+0.24495, +0.25178] | [+0.24281, +0.25391] | [+0.07509, +0.37182] | 16 | 144 |
| Span vs Memory3 | +3.346064 | [+3.34257, +3.34956] | [+3.34086, +3.35127] | [+2.56955, +3.80906] | 16 | 144 |
| Span vs Memory4 | +0.253759 | [+0.25034, +0.25718] | [+0.24821, +0.25931] | [+0.09190, +0.35301] | 16 | 144 |
| Span vs Memory5 | +3.259252 | [+3.25577, +3.26273] | [+3.25405, +3.26446] | [+2.47883, +3.71215] | 16 | 144 |
| Span vs Memory6 | -0.657588 | [-0.66115, -0.65403] | [-0.66335, -0.65183] | [-0.90547, -0.44945] | 0 | 144 |
| Span vs Memory7 | +3.322458 | [+3.31897, +3.32595] | [+3.31725, +3.32767] | [+2.55268, +3.78186] | 16 | 144 |
| Span vs Memory8 | +3.322458 | [+3.31897, +3.32595] | [+3.31725, +3.32767] | [+2.55268, +3.78186] | 16 | 144 |
| Span vs Memory9 | -0.657588 | [-0.66115, -0.65403] | [-0.66335, -0.65183] | [-0.90547, -0.44945] | 0 | 144 |
| Span vs Memory10 | +3.259252 | [+3.25577, +3.26273] | [+3.25405, +3.26446] | [+2.47883, +3.71215] | 16 | 144 |
| Span vs Memory11 | +0.253759 | [+0.25034, +0.25718] | [+0.24821, +0.25931] | [+0.09190, +0.35301] | 16 | 144 |
| Span vs Memory12 | +3.346064 | [+3.34257, +3.34956] | [+3.34086, +3.35127] | [+2.56955, +3.80906] | 16 | 144 |
| Span vs Memory13 | +0.248366 | [+0.24495, +0.25178] | [+0.24281, +0.25391] | [+0.07509, +0.37182] | 16 | 144 |
| Span vs Memory14 | +3.186032 | [+3.18256, +3.18950] | [+3.18083, +3.19124] | [+2.43462, +3.64290] | 16 | 144 |
| Span vs Memory15 | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 | 144 |
| Span vs Small private | -0.704078 | [-0.70765, -0.70051] | [-0.70986, -0.69831] | [-0.96346, -0.50730] | 0 | 144 |
| Span vs Small | -0.718561 | [-0.72247, -0.71465] | [-0.72489, -0.71223] | [-0.97592, -0.51980] | 0 | 144 |
| Span vs Uniform | +0.488295 | [+0.48490, +0.49169] | [+0.48279, +0.49379] | [+0.24391, +0.63089] | 16 | 144 |
| Span vs Private | -0.795092 | [-0.79868, -0.79151] | [-0.80089, -0.78930] | [-1.01526, -0.61702] | 0 | 144 |
| Span vs Adapt | -0.807483 | [-0.81168, -0.80328] | [-0.81428, -0.80069] | [-1.03160, -0.62373] | 0 | 144 |
| Span vs Marginal | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 | 144 |
| Span vs Winner | -0.466309 | [-0.46983, -0.46279] | [-0.47202, -0.46060] | [-0.72565, -0.27872] | 0 | 144 |
| Span vs Runner | +0.124845 | [+0.12141, +0.12828] | [+0.11927, +0.13042] | [-0.14255, +0.29084] | 16 | 144 |
| Span vs Nearest | -0.698554 | [-0.70212, -0.69499] | [-0.70433, -0.69278] | [-0.91484, -0.52413] | 0 | 144 |
| Span vs Half | -0.473437 | [-0.47696, -0.46991] | [-0.47916, -0.46772] | [-0.62488, -0.39080] | 0 | 144 |
| Span vs Matching | +0.854280 | [+0.85091, +0.85764] | [+0.84885, +0.85971] | [+0.51213, +1.07497] | 16 | 144 |
| Span vs Positive | -0.406477 | [-0.40999, -0.40297] | [-0.41218, -0.40078] | [-0.65285, -0.22189] | 0 | 144 |
| Span vs Online | -0.603499 | [-0.60705, -0.59995] | [-0.60925, -0.59775] | [-0.75856, -0.45188] | 0 | 144 |
| Span vs Graph | -0.619621 | [-0.65622, -0.58303] | [-0.67905, -0.56019] | [-0.84044, -0.47695] | 0 | 144 |
| Span vs Static | +0.016919 | [+0.01347, +0.02037] | [+0.01132, +0.02252] | [-0.02088, +0.03533] | 16 | 144 |
| Span vs Refit | -0.202485 | [-0.20597, -0.19901] | [-0.20814, -0.19684] | [-0.23524, -0.15407] | 0 | 144 |
| Span vs Arrival | +5.185380 | [+5.18147, +5.18930] | [+5.18007, +5.19070] | [+4.44569, +5.90901] | 16 | 144 |
| Span vs Reverse | -0.684022 | [-0.68759, -0.68046] | [-0.68979, -0.67826] | [-0.82171, -0.54231] | 0 | 144 |
| Span vs Random | +4.212255 | [+4.20859, +4.21592] | [+4.20703, +4.21748] | [+3.57578, +4.79935] | 16 | 144 |
| Span vs Independent | +0.105143 | [+0.10384, +0.10645] | [+0.10302, +0.10726] | [+0.07551, +0.12007] | 16 | 144 |
| Span vs Shuffle span | +0.101631 | [+0.07228, +0.13099] | [+0.06669, +0.13658] | [+0.04694, +0.11985] | 15 | 135 |
| Span vs Local span | +0.020756 | [+0.01731, +0.02420] | [+0.01516, +0.02635] | [-0.00708, +0.02947] | 16 | 144 |
| Span vs Random span | +4.155467 | [+4.15097, +4.15998] | [+4.14872, +4.16223] | [+3.51824, +4.72085] | 16 | 144 |
| Span vs Quarter | -0.001999 | [-0.00493, +0.00092] | [-0.00675, +0.00275] | [-0.02867, +0.01379] | 8 | 144 |
| Span vs Half strength | -0.009158 | [-0.01141, -0.00691] | [-0.01281, -0.00551] | [-0.02571, +0.00146] | 0 | 144 |
| Span vs Three quarters | -0.006325 | [-0.00746, -0.00520] | [-0.00816, -0.00449] | [-0.01375, -0.00012] | 0 | 144 |

### Cheapest feasible path in hindsight

| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Full vs Null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Null vs Base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted full vs Restricted null | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Restricted null vs Restricted base | +0.000000 | [+0.00000, +0.00000] | [+0.00000, +0.00000] | [+0.00000, +0.00000] | 0 |
| Previous vs Native | +2.021201 | [+1.94179, +2.10042] | [+1.94404, +2.09817] | [+1.61783, +2.27794] | 16 |
| Full vs Pool | +2.721759 | [+2.66755, +2.77577] | [+2.66232, +2.78100] | [+2.33450, +3.06202] | 16 |
| Full vs Delayed | +2.091160 | [+2.00868, +2.17344] | [+2.00826, +2.17386] | [+1.69614, +2.35726] | 16 |
| Span vs Base | -1.521639 | [-1.52645, -1.51683] | [-1.52911, -1.51417] | [-1.67306, -1.28749] | 0 |
| Static vs Arrival | +5.168461 | [+5.16558, +5.17135] | [+5.16534, +5.17160] | [+4.43013, +5.87369] | 16 |
| Static vs Reverse | -0.700941 | [-0.70133, -0.70055] | [-0.70137, -0.70052] | [-0.82612, -0.55787] | 0 |
| Static vs Random | +4.195336 | [+4.19300, +4.19768] | [+4.19280, +4.19788] | [+3.56021, +4.76402] | 16 |
| Refit vs Static | +0.219404 | [+0.21928, +0.21953] | [+0.21927, +0.21954] | [+0.16673, +0.25547] | 16 |
| Independent vs Static | -0.088224 | [-0.09226, -0.08419] | [-0.09478, -0.08168] | [-0.10672, -0.05995] | 0 |
| Random span vs Random | +0.056788 | [+0.05113, +0.06243] | [+0.04761, +0.06596] | [+0.02307, +0.09101] | 16 |
| Base vs Previous | +0.068575 | [+0.06030, +0.07685] | [+0.06033, +0.07682] | [+0.03337, +0.07775] | 16 |
| Base vs Native | +2.089776 | [+2.00777, +2.17159] | [+2.00680, +2.17255] | [+1.69459, +2.35569] | 16 |
| Full vs Previous | +0.068575 | [+0.06030, +0.07685] | [+0.06033, +0.07682] | [+0.03337, +0.07775] | 16 |
| Full vs Native | +2.089776 | [+2.00777, +2.17159] | [+2.00680, +2.17255] | [+1.69459, +2.35569] | 16 |
| Null vs Previous | +0.068575 | [+0.06030, +0.07685] | [+0.06033, +0.07682] | [+0.03337, +0.07775] | 16 |
| Null vs Native | +2.089776 | [+2.00777, +2.17159] | [+2.00680, +2.17255] | [+1.69459, +2.35569] | 16 |
| Span vs Previous | -1.453064 | [-1.46365, -1.44249] | [-1.46644, -1.43970] | [-1.63969, -1.21003] | 0 |
| Span vs Native | +0.568137 | [+0.48375, +0.65232] | [+0.48007, +0.65600] | [+0.18002, +1.04093] | 16 |
| Span vs Pool | +1.200120 | [+1.14387, +1.25617] | [+1.13791, +1.26212] | [+0.81993, +1.66139] | 16 |
| Span vs Delayed | +0.569521 | [+0.48462, +0.65421] | [+0.48141, +0.65742] | [+0.18157, +1.04093] | 16 |
| Span vs Transfer | +1.541441 | [+1.45188, +1.63071] | [+1.44136, +1.64123] | [+1.12864, +1.83634] | 16 |
| Span vs Cold | +3.151203 | [+2.98443, +3.31803] | [+2.99787, +3.30459] | [+2.47925, +3.84212] | 16 |
| Span vs Fresh0 | +2.047498 | [+1.93087, +2.16408] | [+1.96203, +2.13291] | [+1.54969, +2.59646] | 16 |
| Span vs Fresh14 | +1.494021 | [+1.37574, +1.61219] | [+1.40845, +1.57948] | [+1.00970, +2.04141] | 16 |
| Span vs Neutral | +7.872757 | [+7.86789, +7.87764] | [+7.86690, +7.87862] | [+6.94883, +8.95879] | 16 |
| Span vs Top4 | +1.654529 | [+1.65119, +1.65787] | [+1.64921, +1.65984] | [+1.27846, +1.91757] | 16 |
| Span vs Phase | +3.590354 | [+3.58682, +3.59389] | [+3.58515, +3.59556] | [+2.61458, +4.24665] | 16 |
| Span vs Shared | +1.713415 | [+1.71007, +1.71676] | [+1.70811, +1.71872] | [+1.38751, +2.03696] | 16 |
| Span vs Split | +0.378466 | [+0.37506, +0.38187] | [+0.37294, +0.38399] | [-0.03048, +0.85862] | 16 |
| Span vs Xor | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 |
| Span vs Sub | +0.300874 | [+0.29746, +0.30429] | [+0.29533, +0.30641] | [+0.14930, +0.39453] | 16 |
| Span vs Add | +3.322207 | [+3.31872, +3.32570] | [+3.31700, +3.32741] | [+2.53618, +3.78156] | 16 |
| Span vs Memory0 | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 |
| Span vs Memory1 | +3.186032 | [+3.18256, +3.18950] | [+3.18083, +3.19124] | [+2.43462, +3.64290] | 16 |
| Span vs Memory2 | +0.248366 | [+0.24495, +0.25178] | [+0.24281, +0.25391] | [+0.07509, +0.37182] | 16 |
| Span vs Memory3 | +3.346064 | [+3.34257, +3.34956] | [+3.34086, +3.35127] | [+2.56955, +3.80906] | 16 |
| Span vs Memory4 | +0.253759 | [+0.25034, +0.25718] | [+0.24821, +0.25931] | [+0.09190, +0.35301] | 16 |
| Span vs Memory5 | +3.259252 | [+3.25577, +3.26273] | [+3.25405, +3.26446] | [+2.47883, +3.71215] | 16 |
| Span vs Memory6 | -0.657588 | [-0.66115, -0.65403] | [-0.66335, -0.65183] | [-0.90547, -0.44945] | 0 |
| Span vs Memory7 | +3.322458 | [+3.31897, +3.32595] | [+3.31725, +3.32767] | [+2.55268, +3.78186] | 16 |
| Span vs Memory8 | +3.322458 | [+3.31897, +3.32595] | [+3.31725, +3.32767] | [+2.55268, +3.78186] | 16 |
| Span vs Memory9 | -0.657588 | [-0.66115, -0.65403] | [-0.66335, -0.65183] | [-0.90547, -0.44945] | 0 |
| Span vs Memory10 | +3.259252 | [+3.25577, +3.26273] | [+3.25405, +3.26446] | [+2.47883, +3.71215] | 16 |
| Span vs Memory11 | +0.253759 | [+0.25034, +0.25718] | [+0.24821, +0.25931] | [+0.09190, +0.35301] | 16 |
| Span vs Memory12 | +3.346064 | [+3.34257, +3.34956] | [+3.34086, +3.35127] | [+2.56955, +3.80906] | 16 |
| Span vs Memory13 | +0.248366 | [+0.24495, +0.25178] | [+0.24281, +0.25391] | [+0.07509, +0.37182] | 16 |
| Span vs Memory14 | +3.186032 | [+3.18256, +3.18950] | [+3.18083, +3.19124] | [+2.43462, +3.64290] | 16 |
| Span vs Memory15 | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 |
| Span vs Small private | -0.704078 | [-0.70765, -0.70051] | [-0.70986, -0.69831] | [-0.96346, -0.50730] | 0 |
| Span vs Small | -0.718561 | [-0.72247, -0.71465] | [-0.72489, -0.71223] | [-0.97592, -0.51980] | 0 |
| Span vs Uniform | +0.488295 | [+0.48490, +0.49169] | [+0.48279, +0.49379] | [+0.24391, +0.63089] | 16 |
| Span vs Private | -0.795092 | [-0.79868, -0.79151] | [-0.80089, -0.78930] | [-1.01526, -0.61702] | 0 |
| Span vs Adapt | -0.807483 | [-0.81168, -0.80328] | [-0.81428, -0.80069] | [-1.03160, -0.62373] | 0 |
| Span vs Marginal | +0.866183 | [+0.86282, +0.86955] | [+0.86075, +0.87161] | [+0.58536, +1.00622] | 16 |
| Span vs Winner | -0.466309 | [-0.46983, -0.46279] | [-0.47202, -0.46060] | [-0.72565, -0.27872] | 0 |
| Span vs Runner | +0.124845 | [+0.12141, +0.12828] | [+0.11927, +0.13042] | [-0.14255, +0.29084] | 16 |
| Span vs Nearest | -0.698554 | [-0.70212, -0.69499] | [-0.70433, -0.69278] | [-0.91484, -0.52413] | 0 |
| Span vs Half | -0.473437 | [-0.47696, -0.46991] | [-0.47916, -0.46772] | [-0.62488, -0.39080] | 0 |
| Span vs Matching | +0.854280 | [+0.85091, +0.85764] | [+0.84885, +0.85971] | [+0.51213, +1.07497] | 16 |
| Span vs Positive | -0.406477 | [-0.40999, -0.40297] | [-0.41218, -0.40078] | [-0.65285, -0.22189] | 0 |
| Span vs Online | -0.603499 | [-0.60705, -0.59995] | [-0.60925, -0.59775] | [-0.75856, -0.45188] | 0 |
| Span vs Graph | -0.619621 | [-0.65622, -0.58303] | [-0.67905, -0.56019] | [-0.84044, -0.47695] | 0 |
| Span vs Static | +0.016919 | [+0.01347, +0.02037] | [+0.01132, +0.02252] | [-0.02088, +0.03533] | 16 |
| Span vs Refit | -0.202485 | [-0.20597, -0.19901] | [-0.20814, -0.19684] | [-0.23524, -0.15407] | 0 |
| Span vs Arrival | +5.185380 | [+5.18147, +5.18930] | [+5.18007, +5.19070] | [+4.44569, +5.90901] | 16 |
| Span vs Reverse | -0.684022 | [-0.68759, -0.68046] | [-0.68979, -0.67826] | [-0.82171, -0.54231] | 0 |
| Span vs Random | +4.212255 | [+4.20859, +4.21592] | [+4.20703, +4.21748] | [+3.57578, +4.79935] | 16 |
| Span vs Independent | +0.105143 | [+0.10384, +0.10645] | [+0.10302, +0.10726] | [+0.07551, +0.12007] | 16 |
| Span vs Shuffle span | +0.101631 | [+0.07228, +0.13099] | [+0.06669, +0.13658] | [+0.04694, +0.11985] | 15 |
| Span vs Local span | +0.020756 | [+0.01731, +0.02420] | [+0.01516, +0.02635] | [-0.00708, +0.02947] | 16 |
| Span vs Random span | +4.155467 | [+4.15097, +4.15998] | [+4.14872, +4.16223] | [+3.51824, +4.72085] | 16 |
| Span vs Quarter | -0.001999 | [-0.00493, +0.00092] | [-0.00675, +0.00275] | [-0.02867, +0.01379] | 8 |
| Span vs Half strength | -0.009158 | [-0.01141, -0.00691] | [-0.01281, -0.00551] | [-0.02571, +0.00146] | 0 |
| Span vs Three quarters | -0.006325 | [-0.00746, -0.00520] | [-0.00816, -0.00449] | [-0.01375, -0.00012] | 0 |

## Work and restart checks

The run used **329.88 CPU seconds** and **108.43 elapsed seconds** for historical fitting, controls, support, both searches, query evaluation, the four history rounds and the native restart. An input to one weighted forecast counts as one mixture term.

* The sandbox ran 864 native visits and compared 460,800 full packets across two schedules. Waking seed 16 after support byte 81 reproduced all 952 remaining packets and the synchronized state. Native work totaled 44,369,664 neuron steps including 132,864 restart steps.
* Across 72 historical segments with two layouts and 18 recipient fragments with four, the span calculation used 808,704 completed groups and 801,792 consecutive pairs. The two raw outcome likelihoods used 549,090,432 span and quartile contributions including discarded padding.
* The paired and growing fits used 468 transition fits and 144 column permutations. The history summary reconstructs another 36 fits. Each fit also computes the independent control. Offline verification and rendering perform additional calculations.
* Private and fixed-order forecasts generated 4,608,000 width predictions. The historical fits and their controls generated 117,964,800. Growing histories generated 1,843,200 width predictions and 57,600 final prices. The two searches used 147,456,000 width prices and independently repriced 921,600 winning predictions. The judge priced 23,961,600 external outputs across all paired fragments.
* The [graph control](../../edges/results/RESULTS.md) considered 23,713,488 eligible edges in 31,539,744 vectorized slots, priced 4,608,000 actions privately, and used 144 fits and 22,118,400 mixture terms. The [recurrence controls](../../carry/results/RESULTS.md) used 235,929,600 width predictions, 140,544,000 rule mixture terms and 288 prior fits. Both reused their original historical prices. Original training and [G4 donor training](../../coupled/README.md) are separate from this run.
* The channel controls used 6,451,200 forecasts. The ranked control used 7,372,800 lag forecasts, 46,006,272 reindexed entries and 115,200 suffix predictions.
* One matrix uses 128 bytes in binary64. The stored historical counts, matrices and search grids use 1,511,424 bytes before compression. A 1,600-tick bank of joint likelihoods for one layout uses 3,276,800 bytes before other state and temporary arrays.
* Each query contributes raw pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step to the denominator. Extra fitting, support, search, storage and evaluation are free at this exploratory gate. These comparisons cannot establish equal-compute superiority, retention or transfer to unseen domains.

[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)
