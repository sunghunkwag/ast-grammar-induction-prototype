"""Judge calibration on public development bytes and separate synthetic sanity checks."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
from statistics import fmean
import time

from .referee import Session


def paired_guard(gains):
    """One-sided exact paired sign test, with ties excluded from the binomial count.

    Positive gain means the challenger uses fewer charged bits. This guard
    addresses direction and requires a positive mean as well. It does not make
    overlapping samples or multiple proposals statistically independent.
    """
    values = list(gains)
    if not values or not all(map(math.isfinite, values)):
        raise ValueError("Expected finite paired gains")
    wins = sum(v > 0 for v in values)
    losses = sum(v < 0 for v in values)
    n = wins + losses
    p = sum(math.comb(n, j) for j in range(wins, n + 1)) / (1 << n)
    delta = fmean(values)
    return dict(pairs=len(values), wins=wins, losses=losses, ties=len(values) - n,
                mean_bits_saved=delta, one_sided_p=p,
                accepted=len(values) >= 100 and delta > 0 and p < 0.05)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _excerpts(paths):
    # Distinct non-overlapping windows. These are protocol checks, not an
    # estimate of the learner's generalization across independent worlds.
    windows = []
    for index, path in enumerate(paths):
        data = path.read_bytes()
        world = int(path.stem) if path.stem.isdecimal() else index
        windows.extend((world, str(path), i, data[i:i+8]) for i in range(0, len(data)-7, 8))
    if len(windows) < 100:
        raise ValueError("Provide at least 100 complete eight-byte windows")
    return random.Random(7103).sample(windows, 100)


def calibrate(binary, paths, width=4):
    started = time.monotonic()
    rows = []
    for i, (world, path, offset, excerpt) in enumerate(_excerpts(paths)):
        seed = 31013 + i
        # Exactly the same learner and observations through two independent
        # processes. The only intervention is grouping reveal and next request.
        with Session(binary, seed, width) as a, Session(binary, seed, width) as b:
            left = a.score(excerpt, world, trace=True, pipelined=False)
            right = b.score(excerpt, world, trace=True)
            if left != right:
                raise RuntimeError(f"No-op changed the score or predictions at trial {i}")
        rows.append(dict(seed=seed, world=world, path=path, offset=offset, sha256=_sha(excerpt),
                         baseline=left["charged_bits"], challenger=right["charged_bits"]))
    noop = paired_guard(r["baseline"] - r["challenger"] for r in rows)

    # Independent synthetic controls. Compare a fixed 0.75 forecast against
    # an unbiased one on 100 fresh 64-bit draws from Bernoulli(0.875).
    rng = random.Random(913)
    gains = []
    for _ in range(100):
        ones = sum(rng.random() < 0.875 for _ in range(64))
        gains.append(64 + ones * math.log2(0.75) + (64 - ones) * math.log2(0.25))
    positive = paired_guard(gains)
    negative = paired_guard(-v for v in gains)
    noisy = paired_guard([1.0] * 52 + [-1.0] * 48)
    passed = (not noop["accepted"] and noop["ties"] == 100 and positive["accepted"]
              and not negative["accepted"] and not noisy["accepted"])
    return dict(passed=passed, null=noop, synthetic_positive=positive, synthetic_negative=negative,
                noisy_positive_mean=noisy, width=width, bytes_per_trial=8, trials=rows,
                binary_sha256=_sha(binary.read_bytes()),
                sources={str(p): _sha(p.read_bytes()) for p in paths},
                elapsed_seconds=time.monotonic() - started)


def throughput(binary, source):
    """Report the complete prediction/reveal path, excluding process creation."""
    data = source.read_bytes()[:2048]
    rates = []
    reference = None
    for _ in range(3):
        with Session(binary, 97, 8) as session:
            start = time.monotonic()
            result = session.score(data, 0)
            elapsed = time.monotonic() - start
            if reference is not None and result != reference:
                raise RuntimeError("Throughput trials are not deterministic")
            reference = result
            rates.append(8 * len(data) / elapsed)
    return dict(width=8, seed=97, source=str(source), prefix_sha256=_sha(data),
                score=reference, bits_per_wall_second=rates,
                median_bits_per_wall_second=statistics.median(rates))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=Path("build/learner"))
    parser.add_argument("--source", action="append", type=Path)
    parser.add_argument("--out", type=Path, default=Path("build/controls.json"))
    args = parser.parse_args()
    donors = [Path(f"worlds/data/{i:02}.bin") for i in range(6)]
    paths = args.source or [p for p in donors if p.is_file()] or [Path("core/box.c")]
    result = calibrate(args.binary, paths)
    result["judge_throughput"] = throughput(args.binary, paths[0])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "trials"}, indent=2))
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
