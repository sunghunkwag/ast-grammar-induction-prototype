"""Judge a fusion lifetime using the original twelve-forecast trust protocol."""
from math import isfinite
from pathlib import Path
from struct import Struct

from judge.referee import Session
from judge.trust import TrustSession

BINARY = Path("build/fusion")
PROGRAM_BITS = 5504
ARMS = ("pool", "agree", "residual", "pool_frozen", "agree_frozen", "residual_frozen",
        "recent", "shuffle", "uniform", "local", "joint", "transfer", "cold",
        "solo", "solo_blend", "solo_local")
_FORK = Struct("<cII")
_COUNTERS = Struct("<II")
_LEDGER = Struct("<5I")
_VECTOR = Struct("<64f")


class FusionSession(TrustSession):
    def __init__(self, seed, state=b"", *, arm=None, replay=0):
        if arm is not None and arm not in ARMS[:11]:
            raise ValueError("Unknown fusion fork")
        if (type(replay) is not int or replay not in range(5)
                or (replay and (state or arm not in ("joint", "local")))):
            raise ValueError("Invalid solo replay")
        # Use the common sandbox handshake, bypassing the trust-only fork format.
        Session.__init__(self, BINARY, seed, 8, state)
        self._program_bits = PROGRAM_BITS
        self.addresses = self.prior = b""
        try:
            if arm is not None:
                self._write(_FORK.pack(b"F", ARMS.index(arm), replay))
            self._write(b"J")
            self.replay, self.fresh = _COUNTERS.unpack(self._read(_COUNTERS.size))
            if (self.replay > 4 or self.fresh > 1600 or (self.fresh and not self.replay)
                    or (not state and (self.replay != replay or self.fresh))):
                self._fail("Invalid replay ledger")
        except BaseException:
            self._dispose()
            raise

    def _vector(self):
        raw = self._read(_VECTOR.size)
        if not all(map(isfinite, _VECTOR.unpack(raw))):
            self._fail("Nonfinite fusion coefficients")
        return raw

    def policies(self):
        self._write(b"K")
        return [self._vector() for _ in range(3)]

    def ledger(self):
        """Visits, blocks, sampling calls, proposals and changes."""
        self._write(b"L")
        return _LEDGER.unpack(self._read(_LEDGER.size))

    def start(self, world):
        price = super().start(world)
        self.addresses = self._read(64)
        self.prior = self._vector()
        return price

    def score(self, data, world, trace=False, *, pipelined=True):
        if self.replay and self.fresh + 8*len(data) > 1600:
            raise ValueError("Replay exceeds 200 fresh bytes")
        result = super().score(data, world, trace, pipelined=pipelined)
        # Session.start has verified the native price. The original scorer
        # reports its own fixed protocol constant in the result dictionary.
        result["program_bits"] = self._program_bits
        return result
