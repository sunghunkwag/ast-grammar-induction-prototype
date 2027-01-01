"""Four-generation transfer, private retention probes, and two replay controls."""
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
from judge.fusion import FusionSession
from fusion.controls import PROOF, version, birth
from fusion.stats import SEEDS, GENERATIONS, WORLDS, ARMS, PROGRAM_BITS
from lens.run import refs

ROOT = Path("local/fusion")


def path(seed):
    return ROOT/f"seed-{seed:02}.ckpt"


def protocol():
    spec = version()
    proof = json.loads(PROOF.read_text())
    check(proof["passed"] and proof["files"] == spec and proof["restored"] and
          proof["noop_rejections"] == proof["suffix_checks"] == 100 and proof["replay_paths"] == 8,
          "Run the fusion controls first")
    for p in ("fusion/run.py","fusion/experiment.mk","lens/run.py","lens/stats.py",
              "fusion/results/home.csv","fusion/results/addresses.gz","trust/results/donors.csv"):
        spec[p] = digest(Path(p))
    return spec


def predict_target(seed,g,w,arm,replay,state,data,prior,reference):
    with FusionSession(seed,b"" if replay else state,arm=arm,replay=replay) as s:
        row = s.score(data[:200],w)
        born, code = birth(s,arm)
        if arm in ARMS[:6]:
            check(code==prior[ARMS.index(arm)%3], "Wrong prior")
        ledger = s.ledger()
        if not replay:
            check(s.policies()==prior, "Target changed donor policy")
    allocated = row["steps"]+(0 if replay else 2304*256*g)
    check(allocated==256*(2304*g+200) and row["program_bits"]==PROGRAM_BITS,
          "Unmatched allocation")
    expected = 0 if arm=="joint" else 7*(6+72*replay)
    check(ledger==(9*g,72*g+6,9*g+1,expected,expected), "Proposal budget mismatch")
    if arm=="joint":
        stage = "solo" if replay else "target"
        check(row["trace_sha256"]==reference[g,w,stage], "Control packet drift")
    if not replay:
        pairs = (("joint","joint"),("transfer","transfer"),("cold","cold")) if arm=="joint" else ((arm,"joint"),)
    elif arm=="joint":
        pairs = (("solo","transfer"),("solo_blend","joint"))
    else:
        pairs = (("solo_local","joint"),)
    rates = row.pop("rates")
    targets = []
    for label,key in pairs:
        raw = rates[key]
        bill = raw["raw_bits"]+PROGRAM_BITS+allocated/65536
        targets.append(dict(seed=seed,generation=g,world=w,arm=label,**raw,
                            steps=allocated,program_bits=PROGRAM_BITS,charged_bits=bill))
    trace = dict(seed=seed,generation=g,world=w,arm=pairs[0][0],**row,
                 addresses=born.hex(),prior_sha256=sha256(code).hexdigest(),
                 visits=ledger[0],blocks=ledger[1],syntheses=ledger[2],
                 proposals=ledger[3],changed=ledger[4])
    return trace,targets


def run_seed(args):
    seed,spec = args
    fp = path(seed)
    reference = refs(seed)
    streams = inputs()
    if fp.exists():
        state,m = load(fp)
        check(m["files"]==spec and m["seed"]==seed and sha256(state).hexdigest()==m["states"][-1],
              "Checkpoint mismatch")
    else:
        state = b""
        m = dict(seed=seed,files=spec,states=[],rules=[],work=[],homes=[],targets=[],traces=[],retention=[])
    for g in GENERATIONS[len(m["states"]):]:
        tick,used = time.monotonic(),cpu()
        steps = 0
        with FusionSession(seed,state) as train:
            for w in range(9):
                row = train.score(streams[w][256*(g-1):256*g],w)
                check(row["trace_sha256"]==reference[g,w,"home"],"Donor trajectory changed")
                steps += row["steps"]
                m["homes"].append(dict(seed=seed,generation=g,world=w,**row))
            prior = train.policies()
            state = train.snapshot()
            check(train.ledger()==(9*g,72*g,9*g,0,0),"Wrong donor ledger")
        check(steps==256*2304 and len(set(prior))==3 and all(p!=bytes(256) for p in prior),
              "Inactive donor policy")
        m["work"].append(receipt(seed,g,"home",tick,used,steps))
        m["rules"].append([h.hex() for h in prior])
        m["states"].append(sha256(state).hexdigest())

        tick,used = time.monotonic(),cpu()
        steps = 0
        for w in range(9):
            # Independent continuation of the familiar world from an identical state.
            with FusionSession(seed,state) as probe:
                r = probe.score(streams[w][:200],w)
            steps += r["steps"]
            m["retention"].append(dict(seed=seed,generation=g,world=w,**r["rates"]["joint"],
                                       steps=r["steps"],trace_sha256=r["trace_sha256"]))
        m["work"].append(receipt(seed,g,"retention",tick,used,steps))
        jobs = [(a,0) for a in ARMS[:11]]+[("joint",g),("local",g)]
        shift = (seed+g)%len(jobs)
        for arm,replay in jobs[shift:]+jobs[:shift]:
            tick,used = time.monotonic(),cpu()
            steps = 0
            for w in WORLDS:
                trace,targets = predict_target(seed,g,w,arm,replay,state,streams[w],prior,reference)
                steps += trace["steps"]
                m["traces"].append(trace)
                m["targets"].extend(targets)
            m["work"].append(receipt(seed,g,trace["arm"],tick,used,steps))
        save(fp,state,m)
        print(f"Seed {seed:02} generation {g} verified",flush=True)
    return seed


def main():
    with lock():
        ROOT.mkdir(exist_ok=True)
        spec = protocol()
        t = time.monotonic()
        signal.signal(signal.SIGTERM,interrupt)
        try:
            with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
                done = list(pool.imap_unordered(run_seed,[(s,spec) for s in SEEDS]))
            check(sorted(done)==list(SEEDS) and protocol()==spec, "Incomplete or changed run")
        except KeyboardInterrupt:
            print("Stopped at last complete generation per seed",flush=True)
            raise SystemExit(130)
        print(f"All {len(done)} seeds verified in {time.monotonic()-t:.3f} seconds.")


if __name__=="__main__":
    main()
