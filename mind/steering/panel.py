"""Offline public development streams, independent of the registered worlds.

Files come from installed wheels. No downloads, fitting, shuffling, imputation,
padding or labels. The manifest pins both the source and the complete output.
Numeric fields and raster pixels retain their source order.
"""
import csv
import gzip
from hashlib import sha256
from importlib.metadata import distribution
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image


DONORS = ("digits", "terrain", "stocks", "cytology", "fares", "cpu", "proteins",
          "zoo", "zones")
TARGETS = ("photo", "glass", "penguins", "ozone", "silver", "license")
MANIFEST = Path(__file__).with_name("panel.json")


def _source(record):
    dist = distribution(record["package"])
    path = dist.locate_file(record["path"])
    if not path.is_file():
        raise FileNotFoundError(f"Missing {record['path']}. Install the wheels in {MANIFEST}.")
    return path.read_bytes()


def _extract(name, raw):
    if name == "terrain":
        with np.load(BytesIO(raw), allow_pickle=False) as data:
            return data["elevation"].astype("<i2").tobytes()
    if name == "photo":
        with Image.open(BytesIO(raw)) as img:
            x, y = (img.width - 256) // 2, (img.height - 256) // 2
            return img.crop((x, y, x + 256, y + 256)).getchannel("G").tobytes()

    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    lines = raw.decode("utf-8").splitlines()
    if name == "license":
        return "".join(line.strip() + "\n" for line in lines if line.strip()).encode()
    if name == "zones":
        return "".join(line.split("\t")[2] + "\n" for line in lines
                       if line and not line.startswith("#")).encode()
    if name in ("silver", "ozone"):
        rows = [line.split() for line in lines[60:] if line.strip()]
        if name == "silver":
            return np.asarray([r[1] for r in rows], dtype="<f8").tobytes()
        return np.asarray(rows, dtype="<f4").tobytes()

    if name in ("digits", "stocks", "cytology"):
        rows = list(csv.reader(lines))
        if name == "digits":
            return bytes(int(x) for r in rows for x in r[:-1])
        if name == "stocks":
            fields = [r[1] for r in rows[2:] if r[1]]
        else:
            fields = [r[:-1] for r in rows[1:]]
    else:
        # The bundled OpenML extracts are dense ARFF. Skip all header fields.
        start = next(i for i, s in enumerate(lines) if s.strip().lower() == "@data")
        rows = list(csv.reader(s for s in lines[start + 1:] if s and not s.startswith("%")))
        if name == "cpu":
            return np.asarray([r[1:-1] for r in rows], dtype="<u2").tobytes()
        if name == "zoo":
            flags = {"true": "1", "false": "0"}
            return bytes(int(flags.get(x, x)) for r in rows for x in r[1:-1])
        if name == "fares":
            fields = [r[8] for r in rows if r[8] != "?"]
        elif name == "proteins":
            fields = [x for r in rows for x in r[1:78] if x != "?"]
        elif name == "glass":
            fields = [r[:-1] for r in rows]
        elif name == "penguins":
            fields = [r[2:6] for r in rows if "?" not in r[2:6]]
        else:
            raise ValueError(f"Unknown dataset {name}")
    return np.asarray(fields, dtype="<f4").tobytes()


def load() -> tuple[list[bytes], list[bytes]]:
    """Return verified donor and newcomer streams in the published order."""
    records = json.loads(MANIFEST.read_text(encoding="utf-8"))["streams"]
    if tuple(r["id"] for r in records) != DONORS + TARGETS:
        raise ValueError("Unexpected panel membership or order")
    donors, targets = [], []
    for record in records:
        name = record["id"]
        is_donor = name in DONORS
        if record["split"] != ("donor" if is_donor else "newcomer"):
            raise ValueError(f"Wrong split for {name}")
        raw = _source(record)
        if sha256(raw).hexdigest() != record["source_sha256"]:
            raise ValueError(f"Source digest mismatch for {name}. Check the pinned wheels.")
        stream = _extract(name, raw)
        if (len(stream) != record["bytes"] or len(stream) < (1088 if is_donor else 200)
                or sha256(stream).hexdigest() != record["sha256"]):
            raise ValueError(f"Invalid output length or digest for {name}")
        (donors if is_donor else targets).append(stream)
    return donors, targets
