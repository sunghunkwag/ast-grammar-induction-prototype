"""Alternate fresh single-threaded learners on the same verified speech donor."""
import csv
import hashlib
import json
from pathlib import Path
import statistics
import struct
import subprocess
import time

from judge.rate import cpu


def speech():
    with Path("worlds/manifest.tsv").open(encoding="utf-8", newline="") as f:
        row, = (r for r in csv.DictReader(f, delimiter="\t") if r["id"] == "00")
    if (row["kind"], row["split"]) != ("speech", "donor"):
        raise ValueError("Expected speech donor 00")
    data = Path("worlds/data/00.bin").read_bytes()
    if len(data) != int(row["bytes"]) or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError("Speech donor 00 does not match its manifest")
    return data, row["sha256"]


def trial(binary, data):
    before = cpu()
    start = time.monotonic()
    raw = subprocess.run([binary], input=data, stdout=subprocess.PIPE, env={},
                         check=True, timeout=60).stdout
    wall_s = time.monotonic() - start
    cpu_s = cpu() - before
    checksum, steps, changes = struct.unpack("<QQQ", raw)
    if steps != 16 * 8 * len(data) or not checksum or min(cpu_s, wall_s) <= 0:
        raise RuntimeError(f"Incomplete timed pass for {binary}")
    return dict(cpu_s=cpu_s, wall_s=wall_s, steps=steps, state_changes=changes,
                checksum=checksum, steps_per_cpu_s=round(steps / cpu_s),
                steps_per_wall_s=round(steps / wall_s))


def measure():
    data, digest = speech()
    binaries = {name: Path("build") / name for name in ("rate", "hiring_rate")}
    order = list(binaries) * 3
    results = {name: dict(binary_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                          trials=[]) for name, path in binaries.items()}
    for name in order:
        results[name]["trials"].append(trial(binaries[name], data))
    for name, path in binaries.items():
        result = results[name]
        if hashlib.sha256(path.read_bytes()).hexdigest() != result["binary_sha256"]:
            raise RuntimeError(f"Executable changed during timing for {path}")
        rows = result["trials"]
        if len({(r["checksum"], r["steps"], r["state_changes"]) for r in rows}) != 1:
            raise RuntimeError(f"Non-repeatable diagnostic for {path}")
        for field in ("steps_per_cpu_s", "steps_per_wall_s"):
            result["median_" + field] = statistics.median(r[field] for r in rows)
    return dict(input_sha256=digest, input_bytes=len(data), seed=97, width=8,
                threads=1, order=order, **results)


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2, allow_nan=False))
