# Development results

No sealed kind was tested. No formal gate or leap can be claimed from this study.

## Limitations and failed checks first

These are newly defined byte trials. The historical implementation and data were unavailable. The comparison can test a direction of effect, but cannot verify the historical numbers. The second pass revisits private donor memory and uses new donor bytes. The two passes are consecutive windows of a lifetime, not independent replications.

Generation 1 did not establish a positive newcomer advantage over independent training.
Generation 2 did not establish a positive newcomer advantage over independent training.
The later donor state did not demonstrate improved newcomer performance.

## Cumulative bits per byte

Lower is better. Each entry gives raw loss followed by charged loss. Positive savings favor sharing. Intervals are paired 95% Student intervals over 16 seed means conditional on the same six development newcomer streams.

| Window | Generation | Shared | Independent | Lottery | Independent minus shared |
| --- | ---: | ---: | ---: | ---: | ---: |
| first_six | 1 | 6.0437 / 10.0456 | 6.1053 / 10.1073 | 6.0959 / 10.0979 | +0.06166 [-0.00217, +0.12549] |
| first_six | 2 | 5.7656 / 9.7676 | 5.7706 / 9.7726 | 5.7083 / 9.7103 | +0.00498 [-0.05737, +0.06734] |
| donors | 1 | 6.3579 / 10.3598 | 6.3477 / 10.3497 | 6.4671 / 10.4691 | -0.01013 [-0.06058, +0.04032] |
| donors | 2 | 6.1739 / 10.1758 | 6.1103 / 10.1122 | 6.2027 / 10.2047 | -0.06361 [-0.11209, -0.01514] |
| newcomers | 1 | 7.1133 / 12.2352 | 7.1515 / 12.2735 | 7.1228 / 12.2448 | +0.03826 [-0.03110, +0.10763] |
| newcomers | 2 | 7.0771 / 12.1991 | 7.1515 / 12.2735 | 7.1228 / 12.2448 | +0.07443 [-0.00451, +0.15336] |

The first six are a subset of the nine donors. Their numbers are descriptive.

Donor savings from the later state were +0.18400 [+0.15387, +0.21413]. Newcomer savings were +0.03616 [-0.00804, +0.08037]. The latter were positive for 10 of 16 seeds.

## Newcomer learning curves

| Generation | Bytes | Shared | Independent | Lottery |
| --- | ---: | ---: | ---: | ---: |
| 1 | 25 | 7.4507 / 48.4127 | 7.4681 / 48.4301 | 7.5495 / 48.5115 |
| 1 | 100 | 7.1309 / 17.3729 | 7.2179 / 17.4598 | 7.1602 / 17.4021 |
| 1 | 200 | 7.1133 / 12.2352 | 7.1515 / 12.2735 | 7.1228 / 12.2448 |
| 2 | 25 | 7.4504 / 48.4123 | 7.4681 / 48.4301 | 7.5495 / 48.5115 |
| 2 | 100 | 7.0932 / 17.3352 | 7.2179 / 17.4598 | 7.1602 / 17.4021 |
| 2 | 200 | 7.0771 / 12.1991 | 7.1515 / 12.2735 | 7.1228 / 12.2448 |

The program tariff is paid at birth in each stream. A 25-byte prefix carries 40.96 program bits per byte, compared with 5.12 at 200 bytes. Equal-length comparisons cancel this common cost.

## Savings against independent training by kind

| Development kind | Generation 1 | Generation 2 |
| --- | ---: | ---: |
| source_code | -0.05027 [-0.11859, +0.01805] | -0.02961 [-0.10753, +0.04832] |
| machine_code | -0.04634 [-0.14980, +0.05712] | -0.02212 [-0.13469, +0.09046] |
| migration | +0.12848 [+0.01112, +0.24583] | +0.16385 [+0.04091, +0.28679] |
| employment | +0.03594 [-0.00613, +0.07800] | +0.06667 [+0.01284, +0.12049] |
| aviation | +0.18306 [-0.07466, +0.44077] | +0.27749 [-0.01059, +0.56557] |
| sonar | -0.02129 [-0.04722, +0.00465] | -0.00972 [-0.03886, +0.01941] |

Lottery minus shared on newcomers was +0.00953 [-0.11190, +0.13096] in generation 1 and +0.04569 [-0.08681, +0.17819] in generation 2.

## Work counted

- shared, training used 73,728 bytes and 9,437,184 neuron steps including speculative learning.
- shared, newcomer evaluation used 38,400 bytes and 4,915,200 neuron steps including speculative learning.
- shared used 27.61 CPU seconds and 40.97 elapsed seconds in the serial comparison.
- independent, training used 73,728 bytes and 9,437,184 neuron steps including speculative learning.
- independent, newcomer evaluation used 38,400 bytes and 4,915,200 neuron steps including speculative learning.
- independent used 29.37 CPU seconds and 44.65 elapsed seconds in the serial comparison.
- lottery, training used 73,728 bytes and 9,437,184 neuron steps including speculative learning.
- lottery, newcomer evaluation used 38,400 bytes and 4,915,200 neuron steps including speculative learning.
- lottery used 29.04 CPU seconds and 57.42 elapsed seconds in the serial comparison.

Timings include replaying a frozen state into separate test processes and external scoring. They exclude data download, checkpoint publication, diagnostic runs and the prior independent AST study. Each job class gets the same neuron-step budget. The independent arm cannot redirect the donor budget into target-only practice. Timing is reported separately from logical computation.

The [per-stream table](paired.csv) contains cumulative losses and charges. [The summary](summary.json) retains all seed contrasts and file digests.
