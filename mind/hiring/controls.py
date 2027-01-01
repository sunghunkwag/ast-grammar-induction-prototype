"""Validate the new sandboxed executable on home data before any comparison."""
import json
import math
from pathlib import Path
import subprocess
import time

from compare import cpu, digest, inputs
from judge.controls import paired_guard
from judge.hiring import BINARY, Trial
from judge.null_panels import excerpts
from judge.referee import Session
from judge.reallocate import schedule

PROOF = Path("build/hiring-proof.json")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def calibration():
    paths = [Path(p) for p in ("build/learner","build/box_test","build/hiring_test",
            "judge/referee.py","judge/hiring.py","judge/controls.py","judge/null_panels.py",
            "judge/reallocate.py","worlds/manifest.tsv","hiring/PLAN.md","hiring/controls.py")]
    paths += [BINARY,*Path("core").glob("*.[ch]"),*Path("hiring").glob("*.[ch]")]
    return {str(p):digest(p) for p in paths}


def measure():
    t, used = time.monotonic(), cpu()
    files = calibration()
    subprocess.run(["build/box_test"],check=True,timeout=10)
    subprocess.run(["build/hiring_test"],input=Path("core/mind.c").read_bytes()[:512],
                   stdout=subprocess.PIPE,check=True,timeout=10)
    streams = inputs()
    panels = []
    total = 0
    for panel,w,start,base,changed in excerpts([streams[i] for i in range(6)]):
        traces = []
        for data,fast in ((base,False),(base,True),(changed,True)):
            with Trial(88001+panel) as learner:
                row = learner.score(data,w,True,pipelined=fast)
                total += row["steps"]
                traces.append(row)
        a,b,c = traces
        check(a == b,"A no-op changed the trajectory")
        bits = [int(x) for byte in base for x in format(byte,"08b")]
        altered = [int(x) for byte in changed for x in format(byte,"08b")]
        end = 1+next(i for i,pair in enumerate(zip(bits,altered)) if pair[0]!=pair[1])
        check(b["pairs"][:end] == c["pairs"][:end], "Suffix leakage")
        def prices(trace):
            it = iter(trace["pairs"])
            losses = [16-math.log2(q if bit else 65536-q)
                      for bit,(q,_) in zip(bits,it)]
            check(math.fsum(losses) == trace["raw_bits"], "Price mismatch")
            return [math.fsum(losses[i:i+8]) for i in range(0,len(bits),8)]
        decision = paired_guard(x-y for x,y in zip(prices(a),prices(b)))
        check(not decision["accepted"] and decision["ties"]==100,"No-op accepted")
        panels.append(dict(panel=panel,world=w,offset=start,through_bit=end,
                           trace=b["trace_sha256"],ties=decision["ties"]))
    check(len(panels)==100,"Incomplete panel")
    # Keep the controls outside the registered stream windows.
    data = streams[0][4096:4352]
    with Trial(88000) as a, Session(Path("build/learner"),88000,8) as ref:
        r = a.score(data,0,True)
        old = ref.score(data,0,True)
        total += r["steps"]+old["steps"]
        check([p[1] for p in r["pairs"]]==old["probs"],"Legacy path changed")
        check(r["raw_bits"]!=r["original_bits"] and a.rule()!=bytes(64),"Dormant rule")
        state, rule = a.snapshot(),a.rule()
        with Trial(88000,state) as restored:
            left = a.score(data,1,True)
            right = restored.score(data,1,True)
            total += left["steps"]+right["steps"]
            check(left==right and a.snapshot()==restored.snapshot(),"Restart mismatch")
    with Trial(88000,state,"frozen") as frozen, Trial(88000,state,"local") as local:
        check(local.rule()==bytes(64),"Local rule initialized from donor")
        total += frozen.score(data,1)["steps"]+local.score(data,1)["steps"]
        check(frozen.rule()==rule and local.rule()!=bytes(64),"Invalid ablation")
    # Reconstruct solo practice on the outside, with every replay prediction
    # visible to the independent judge, then compare the fresh probabilities.
    for g in range(1,5):
        fresh = data[:200]
        # Independent index construction, including the two extra generations.
        tape, mask = bytearray(), bytearray()
        for n in range(8,201,8):
            tape.extend(fresh[n-8:n])
            mask.extend(bytes([1])*8)
            if n<200:
                tape.extend(fresh[k%n] for k in range(-96*g,0))
                mask.extend(bytes(96*g))
        tape, mask = bytes(tape),bytes(mask)
        if g<=2:
            check((tape,mask)==schedule(fresh,g),"Original schedule mismatch")
        with Trial(88000,arm="solo",replay=g) as solo, Trial(88000,arm="cold") as plain:
            x = solo.score(fresh,0,True)
            y = plain.score(tape,0,True)
            total += x["steps"]+y["steps"]
            check(x["steps"]==y["steps"] and x["pairs"]==
                  [p for i,p in enumerate(y["pairs"]) if mask[i//8]],"Replay mismatch")
            check(solo.rule()==plain.rule(),"Replay update mismatch")
    check(files==calibration(),"Calibration changed")
    return dict(passed=True,files=files,noop_rejections=len(panels),suffix_checks=len(panels),
                restart=True,legacy_matches=True,solo_schedules=4,panels=panels,
                scored_steps=total,cpu_seconds=cpu()-used,wall_seconds=time.monotonic()-t)


if __name__=="__main__":
    result=measure()
    PROOF.write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k not in ("panels","files")})
