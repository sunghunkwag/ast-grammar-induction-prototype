"""Price an invertible error stream using the unchanged local coupled worker."""
from hashlib import sha256
from math import fsum, log2

import numpy as np

from judge.coupled import CoupledSession


_SLOTS = (0, 14)
_HEADS = ("joint", "ada_delay")
_PREFIXES = ((200, "prefix25"), (800, "prefix100"), (1600, "raw_bits"))
_WORLD = 9
_SPLIT = 81


def _inputs(data, switch):
    if not isinstance(data, bytes) or len(data) != 200:
        raise ValueError("Expected exactly 200 raw bytes")
    mask = np.asarray(switch)
    if (mask.shape != (1600,) or mask.dtype.kind not in "bui"
            or not np.all((mask == 0) | (mask == 1))):
        raise ValueError("Expected 1600 binary switches")
    y = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder="big")
    return y, mask.astype(bool)


def _decode(codes, mask):
    # Complement the integer numerator exactly, including codes 1 and 65535.
    q = np.asarray(codes, dtype=np.int64)
    return np.where(mask[:, None], 65536-q, q)


def _score(session, y, mask, *, pipelined=True):
    residual = y ^ mask
    data = np.packbits(residual, bitorder="big").tobytes()
    # CoupledSession prices the assigned residual probability before revealing
    # that one bit. No mask, raw history or subsequent label crosses the wire.
    result = session.score(data, _WORLD, trace=True, pipelined=pipelined)
    if (result["steps"] != 32*len(y) or result["program_bits"] != 14752
            or session.replay or session.prior != bytes(256)):
        raise ValueError("Unexpected local program, prior or step count")
    packets = np.asarray(result["packets"])
    if (packets.shape != (len(y), 27) or packets.dtype.kind not in "iu"
            or not np.all((packets > 0) & (packets < 65536))
            or sha256(packets.astype("<u2").tobytes()).hexdigest() != result["all_sha256"]):
        raise ValueError("Invalid native packet receipt")

    q = packets[:, _SLOTS].astype(np.int64)
    decoded = _decode(q, mask)
    raw_code = np.where(y[:, None], decoded, 65536-decoded)
    error_code = np.where(residual[:, None], q, 65536-q)
    if not np.array_equal(raw_code, error_code):
        raise ValueError("Raw and error prices disagree")
    costs = np.empty((2, 3), dtype=np.float64)
    for i, head in enumerate(_HEADS):
        # Independently reprice decoded outcomes without the native loss table.
        terms = [16-log2(v) for v in raw_code[:, i].tolist()]
        for j, (end, name) in enumerate(_PREFIXES):
            costs[i, j] = fsum(terms[:end])
            if costs[i, j] != result["rates"][head][name]:
                raise ValueError(f"Changed {head} price at {name}")
    hashes = tuple(sha256(col.astype("<u2").tobytes()).hexdigest() for col in decoded.T)
    return result, costs, hashes


def observe(seed, data, switch):
    """Return raw prefix losses and decoded trajectory digests for slots 0 and 14."""
    y, mask = _inputs(data, switch)
    with CoupledSession(seed, arm="local") as worker:
        result, costs, digests = _score(worker, y, mask)
    return costs, digests, result["steps"]


def wake(seed, data, switch, digests):
    """Check the full trace, byte-81 continuation and independent restored suffix."""
    y, mask = _inputs(data, switch)
    cut = 8 * _SPLIT
    with CoupledSession(seed, arm="local") as live:
        prefix, _, _ = _score(live, y[:cut], mask[:cut])
        checkpoint = live.snapshot()
        suffix, _, _ = _score(live, y[cut:], mask[cut:])
        final = live.snapshot()
        # Re-entry synchronizes the private bank's saved rule for comparison
        # with the uninterrupted run, which has one fewer world entry.
        live.start(_WORLD)
        synced = live.snapshot()
    with CoupledSession(seed, checkpoint) as restored:
        if restored.snapshot() != checkpoint:
            raise ValueError("Restart changed the saved local state")
        again, _, _ = _score(restored, y[cut:], mask[cut:], pipelined=False)
        if again != suffix or restored.snapshot() != final:
            raise ValueError("Restored residual trace or split state changed")
    with CoupledSession(seed, arm="local") as single:
        whole, _, hashes = _score(single, y, mask)
        state = sha256(single.snapshot()).hexdigest()
        if hashes != tuple(digests) or whole["packets"] != prefix["packets"] + again["packets"]:
            raise ValueError("Decoded identity or uninterrupted residual trajectory changed")
        single.start(_WORLD)
        if single.snapshot() != synced:
            raise ValueError("Uninterrupted and split states differ after re-entry")
    steps = sum(r["steps"] for r in (prefix, suffix, again, whole))
    return dict(seed=seed, split_bytes=_SPLIT, matched=True, steps=steps,
                next_predictions=len(again["packets"]), digests=list(hashes),
                trace=whole["all_sha256"], suffix=again["all_sha256"], state=state,
                checkpoint=sha256(checkpoint).hexdigest(), synchronized=sha256(synced).hexdigest())
