"""Read pre-reveal voter disagreement from the frozen eight-resident worker."""
from math import fsum, isfinite
from pathlib import Path
from struct import Struct

from judge.referee import Session, _BITS, _LOSS

_VOTES = Struct("<8f")


class Voices:
    def __init__(self, seed, mode):
        self.seed, self.mode = seed, mode

    def __enter__(self):
        self._session = Session(Path("build/trace"), self.seed, 8)
        try:
            self._session.configure(self.mode)
        except BaseException:
            self._session._dispose()
            raise
        return self

    def __exit__(self, *exc):
        return self._session.__exit__(*exc)

    def trace(self, data: bytes, world: int) -> list[tuple[int, float]]:
        """Return the original vote and population variance for each bit, MSB first."""
        if not isinstance(data, bytes):
            raise TypeError("Expected bytes")
        worker = self._session
        program = worker.start(world)
        rows, losses = [], []
        steps = 0
        for byte in data:
            for bit in _BITS[byte]:
                q = worker.predict()
                votes = _VOTES.unpack(worker._read(_VOTES.size))
                if not all(0 < p < 1 for p in votes):
                    worker._fail("Invalid resident probability")
                mean = fsum(votes) / 8
                variance = fsum((p - mean) ** 2 for p in votes) / 8
                rows.append((q, variance))
                losses.append(_LOSS[q if bit else 65536 - q])
                steps += worker.observe(bit)
        self.charged_bits = fsum(losses) + program + steps / 65536
        if not isfinite(self.charged_bits):
            worker._fail("Invalid legacy loss")
        return rows
