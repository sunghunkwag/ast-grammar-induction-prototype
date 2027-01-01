"""Collect pre-reveal voices and check them against an untouched POOL branch."""
from hashlib import sha256
from math import fsum
from pathlib import Path
from struct import Struct

import numpy as np

from judge.coupled import CoupledSession, PROGRAM_BITS
from judge.referee import Session, _BITS, _LOSS, _U16, _U32

BINARY = Path("build/predictive")
_PACKET = Struct("<27H")
_WIRE_SIZE = _PACKET.size + 16 * 4 * 4
_SLOTS = {"joint": 0, "ada_self": 13, "ada_delay": 14}


def observe(seed, state, data):
    """Return the receipt, normalized voices, integer probability codes and bits as float64."""
    if not isinstance(data, bytes) or len(data) != 200:
        raise ValueError("Expected exactly 200 home bytes")
    if not isinstance(state, bytes) or not state:
        raise ValueError("Expected a fourth-generation coupled donor checkpoint")
    with CoupledSession(seed, state, arm="pool") as control:
        ref = control.score(data, 9, trace=True)
        expected = control.snapshot()
    if ref["program_bits"] != 14752 or ref["steps"] != 51200 or len(ref["packets"]) != 1600:
        raise ValueError("Incorrect coupled reference tariff or length")

    x = np.empty((1600, 16, 4), dtype=np.float64)
    q = np.empty(1600, dtype=np.float64)
    y = np.empty(1600, dtype=np.float64)
    trace, baseline, steps = sha256(), sha256(), 0
    losses = {name: [] for name in _SLOTS}
    with Session(BINARY, seed, 8, state) as worker:
        worker._program_bits = PROGRAM_BITS
        worker._step_count = 32
        worker._step_wire = _U32.pack(32)
        worker.start(9)
        for i, bit in enumerate(b for byte in data for b in _BITS[byte]):
            wire = _U16.pack(worker.predict()) + worker._read(_WIRE_SIZE - _U16.size)
            packet = _PACKET.unpack_from(wire)
            if not all(packet) or packet != ref["packets"][i]:
                worker._fail(f"Invalid or changed coupled forecast at bit {i}")
            trace.update(wire)
            baseline.update(wire[:_PACKET.size])
            x[i] = np.frombuffer(wire, dtype="<f4", offset=_PACKET.size).reshape(16, 4)
            if not np.all(np.sum(x[i]*x[i], axis=1) < 1):
                worker._fail(f"Invalid normalized voice at bit {i}")
            q[i], y[i] = packet[0], bit
            for name, slot in _SLOTS.items():
                code = packet[slot]
                losses[name].append(_LOSS[code if bit else 65536-code])
            steps += worker.observe(bit)
        final = worker.snapshot()

    costs = {name: fsum(raw) for name, raw in losses.items()}
    if (steps != 51200 or final != expected or baseline.hexdigest() != ref["all_sha256"]
            or any(value != ref["rates"][name]["raw_bits"] for name, value in costs.items())):
        raise ValueError("Observer changed the reference trajectory, charges or final state")
    record = dict(steps=steps+ref["steps"], trace=trace.hexdigest(), baseline=baseline.hexdigest(),
                  final_sha256=sha256(final).hexdigest(), pool=costs["joint"],
                  ada_self=costs["ada_self"], ada_delay=costs["ada_delay"])
    return record, x, q, y
