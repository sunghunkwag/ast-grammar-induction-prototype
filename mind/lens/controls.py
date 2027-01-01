"""Calibrate the lens worker on public donor excerpts before the comparison."""
import json
from math import fsum, log2
import multiprocessing
from pathlib import Path
import subprocess
import time

from compare import cpu, digest
from hiring.controls import check
from hiring.run import worker_start
from judge.controls import paired_guard
from judge.hiring import Trial
from judge.lens import BINARY, LensSession
from judge.null_panels import _causal_prefix, excerpts
from judge.oracle import _donors
from lens.screen import DEST, files as screen_spec

PROOF = Path("build/lens-proof.json")


def version():
    files = screen_spec()
    decision = json.loads((DEST / "screen.json").read_text())
    check(decision["files"] == files and decision["eligible"] is True
          and decision["overall"]["savings_pct"]["best_bit"] >= 2, "Unqualified lens screen")
    check(digest(DEST / "home.csv") == decision["home_sha256"], "Changed screen evidence")
    paths = [BINARY, Path("build/lens_test"), Path("tests/lens_test.c"), DEST / "screen.json",
             Path("lens/PLAN.md"), Path("lens/route.c"), Path("lens/route.h"),
             Path("lens/worker.c"), Path("lens/controls.py"), Path("judge/lens.py"),
             Path("lens/stats.py"), Path("trust/results/traces.csv"), Path("trust/results/targets.csv")]
    return {**files, **{str(p): digest(p) for p in paths}}


def reprice(data, result):
    """Reconstruct the ten new predictions independently of the scorer's slot map."""
    bits = [int(b) for byte in data for b in format(byte, "08b")]
    check(result["program_bits"] == 3456 and result["steps"] == 32 * len(bits),
          "Invalid lens tariff")
    names = ("geometry", "credit", "memory", "geometry_reset", "credit_reset", "memory_reset",
             "geometry_frozen", "credit_frozen", "memory_frozen", "half")
    prices = {}
    for slot, name in enumerate(names, 12):
        raw = [16-log2(p[slot] if bit else 65536-p[slot])
               for bit, p in zip(bits, result["packets"], strict=True)]
        rates = dict(prefix25=fsum(raw[:200]), prefix100=fsum(raw[:800]), raw_bits=fsum(raw))
        check(rates == result["rates"][name], f"Independent price mismatch for {name}")
        prices[name] = [fsum(raw[i:i+8]) for i in range(0, len(raw), 8)]
    return prices


def panel(job):
    index, w, offset, base, changed, history = job
    used = cpu()
    seed = 72001 + index
    with LensSession(seed) as donor:
        work = donor.score(history, (w+1) % 6)["steps"]
        state = donor.snapshot()
    results = []
    for data, fast in ((base, False), (base, True), (changed, True)):
        with LensSession(seed, state, fork=True) as fork:
            row = fork.score(data, w, True, pipelined=fast)
            results.append(row)
            work += row["steps"]
    a, b, c = results
    check(a == b, "No-op mismatch")
    through = _causal_prefix(base, changed, b["packets"], c["packets"])
    left, right = reprice(base, a), reprice(base, b)
    for name in left:
        verdict = paired_guard(x-y for x, y in zip(left[name], right[name], strict=True))
        check(not verdict["accepted"] and verdict["ties"] == 100, f"No-op accepted for {name}")
    return dict(panel=index, w=w, offset=offset, through_bit=through,
                varies=any(p[7] != p[8] for p in a["packets"]), trace=a["trace_sha256"],
                steps=work, cpu_seconds=cpu()-used)


def replay(data, g):
    """Rebuild each path independently from complete, already disclosed bytes."""
    with LensSession(99100, fork=True, replay=g) as solo:
        a = solo.score(data, 0, True)
    steps = a["steps"]
    for slot in (7, 8):
        tape, indices = bytearray(), []
        for n in range(8, 201, 8):
            indices.extend(range(len(tape)*8, len(tape)*8+64))
            tape.extend(data[n-8:n])
            if n < 200:
                source = data[:n] if slot == 7 else data[n-8:n]
                tape.extend(source[i % len(source)] for i in range(-96*g, 0))
        with Trial(99100, arm="cold") as plain:
            b = plain.score(bytes(tape), 0, True)
        check([p[slot] for p in a["packets"]] == [b["pairs"][i][0] for i in indices],
              "Replay path changed")
        check(a["steps"] == 2*b["steps"] == 256*(2304*g+200), "Replay accounting")
        steps += b["steps"]
    return steps


def check_state(streams):
    work = 0
    with LensSession(99101) as donor:
        for w in range(3):
            work += donor.score(streams[w][4096:4352], w)["steps"]
        state, heads = donor.snapshot(), donor.heads()
    with LensSession(99101, state, fork=True) as fork:
        initial = fork.heads()
        check(len(initial) == 9 and all(h[48:] == bytes(48) for h in initial),
              "Inherited optimizer")
        for j in range(3):
            check(initial[j][:48] == initial[j+6][:48] == heads[j][:48] != bytes(48)
                  and initial[j+3] == bytes(96), "Incorrect selector inheritance")
        work += fork.score(streams[4][4096:4177], 4)["steps"]
        checkpoint = fork.snapshot()
        with LensSession(99101, checkpoint) as restored:
            check(restored.heads() == fork.heads(), "Changed restored selector")
            a = fork.score(streams[4][4177:4300], 4, True)
            b = restored.score(streams[4][4177:4300], 4, True)
            work += a["steps"] + b["steps"]
            check(a == b and fork.snapshot() == restored.snapshot(), "Continuation mismatch")
        final = fork.heads()
        check(final[6:] == initial[6:], "Frozen selector or optimizer changed")
        check(all(final[j][:48] != initial[j][:48] and final[j][48:] != bytes(48)
                  for j in range(6)), "Dormant active selector")
    return work


def main():
    files = version()
    t = time.monotonic()
    for name in ("build/box_test", "build/lens_test"):
        subprocess.run([name], input=b"", stdout=subprocess.PIPE, timeout=10, check=True)
    _donors()
    streams = [Path(f"worlds/data/{w:02}.bin").read_bytes() for w in range(6)]
    jobs = [(*j, streams[(j[1]+1) % 6][2048:2144]) for j in excerpts(streams)]
    with multiprocessing.get_context("fork").Pool(4, initializer=worker_start) as pool:
        panels = pool.map(panel, jobs)
    check(len(panels) == 100 and any(r["varies"] for r in panels), "Degenerate control")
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
