"""Checkpoint each donor pass. Every newcomer is an isolated fork."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal
import time

from checkpoint import save, load
from compare import inputs, cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start, receipt
from judge.lens import LensSession, HEADS
from lens.controls import PROOF, version
from lens.stats import SEEDS, GENERATIONS, WORLDS, ARMS, PROGRAM_BITS

ROOT = Path("local/lens")


def path(seed):
    return ROOT/f"seed-{seed:02}.ckpt"


def protocol():
    spec = version()
    proof = json.loads(PROOF.read_text())
    check(proof["passed"] and proof["files"] == spec and proof["restored"] and
          proof["noop_rejections"] == proof["suffix_checks"] == 100 and proof["replay_paths"] == 8
          and ARMS[:10] == HEADS, "Run the lens controls first")
    for p in ("lens/run.py", "lens/results/home.csv", "lens/Makefile", "trust/report.py"):
        spec[p] = digest(Path(p))
    return spec


def refs(seed):
    ref = {}
    for table in ("donors", "traces"):
        with Path(f"trust/results/{table}.csv").open() as f:
            for row in csv.DictReader(f):
                if int(row["seed"]) == seed:
                    key = (int(row["generation"]), int(row["world"]), row.get("stage","home"))
                    check(key not in ref, "Duplicate reference")
                    ref[key] = row["trace_sha256"]
    check(len(ref) == 84, "Reference coverage")
    return ref


def run_seed(args):
    seed,spec = args
    fp = path(seed)
    reference = refs(seed)
    streams = inputs()
    if fp.exists():
        state,m = load(fp)
        check(m["files"] == spec and m["seed"] == seed and
              sha256(state).hexdigest() == m["states"][-1], "Checkpoint mismatch")
    else:
        state = b""
        m = dict(seed=seed,files=spec,states=[],rules=[],work=[],homes=[],targets=[],traces=[])
    for g in GENERATIONS[len(m["states"]):]:
        tick, used = time.monotonic(), cpu()
        steps = 0
        with LensSession(seed,state) as train:
            for w in range(9):
                r = train.score(streams[w][256*(g-1):256*g],w)
                check(r["trust_sha256"] == reference[g,w,"home"], "Donor trajectory drift")
                steps += r["steps"]
                m["homes"].append(dict(seed=seed,generation=g,world=w,**r))
            heads = train.heads()
            state = train.snapshot()
        check(steps == 256*2304 and heads[:3] == heads[3:6] == heads[6:] and
              all(h[:48] != bytes(48) for h in heads), "Training mismatch")
        m["work"].append(receipt(seed,g,"home",tick,used,steps))
        m["rules"].append([h.hex() for h in heads[:3]])
        m["states"].append(sha256(state).hexdigest())
        for replay in ((0,g) if (seed+g)%2 else (g,0)):
            tick, used = time.monotonic(), cpu()
            steps = 0
            stage = "solo" if replay else "target"
            for w in WORLDS:
                with LensSession(seed,b"" if replay else state,fork=True,replay=replay) as s:
                    before = s.heads()
                    prior = [bytes(96) if replay else h[:48]+bytes(48) for h in heads[:3]]
                    check(before == prior+[bytes(96)]*3+prior, "Invalid fork")
                    r = s.score(streams[w][:200],w)
                    check(before[6:] == s.heads()[6:], "Frozen selector changed")
                steps += r["steps"]
                check(r["trust_sha256"] == reference[g,w,stage], "Changed reference packet")
                allocated = r["steps"] + (0 if replay else 2304*256*g)
                check(allocated == 256*(2304*g+200) and r["program_bits"] == PROGRAM_BITS,
                      "Unmatched allocation")
                rates = r.pop("rates")
                m["traces"].append(dict(seed=seed,generation=g,world=w,stage=stage,**r))
                pairs = (zip(ARMS[13:],("transfer","joint",*ARMS[:3]),strict=True)
                         if replay else ((a,a) for a in ARMS[:13]))
                for arm,key in pairs:
                    cost = rates[key]
                    bill = cost["raw_bits"]+PROGRAM_BITS+allocated/65536
                    m["targets"].append(dict(seed=seed,generation=g,world=w,arm=arm,**cost,
                                             steps=allocated,program_bits=PROGRAM_BITS,charged_bits=bill))
            m["work"].append(receipt(seed,g,stage,tick,used,steps))
        save(fp,state,m)
        print(f"Seed {seed:02} generation {g} verified",flush=True)
    return seed


def main():
    with lock():
        ROOT.mkdir(exist_ok=True)
        spec = protocol()
        start = time.monotonic()
        signal.signal(signal.SIGTERM,interrupt)
        try:
            with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
                done = list(pool.imap_unordered(run_seed,[(s,spec) for s in SEEDS]))
            check(sorted(done) == list(SEEDS) and protocol() == spec, "Incomplete or changed run")
        except KeyboardInterrupt:
            print("Stopped at last complete checkpoint",flush=True)
            raise SystemExit(130)
        print(f"All {len(done)} seeds verified in {time.monotonic()-start:.3f} seconds.")


if __name__ == "__main__":
    main()
