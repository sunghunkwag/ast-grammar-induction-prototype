# Does the result depend on a pair of destinations?

This [exploratory check](../OMISSIONS.md) followed inspection of individual results. All columns show last-window savings in bits per byte. Only scoring changes. Each row averages the same 16 paired seeds across seven destinations. Rows overlap and provide no independent replication.

Read compares the foreign rule to denial with counts retained. Keep measures the effect of keeping counts with reads denied. Both compares foreign reads plus retained counts to denial with erasure. Interaction measures how retention changes the effect of reads. The last three columns compare foreign reads to allowing both, private online mixing and fitting the rule on local history. Positive favors the intervention.

| Omitted | Read | Keep | Both | Interaction | vs Allow | vs Private | vs Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | +0.324696 | +0.107685 | +0.432381 | +0.244637 | -0.006994 | -0.027140 | +0.044998 |
| Strictly positive / 36 | 36 | 35 | 36 | 36 | 10 | 1 | 36 |
| Minimum | +0.080707 | -0.031501 | +0.049206 | +0.109144 | -0.031725 | -0.044757 | +0.021371 |
| Maximum | +0.447723 | +0.182219 | +0.583884 | +0.314539 | +0.006770 | +0.001085 | +0.063864 |
| Speech and ECG | +0.443471 | +0.113760 | +0.557231 | +0.314539 | -0.017660 | -0.010001 | +0.049187 |
| Speech and EEG | +0.303517 | +0.028698 | +0.332215 | +0.241652 | -0.011651 | -0.003991 | +0.055196 |
| Speech and Weather | +0.443471 | +0.113760 | +0.557231 | +0.314539 | -0.017660 | -0.010001 | +0.049187 |
| Speech and Microscopy | +0.246665 | +0.028870 | +0.275535 | +0.182036 | -0.008826 | +0.001085 | +0.024859 |
| Speech and Astronomy | +0.391984 | +0.115776 | +0.507760 | +0.271103 | -0.011399 | -0.009544 | +0.037031 |
| Speech and Seismogram | +0.447723 | +0.128153 | +0.575876 | +0.303944 | -0.010732 | -0.007689 | +0.047423 |
| Speech and Satellite | +0.385084 | +0.143134 | +0.528219 | +0.265626 | -0.031725 | -0.015847 | +0.043753 |
| Speech and Multilingual | +0.442383 | +0.124169 | +0.566552 | +0.308332 | -0.013968 | -0.014016 | +0.037672 |
| ECG and EEG | +0.277513 | +0.053389 | +0.330902 | +0.241647 | -0.002983 | -0.028885 | +0.063864 |
| ECG and Weather | +0.417467 | +0.138452 | +0.555918 | +0.314533 | -0.008992 | -0.034895 | +0.057855 |
| ECG and Microscopy | +0.220661 | +0.053561 | +0.274222 | +0.182030 | -0.000158 | -0.023809 | +0.033527 |
| ECG and Astronomy | +0.365979 | +0.140468 | +0.506447 | +0.271098 | -0.002731 | -0.034438 | +0.045699 |
| ECG and Seismogram | +0.421718 | +0.152845 | +0.574563 | +0.303939 | -0.002064 | -0.032583 | +0.056091 |
| ECG and Satellite | +0.359080 | +0.167826 | +0.526906 | +0.265620 | -0.023057 | -0.040741 | +0.052421 |
| ECG and Multilingual | +0.416379 | +0.148861 | +0.565239 | +0.308326 | -0.005300 | -0.038910 | +0.046340 |
| EEG and Weather | +0.277513 | +0.053389 | +0.330902 | +0.241647 | -0.002983 | -0.028885 | +0.063864 |
| EEG and Microscopy | +0.080707 | -0.031501 | +0.049206 | +0.109144 | +0.005851 | -0.017800 | +0.039536 |
| EEG and Astronomy | +0.226025 | +0.055405 | +0.281431 | +0.198211 | +0.003279 | -0.028429 | +0.051708 |
| EEG and Seismogram | +0.281764 | +0.067782 | +0.349546 | +0.231053 | +0.003946 | -0.026574 | +0.062100 |
| EEG and Satellite | +0.219126 | +0.082763 | +0.301889 | +0.192734 | -0.017048 | -0.034732 | +0.058431 |
| EEG and Multilingual | +0.276425 | +0.063798 | +0.340223 | +0.235440 | +0.000710 | -0.032901 | +0.052350 |
| Weather and Microscopy | +0.220661 | +0.053561 | +0.274222 | +0.182030 | -0.000158 | -0.023809 | +0.033527 |
| Weather and Astronomy | +0.365979 | +0.140468 | +0.506447 | +0.271098 | -0.002731 | -0.034438 | +0.045699 |
| Weather and Seismogram | +0.421718 | +0.152845 | +0.574563 | +0.303939 | -0.002064 | -0.032583 | +0.056091 |
| Weather and Satellite | +0.359080 | +0.167826 | +0.526906 | +0.265620 | -0.023057 | -0.040741 | +0.052421 |
| Weather and Multilingual | +0.416379 | +0.148861 | +0.565239 | +0.308326 | -0.005300 | -0.038910 | +0.046340 |
| Microscopy and Astronomy | +0.169173 | +0.055578 | +0.224751 | +0.138595 | +0.006103 | -0.023353 | +0.021371 |
| Microscopy and Seismogram | +0.224912 | +0.067954 | +0.292867 | +0.171436 | +0.006770 | -0.021498 | +0.031763 |
| Microscopy and Satellite | +0.162274 | +0.082936 | +0.245210 | +0.133117 | -0.014223 | -0.029656 | +0.028093 |
| Microscopy and Multilingual | +0.219573 | +0.063970 | +0.283543 | +0.175824 | +0.003534 | -0.027824 | +0.022012 |
| Astronomy and Seismogram | +0.370230 | +0.154861 | +0.525091 | +0.260503 | +0.004198 | -0.032127 | +0.043935 |
| Astronomy and Satellite | +0.307592 | +0.169842 | +0.477434 | +0.222185 | -0.016796 | -0.040285 | +0.040265 |
| Astronomy and Multilingual | +0.364891 | +0.150877 | +0.515768 | +0.264891 | +0.000962 | -0.038453 | +0.034184 |
| Seismogram and Satellite | +0.363331 | +0.182219 | +0.545550 | +0.255026 | -0.016129 | -0.038430 | +0.050657 |
| Seismogram and Multilingual | +0.420630 | +0.163254 | +0.583884 | +0.297732 | +0.001629 | -0.036598 | +0.044577 |
| Satellite and Multilingual | +0.357991 | +0.178235 | +0.536227 | +0.259413 | -0.019365 | -0.044757 | +0.040907 |

The calculation uses four archived contrasts and three primary comparisons, checks all single-omission values or ranges and computes 252 paired omission means. No search, training or new observations. [Generator](../omissions.py)
