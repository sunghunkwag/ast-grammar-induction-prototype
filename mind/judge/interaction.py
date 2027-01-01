"""Extract pre-reveal signals and verify the complete POOL forecast trajectory."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

import numpy as np

from judge.fusion import FusionSession
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

BINARY = Path("build/interaction_observer")
_PACKET = Struct("<12H")
_WIRE_SIZE = _PACKET.size + 4 * (16 + 16*4)


def extract(seed, state, data):
    """Return loss, trace digest, resident probabilities, voices, both step counts summed and q."""
    if not isinstance(data, bytes) or not 1 <= len(data) <= 1024:
        raise ValueError("Expected 1 to 1024 bytes")
    if not isinstance(state, bytes) or not state:
        raise ValueError("Expected a generation-four donor snapshot")
    with FusionSession(seed, state, arm="pool") as control:
        ref = control.score(data, 9, trace=True)
    n = 8 * len(data)
    if ref["program_bits"] != 5504 or ref["steps"] != 32*n or len(ref["packets"]) != n:
        raise ValueError("Incorrect reference tariff or trace length")

    p = np.empty((n, 16), dtype=np.float64)
    x = np.empty((n, 16, 4), dtype=np.float64)
    q = np.empty(n, dtype=np.uint16)
    trace, losses, steps = sha256(), [], 0
    with Session(BINARY, seed, 8, state) as session:
        session._program_bits = 5504
        session._step_count = 32
        session._step_wire = _U32.pack(session._step_count)
        session.start(9)
        for i, bit in enumerate(b for byte in data for b in _BITS[byte]):
            first = session.predict()
            wire = _U16.pack(first) + session._read(_WIRE_SIZE - _U16.size)
            if _PACKET.unpack_from(wire) != ref["packets"][i]:
                session._fail(f"POOL forecast mismatch at bit {i}")
            trace.update(wire[:_PACKET.size])
            values = np.frombuffer(wire, dtype="<f4", offset=_PACKET.size)
            p[i] = values[:16]
            x[i] = values[16:].reshape(16, 4)
            q[i] = first
            losses.append(_LOSS[first if bit else 65536-first])
            steps += session.observe(bit)

    loss_bits = fsum(losses)
    if (trace.hexdigest() != ref["trace_sha256"] or steps != ref["steps"]
            or loss_bits != ref["rates"]["joint"]["raw_bits"]):
        raise ValueError("Observer changed the reference trajectory")
    if not np.all((p > 0) & (p < 1)) or not np.all(np.sum(x*x, axis=2) <= 1.000001):
        raise ValueError("Invalid resident probability or normalized voice")
    return loss_bits, trace.hexdigest(), p, x, steps + ref["steps"], q
