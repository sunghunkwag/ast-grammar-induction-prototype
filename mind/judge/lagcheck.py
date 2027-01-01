"""Reprice identical and time-perturbed delayed forecasts outside the box."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

from judge.coupled import CoupledSession, METHODS, PROGRAM_BITS
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

WIRE=Struct("<39H")
ARMS=("lag64","current","lag1","mean","random")


def compare(seed,state,data):
    if len(data)!=200:
        raise ValueError("Incomplete home segment")
    with CoupledSession(seed,state,arm="pool") as base:
        ref=base.score(data,9,trace=True)
    losses={m+"_"+arm:[] for arm in ARMS for m in METHODS}
    trace,steps=sha256(),0
    with Session(Path("build/lagcheck"),seed,8,state) as observer:
        observer._program_bits=PROGRAM_BITS
        observer._step_count=32
        observer._step_wire=_U32.pack(32)
        observer.start(9)
        for i,bit in enumerate(b for byte in data for b in _BITS[byte]):
            wire=_U16.pack(observer.predict())+observer._read(WIRE.size-2)
            p=WIRE.unpack(wire)
            if p[:27]!=ref["packets"][i] or not all(p):
                observer._fail("Reference drift")
            votes=p[14:25:5]+p[27:]
            if i<64 and votes!=votes[:3]*5:
                observer._fail("Unmatched initial blank period")
            trace.update(wire)
            for v,q in zip(losses.values(),votes,strict=True):
                v.append(_LOSS[q if bit else 65536-q])
            steps+=observer.observe(bit)
    row={k:fsum(v) for k,v in losses.items()}
    if (ref["steps"]!=51200 or steps!=51200 or
        any(row[m+"_lag64"]!=ref["rates"][m+"_delay"]["raw_bits"] for m in METHODS)):
        raise ValueError("Reference tariff or loss mismatch")
    return dict(trace=trace.hexdigest(),baseline=ref["all_sha256"],steps=steps+ref["steps"],**row)
