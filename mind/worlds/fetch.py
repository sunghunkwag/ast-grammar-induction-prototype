"""Rebuild the public development streams from the pinned source manifest."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import struct
import subprocess
from tempfile import NamedTemporaryFile
from time import sleep
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def _eeg(source):
    # EDF+ records contain separate lead blocks, followed by annotations.
    count, offset = int(source[252:256]), int(source[184:192])
    width = 256 + count * 216
    sizes = [int(source[i:i+8]) * 2 for i in range(width, width + count * 8, 8)]
    leads = [source[256+16*i:272+16*i].strip(b". ") for i in range(count)]
    start = offset + sum(sizes[:leads.index(b"Cz")])
    step = sum(sizes)
    return b"".join(source[i:i+320] for i in range(start, len(source), step))


def _pixels(source, channel):
    from PIL import Image
    with Image.open(BytesIO(source)) as im:
        x, y = im.width // 2, im.height // 2
        tile = im.crop((x-128, y-128, x+128, y+128))
        return tile.getchannel(channel).tobytes()


def decode(kind, source):
    if kind == "speech":
        # Use native mono sample rate. No resampling, padding or metadata.
        return subprocess.run(
            ["ffmpeg", "-v", "error", "-nostdin", "-f", "ogg", "-i", "pipe:0",
             "-map", "0:a:0", "-f", "s16le", "pipe:1"], input=source,
            stdout=subprocess.PIPE, check=True,
        ).stdout[44100:44100+65536]
    if kind == "ecg":
        import numpy as np
        with np.load(BytesIO(source), allow_pickle=False) as archive:
            return archive["ecg"][:32768].astype("<u2").tobytes()
    if kind == "eeg":
        return _eeg(source)
    if kind == "weather":
        fields = ("precipitation", "temp_max", "temp_min", "wind")
        days = csv.DictReader(source.decode("ascii").splitlines())
        return b"".join(struct.pack("<hhhh", *(int(Decimal(r[k])*10) for k in fields))
                        for r in days)
    if kind == "microscopy":
        return _pixels(source, "L")
    if kind == "astronomy":
        return _pixels(source, "G")
    if kind == "seismogram":
        import numpy as np
        with np.load(BytesIO(source), allow_pickle=False) as archive:
            return archive["EHZ"].astype("<f8").tobytes()
    if kind == "satellite":
        return _pixels(source, "R")
    if kind == "multilingual":
        with ZipFile(BytesIO(source)) as z:
            return b"\n".join(z.read("udhr2/" + lang + ".txt")
                               for lang in ("kor", "eng", "fra", "spa"))
    if kind == "source_code":
        return source[source.index(b"import re\n"):]
    if kind == "machine_code":
        # The wheel is a data archive. Do not import or execute the library.
        with ZipFile(BytesIO(source)) as z:
            elf = z.read("ujson.cpython-312-x86_64-linux-gnu.so")
        # .text offset and size for this exact ELF64 release, excluding headers.
        return elf[18432:79285]
    if kind == "migration":
        rows = csv.DictReader(source.decode().splitlines())
        return b"".join(struct.pack("<ff", float(r["lon"]), float(r["lat"])) for r in rows)
    if kind == "employment":
        rows = list(csv.reader(source.decode().splitlines()))[1:]
        return b"".join(struct.pack("<i", int(Decimal(x)*10)) for r in rows for x in r[1:])
    if kind == "aviation":
        rows = list(csv.reader(source.decode().splitlines()))[1:]
        return b"".join(struct.pack("<3s3sH", a.encode(), b.encode(), int(n)) for a, b, n in rows)
    if kind == "sonar":
        with ZipFile(BytesIO(source)) as z:
            rows = z.read("sonar.all-data").splitlines()
        return b"".join(struct.pack("<60f", *map(float, r.split(b",")[:-1]))
                        for r in rows if r.endswith(b",R"))
    raise ValueError(f"Unknown development stream {kind!r}")


def entries(filename, ids):
    with (ROOT / filename).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if [r["id"] for r in rows] != [f"{i:02d}" for i in ids]:
        raise ValueError(f"{filename} contains missing, reordered or invalid IDs")
    return rows


def write_atomic(path, data):
    path.parent.mkdir(exist_ok=True)
    tmp = NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with tmp:
            tmp.write(data)
        Path(tmp.name).replace(path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def download(url):
    if not url.startswith("https://"):
        raise ValueError("Sources must use HTTPS")
    limit = 16 * 1024 * 1024
    for attempt in range(3):
        try:
            with urlopen(url, timeout=30) as response:
                source = response.read(limit + 1)
            if len(source) > limit:
                raise ValueError(f"Source exceeds {limit} bytes")
            return source
        except OSError:
            if attempt == 2:
                raise
            sleep(2 ** attempt)


def materialize(row, decoder, args):
    key = row["id"]
    raw = ROOT / "raw" / (key + ".raw")
    out = ROOT / "data" / (key + ".bin")
    if args.check:
        stream = out.read_bytes()
    else:
        cached = raw.exists()
        source = raw.read_bytes() if cached or args.offline else download(row["url"])
        if sha256(source).hexdigest() != row["source_sha256"]:
            raise ValueError(f"{key} raw SHA-256 mismatch, check source or remove {raw}")
        if not cached:
            write_atomic(raw, source)
        stream = decoder(row["kind"], source)
    if len(stream) != int(row["bytes"]) or len(stream) < 4096:
        raise ValueError(f"{key} invalid stream length")
    if sha256(stream).hexdigest() != row["sha256"]:
        raise ValueError(f"{key} output SHA-256 mismatch, check decoder versions")
    if not args.check:
        write_atomic(out, stream)
    print(f"{key} {row['kind']} verified {len(stream)} bytes", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="verify extracted files only")
    group.add_argument("--offline", action="store_true", help="rebuild from cached raw files only")
    parser.set_defaults(extension=False)
    if (ROOT / "extension.tsv").exists():
        parser.add_argument("--extension", action="store_true", help="include development IDs 15–23")
    parser.add_argument("ids", nargs="*", help="optional two-digit IDs, default all selected")
    args = parser.parse_args()
    jobs = [(row, decode) for row in entries("manifest.tsv", range(15))]
    if args.extension:
        if __package__:
            from .extension import decode_extension
        else:
            from extension import decode_extension
        jobs.extend((row, decode_extension) for row in entries("extension.tsv", range(15, 24)))
    unknown = set(args.ids) - {row["id"] for row, _ in jobs}
    if unknown:
        parser.error(f"unknown or unselected IDs {sorted(unknown)}")
    for row, decoder in jobs:
        if not args.ids or row["id"] in args.ids:
            materialize(row, decoder, args)


if __name__ == "__main__":
    main()
