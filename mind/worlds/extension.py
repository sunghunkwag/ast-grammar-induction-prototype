"""Extract additional public measurements from verified archive bytes."""
from __future__ import annotations

import csv
from io import BytesIO, TextIOWrapper
from itertools import islice
import struct
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def _column(archive, filename, key):
    with archive.open(filename) as stream:
        rows = csv.DictReader(TextIOWrapper(stream, encoding="ascii", newline=""))
        values = (int(r[key]) for r in rows if r[key] != "NA")
        return b"".join(struct.pack("<H", v) for v in islice(values, 32768))


def _generation(archive):
    # Sheet one contains every measured hour once, in the published shuffled order.
    with ZipFile(BytesIO(archive.read("CCPP/Folds5x2_pp.xlsx"))) as workbook:
        sheet = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
    readings = (cell.findtext("{*}v") for cell in sheet.iterfind(".//{*}c")
                if cell.get("r").startswith("E") and cell.get("r") != "E1")
    return b"".join(struct.pack("<f", float(v)) for v in readings)


def decode_extension(kind, source):
    with ZipFile(BytesIO(source)) as z:
        if kind == "airfoil":
            rows = (line.split() for line in z.read("airfoil_self_noise.dat").splitlines())
            return b"".join(struct.pack("<ff", float(r[0]), float(r[5])) for r in rows)
        if kind == "particulate":
            return _column(z, "PRSA_data_2010.1.1-2014.12.31.csv", "pm2.5")
        if kind == "generation":
            return _generation(z)
        if kind == "bicycles":
            return _column(z, "hour.csv", "cnt")
        if kind == "chemistry":
            rows = csv.DictReader(z.read("winequality-white.csv").decode("ascii").splitlines(),
                                  delimiter=";")
            fields = ("citric acid", "residual sugar", "pH", "alcohol")
            return b"".join(struct.pack("<4f", *(float(r[k]) for k in fields))
                            for r in islice(rows, 4096))
        if kind == "drag":
            rows = z.read("yacht_hydrodynamics.data").splitlines()
            return b"".join(struct.pack("<7d", *map(float, r.split())) for r in rows if r.strip())
        if kind == "steel":
            rows = z.read("Faults.NNA").splitlines()
            return b"".join(struct.pack("<6I", *map(int, r.split()[4:10])) for r in rows)
        if kind == "grain":
            rows = z.read("seeds_dataset.txt").splitlines()
            return b"".join(struct.pack("<7d", *map(float, r.split()[:7])) for r in rows)
        if kind == "appliances":
            # Exclude weather, time stamps and the two random control variables.
            return _column(z, "energydata_complete.csv", "Appliances")
    raise ValueError(f"Unknown extension stream {kind!r}")
