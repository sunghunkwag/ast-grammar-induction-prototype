# Public development streams

The first nine IDs (00–08) are HOME donors. IDs 09–14 are development newcomers.
The optional [extension.tsv](extension.tsv) adds development IDs 15–23.
All are exposed to the research team and excluded from any sealed evaluation.

From the repository root, run the following commands.

```sh
python mind/worlds/fetch.py                     # download, validate, extract
python mind/worlds/fetch.py --extension         # include IDs 15–23 in any mode
python mind/worlds/fetch.py --check             # verify output files without a network
python mind/worlds/fetch.py --offline           # rebuild from cached sources
python mind/worlds/fetch.py 00 01 02 03 04 05  # select the first six
```

The reference environment uses Python 3.12, NumPy 2.3.5, Pillow 13.0.0 and the
`ffmpeg` executable 7.1.5 on Linux x86-64. Verification requires only Python.
Codec implementations can differ across platforms. A digest mismatch stops the
build before replacing that output. Keep the pinned digests unchanged.

Each row of [manifest.tsv](manifest.tsv) or the extension identifies a public release, the source
or package terms, and the exact extraction. The `source_sha256` column covers
downloaded bytes under `raw/`. The `sha256` column covers the headerless stream
under `data/`. Both directories are local and ignored. The two code sources are
read as passive bytes only. Physiological signals come from public de-identified
research records. They contain no patient headers or annotations.

Review upstream attribution, citation and redistribution conditions via each
`terms_url` before reusing data. The data retain their upstream terms.
