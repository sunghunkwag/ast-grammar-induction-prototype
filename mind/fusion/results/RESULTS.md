# Causal generation of address programs

**Development result — all three methods failed.**

The [registered decision](../PLAN.md) requires three successive positive, nonshrinking savings in the same 12 or more of 16 seeds. Each cost averages raw bits per byte at 25, 100 and 200 bytes and then across six fixed public newcomers. Positive savings favor the later generation or the method under test. Brackets show two-sided 95% paired Student intervals over seeds. The gate also requires the 98⅓% lower bounds to be positive for three transitions and all ten final controls. This adjustment covers the three methods in this study only. Repeated use of development data makes these results exploratory.

| Method | Qualifying seeds | 1 → 2 | 2 → 3 | 3 → 4 | 1 → 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| pool | 0/16 | -0.01445 [-0.05073, +0.02183] | +0.01509 [-0.00586, +0.03603] | +0.00849 [-0.01285, +0.02983] | +0.00912 [-0.00710, +0.02535] |
| agree | 1/16 | -0.01819 [-0.05075, +0.01436] | +0.00218 [-0.00933, +0.01369] | +0.01532 [-0.01051, +0.04115] | -0.00069 [-0.02151, +0.02012] |
| residual | 0/16 | +0.01691 [-0.01645, +0.05027] | -0.01492 [-0.03714, +0.00729] | -0.01725 [-0.04951, +0.01501] | -0.01526 [-0.04670, +0.01619] |
| joint | 1/16 | +0.02939 [-0.00154, +0.06033] | +0.02554 [-0.01494, +0.06601] | +0.01482 [-0.01901, +0.04865] | +0.06975 [+0.01721, +0.12228] |
| transfer | 1/16 | +0.02885 [-0.00438, +0.06207] | +0.03010 [-0.01129, +0.07149] | +0.01816 [-0.01755, +0.05388] | +0.07711 [+0.02233, +0.13189] |
| solo_blend | 0/16 | -0.05500 [-0.12414, +0.01414] | -0.01101 [-0.05381, +0.03179] | +0.01397 [-0.06150, +0.08944] | -0.05204 [-0.17357, +0.06949] |
| solo_local | 0/16 | -0.14312 [-0.17624, -0.11000] | -0.07731 [-0.12366, -0.03097] | -0.07362 [-0.12022, -0.02701] | -0.29405 [-0.35455, -0.23356] |

## Starting addresses and later rewrites

These [secondary comparisons](../DIAGNOSTIC.md) replay generation 4 and keep the initial address program identical. The birth-only control applies the original local mutation scheme. The first 512 predictions match exactly within each pair. Of six generated trials per nonconstant slot, five have a full evaluation window before the end of the 200-byte visit. Promotions count switches to those challengers. Values are descriptive savings in bits per byte, with 96 visits per method.

| Method | Birth only vs joint | Added by rewrites | Total vs joint | Promotions |
| --- | ---: | ---: | ---: | ---: |
| pool | +0.36222 [+0.28986, +0.43459] | +0.01174 [+0.00272, +0.02075] | +0.37396 [+0.30144, +0.44649] | 1009/3360 |
| agree | +0.36735 [+0.29229, +0.44241] | +0.00626 [+0.00133, +0.01120] | +0.37362 [+0.29878, +0.44845] | 1040/3360 |
| residual | +0.32261 [+0.24494, +0.40028] | +0.01384 [+0.00094, +0.02674] | +0.33645 [+0.25991, +0.41299] | 1034/3360 |

## Learning curves and costs

Lower is better. All columns use bits per fresh byte. The matched and standalone columns price the 200-byte endpoint. The latter charges the necessary program, separates smaller controls and shares donor costs across six recipients. The fixed matched price includes 5,504 bits and 1/65,536 bit per neuron step. Dynamic memory is excluded. A transferred lag vector alone costs 2,048 bits, or 10.24 bits per byte at this length.

| Generation | Method | 25 | 100 | 200 | Learning cost | Matched | Standalone |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | pool | 7.17387 | 6.58067 | 6.56115 | 6.77190 | 34.13006 | 75.37256 |
| 1 | agree | 7.16181 | 6.57072 | 6.56015 | 6.76423 | 34.12906 | 75.37156 |
| 1 | residual | 7.23609 | 6.60952 | 6.58711 | 6.81091 | 34.15602 | 75.39852 |
| 1 | pool_frozen | 7.17387 | 6.58132 | 6.56617 | 6.77379 | 34.13508 | 75.37758 |
| 1 | agree_frozen | 7.16181 | 6.57162 | 6.56224 | 6.76522 | 34.13115 | 75.37365 |
| 1 | residual_frozen | 7.23609 | 6.61238 | 6.59001 | 6.81283 | 34.15892 | 75.40142 |
| 1 | recent | 7.36918 | 6.81744 | 6.70877 | 6.96513 | 34.27768 | 75.52018 |
| 1 | shuffle | 7.45478 | 7.02001 | 6.84540 | 7.10673 | 34.41431 | 75.65681 |
| 1 | uniform | 7.46250 | 7.01418 | 6.91675 | 7.13114 | 34.48565 | 50.12815 |
| 1 | local | 7.46250 | 6.94566 | 6.78700 | 7.06505 | 34.35590 | 49.99840 |
| 1 | joint | 7.41823 | 7.07233 | 7.02453 | 7.17170 | 34.59343 | 50.23593 |
| 1 | transfer | 7.44345 | 7.11762 | 7.10422 | 7.22176 | 34.67313 | 26.30992 |
| 1 | cold | 7.46800 | 7.21761 | 7.15109 | 7.27890 | 34.71999 | 14.83304 |
| 1 | solo | 8.05754 | 7.40504 | 7.14899 | 7.53719 | 34.71790 | 14.85345 |
| 1 | solo_blend | 7.99219 | 7.12344 | 6.92453 | 7.34672 | 34.49343 | 24.25343 |
| 1 | solo_local | 7.20463 | 6.56827 | 6.56269 | 6.77853 | 34.13160 | 23.89160 |
| 2 | pool | 7.20893 | 6.58332 | 6.56681 | 6.78635 | 34.18072 | 116.66572 |
| 2 | agree | 7.20570 | 6.57872 | 6.56284 | 6.78242 | 34.17674 | 116.66174 |
| 2 | residual | 7.22184 | 6.58598 | 6.57417 | 6.79400 | 34.18808 | 116.67308 |
| 2 | pool_frozen | 7.20893 | 6.58632 | 6.57511 | 6.79012 | 34.18901 | 116.67401 |
| 2 | agree_frozen | 7.20570 | 6.58134 | 6.56805 | 6.78503 | 34.18195 | 116.66695 |
| 2 | residual_frozen | 7.22184 | 6.58808 | 6.57638 | 6.79543 | 34.19029 | 116.67529 |
| 2 | recent | 7.36189 | 6.88889 | 6.74889 | 6.99989 | 34.36279 | 116.84779 |
| 2 | shuffle | 7.48035 | 7.05349 | 6.86347 | 7.13244 | 34.47737 | 116.96237 |
| 2 | uniform | 7.45504 | 7.00831 | 6.91356 | 7.12564 | 34.52747 | 76.05247 |
| 2 | local | 7.45504 | 6.93846 | 6.78233 | 7.05861 | 34.39624 | 75.92124 |
| 2 | joint | 7.40771 | 7.03274 | 6.98646 | 7.14230 | 34.60037 | 76.12537 |
| 2 | transfer | 7.43786 | 7.07573 | 7.06516 | 7.19292 | 34.67907 | 37.79461 |
| 2 | cold | 7.46800 | 7.21761 | 7.15109 | 7.27890 | 34.76499 | 14.83304 |
| 2 | solo | 8.37384 | 7.31774 | 7.11512 | 7.60223 | 34.72902 | 14.84207 |
| 2 | solo_blend | 8.24654 | 7.05894 | 6.89967 | 7.40172 | 34.51358 | 24.27358 |
| 2 | solo_local | 7.44680 | 6.67785 | 6.64030 | 6.92165 | 34.25420 | 24.01420 |
| 3 | pool | 7.18513 | 6.56859 | 6.56008 | 6.77127 | 34.21898 | 157.94648 |
| 3 | agree | 7.19598 | 6.57846 | 6.56627 | 6.78024 | 34.22518 | 157.95268 |
| 3 | residual | 7.23800 | 6.60385 | 6.58492 | 6.80892 | 34.24382 | 157.97132 |
| 3 | pool_frozen | 7.18513 | 6.56830 | 6.56194 | 6.77179 | 34.22085 | 157.94835 |
| 3 | agree_frozen | 7.19598 | 6.57911 | 6.56683 | 6.78064 | 34.22573 | 157.95323 |
| 3 | residual_frozen | 7.23800 | 6.60676 | 6.58920 | 6.81132 | 34.24811 | 157.97561 |
| 3 | recent | 7.28289 | 6.81283 | 6.69258 | 6.92943 | 34.35149 | 158.07899 |
| 3 | shuffle | 7.46778 | 7.03661 | 6.85156 | 7.11865 | 34.51046 | 158.23796 |
| 3 | uniform | 7.45358 | 7.00637 | 6.91294 | 7.12430 | 34.57184 | 101.97934 |
| 3 | local | 7.45358 | 6.93568 | 6.78103 | 7.05676 | 34.43993 | 101.84743 |
| 3 | joint | 7.39665 | 6.99827 | 6.95538 | 7.11676 | 34.61428 | 102.02178 |
| 3 | transfer | 7.42228 | 7.03807 | 7.02809 | 7.16281 | 34.68700 | 49.28130 |
| 3 | cold | 7.46800 | 7.21761 | 7.15109 | 7.27890 | 34.80999 | 14.83304 |
| 3 | solo | 8.47861 | 7.26902 | 7.08423 | 7.61062 | 34.74314 | 14.83368 |
| 3 | solo_blend | 8.32373 | 7.03589 | 6.87856 | 7.41273 | 34.53747 | 24.29747 |
| 3 | solo_local | 7.60287 | 6.72629 | 6.66773 | 6.99897 | 34.32664 | 24.08664 |
| 4 | pool | 7.16663 | 6.56391 | 6.55779 | 6.76278 | 34.26170 | 199.23170 |
| 4 | agree | 7.17314 | 6.56347 | 6.55814 | 6.76492 | 34.26205 | 199.23205 |
| 4 | residual | 7.26085 | 6.62234 | 6.59530 | 6.82617 | 34.29921 | 199.26921 |
| 4 | pool_frozen | 7.16663 | 6.56647 | 6.56401 | 6.76570 | 34.26792 | 199.23792 |
| 4 | agree_frozen | 7.17314 | 6.56482 | 6.56172 | 6.76656 | 34.26562 | 199.23562 |
| 4 | residual_frozen | 7.26085 | 6.62275 | 6.59676 | 6.82679 | 34.30066 | 199.27066 |
| 4 | recent | 7.33160 | 6.85009 | 6.72280 | 6.96816 | 34.42670 | 199.39670 |
| 4 | shuffle | 7.47355 | 7.04429 | 6.85956 | 7.12580 | 34.56347 | 199.53347 |
| 4 | uniform | 7.45546 | 7.00799 | 6.91410 | 7.12585 | 34.61800 | 127.90800 |
| 4 | local | 7.45546 | 6.93791 | 6.78277 | 7.05872 | 34.48668 | 127.77668 |
| 4 | joint | 7.39517 | 6.97892 | 6.93175 | 7.10195 | 34.63566 | 127.92566 |
| 4 | transfer | 7.42419 | 7.01269 | 6.99708 | 7.14465 | 34.70098 | 60.77403 |
| 4 | cold | 7.46800 | 7.21761 | 7.15109 | 7.27890 | 34.85499 | 14.83304 |
| 4 | solo | 8.45825 | 7.25829 | 7.04597 | 7.58751 | 34.74988 | 14.81793 |
| 4 | solo_blend | 8.31952 | 7.01663 | 6.86013 | 7.39876 | 34.56403 | 24.32403 |
| 4 | solo_local | 7.73507 | 6.78686 | 6.69582 | 7.07258 | 34.39973 | 24.15973 |

## Matched savings at generation 4, 200 bytes

Local clears the lag prior while preserving upstream transfer. Solo local uses only disclosed target history. Frozen keeps the birth prior fixed during proposals. Frozen contrasts are diagnostic.

| Method | Comparator | Comparator minus method | Adjusted lower | Wins |
| --- | --- | ---: | ---: | ---: |
| pool | recent | +0.16501 [+0.13208, +0.19793] | +0.12340 | 16/16 |
| pool | shuffle | +0.30177 [+0.26798, +0.33556] | +0.25906 | 16/16 |
| pool | uniform | +0.35630 [+0.29231, +0.42030] | +0.27543 | 16/16 |
| pool | local | +0.22498 [+0.19478, +0.25518] | +0.18681 | 16/16 |
| pool | joint | +0.37396 [+0.30144, +0.44649] | +0.28231 | 16/16 |
| pool | transfer | +0.43929 [+0.36152, +0.51705] | +0.34101 | 16/16 |
| pool | cold | +0.59330 [+0.56552, +0.62107] | +0.55819 | 16/16 |
| pool | solo | +0.48818 [+0.44191, +0.53445] | +0.42970 | 16/16 |
| pool | solo_blend | +0.30233 [+0.25743, +0.34724] | +0.24558 | 16/16 |
| pool | solo_local | +0.13803 [+0.09482, +0.18125] | +0.08342 | 15/16 |
| pool | pool_frozen | +0.00622 [+0.00013, +0.01230] | -0.00147 | 13/16 |
| agree | recent | +0.16466 [+0.13052, +0.19880] | +0.12151 | 16/16 |
| agree | shuffle | +0.30142 [+0.26530, +0.33754] | +0.25578 | 16/16 |
| agree | uniform | +0.35596 [+0.29018, +0.42174] | +0.27282 | 16/16 |
| agree | local | +0.22463 [+0.19177, +0.25750] | +0.18310 | 16/16 |
| agree | joint | +0.37362 [+0.29878, +0.44845] | +0.27904 | 16/16 |
| agree | transfer | +0.43894 [+0.35817, +0.51970] | +0.33687 | 16/16 |
| agree | cold | +0.59295 [+0.56275, +0.62315] | +0.55478 | 16/16 |
| agree | solo | +0.48783 [+0.43839, +0.53727] | +0.42535 | 16/16 |
| agree | solo_blend | +0.30199 [+0.25459, +0.34938] | +0.24209 | 16/16 |
| agree | solo_local | +0.13768 [+0.09370, +0.18167] | +0.08209 | 15/16 |
| agree | agree_frozen | +0.00358 [-0.00052, +0.00767] | -0.00160 | 10/16 |
| residual | recent | +0.12749 [+0.09475, +0.16024] | +0.08612 | 15/16 |
| residual | shuffle | +0.26426 [+0.22682, +0.30169] | +0.21695 | 16/16 |
| residual | uniform | +0.31879 [+0.24927, +0.38832] | +0.23092 | 16/16 |
| residual | local | +0.18747 [+0.15443, +0.22050] | +0.14572 | 16/16 |
| residual | joint | +0.33645 [+0.25991, +0.41299] | +0.23972 | 16/16 |
| residual | transfer | +0.40177 [+0.31914, +0.48440] | +0.29735 | 16/16 |
| residual | cold | +0.55578 [+0.52748, +0.58408] | +0.52002 | 16/16 |
| residual | solo | +0.45067 [+0.41337, +0.48797] | +0.40353 | 16/16 |
| residual | solo_blend | +0.26482 [+0.22056, +0.30909] | +0.20888 | 16/16 |
| residual | solo_local | +0.10052 [+0.06050, +0.14054] | +0.04995 | 14/16 |
| residual | residual_frozen | +0.00145 [-0.00526, +0.00817] | -0.00703 | 7/16 |

## Per-stream savings over prior joint trust at generation 4

| Stream | Pool | Agree | Residual |
| --- | ---: | ---: | ---: |
| source_code | +0.29651 [+0.23126, +0.36175] | +0.29188 [+0.23407, +0.34970] | +0.28920 [+0.22355, +0.35485] |
| machine_code | +0.30978 [+0.21103, +0.40854] | +0.30982 [+0.20837, +0.41127] | +0.17907 [+0.04012, +0.31802] |
| migration | +0.39918 [+0.26822, +0.53015] | +0.39170 [+0.25328, +0.53011] | +0.38345 [+0.23741, +0.52950] |
| employment | +0.32948 [+0.26046, +0.39850] | +0.34507 [+0.27788, +0.41226] | +0.30775 [+0.23940, +0.37611] |
| aviation | +0.79886 [+0.52132, +1.07639] | +0.79620 [+0.51646, +1.07594] | +0.78111 [+0.50709, +1.05513] |
| sonar | +0.10996 [+0.06489, +0.15502] | +0.10702 [+0.05638, +0.15766] | +0.07812 [+0.03945, +0.11678] |

## How the generated addresses changed

This descriptive check counts one bank per seed. All six recipients have the same birth before observing their private streams. The effective number of lags is the reciprocal of the sum of squared first-draw probabilities. Distance is total variation between successive first-draw distributions. Changed slots ignore tap order. Novel counts are out of 96 multi-tap slots per method and generation, relative to the same seed’s original joint birth.

| Method | Generation | Distinct distributions | Banks | Effective lags | Distance | Changed slots of 7 | Novel slots |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| pool | 1 | 1 | 16 | 13.66 | — | — | 96 |
| pool | 2 | 1 | 16 | 12.93 | 0.0800 | 6.38 | 96 |
| pool | 3 | 1 | 16 | 13.23 | 0.0325 | 5.00 | 96 |
| pool | 4 | 1 | 16 | 13.58 | 0.0265 | 5.19 | 96 |
| agree | 1 | 1 | 16 | 12.98 | — | — | 96 |
| agree | 2 | 1 | 16 | 12.29 | 0.0779 | 6.31 | 96 |
| agree | 3 | 1 | 16 | 12.54 | 0.0323 | 5.06 | 96 |
| agree | 4 | 1 | 16 | 12.83 | 0.0261 | 5.25 | 96 |
| residual | 1 | 16 | 16 | 12.67 | — | — | 96 |
| residual | 2 | 16 | 16 | 13.07 | 0.0914 | 6.06 | 96 |
| residual | 3 | 16 | 16 | 14.20 | 0.0534 | 5.62 | 96 |
| residual | 4 | 16 | 16 | 14.83 | 0.0411 | 5.25 | 96 |

## Familiar-data retention

The common donor continuation cost 5.99326, 5.95568, 5.94863, 5.92994 bits per byte in order from generation 1 to 4. The change was -0.06331 [-0.10982, -0.01681]. Positive values mean deterioration. These probes use the same first 200 bytes from each home, in isolates. They measure repeated exposure with the original donor network. They cannot establish long-term retention of the new generators or generalization to unseen examples.

| Stream | Generation 4 cost minus generation 1 |
| --- | ---: |
| speech | +0.10729 [-0.03974, +0.25432] |
| ecg | -0.30634 [-0.54048, -0.07220] |
| eeg | +0.05234 [-0.00602, +0.11070] |
| weather | +0.07022 [-0.00999, +0.15042] |
| microscopy | -0.26645 [-0.48779, -0.04511] |
| astronomy | -0.07242 [-0.16555, +0.02071] |
| seismogram | +0.03037 [+0.00442, +0.05632] |
| satellite | -0.19970 [-0.31821, -0.08120] |
| multilingual | +0.01488 [-0.08314, +0.11291] |

## Physical work

The original matched trajectories supplied joint, transfer and cold. The same solo execution supplied cyclic replay and the original replay blend. Each shared path counts once. Every arm was allocated 2,410,496 steps at the last endpoint. Historical compute increases across generations. The earlier checkpoints match fresh observations while solo replay spends its budget gradually. CPU times include judge work and are measured per stage. Four workers overlap.

| Stage | Neuron steps | CPU seconds | Sum of job seconds |
| --- | ---: | ---: | ---: |
| home | 37,748,736 | 74.45 | 95.94 |
| retention | 29,491,200 | 100.95 | 135.04 |
| pool | 19,660,800 | 70.62 | 95.89 |
| agree | 19,660,800 | 70.45 | 97.50 |
| residual | 19,660,800 | 66.94 | 90.40 |
| pool_frozen | 19,660,800 | 67.55 | 96.35 |
| agree_frozen | 19,660,800 | 68.78 | 97.41 |
| residual_frozen | 19,660,800 | 68.01 | 96.29 |
| recent | 19,660,800 | 74.68 | 98.81 |
| shuffle | 19,660,800 | 74.54 | 102.88 |
| uniform | 19,660,800 | 72.26 | 98.18 |
| local | 19,660,800 | 64.04 | 90.73 |
| joint | 19,660,800 | 56.31 | 79.93 |
| solo | 585,891,840 | 145.15 | 174.74 |
| solo_local | 585,891,840 | 150.68 | 177.27 |
| total | 1,455,292,416 | 1225.43 | 1627.36 |

Screening, calibration, supplementary intervention, restoration, timing, report generation and checkpoint I/O are separate from this table. The executable checks the same number of paired neuron steps, blocks, visits and synthesis calls. Equal counts do not imply identical wall time.

[Decision details](study.json) · [All targets](targets.csv) · [Births and trace hashes](traces.csv) · [Retention](retention.csv) · [State hashes and priors](states.csv) · [Work receipts](work.csv) · [Counterfactuals](intervention.csv)
