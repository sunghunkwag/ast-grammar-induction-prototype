"""Frozen development run. One resumable donor lifetime per paired seed."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal
import time

from checkpoint import load, save
from compare import cpu, digest, inputs, lock
from hiring.controls import calibration, PROOF, check
from hiring.stats import SEEDS, WORLDS, GENERATIONS, ARMS
from judge.hiring import Trial, PROGRAM

ROOT = Path("local/hiring")
REFERENCE = Path("results/paired.csv")
SOURCE = (Path("hiring/run.py"), Path("hiring/stats.py"), Path("compare.py"),
          Path("checkpoint.py"), Path("tests/hiring_test.c"), REFERENCE)


def protocol():
    files = calibration()
    proof = json.loads(PROOF.read_text())
    check(proof["passed"] and proof["files"] == files and
          proof["noop_rejections"]==proof["suffix_checks"]==100 and
          proof["solo_schedules"]==4 and proof["restart"] and proof["legacy_matches"],
          "Rerun hiring calibration before training")
    files.update({str(p):digest(p) for p in SOURCE})
    return files


def path(seed):
    return ROOT/f"seed-{seed:02}.ckpt"


def paired(seed):
    with REFERENCE.open() as f:
        return {(int(r["generation"]),int(r["world"]),r["mode"]):float(r["raw_bits"])
                for r in csv.DictReader(f) if int(r["seed"])==seed}


def receipt(seed, g, kind, t, used, steps):
    return dict(seed=seed,generation=g,stage=kind,steps=steps,
                cpu_seconds=cpu()-used,wall_seconds=time.monotonic()-t)


def run_seed(args):
    seed,files = args
    streams = inputs()
    ref = paired(seed)
    target = path(seed)
    if target.exists():
        state, meta = load(target)
        check(meta["files"]==files and meta["seed"]==seed and
              sha256(state).hexdigest()==meta["states"][-1], "Checkpoint mismatch")
    else:
        state = b""
        meta = dict(seed=seed,files=files,states=[],rules=[],homes=[],rows=[],work=[])
    for g in GENERATIONS[len(meta["states"]):]:
        t, used = time.monotonic(),cpu()
        offset = (g-1)*256
        with Trial(seed,state) as train:
            for w in range(9):
                r = train.score(streams[w][offset:offset+256],w)
                check(r["steps"]==256*128, "Donor work mismatch")
                if g<=2:
                    check(ref[g,w,"shared"]==r["original_bits"], "Donor path changed")
                meta["homes"].append(dict(seed=seed,generation=g,world=w,**r))
            rule = train.rule()
            state = train.snapshot()
        check(rule != bytes(64), "No donor learning")
        meta["rules"].append(rule.hex())
        meta["states"].append(sha256(state).hexdigest())
        meta["work"].append(receipt(seed,g,"donors",t,used,2304*128))
        # Rotate launch order to balance incidental process scheduling.
        k=(seed+g)%len(ARMS)
        for arm in ARMS[k:]+ARMS[:k]:
            t, used = time.monotonic(),cpu()
            executed=0
            for w in WORLDS:
                solo = arm=="solo"
                with Trial(seed,b"" if solo else state,arm,g if solo else 0) as s:
                    initial = s.rule()
                    check(initial == (bytes(64) if arm in ("cold","local","solo") else rule),
                          "Invalid transfer")
                    r = s.score(streams[w][:200],w)
                    final = s.rule()
                    check((final==initial)==(arm=="frozen"), "Frozen or dormant rule")
                executed += r["steps"]
                if g<=2 and not solo:
                    mode = "independent" if arm in ("cold","rule_only") else "shared"
                    check(ref[g,w,mode]==r["original_bits"], "Historical target path changed")
                if arm=="legacy":
                    check(r["raw_bits"]==r["original_bits"], "Inactive control changed its votes")
                r["steps"] += 0 if solo else 128*2304*g
                check(r["steps"]==128*(2304*g+200), "Budget mismatch")
                r["charged_bits"] = r["raw_bits"]+PROGRAM+r["steps"]/65536
                meta["rows"].append(dict(seed=seed,generation=g,world=w,arm=arm,**r))
            meta["work"].append(receipt(seed,g,arm,t,used,executed))
        save(target,state,meta)
        print(f"seed {seed:02} generation {g} verified",flush=True)
    return seed


def interrupt(*_):
    raise KeyboardInterrupt


def worker_start():
    signal.signal(signal.SIGTERM,signal.SIG_DFL)
    signal.signal(signal.SIGINT,signal.SIG_IGN)


def main():
    with lock():
        ROOT.mkdir(exist_ok=True)
        files=protocol()
        start=time.monotonic()
        signal.signal(signal.SIGTERM,interrupt)
        try:
            with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
                done = list(pool.imap_unordered(run_seed,[(s,files) for s in SEEDS]))
            check(sorted(done)==list(SEEDS) and files==protocol(),"Incomplete or changed run")
        except KeyboardInterrupt:
            print("Stopped at last completed local checkpoint",flush=True)
            raise SystemExit(130)
        print(f"Verified all {len(done)} seeds. Elapsed seconds {time.monotonic()-start:.3f}.")


if __name__=="__main__":
    main()
