"""Pair the deployed scorer with independent pricing and replay checks."""
import json
from math import fsum, log2
import multiprocessing
from pathlib import Path
import subprocess
import time

from compare import cpu,digest
from hiring.controls import check
from hiring.run import worker_start
from judge.controls import paired_guard
from judge.hiring import Trial
from judge.null_panels import excerpts
from judge.oracle import _donors
from judge.trust import BINARY,TrustSession
from trust.screen import files as screen_spec, DEST

PROOF=Path("build/trust-proof.json")


def version():
    files=screen_spec()
    decision=json.loads((DEST/"screen.json").read_text())
    check(decision["files"]==files and decision["eligible"] and
          decision["overall"]["matched_pct"]>=2,"Unqualified screen")
    for name,sha in decision["evidence"].items():
        check(digest(DEST/name)==sha,"Changed screen evidence")
    paths=[BINARY,Path("build/trust_test"),Path("tests/trust_test.c"),DEST/"screen.json",
           Path("trust/PLAN.md"),Path("trust/stats.py"),Path("trust/controls.py"),
           Path("judge/trust.py"),Path("hiring/results/targets.csv"),Path("hiring/stats.py"),
           *[Path(f"trust/{name}.{ext}") for name in ("gate","twin") for ext in ("c","h")],
           Path("trust/worker.c")]
    return {**files,**{str(p):digest(p) for p in paths}}


def panel(job):
    index,w,offset,base,changed,history=job
    used=cpu()
    seed=72001+index
    with TrustSession(seed) as donor:
        work=donor.score(history,(w+1)%6)["steps"]
        state=donor.snapshot()
    results=[]
    for data,fast in ((base,False),(base,True),(changed,True)):
        with TrustSession(seed,state,fork=True) as fork:
            row=fork.score(data,w,True,pipelined=fast)
            results.append(row)
            work+=row["steps"]
    a,b,c=results
    check(a==b,"No-op mismatch")
    def bits(data):
        return [int(bit) for byte in data for bit in format(byte,"08b")]
    original=bits(base)
    first=next(i for i,(x,y) in enumerate(zip(original,bits(changed))) if x!=y)
    check(a["packets"][:first+1]==c["packets"][:first+1],"Suffix leakage")
    def reprice(r):
        raw=[16-log2(p[0] if bit else 65536-p[0]) for bit,p in zip(original,r["packets"],strict=True)]
        check(fsum(raw)==r["rates"]["joint"]["raw_bits"],"Charge mismatch")
        return [fsum(raw[i:i+8]) for i in range(0,len(raw),8)]
    verdict=paired_guard(x-y for x,y in zip(reprice(a),reprice(b)))
    check(not verdict["accepted"] and verdict["ties"]==100,"No-op accepted")
    return dict(panel=index,w=w,offset=offset,through_bit=first+1,
                varies=any(p[7]!=p[8] for p in a["packets"]),trace=a["trace_sha256"],
                steps=work,cpu_seconds=cpu()-used)


def replay(data,g):
    with TrustSession(99100,fork=True,replay=g) as solo:
        a=solo.score(data,0,True)
    steps=a["steps"]
    for slot in (7,8):
        tape=bytearray()
        indices=[]
        for n in range(8,201,8):
            indices.extend(range(len(tape)*8,len(tape)*8+64))
            tape.extend(data[n-8:n])
            if n<200:
                source=data[:n] if slot==7 else data[n-8:n]
                tape.extend((source*(12*g))[-96*g:])
        with Trial(99100,arm="cold") as plain:
            b=plain.score(bytes(tape),0,True)
        check([p[slot] for p in a["packets"]]==[b["pairs"][k][0] for k in indices],
              "Cyclic replay disagreement")
        check(a["steps"]==2*b["steps"]==256*(2304*g+200),"Replay accounting")
        steps+=b["steps"]
    return steps


def check_state(streams):
    work=0
    with TrustSession(99101) as d:
        for w in range(3):
            work+=d.score(streams[w][4096:4352],w)["steps"]
        state,heads=d.snapshot(),d.heads()
    with TrustSession(99101,state,fork=True) as f:
        initial=f.heads()
        check(initial[0][:48]==initial[5][:48]==heads[0][:48]!=bytes(48)
              and initial[4]==bytes(96) and all(h[48:]==bytes(48) for h in initial),
              "Initial state mismatch")
        work+=f.score(streams[4][4096:4177],4)["steps"]
        with TrustSession(99101,f.snapshot()) as restored:
            a=f.score(streams[4][4177:4300],4,True)
            b=restored.score(streams[4][4177:4300],4,True)
            work+=a["steps"]+b["steps"]
            check(a==b and f.snapshot()==restored.snapshot(),"Continuation mismatch")
        final=f.heads()
        check(final[0]!=initial[0] and final[5]==initial[5] and final[4]!=initial[4],
              "Control changed or rule dormant")
    return work


def main():
    files=version()
    t=time.monotonic()
    for name in ("build/box_test","build/trust_test"):
        subprocess.run([name],input=b"",stdout=subprocess.PIPE,timeout=10,check=True)
    streams=[Path(f"worlds/data/{w:02}.bin").read_bytes() for w in range(6)]
    _donors()
    jobs=[(*j,streams[(j[1]+1)%6][2048:2144]) for j in excerpts(streams)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        panels=pool.map(panel,jobs)
    check(len(panels)==100 and any(r["varies"] for r in panels),"Degenerate control")
    used=cpu()
    steps=check_state(streams)
    for g in range(1,5):
        steps+=replay(streams[0][4096:4296],g)
    check(files==version(),"Binary or judge drift")
    receipt=dict(passed=True,files=files,noop_rejections=100,suffix_checks=100,restored=True,
                 replay_paths=8,steps=steps+sum(r["steps"] for r in panels),
                 cpu_seconds=cpu()-used+fsum(r["cpu_seconds"] for r in panels),
                 wall_seconds=time.monotonic()-t,panels=panels)
    PROOF.write_text(json.dumps(receipt,indent=2)+"\n")
    print({k:v for k,v in receipt.items() if k not in ("panels","files")})


if __name__=="__main__":
    main()
