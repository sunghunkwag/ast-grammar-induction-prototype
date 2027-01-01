"""Home-only checks for the coupled readout, frozen reference and replay."""
from hashlib import sha256
import json
from math import fsum, log2
import multiprocessing
from pathlib import Path
from struct import Struct
import subprocess
import time

from compare import cpu, digest, lock
from coupled import stats
from fusion.run import protocol as fusion_protocol
from hiring.controls import check
from hiring.run import worker_start
from judge.controls import paired_guard
from judge.coupled import BINARY, HEADS, PROGRAM_BITS, CoupledSession
from judge.fusion import FusionSession
from judge.null_panels import _causal_prefix, excerpts
from judge.oracle import _donors

PROOF = Path("build/coupled-proof.json")
_PACKET = Struct("<27H")
_WEIGHTS = Struct("<289f")


def version():
    files = fusion_protocol()
    study = Path("fusion/results/study.json")
    previous = json.loads(study.read_text())
    check(previous["files"] == files, "Fusion protocol drift")
    for name in ("donors.csv", "traces.csv", "targets.csv", "states.csv", "retention.csv"):
        path = study.parent / name
        files[str(path)] = digest(path)
        check(files[str(path)] == previous["evidence"][name], f"Changed fusion {name}")
    screen = Path("interaction/results/summary.json")
    home = screen.parent / "home.csv"
    decision = json.loads(screen.read_text())
    check(decision["decision"] == "implement" and decision["pooled"]["lower_pct"] >= 2
          and digest(home) == decision["home_sha256"], "Unqualified interaction screen")
    check(PROGRAM_BITS == stats.PROGRAM_BITS == 14752 and
          HEADS == tuple(m+s for m in stats.METHODS for s in stats.SUFFIXES), "Scoring drift")
    paths = [study, screen, home, BINARY, Path("build/coupled_test"),
             Path("tests/coupled_test.c"), Path("judge/coupled.py")]
    paths += [Path("coupled") / name for name in
              ("PLAN.md", "Makefile", "net.c", "net.h", "worker.c", "controls.py", "stats.py", "run.py")]
    return {**files, **{str(path): digest(path) for path in paths}}


def _prices(data, result):
    """Independently price all new forecasts and the original joint forecast."""
    packets = result["packets"]
    bits = [int(b) for byte in data for b in format(byte, "08b")]
    check(result["steps"] == 32*len(bits) and result["program_bits"] == 14752,
          "Incorrect coupled work or tariff")
    check(sha256(b"".join(_PACKET.pack(*p) for p in packets)).hexdigest() == result["all_sha256"],
          "Full packet digest mismatch")
    prices = {}
    for name, slot in zip(("joint",) + HEADS, (0, *range(12, 27)), strict=True):
        raw = [16-log2(p[slot] if bit else 65536-p[slot])
               for bit, p in zip(bits, packets, strict=True)]
        rates = dict(prefix25=fsum(raw[:200]), prefix100=fsum(raw[:800]), raw_bits=fsum(raw))
        check(result["rates"][name] == rates, f"Independent pricing failed for {name}")
        prices[name] = [fsum(raw[i:i+8]) for i in range(0, len(raw), 8)]
    return prices


def panel(job):
    index, world, offset, base, changed, history = job
    seed = 72001 + index
    with CoupledSession(seed) as donor:
        steps = donor.score(history, (world+1) % 6)["steps"]
        state = donor.snapshot()
    rows = []
    for data, fast in ((base, False), (base, True), (changed, True)):
        with CoupledSession(seed, state, arm="pool") as learner:
            row = learner.score(data, world, trace=True, pipelined=fast)
            steps += row["steps"]
            rows.append(row)
    a, b, c = rows
    check(a == b, "Pipelining changed the forecast")
    through = _causal_prefix(base, changed, b["packets"], c["packets"])
    left, right = _prices(base, a), _prices(base, b)
    for name in left:
        verdict = paired_guard(x-y for x, y in zip(left[name], right[name], strict=True))
        check(not verdict["accepted"] and verdict["ties"] == 100, f"No-op accepted for {name}")
    return dict(panel=index, w=world, offset=offset, through_bit=through, steps=steps,
                trace=a["all_sha256"], baseline=a["trace_sha256"],
                varies=any(len(set(p[12:])) > 1 for p in a["packets"]))


def _compare(learner, reference, data, world):
    """Run a separate copy of the original worker on the same scored bits."""
    row = learner.score(data, world, trace=True)
    old = reference.score(data, world, trace=True)
    check(row["program_bits"] == 14752 and old["program_bits"] == 5504,
          "Incorrect reference charge")
    for key in ("steps", "trace_sha256", "a_sha256", "b_sha256", "mean_trust"):
        check(row[key] == old[key], f"Reference mismatch in {key}")
    check([p[:12] for p in row["packets"]] == old["packets"], "Original packet changed")
    check(all(row["rates"][k] == cost for k, cost in old["rates"].items()),
          "Original prediction loss changed")
    check((learner.addresses, learner.prior, learner.ledger(), learner.policies(), learner.heads())
          == (reference.addresses, reference.prior, reference.ledger(),
              reference.policies(), reference.heads()), "Fusion state changed")
    return row, row["steps"] + old["steps"]


def check_state(streams):
    seed, work = 99101, 0
    with CoupledSession(seed) as donor, FusionSession(seed) as reference:
        for w in range(3):
            _, steps = _compare(donor, reference, streams[w][4096:4352], w)
            work += steps
        state, old_state = donor.snapshot(), reference.snapshot()
        learned = donor.weights()
    with CoupledSession(seed, state) as restored:
        check(restored.snapshot() == state and restored.weights() == learned,
              "Donor snapshot changed on restore")

    data = streams[4][4096:4296]
    for arm in ("pool", "joint", "local"):
        with (CoupledSession(seed, state, arm=arm) as learner,
              FusionSession(seed, old_state, arm=arm) as reference):
            initial = learner.weights()
            row, steps = _compare(learner, reference, data, 4)
            work += steps
            if arm != "pool":
                continue
            uninterrupted = row["packets"]
            _prices(data, row)
            final = learner.weights()
            for i in range(0, 15, 5):
                check(initial[i:i+3] == learned[i:i+3] and initial[i] == initial[i+4]
                      and initial[i] != bytes(_WEIGHTS.size)
                      and initial[i+3] == bytes(_WEIGHTS.size), "Incorrect birth weights")
                check(final[i+4] == initial[i+4] and final[i] != initial[i]
                      and final[i+3] != initial[i+3], "Frozen or active head mismatch")
                check(not any(_WEIGHTS.unpack(final[i+1])[49:]), "Self-only interaction changed")

    # Split away from the 64-tick history and 256-tick rewrite boundaries.
    with CoupledSession(seed, state, arm="pool") as learner:
        prefix = learner.score(data[:81], 4, trace=True)
        with CoupledSession(seed, learner.snapshot()) as again:
            check(again.weights() == learner.weights(), "Restored weights differ")
            a = learner.score(data[81:], 4, trace=True)
            b = again.score(data[81:], 4, trace=True, pipelined=False)
            check(a == b and learner.snapshot() == again.snapshot(), "Restart mismatch")
            check(prefix["packets"] + a["packets"] == uninterrupted,
                  "Splitting a target changed its trajectory")
            work += prefix["steps"] + a["steps"] + b["steps"]
    return work


def replay(data, generation):
    work = 0
    for arm in ("joint", "local"):
        with (CoupledSession(99100, arm=arm, replay=generation) as solo,
              FusionSession(99100, arm=arm, replay=generation) as reference):
            row, steps = _compare(solo, reference, data, 0)
            check(row["steps"] == 256*(2304*generation+200), "Incorrect replay budget")
            work += steps
    return work


def measure():
    t, used = time.monotonic(), cpu()
    files = version()
    subprocess.run(["build/box_test"], input=b"", stdout=subprocess.PIPE, timeout=10, check=True)
    subprocess.run(["build/coupled_test"], timeout=30, check=True)
    _donors()
    streams = [Path(f"worlds/data/{w:02}.bin").read_bytes() for w in range(6)]
    jobs = [(*job, streams[(job[1]+1) % 6][2048:2304]) for job in excerpts(streams)]
    with multiprocessing.get_context("fork").Pool(4, initializer=worker_start) as pool:
        panels = pool.map(panel, jobs)
        pool.close()
        pool.join()
    check(len(panels) == 100 and any(r["varies"] for r in panels), "Degenerate controls")
    steps = sum(p["steps"] for p in panels) + check_state(streams)
    for g in range(1, 5):
        steps += replay(streams[0][4096:4296], g)
    check(files == version(), "Calibration source or binary drift")
    return dict(passed=True, files=files, noop_rejections=100, suffix_checks=100,
                restored=True, gradients=True, replay_paths=8, steps=steps, panels=panels,
                cpu_s=cpu()-used, elapsed_s=time.monotonic()-t)


def main():
    with lock():
        report = measure()
        PROOF.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
        print({k: v for k, v in report.items() if k not in ("files", "panels")}, flush=True)


if __name__ == "__main__":
    main()
