# What limits recursive prediction?

Even with free choice after disclosure, the atom ceiling is **0.23217429%** of the charged budget on this sample. The deep conditional model missed the [depth test](../DIAGNOSTIC.md). Both diagnostics use the spent queries. Only the original [screen](../SCREEN.md) can decide eligibility.

## How often would perfect switches need to occur?

Give the judge every answer. For each 32-bit root choose one terminal, allow one split at any 8-bit boundary, permit independent choices for all four atoms, or allow a new choice every bit. The terminal states evolve on disclosed bits independently of the choices. Any grammar distribution fixed at root start gives a convex combination of assignment probabilities. Its likelihood cannot exceed the atom optimum. Changing that distribution between roots is allowed. Changing terminal information or adapting the assignment law inside an atom falls outside this argument.

Each outcome has probability at least 1/64. Nearest rounding on a 65,536-unit wire can increase likelihood by at most 2,049/2,048 per bit. The judge uses two exact product calculations, floors each 1,600-bit query price once, deducts another millionth of a bit and allows free whole-query fallback to the best of the 351 earlier paths. All values are upper bounds on savings. They include the full original denominator.

| Omitted | Price | Root | One split | Atom | Bit |
| --- | --- | ---: | ---: | ---: | ---: |
| None | Ideal | 0.00000000% | 0.03117071% | 0.22717222% | 6.79060495% |
| None | Wire | 0.00000000% | 0.03283807% | 0.23217429% | 6.80561118% |
| Speech | Ideal | 0.00000000% | 0.03529093% | 0.25720035% | 6.41643946% |
| Speech | Wire | 0.00000000% | 0.03717868% | 0.26286361% | 6.43154149% |
| ECG | Ideal | 0.00000000% | 0.03495836% | 0.25477657% | 7.12417197% |
| ECG | Wire | 0.00000000% | 0.03682832% | 0.26038646% | 7.13913168% |
| EEG | Ideal | 0.00000000% | 0.03501743% | 0.25520707% | 6.94031273% |
| EEG | Wire | 0.00000000% | 0.03689055% | 0.26082645% | 6.95342460% |
| Weather | Ideal | 0.00000000% | 0.03494309% | 0.25235447% | 6.80824929% |
| Weather | Wire | 0.00000000% | 0.03681224% | 0.25609277% | 6.82320247% |
| Microscopy | Ideal | 0.00000000% | 0.03487159% | 0.25414417% | 7.59684736% |
| Microscopy | Wire | 0.00000000% | 0.03673691% | 0.25974014% | 7.61363527% |
| Astronomy | Ideal | 0.00000000% | 0.03506875% | 0.25558110% | 6.72073884% |
| Astronomy | Wire | 0.00000000% | 0.03694462% | 0.26120871% | 6.73574580% |
| Seismogram | Ideal | 0.00000000% | 0.03535136% | 0.19085908% | 6.00833666% |
| Seismogram | Wire | 0.00000000% | 0.03724234% | 0.19464105% | 6.02346455% |
| Satellite | Ideal | 0.00000000% | 0.00000000% | 0.06865800% | 6.51599053% |
| Satellite | Wire | 0.00000000% | 0.00000000% | 0.07241472% | 6.53101741% |
| Multilingual | Ideal | 0.00000000% | 0.03499254% | 0.25502566% | 6.96910070% |
| Multilingual | Wire | 0.00000000% | 0.03686433% | 0.26064104% | 6.98407504% |

### Wire price floors in bits per query before the allowance

| Home | Root | One split | Atom | Bit |
| --- | ---: | ---: | ---: | ---: |
| Speech | 1502 | 1383 | 1297 | 531 |
| ECG | 1019 | 902 | 856 | 398 |
| EEG | 1011 | 880 | 840 | 424 |
| Weather | 971 | 858 | 801 | 372 |
| Microscopy | 719 | 612 | 582 | 347 |
| Astronomy | 1169 | 1045 | 974 | 428 |
| Seismogram | 1594 | 1475 | 1401 | 541 |
| Satellite | 1170 | 1043 | 962 | 458 |
| Multilingual | 921 | 819 | 785 | 411 |

## Where the grammar places probability

One leaf uses a single terminal. Two use one split. Three and four require recursive splitting. Count leaves even when neighboring leaves emit the same terminal. The prior is fixed from historical training. The posterior uses a whole disclosed root and never enters a forecast here. Means give equal weight to homes and fitted panels.

| Fit | Mass | One | Two | Three | Four |
| --- | --- | ---: | ---: | ---: | ---: |
| Paired | Prior | 30.87023% | 27.02060% | 26.74632% | 15.36286% |
| Paired | Posterior | 32.05309% | 26.36436% | 25.91029% | 15.67225% |
| Final | Prior | 30.90278% | 26.84861% | 26.79393% | 15.45467% |
| Final | Posterior | 32.17973% | 26.20618% | 25.88389% | 15.73019% |

## Is depth useful with the same fitted probabilities?

Condition the same grammar on an allowed number of leaves before each root. Divide the exact realized mass by the corresponding prior probability. These ideal lengths in bits per byte omit wire rounding. Conditioning the entire tree changes the distribution differently from deleting actions in [Flat or Leaf](RESULTS.md). Positive savings mean the conditioned prediction costs less than the original mixture. Descriptive Student 95% intervals use nine paired home means. The eight historical panels occur twice among the 16 seeds and the homes share training data.

| Fit | Leaves | Loss | Savings | Home 95% |
| --- | --- | ---: | ---: | ---: |
| Paired | One | 5.9671734 | -0.1136130 | [-0.1402920, -0.0869340] |
| Paired | Two | 5.8822409 | -0.0286806 | [-0.0455977, -0.0117634] |
| Paired | Three | 5.8998553 | -0.0462950 | [-0.0714817, -0.0211083] |
| Paired | Four | 5.9416312 | -0.0880709 | [-0.1499150, -0.0262268] |
| Paired | One or two | 5.8781700 | -0.0246097 | [-0.0468618, -0.0023576] |
| Paired | Three or four | 5.9065565 | -0.0529962 | [-0.0889873, -0.0170051] |
| Paired | All | 5.8535603 | +0.0000000 | [+0.0000000, +0.0000000] |
| Final | One | 5.9636514 | -0.1122773 | [-0.1395259, -0.0850286] |
| Final | Two | 5.8799100 | -0.0285358 | [-0.0452603, -0.0118112] |
| Final | Three | 5.8987931 | -0.0474189 | [-0.0727516, -0.0220861] |
| Final | Four | 5.9406551 | -0.0892809 | [-0.1515103, -0.0270514] |
| Final | One or two | 5.8754818 | -0.0241076 | [-0.0464249, -0.0017903] |
| Final | Three or four | 5.9055522 | -0.0541780 | [-0.0903950, -0.0179610] |
| Final | All | 5.8513742 | +0.0000000 | [+0.0000000, +0.0000000] |

### Shallow loss minus deep loss in bits per byte

Positive favors depth. Compare one or two leaves with three or four. Require positive savings in both fits for every row. Private replay compared integer products before rounding. Public replay also checks the sign from the aggregate code lengths.

| Dropped | Paired | Final |
| --- | ---: | ---: |
| None | -0.0283865 | -0.0300704 |
| Speech | -0.0331815 | -0.0347444 |
| ECG | -0.0347840 | -0.0367882 |
| EEG | -0.0318327 | -0.0335468 |
| Weather | -0.0321297 | -0.0337975 |
| Microscopy | -0.0115299 | -0.0131796 |
| Astronomy | -0.0380226 | -0.0396676 |
| Seismogram | -0.0232916 | -0.0247112 |
| Satellite | -0.0347040 | -0.0365036 |
| Multilingual | -0.0160030 | -0.0176943 |

### Individual home differences

| Home | Paired | Final |
| --- | ---: | ---: |
| Speech | +0.0099733 | +0.0073222 |
| ECG | +0.0227930 | +0.0236728 |
| EEG | -0.0008175 | -0.0022591 |
| Weather | +0.0015584 | -0.0002534 |
| Microscopy | -0.1632400 | -0.1651961 |
| Astronomy | +0.0487018 | +0.0467073 |
| Seismogram | -0.0691462 | -0.0729432 |
| Satellite | +0.0221532 | +0.0213953 |
| Multilingual | -0.1274548 | -0.1290791 |

## Audit

Across 450 roots the judge exhaustively enumerated 115,200 terminal assignments and cross-checked the maxima by span products. All 60,750 fitted root likelihoods and 1,944,000 forecasts matched the primary digests. Each root satisfied the atom and wire bounds. A separate polynomial calculation on 4,050 roots under paired and final fits matched their complete likelihoods. The 81 prior distributions normalized exactly. The diagnostic took 10.009 CPU seconds over 10.250 elapsed seconds. The [receipt](diagnostic.json) contains aggregate prices, priors, posterior means and sign checks. Repeating the products and posterior calculations requires private data.
