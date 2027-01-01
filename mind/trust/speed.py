"""Alternate single-threaded hiring and trust kernels on verified speech."""
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from struct import Struct
import subprocess
import time

from hiring.speed import speech
from judge.rate import cpu

_RESULT = Struct("<QQQ")
_STEPS = {"hiring_rate": 16, "trust_rate": 32}


def trial(binary, data, steps_per_bit):
    before = cpu()
    start = time.monotonic()
    raw = subprocess.run([binary], input=data, stdout=subprocess.PIPE, env={},
                         check=True, timeout=60).stdout
    wall_s = time.monotonic() - start
    cpu_s = cpu() - before
    checksum, steps, changes = _RESULT.unpack(raw)
    if steps != steps_per_bit * 8 * len(data) or not checksum or min(cpu_s, wall_s) <= 0:
        raise RuntimeError(f"Incomplete timed pass for {binary}")
    return dict(cpu_s=cpu_s, wall_s=wall_s, steps=steps, state_changes=changes,
                checksum=checksum, steps_per_cpu_s=round(steps / cpu_s),
                steps_per_wall_s=round(steps / wall_s),
                bytes_per_cpu_s=round(len(data) / cpu_s),
                bytes_per_wall_s=round(len(data) / wall_s))


def measure():
    data, digest = speech()
    binaries = {name: Path("build") / name for name in _STEPS}
    order = list(binaries) * 3
    results = {name: dict(binary_sha256=sha256(path.read_bytes()).hexdigest(),
                          steps_per_bit=_STEPS[name], trials=[])
               for name, path in binaries.items()}
    for name in order:
        results[name]["trials"].append(trial(binaries[name], data, _STEPS[name]))
    for name, path in binaries.items():
        result = results[name]
        if sha256(path.read_bytes()).hexdigest() != result["binary_sha256"]:
            raise RuntimeError(f"Executable changed during timing for {path}")
        rows = result["trials"]
        if len({(r["checksum"], r["steps"], r["state_changes"]) for r in rows}) != 1:
            raise RuntimeError(f"Non-repeatable diagnostic for {path}")
        for field in ("cpu_s", "wall_s", "steps_per_cpu_s", "steps_per_wall_s",
                      "bytes_per_cpu_s", "bytes_per_wall_s"):
            result["median_" + field] = median(r[field] for r in rows)
    # Neither path inherits knowledge on the first world, so both match hiring.
    single = results["hiring_rate"]["trials"][0]
    twin = results["trust_rate"]["trials"][0]
    if (twin["checksum"] != single["checksum"] or
            twin["state_changes"] != 2 * single["state_changes"]):
        raise RuntimeError("Twin paths diverged from hiring on the fresh donor")
    return dict(input_sha256=digest, input_bytes=len(data), seed=97, width=8,
                threads=1, order=order, **results)


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2, allow_nan=False))
