"""Qualify address generation, causal pricing and replay on public donors."""
import json
from math import fsum, log2
import multiprocessing
from pathlib import Path
import subprocess
import time

from compare import cpu, digest
from fusion.screen import verify
from fusion import stats
from hiring.controls import check
from hiring.run import worker_start
from judge.controls import paired_guard
from judge.fusion import ARMS, BINARY, FusionSession, PROGRAM_BITS
from judge.null_panels import _causal_prefix, excerpts
from judge.oracle import _donors
from judge.trust import TrustSession
from trust.run import protocol

PROOF = Path("build/fusion-proof.json")


def version():
    screen = verify()
    check(screen["eligible"] is True, "Unqualified fusion screen")
    check(ARMS == stats.ARMS and PROGRAM_BITS == stats.PROGRAM_BITS, "Arm or price drift")
    paths = [BINARY, Path("build/fusion_test"), Path("tests/fusion_test.c"),
             Path("judge/fusion.py"), Path("fusion/results/summary.json"),
             Path("trust/results/traces.csv"), Path("trust/results/targets.csv")]
    paths += [Path("fusion") / name for name in
              ("PLAN.md", "controls.py", "stats.py", "worker.c", "generate.h", "generate.c")]
    return {**screen["files"], **protocol(), **{str(p): digest(p) for p in paths}}


def birth(session, arm):
    if arm != "joint":
        for i in range(8):
            program = session.addresses[8*i:8*i+8]
            taps = program[:i]
            check(len(set(taps)) == i and all(1 <= t <= 64 for t in taps)
                  and not any(program[i:]), f"Invalid {arm} birth address in slot {i}")
    if arm in ("uniform", "local"):
        check(session.prior == bytes(256), f"Nonzero {arm} prior")
    return session.addresses, session.prior


def reprice(data, row):
    bits = [int(bit) for byte in data for bit in format(byte, "08b")]
    raw = [16-log2(p[0] if bit else 65536-p[0])
           for bit, p in zip(bits, row["packets"], strict=True)]
    check(row["program_bits"] == 5504 and row["steps"] == 32*len(bits), "Tariff mismatch")
    check(row["rates"]["joint"] == dict(prefix25=fsum(raw[:200]), prefix100=fsum(raw[:800]),
                                        raw_bits=fsum(raw)), "Charge mismatch")
    return [fsum(raw[i:i+8]) for i in range(0, len(raw), 8)]


def panel(job):
    index, w, offset, base, changed, history = job
    used = cpu()
    seed, arm = 72001 + index, ARMS[index % 11]
    with FusionSession(seed) as donor:
        work = sum(donor.score(data, world)["steps"] for world, data in history)
        state = donor.snapshot()
    results, births = [], []
    for data, fast in ((base, False), (base, True), (changed, True)):
        with FusionSession(seed, state, arm=arm) as fork:
            row = fork.score(data, w, True, pipelined=fast)
            births.append(birth(fork, arm))
            results.append(row)
            work += row["steps"]
    a, b, c = results
    check(births[0] == births[1] == births[2], "A future suffix changed birth")
    check(a == b, "No-op mismatch")
    through = _causal_prefix(base, changed, b["packets"], c["packets"])
    verdict = paired_guard(x-y for x, y in zip(reprice(base, a), reprice(base, b), strict=True))
    check(not verdict["accepted"] and verdict["ties"] == 100, "No-op accepted")
    return dict(panel=index, w=w, arm=arm, offset=offset, through_bit=through,
                varies=any(p[7] != p[8] for p in a["packets"]), trace=a["trace_sha256"],
                steps=work, cpu_seconds=cpu()-used)


def match_joint(row, baseline):
    check(row["program_bits"] == 5504 and baseline["program_bits"] == 3456,
          "Comparison tariff changed")
    check(row == dict(baseline, program_bits=5504), "Original trust trace changed")


def replay(data, g):
    with TrustSession(99100, fork=True, replay=g) as reference:
        baseline = reference.score(data, 0, True)
    budget = 256 * (2304*g + 200)
    check(baseline["steps"] == budget, "Wrong reference replay budget")
    steps = baseline["steps"]
    for arm in ("joint", "local"):
        with FusionSession(99100, arm=arm, replay=g) as solo:
            row = solo.score(data, 0, True)
            birth(solo, arm)
        check(row["steps"] == budget and row["program_bits"] == 5504, "Replay accounting")
        if arm == "joint":
            match_joint(row, baseline)
        else:
            # Only the A path receives generated addresses. B must remain identical.
            check(row["b_sha256"] == baseline["b_sha256"], "Local replay changed B")
        steps += row["steps"]
    return steps


def check_state(streams):
    work = 0
    with FusionSession(99101) as donor, TrustSession(99101) as reference:
        for world in range(3):
            data = streams[world][4096:4352]
            a, b = donor.score(data, world, True), reference.score(data, world, True)
            match_joint(a, b)
            work += a["steps"] + b["steps"]
        state, prior = donor.snapshot(), donor.policies()
        original = reference.snapshot()
    check(all(v != bytes(256) for v in prior), "Missing donor policy")
    target = streams[4][4096:4296]
    with TrustSession(99101, original, fork=True) as reference:
        baseline = reference.score(target, 4, True)
        work += baseline["steps"]
    births = {}
    for arm in ARMS[:11]:
        with FusionSession(99101, state, arm=arm) as fork:
            row = fork.score(target, 4, True)
            births[arm] = birth(fork, arm)
            work += row["steps"]
            if arm == "joint":
                match_joint(row, baseline)
            if arm == "pool":
                uninterrupted = row["packets"]
    for i, arm in enumerate(ARMS[:3]):
        check(births[arm] == births[arm+"_frozen"] and births[arm][1] == prior[i],
              f"Incorrect {arm} inheritance")
    check(births["local"] == births["uniform"], "Local and uniform births differ")

    # Restart away from a 256-bit rewrite boundary. Compare against both a
    # continued stream and a single uninterrupted call on the same target.
    with FusionSession(99101, state, arm="pool") as fork:
        prefix = fork.score(target[:81], 4, True)
        with FusionSession(99101, fork.snapshot()) as restored:
            a = fork.score(target[81:], 4, True)
            b = restored.score(target[81:], 4, True)
            check(a == b and fork.snapshot() == restored.snapshot(), "Continuation mismatch")
            check(prefix["packets"] + a["packets"] == uninterrupted, "Restarted world changed")
            work += prefix["steps"] + a["steps"] + b["steps"]
    return work


def main():
    files = version()
    t = time.monotonic()
    for name in ("build/box_test", "build/fusion_test"):
        subprocess.run([name], input=b"", stdout=subprocess.PIPE, timeout=10, check=True)
    _donors()
    streams = [Path(f"worlds/data/{w:02}.bin").read_bytes() for w in range(6)]
    jobs = []
    for sample in excerpts(streams):
        # Two complete independent histories let the agreement prior use both donors.
        worlds = [(sample[1]+d) % 6 for d in (1, 2)]
        jobs.append((*sample, [(w, streams[w][2048:2304]) for w in worlds]))
    with multiprocessing.get_context("fork").Pool(4, initializer=worker_start) as pool:
        panels = pool.map(panel, jobs)
    check(len(panels) == 100 and {r["arm"] for r in panels} == set(ARMS[:11])
          and any(r["varies"] for r in panels), "Degenerate control")
    used = cpu()
    steps = check_state(streams)
    for g in range(1, 5):
        steps += replay(streams[0][4096:4296], g)
    check(files == version(), "Binary or judge drift")
    receipt = dict(passed=True, files=files, noop_rejections=100, suffix_checks=100,
                   restored=True, replay_paths=8, steps=steps+sum(r["steps"] for r in panels),
                   cpu_seconds=cpu()-used+fsum(r["cpu_seconds"] for r in panels),
                   wall_seconds=time.monotonic()-t, panels=panels)
    PROOF.write_text(json.dumps(receipt, indent=2, allow_nan=False)+"\n")
    print({k: v for k, v in receipt.items() if k not in ("panels", "files")})


if __name__ == "__main__":
    main()
