"""Run the registered public steering pilot from mind/ in an unused directory."""
import argparse
import csv
import fcntl
from functools import partial
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import signal
from struct import pack
from time import perf_counter

from . import panel, report
from .client import Client


def digest(payload):
    return sha256(payload).hexdigest()


def trace_hash(q):
    return digest(pack("<512H", *q))


def tariff(generation, arm, prefix, variant="first"):
    n = 8 * prefix
    history = generation * 9 * 256 * 8
    if arm in ("replay", "blend"):
        history = history * n // 1600
    return 2208 + 8 * (variant == "rate"), 16 * (2 * n + history)


def run_seed(seed, *, output, donors, targets, variant):
    started = perf_counter()
    visits, early, retention, rows = [], {}, {}, []
    trained = evaluated = replayed = probed = 0
    with Client(seed, variant=variant) as c:
        for g in report.GENERATIONS:
            start = (g - 1) * 256
            raw = []
            for i, stream in enumerate(donors):
                if g in (1, 2):
                    probe = stream[256:320]
                if g == 2:
                    late = c.probe(probe, i)
                    probed += len(late)
                    changed = sum(a != b for a, b in zip(early[i], late, strict=True))
                    retention[panel.DONORS[i]] = dict(before=trace_hash(early[i]),
                                                      after=trace_hash(late), changed=changed)
                result = c.score(stream[start:start + 256], i)
                trained += result["bytes"] * 8
                raw.append(result["raw_bits"])
                if g == 1:
                    early[i] = c.probe(probe, i)
                    probed += len(early[i])

            state = c.snapshot()
            if trained != g * 18432:
                raise RuntimeError("Donor history mismatch")
            visits.append(dict(generation=g, sha256=digest(state), donor_raw_bits=raw, stats=c.stats()))
            for name, stream in zip(panel.TARGETS, targets, strict=True):
                losses = c.target(stream)
                evaluated += 8 * len(stream)
                replayed += trained
                for arm in report.ARMS:
                    for p in report.PREFIXES:
                        rows.append((seed, g, name, arm, p, losses[arm, p], *tariff(g, arm, p, variant)))
            if c.snapshot() != state:
                raise RuntimeError(f"Donor state changed during evaluation at seed {seed}, generation {g}")

        # An actual interrupted run must reproduce the next 512 forecasts and all updates.
        checkpoint = output / f"seed-{seed:02d}.state"
        checkpoint.write_bytes(state)
        tail = donors[-1][1024:1088]
        reference = c.score(tail, 8, trace=True)["probs"]
        post = digest(c.snapshot())
    with Client(seed, checkpoint.read_bytes(), variant=variant) as restored:
        resumed = restored.score(tail, 8, trace=True)["probs"]
        if reference != resumed or digest(restored.snapshot()) != post:
            raise RuntimeError(f"Checkpoint wake failed at seed {seed}")

    # Recipient arms share the fresh native trajectory. A second trajectory gets
    # each fresh bit plus the full replay allocation. Include disposable tests.
    physical = dict(donor=trained, recipient_fresh=evaluated, cycle_fresh=evaluated,
                    cycle_extra=replayed, retention=probed, wake=len(reference) + len(resumed))
    audit = dict(seed=seed, visits=visits, retention=retention, wake=trace_hash(reference),
                 post_wake_state=post, state_bytes=len(state), native_ticks=physical,
                 native_steps=16 * sum(physical.values()))
    if variant != "first":
        audit["variant"] = variant
    return rows, audit, perf_counter() - started


def stop(signum, frame):
    # Unwind Client contexts on worker termination so sandbox pipes are closed.
    raise SystemExit(128 + signum)


def worker_init():
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    signal.signal(signal.SIGTERM, stop)


def run(output, jobs, variant):
    started = perf_counter()
    donors, targets = panel.load()
    output.mkdir(parents=True, exist_ok=False)
    task = partial(run_seed, output=output, variant=variant, donors=[d[:1088] for d in donors],
                   targets=[t[:200] for t in targets])
    times = {}
    with multiprocessing.get_context("spawn").Pool(jobs, initializer=worker_init) as pool:
        with (output / "results.tmp").open("x", newline="") as scores, \
             (output / "audit.jsonl").open("x") as audits:
            writer = csv.writer(scores, lineterminator="\n")
            writer.writerow(report.FIELDS)
            for rows, audit, elapsed in pool.imap(task, report.SEEDS):
                writer.writerows(rows)
                print(json.dumps(audit, sort_keys=True, separators=(",", ":"), allow_nan=False),
                      file=audits, flush=True)
                times[audit["seed"]] = elapsed
                print(f"Finished seed {audit['seed']} in {elapsed:.2f} seconds", flush=True)
        pool.close()
        pool.join()
    with (output / "results.tmp").open() as f:
        report.read(f)
    timing = dict(jobs=jobs, seed_seconds=times, total_seconds=perf_counter() - started)
    (output / "timing.json").write_text(json.dumps(timing, indent=2) + "\n")
    (output / "results.tmp").rename(output / "results.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=2)
    parser.add_argument("--output", type=Path, default=Path("local/steering"))
    parser.add_argument("--variant", choices=("first", "pooled", "rate"), default="first")
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, stop)
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    Path("local").mkdir(exist_ok=True)
    with Path("local/comparison.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock.seek(0)
        lock.truncate()
        print(os.getpid(), file=lock, flush=True)
        run(args.output, args.jobs, args.variant)
