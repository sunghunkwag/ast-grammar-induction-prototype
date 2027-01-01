"""Price coupled and original fusion forecasts outside the sandbox."""
from hashlib import sha256
from math import fsum, isfinite
from pathlib import Path
from struct import Struct

from judge.fusion import ARMS as FUSION_ARMS, FusionSession
from judge.referee import Session, _BITS, _LOSS, _U32
from trust.stats import ARMS as TRUST_ARMS

BINARY = Path("build/coupled")
PROGRAM_BITS = 5504 + 289 * 32
METHODS = ("ada", "norm", "shrink")
SUFFIXES = ("", "_self", "_delay", "_reset", "_frozen")
HEADS = tuple(method + suffix for method in METHODS for suffix in SUFFIXES)
_SLOTS = dict(zip(TRUST_ARMS[:9] + HEADS, (*range(9), *range(12, 27)), strict=True))
_FORK = Struct("<cII")
_COUNTERS = Struct("<II")
_WEIGHTS = Struct("<289f")
_PACKET = Struct("<27H")
_BASE = Struct("<12H")
_PAIR = Struct("<HH")


class CoupledSession(FusionSession):
    """Retain fusion's address, prior, control-head and work-ledger protocol."""

    def __init__(self, seed, state=b"", *, arm=None, replay=0):
        if arm not in (None, "pool", "joint", "local"):
            raise ValueError("Unknown coupled fork")
        if (type(replay) is not int or replay not in range(5)
                or (replay and (state or arm not in ("joint", "local")))):
            raise ValueError("Invalid solo replay")
        Session.__init__(self, BINARY, seed, 8, state)
        self._program_bits = PROGRAM_BITS
        self._step_count = 32
        self._step_wire = _U32.pack(self._step_count)
        self.addresses = self.prior = b""
        try:
            if arm is not None:
                self._write(_FORK.pack(b"F", FUSION_ARMS.index(arm), replay))
            self._write(b"J")
            self.replay, self.fresh = _COUNTERS.unpack(self._read(_COUNTERS.size))
            if (self.replay > 4 or self.fresh > 1600 or (self.fresh and not self.replay)
                    or (not state and (self.replay != replay or self.fresh))):
                self._fail("Invalid replay ledger")
        except BaseException:
            self._dispose()
            raise

    def weights(self):
        """Return one little-endian float32 block per head in packet order."""
        self._write(b"M")
        blocks = [self._read(_WEIGHTS.size) for _ in HEADS]
        for block in blocks:
            if not all(isfinite(v) and abs(v) <= 4 for v in _WEIGHTS.unpack(block)):
                self._fail("Out-of-range coupled weights")
        return blocks

    def score(self, data, world, trace=False, *, pipelined=True):
        if not isinstance(data, bytes) or not data:
            raise ValueError("Expected nonempty bytes")
        remaining = 8 * len(data)
        if self.replay and self.fresh + remaining > 1600:
            raise ValueError("Replay exceeds 200 fresh bytes")
        program = self.start(world)
        base, complete, a, b = sha256(), sha256(), sha256(), sha256()
        losses = {name: [] for name in _SLOTS}
        packets = []
        steps = trust = 0
        self._write(b"P")
        wire = self._read(_PACKET.size)
        for byte in data:
            for bit in _BITS[byte]:
                p = _PACKET.unpack(wire)
                if not all(p):
                    self._fail("Invalid coupled forecast")
                base.update(wire[:_BASE.size])
                complete.update(wire)
                a.update(_PAIR.pack(p[7], p[9]))
                b.update(_PAIR.pack(p[8], p[10]))
                trust += p[11]
                if trace:
                    packets.append(p)
                for name, slot in _SLOTS.items():
                    q = p[slot]
                    losses[name].append(_LOSS[q if bit else 65536-q])

                # Every forecast is priced before this bit crosses the pipe.
                remaining -= 1
                self.fresh += 1
                expected = self._step_count
                if self.replay and self.fresh % 64 == 0 and self.fresh < 1600:
                    expected += 32 * 768 * self.replay
                reveal = b"1" if bit else b"0"
                if remaining and pipelined:
                    self._write(reveal + b"P")
                    reply = self._read(_U32.size + _PACKET.size)
                    count = _U32.unpack_from(reply)[0]
                    wire = reply[_U32.size:]
                else:
                    self._write(reveal)
                    count = _U32.unpack(self._read(_U32.size))[0]
                    if remaining:
                        self._write(b"P")
                        wire = self._read(_PACKET.size)
                if count != expected:
                    self._fail("Wrong step count")
                steps += count

        rates = {name: dict(prefix25=fsum(cost[:200]), prefix100=fsum(cost[:800]),
                            raw_bits=fsum(cost)) for name, cost in losses.items()}
        result = dict(rates=rates, steps=steps, program_bits=program,
                      trace_sha256=base.hexdigest(), all_sha256=complete.hexdigest(),
                      a_sha256=a.hexdigest(), b_sha256=b.hexdigest(),
                      mean_trust=trust / (65536 * 8 * len(data)))
        if trace:
            result["packets"] = packets
        return result
