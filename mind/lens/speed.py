"""Time the actual panel including control and shadow updates on one core."""
import json
from pathlib import Path
from statistics import median
from compare import digest
from hiring.controls import check
from hiring.speed import speech
from trust.speed import trial

def measure():
    data, sha = speech()
    path = Path("build/lens_rate")
    samples = [trial(path,data,32) for _ in range(3)]
    check(len({(x["checksum"], x["state_changes"]) for x in samples}) == 1,
          "Timing trajectory drift")
    return dict(input_sha256=sha, bytes=len(data), binary_sha256=digest(path),
                benchmark_sha256=digest(Path("tests/lens_rate.c")), trials=samples,
                median_steps_per_cpu_s=median(x["steps_per_cpu_s"] for x in samples))

if __name__ == "__main__":
    print(json.dumps(measure(),indent=2))
