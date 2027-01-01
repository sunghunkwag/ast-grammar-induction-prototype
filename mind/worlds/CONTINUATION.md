# Reserved Seattle weather continuation

The [prospective rule](HOME_EXTENSION.md) was published in [8873cfb](https://github.com/sunghunkwag/ast-grammar-induction-prototype/commit/8873cfb) before acquisition. This material is reserved for later exploratory screens. No training, evaluation or change to the original stream occurred here.

## Provenance and use

The [NOAA station inventory](https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt) identifies USW00024233 as Seattle Tacoma AP, Washington. The [station file](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USW00024233.dly) was obtained over HTTPS on 2027-01-01. Its reported modification time was 2027-01-01 10:50:12 UTC. The [version record](https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-version.txt) reported 3.35-upd-2026123118. The original Seattle stream covers 2012–2015. This separate extraction starts in 2016 and ends in 2025. It shares the original kind and encoding. A different observation period and data processing history could affect predictability.

Menne, M. J., I. Durre, B. Korzeniewski, S. McNeill, K. Thomas, X. Yin, S. Anthony, R. Ray, R. S. Vose, B. E. Gleason and T. G. Houston (2012), [Global Historical Climatology Network – Daily](https://doi.org/10.7289/V5D21VHZ), NOAA National Climatic Data Center, version 3.35, USW00024233, PRCP, TMAX, TMIN and AWND, 2016–2025, accessed 2027-01-01. Methods in Menne, Durre, Vose, Gleason and Houston (2012), [An Overview of the Global Historical Climatology Network-Daily Database](https://doi.org/10.1175/JTECH-D-11-00103.1), Journal of Atmospheric and Oceanic Technology 29, 897–910.

The [NCEI dataset record](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc:C00861) asks users to cite both works and disclaims warranty. The [NOAA GHCN open data listing](https://registry.opendata.aws/noaa-ghcn/) identifies the NODD release as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The source used here was NCEI's public station archive. No raw observations accompany the repository.

## Extraction version 1

[Code](continuation.py) follows the [NOAA fixed-width format](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt). Each source line has 269 characters. Filter by station, the ten calendar years and the four registered fields. Reject conflicting duplicate rows. Keep actual calendar days with every value present, no −9999 sentinel and blank QFLAG in each record. Measurement and source flags remain separate from QFLAG. Use PRCP in tenths of millimetres, TMAX and TMIN in tenths of degrees Celsius, and AWND in tenths of metres per second, packed in that order as four signed little-endian 16-bit integers per day. Gaps are removed without imputation. The resulting adjacent days may span a gap.

| Year | Calendar days | Kept | Omitted dates and absent fields |
| --- | ---: | ---: | --- |
| 2016 | 366 | 366 | None |
| 2017 | 365 | 365 | None |
| 2018 | 365 | 365 | None |
| 2019 | 365 | 365 | None |
| 2020 | 366 | 366 | None |
| 2021 | 365 | 362 | Dec 18, 28 and 30 missing PRCP |
| 2022 | 365 | 365 | None |
| 2023 | 365 | 363 | Mar 16 and 17 missing AWND |
| 2024 | 366 | 364 | Apr 24 missing PRCP and Apr 25 missing PRCP and TMIN |
| 2025 | 365 | 364 | Dec 15 missing PRCP |
| **Total** | **3,653** | **3,645** | **8 dates** |

Every other date in the closed interval 2016-01-01 through 2025-12-31 was eligible. All 480 required monthly records were present. The canonical source consists of the 480 full records ordered by year, month, then ASCII element name, retaining spaces and ending each row with one LF. Quality omissions above are from missing values.

| Input or output | Bytes | SHA-256 |
| --- | ---: | --- |
| Entire station snapshot | 4,416,930 | `f15fa8dc1008b74424174139b9f0ba1a9a42280cdd294bbcd0f2c699bc20f94e` |
| Canonical monthly records | 129,600 | `f1b7afc838c7a9cedbce56e862e4865a9b1b9bc6ed4d9d2bff85bce72ce5f7f6` |
| Separate continuation | 29,160 | `ea27aa5e5df757354d4d85eb68ea3ae575245ca52568a30b7a09c3355b5098c3` |

## Verification from mind

Run the [synthetic checks](../tests/test_continuation.py) and verify the original cached snapshot offline.

```sh
python3 -m unittest discover -s tests -p test_continuation.py
python3 -m worlds.continuation --check --strict
```

The two local files are `worlds/raw/home03-USW00024233.dly` and `worlds/data/home03-2016-2025.bin`. Without `--check` the command can build a missing binary from a local verified source. To acquire a missing station file use `python3 -m worlds.continuation --fetch`. No existing file is replaced. NOAA updates its live station file. A later full archive can pass the default check only with an identical historical subset and stream, and reports the changed snapshot identity. Strict mode requires all three original digests. Preserve the original cache to verify that full snapshot. Any change to the selected data stops reproduction.

Use only after a new registration. At logical offset 11,625 weather alone can begin at continuation byte zero. Other homes retain the original offsets. Do not straddle the boundary, reuse historical queries or count the extension as an unseen kind. This adds 72 complete 400-byte weather pairs. The original EEG length of 19,520 bytes limits the combined panel to 19 further pairs starting there unless separately extended.
