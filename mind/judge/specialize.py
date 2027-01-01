"""Independent pricing and checkpoint checks for a fresh pooled recipient."""
from collections import Counter
from hashlib import sha256
from math import fsum, log2

import numpy as np

from judge.coupled import CoupledSession

_SLOTS = {"pool": 0, "ada_delay": 14, "transfer": 7, "cold": 8}


def _validate(state, data):
    if not isinstance(state, bytes) or not state:
        raise ValueError("Expected a donor checkpoint")
    if not isinstance(data, bytes) or len(data) != 200:
        raise ValueError("Expected exactly 200 bytes")


def _score(session, data, pipelined=True):
    result = session.score(data, 9, trace=True, pipelined=pipelined)
    if (result["steps"] != 256 * len(data) or result["program_bits"] != 14752
            or len(result["packets"]) != 8 * len(data)):
        raise ValueError("Incorrect recipient work or packet count")
    return result


def _price(result, data):
    packets = np.asarray(result["packets"], dtype=np.int64)
    y = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder="big").astype(np.int64)
    if packets.shape != (1600, 27) or np.any((packets < 1) | (packets > 65535)):
        raise ValueError("Invalid probability packets")
    if sha256(packets.astype("<u2").tobytes()).hexdigest() != result["all_sha256"]:
        raise ValueError("Packet digest mismatch")
    costs = {}
    for name, slot in _SLOTS.items():
        q = packets[:, slot]
        counts = Counter(np.where(y, q, 65536-q).tolist())
        # Reconstruct loss from the frequency of each realized code. Repeating
        # each term avoids rounding grouped products before the final sum.
        terms = ((16-log2(code), n) for code, n in counts.items())
        costs[name] = fsum(value for value, n in terms for _ in range(n))
        original = "joint" if name == "pool" else name
        if costs[name] != result["rates"][original]["raw_bits"]:
            raise ValueError(f"Independent loss mismatch for {name}")
    return costs, packets, y


def observe(seed, state, data):
    """Return a receipt, all 27 pre-reveal codes and the corresponding MSB-first bits."""
    _validate(state, data)
    with CoupledSession(seed, state, arm="pool") as live:
        result = _score(live, data)
        final = live.snapshot()
    with CoupledSession(seed, state, arm="pool") as copy:
        other = _score(copy, data, pipelined=False)
        if result != other or copy.snapshot() != final:
            raise ValueError("Independent recipient trajectories diverged")
    costs, packets, y = _price(result, data)
    record = dict(steps=result["steps"] + other["steps"], trace=result["all_sha256"],
                  state=sha256(final).hexdigest(), **costs)
    return record, packets, y


def wake(seed, state, data, record):
    """Compare uninterrupted, split and restored execution at the 81-byte boundary."""
    _validate(state, data)
    with CoupledSession(seed, state, arm="pool") as live:
        prefix = _score(live, data[:81])
        middle = live.snapshot()
        suffix = _score(live, data[81:])
        final = live.snapshot()
        live.start(9)
        synced = live.snapshot()
    with CoupledSession(seed, middle) as restored:
        again = _score(restored, data[81:], pipelined=False)
        if again != suffix or restored.snapshot() != final:
            raise ValueError("Restored suffix or final state changed")
    with CoupledSession(seed, state, arm="pool") as single:
        whole = _score(single, data)
        final_digest = sha256(single.snapshot()).hexdigest()
        if (whole["packets"] != prefix["packets"] + suffix["packets"]
                or whole["all_sha256"] != record["trace"] or final_digest != record["state"]):
            raise ValueError("Uninterrupted trajectory differs from the recorded visit")
        # Re-enter the same world on both paths to synchronize private counters.
        single.start(9)
        if single.snapshot() != synced:
            raise ValueError("State differs after synchronized re-entry")
    return dict(seed=seed, steps=sum(r["steps"] for r in (prefix, suffix, again, whole)),
                next_predictions=len(again["packets"]), matched=True, suffix=again["all_sha256"],
                synchronized=sha256(synced).hexdigest(), trace=whole["all_sha256"], state=final_digest)
