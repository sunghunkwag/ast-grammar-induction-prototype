"""Time the coupled worker and all shadow heads on two speech donors followed by one target."""
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median
from struct import Struct
import subprocess
import time

from hiring.speed import speech
from judge.rate import cpu


BINARY = Path("build/coupled_rate")
MANIFEST = Path("worlds/manifest.tsv")
SOURCES = (
    "Makefile", "birth/Makefile", "fusion/Makefile", "fusion/experiment.mk",
    "coupled/speed.mk", "coupled/net.c", "coupled/net.h", "coupled/worker.c",
    "coupled/Makefile", "tests/coupled_rate.c", "fusion/worker.c", "fusion/generate.c",
    "fusion/generate.h", "trust/twin.c", "trust/twin.h", "trust/gate.c", "trust/gate.h",
    "hiring/router.c", "hiring/router.h", "core/mind.c", "core/mind.h", "core/box.c",
    "core/box.h", "coupled/speed.py", "hiring/speed.py", "judge/rate.py",
)
COMMAND = {"joint": b"J", "pool": b"P"}
INPUT_BYTES, DONOR_BYTES = 65536, 512
TARGET_BYTES = INPUT_BYTES - DONOR_BYTES
LEDGER = Struct("<9Q")
TIMINGS = ("cpu_s", "wall_s", "steps_per_cpu_s", "steps_per_wall_s",
           "bytes_per_cpu_s", "bytes_per_wall_s")


def provenance():
    return dict(binary_sha256=sha256(BINARY.read_bytes()).hexdigest(),
                manifest_sha256=sha256(MANIFEST.read_bytes()).hexdigest(),
                sources={p: sha256(Path(p).read_bytes()).hexdigest() for p in SOURCES})


def trial(arm, bits):
    payload = COMMAND[arm] + bits
    before = cpu()
    start = time.monotonic()
    raw = subprocess.run([BINARY], input=payload, stdout=subprocess.PIPE, env={},
                         check=True, timeout=120).stdout
    wall_s = time.monotonic() - start
    cpu_s = cpu() - before
    if len(raw) != LEDGER.size + 16 * INPUT_BYTES or min(wall_s, cpu_s) <= 0:
        raise RuntimeError(f"Incomplete timed pass for {arm}")
    donor, target, checksum, states, visits, blocks, sampled, proposals, changes = (
        LEDGER.unpack_from(raw))
    if (donor, target) != (256 * DONOR_BYTES, 256 * TARGET_BYTES):
        raise RuntimeError(f"Step accounting mismatch for {arm}")
    expected = 7 * (TARGET_BYTES // 32) if arm == "pool" else 0
    if ((visits, blocks, sampled) != (INPUT_BYTES // 256, INPUT_BYTES // 32, 3)
            or proposals != expected or changes != expected):
        raise RuntimeError(f"Generator accounting mismatch for {arm}")
    # The x86-64 worker sends one little-endian uint16 prediction per input bit.
    trace = memoryview(raw)[LEDGER.size:]
    forecasts = trace.cast("H")
    if not min(forecasts) or sum(forecasts) != checksum:
        raise RuntimeError(f"Invalid forecast packet for {arm}")
    steps = donor + target
    boundary = 16 * DONOR_BYTES
    return dict(donor_steps=donor, target_steps=target, steps=steps, checksum=checksum,
                state_changes=states, visits=visits, blocks=blocks, sampled=sampled,
                proposals=proposals, changes=changes, forecast_sha256=sha256(trace).hexdigest(),
                donor_forecast_sha256=sha256(trace[:boundary]).hexdigest(),
                target_forecast_sha256=sha256(trace[boundary:]).hexdigest(),
                cpu_s=cpu_s, wall_s=wall_s, steps_per_cpu_s=round(steps / cpu_s),
                steps_per_wall_s=round(steps / wall_s), bytes_per_cpu_s=round(INPUT_BYTES / cpu_s),
                bytes_per_wall_s=round(INPUT_BYTES / wall_s))


def measure():
    files = provenance()
    data, digest = speech()
    if len(data) != INPUT_BYTES or data[:256] == data[256:DONOR_BYTES]:
        raise ValueError("Expected two distinct donor chunks in the pinned speech input")
    bits = bytes((x >> shift) & 1 for x in data for shift in range(7, -1, -1))
    order = list(COMMAND) * 3
    results = {arm: dict(trials=[]) for arm in COMMAND}
    allowed = os.sched_getaffinity(0)
    core = min(allowed)
    try:
        # The single-threaded child inherits this affinity before entering the box.
        os.sched_setaffinity(0, {core})
        for arm in order:
            results[arm]["trials"].append(trial(arm, bits))
    finally:
        os.sched_setaffinity(0, allowed)
    if provenance() != files:
        raise RuntimeError("Benchmark sources, executable or manifest changed while timing")
    for arm, result in results.items():
        rows = result["trials"]
        for key in rows[0]:
            if key not in TIMINGS and len({r[key] for r in rows}) != 1:
                raise RuntimeError(f"Non-repeatable {key} for {arm}")
        for field in TIMINGS:
            result["median_" + field] = median(r[field] for r in rows)
    if len({v["trials"][0]["donor_forecast_sha256"] for v in results.values()}) != 1:
        raise RuntimeError("Donor predictions differed before the fork")
    return dict(input_sha256=digest, input_bytes=INPUT_BYTES, donor_bytes=DONOR_BYTES,
                target_bytes=TARGET_BYTES, seed=97, width=8, threads=1, cpu=core,
                order=order, **files, **results)


if __name__ == "__main__":
    from compare import lock
    with lock():
        print(json.dumps(measure(), indent=2, allow_nan=False))
