"""Judge 25 independent memory interventions on a shared, unseen continuation."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

from judge.fusion import FusionSession
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

WIRE = Struct("<36H")
BINARY = Path("build/writegate")


def evaluate(seed, state, data):
    if len(data) != 200:
        raise ValueError("Need 1600 observations")
    with FusionSession(seed, state, arm="pool") as original:
        ref = original.score(data, 9, trace=True)
    costs = [[] for _ in range(25)]
    trace, all_paths = sha256(), sha256()
    steps = 0
    with Session(BINARY, seed, 8, state) as worker:
        worker._program_bits = 5504
        worker._step_count = 25*32
        worker._step_wire = _U32.pack(25*32)
        worker.start(9)
        for i, bit in enumerate(b for byte in data for b in _BITS[byte]):
            wire = _U16.pack(worker.predict()) + worker._read(WIRE.size - 2)
            votes = WIRE.unpack(wire)
            if votes[:12] != ref["packets"][i] or min(votes) == 0:
                worker._fail("Invalid vote or divergent neutral path")
            trace.update(wire[:24])
            all_paths.update(wire)
            for losses, q in zip(costs, votes[:1]+votes[12:], strict=True):
                losses.append(_LOSS[q if bit else 65536-q])
            steps += worker.observe(bit)
    raw = list(map(fsum, costs))
    if (trace.hexdigest()!=ref["trace_sha256"] or ref["steps"]!=51200 or steps!=25*51200
            or ref["program_bits"]!=5504 or ref["rates"]["joint"]["raw_bits"]!=raw[0]):
        raise ValueError("Unexpected baseline or incomplete trajectories")
    return dict(steps=steps+ref["steps"], neutral=trace.hexdigest(), trace=all_paths.hexdigest(),
                **{f"path{i}":v for i,v in enumerate(raw)})
