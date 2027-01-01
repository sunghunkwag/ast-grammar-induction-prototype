"""Independent scoring of retrospective slot choices on immutable pre-reveal traces."""
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
from struct import Struct

import numpy as np

from judge.fusion import FusionSession
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

PACKET = Struct("<12H")
LOSS = np.asarray(_LOSS)
PAIRS = tuple(combinations(range(16), 2))


def observe(seed,state,data):
    if len(data)!=200:
        raise ValueError("Expected 200 bytes")
    with FusionSession(seed,state,arm="pool") as control:
        ref = control.score(data,9,trace=True)
    keys = np.empty((1600,16),dtype=np.int64)
    base = np.empty(1600,dtype=np.int64)
    trace, steps = sha256(), 0
    with Session(Path("build/recall"),seed,8,state) as worker:
        worker._program_bits=5504
        worker._step_count=32
        worker._step_wire=_U32.pack(32)
        worker.start(9)
        losses=[]
        for i,bit in enumerate(b for byte in data for b in _BITS[byte]):
            q=worker.predict()
            wire=_U16.pack(q)+worker._read(38)
            if PACKET.unpack_from(wire)!=ref["packets"][i] or max(wire[24:])>=128:
                worker._fail("Unmatched trajectory or invalid address")
            trace.update(wire)
            keys[i]=list(wire[24:])
            base[i]=q
            losses.append(_LOSS[q if bit else 65536-q])
            steps+=worker.observe(bit)
    if steps!=51200 or ref["steps"]!=steps or fsum(losses)!=ref["rates"]["joint"]["raw_bits"]:
        raise ValueError("Invalid baseline")
    return dict(steps=2*steps,trace=trace.hexdigest(),baseline=ref["trace_sha256"],
                neutral=fsum(losses)),keys,base


def votes(keys, q, y):
    """Stable group order. Both prefix sums stop strictly before the current label."""
    order = np.argsort(keys, kind="stable")
    k = keys[order]
    start = np.maximum.accumulate(np.where(np.r_[True,k[1:]!=k[:-1]], np.arange(len(k)),0))
    prefix = np.empty(len(k)+1,dtype=np.int64)
    prefix[0]=0
    np.cumsum(y[order],out=prefix[1:])
    count = np.arange(len(k))-start
    ones = prefix[:-1]-prefix[start]
    # Integer round-to-nearest with ties upward on the 16-bit wire.
    result = np.empty_like(q)
    result[order] = (ones*65536+4*q[order]+(count+4)//2)//(count+4)
    return np.clip(result,1,65535)


def alternatives(keys, q, y):
    def raw(v,bits):
        return fsum(LOSS[np.where(bits,v,65536-v)].tolist())
    for i in range(16):
        yield raw(votes(keys[:,i], q, y),y)
    for lag in (0,64):
        for i,j in PAIRS:
            key=128*keys[lag:,i]+keys[:len(keys)-lag,j]
            pred=votes(key,q[lag:],y[lag:])
            yield raw(np.concatenate((q[:lag],pred)),y)
