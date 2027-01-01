"""Read resident votes and effective hiring weights on a verified POOL trajectory."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

import numpy as np

from judge.coupled import CoupledSession, PROGRAM_BITS
from judge.referee import Session, _BITS, _LOSS, _U16, _U32
from judge.specialize import _price, _score, _validate

BINARY = Path("build/graft-observer")
_PACKET = Struct("<27H")
_WIRE_SIZE = _PACKET.size + 32 * 4


def observe(seed, state, data):
    """Return a receipt, codes, labels, probabilities and weights in A, B order.

    The signals digest covers the 32 raw little-endian float32 values per tick,
    probabilities before weights. Returned arrays widen those values to float64.
    """
    _validate(state, data)
    with CoupledSession(seed, state, arm="pool") as control:
        ref = _score(control, data)
        expected = control.snapshot()
    costs, packets, y = _price(ref, data)
    p = np.empty((1600, 2, 8), dtype=np.float64)
    w = np.empty_like(p)
    trace, signals = sha256(), sha256()
    steps, losses = 0, []
    with Session(BINARY, seed, 8, state) as worker:
        worker._program_bits = PROGRAM_BITS
        worker._step_count = 32
        worker._step_wire = _U32.pack(32)
        worker.start(9)
        for i, bit in enumerate(b for byte in data for b in _BITS[byte]):
            first = worker.predict()
            wire = _U16.pack(first) + worker._read(_WIRE_SIZE - _U16.size)
            if _PACKET.unpack_from(wire) != ref["packets"][i]:
                worker._fail(f"Original forecast changed at bit {i}")
            trace.update(wire[:_PACKET.size])
            raw = wire[_PACKET.size:]
            signals.update(raw)
            p[i], w[i] = np.frombuffer(raw, dtype="<f4").reshape(2, 2, 8)
            losses.append(_LOSS[first if bit else 65536-first])
            steps += worker.observe(bit)
        final = worker.snapshot()

    if (steps != 51200 or final != expected or trace.hexdigest() != ref["all_sha256"]
            or fsum(losses) != costs["pool"]):
        raise ValueError("Changed POOL state, work, trace or loss")
    if (not np.all((p >= 0) & (p <= 1)) or not np.all((w > 0) & (w <= 1))
            or not np.allclose(w.sum(axis=2), 1, rtol=0, atol=1e-6)):
        raise ValueError("Invalid resident predictions or hiring weights")
    # The native mixture sums unnormalized votes in float32 and quantizes
    # once. Recombining exported normalized weights can differ by one code.
    if np.any(np.abs((p*w).sum(axis=2)*65536 - packets[:, 7:9]) > 1):
        raise ValueError("Resident readouts disagree with the original bank forecasts")
    record = dict(steps=steps+ref["steps"], trace=trace.hexdigest(),
                  state=sha256(final).hexdigest(), signals=signals.hexdigest(), **costs)
    return record, packets, y, p, w
