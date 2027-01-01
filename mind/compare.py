"""Matched, resumable development comparison. Only the trusted parent reads files."""
import argparse
import csv
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import signal
import subprocess
import time

from checkpoint import load, save, publish, fetch
from judge.referee import Session

BINARY = Path("build/learner")
MANIFEST = Path("worlds/manifest.tsv")
MODES = ("shared", "independent", "lottery")
WIDTH = 8
BASE = Path("local")
LATEST = BASE/"comparison.ckpt"
# Last job is a normal shared lifetime. No result-dependent selection.
JOBS = [(s, m, g) for s in range(1,17) for m in (1,2,0) for g in (1,2)]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inputs(manifest=MANIFEST):
    rows = list(csv.DictReader(manifest.read_text().splitlines(), delimiter="\t"))
    streams = {}
    for r in rows:
        k = int(r["id"])
        if k in streams:
            raise ValueError("Duplicate stream")
        path = Path(f"worlds/data/{k:02d}.bin")
        if digest(path) != r["sha256"] or path.stat().st_size < 4096:
            raise ValueError(f"Incorrect stream {k}")
        streams[k] = path.read_bytes()
    return streams


def lock():
    BASE.mkdir(exist_ok=True)
    handle = (BASE/"comparison.lock").open("a+")
    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    handle.seek(0)
    handle.truncate()
    print(os.getpid(), file=handle, flush=True)
    return handle


def stop():
    with (BASE/"comparison.lock").open("r") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            pid = int(handle.read())
            if b"compare.py" not in Path(f"/proc/{pid}/cmdline").read_bytes():
                raise RuntimeError("Driver identity mismatch")
            os.kill(pid, signal.SIGTERM)
            return
    print("No active comparison")


def compare_one(streams, seed, mode, gen, snapshot):
    offset = (gen-1)*256
    rows = []
    with Session(BINARY,seed,WIDTH,snapshot) as s:
        if not snapshot:
            s.configure(mode)
        for world in range(9):
            result = s.score(streams[world][offset:offset+256], world)
            rows.append(dict(world=world, **result))
        birth = s.snapshot()
    # A fresh process per target prevents cross-contamination. Score each bit only once.
    for world in range(9,15):
        data = streams[world][:200]
        with Session(BINARY,seed,WIDTH,birth) as newcomer:
            stats = newcomer.score(data, world, trace=True)
        probabilities = stats.pop("probs")
        losses = []
        for i,q in enumerate(probabilities):
            bit = (data[i//8] >> (7-i%8)) & 1
            losses.append(16-math.log2(q if bit else 65536-q))
        if math.fsum(losses) != stats["raw_bits"]:
            raise RuntimeError("Independent score mismatch")
        rows.append(dict(world=world, prefix25=math.fsum(losses[:200]),
                         prefix100=math.fsum(losses[:800]), **stats))
    return birth, rows


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+r.ru_utime+r.ru_stime


def calibrations():
    proof = json.loads(Path("build/controls.json").read_text())
    if (not proof["passed"] or proof["null"]["ties"] < 95
            or proof["binary_sha256"] != digest(BINARY)
            or any(digest(Path(p)) != sha for p,sha in proof["sources"].items())):
        raise RuntimeError("Run and pass the independent controls first")
    null = json.loads(Path("build/null_panels.json").read_text())
    if (not null["passed"] or null["decisions"] != 100 or null["false_accepts"] > 5
            or null["causal_checks"] != 100 or null["binary_sha256"] != digest(BINARY)
            or null["donor_sha256"] != [digest(Path(f"worlds/data/{i:02d}.bin")) for i in range(6)]):
        raise RuntimeError("No-op or suffix controls did not qualify")
    subprocess.run(["build/box_test"],check=True,timeout=10)
    files = [Path("PLAN.md"),MANIFEST,BINARY,Path("compare.py"),Path("judge/referee.py"),
             Path("judge/controls.py"),Path("judge/null_panels.py"),Path("checkpoint.py"),*Path("core").glob("*.[ch]")]
    return {str(p):digest(p) for p in sorted(files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish",action="store_true",help="Publish to the isolated state ref")
    parser.add_argument("--recover-remote",action="store_true")
    parser.add_argument("--stop",action="store_true")
    args = parser.parse_args()
    if args.stop:
        return stop()
    with lock():
        spec = calibrations()
        streams = inputs()
        if set(streams) != set(range(15)):
            raise ValueError("Expected exactly fifteen development kinds")
        if args.recover_remote:
            fetch(LATEST)
        state,meta = (load(LATEST) if LATEST.exists() else
                      (b"",dict(files=spec, jobs=[], last_published=time.time())))
        if spec != meta["files"]:
            raise RuntimeError("Configuration drift. Keep the old snapshot intact.")
        for job in JOBS[len(meta["jobs"]):]:
            seed,mode,gen = job
            initial = time.monotonic(),cpu()
            state, rows = compare_one(streams,seed,mode,gen,state if gen==2 else b"")
            meta["jobs"].append(dict(seed=seed, mode=MODES[mode], generation=gen,
                               rows=rows, state_sha256=hashlib.sha256(state).hexdigest(),
                               wall_seconds=time.monotonic()-initial[0], cpu_seconds=cpu()-initial[1]))
            meta.update(seed=seed,width=WIDTH)
            save(LATEST,state,meta)
            print(len(meta["jobs"]),seed,MODES[mode],gen,meta["jobs"][-1]["wall_seconds"],flush=True)
            if args.publish and time.time()-meta["last_published"] >= 1750:
                print("Published",publish(LATEST),flush=True)
                meta["last_published"] = time.time()
        if args.publish:
            print("Published",publish(LATEST),flush=True)


if __name__ == "__main__":
    main()
