"""Single-process throughput over headerless speech without opening any exam data."""
from pathlib import Path
import hashlib
import json
import resource
import statistics
import struct
import subprocess
import time


def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def measure():
    data = Path("worlds/data/00.bin").read_bytes()
    rows = []
    for _ in range(3):
        start, before = time.monotonic(), cpu()
        raw = subprocess.run(["build/rate"], input=data, stdout=subprocess.PIPE, env={},
                             check=True, timeout=60).stdout
        elapsed, seconds = time.monotonic() - start, cpu() - before
        checksum, steps, accepted = struct.unpack("<QQQ", raw)
        if steps != 16 * 8 * len(data) or not checksum:
            raise RuntimeError("Incomplete timed pass")
        rows.append(dict(cpu_s=seconds, wall_s=elapsed, steps=steps, state_changes=accepted,
                         checksum=checksum, steps_per_cpu_s=round(steps/seconds),
                         steps_per_wall_s=round(steps/elapsed)))
    if len({r["checksum"] for r in rows}) != 1:
        raise RuntimeError("Non-repeatable predictions")
    return dict(input_sha256=hashlib.sha256(data).hexdigest(), trials=rows,
                median_steps_per_cpu_s=statistics.median(r["steps_per_cpu_s"] for r in rows),
                median_steps_per_wall_s=statistics.median(r["steps_per_wall_s"] for r in rows))


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
