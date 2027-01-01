"""One continual donor and twelve isolated evaluation branches per generation and seed."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal
import time

from checkpoint import save,load
from compare import inputs,cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start,receipt
from judge.trust import TrustSession
from trust.controls import PROOF,version
from trust.stats import SEEDS,GENERATIONS,WORLDS,ARMS,PROGRAM_BITS

ROOT=Path("local/trust")


def path(seed):
    return ROOT/f"seed-{seed:02}.ckpt"


def protocol():
    spec=version()
    proof=json.loads(PROOF.read_text())
    check(proof["passed"] and proof["files"]==spec and proof["restored"] and
          proof["noop_rejections"]==proof["suffix_checks"]==100 and proof["replay_paths"]==8,
          "Run the trust controls first")
    for p in ("trust/run.py","trust/results/home.csv","trust/results/groups.csv"):
        spec[p]=digest(Path(p))
    return spec


def refs(seed):
    def read(name):
        with Path(name).open() as f:
            return [r for r in csv.DictReader(f) if int(r["seed"])==seed]
    prior={(int(r["generation"]),int(r["world"]),r["arm"]):r["trace_sha256"]
           for r in read("hiring/results/targets.csv")}
    prior.update({(int(r["generation"]),int(r["world"]),"full"):r["trace_sha256"]
                  for r in read("hiring/results/donors.csv")})
    prior.update({(1,int(r["world"]),"cold"):r["cold_sha256"]
                  for r in read("trust/results/home.csv")})
    return prior


def run_seed(args):
    seed,spec=args
    fp=path(seed)
    reference=refs(seed)
    streams=inputs()
    if fp.exists():
        state,m=load(fp)
        check(m["files"]==spec and m["seed"]==seed and
              sha256(state).hexdigest()==m["states"][-1],"Checkpoint mismatch")
    else:
        state=b""
        m=dict(seed=seed,files=spec,states=[],rules=[],work=[],homes=[],targets=[],traces=[])
    for g in GENERATIONS[len(m["states"]):]:
        tick,used=time.monotonic(),cpu()
        steps=0
        with TrustSession(seed,state) as train:
            for w in range(9):
                r=train.score(streams[w][256*(g-1):256*g],w)
                check(r["a_sha256"]==reference[g,w,"full"],"Full donor mismatch")
                if g==1:
                    check(r["b_sha256"]==reference[1,w,"cold"],"Screen fallback mismatch")
                steps+=r["steps"]
                m["homes"].append(dict(seed=seed,generation=g,world=w,**r))
            heads=train.heads()
            state=train.snapshot()
        check(steps==256*2304 and heads[0][:48]!=bytes(48),"Inactive training")
        m["work"].append(receipt(seed,g,"home",tick,used,steps))
        m["rules"].append(heads[0].hex())
        m["states"].append(sha256(state).hexdigest())
        for replay in ((0,g) if (seed+g)%2 else (g,0)):
            tick,used=time.monotonic(),cpu()
            steps=0
            stage="solo" if replay else "target"
            for w in WORLDS:
                with TrustSession(seed,b"" if replay else state,fork=True,replay=replay) as s:
                    before=s.heads()
                    check(before[0][:48]==(bytes(48) if replay else heads[0][:48])
                          and before[0]==before[5] and before[4]==bytes(96),"Invalid fork")
                    r=s.score(streams[w][:200],w)
                    check(before[5]==s.heads()[5],"Frozen coefficients changed")
                steps+=r["steps"]
                check(r["a_sha256"]==reference[g,w,"solo" if replay else "full"],
                      "Published A predictions changed")
                if not replay:
                    check(r["b_sha256"]==reference[g,w,"cold"],"Published B predictions changed")
                allocated=r["steps"]+(0 if replay else 2304*256*g)
                check(allocated==256*(2304*g+200) and r["program_bits"]==PROGRAM_BITS,
                      "Unmatched allocation")
                rates=r.pop("rates")
                m["traces"].append(dict(seed=seed,generation=g,world=w,stage=stage,**r))
                pairs=(("solo","transfer"),("solo_blend","joint")) if replay else [(a,a) for a in ARMS[:9]]
                for arm,key in pairs:
                    cost=rates[key]
                    bill=cost["raw_bits"]+PROGRAM_BITS+allocated/65536
                    m["targets"].append(dict(seed=seed,generation=g,world=w,arm=arm,**cost,
                                        steps=allocated,program_bits=PROGRAM_BITS,charged_bits=bill))
            m["work"].append(receipt(seed,g,stage,tick,used,steps))
        save(fp,state,m)
        print(f"Seed {seed:02} generation {g} verified",flush=True)
    return seed


def main():
    with lock():
        ROOT.mkdir(exist_ok=True)
        spec=protocol()
        start=time.monotonic()
        signal.signal(signal.SIGTERM,interrupt)
        try:
            with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
                done=list(pool.imap_unordered(run_seed,[(s,spec) for s in SEEDS]))
            check(sorted(done)==list(SEEDS) and protocol()==spec,"Incomplete or changed run")
        except KeyboardInterrupt:
            print("Stopped at last complete checkpoint",flush=True)
            raise SystemExit(130)
        print(f"All {len(done)} seeds verified in {time.monotonic()-start:.3f} seconds.")


if __name__=="__main__":
    main()
